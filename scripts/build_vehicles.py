"""Builds the vehicles from shapes, into models/clean/. Runs inside Blender: `just meshes`.

`vehicles/` holds the shapes and the paint. No service made these models. Each vehicle gets three files:
the plain model with its picture, a light copy without one, and a fine model without one. All three
show the same picture.
"""

import argparse
import sys
import tomllib
from pathlib import Path

import bmesh
import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from vehicles import looks
from vehicles.fleet import FLEET
from vehicles.model import KINDS, PLAIN, Vehicle, corner_normals, visible, ways
from vehicles.paint import SQUARE, SQUARES, SIZE, Atlas, Canvas, side_of
from vehicles.picture import paint_all

# How dark a hidden corner of a small thing gets, in steps.
SHADES, NEAR = 4, 0.30


def gather(v):
    """All triangles: corners, normals, part, and what each one shows."""
    kit = v.kit
    before = kit.mesh.faces.layers.int.new("before")
    for i, face in enumerate(kit.mesh.faces):
        face[before] = i
    bmesh.ops.triangulate(kit.mesh, faces=kit.mesh.faces[:])
    kit.mesh.normal_update()
    light = corner_normals(kit.mesh)
    small = {"corners": [], "normals": [], "part": [], "look": [], "before": []}
    for face in kit.mesh.faces:
        if face.calc_area() < 1e-10:
            continue
        small["corners"].append([vert.co for vert in face.verts])
        small["normals"].append(light[face.index])
        small["part"].append(kit.names[face[kit.part]])
        small["look"].append(kit.looks[face[kit.look]])
        small["before"].append(face[before])
    small["corners"] = np.array(small["corners"], np.float64).reshape(-1, 3, 3)
    small["normals"] = np.array(small["normals"], np.float64).reshape(-1, 3, 3)
    return v.triangles(), small


def tree_of(corners):
    points = corners.reshape(-1, 3)
    return BVHTree.FromPolygons([tuple(p) for p in points], [(i, i + 1, i + 2) for i in range(0, len(points), 3)])


def darkness(corners, tree):
    """How hidden each triangle is, from 0 to 1. The ground hides too."""
    all_ways, found = ways(40), []
    for a, b, c in corners:
        a, b, c = Vector(a), Vector(b), Vector(c)
        normal = (b - a).cross(c - a).normalized()
        start, most, dark = (a + b + c) / 3 + normal * 0.002, 0.0, 0.0
        for way in all_ways:
            up = way.dot(normal)
            if up > 0.05:
                most += up
                hit = tree.ray_cast(start, way, NEAR)
                if hit[0] is not None:
                    dark += up * (1 - hit[3] / NEAR)
        found.append(min(1.0, dark / most * 1.3))
    return np.array(found)


def around_the_wheels(small, keep, dark, turns):
    """Gives each ring of a wheel one shade, or its nuts and its holes would draw a star on it."""
    rings = {}
    for at, i in enumerate(keep):
        part = small["part"][i]
        if part in turns:
            x, y, z = small["corners"][i].mean(0) - np.array(turns[part])
            rings.setdefault((part, small["look"][i], round(np.hypot(x, z) / 0.015), round(y / 0.02)), []).append(at)
    dark = dark.copy()
    for ring in rings.values():
        dark[ring] = dark[ring].mean()
    return dark


def even(small, keep, dark):
    """The triangles of one flat piece share one shade, or a row of them looks like the teeth of a saw."""
    pieces = {}
    for at, i in enumerate(keep):
        pieces.setdefault(small["before"][i], []).append(at)
    dark = dark.copy()
    for piece in pieces.values():
        dark[piece] = dark[piece].mean()
    return dark


