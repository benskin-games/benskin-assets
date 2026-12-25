"""Cleans the characters of models/ into models/clean/. Runs inside Blender: `just meshes`.

A character is a model whose recipe has a `height_m`. It keeps its skeleton, and its texture keeps
the colours that a person approved. An animal is a character too, on a skeleton of its own. `clean_meshes.py` cleans every other model.
"""

import argparse
import sys
import tomllib
from pathlib import Path

import bmesh
import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from clean_meshes import TEXTURE_LIMIT
from mesh_tools.clips import clean_clip, write_clips
from mesh_tools.colours import to_lab, to_srgb
from mesh_tools.fewer import lighten
from mesh_tools.shape import Rejected
from mesh_tools.skeleton import MOST_BONES, load_character
from mesh_tools.stance import SIDES, open_stance, shoe_direction
from mesh_tools.texture import (
    ORIGINAL_SIZE,
    covered_texels,
    save_original,
    save_small,
    set_texture,
    shrink,
    spread,
    texture_span,
)
from small_files import shrink_glb

# How far the height and the ground may be from the recipe, in metres.
TOLERANCE = 0.01


def check_body(skeleton, body, recipe):
    """Checks the limits of the recipe in the pose of the skeleton, without a clip."""
    triangles = sum(len(face.vertices) - 2 for face in body.data.polygons)
    if triangles > recipe["triangles"]:
        raise Rejected(f"{triangles} triangles, over the limit of {recipe['triangles']}")
    for vert in body.data.vertices:
        weights = [group.weight for group in vert.groups if group.weight > 0]
        if not 1 <= len(weights) <= MOST_BONES:
            raise Rejected(f"a point follows {len(weights)} bones: it must follow 1 to {MOST_BONES}")
    heights = [(body.matrix_world @ vert.co).z for vert in body.data.vertices]
    low, height = min(heights), max(heights) - min(heights)
    if abs(height - recipe["height_m"]) > TOLERANCE:
        raise Rejected(f"{height:.2f} m high, and the recipe says {recipe['height_m']:.2f} m")
    if abs(low) > TOLERANCE:
        raise Rejected(f"the feet are {low:.2f} m above the ground")
    return triangles


def read_texture(image):
    """Returns the colours of an image, in Lab."""
    if tuple(image.size) != (ORIGINAL_SIZE, ORIGINAL_SIZE):
        raise Rejected(f"expected one texture of {ORIGINAL_SIZE} pixels")
    pixels = np.empty(len(image.pixels), np.float32)
    image.pixels.foreach_get(pixels)
    return to_lab(pixels.reshape(ORIGINAL_SIZE, ORIGINAL_SIZE, -1)[..., :3].astype(float))


def clean_texture(body, width, coats):
    """Fills the empty texels with the nearest colour, so that no small size mixes them in.

    Returns the texture of the file and that of each coat, which has the same layout, then the small
    copies of them.
    """
    images = [node.image for node in body.data.materials[0].node_tree.nodes if node.type == "TEX_IMAGE" and node.image]
    if len(images) != 1:
        raise Rejected("expected one texture")
    labs = [read_texture(image) for image in (images[0], *(bpy.data.images.load(str(coat)) for coat in coats))]
    mesh = bmesh.new()
    mesh.from_mesh(body.data)
    bmesh.ops.triangulate(mesh, faces=mesh.faces)
    uv = mesh.loops.layers.uv.active
    known = covered_texels(mesh, uv)
    span = texture_span(mesh, uv)
    mesh.free()
    small = [to_srgb(spread(*shrink(lab, known, width))) for lab in labs]
    set_texture(body, small[0])
    return [to_srgb(spread(lab, known)) for lab in labs], small, span


def light_copy(target):
    """The same character with fewer triangles, for the slowest phones."""
    return target.with_name(f"{target.stem}-light.glb")


def small_coat(target, coat):
    """The texture of a coat at the size of the one that the clean mesh shows, for a game that does not stream."""
    return target.with_name(f"{target.stem}-{coat}-small.png")


