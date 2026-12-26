"""Makes the fine copy of a person who has no detailed model: more triangles, on the curves of the body itself.

Run it inside Blender: `rounder_body.py -- BODY.glb AFTER.glb [--times 2]`. It adds no new detail. Cheeks,
sleeves and shoes lose their corners, and the person looks the same. The picture and the skeleton stay.
"""

import argparse
import math
import sys
from dataclasses import dataclass
from pathlib import Path

import bmesh
import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from bake_body import load, points
from finer_body import save

# The file splits its corners where the picture has a seam. Closer than this they are one, in metres.
SAME = 0.00005
# An edge between two sides that differ more than this is a corner that someone made, in degrees.
SHARP = 60
# An edge that bends less than this is flat to the eye, in metres and as a share of its length.
BENT, BENT_SHARE = 0.0002, 0.006
# No new corner lies further from the old edge than this share of its length, nor of the width of its triangle.
MOST_BENT, MOST_OF_THE_WIDTH = 0.16, 0.25
# The light of its two ends differs more than this at a fold: the cosine of 50 degrees.
FOLD = 0.64
# The triangles that replace one, by which of its sides have a new corner. 0 to 2 are its own corners, and
# 3 to 5 the new ones, from its first side on.
PIECES = {
    (0, 0, 0): [(0, 1, 2)],
    (1, 0, 0): [(0, 3, 2), (3, 1, 2)],
    (0, 1, 0): [(1, 4, 0), (4, 2, 0)],
    (0, 0, 1): [(2, 5, 1), (5, 0, 1)],
    (1, 1, 0): [(3, 1, 4), (0, 3, 4), (0, 4, 2)],
    (0, 1, 1): [(4, 2, 5), (1, 4, 5), (1, 5, 0)],
    (1, 0, 1): [(5, 0, 3), (2, 5, 3), (2, 3, 1)],
    (1, 1, 1): [(0, 3, 5), (3, 1, 4), (5, 4, 2), (3, 4, 5)],
}


def straight(ways):
    return ways / np.maximum(np.linalg.norm(ways, axis=-1, keepdims=True), 1e-9)


@dataclass
class Shape:
    """A body as numbers. The light and the picture belong to the three corners of each triangle."""

    corners: np.ndarray
    weights: np.ndarray
    faces: np.ndarray
    light: np.ndarray
    picture: np.ndarray

    def bends(self, edges, which):
        """How far the middle of each edge moves to lie on the curve that the light of its ends asks for."""
        after = np.roll(self.light, -1, axis=1)
        places = self.corners[self.faces]
        ways = np.roll(places, -1, axis=1) - places
        lengths = np.linalg.norm(ways, axis=2)
        # The middle of the side of a curved point-normal triangle.
        bends = after * (ways * after).sum(2, keepdims=True) - self.light * (ways * self.light).sum(2, keepdims=True)
        bends /= 8
        # A fold is no curve: the lips would push through each other.
        bends[(self.light * after).sum(2) < FOLD] = 0
        area = np.linalg.norm(np.cross(ways[:, 0], ways[:, 1]), axis=1, keepdims=True)
        most = np.minimum(MOST_BENT * lengths, MOST_OF_THE_WIDTH * area / np.maximum(lengths.max(1, keepdims=True), 1e-9))
        bends *= np.minimum(1, most / np.maximum(np.linalg.norm(bends, axis=2), 1e-9))[:, :, None]
        # Both triangles of an edge must agree, or a gap opens between them.
        count = np.bincount(which, minlength=len(edges))
        mean = [np.bincount(which, bends.reshape(-1, 3)[:, axis], len(edges)) / count for axis in range(3)]
        return np.stack(mean, axis=1)

    def rounder(self):
        """The same body, with a new corner in the middle of each edge that bends."""
        ends = np.stack([self.faces, np.roll(self.faces, -1, axis=1)], axis=2).reshape(-1, 2)
        edges, which = np.unique(np.sort(ends, axis=1), axis=0, return_inverse=True)
        which = which.reshape(-1)
        bends = self.bends(edges, which)
        lengths = np.linalg.norm(self.corners[edges[:, 0]] - self.corners[edges[:, 1]], axis=1)
        bent = np.linalg.norm(bends, axis=1) > np.maximum(BENT, BENT_SHARE * lengths)
        number = np.where(bent, len(self.corners) + np.cumsum(bent) - 1, -1)[which].reshape(-1, 3)

        def middle(values):
            return np.concatenate([values, (values + np.roll(values, -1, axis=1)) / 2], axis=1)

        faces, picture = np.concatenate([self.faces, number], axis=1), middle(self.picture)
        light = straight(middle(self.light))
        parts = [
            (np.flatnonzero(((number >= 0) == np.array(sides, bool)).all(1)), np.array(piece))
            for sides, pieces in PIECES.items()
            for piece in pieces
        ]
        cut = [np.concatenate([values[rows][:, piece] for rows, piece in parts]) for values in (faces, light, picture)]
        one, other = edges[bent].T
        corners = (self.corners[one] + self.corners[other]) / 2 + bends[bent]
        weights = (self.weights[one] + self.weights[other]) / 2
        return Shape(np.concatenate([self.corners, corners]), np.concatenate([self.weights, weights]), *cut)


