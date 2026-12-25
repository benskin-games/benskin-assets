"""Takes the flat facets off the shape of an animal, and keeps its pose.

Run it inside Blender: `round_animal.py -- BEFORE.glb SHAPE.glb AFTER.glb [--width 0.05]`.
SHAPE is the detailed shape that a service made from a picture of BEFORE, so it copied the facets.
The body and the thighs get rounder than the head, the feet and the tail, whose bones BEFORE names.
AFTER has no colours yet: a service paints it, and `bake_body.py` puts it on the skeleton.
"""

import argparse
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils.kdtree import KDTree

# The bones of the parts that get round.
ROUND_BONES = ("chest", "spine", "hips", "neck", "clavicle", "frontUpr", "rearUpr", "leg")
# How much less the other parts are smoothed.
OTHERS = 0.3
# Enough faces to be round, and the longest edge that stays, in shares of the length.
FACES, EDGE = 60_000, 0.012
# One step in and one step out: together they smooth a shape and keep its size.
STEP_IN, STEP_OUT = 0.6, -0.605


def load(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    fresh = [thing for thing in bpy.data.objects if thing not in before]
    for thing in fresh:
        if thing.type == "ARMATURE":
            thing.data.pose_position = "REST"
    bpy.context.view_layer.update()
    body = max((thing for thing in fresh if thing.type == "MESH"), key=lambda thing: len(thing.data.polygons))
    return body, np.array([body.matrix_world @ vert.co for vert in body.data.vertices])


def roundness(body):
    """How much each point of the animal belongs to a part that gets round, from 0 to 1."""
    bones = {group.index for group in body.vertex_groups if group.name.startswith(ROUND_BONES)}
    return np.array([sum(group.weight for group in vert.groups if group.group in bones) for vert in body.data.vertices])


def split(mesh, length):
    """Cuts the long edges until the mesh has enough faces to be round."""
    bmesh.ops.remove_doubles(mesh, verts=mesh.verts, dist=1e-5 * length)
    bmesh.ops.triangulate(mesh, faces=mesh.faces)
    while len(mesh.faces) < FACES:
        edges = [edge for edge in mesh.edges if edge.calc_length() > EDGE * length] or mesh.edges
        bmesh.ops.subdivide_edges(mesh, edges=edges, cuts=1, use_grid_fill=True)
        bmesh.ops.triangulate(mesh, faces=mesh.faces)


def move(points, edges, amount):
    """Moves each point towards the middle of its neighbours, or away from it."""
    total = np.zeros_like(points)
    count = np.maximum(np.bincount(edges.ravel(), minlength=len(points)), 1)
    for axis in range(points.shape[1]):
        for one, other in ((0, 1), (1, 0)):
            total[:, axis] += np.bincount(edges[:, one], points[edges[:, other], axis], len(points))
    return points + amount * (total / count[:, None] - points)


def smooth(points, edges, steps):
    for _ in range(steps):
        points = move(move(points, edges, STEP_IN), edges, STEP_OUT)
    return points


def make_round(mesh, places, share, width):
    """Smooths the mesh over `width` metres where `share` says 1, at the nearest of the places."""
    tree = KDTree(len(places))
    for number, place in enumerate(places):
        tree.insert(place, number)
    tree.balance()
    mesh.verts.index_update()
    points = np.array([vert.co for vert in mesh.verts])
    edges = np.array([[vert.index for vert in edge.verts] for edge in mesh.edges])
    mask = np.array([[np.mean([share[number] for _, number, _ in tree.find_n(point, 4)])] for point in points])
    for _ in range(40):
        mask = move(mask, edges, STEP_IN)
    step = np.linalg.norm(points[edges[:, 0]] - points[edges[:, 1]], axis=1).mean()
    much, little = (smooth(points, edges, int(2 * (wide / step) ** 2)) for wide in (width, OTHERS * width))
    for vert, point in zip(mesh.verts, much * mask + little * (1 - mask)):
        vert.co = point
    mesh.normal_update()


def main():
    options = argparse.ArgumentParser()
    options.add_argument("before", type=Path)
    options.add_argument("shape", type=Path)
    options.add_argument("after", type=Path)
    options.add_argument("--width", type=float, default=0.05, help="in shares of the length")
    options = options.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    old, there = load(options.before)
    share = roundness(old)
    shape, here = load(options.shape)
    here = (here - here.min(axis=0)) / np.ptp(here, axis=0) * np.ptp(there, axis=0) + there.min(axis=0)
    length = np.ptp(there, axis=0).max()
    mesh = bmesh.new()
    mesh.from_mesh(shape.data)
    for vert, place in zip(mesh.verts, here):
        vert.co = place
    split(mesh, length)
    make_round(mesh, there, share, options.width * length)
    for thing in list(bpy.data.objects):
        bpy.data.objects.remove(thing)
    body = bpy.data.objects.new(options.after.stem, bpy.data.meshes.new(options.after.stem))
    mesh.to_mesh(body.data)
    mesh.free()
    body.data.shade_smooth()
    bpy.context.collection.objects.link(body)
    bpy.ops.export_scene.gltf(filepath=str(options.after), export_format="GLB")
    print(f"round-animal: {len(body.data.polygons)} faces")


if __name__ == "__main__":
    main()
