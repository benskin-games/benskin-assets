"""Builds the bike of the player from shapes, into models/clean/. Runs inside Blender: `just meshes`.

`bike/` holds the shapes. No service made this model, so nothing of it needs cleaning.
"""

import argparse
import math
import sys
import tomllib
from pathlib import Path

import bmesh
import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from bike import places
from bike.body import body
from bike.engine import engine, feet
from bike.front import front
from bike.kit import Kit
from bike.rolling import brakes, chain, shocks, swingarm, wheels
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

# The texture holds one square for each shade.
SQUARES, PIXELS = 16, 256
# How dark a hidden corner gets, in steps, and how far away something still hides it, in metres.
DARKEST, SHADES, NEAR = 0.52, 5, 0.22
# An edge that turns less than this looks round.
ROUND = math.radians(38)
# How a colour shines: roughness by palette colour. The others are matt.
SHINE = {"sheet_metal": 0.38, "ripe_plantain": 0.30, "bike_red": 0.32, "sky_day": 0.12, "wall_cream": 0.35, "street_lamp": 0.35}
MATT = 0.78


def build(light):
    kit = Kit(light)
    for part in (body, engine, feet, front, wheels, swingarm, chain, brakes, shocks):
        part(kit)
    kit.mesh.normal_update()
    # The pieces of one face share its shade, or its corners would look torn.
    layer = kit.mesh.faces.layers.int.new("dark")
    for face, dark in zip(kit.mesh.faces, hidden(kit)):
        face[layer] = dark
    bmesh.ops.triangulate(kit.mesh, faces=kit.mesh.faces[:])
    kit.mesh.normal_update()
    return kit


# Large smooth sheets: a dark triangle on one would show.
SHEETS = ("tank", "side_cover_left", "side_cover_right", "mudguard_front", "mudguard_rear", "headlamp_glass")


def hidden(kit):
    """How much of the sky each face sees, in steps from 0, for all of it, to SHADES - 1."""
    tree = BVHTree.FromBMesh(kit.mesh)
    ways = []
    for i in range(24):
        # Even steps over a half ball.
        up, turn = 1 - (i + 0.5) / 24, i * 2.39996
        out = math.sqrt(1 - up * up)
        ways.append((out * math.cos(turn), out * math.sin(turn), up))
    most, found = sum(way[2] for way in ways), []
    for face in kit.mesh.faces:
        if kit.names[face[kit.part]] in SHEETS:
            found.append(0)
            continue
        normal, middle = face.normal, face.calc_center_median()
        one = normal.orthogonal().normalized()
        two = normal.cross(one)
        seen = []
        for spot in (middle, *(middle.lerp(vert.co, 0.7) for vert in face.verts)):
            dark = 0.0
            for x, y, up in ways:
                hit = tree.ray_cast(spot + normal * 0.0015, one * x + two * y + normal * up, NEAR)
                if hit[0] is not None:
                    dark += up * (1 - hit[3] / NEAR)
            seen.append(min(1.0, dark / most * 1.5))
        # A spot inside another shape sees nothing, and nobody sees it.
        outside = [dark for dark in seen if dark < 0.97] or seen
        found.append(round(sum(outside) / len(outside) * (SHADES - 1)))
    return found


def paint(kit, palette):
    """One square of the texture for each colour and shade. Returns the squares, and the square of each face."""
    squares, chosen = {}, []
    layer = kit.mesh.faces.layers.int["dark"]
    for face in kit.mesh.faces:
        dark = face[layer]
        colour, shade = kit.looks[face[kit.look]]
        key = (colour, round(shade * (1 - (1 - DARKEST) * dark / (SHADES - 1)), 2))
        chosen.append(squares.setdefault(key, len(squares)))
    if len(squares) > SQUARES**2:
        raise SystemExit(f"{len(squares)} shades, over the limit of {SQUARES**2}")
    return [(palette[colour], SHINE.get(colour, MATT), shade) for colour, shade in squares], chosen


