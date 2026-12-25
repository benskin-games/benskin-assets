"""Tests of scripts/build_bike.py. They run inside Blender."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import bmesh
import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from mesh_helpers import ROOT

sys.path.insert(0, str(ROOT / "scripts"))
from bike.places import HOLDERS

# The parts of the model `bike`, which the game already finds by name.
KNOWN = {"frame", "guard_front", "guard_left", "guard_right", "handlebar", "headlamp", "headlamp_glass", "mirror_left"}
KNOWN |= {"mirror_right", "mudguard_front", "rack", "seat", "side_cover_left", "side_cover_right", "stand", "tank"}
KNOWN |= {"tyre_front", "tyre_rear", "wheel_front", "wheel_rear"}


def build(root):
    (root / "style").mkdir()
    (root / "style/palette.toml").write_bytes((ROOT / "style/palette.toml").read_bytes())
    command = [bpy.app.binary_path]
    command += ["--background", "--factory-startup", "--python-exit-code", "1", "--python"]
    return subprocess.run([*command, str(ROOT / "scripts/build_bike.py"), "--", "--root", str(root)], capture_output=True, text=True)


class BuiltBike(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        root = Path(folder.name)
        result = build(root)
        assert result.returncode == 0, result.stdout + result.stderr
        cls.bikes = {}
        for name in ("player-bike", "player-bike-light"):
            bpy.ops.wm.read_factory_settings(use_empty=True)
            bpy.ops.import_scene.gltf(filepath=str(root / f"models/clean/{name}.glb"))
            bpy.context.view_layer.update()
            cls.bikes[name] = {thing.name: cls.read(thing) for thing in bpy.context.scene.objects if thing.type == "MESH"}

    @staticmethod
    def read(thing):
        mesh = bmesh.new()
        mesh.from_mesh(thing.data)
        mesh.transform(thing.matrix_world)
        bmesh.ops.remove_doubles(mesh, verts=mesh.verts, dist=1e-6)
        found = {
            "points": np.array([vert.co for vert in mesh.verts]),
            "triangles": len(mesh.faces),
            "at": np.array(thing.matrix_world.translation),
            "holder": thing.parent.name,
        }
        mesh.free()
        return found

    def test_both_have_the_same_parts_in_the_same_places(self):
        whole, light = self.bikes.values()
        self.assertEqual(whole.keys(), light.keys())
        for name in whole:
            self.assertLess(np.abs(whole[name]["at"] - light[name]["at"]).max(), 1e-5, name)

    def test_it_has_every_part_that_the_game_knows(self):
        for parts in self.bikes.values():
            self.assertLessEqual(KNOWN, parts.keys())

    def test_each_part_hangs_on_its_holder(self):
        for file, parts in self.bikes.items():
            for name, part in parts.items():
                holder = HOLDERS.get(name, (None, None))[0]
                self.assertEqual(part["holder"], holder or file, name)

    def test_the_bike_is_two_metres_long_and_stands_on_the_ground(self):
        for parts in self.bikes.values():
            points = np.concatenate([part["points"] for part in parts.values()])
            self.assertAlmostEqual(np.ptp(points[:, 0]), 2, delta=0.03)
            self.assertAlmostEqual(points[:, 2].min(), 0, places=2)

    def test_a_wheel_turns_around_its_axle(self):
        for parts in self.bikes.values():
            for name in ("front", "rear"):
                away = parts[f"tyre_{name}"]["points"] - parts[f"wheel_{name}"]["at"]
                self.assertAlmostEqual(np.hypot(away[:, 0], away[:, 2]).max(), 0.31, delta=0.006)

    def test_each_side_is_on_its_side(self):
        for parts in self.bikes.values():
            for name in ("mirror", "side_cover", "guard", "shock", "indicator_front", "indicator_rear"):
                self.assertLess(parts[f"{name}_left"]["points"][:, 1].max(), 0, name)
                self.assertGreater(parts[f"{name}_right"]["points"][:, 1].min(), 0, name)

    def test_each_file_respects_its_limit(self):
        for (name, parts), limit in zip(self.bikes.items(), (42_000, 6_200)):
            self.assertLessEqual(sum(part["triangles"] for part in parts.values()), limit, name)


if __name__ == "__main__":
    unittest.main(argv=["mesh-tests"])
