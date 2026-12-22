"""Cleans every mesh of models/ into models/clean/. Runs inside Blender: `just meshes`."""

import argparse
import sys
import tomllib
from collections import defaultdict
from pathlib import Path

import bmesh
import bpy
import numpy as np

TEXTURE_SIZE = 256
# Free texels around each piece of the texture, and samples per texel in each direction.
GUTTER, DETAIL = 3, 8
# Plain distance in CIELAB. People judge with CIEDE2000, and a limit of 5.
COLOUR_LIMIT = 3
# How much darker and lighter than the palette colour the grain may be, in CIELAB lightness.
# Splits in the wood are dark. Light lines are mostly colours that leaked from the next part.
GRAIN_DARKER, GRAIN_LIGHTER = -20, 8
WHITE = np.array([0.95047, 1.0, 1.08883])
TO_XYZ = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750], [0.0193339, 0.1191920, 0.9503041]])


class Rejected(Exception):
    """The mesh breaks a rule, so no clean version is written."""


def to_lab(srgb):
    linear = np.where(srgb <= 0.04045, srgb / 12.92, ((srgb + 0.055) / 1.055) ** 2.4)
    xyz = linear @ TO_XYZ.T / WHITE
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], axis=-1)


def to_srgb(lab):
    y = (lab[..., 0] + 16) / 116
    f = np.stack([y + lab[..., 1] / 500, y, y - lab[..., 2] / 200], axis=-1)
    xyz = np.where(f > 0.206893, f**3, (f - 16 / 116) / 7.787) * WHITE
    linear = np.clip(xyz @ np.linalg.inv(TO_XYZ).T, 0, 1)
    srgb = np.where(linear <= 0.0031308, linear * 12.92, 1.055 * linear ** (1 / 2.4) - 0.055)
    return np.rint(srgb * 255) / 255


def hex_to_srgb(colour):
    return np.array([int(colour[i : i + 2], 16) for i in (1, 3, 5)]) / 255


