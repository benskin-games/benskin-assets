"""Cleans every mesh of models/ into models/clean/. Runs inside Blender: `just meshes`.

`clean_characters.py` cleans the models with a skeleton.
"""

import argparse
import shutil
import sys
import tomllib
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from mesh_tools.changes import Changes, split
from mesh_tools.colours import choose_colour, hex_to_srgb, side_colour, to_lab, to_srgb
from mesh_tools.finer import flatten_light, make_finer
from mesh_tools.light import light_copy, plain_faces, save_light
from mesh_tools.shape import Rejected, check_shape, find_parts, find_sides, is_flat, load, resize, round_off
from mesh_tools.texture import (
    ORIGINAL_SIZE,
    covered_texels,
    pack,
    paint,
    save_original,
    save_small,
    set_texture,
    shrink,
    spread,
    texture_span,
)

# The side of the texture in the GLB in pixels, when the recipe asks for no other. More than the
# limit is too heavy for a phone.
TEXTURE_SIZE, TEXTURE_LIMIT = 256, 1024
# Plain distance in CIELAB. People judge with CIEDE2000, and a limit of 5.
COLOUR_LIMIT = 3
# How far a mesh with a material may be from the length of its recipe, in metres.
LENGTH_ERROR = 0.01


def clean(source, target, recipe, expected, palette):
    if "material" in recipe:
        return wear_material(source, target, recipe)
    width = recipe.get("texture", TEXTURE_SIZE)
    if width not in (64, 128, 256, 512, TEXTURE_LIMIT):
        raise Rejected(f"a texture of {width} pixels: it must be a power of two from 64 to {TEXTURE_LIMIT}")
    thing, mesh = load(source)
    size = resize(mesh, recipe["length_m"])
    uv = mesh.loops.layers.uv.active
    images = [n.image for n in thing.data.materials[0].node_tree.nodes if n.type == "TEX_IMAGE" and n.image]
    if uv is None or len(images) != 1:
        raise Rejected("expected one texture")
    if any(not 0 <= value <= 1 for face in mesh.faces for loop in face.loops for value in loop[uv].uv):
        raise Rejected("the texture repeats, which this script does not support")
    pixels = np.empty(len(images[0].pixels), np.float32)
    images[0].pixels.foreach_get(pixels)
    lab = to_lab(pixels.reshape(images[0].size[1], images[0].size[0], -1)[..., :3].astype(float))
    mesh.normal_update()

    swatches = {name: to_lab(hex_to_srgb(colour)) for name, colour in palette.items()}
    changes = Changes(mesh, recipe | {"colours": expected}, lab, swatches) if "parts" in recipe else None
    if changes:
        changes.apply()
    triangles = check_shape(mesh, recipe["triangles"])

    if recipe.get("keep_colours", False):
        coats = read_coats(source, recipe.get("coats", []))
        count, (original, embedded, coats) = len(find_parts(mesh)), keep_colours(mesh, uv, lab, width, coats)
    else:
        coats = recipe.get("coats", {})
        check_coats(coats, changes, swatches)
        count, (original, embedded, coats) = use_palette(mesh, lab, changes, swatches, expected, width, coats)

    if recipe.get("round", False):
        round_off(mesh)
    uv = mesh.loops.layers.uv[0]
    span = texture_span(mesh, uv)
    mesh.to_mesh(thing.data)
    # A model that gets finer keeps its own shape for the light copy.
    most_when_light = recipe.get("light", recipe["triangles"] if "finer" in recipe else None)
    light = thing.data.copy() if most_when_light else None
    plain = plain_faces(mesh, uv, lab) if light and recipe.get("keep_colours", False) else None
    if "finer" in recipe:
        if changes or not plain:
            raise Rejected("only a mesh of one part, with one plain colour on each face, can get finer")
        triangles = make_finer(mesh, recipe["finer"])
        mesh.to_mesh(thing.data)
        flatten_light(thing)
    set_texture(thing, embedded)
    whole = split(thing, changes) if changes else thing
    # The game reads it to choose the size that it streams.
    whole["texture_span_m"] = span
    target.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(target), export_format="GLB", export_animations=False, export_extras=True)
    save_original(target.with_suffix(".png"), original)
    for name, (coat, small) in coats.items():
        save_original(coat_file(target, name), coat)
        save_small(coat_file(target, f"{name}-small"), small)
    if light:
        triangles = f"{triangles} and {save_light(light, target, most_when_light, recipe.get('light_scraps', 0), plain, recipe.get('light_largest', False))}"
    sides = " x ".join(f"{side:.2f}" for side in size)
    return f"{triangles} triangles, {count} parts, {sides} m, {target.stat().st_size} bytes, texture over {span} m"


