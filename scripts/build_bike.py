"""Builds the bikes of the player from shapes, into models/clean/. Runs inside Blender: `just meshes`.

`bike/` holds the shapes of the first one, and `trail/`, `scooter/`, `giant/`, `keke/` and `cargo/` what differs on
the others. No service made these models, so nothing of them needs cleaning.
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
from bike import places as town_places
from bike.body import body
from bike.engine import engine, feet
from bike.front import front
from bike.kit import SHEET, SKIN, Kit
from bike.rolling import brakes, chain, shocks, swingarm, wheels
from cargo import places as cargo_places
from cargo.body import body as cargo_body
from cargo.front import front as cargo_front
from cargo.rolling import rolling as cargo_rolling
from giant import places as giant_places
from giant.body import body as giant_body
from giant.engine import power as giant_power
from giant.front import front as giant_front
from giant.rolling import rolling as giant_rolling
from keke import places as keke_places
from keke.cab import cab as keke_cab
from keke.front import front as keke_front
from keke.rolling import rolling as keke_rolling
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from scooter import places as scooter_places
from scooter.body import body as scooter_body
from scooter.engine import power as scooter_power
from scooter.front import front as scooter_front
from scooter.rolling import rolling as scooter_rolling
from trail import places as trail_places
from trail.body import body as trail_body
from trail.engine import power as trail_power
from trail.front import front as trail_front
from trail.rolling import rolling as trail_rolling

# Each bike: its file, the places of its parts, and what draws them.
BIKES = (
    ("player-bike", town_places, (body, engine, feet, front, wheels, swingarm, chain, brakes, shocks)),
    ("player-trail", trail_places, (trail_body, trail_power, feet, trail_front, trail_rolling)),
    ("player-scooter", scooter_places, (scooter_body, scooter_power, scooter_front, scooter_rolling)),
    ("player-giant", giant_places, (giant_body, giant_power, feet, giant_front, giant_rolling)),
    ("player-keke", keke_places, (keke_cab, keke_front, keke_rolling)),
    ("player-cargo", cargo_places, (cargo_body, cargo_front, cargo_rolling)),
)

# The texture holds one square for each shade.
SQUARES, PIXELS = 16, 256
# How dark a hidden corner gets, in steps, and how far away something still hides it, in metres.
DARKEST, SHADES, NEAR = 0.52, 5, 0.22
# An edge that turns less than this looks round.
ROUND = math.radians(38)
# How a colour shines: roughness by palette colour. The others are matt.
SHINE = {"sheet_metal": 0.38, "ripe_plantain": 0.30, "bike_red": 0.32, "sky_day": 0.12, "wall_cream": 0.35, "street_lamp": 0.35}
MATT = 0.78
# A hole with shorter edges than this is too small to see, in metres.
SLIVER = 1e-4


def may_be_open(kit, edge):
    """A letter on a plate is one flat face, and a sheet lies on something else. A cut skin loses its thinnest slivers."""
    if any(face[kit.skin] == SKIN for face in edge.link_faces):
        return edge.calc_length() < SLIVER
    return all(face[kit.skin] == SHEET or all(len(it.link_faces) == 1 for it in face.edges) for face in edge.link_faces)


def build(parts, light):
    kit = Kit(light)
    for part in parts:
        part(kit)
    open_edges = sum(len(edge.link_faces) != 2 and not may_be_open(kit, edge) for edge in kit.mesh.edges)
    if open_edges:
        raise SystemExit(f"a part has a hole: {open_edges} edges do not join two faces")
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
# Smooth sheets that share their part with other shapes: the green tail and the lamp cover of the scooter.
GREEN_SHEETS = ("frame", "handlebar")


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
        name, colour = kit.names[face[kit.part]], kit.looks[face[kit.look]][0]
        if face[kit.skin] or name in SHEETS or (name in GREEN_SHEETS and colour == "foliage"):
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


def material(squares, name):
    colours, shine = pictures(squares)
    made = bpy.data.materials.new(name)
    made.use_nodes = True
    nodes, links = made.node_tree.nodes, made.node_tree.links
    surface = next(node for node in nodes if node.type == "BSDF_PRINCIPLED")
    colour, rough, split = nodes.new("ShaderNodeTexImage"), nodes.new("ShaderNodeTexImage"), nodes.new("ShaderNodeSeparateColor")
    colour.image, rough.image = image(name, colours, True), image(f"{name}-shine", shine, False)
    links.new(colour.outputs[0], surface.inputs["Base Color"])
    links.new(rough.outputs[0], split.inputs[0])
    links.new(split.outputs[1], surface.inputs["Roughness"])
    links.new(split.outputs[2], surface.inputs["Metallic"])
    return made


def kit_light(mesh):
    """How the round skins of a cabin take the light, corner by corner."""
    return mesh.loops.layers.float_vector["light"]


def turned(place, light):
    return (place.to_3x3().inverted() @ light).normalized() if light.length > 0.5 else Vector()


def split_parts(kit, squares, chosen, name, places):
    """One object for each part, with its origin where the part turns."""
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    look, objects, where = material(squares, name.removesuffix("-light")), {}, {None: Matrix()}
    for index, part in enumerate(kit.names):
        place = town_places.place_of(part, places.HOLDERS, places.UPRIGHT)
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
        lit = [turned(place, loop[kit_light(mesh)]) for face in mesh.faces for loop in face.loops] if any(face[mesh.faces.layers.int["skin"]] for face in mesh.faces) else None
        for old in ("part", "look", "dark", "skin"):
            mesh.faces.layers.int.remove(mesh.faces.layers.int[old])
        for face in mesh.faces:
            face.smooth = True
        for edge in mesh.edges:
            edge.smooth = edge.calc_face_angle(math.pi) < ROUND
        data = bpy.data.meshes.new(part)
        mesh.loops.layers.float_vector.remove(kit_light(mesh))
        mesh.to_mesh(data)
        mesh.free()
        if lit:
            # A place without a light of its own keeps the one that Blender finds.
            data.normals_split_custom_set(lit)
        data.materials.append(look)
        objects[part], where[part] = bpy.data.objects.new(part, data), place
        bpy.context.collection.objects.link(objects[part])
    for part, thing in objects.items():
        holder, _ = places.HOLDERS.get(part, (None, None))
        thing.parent = objects[holder] if holder else root
        thing.matrix_local = where[holder].inverted() @ where[part]
    return root


def write(folder, bike, light, palette):
    name, places, parts = bike
    name += "-light" if light else ""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    kit = build(parts, light)
    squares, chosen = paint(kit, palette)
    split_parts(kit, squares, chosen, name, places)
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
    options.add_argument("--only", choices=[name for name, _, _ in BIKES])
    options = options.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
    palette = tomllib.loads((options.root / "style/palette.toml").read_text())["colours"]
    folder = options.root / "models/clean"
    folder.mkdir(parents=True, exist_ok=True)
    for bike in BIKES:
        if options.only in (None, bike[0]):
            write(folder, bike, False, palette)
            write(folder, bike, True, palette)


if __name__ == "__main__":
    main()