def load(source):
    """Imports one GLB as a single object, with the vertices of its seams joined again."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source), import_shading="FLAT")
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    if len(meshes) != 1 or len(meshes[0].data.materials) != 1:
        raise Rejected("expected one mesh with one material")
    thing = meshes[0]
    thing.data.transform(thing.matrix_world)
    thing.parent = None
    thing.matrix_world.identity()
    thing.name = thing.data.name = source.stem
    mesh = bmesh.new()
    mesh.from_mesh(thing.data)
    bmesh.ops.remove_doubles(mesh, verts=mesh.verts, dist=max(thing.dimensions) * 1e-5)
    mesh.faces.ensure_lookup_table()
    return thing, mesh


def check_shape(mesh, limit):
    triangles = sum(len(face.verts) - 2 for face in mesh.faces)
    if triangles > limit:
        raise Rejected(f"{triangles} triangles, over the limit of {limit}")
    holes = sum(len(edge.link_faces) != 2 for edge in mesh.edges)
    if holes:
        raise Rejected(f"a part has a hole: {holes} edges do not join two faces")
    return triangles


def resize(mesh, length):
    """Sets the longest horizontal side, and puts the origin on the ground in the centre."""
    points = np.array([vert.co for vert in mesh.verts])
    low, high = points.min(axis=0), points.max(axis=0)
    centre = [(low[0] + high[0]) / 2, (low[1] + high[1]) / 2, low[2]]
    points = (points - centre) * (length / max(high[:2] - low[:2]))
    for vert, point in zip(mesh.verts, points):
        vert.co = point
    return np.ptp(points, axis=0)


def find_parts(mesh):
    """Lists the faces of each part. A part is a group of faces that touch."""
    parts, seen = [], set()
    for first in mesh.faces:
        if first in seen:
            continue
        seen.add(first)
        part = [first]
        for face in part:
            for near in (f for edge in face.edges for f in edge.link_faces if f not in seen):
                seen.add(near)
                part.append(near)
        parts.append(part)
    return parts


def find_sides(part):
    """Groups the faces of a part by the direction they look at: up, down, left..."""
    sides = defaultdict(list)
    for face in part:
        axis = max(range(3), key=lambda i: abs(face.normal[i]))
        sides[axis, face.normal[axis] > 0].append(face)
    return list(sides.values())


def pack(thing, mesh):
    """Moves the pieces of the texture apart, so a small texture does not mix their colours."""
    old = mesh.loops.layers.uv.active
    kept = mesh.loops.layers.uv.new("before")
    for loop in (loop for face in mesh.faces for loop in face.loops):
        loop[kept].uv = loop[old].uv
    mesh.to_mesh(thing.data)
    bpy.context.view_layer.objects.active = thing
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    margin = GUTTER / TEXTURE_SIZE
    bpy.ops.uv.pack_islands(shape_method="AABB", rotate_method="CARDINAL", margin_method="FRACTION", margin=margin)
    bpy.ops.object.mode_set(mode="OBJECT")
    mesh.clear()
    mesh.from_mesh(thing.data)
    mesh.faces.ensure_lookup_table()
    return mesh.loops.layers.uv["before"], mesh.loops.layers.uv[0]


def texels(face, before, after, size):
    """Lists the texels that a triangle covers, and where each one was before packing."""
    a, b, c = (np.array(loop[after].uv) * size - 0.5 for loop in face.loops)
    low = np.maximum(np.floor(np.minimum(np.minimum(a, b), c)), 0).astype(int)
    high = np.minimum(np.ceil(np.maximum(np.maximum(a, b), c)), size - 1).astype(int)
    x, y = (axis.ravel() for axis in np.meshgrid(np.arange(low[0], high[0] + 1), np.arange(low[1], high[1] + 1)))
    area = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    if area == 0:
        return x[:0], y[:0], np.empty((0, 2))
    v = ((x - a[0]) * (c[1] - a[1]) - (y - a[1]) * (c[0] - a[0])) / area
    w = ((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])) / area
    inside = (v >= 0) & (w >= 0) & (v + w <= 1)
    v, w = v[inside], w[inside]
    return x[inside], y[inside], np.stack([1 - v - w, v, w], axis=-1) @ np.array([loop[before].uv for loop in face.loops])


def sample(lab, points):
    limits = np.array(lab.shape[1::-1])
    column, row = np.clip(points * limits, 0, limits - 1).astype(int).T
    return lab[row, column]


def side_colour(side, uv, lab):
    """Returns the median colour of a side, from points spread evenly over its faces."""
    steps = [(i, j, 8 - i - j) for i in range(9) for j in range(9 - i)]
    points = np.concatenate([np.array(steps) / 8 @ np.array([loop[uv].uv for loop in face.loops]) for face in side])
    return np.median(sample(lab, points), axis=0)


def paint(parts, before, after, lab, colours):
    """Paints the small texture: the colour of each part, with the grain of the old texture."""
    size = TEXTURE_SIZE * DETAIL
    total = np.zeros((size, size, 3))
    covered = np.zeros((size, size), bool)
    for part, colour in zip(parts, colours):
        for side in find_sides(part):
            middle = side_colour(side, before, lab)[0]
            for face in side:
                x, y, points = texels(face, before, after, size)
                grain = np.clip(sample(lab, points)[:, 0] - middle, GRAIN_DARKER, GRAIN_LIGHTER)
                total[y, x] = colour + grain[:, None] * [1, 0, 0]
                covered[y, x] = True
    blocks = (TEXTURE_SIZE, DETAIL, TEXTURE_SIZE, DETAIL)
    count = covered.reshape(blocks).sum(axis=(1, 3))
    average = total.reshape(*blocks, 3).sum(axis=(1, 3)) / np.maximum(count, 1)[..., None]
    return spread(average, count > 0)


def spread(image, known):
    """Fills the unused texels from their neighbours, so no edge shows a wrong colour."""
    while not known.all():
        fresh = known.copy()
        for here, there in ((np.s_[1:], np.s_[:-1]), (np.s_[:-1], np.s_[1:]), (np.s_[:, 1:], np.s_[:, :-1]), (np.s_[:, :-1], np.s_[:, 1:])):
            take = known[there] & ~fresh[here]
            image[here][take] = image[there][take]
            fresh[here] |= take
        known = fresh
    return image


def set_texture(thing, srgb, interpolation):
    height, width = srgb.shape[:2]
    image = bpy.data.images.new(thing.name, width, height, alpha=False)
    image.pixels.foreach_set(np.dstack([srgb, np.ones((height, width))]).astype(np.float32).ravel())
    image.pack()
    for node in thing.data.materials[0].node_tree.nodes:
        if node.type == "TEX_IMAGE":
            node.image, node.interpolation, node.extension = image, interpolation, "EXTEND"


def clean(source, target, recipe, expected, palette, texture):
    thing, mesh = load(source)
    triangles = check_shape(mesh, recipe["triangles"])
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

    before = uv
    if texture == "grain":
        before, uv = pack(thing, mesh)
    mesh.normal_update()

    names = list(palette)
    swatches = to_lab(np.array([hex_to_srgb(palette[name]) for name in names]))
    parts, chosen = find_parts(mesh), []
    for part in parts:
        votes = defaultdict(float)
        for side in find_sides(part):
            colour = side_colour(side, before, lab)
            nearest = min(expected, key=lambda name: np.linalg.norm(colour - swatches[names.index(name)]))
            votes[nearest] += sum(face.calc_area() for face in side)
        chosen.append(max(votes, key=votes.get))
    colours = [swatches[names.index(name)] for name in chosen]

    if texture == "palette":
        final = to_srgb(swatches[None])
        for part, name in zip(parts, chosen):
            for loop in (loop for face in part for loop in face.loops):
                loop[uv].uv = ((names.index(name) + 0.5) / len(names), 0.5)
    else:
        final = to_srgb(paint(parts, before, uv, lab, colours))
    for part, name, colour in zip(parts, chosen, colours):
        for side in find_sides(part):
            distance = np.linalg.norm(side_colour(side, uv, to_lab(final)) - colour)
            if distance > COLOUR_LIMIT:
                raise Rejected(f"a side is {distance:.1f} away from {name}, over the limit of {COLOUR_LIMIT}")

    if before != uv:
        mesh.loops.layers.uv.remove(before)
    mesh.to_mesh(thing.data)
    set_texture(thing, final, "Closest" if texture == "palette" else "Linear")
    target.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(target), export_format="GLB", export_animations=False)
    sides = " x ".join(f"{side:.2f}" for side in size)
    return f"{triangles} triangles, {len(parts)} parts, {sides} m, {target.stat().st_size} bytes"


def main():
    options = argparse.ArgumentParser()
    options.add_argument("--root", type=Path, default=Path(__file__).parent.parent)
    options.add_argument("--texture", choices=("grain", "palette"), default="grain")
    options = options.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
    read = lambda path: tomllib.loads((options.root / path).read_text())
    palette = read("style/palette.toml")["colours"]
    sources = sorted((options.root / "models").glob("*.glb"))
    failures = 0
    for source in sources:
        target = options.root / "models/clean" / source.name
        target.unlink(missing_ok=True)
        try:
            recipe = read(f"recipes/meshes/{source.stem}.toml")
            expected = read(f"recipes/concepts/{source.stem}.toml")["colours"]
            print(f"{source.name}: {clean(source, target, recipe, expected, palette, options.texture)}")
        except (Rejected, FileNotFoundError, KeyError, RuntimeError) as error:
            failures += 1
            reason = f"the recipe has no {error}" if isinstance(error, KeyError) else error
            print(f"{source.name}: FAILED: {reason}")
    print(f"clean-meshes: {len(sources)} mesh(es), {failures} problem(s)")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
