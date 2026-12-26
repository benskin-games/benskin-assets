"""Tests of scripts/mesh_tools/hair.py. They run inside Blender: `just mesh-tests`."""

import sys
import unittest
from pathlib import Path

import bmesh
import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "scripts"))
from mesh_tools import hair
from mesh_tools.shape import Rejected

SKIN, HAIR, WHITE = [45, 15, 20], [8, 2, 2], [85, 0, 0]
RADIUS = 0.12


def head():
    """A ball with black hair above and behind, a brown face in front, `-y`, and white eyes. Its ears are two bumps."""
    mesh = bpy.data.meshes.new("head")
    shape = bmesh.new()
    bmesh.ops.create_icosphere(shape, subdivisions=5, radius=RADIUS)
    for vert in shape.verts:
        if abs(vert.co.x) > 0.95 * RADIUS:
            vert.co.x *= 1.15
    shape.to_mesh(mesh)
    shape.free()
    body = bpy.data.objects.new("head", mesh)
    bpy.context.scene.collection.objects.link(body)
    for name in ("Neck", "Head"):
        body.vertex_groups.new(name=f"mixamorig:{name}")
    body.vertex_groups[hair.HEAD].add(range(len(mesh.vertices)), 1, "REPLACE")
    # The picture has three stripes: skin, hair and the white of an eye.
    picture = np.zeros((4, 40, 3))
    picture[:, :20], picture[:, 20:38], picture[:, 38:] = SKIN, HAIR, WHITE
    layer = mesh.uv_layers.new(name="UVMap").data
    for face in mesh.polygons:
        x, y, z = face.center / RADIUS
        is_eye = y < -0.8 and 0.2 < z < 0.3
        is_hair = z > 0.45 or y > 0.45
        for loop in face.loop_indices:
            layer[loop].uv = (0.97 if is_eye else 0.7 if is_hair else 0.2, 0.5)
    return body, picture


class Hair(unittest.TestCase):
    def setUp(self):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.body, self.picture = head()
        self.before = len(self.body.data.vertices)

    def new_points(self):
        return np.array([vert.co for vert in self.body.data.vertices])[self.before :] / RADIUS

    def test_the_coils_cover_the_hair_and_leave_the_face(self):
        hair.add_hair(self.body, self.picture, "short")
        x, y, z = self.new_points().T
        self.assertGreater(np.count_nonzero(z > 0.8), 100)
        self.assertGreater(np.count_nonzero(y > 0.8), 100)
        self.assertEqual(np.count_nonzero((y < 0.3) & (z < 0.3)), 0)

    def test_the_coils_have_the_colour_of_the_hair_and_a_darker_foot(self):
        faces = len(self.body.data.polygons)
        added = hair.add_hair(self.body, self.picture, "coils")
        mesh = self.body.data
        self.assertEqual(len(mesh.polygons), faces + added)
        loops = [loop for face in list(mesh.polygons)[faces:] for loop in face.loop_indices]
        uv = np.array([mesh.uv_layers.active.data[loop].uv for loop in loops])
        np.testing.assert_allclose(uv[:, 0], 0.7, atol=1e-4)
        shades = np.array([mesh.color_attributes.active_color.data[loop].color[0] for loop in range(len(mesh.loops))])
        self.assertEqual(shades[: 3 * faces].min(), 1)
        self.assertAlmostEqual(shades[loops].min(), hair.SHADE, places=4)

    def test_a_coil_follows_the_bones_of_the_skin_below_it(self):
        self.body.vertex_groups["mixamorig:Neck"].add(range(self.before), 0.4, "REPLACE")
        self.body.vertex_groups[hair.HEAD].add(range(self.before), 0.6, "REPLACE")
        hair.add_hair(self.body, self.picture, "short")
        for vert in list(self.body.data.vertices)[self.before :: 50]:
            weights = {self.body.vertex_groups[it.group].name: round(it.weight, 3) for it in vert.groups}
            self.assertEqual(weights, {"mixamorig:Neck": 0.4, hair.HEAD: 0.6})

    def test_an_earring_hangs_from_each_ear(self):
        hair.add_earrings(self.body, self.picture, "hoops")
        x, y, z = self.new_points().T
        self.assertEqual(np.count_nonzero(x > 0), np.count_nonzero(x < 0))
        self.assertGreater(np.abs(x).min(), 0.9)
        self.assertLess(z.max(), 0.1)

    def test_refuses_a_head_of_one_colour_and_an_unknown_cut(self):
        self.picture[:] = SKIN
        with self.assertRaises(Rejected):
            hair.add_hair(self.body, self.picture, "short")
        with self.assertRaises(Rejected):
            hair.add_hair(self.body, self.picture, "mohawk")


if __name__ == "__main__":
    unittest.main(argv=["hair-tests"])
