"""Tests of the open stance of the men. They run inside Blender: `just mesh-tests`."""

import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
# First: it puts the scripts on the path.
from character_helpers import copy_person, run
from mesh_tools.clips import joints as joints_of
from mesh_tools.clips import read_poses
from mesh_tools.skeleton import load_character

# A thin man whose feet were on one line, and one who already stands wide.
MEN = ("crossing-street-seller", "uniform-corrupt")


def clean(name, stance):
    """The joints of each clip of a person, cleaned with this stance."""
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        (root / "recipes/meshes").mkdir(parents=True)
        (root / "models").mkdir()
        copy_person(name, root)
        recipe = root / f"recipes/meshes/{name}.toml"
        text = recipe.read_text()
        assert 'stance = "open"' in text
        recipe.write_text(text.replace('stance = "open"', f'stance = "{stance}"'))
        result = run(root)
        if result.returncode:
            return result.stdout
        skeleton, _, actions = load_character(root / f"models/clean/{name}.glb")
        bones = [bone.removeprefix("mixamorig:") for bone in skeleton.pose.bones.keys()]
        clips = {}
        for clip, action in actions.items():
            places = np.array([joints_of(skeleton, pose) for pose in read_poses(skeleton, action, 0, round(action.frame_range[1]))])
            clips[clip] = {bone: places[:, i] for i, bone in enumerate(bones)}
        return clips


def apart(joints):
    """The mean distance between the ankles, across the way, as a share of the width of the hips."""
    width = np.linalg.norm(joints["LeftUpLeg"][0] - joints["RightUpLeg"][0])
    return (joints["LeftFoot"] - joints["RightFoot"])[:, 0].mean() / width


class OpenStance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before = {name: clean(name, "as-made") for name in MEN}
        cls.after = {name: clean(name, "open") for name in MEN}

    def each(self, *clips):
        for name in MEN:
            for clip in clips:
                if clip in self.after[name]:
                    with self.subTest(name, clip=clip):
                        yield self.before[name][clip], self.after[name][clip]

    def test_the_feet_are_apart(self):
        for clip, least in (("stand", 1.8), ("walk", 1.35), ("run", 1.0)):
            for _, after in self.each(clip):
                self.assertGreater(apart(after), least - 0.03)

    def test_each_foot_points_further_outwards(self):
        for clip in ("stand", "walk"):
            for side, outside in (("Left", 1), ("Right", -1)):
                for before, after in self.each(clip):
                    way = [(joints[f"{side}ToeBase"] - joints[f"{side}Foot"])[:, 0].mean() * outside for joints in (before, after)]
                    self.assertGreater(way[1], way[0] - 0.001)
        seller = self.after["crossing-street-seller"]["stand"]
        self.assertGreater((seller["LeftToeBase"] - seller["LeftFoot"])[0, 0], 0.04)

    def test_a_step_keeps_its_length_and_its_height(self):
        for side in ("Left", "Right"):
            for before, after in self.each("stand", "walk", "run"):
                moved = after[f"{side}Foot"] - before[f"{side}Foot"]
                self.assertLess(np.ptp(moved, axis=0).max(), 0.01)
                self.assertLess(np.abs(moved[:, 1:]).max(), 0.01)

    def test_the_hips_hardly_go_down(self):
        for before, after in self.each("stand", "walk", "run"):
            self.assertLess(np.abs(after["Hips"] - before["Hips"]).max(), 0.02)

    def test_a_clip_on_a_chair_stays_as_it_was(self):
        before, after = (clips["uniform-corrupt"]["sit"] for clips in (self.before, self.after))
        for bone in before:
            np.testing.assert_allclose(after[bone], before[bone], atol=0.001)

    def test_an_unknown_stance_is_refused(self):
        self.assertIn("no stance is called wide", clean("crossing-street-seller", "wide"))


if __name__ == "__main__":
    unittest.main(argv=["stance-tests"])
