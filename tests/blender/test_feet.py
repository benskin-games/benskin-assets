"""Tests of the feet of the people: on the ground when they go, and on the step of the bike. They run inside Blender."""

import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
# First: it puts the scripts on the path.
from character_helpers import copy_person, run
from mesh_tools.clips import read_poses
from mesh_tools.ground import Foot
from mesh_tools.seat import CLOSER, RIDE, STEP
from mesh_tools.skeleton import load_character
from mesh_tools.stance import SIDES, UP, bone_of, show

# One sits astride, one sideways, and one has short legs under a wide robe.
PEOPLE = ("passenger-grandfather", "passenger-businesswoman", "passenger-wholesaler")
# The old clips put the hips here, in metres behind the origin.
OLD_SEAT = 0.02


class Seen:
    """What one clip shows: how high each sole is, how far it tilts, and where the joints are."""

    def __init__(self, skeleton, body, action):
        poses = read_poses(skeleton, action, 0, round(action.frame_range[1]))
        skeleton.animation_data.action = None
        feet = {side: Foot(skeleton, body, side) for side in SIDES}
        self.low, self.tilts, self.joints = [], [], []
        for pose in poses:
            show(skeleton, pose)
            self.low.append([foot.lowest() for foot in feet.values()])
            self.tilts.append([np.degrees((foot.turns()[0].to_quaternion() @ UP).angle(UP)) for foot in feet.values()])
            self.joints.append({bone.name: np.array(bone.head) for bone in skeleton.pose.bones})
        self.low, self.tilts = np.array(self.low), np.array(self.tilts)


class Feet(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        root = Path(folder.name)
        (root / "recipes/meshes").mkdir(parents=True)
        (root / "models").mkdir()
        for name in PEOPLE:
            copy_person(name, root)
        result = run(root)
        assert result.returncode == 0, result.stdout + result.stderr
        cls.clips = {}
        for name in PEOPLE:
            skeleton, body, actions = load_character(root / f"models/clean/{name}.glb")
            for clip in ("walk", "run", "wave", RIDE):
                cls.clips[name, clip] = Seen(skeleton, body, actions[clip])

    def each(self, clip):
        for name in PEOPLE:
            with self.subTest(name, clip=clip):
                yield self.clips[name, clip]

    def test_one_foot_is_on_the_ground_at_each_moment_of_a_walk(self):
        for seen in self.each("walk"):
            self.assertLess(np.abs(seen.low.min(axis=1)).max(), 0.008)

    def test_the_foot_that_carries_lies_flat(self):
        for seen in self.each("walk"):
            for side in range(2):
                # In the middle of the step, the other foot is the highest.
                middle = seen.low[:, 1 - side].argmax()
                self.assertLess(seen.tilts[middle, side], 8)

    def test_a_runner_touches_the_ground_and_never_sinks_into_it(self):
        for seen in self.each("run"):
            self.assertGreater(seen.low.min(), -0.008)
            self.assertLess(seen.low.min(axis=0).max(), 0.008)

    def test_both_feet_of_who_stands_are_on_the_ground(self):
        for seen in self.each("wave"):
            self.assertLess(np.abs(seen.low).max(), 0.01)

    def test_a_client_sits_closer_to_the_driver_than_before(self):
        for seen in self.each(RIDE):
            hips = seen.joints[0][bone_of("Hips")][1]
            self.assertLess(hips, OLD_SEAT - CLOSER[0] + 0.03)
            self.assertGreater(hips, OLD_SEAT - CLOSER[1] - 0.03)

    def test_both_soles_lie_flat_on_the_step(self):
        for seen in self.each(RIDE):
            self.assertLess(np.abs(seen.low - STEP.z).max(), 0.012)
            self.assertLess(seen.tilts.max(), 2)

    def test_the_knees_are_in_front_of_the_hips(self):
        seen = self.clips["passenger-grandfather", RIDE]
        for side in SIDES:
            hip, knee, ankle = (seen.joints[0][bone_of(side + part)] for part in ("UpLeg", "Leg", "Foot"))
            # Forward is `-y` in Blender.
            self.assertLess(knee[1], hip[1] - 0.1)
            self.assertLess(ankle[1], hip[1] + 0.05)


if __name__ == "__main__":
    unittest.main(argv=["feet-tests"])