def wear_material(source, target, recipe):
    """Cleans a mesh that wears a shared picture of materials/. The picture stays outside, so the layout may repeat."""
    picture = source.parent.parent / f"materials/{recipe['material']}-{ORIGINAL_SIZE}.png"
    if not picture.exists():
        raise Rejected(f"the material {recipe['material']} has no file {picture.name}")
    thing, mesh = load(source)
    if bpy.data.images:
        raise Rejected("a mesh with a material must not hold a picture")
    if mesh.loops.layers.uv.active is None:
        raise Rejected("expected a texture layout")
    sheets = recipe.get("sheets", False)
    triangles = check_shape(mesh, recipe["triangles"], sheets)
    points = np.array([vert.co for vert in mesh.verts])
    size = np.ptp(points, axis=0)
    # A light copy that lost a rod must stay where the whole model stands, so nothing moves here.
    if abs(size[:2].max() - recipe["length_m"]) > LENGTH_ERROR or abs(points[:, 2].min()) > LENGTH_ERROR:
        raise Rejected(f"it is {size[:2].max():.3f} m long and starts at {points[:, 2].min():.3f} m: a mesh with a material has its real size and stands on the ground")
    count = len(find_parts(mesh))
    target.parent.mkdir(parents=True, exist_ok=True)
    if sheets:
        # Another export would lose its soft light, and split every corner.
        shutil.copyfile(source, target)
    else:
        mesh.to_mesh(thing.data)
        thing.data.materials[0].name = recipe["material"]
        bpy.ops.export_scene.gltf(filepath=str(target), export_format="GLB", export_animations=False)
    mesh.free()
    sides = " x ".join(f"{side:.2f}" for side in size)
    return f"{triangles} triangles, {count} parts, {sides} m, {target.stat().st_size} bytes, wears {recipe['material']}"


def coat_file(model, coat):
    """The other texture of a model: beside its source, or beside its clean mesh."""
    return model.with_name(f"{model.stem}-{coat}.png")


def read_coats(source, names):
    """Reads the coats of a mesh that keeps its colours. Each is a texture with the layout of the GLB."""
    if not isinstance(names, list):
        raise Rejected("a recipe that keeps the colours has a list of coats, one file for each")
    coats = {}
    for name in names:
        path = coat_file(source, name)
        if not path.exists():
            raise Rejected(f"the coat {name} has no file {path.name}")
        image = bpy.data.images.load(str(path))
        if tuple(image.size) != (ORIGINAL_SIZE, ORIGINAL_SIZE):
            raise Rejected(f"the coat {name} must have {ORIGINAL_SIZE} pixels")
        pixels = np.empty(len(image.pixels), np.float32)
        image.pixels.foreach_get(pixels)
        coats[name] = to_lab(pixels.reshape(ORIGINAL_SIZE, ORIGINAL_SIZE, -1)[..., :3].astype(float))
        bpy.data.images.remove(image)
    return coats


def check_coats(coats, changes, swatches):
    """Fails when a coat of palette colours names a part or a colour that does not exist."""
    if not isinstance(coats, dict):
        raise Rejected("only a recipe that keeps the colours can have coats in files")
    for coat, colours in coats.items():
        for part, colour in colours.items():
            if not changes or part not in changes.names:
                raise Rejected(f"the coat {coat} paints {part}, which is not a part")
            if colour not in swatches:
                raise Rejected(f"the coat {coat} has the colour {colour}, which is not in the palette")


def keep_colours(mesh, uv, lab, width, coats):
    """Keeps the texture and its layout: the original, the texture of the GLB, and the coats."""
    if lab.shape[:2] != (ORIGINAL_SIZE, ORIGINAL_SIZE):
        raise Rejected(f"expected one texture of {ORIGINAL_SIZE} pixels")
    flat = mesh.faces.layers.int.get("flat")
    if any(is_flat(face, flat) for face in mesh.faces):
        raise Rejected("a recipe that keeps the colours cannot add faces: the texture has nothing for them")
    known = covered_texels(mesh, uv)

    def both(lab):
        return to_srgb(spread(lab, known)), to_srgb(spread(*shrink(lab, known, width)))

    return *both(lab), {name: both(coat) for name, coat in coats.items()}


