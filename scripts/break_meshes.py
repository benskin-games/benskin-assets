"""Cuts the clean meshes into the pieces that they break into. Runs inside Blender: `just meshes`.

It reads `models/clean/<model>.glb` and writes `models/clean/<model>-broken.glb`, for each recipe
with a `[broken]` table.
"""

import argparse
import random
import sys
import tomllib
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
from mesh_tools.shape import Rejected, check_shape, load

# How many triangles all the pieces may have together, for each one that the recipe allows.
MORE_TRIANGLES = 1.5
# How far the splinters reach from the cut, and how wide they are, in metres.
SHORTEST, LONGEST, WIDTH = 0.02, 0.06, 0.06


class Break:
    """A rough cut across the length. Between two kinks it is flat, so both sides fit together."""

    def __init__(self, at, low, high, chance):
        self.at = at
        steps = max(round((high - low) / WIDTH), 2)
        width = (high - low) / steps
        inner = [low + width * (step + chance.uniform(-0.25, 0.25)) for step in range(1, steps)]
        self.kinks = [low, *inner, high]
        self.reach = [(-1) ** i * chance.uniform(SHORTEST, LONGEST) for i in range(len(self.kinks))]

    def offset(self, y):
        return float(np.interp(y, self.kinks, self.reach)) + self.at

    def bend(self, mesh, sign):
        """Moves the points so that the rough cut becomes the plane x = 0, or moves them back."""
        for vert in mesh.verts:
            vert.co.x += sign * self.offset(vert.co.y)

    def prepare(self, mesh):
        """Adds an edge at each kink, near the cut only: the rest of the shape needs none."""
        for x in (self.at - LONGEST, self.at + LONGEST):
            slice_faces(mesh, list(mesh.faces), (x, 0, 0), (1, 0, 0))
        for kink in self.kinks[1:-1]:
            near = [face for face in mesh.faces if abs(face.calc_center_bounds().x - self.at) < LONGEST]
            slice_faces(mesh, near, (0, kink, 0), (0, 1, 0))

    def keep(self, mesh, side, inside):
        """Deletes what is on the other side of the cut, and closes the holes with the inside."""
        self.bend(mesh, -1)
        slice_faces(mesh, list(mesh.faces), (0, 0, 0), (1, 0, 0), clear_inner=side > 0, clear_outer=side < 0)
        edges = [edge for edge in mesh.edges if len(edge.link_faces) == 1]
        faces = bmesh.ops.holes_fill(mesh, edges=edges)["faces"]
        for face in faces:
            face[inside], face[mesh.faces.layers.int["origin"]] = 1, 0
        for kink in self.kinks[1:-1]:
            slice_faces(mesh, [face for face in mesh.faces if face[inside] and lies_on_cut(face)], (0, kink, 0), (0, 1, 0))
        self.bend(mesh, 1)


def join_slices(mesh, origin):
    """Joins what is left of each face of the intact mesh, so only the cut adds triangles."""
    edges = [edge for edge in mesh.edges if len({face[origin] for face in edge.link_faces}) == 1 and edge.link_faces[0][origin]]
    bmesh.ops.dissolve_edges(mesh, edges=edges, use_verts=False)
    # What stays of the slices is a point in the middle of a straight edge.
    bmesh.ops.dissolve_verts(mesh, verts=[vert for vert in mesh.verts if len(vert.link_edges) == 2])


def lies_on_cut(face):
    return all(abs(vert.co.x) < 1e-5 for vert in face.verts)


def slice_faces(mesh, faces, point, normal, **clear):
    edges = dict.fromkeys(edge for face in faces for edge in face.edges)
    verts = dict.fromkeys(vert for face in faces for vert in face.verts)
    bmesh.ops.bisect_plane(mesh, geom=[*verts, *edges, *faces], dist=1e-6, plane_co=point, plane_no=normal, **clear)


