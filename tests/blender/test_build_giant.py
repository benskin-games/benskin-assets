"""Tests of the giant bike for six clients that scripts/build_bike.py makes. They run inside Blender."""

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
from bike.places import STEER_UP
from giant.places import FRONT_AXLE, HOLDERS, REAR_AXLE, SWING_AT, WHEEL
from mathutils import Matrix

FILES = ("player-giant", "player-giant-light")
# How far each wheel goes up from its place at rest, in metres.
FRONT_TRAVEL, REAR_TRAVEL = 0.08, 0.05
# Where the first and the last of the six clients sit, and how high.
CLIENTS = np.linspace(0.500, 1.880, 6)
SEAT = 0.838


class BuiltGiant(unittest.TestCase):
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
        return trail.BuiltTrail.touching(self, "player-giant", moved, place)

    def test_it_has_the_parts_of_the_other_bike(self):
        for name in FILES:
            self.assertEqual(self.bikes[name].keys(), self.bikes["player-bike"].keys())

    def test_each_part_hangs_on_its_holder(self):
        for file in FILES:
            for name, part in self.bikes[file].items():
                holder, at = HOLDERS.get(name, (None, None))
                self.assertEqual(part["holder"], holder or file, name)
                if at is not None:
                    np.testing.assert_allclose(part["at"], at, atol=1e-3, err_msg=name)

    def test_it_is_as_long_as_on_the_picture(self):
        for name in FILES:
            points = np.concatenate([part["points"] for part in self.bikes[name].values()])
            self.assertAlmostEqual(np.ptp(points[:, 0]), 3.2, delta=0.06)

    def test_the_driver_sits_as_on_the_other_bike(self):
        whole, giant = self.bikes["player-bike"], self.bikes["player-giant"]
        for name in ("handlebar", "dials", "engine", "fork_lower"):
            np.testing.assert_allclose(giant[name]["points"], whole[name]["points"], atol=1e-4, err_msg=name)
        known, seat = (bike["seat"]["points"] for bike in (whole, giant))
        for x in (0.10, 0.20):
            highs = [near[np.abs(near[:, 0] - x) < 0.06][:, 2].max() for near in (known, seat)]
            self.assertAlmostEqual(*highs, delta=0.005)

    def test_six_clients_find_a_flat_seat_and_a_board_for_each_foot(self):
        seat = self.bikes["player-giant"]["seat"]["points"]
        flat = seat[(seat[:, 0] > CLIENTS[0] - 0.08) & (seat[:, 0] < CLIENTS[-1])]
        for x in CLIENTS:
            near = flat[np.abs(flat[:, 0] - x) < 0.20]
            self.assertAlmostEqual(near[:, 2].max(), SEAT, delta=0.012)
        for file in FILES:
            for side in ("left", "right"):
                board = self.bikes[file][f"guard_{side}"]["points"]
                board = board[np.abs(board[:, 2] - 0.370) < 0.012]
                self.assertLess(board[:, 0].min(), CLIENTS[0] - 0.10)
                self.assertGreater(board[:, 0].max(), CLIENTS[-1] - 0.10)

    def test_its_wheels_stand_on_the_ground(self):
        for name in FILES:
            parts = self.bikes[name]
            for end, axle in (("front", FRONT_AXLE), ("rear", REAR_AXLE)):
                self.assertAlmostEqual(parts[f"tyre_{end}"]["points"][:, 2].min(), 0, delta=0.006)
                away = parts[f"tyre_{end}"]["points"] - np.array(axle)
                self.assertAlmostEqual(np.hypot(away[:, 0], away[:, 2]).max(), WHEEL, delta=0.008)
            self.assertGreater(min(part["points"][:, 2].min() for part in parts.values()), -0.006)

    def test_the_front_wheel_goes_up_without_touching_anything(self):
        place = Matrix.Translation(STEER_UP * (FRONT_TRAVEL / STEER_UP.z))
        self.assertEqual(self.touching(("tyre_front", "wheel_front"), place) - {"mudguard_front"}, set())

    def test_the_rear_wheel_goes_up_without_touching_anything(self):
        arm = REAR_AXLE - SWING_AT
        angle = np.arcsin((arm.z + REAR_TRAVEL) / arm.length) - np.arcsin(arm.z / arm.length)
        around = Matrix.Translation(SWING_AT) @ Matrix.Rotation(-angle, 4, "Y") @ Matrix.Translation(-SWING_AT)
        self.assertAlmostEqual((around @ REAR_AXLE).z, REAR_AXLE.z + REAR_TRAVEL, places=4)
        for place in (Matrix(), around):
            self.assertEqual(self.touching(("tyre_rear", "wheel_rear"), place), set())

    def test_each_file_respects_its_limit(self):
        for name, limit in zip(FILES, (40_000, 6_200)):
            self.assertLessEqual(sum(part["triangles"] for part in self.bikes[name].values()), limit, name)


if __name__ == "__main__":
    unittest.main(argv=["mesh-tests"])
