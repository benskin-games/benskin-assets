"""Tests of the clips in which an animal drinks or plays in water. They run inside Blender: `just mesh-tests`."""

import sys
import tempfile
import unittest
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
from character_helpers import ROOT, copy_person, run
from mesh_tools.clips import joints as joints_of
from mesh_tools.clips import read_poses
from mesh_tools.skeleton import load_character

ANIMALS = ("zebu", "goat", "crossing-dog", "crossing-pig")
HOOVES = [f"{leg}Horselink.{side}" for leg in ("front", "rear") for side in "LR"]


class AnimalsAtWater(unittest.TestCase):
    """The clean files, as the game reads them."""

    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        root = Path(folder.name)
        (root / "recipes/meshes").mkdir(parents=True)
        (root / "models").mkdir()
        for name in ANIMALS:
            copy_person(name, root)
        result = run(root)
        assert result.returncode == 0, result.stdout + result.stderr
        cls.clean = root / "models/clean"

    def play(self, model, clip, step=5):
        """Yields the skeleton, the places of the points and the points of the head, for some poses."""
        skeleton, body, actions = load_character(self.clean / f"{model}.glb", "four-legs")
        muzzle = {body.vertex_groups[name].index for name in ("head", "jaw")}
        of_head = [sum(g.weight for g in vert.groups if g.group in muzzle) > 0.5 for vert in body.data.vertices]
        last = round(actions[clip].frame_range[1])
        for pose in read_poses(skeleton, actions[clip], 0, last)[::step]:
            joints_of(skeleton, pose)
            shown = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
            places = np.array([body.matrix_world @ vert.co for vert in shown.to_mesh().vertices])
            shown.to_mesh_clear()
            yield skeleton, places, np.array(of_head)

    def test_the_muzzle_stays_in_the_water_and_the_hooves_stay_in_place(self):
        for model in ANIMALS:
            muzzles, hooves = [], []
            for skeleton, places, of_head in self.play(model, "drink"):
                muzzles.append(places[of_head][:, 2].min())
                hooves.append([skeleton.matrix_world @ skeleton.pose.bones[name].head for name in HOOVES])
            self.assertLess(max(muzzles), 0.0, model)
            self.assertGreater(min(muzzles), -0.07, model)
            self.assertLess(np.ptp(np.array(hooves), axis=0).max(), 0.03, model)

    def test_the_pig_rolls_on_its_back_and_stands_up_again(self):
        spines, lowest = [], []
        for skeleton, places, _ in self.play("crossing-pig", "wallow"):
            bone = skeleton.pose.bones["spine2"]
            turned = bone.matrix @ bone.bone.matrix_local.inverted()
            spines.append((skeleton.matrix_world.to_3x3() @ turned.to_3x3() @ Vector((0, 0, 1))).normalized().z)
            lowest.append(places[:, 2].min())
        self.assertGreater(spines[0], 0.9)
        self.assertGreater(spines[-1], 0.9)
        self.assertLess(min(spines), -0.8)
        self.assertLess(max(lowest), 0.03)


if __name__ == "__main__":
    unittest.main(argv=["test_animals_at_water"])
