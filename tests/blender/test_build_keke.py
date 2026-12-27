"""Tests of the tricycle for passengers that scripts/build_bike.py makes for the player. They run inside Blender."""

import sys
import tempfile
import unittest
from pathlib import Path

import bmesh
import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import test_build_bike as town
import test_build_trail as trail
from mesh_helpers import ROOT

sys.path.insert(0, str(ROOT / "scripts"))
import build_bike
from bike.places import STEER_UP
from keke.cab import cab
from keke.places import APART, BENCH, DRIVER, FLOOR, HOLDERS, LOWER, REAR_AXLE, SEAT, STEER_AT, STOOL, SWING_AT, WHEEL
from mathutils import Matrix

FILES = ("player-keke", "player-keke-light")
# How far each wheel goes up from its place at rest, in metres.
FRONT_TRAVEL, REAR_TRAVEL = 0.06, 0.045
FRONT_WHEEL = ("tyre_front", "wheel_front", "mudguard_front", "fork_lower")


class BuiltKeke(unittest.TestCase):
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
        return trail.BuiltTrail.touching(self, "player-keke", moved, place)

    def test_a_hole_in_the_bodywork_stops_the_build(self):
        def cab_with_a_hole(kit):
            cab(kit)
            skin = [face for face in kit.mesh.faces if face[kit.skin] == build_bike.SKIN]
            bmesh.ops.delete(kit.mesh, geom=[max(skin, key=lambda face: face.calc_area())], context="FACES")

        build_bike.build([cab], light=True)
        with self.assertRaisesRegex(SystemExit, "a part has a hole"):
            build_bike.build([cab_with_a_hole], light=True)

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
            np.testing.assert_allclose(np.ptp(points, axis=0), (2.75, 1.33, 1.75), atol=0.08)

    def test_the_driver_finds_the_grips_where_he_knows_them_but_lower(self):
        whole, keke = (self.bikes[name]["handlebar"]["points"] for name in ("player-bike", "player-keke"))
        for bar in (whole, keke):
            self.assertAlmostEqual(np.abs(bar[:, 1]).max(), 0.392, delta=0.01)
        ends = [bar[np.abs(bar[:, 1]) > 0.36].mean(axis=0) for bar in (whole, keke)]
        np.testing.assert_allclose(ends[1] - ends[0], LOWER, atol=2e-3)

    def test_everybody_has_a_seat(self):
        for name in FILES:
            seat = self.bikes[name]["seat"]["points"]
            for x, low, high in ((DRIVER, 0, STOOL), (BENCH, SEAT - 0.12, SEAT)):
                near = seat[(np.abs(seat[:, 0] - x) < 0.27) & (seat[:, 2] < high + 0.02) & (seat[:, 2] > low)]
                self.assertAlmostEqual(near[:, 2].max(), high, delta=0.012)
            self.assertGreater(np.ptp(seat[:, 1]), 3 * APART)
            floor = self.bikes[name]["frame"]["points"]
            self.assertTrue((np.abs(floor[:, 2] - FLOOR) < 0.016).any())

    def test_its_wheels_stand_on_the_ground(self):
        for name in FILES:
            parts = self.bikes[name]
            for end in ("front", "rear"):
                self.assertAlmostEqual(parts[f"tyre_{end}"]["points"][:, 2].min(), 0, delta=0.006)
                away = parts[f"tyre_{end}"]["points"] - parts[f"wheel_{end}"]["at"]
                self.assertAlmostEqual(np.hypot(away[:, 0], away[:, 2]).max(), WHEEL, delta=0.008)
            self.assertGreater(min(part["points"][:, 2].min() for part in parts.values()), -0.006)

    def test_the_front_wheel_goes_up_and_turns_without_touching_the_body(self):
        around, up = Matrix.Translation(STEER_AT), Matrix.Translation(STEER_UP * (FRONT_TRAVEL / STEER_UP.z))
        for angle in (-0.6, 0.0, 0.6):
            turn = around @ Matrix.Rotation(angle, 4, STEER_UP) @ around.inverted()
            for place in (turn, turn @ up):
                self.assertEqual(self.touching(FRONT_WHEEL, place) & {"frame", "guard_front", "headlamp", "tank"}, set())

    def test_the_handlebar_turns_inside_the_cab(self):
        around = Matrix.Translation(STEER_AT)
        for angle in (-0.6, 0.0, 0.6):
            turn = around @ Matrix.Rotation(angle, 4, STEER_UP) @ around.inverted()
            self.assertEqual(self.touching(("dials", "cables"), turn) & {"tank", "headlamp"}, set())

    def test_the_rear_wheels_go_up_without_touching_the_body(self):
        arm = REAR_AXLE - SWING_AT
        angle = np.arcsin((arm.z + REAR_TRAVEL) / arm.length) - np.arcsin(arm.z / arm.length)
        around = Matrix.Translation(SWING_AT) @ Matrix.Rotation(-angle, 4, "Y") @ Matrix.Translation(-SWING_AT)
        self.assertAlmostEqual((around @ REAR_AXLE).z, REAR_AXLE.z + REAR_TRAVEL, places=4)
        for place in (Matrix(), around):
            self.assertEqual(self.touching(("tyre_rear", "wheel_rear"), place) & {"frame", "mudguard_rear", "engine", "exhaust"}, set())

    def test_each_file_respects_its_limit(self):
        for name, limit in zip(FILES, (40_000, 6_200)):
            self.assertLessEqual(sum(part["triangles"] for part in self.bikes[name].values()), limit, name)


if __name__ == "__main__":
    unittest.main(argv=["mesh-tests"])
