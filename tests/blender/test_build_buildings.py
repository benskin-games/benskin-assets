"""Tests of scripts/build_buildings.py. They run inside Blender."""

import importlib
import sys
import unittest
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from mesh_helpers import ROOT

sys.path.insert(0, str(ROOT / "scripts"))
from buildings import BUILDINGS
from buildings.solid import Solid

MOST_TRIANGLES = 75_000


def old_size(name):
    """The lowest and the highest corner of the plain model that the detailed one replaces."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(ROOT / f"models/{name}.glb"))
    points = [
        thing.matrix_world @ v.co for thing in bpy.data.objects if thing.type == "MESH" for v in thing.data.vertices
    ]
    return np.min(points, 0), np.max(points, 0)


class Shapes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.solids = {}
        for name, module in BUILDINGS.items():
            solid = Solid()
            importlib.import_module(f"buildings.{module}").build(solid)
            cls.solids[name] = solid.mesh

    def test_a_building_fills_the_place_of_the_plain_one(self):
        """The game keeps the walls that a bike hits, the doors and the ways of the plain model."""
        for name, mesh in self.solids.items():
            points = np.array([vert.co for vert in mesh.verts])
            for new, old in zip((points.min(0), points.max(0)), old_size(name)):
                self.assertLess(np.abs(new - old).max(), 0.2, f"{name}: {new} instead of {old}")

    def test_nothing_is_below_the_ground(self):
        for name, mesh in self.solids.items():
            self.assertGreater(min(vert.co.z for vert in mesh.verts), -1e-4, name)

    def test_a_building_keeps_to_its_triangles(self):
        for name, mesh in self.solids.items():
            count = sum(len(face.verts) - 2 for face in mesh.faces)
            self.assertLess(count, MOST_TRIANGLES, name)

    def test_no_shape_has_a_hole(self):
        for name, mesh in self.solids.items():
            self.assertEqual(sum(edge.is_boundary for edge in mesh.edges), 0, name)


if __name__ == "__main__":
    unittest.main(argv=["test_build_buildings"], verbosity=2)