class Squares:
    """The squares of plain colour, at the foot of the picture."""

    def __init__(self):
        self.known, self.is_full = {}, False

    def at(self, colour, shade, dark):
        key = (colour, round(shade, 2), int(round(dark * (SHADES - 1))))
        if self.is_full and key not in self.known:
            # The next shade of the same colour.
            key = min((it for it in self.known if it[:2] == key[:2]), key=lambda it: abs(it[2] - key[2]))
        number = self.known.setdefault(key, len(self.known))
        if number >= SQUARES * 2 * 8:
            raise SystemExit("too many plain colours")
        return number

    @staticmethod
    def spot(number):
        small = SQUARE // 2
        return np.array(((number % (SQUARES * 4) + 0.5) * small, (number // (SQUARES * 4) + 0.5) * small))


OFF = np.array(((-3, -3), (3, -3), (0, 3)))


def place(v, atlas, squares):
    """The triangles that anybody sees, with their part and their place on the picture."""
    skins, small = gather(v)
    everything = np.concatenate([skin[0] for skin in skins] + [small["corners"]])
    tree, found = tree_of(everything), []
    for points, light, kinds, group, part in skins:
        for i in np.flatnonzero(visible(points, light, tree)):
            plain = PLAIN.get(KINDS[kinds[i]])
            if plain:
                dark = darkness(points[i : i + 1], tree)[0]
                spots = squares.spot(squares.at(*plain, dark)) + OFF
            else:
                way = np.cross(points[i][1] - points[i][0], points[i][2] - points[i][0])
                spots = atlas.spot(group, side_of(way / (np.linalg.norm(way) + 1e-12)), points[i])
            found.append((points[i], light[i], part, spots / SIZE))
    keep = np.flatnonzero(visible(small["corners"], small["normals"], tree))
    shades = around_the_wheels(small, keep, even(small, keep, darkness(small["corners"][keep], tree)), v.turns)
    for i, dark in zip(keep, shades):
        spots = squares.spot(squares.at(*small["look"][i], dark)) + OFF
        found.append((small["corners"][i], small["normals"][i], small["part"][i], spots / SIZE))
    corners, normals, parts, spots = zip(*found)
    return (np.array(corners), np.array(normals), parts, np.array(spots)), tree, skins


def material(name, images):
    made = bpy.data.materials.new(name)
    made.use_nodes = True
    if images:
        nodes, links = made.node_tree.nodes, made.node_tree.links
        surface = next(node for node in nodes if node.type == "BSDF_PRINCIPLED")
        colour, rough, split = nodes.new("ShaderNodeTexImage"), nodes.new("ShaderNodeTexImage"), nodes.new("ShaderNodeSeparateColor")
        colour.image, rough.image = images
        links.new(colour.outputs[0], surface.inputs["Base Color"])
        links.new(rough.outputs[0], split.inputs[0])
        links.new(split.outputs[1], surface.inputs["Roughness"])
        links.new(split.outputs[2], surface.inputs["Metallic"])
    return made


def image(name, pixels, is_colour):
    high, wide = pixels.shape[:2]
    made = bpy.data.images.new(name, wide, high, alpha=False)
    made.colorspace_settings.name = "sRGB" if is_colour else "Non-Color"
    full = np.ones((high, wide, 4), np.float32)
    full[..., :3] = pixels
    made.pixels.foreach_set(full.ravel())
    made.pack()
    return made


def export(path, corners, normals, parts, spots, turns, look):
    """One object for each part, with its origin where the part turns."""
    for other in list(bpy.data.objects):
        bpy.data.objects.remove(other)
    for mesh in list(bpy.data.meshes):
        bpy.data.meshes.remove(mesh)
    root = bpy.data.objects.new(path.stem, None)
    bpy.context.collection.objects.link(root)
    parts = np.array(parts)
    for part in dict.fromkeys(parts):
        chosen = np.flatnonzero(parts == part)
        at = np.array(turns.get(part, (0, 0, 0)))
        # Corners in the same place share a point: the file is smaller, and the game finds round shapes.
        points, order = np.unique(np.round(corners[chosen].reshape(-1, 3) - at, 5), axis=0, return_inverse=True)
        data = bpy.data.meshes.new(part)
        data.from_pydata(points.tolist(), [], order.reshape(-1, 3).tolist())
        uv = data.uv_layers.new(name="uv")
        uv.data.foreach_set("uv", spots[chosen].astype(np.float32).ravel())
        for face in data.polygons:
            face.use_smooth = True
        data.normals_split_custom_set(normals[chosen].reshape(-1, 3).tolist())
        data.materials.append(look)
        thing = bpy.data.objects.new(part, data)
        thing.location = at
        thing.parent = root
        bpy.context.collection.objects.link(thing)
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", export_animations=False, export_materials="EXPORT", export_image_format="AUTO" if look.node_tree.nodes.get("Image Texture") else "NONE")


def build(name, folder, palette):
    maker, limits, coats = FLEET[name]
    models = {}
    squares = Squares()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    fine = Vehicle(2)
    maker(fine)
    boxes = {}
    for points, _, _, group, _ in fine.triangles():
        least, most = points.min((0, 1)), points.max((0, 1))
        if group in boxes:
            least, most = np.minimum(least, boxes[group][0]), np.maximum(most, boxes[group][1])
        boxes[group] = (least, most)
    atlas = Atlas(boxes)
    models["-fine"], tree, skins = place(fine, atlas, squares)
    canvas = Canvas(atlas)
    for group in boxes:
        mine = [skin for skin in skins if skin[3] == group]
        canvas.draw(group, *(np.concatenate([skin[i] for skin in mine]) for i in range(3)))
    # The whole skin chooses the squares: fewer triangles must not change the pictures of the coats.
    for detail, suffix, whole in ((1, "", True), (0, "-light", False), (1, "", False)):
        other = Vehicle(detail, whole)
        maker(other)
        squares.is_full = detail == 1 and not whole
        models[suffix] = place(other, atlas, squares)[0]
    pictures = paint_all(name, canvas, squares, tree, coats, palette)
    folder.mkdir(parents=True, exist_ok=True)
    counts = []
    for suffix, model in models.items():
        limit, count = limits[("-fine", "", "-light").index(suffix)], len(model[0])
        counts.append(count)
        if count > limit:
            print(f"OVER: {name}{suffix} has {count} triangles, over {limit}")
    small, shine = pictures[None]["small"], pictures["shine"]
    with_picture = material(name, (image(name, small, True), image(f"{name}-shine", shine, False)))
    plain = material(f"{name}-plain", None)
    for suffix, model in models.items():
        export(folder / f"{name}{suffix}.glb", *model, fine.turns, plain if suffix else with_picture)
    for coat, picture in pictures.items():
        if coat != "shine":
            looks.save(folder / f"{name}{f'-{coat}' if coat else ''}.png", picture["whole"])
            if coat:
                looks.save(folder / f"{name}-{coat}-small.png", picture["small"])
    low = min(model[0][..., 2].min() for model in models.values())
    print(f"{name}: {counts} triangles, {atlas.scale:.0f} pixels a metre, lowest point {low:.4f} m, {len(squares.known)} squares")


def main():
    options = argparse.ArgumentParser()
    options.add_argument("--root", type=Path, default=Path(__file__).parent.parent)
    options.add_argument("--out", type=Path)
    options.add_argument("--only", default="")
    options = options.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
    palette = tomllib.loads((options.root / "style/palette.toml").read_text())["colours"]
    for name in FLEET:
        if not options.only or name in options.only.split(","):
            build(name, options.out or options.root / "models/clean", palette)


if __name__ == "__main__":
    main()