def small_texture(target):
    """The texture that the clean mesh and its light copy show."""
    return target.with_name(f"{target.stem}-small.png")


def export(target, texture):
    bpy.ops.export_scene.gltf(
        filepath=str(target),
        export_format="GLB",
        export_extras=True,
        export_animation_mode="NLA_TRACKS",
        export_optimize_animation_size=True,
    )
    shrink_glb(target, texture.name)


def clean(source, target, recipe):
    width = recipe.get("texture", 512)
    if width not in (64, 128, 256, 512, TEXTURE_LIMIT):
        raise Rejected(f"a texture of {width} pixels: it must be a power of two from 64 to {TEXTURE_LIMIT}")
    skeleton, body, actions = load_character(source, recipe.get("skeleton", "person"))
    skeleton.animation_data_clear()
    for bone in skeleton.pose.bones:
        bone.matrix_basis.identity()
    coats = {name: source.with_name(f"{source.stem}-{name}.png") for name in recipe.get("coats", [])}
    for name, path in coats.items():
        if not path.is_file():
            raise Rejected(f"the coat {name} has no file {path.name}")
    triangles = check_body(skeleton, body, recipe)
    originals, small, span = clean_texture(body, width, coats.values())
    stance = recipe.get("stance", "as-made")
    if stance not in ("as-made", "open"):
        raise Rejected(f"no stance is called {stance}: choose as-made or open")
    shoes = {side: shoe_direction(body, side) for side in SIDES} if stance == "open" else None
    clips = {}
    for name, wanted in sorted(recipe["clips"].items()):
        if name not in actions:
            raise Rejected(f"the file has no clip {name}")
        clips[name] = clean_clip(skeleton, name, actions[name], wanted)
        if shoes:
            clips[name] = open_stance(skeleton, clips[name], name, shoes)
    write_clips(skeleton, clips)

    body.name = body.data.name = source.stem
    skeleton.name = skeleton.data.name = f"{source.stem}-skeleton"
    # The game reads it to choose the size that it streams.
    body["texture_span_m"] = span
    target.parent.mkdir(parents=True, exist_ok=True)
    export(target, small_texture(target))
    for path, original in zip([target.with_suffix(".png"), *(target.with_name(coat.name) for coat in coats.values())], originals):
        save_original(path, original)
    for path, texture in zip([small_texture(target), *(small_coat(target, name) for name in coats)], small):
        save_small(path, texture)
    if "light" in recipe:
        triangles = f"{triangles} and {lighten(body, recipe['light'])}"
        export(light_copy(target), small_texture(target))
    return f"{triangles} triangles, {len(clips)} clips, {len(coats)} more coat(s), {target.stat().st_size} bytes, texture over {span} m"


def main():
    options = argparse.ArgumentParser()
    options.add_argument("--root", type=Path, default=Path(__file__).parent.parent)
    options = options.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
    found = failures = 0
    for path in sorted((options.root / "recipes/meshes").glob("*.toml")):
        recipe = tomllib.loads(path.read_text())
        if "height_m" not in recipe:
            continue
        found += 1
        source, target = (options.root / folder / f"{path.stem}.glb" for folder in ("models", "models/clean"))
        coats = [target.with_name(f"{path.stem}-{coat}.png") for coat in recipe.get("coats", [])]
        coats += [small_coat(target, coat) for coat in recipe.get("coats", [])]
        for old in (target, light_copy(target), target.with_suffix(".png"), small_texture(target), *coats):
            old.unlink(missing_ok=True)
        try:
            print(f"{source.name}: {clean(source, target, recipe)}")
        except (Rejected, KeyError, RuntimeError) as error:
            failures += 1
            reason = f"the recipe has no {error}" if isinstance(error, KeyError) else error
            print(f"{source.name}: FAILED: {reason}")
    print(f"clean-characters: {found} character(s), {failures} problem(s)")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