def pictures(squares):
    """The colours, and how each one shines."""
    side = PIXELS // SQUARES
    colours, shine = np.ones((PIXELS, PIXELS, 4), np.float32), np.ones((PIXELS, PIXELS, 4), np.float32)
    colours[..., :3] = 0.5
    for i, (colour, rough, shade) in enumerate(squares):
        rows, columns = slice(i // SQUARES * side, (i // SQUARES + 1) * side), slice(i % SQUARES * side, (i % SQUARES + 1) * side)
        rgb = np.array([int(colour[at : at + 2], 16) / 255 for at in (1, 3, 5)])
        colours[rows, columns, :3] = np.clip(rgb * shade, 0, 1)
        shine[rows, columns, :3] = (1.0, rough, 0.0)
    return colours, shine


def image(name, pixels, is_colour):
    made = bpy.data.images.new(name, PIXELS, PIXELS, alpha=False)
    made.colorspace_settings.name = "sRGB" if is_colour else "Non-Color"
    made.pixels.foreach_set(pixels.ravel())
    made.pack()
    return made


def material(squares):
    colours, shine = pictures(squares)
    made = bpy.data.materials.new("player-bike")
    made.use_nodes = True
    nodes, links = made.node_tree.nodes, made.node_tree.links
    surface = next(node for node in nodes if node.type == "BSDF_PRINCIPLED")
    colour, rough, split = nodes.new("ShaderNodeTexImage"), nodes.new("ShaderNodeTexImage"), nodes.new("ShaderNodeSeparateColor")
    colour.image, rough.image = image("player-bike", colours, True), image("player-bike-shine", shine, False)
    links.new(colour.outputs[0], surface.inputs["Base Color"])
    links.new(rough.outputs[0], split.inputs[0])
    links.new(split.outputs[1], surface.inputs["Roughness"])
    links.new(split.outputs[2], surface.inputs["Metallic"])
    return made


def split_parts(kit, squares, chosen, name):
    """One object for each part, with its origin where the part turns."""
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    look, objects, where = material(squares), {}, {None: Matrix()}
    for index, part in enumerate(kit.names):
        place = places.place_of(part)
        mesh = kit.mesh.copy()
        mesh.faces.ensure_lookup_table()
        uv = mesh.loops.layers.uv.new("uv")
        for face, square in zip(mesh.faces, chosen):
            middle = Vector(((square % SQUARES + 0.5) / SQUARES, (square // SQUARES + 0.5) / SQUARES))
            for loop, off in zip(face.loops, ((-0.1, -0.1), (0.1, -0.1), (0, 0.1))):
                loop[uv].uv = middle + Vector(off) / SQUARES
        layer = mesh.faces.layers.int["part"]
        bmesh.ops.delete(mesh, geom=[face for face in mesh.faces if face[layer] != index], context="FACES")
        mesh.transform(place.inverted())
        for old in ("part", "look", "dark"):
            mesh.faces.layers.int.remove(mesh.faces.layers.int[old])
        for face in mesh.faces:
            face.smooth = True
        for edge in mesh.edges:
            edge.smooth = edge.calc_face_angle(math.pi) < ROUND
        data = bpy.data.meshes.new(part)
        mesh.to_mesh(data)
        mesh.free()
        data.materials.append(look)
        objects[part], where[part] = bpy.data.objects.new(part, data), place
        bpy.context.collection.objects.link(objects[part])
    for part, thing in objects.items():
        holder, _ = places.HOLDERS.get(part, (None, None))
        thing.parent = objects[holder] if holder else root
        thing.matrix_local = where[holder].inverted() @ where[part]
    return root


def write(folder, name, light, palette):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    kit = build(light)
    open_edges = sum(len(edge.link_faces) != 2 for edge in kit.mesh.edges)
    if open_edges:
        raise SystemExit(f"{name}: a part has a hole: {open_edges} edges do not join two faces")
    squares, chosen = paint(kit, palette)
    split_parts(kit, squares, chosen, name)
    target = folder / f"{name}.glb"
    bpy.ops.export_scene.gltf(filepath=str(target), export_format="GLB", export_animations=False)
    counts = {part: 0 for part in kit.names}
    for face in kit.mesh.faces:
        counts[kit.names[face[kit.part]]] += 1
    print(f"{target.name}: {len(kit.mesh.faces)} triangles, {len(kit.names)} parts, {len(squares)} shades, {target.stat().st_size} bytes")
    print("  " + ", ".join(f"{part} {count}" for part, count in sorted(counts.items(), key=lambda it: -it[1])))


def main():
    options = argparse.ArgumentParser()
    options.add_argument("--root", type=Path, default=Path(__file__).parent.parent)
    options = options.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
    palette = tomllib.loads((options.root / "style/palette.toml").read_text())["colours"]
    folder = options.root / "models/clean"
    folder.mkdir(parents=True, exist_ok=True)
    write(folder, "player-bike", False, palette)
    write(folder, "player-bike-light", True, palette)


if __name__ == "__main__":
    main()
