"""Tests of scripts/mesh_tools/arms.py. They run inside Blender: `just mesh-tests`."""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
# First: it puts the scripts on the path.
from character_helpers import ROOT
from mesh_tools import arms
from mesh_tools.clips import clean_clip
from mesh_tools.skeleton import load_character


class ClearArms(unittest.TestCase):
    """The grandfather wears a wide robe, and runs and rides with his hands beside his hips."""

    @classmethod
    def setUpClass(cls):
        cls.skeleton, body, actions = load_character(ROOT / "models/passenger-grandfather.glb")
        cls.skeleton.animation_data_clear()
        for bone in cls.skeleton.pose.bones:
            bone.matrix_basis.identity()
        cls.arms = arms.Arms(cls.skeleton, body)
        cls.poses, cls.seated = (clean_clip(cls.skeleton, name, actions[name], {"loop": False})[:20] for name in ("run", "ride"))
        cls.clear, cls.swing = arms.clear_arms(cls.arms, cls.poses, "run", False)

    def deepest(self, poses):
        return np.degrees(max(max(self.arms.swings(pose)[0].values()) for pose in poses[::5]))

    def test_his_hands_leave_the_robe(self):
        self.assertGreater(self.deepest(self.poses), 5)
        self.assertLess(self.deepest(self.clear), 0.5)
        self.assertLess(self.swing, arms.MOST)

    def test_only_the_upper_arms_turn(self):
        changed = {name for name in self.poses[0] if self.poses[0][name][1].rotation_difference(self.clear[0][name][1]).angle > 1e-3}
        self.assertEqual(changed, {"mixamorig:LeftArm", "mixamorig:RightArm"})

    def test_whoever_rides_rests_the_hands_on_the_thighs(self):
        rests, _ = arms.clear_arms(self.arms, self.seated, "ride", False)
        # The robe is wide, and a sleeve may touch it.
        self.assertGreater(self.deepest(self.seated), 1.5 * self.deepest(rests))
        self.assertLess(max(map(self.arms.from_the_thighs, rests)), 0.2)

    def test_hands_on_a_handlebar_stay(self):
        self.assertIs(arms.clear_arms(self.arms, self.poses, "steer", True)[0], self.poses)

    def test_a_swing_has_no_jerk(self):
        needed = np.zeros(40)
        needed[20] = 1
        swing = arms.smooth(needed, False)
        self.assertAlmostEqual(swing[20], 1)
        self.assertLess(np.abs(np.diff(swing)).max(), 0.3)
        self.assertEqual(len(swing), 40)


if __name__ == "__main__":
    unittest.main(argv=["arms-tests"])