def shape_of(body):
    """Reads a body, and joins the corners that the seams of its picture split."""
    mesh = body.data
    welded = bmesh.new()
    welded.from_mesh(mesh)
    bmesh.ops.remove_doubles(welded, verts=welded.verts, dist=SAME)
    bmesh.ops.triangulate(welded, faces=welded.faces)
    welded.to_mesh(mesh)
    welded.free()
    if "custom_normal" in mesh.attributes:
        mesh.attributes.remove(mesh.attributes["custom_normal"])
    mesh.shade_smooth()
    mesh.set_sharp_from_angle(angle=math.radians(SHARP))
    weights = np.zeros((len(mesh.vertices), len(body.vertex_groups)))
    for vert in mesh.vertices:
        for group in vert.groups:
            weights[vert.index, group.group] = group.weight
    faces = np.array([face.vertices for face in mesh.polygons])
    light = np.array([corner.vector for corner in mesh.corner_normals]).reshape(-1, 3, 3)
    picture = np.array([loop.uv for loop in mesh.uv_layers.active.data]).reshape(-1, 3, 2)
    return Shape(points(body), weights, faces, light, picture)


def body_of(shape, like):
    """A new body with the bones of this one."""
    mesh = bpy.data.meshes.new("fine")
    mesh.from_pydata(shape.corners.tolist(), [], shape.faces.tolist())
    mesh.uv_layers.new(name="UVMap").data.foreach_set("uv", shape.picture.astype(np.float32).ravel())
    mesh.shade_smooth()
    mesh.normals_split_custom_set(shape.light.reshape(-1, 3))
    fine = bpy.data.objects.new("fine", mesh)
    bpy.context.scene.collection.objects.link(fine)
    for group, column in zip(like.vertex_groups, shape.weights.T):
        ours = fine.vertex_groups.new(name=group.name)
        for vert in np.flatnonzero(column):
            ours.add([int(vert)], float(column[vert]), "REPLACE")
    return fine


def main():
    options = argparse.ArgumentParser()
    options.add_argument("body", type=Path)
    options.add_argument("after", type=Path)
    options.add_argument("--times", type=int, default=2)
    options = options.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    body, skeleton = load(options.body)
    skeleton.data.pose_position = "REST"
    bpy.context.view_layer.update()
    shape = shape_of(body)
    before = len(shape.faces)
    for _ in range(options.times):
        shape = shape.rounder()
    fine = body_of(shape, body)
    save(fine, skeleton, body.name, options.after)
    print(f"rounder-body: {options.after.name}: {before} triangles, now {len(shape.faces)}")


if __name__ == "__main__":
    main()
