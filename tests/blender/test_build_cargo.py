"""Tests of the tricycle for goods that scripts/build_bike.py makes for the player. They run inside Blender."""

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
from cargo.places import BENCH, EDGE, FLOOR, FRONT, HALF, HOLDERS, LOAD, REAR, REAR_AXLE, SEAT, SWING_AT, WHEEL
from mathutils import Matrix

FILES = ("player-cargo", "player-cargo-light")
# How far the rear axle goes up from its place at rest, in metres.
REAR_TRAVEL = 0.045
FRONT_WHEEL = ("tyre_front", "wheel_front", "mudguard_front", "fork_lower")


class BuiltCargo(unittest.TestCase):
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
        found = trail.BuiltTrail.touching(self, "player-cargo", moved, place)
        rail = trail.BVHTree.FromPolygons(*self.trees["player-cargo"]["rack"])
        for part in moved:
            corners, faces = self.trees["player-cargo"][part]
            tree = trail.BVHTree.FromPolygons([place @ corner for corner in corners], faces)
            found |= {"rack"} if tree.overlap(rail) else set()
        return found

    def test_it_has_the_parts_of_the_other_bike_but_no_stand(self):
        for name in FILES:
            self.assertEqual(self.bikes[name].keys(), self.bikes["player-bike"].keys() - {"stand"})

    def test_each_part_hangs_on_its_holder(self):
        for file in FILES:
            for name, part in self.bikes[file].items():
                holder, at = HOLDERS.get(name, (None, None))
                self.assertEqual(part["holder"], holder or file, name)
                if at is not None:
                    np.testing.assert_allclose(part["at"], at, atol=1e-3, err_msg=name)

    def test_it_is_as_large_as_a_real_one(self):
        for name in FILES:
            points = np.concatenate([part["points"] for part in self.bikes[name].values()])
            np.testing.assert_allclose(np.ptp(points, axis=0), (3.30, 1.36, 1.44), atol=0.06)

    def test_the_driver_finds_everything_where_he_knows_it(self):
        whole, cargo = (self.bikes[name] for name in ("player-bike", "player-cargo"))
        for name in ("handlebar", "engine", "wheel_front", "tyre_front", "tank", "kick_starter"):
            np.testing.assert_allclose(cargo[name]["points"], whole[name]["points"], atol=1e-3, err_msg=name)
        seat = cargo["seat"]["points"]
        under_him = seat[(seat[:, 0] > 0.2) & (seat[:, 0] < 0.4) & (np.abs(seat[:, 1]) < 0.15)]
        self.assertAlmostEqual(under_him[:, 2].max(), 0.80, delta=0.02)

    def test_the_client_has_a_bench_and_the_load_has_room(self):
        for name in FILES:
            seat = self.bikes[name]["seat"]["points"]
            bench = seat[seat[:, 0] > FRONT]
            self.assertAlmostEqual(bench[:, 2].max(), SEAT, delta=0.012)
            self.assertAlmostEqual(np.mean([bench[:, 0].min(), bench[:, 0].max()]), BENCH, delta=0.01)
            for part, thing in self.bikes[name].items():
                x, y, z = thing["points"].T
                inside = (x > LOAD) & (x < REAR - 0.05) & (np.abs(y) < HALF - 0.05) & (z > FLOOR + 0.02) & (z < EDGE)
                self.assertFalse(inside.any(), part)

    def test_its_wheels_stand_on_the_ground(self):
        for name in FILES:
            parts = self.bikes[name]
            for end in ("front", "rear"):
                self.assertAlmostEqual(parts[f"tyre_{end}"]["points"][:, 2].min(), 0, delta=0.008)
            away = parts["tyre_rear"]["points"] - parts["wheel_rear"]["at"]
            self.assertAlmostEqual(np.hypot(away[:, 0], away[:, 2]).max(), WHEEL, delta=0.008)
            self.assertGreater(min(part["points"][:, 2].min() for part in parts.values()), -0.008)

    def test_the_front_wheel_turns_without_touching_the_body(self):
        around = Matrix.Translation(STEER_AT)
        for angle in (-0.6, 0.0, 0.6):
            turn = around @ Matrix.Rotation(angle, 4, STEER_UP) @ around.inverted()
            self.assertEqual(self.touching(FRONT_WHEEL, turn) & {"frame", "guard_front", "engine", "tank"}, set())

    def test_the_rear_axle_goes_up_without_touching_the_box(self):
        arm = REAR_AXLE - SWING_AT
        angle = np.arcsin((arm.z + REAR_TRAVEL) / arm.length) - np.arcsin(arm.z / arm.length)
        around = Matrix.Translation(SWING_AT) @ Matrix.Rotation(-angle, 4, "Y") @ Matrix.Translation(-SWING_AT)
        self.assertAlmostEqual((around @ REAR_AXLE).z, REAR_AXLE.z + REAR_TRAVEL, places=4)
        for place in (Matrix(), around):
            touched = self.touching(("tyre_rear", "wheel_rear"), place)
            self.assertEqual(touched, set())

    def test_each_file_respects_its_limit(self):
        for name, limit in zip(FILES, (40_000, 6_200)):
            self.assertLessEqual(sum(part["triangles"] for part in self.bikes[name].values()), limit, name)


if __name__ == "__main__":
    unittest.main(argv=["mesh-tests"])
