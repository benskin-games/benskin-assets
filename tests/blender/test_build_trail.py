"""Tests of the trail bike that scripts/build_bike.py makes. They run inside Blender."""

import sys
import tempfile
import unittest
from pathlib import Path

import bmesh
import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import test_build_bike as town
from mesh_helpers import ROOT

sys.path.insert(0, str(ROOT / "scripts"))
from bike.places import STEER_UP
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from trail.places import FRONT_AXLE, FRONT_WHEEL, HOLDERS, LIFT, REAR_AXLE, REAR_WHEEL, SWING_AT

FILES = ("player-trail", "player-trail-light")
# How far each wheel goes up from its place at rest, in metres.
FRONT_TRAVEL, REAR_TRAVEL = 0.15, 0.12


class BuiltTrail(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        root = Path(folder.name)
        result = town.build(root)
        assert result.returncode == 0, result.stdout + result.stderr
        cls.bikes, cls.trees = {}, {}
        for name in ("player-bike", *FILES):
            bpy.ops.wm.read_factory_settings(use_empty=True)
            bpy.ops.import_scene.gltf(filepath=str(root / f"models/clean/{name}.glb"))
            bpy.context.view_layer.update()
            things = [thing for thing in bpy.context.scene.objects if thing.type == "MESH"]
            cls.bikes[name] = {thing.name: town.BuiltBike.read(thing) for thing in things}
            cls.trees[name] = {thing.name: cls.shape(thing) for thing in things}

    @staticmethod
    def shape(thing):
        """The corners and the triangles of a part, for `touch`."""
        mesh = bmesh.new()
        mesh.from_mesh(thing.data)
        mesh.transform(thing.matrix_world)
        shape = [vert.co.copy() for vert in mesh.verts], [[vert.index for vert in face.verts] for face in mesh.faces]
        mesh.free()
        return shape

    def touching(self, name, moved, place):
        """The parts that hold still and that these parts touch once they are in another place."""
        still = {part: BVHTree.FromPolygons(*shape) for part, shape in self.trees[name].items()}
        found = set()
        for part in moved:
            corners, faces = self.trees[name][part]
            tree = BVHTree.FromPolygons([place @ corner for corner in corners], faces)
            found |= {other for other in FIXED if tree.overlap(still[other])}
        return found

    def test_it_has_the_parts_of_the_other_bike(self):
        for name in FILES:
            self.assertEqual(self.bikes[name].keys(), self.bikes["player-bike"].keys())

    def test_each_part_hangs_on_its_holder(self):
        for file in FILES:
            for name, part in self.bikes[file].items():
                self.assertEqual(part["holder"], HOLDERS.get(name, (None, None))[0] or file, name)

    def test_the_driver_finds_grips_seat_and_footrests_where_he_knows_them(self):
        whole, trail = self.bikes["player-bike"], self.bikes["player-trail"]
        for bike in (whole, trail):
            grips = bike["handlebar"]["points"]
            self.assertAlmostEqual(grips[:, 1].max(), whole["handlebar"]["points"][:, 1].max(), delta=0.04)
            seat = bike["seat"]["points"]
            for x, high in ((0.25, 0.80), (0.60, 0.84)):
                near = seat[np.abs(seat[:, 0] - x) < 0.05]
                self.assertAlmostEqual(near[:, 2].max(), high, delta=0.01)
            rests = bike["frame"]["points"]
            self.assertAlmostEqual(np.abs(rests[:, 1]).max(), 0.251, delta=0.005)

    def test_its_wheels_stand_on_the_ground_below_the_file(self):
        for name in FILES:
            for end, radius in (("front", FRONT_WHEEL), ("rear", REAR_WHEEL)):
                parts = self.bikes[name]
                self.assertAlmostEqual(parts[f"tyre_{end}"]["points"][:, 2].min(), -LIFT, delta=0.006)
                away = parts[f"tyre_{end}"]["points"] - parts[f"wheel_{end}"]["at"]
                self.assertAlmostEqual(np.hypot(away[:, 0], away[:, 2]).max(), radius, delta=0.008)
            lowest = min(part["points"][:, 2].min() for part in self.bikes[name].values())
            self.assertGreater(lowest, -LIFT - 0.006)

    def test_the_front_wheel_goes_up_without_touching_anything(self):
        place = Matrix.Translation(STEER_UP * (FRONT_TRAVEL / STEER_UP.z))
        self.assertEqual(self.touching("player-trail", ("tyre_front", "wheel_front"), place), set())

    def test_the_rear_wheel_goes_up_without_touching_anything(self):
        arm = REAR_AXLE - SWING_AT
        angle = np.arcsin((arm.z + REAR_TRAVEL) / arm.length) - np.arcsin(arm.z / arm.length)
        around = Matrix.Translation(SWING_AT) @ Matrix.Rotation(-angle, 4, "Y") @ Matrix.Translation(-SWING_AT)
        self.assertAlmostEqual((around @ REAR_AXLE).z, REAR_AXLE.z + REAR_TRAVEL, places=4)
        self.assertEqual(self.touching("player-trail", ("tyre_rear",), around), set())

    def test_the_axles_are_as_far_apart_as_the_physics_thinks(self):
        self.assertAlmostEqual((REAR_AXLE - FRONT_AXLE).dot(Vector((1, 0, 0))), 1.3, delta=0.005)

    def test_each_file_respects_its_limit(self):
        for name, limit in zip(FILES, (42_000, 6_200)):
            self.assertLessEqual(sum(part["triangles"] for part in self.bikes[name].values()), limit, name)


# The parts that the springs carry, beside the fork itself.
FIXED = ("frame", "engine", "exhaust", "tank", "seat", "battery", "mudguard_front", "mudguard_rear", "headlamp", "headlamp_glass")
FIXED += ("guard_front", "guard_left", "guard_right", "side_cover_left", "side_cover_right", "tail_lamp", "plate")

if __name__ == "__main__":
    unittest.main(argv=["mesh-tests"])
