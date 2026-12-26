"""Tests of scripts/finer_body.py and scripts/rounder_body.py. They run inside Blender: `just mesh-tests`."""

import sys
import unittest
from pathlib import Path

import bmesh
import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "scripts"))
import finer_body
import rounder_body


def ball(cells, size=1.0):
    """A ball whose upper and lower half are two pieces of the picture. All of it follows one bone."""
    mesh = bpy.data.meshes.new("ball")
    shape = bmesh.new()
    bmesh.ops.create_icosphere(shape, subdivisions=cells, radius=size)
    shape.to_mesh(mesh)
    shape.free()
    picture = mesh.uv_layers.new().data
    for face in mesh.polygons:
        for loop, vert in zip(face.loop_indices, face.vertices):
            place = mesh.vertices[vert].co / size
            picture[loop].uv = (0.25 + place.x / 5 + (face.center.z > 0) / 2, 0.5 + place.y / 5)
    thing = bpy.data.objects.new("ball", mesh)
    bpy.context.collection.objects.link(thing)
    thing.vertex_groups.new(name="Head").add(range(len(mesh.vertices)), 1, "REPLACE")
    return thing


def colour_points(thing):
    """For each corner of each triangle, its place on the ball and its place in the picture."""
    mesh = thing.data
    places = np.array([mesh.vertices[loop.vertex_index].co for loop in mesh.loops])
    return places, np.array([loop.uv for loop in mesh.uv_layers.active.data])


class FinerBody(unittest.TestCase):
    def setUp(self):
        bpy.ops.wm.read_factory_settings(use_empty=True)

    def test_a_detailed_model_of_another_size_lies_on_the_body(self):
        body, detailed = ball(3), ball(5, size=1.7)
        self.assertLess(finer_body.lay_on(detailed, body), 0.02)

    def test_each_place_keeps_its_place_in_the_picture(self):
        body, detailed = ball(3), ball(4)
        finer_body.share_layout(detailed, body)
        places, uv = colour_points(body)
        fine_places, fine_uv = colour_points(detailed)
        # A corner that both balls have shows the same place of the picture, on one side of a seam or the other.
        shared = 0
        for place, its in zip(fine_places, fine_uv):
            here = np.linalg.norm(places - place, axis=1) < 1e-4
            if here.any():
                shared += 1
                self.assertLess(np.linalg.norm(uv[here] - its, axis=1).min(), 0.02)
        self.assertGreater(shared, 500)


class RounderBody(unittest.TestCase):
    def setUp(self):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.body = ball(2)
        self.before = rounder_body.shape_of(self.body)
        self.after = self.before.rounder()

    def test_a_ball_gets_rounder(self):
        middles = [np.linalg.norm(shape.corners[shape.faces].mean(axis=1), axis=1) for shape in (self.before, self.after)]
        self.assertEqual(len(self.after.faces), 4 * len(self.before.faces))
        self.assertLess(1 - middles[1].min(), 0.4 * (1 - middles[0].min()))

    def test_no_gap_opens(self):
        faces = self.after.faces
        edges = np.sort(np.stack([faces, np.roll(faces, -1, axis=1)], axis=2).reshape(-1, 2), axis=1)
        self.assertEqual(set(np.unique(edges, axis=0, return_counts=True)[1]), {2})

    def test_the_weights_of_a_new_corner_add_up_to_one(self):
        np.testing.assert_allclose(self.after.weights.sum(axis=1), 1)

    def test_a_box_stays_a_box(self):
        bpy.ops.mesh.primitive_cube_add()
        box = bpy.context.object
        box.vertex_groups.new(name="Head").add(range(8), 1, "REPLACE")
        shape = rounder_body.shape_of(box)
        self.assertEqual(len(shape.rounder().faces), len(shape.faces))


if __name__ == "__main__":
    unittest.main(argv=["finer-body-tests"])
