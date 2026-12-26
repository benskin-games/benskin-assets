"""Tests of the fine copy of a person and of their fingers. They run inside Blender: `just mesh-tests`."""

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
# First: it puts the scripts on the path.
from character_helpers import ROOT, copy_person, run
import clean_characters as script
from mesh_tools import fingers
from mesh_tools.skeleton import MOST_BONES, load_character
from small_files import read_glb

NAME = "crossing-football-boy"


def joints(path):
    scene, _ = read_glb(path)
    return [scene["nodes"][node]["name"] for node in scene["skins"][0]["joints"]]


class Skin(unittest.TestCase):
    def test_points_belong_together_when_the_skin_joins_them(self):
        found = fingers.pieces(np.array([0, 1, 2, 5, 6]), np.array([[0, 1], [2, 3], [3, 5], [6, 5]]))
        self.assertEqual(sorted(piece.tolist() for piece in found), [[0, 1], [2], [5, 6]])


class FineCopy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        root = Path(folder.name)
        (root / "recipes/meshes").mkdir(parents=True)
        (root / "models").mkdir()
        copy_person(NAME, root)
        shutil.copy(ROOT / f"models/{NAME}-fine.glb", root / "models")
        result = run(root)
        assert result.returncode == 0, result.stdout + result.stderr
        cls.target = root / f"models/clean/{NAME}.glb"
        cls.skeleton, cls.body, cls.actions = load_character(cls.target)
        cls.fine = script.load_fine(cls.target, cls.skeleton)

    def test_the_copies_fit_the_same_skeleton(self):
        """The game changes the shape and keeps the bones, so each file must count them in the same order."""
        plain = joints(self.target)
        self.assertEqual(joints(script.fine_copy(self.target)), plain)
        light = joints(script.light_copy(self.target))
        self.assertEqual(plain[: len(light)], light)
        self.assertEqual(sorted(plain[len(light) :]), sorted(fingers.finger_bones()))

    def test_a_point_follows_few_bones_and_all_of_them(self):
        for body in (self.body, self.fine):
            weights = [[group.weight for group in vert.groups if group.weight > 0] for vert in body.data.vertices]
            self.assertLessEqual(max(map(len, weights)), MOST_BONES)
            np.testing.assert_allclose([sum(its) for its in weights], 1, atol=0.01)

    def test_each_finger_bends_alone_and_towards_the_palm(self):
        for side in fingers.SIDES:
            for digit in fingers.FINGERS:
                name = f"mixamorig:{side}Hand{digit}"
                moved = self.bend(name)
                its = self.follows(f"{name}3") > 0.9
                rest = sum(self.follows(f"{name}{number}") for number in (1, 2, 3)) == 0
                self.assertGreater(np.count_nonzero(its), 10, name)
                # In the pose of the skeleton, the palm looks down.
                self.assertLess(moved[its, 2].mean(), -0.01, name)
                self.assertLess(np.abs(moved[rest]).max(), 1e-5, name)

    def test_the_hands_move_in_a_walk(self):
        kinds = {tuple(round(angle) for angle in kind[0]) for kind in fingers.HANDS["walk"] + fingers.HANDS["run"]}
        self.assertEqual(len(kinds), 2)
        turned = {name: self.finger_turn(name) for name in ("walk", "run")}
        self.assertGreater(turned["walk"], 5)
        self.assertGreater(turned["run"], turned["walk"] + 20)

    def places(self):
        bpy.context.view_layer.update()
        shown = self.fine.evaluated_get(bpy.context.evaluated_depsgraph_get())
        return np.array([shown.matrix_world @ vert.co for vert in shown.data.vertices])

    def follows(self, bone):
        number = self.fine.vertex_groups[bone].index
        return np.array([sum(group.weight for group in vert.groups if group.group == number) for vert in self.fine.data.vertices])

    def rest(self):
        self.skeleton.animation_data_clear()
        for bone in self.skeleton.pose.bones:
            bone.rotation_mode = "QUATERNION"
            bone.matrix_basis.identity()

    def bend(self, name):
        """How far each point goes when one finger closes."""
        self.rest()
        before = self.places()
        side = name.removeprefix("mixamorig:").split("Hand")[0]
        hand = fingers.Hand.__new__(fingers.Hand)
        hand.group, hand.palm, hand.thumbwards = f"mixamorig:{side}Hand", np.array([0, 0, -1.0]), np.array([0, -1.0, 0])
        for number in (1, 2, 3):
            bone = self.skeleton.pose.bones[f"{name}{number}"]
            bone.rotation_quaternion = fingers.bend(self.skeleton, hand, name.split("Hand")[1], number, 50)
        return self.places() - before

    def finger_turn(self, clip):
        """How far the middle finger is closed at the start of a clip, in degrees."""
        self.rest()
        self.skeleton.animation_data_create()
        self.skeleton.animation_data.action = self.actions[clip]
        bpy.context.scene.frame_set(0)
        bones = [self.skeleton.pose.bones[f"mixamorig:LeftHandMiddle{number}"] for number in (1, 2, 3)]
        return sum(np.degrees(bone.matrix_basis.to_quaternion().angle) for bone in bones)


if __name__ == "__main__":
    unittest.main(argv=["fine-copies-tests"])