def use_palette(mesh, lab, changes, swatches, expected, width, coats):
    """Gives each part one palette colour: how many parts, the original, the texture of the GLB, and the coats."""
    before = mesh.loops.layers.uv.new("before")
    before.copy_from(mesh.loops.layers.uv[0])
    mesh.normal_update()
    parts, flat = find_parts(mesh), mesh.faces.layers.int.get("flat")
    if changes:
        changes.uv = before
        changes.flat, changes.colour = flat, mesh.faces.layers.int["colour"]
        chosen = [changes.vote(part) for part in parts]
    else:
        chosen = [choose_colour(part, before, lab, {name: swatches[name] for name in expected}) for part in parts]
    layer = mesh.faces.layers.int.get("part")
    looks = {coat: [new.get(changes.names[part[0][layer]], name) for part, name in zip(parts, chosen)] for coat, new in coats.items()}
    # Pieces that share a colour in one coat only need the wide gutter too.
    before, uv = pack(mesh, parts, list(zip(chosen, *looks.values())) if looks else chosen, width)

    def painted(chosen, plain=()):
        """Returns the original, the texture of the GLB, and the parts whose colour is wrong in one of them."""
        colours = [swatches[name] for name in chosen]
        whole = paint(parts, before, uv, lab, colours, flat, plain)
        final = [to_srgb(spread(*whole)), to_srgb(spread(*shrink(*whole, width)))]
        wrong = []
        for result in map(to_lab, final):
            sides = ((side, part, name, colour) for part, name, colour in zip(parts, chosen, colours) for side in find_sides(part))
            distances = [(np.linalg.norm(side_colour(side, uv, result) - colour), part, name) for side, part, name, colour in sides]
            wrong += [off for off in distances if off[0] > COLOUR_LIMIT]
        return final, wrong

    def finished(chosen):
        final, wrong = painted(chosen)
        if wrong and changes:
            # These parts are too small to show their grain: a few texels would change their colour.
            final, wrong = painted(chosen, {face for _, part, _ in wrong for face in part})
        if wrong:
            distance, _, name = wrong[0]
            raise Rejected(f"a side is {distance:.1f} away from {name}, over the limit of {COLOUR_LIMIT}")
        return final

    original, embedded = finished(chosen)
    painted_coats = {coat: finished(look) for coat, look in looks.items()}
    mesh.loops.layers.uv.remove(before)
    return len(parts), (original, embedded, painted_coats)


def remove(files):
    for file in files:
        file.unlink(missing_ok=True)


def main():
    options = argparse.ArgumentParser()
    options.add_argument("--root", type=Path, default=Path(__file__).parent.parent)
    options = options.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])

    def read(path):
        try:
            return tomllib.loads((options.root / path).read_text())
        except FileNotFoundError:
            raise FileNotFoundError(f"{path} not found") from None

    palette = read("style/palette.toml")["colours"]
    characters = {path.stem for path in (options.root / "recipes/meshes").glob("*.toml") if "height_m" in tomllib.loads(path.read_text())}
    sources = [path for path in sorted((options.root / "models").glob("*.glb")) if path.stem not in characters]
    failures = 0
    for source in sources:
        target = options.root / "models/clean" / source.name
        files = [target, light_copy(target), target.with_suffix(".png")]
        remove(files)
        try:
            recipe = read(f"recipes/meshes/{source.stem}.toml")
            for coat in recipe.get("coats", []):
                if coat_file(source, coat).with_suffix(".glb").exists():
                    raise Rejected(f"the coat {coat} has the name of the model {source.stem}-{coat}")
                files.append(coat_file(target, coat))
            remove(files)
            expected = read(f"recipes/concepts/{source.stem}.toml")["colours"]
            print(f"{source.name}: {clean(source, target, recipe, expected, palette)}")
        except (Rejected, FileNotFoundError, KeyError, RuntimeError) as error:
            failures += 1
            # The light copy can fail after the others are written.
            remove(files)
            reason = f"the recipe has no {error}" if isinstance(error, KeyError) else error
            print(f"{source.name}: FAILED: {reason}")
    print(f"clean-meshes: {len(sources)} mesh(es), {failures} problem(s)")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
