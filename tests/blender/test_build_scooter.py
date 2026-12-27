"""Tests of the city scooter that scripts/build_bike.py makes. They run inside Blender."""

import sys
import tempfile
import unittest
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import test_build_bike as town
import test_build_trail as trail
from mesh_helpers import ROOT

sys.path.insert(0, str(ROOT / "scripts"))
from bike.places import STEER_AT, STEER_UP
from mathutils import Matrix
from scooter.places import FLOOR, HOLDERS, REAR_AXLE, SWING_AT, WHEEL

FILES = ("player-scooter", "player-scooter-light")
# How far each wheel goes up from its place at rest, in metres.
FRONT_TRAVEL, REAR_TRAVEL = 0.08, 0.058


class BuiltScooter(unittest.TestCase):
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
            cls.trees[name] = {thing.name: trail.BuiltTrail.shape(thing) for thing in things}

    def touching(self, moved, place):
        """The parts on the springs that these parts touch once they are in another place."""
        return trail.BuiltTrail.touching(self, "player-scooter", moved, place)

    def test_it_has_the_parts_of_the_other_bike(self):
        for name in FILES:
            self.assertEqual(self.bikes[name].keys(), self.bikes["player-bike"].keys())

    def test_each_part_hangs_on_its_holder(self):
        for file in FILES:
            for name, part in self.bikes[file].items():
                self.assertEqual(part["holder"], HOLDERS.get(name, (None, None))[0] or file, name)

    def test_the_driver_finds_grips_and_seat_where_he_knows_them(self):
        whole, scooter = self.bikes["player-bike"], self.bikes["player-scooter"]
        for end in (np.min, np.max):
            known, grips = (end(bike["handlebar"]["points"][:, 1]) for bike in (whole, scooter))
            self.assertAlmostEqual(grips, known, delta=0.01)
        seat = scooter["seat"]["points"]
        for x, high in ((0.25, 0.80), (0.60, 0.84)):
            near = seat[np.abs(seat[:, 0] - x) < 0.05]
            self.assertAlmostEqual(near[:, 2].max(), high, delta=0.01)

    def test_his_feet_stand_on_a_flat_floor(self):
        for name in FILES:
            points = self.bikes[name]["frame"]["points"]
            feet = points[(points[:, 0] > -0.28) & (points[:, 0] < 0.09)]
            self.assertAlmostEqual(feet[:, 2].max(), FLOOR, delta=0.006)
            self.assertGreater(feet[:, 1].max(), 0.19)
            self.assertLess(feet[:, 1].min(), -0.19)

    def test_its_small_wheels_stand_on_the_ground(self):
        for name in FILES:
            parts = self.bikes[name]
            for end in ("front", "rear"):
                self.assertAlmostEqual(parts[f"tyre_{end}"]["points"][:, 2].min(), 0, delta=0.006)
                away = parts[f"tyre_{end}"]["points"] - parts[f"wheel_{end}"]["at"]
                self.assertAlmostEqual(np.hypot(away[:, 0], away[:, 2]).max(), WHEEL, delta=0.008)
            self.assertGreater(min(part["points"][:, 2].min() for part in parts.values()), -0.006)

    def test_the_front_wheel_goes_up_without_touching_anything(self):
        place = Matrix.Translation(STEER_UP * (FRONT_TRAVEL / STEER_UP.z))
        # Its mudguard goes up with it, and must not touch the leg shield either.
        moved = ("tyre_front", "wheel_front", "mudguard_front")
        self.assertEqual(self.touching(moved, place) - {"mudguard_front"}, set())

    def test_the_handlebar_turns_without_touching_anything(self):
        around = Matrix.Translation(STEER_AT)
        for angle in (-0.6, 0.6):
            turn = around @ Matrix.Rotation(angle, 4, STEER_UP) @ around.inverted()
            moved = ("tyre_front", "wheel_front", "mudguard_front", "fork_lower")
            self.assertEqual(self.touching(moved, turn) - {"mudguard_front"}, set())

    def test_the_rear_wheel_goes_up_without_touching_anything(self):
        arm = REAR_AXLE - SWING_AT
        angle = np.arcsin((arm.z + REAR_TRAVEL) / arm.length) - np.arcsin(arm.z / arm.length)
        around = Matrix.Translation(SWING_AT) @ Matrix.Rotation(-angle, 4, "Y") @ Matrix.Translation(-SWING_AT)
        self.assertAlmostEqual((around @ REAR_AXLE).z, REAR_AXLE.z + REAR_TRAVEL, places=4)
        self.assertEqual(self.touching(("tyre_rear", "wheel_rear"), around), set())

    def test_the_rear_wheel_turns_beside_the_engine(self):
        self.assertEqual(self.touching(("tyre_rear", "wheel_rear"), Matrix()), set())

    def test_each_file_respects_its_limit(self):
        for name, limit in zip(FILES, (40_000, 6_200)):
            self.assertLessEqual(sum(part["triangles"] for part in self.bikes[name].values()), limit, name)


if __name__ == "__main__":
    unittest.main(argv=["mesh-tests"])
