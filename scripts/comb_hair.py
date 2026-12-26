"""Joins the loose hairs of a detailed animal into one solid mane and one solid tuft.

Run it inside Blender: `comb_hair.py -- PLACED.glb COMBED.glb --animal crossing-donkey`. PLACED comes from
`fit_animal.py`. A light body has too few triangles for a thousand hairs. So `bake_body.py --shape COMBED.glb`
and `finer_body.py` take the solid shape, and PLACED gives the colours.
"""

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path

import bmesh
import bpy
import numpy as np
import openvdb

sys.path.insert(0, str(Path(__file__).parent))
from animal_joints import loose_points
from bake_body import join_corners, load, only, points

# The size of a cell, in metres.
CELL = 0.002
# Gaps up to twice this wide close, and what is thinner than twice this goes away, in cells.
GAP, THIN = 5, 2
# How many cells around the hair count.
AROUND = 2 * GAP


@dataclass(frozen=True)
class Hair:
    """A place with hair, in metres on the animal in its place."""

    # The most to each side.
    wide: float
    # From where to where along `y`, and the line under the hair, as `y` and `z`. It is empty for hair above `floor`.
    line: tuple
    # The lowest and the highest place.
    floor: float
    roof: float


HAIR = {
    "crossing-donkey": (
        Hair(0.034, ((-0.66, 1.06), (-0.60, 1.082), (-0.47, 1.098), (-0.40, 1.092), (-0.28, 1.052), (-0.07, 0.945)), 0.9, 1.2),
        Hair(0.06, ((0.63, 0.0), (0.80, 0.0)), 0.08, 0.45),
    )
}


def cells(places, faces, wide):
    """The distance to the surface, in cells, positive outside."""
    return openvdb.FloatGrid.createLevelSetFromPolygons(places, triangles=faces, transform=openvdb.createLinearTransform(CELL), halfWidth=wide)


def all_triangles(faces, quads):
    return np.concatenate([faces, quads[:, [0, 1, 2]], quads[:, [0, 2, 3]]]).astype(np.uint32)


def grown(full, by):
    """Adds each cell that is at most `by` cells away from a full one."""
    wide = np.pad(full, by)
    found = np.zeros_like(full)
    steps = range(-by, by + 1)
    for right, back, up in ((i, j, k) for i in steps for j in steps for k in steps if i * i + j * j + k * k <= by * by):
        found |= wide[tuple(slice(by + step, by + step + size) for step, size in zip((right, back, up), full.shape))]
    return found


def solid(full):
    """Closes the gaps between the hairs, and then takes away the hairs that still stand alone."""
    closed = ~grown(~grown(full, GAP), GAP)
    return grown(~grown(~closed, THIN), THIN)


def soft(full):
    """The share of full cells around each cell."""
    share = full.astype(np.float32)
    for axis in (0, 1, 2) * 2:
        share = (np.roll(share, 1, axis) + share + np.roll(share, -1, axis)) / 3
    return share


def comb(grid, hairs):
    """Puts the solid shape in place of the hair, and leaves the rest of the body alone."""
    for hair in hairs:
        along, under = np.array(hair.line).T
        low = np.floor(np.array([-hair.wide, along[0], hair.floor]) / CELL).astype(int) - AROUND
        high = np.ceil(np.array([hair.wide, along[-1], hair.roof]) / CELL).astype(int) + AROUND
        place = tuple(low.tolist())
        old = np.zeros(high - low, np.float32)
        grid.copyToArray(old, ijk=place)
        new = (1 - 2 * soft(solid(old < 0))) * grid.background
        x, y, z = (np.arange(start, end) * CELL for start, end in zip(low, high))
        inside = (np.abs(x)[:, None, None] < hair.wide) & (z > np.interp(y, along, under)[:, None])[None]
        inside &= ((y > along[0]) & (y < along[-1]))[None, :, None] & ((z > hair.floor) & (z < hair.roof))[None, None]
        grid.copyFromArray(np.where(inside, new, old), ijk=place)


def tidy(shape):
    """Closes the small holes at the edge of the hair, and drops the crumbs beside the body."""
    mesh = bmesh.new()
    mesh.from_mesh(shape)
    bmesh.ops.holes_fill(mesh, edges=[edge for edge in mesh.edges if edge.is_boundary], sides=0)
    crumbs = loose_points(mesh)
    bmesh.ops.delete(mesh, geom=[vert for vert in mesh.verts if vert.index in crumbs], context="VERTS")
    bmesh.ops.triangulate(mesh, faces=mesh.faces)
    mesh.to_mesh(shape)
    mesh.free()


def main():
    options = argparse.ArgumentParser()
    options.add_argument("placed", type=Path)
    options.add_argument("combed", type=Path)
    options.add_argument("--animal", choices=HAIR, required=True)
    options = options.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    detailed, _ = load(options.placed)
    join_corners(detailed)
    detailed.data.calc_loop_triangles()
    faces = np.array([face.vertices for face in detailed.data.loop_triangles], np.uint32)
    grid = cells(points(detailed).astype(np.float32), faces, 4)
    comb(grid, HAIR[options.animal])
    places, faces, quads = grid.convertToPolygons()
    shape = bpy.data.meshes.new("combed")
    shape.from_pydata(places.tolist(), [], all_triangles(faces, quads).tolist())
    shape.materials.append(detailed.data.materials[0])
    tidy(shape)
    detailed.data = shape
    only(detailed)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    for image in list(bpy.data.images):
        # The shape needs a material to be found again, but not its pictures.
        bpy.data.images.remove(image)
    bpy.ops.export_scene.gltf(filepath=str(options.combed), export_format="GLB", use_selection=True)
    print(f"comb-hair: {len(shape.polygons)} triangles")


if __name__ == "__main__":
    main()
