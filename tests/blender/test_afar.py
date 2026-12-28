"""Tests of scripts/buildings/afar.py. They run inside Blender."""

import sys
import unittest
from pathlib import Path

import bmesh
import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from mesh_helpers import ROOT

sys.path.insert(0, str(ROOT / "scripts"))
from buildings import BUILDINGS
from buildings.afar import KIND, STEPS, fewer, joined
from small_files import read_glb

# A light copy has 20,000 triangles.
MOST = STEPS[-1]


def corners(path):
    """The lowest and the highest corner of the model in a file, its triangles and the bytes of its picture."""
    description, _ = read_glb(path)
    (mesh,) = description["meshes"]
    (part,) = mesh["primitives"]
    places = description["accessors"][part["attributes"]["POSITION"]]
    pictures = [description["bufferViews"][image["bufferView"]]["byteLength"] for image in description.get("images", [])]
    return np.array(places["min"]), np.array(places["max"]), description["accessors"][part["indices"]]["count"] // 3, pictures


class Files(unittest.TestCase):
    def test_each_building_has_a_copy_with_few_triangles_that_fills_the_same_place(self):
        for name in BUILDINGS:
            if not name.startswith(KIND):
                continue
            low, high, _, _ = corners(ROOT / f"models/{name}-fine.glb")
            low_afar, high_afar, triangles, pictures = corners(ROOT / f"models/{name}-fine-afar.glb")
            self.assertLessEqual(triangles, MOST, name)
            self.assertEqual(len(pictures), 1, f"{name} has a picture of its own")
            # Only thin things reach farther out, such as a rod on a roof.
            self.assertLess(np.abs((high_afar + low_afar - high - low) / 2).max(), 0.6, name)
            self.assertTrue(np.all(high_afar < high + 0.15) and np.all(low_afar > low - 0.15), name)


class Boards(unittest.TestCase):
    def setUp(self):
        bpy.ops.wm.read_factory_settings(use_empty=True)

    def model(self, boxes):
        """A model of upright boxes: for each one, its middle and its size."""
        shape = bmesh.new()
        for middle, size in boxes:
            made = bmesh.ops.create_cube(shape, size=1)
            for vert in made["verts"]:
                vert.co = [m + s * c for m, s, c in zip(middle, size, vert.co)]
        bmesh.ops.triangulate(shape, faces=shape.faces[:])
        mesh = bpy.data.meshes.new("model")
        shape.to_mesh(mesh)
        thing = bpy.data.objects.new("model", mesh)
        bpy.context.scene.collection.objects.link(thing)
        return thing

    def test_the_planks_of_a_wall_become_one_board(self):
        planks = [((0.21 * i, 0, 1), (0.2, 0.02, 2)) for i in range(20)]
        wall = joined(self.model(planks))
        self.assertLess(len(wall.data.polygons), 100)
        points = np.array([v.co for v in wall.data.vertices])
        np.testing.assert_allclose(np.ptp(points, axis=0), (0.21 * 19 + 0.2, 0.02, 2), atol=1e-3)

    def test_the_bars_of_a_fence_stay_apart(self):
        bars = [((0.3 * i, 0, 1), (0.06, 0.06, 2)) for i in range(20)]
        self.assertEqual(len(joined(self.model(bars)).data.polygons), 20 * 12)

    def test_two_walls_that_meet_make_no_board_across_the_corner(self):
        walls = [((0.21 * i, 0, 1), (0.2, 0.02, 2)) for i in range(15)]
        walls += [((-0.1, 0.12 + 0.21 * i, 1), (0.02, 0.2, 2)) for i in range(15)]
        points = np.array([v.co for v in joined(self.model(walls)).data.vertices])
        self.assertFalse(np.any((points[:, 0] > 0.2) & (points[:, 1] > 0.2)))

    def test_a_wire_is_too_thin_to_show(self):
        there = [((0, 0, 1), (1, 1, 2)), ((3, 0, 1), (4, 0.01, 0.01))]
        self.assertEqual(len(joined(self.model(there)).data.polygons), 12)

    def test_a_copy_has_no_more_triangles_than_it_needs(self):
        self.assertLess(len(fewer(joined(self.model([((0, 0, 1), (3, 3, 2))]))).data.polygons), 13)


if __name__ == "__main__":
    unittest.main(argv=["test_afar"], verbosity=2)