def cut(mesh, places, name):
    """Returns the pieces, from the lowest x to the highest."""
    low, high = (limit(vert.co.y for vert in mesh.verts) for limit in (min, max))
    # A text as the seed gives the same numbers on every computer.
    chance = random.Random(name)
    origin = mesh.faces.layers.int.new("origin")
    for number, face in enumerate(mesh.faces, 1):
        face[origin] = number
    breaks = [Break(at, low, high, chance) for at in places]
    for one in breaks:
        one.prepare(mesh)
    inside = mesh.faces.layers.int.new("inside")
    pieces = []
    for i in range(len(breaks) + 1):
        piece = mesh.copy()
        layer = piece.faces.layers.int["inside"]
        if i > 0:
            breaks[i - 1].keep(piece, 1, layer)
        if i < len(breaks):
            breaks[i].keep(piece, -1, layer)
        if not piece.faces:
            raise Rejected(f"no piece is left beside the cut at {places[min(i, len(places) - 1)]}")
        join_slices(piece, piece.faces.layers.int["origin"])
        bmesh.ops.triangulate(piece, faces=list(piece.faces))
        piece.normal_update()
        pieces.append(piece)
    return pieces


def new_material(colour):
    """Makes the material of the inside: one palette colour, without a texture."""
    srgb = np.array([int(colour[i : i + 2], 16) for i in (1, 3, 5)]) / 255
    material = bpy.data.materials.new("inside")
    material.use_nodes = True
    shader = next(node for node in material.node_tree.nodes if node.type == "BSDF_PRINCIPLED")
    linear = np.where(srgb <= 0.04045, srgb / 12.92, ((srgb + 0.055) / 1.055) ** 2.4)
    shader.inputs["Base Color"].default_value = (*linear, 1)
    shader.inputs["Metallic"].default_value, shader.inputs["Roughness"].default_value = 0, 1
    return material


def break_mesh(source, target, recipe, palette):
    broken = recipe["broken"]
    if not 1 <= len(broken["cuts"]) <= 3 or sorted(set(broken["cuts"])) != broken["cuts"]:
        raise Rejected("expected 1 to 3 cuts, from the lowest to the highest")
    if broken["inside"] not in palette:
        raise Rejected(f"colour {broken['inside']} is not in the palette")
    thing, mesh = load(source)
    pieces = cut(mesh, broken["cuts"], source.stem)
    triangles = sum(check_shape(piece, len(piece.faces)) for piece in pieces)
    limit = int(recipe.get("finer", recipe["triangles"]) * MORE_TRIANGLES)
    if triangles > limit:
        raise Rejected(f"{triangles} triangles in the pieces, over the limit of {limit}")

    root = bpy.data.objects.new(target.stem, None)
    bpy.context.collection.objects.link(root)
    root["texture_span_m"] = thing["texture_span_m"]
    materials = [thing.data.materials[0], new_material(palette[broken["inside"]])]
    for number, piece in enumerate(pieces, 1):
        points = np.array([vert.co for vert in piece.verts])
        # The piece turns around its middle.
        middle = Vector((points.min(axis=0) + points.max(axis=0)) / 2)
        layer = piece.faces.layers.int["inside"]
        for face in piece.faces:
            face.material_index = face[layer]
        for name in ("inside", "origin"):
            piece.faces.layers.int.remove(piece.faces.layers.int[name])
        for vert in piece.verts:
            vert.co -= middle
        data = bpy.data.meshes.new(f"piece_{number}")
        piece.to_mesh(data)
        for material in materials:
            data.materials.append(material)
        part = bpy.data.objects.new(data.name, data)
        part.parent, part.location = root, middle
        bpy.context.collection.objects.link(part)
    bpy.data.objects.remove(thing)
    bpy.ops.export_scene.gltf(filepath=str(target), export_format="GLB", export_animations=False, export_extras=True)
    return f"{len(pieces)} pieces, {triangles} triangles, {target.stat().st_size} bytes"


def main():
    options = argparse.ArgumentParser()
    options.add_argument("--root", type=Path, default=Path(__file__).parent.parent)
    options = options.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
    palette = tomllib.loads((options.root / "style/palette.toml").read_text())["colours"]
    done = failures = 0
    for path in sorted((options.root / "recipes/meshes").glob("*.toml")):
        recipe = tomllib.loads(path.read_text())
        if "broken" not in recipe:
            continue
        done += 1
        source = options.root / f"models/clean/{path.stem}.glb"
        target = source.with_name(f"{path.stem}-broken.glb")
        target.unlink(missing_ok=True)
        try:
            if not source.exists():
                raise Rejected(f"{source.name} is not clean yet")
            print(f"{target.name}: {break_mesh(source, target, recipe, palette)}")
        except (Rejected, KeyError, RuntimeError) as error:
            failures += 1
            reason = f"the recipe has no {error}" if isinstance(error, KeyError) else error
            print(f"{target.name}: FAILED: {reason}")
    print(f"break-meshes: {done} mesh(es), {failures} problem(s)")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
