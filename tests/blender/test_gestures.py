"""Tests of what the clean clips of the people show: hands, feet and heads. They run inside Blender."""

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
from mesh_tools.clips import joints as joints_of
from mesh_tools.clips import read_poses
from mesh_tools.skeleton import load_character


class CleanPassengers(unittest.TestCase):
    """The passengers: how they sit behind the driver, how they call him, and how four hold their things."""

    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        root = Path(folder.name)
        (root / "recipes/meshes").mkdir(parents=True)
        (root / "models").mkdir()
        names = [path.stem for path in sorted((ROOT / "recipes/meshes").glob("passenger-*.toml"))]
        for name in names:
            copy_person(name, root)
        result = run(root)
        assert result.returncode == 0, result.stdout + result.stderr
        cls.joints, cls.heads, cls.names = {}, {}, names
        for name in names:
            skeleton, _, actions = load_character(root / f"models/clean/{name}.glb")
            bones = [bone.removeprefix("mixamorig:") for bone in skeleton.pose.bones.keys()]
            for clip in {"ride", "wave", "wait_carry", "walk_carry"} & set(actions):
                poses = read_poses(skeleton, actions[clip], 0, round(actions[clip].frame_range[1]))
                places, cls.heads[name, clip] = [], []
                for pose in poses:
                    places.append(joints_of(skeleton, pose))
                    cls.heads[name, clip].append(skeleton.pose.bones["mixamorig:Head"].matrix.to_quaternion())
                places = np.array(places)
                cls.joints[name, clip] = {bone: places[:, i] for i, bone in enumerate(bones)}

    def each(self, clip):
        found = [(name, joints) for (name, which), joints in self.joints.items() if which == clip]
        self.assertEqual([name for name, _ in found], self.names)
        return found

    def test_the_brakes_throw_a_passenger_forward_but_the_seat_and_the_feet_stay(self):
        for name, joints in self.each("ride"):
            with self.subTest(name):
                for bone in ("Hips", "LeftFoot", "RightFoot"):
                    self.assertLess(np.abs(joints[bone] - joints[bone][0]).max(), 0.005, bone)
                self.assertAlmostEqual(joints["Hips"][0][2], 0.92, delta=0.01)
                # Forward is `-y` in Blender.
                self.assertGreater(joints["Head"][0][1] - joints["Head"][-1][1], 0.05)

    def test_the_hands_of_a_passenger_lie_on_the_thighs(self):
        for name, joints in self.each("ride"):
            with self.subTest(name):
                for side in ("Left", "Right"):
                    hip, knee, wrist = (joints[side + bone] for bone in ("UpLeg", "Leg", "Hand"))
                    share = np.clip(((wrist - hip) * (knee - hip)).sum(1) / ((knee - hip) ** 2).sum(1), 0, 1)
                    away = np.linalg.norm(wrist - hip - share[:, None] * (knee - hip), axis=1)
                    # The robe of the wholesaler is wide, and the bones run through the middle of his legs.
                    self.assertLess(away.max(), 0.33 if name == "passenger-wholesaler" else 0.2, side)

    def test_who_calls_stands_still_with_one_hand_above_the_head(self):
        for name, joints in self.each("wave"):
            with self.subTest(name):
                for side in ("Left", "Right"):
                    self.assertLess(np.abs(joints[side + "Foot"] - joints[side + "Foot"][0]).max(), 0.005)
                self.assertGreater((joints["RightHand"] - joints["Head"])[:, 2].min(), 0)
                self.assertGreater(np.ptp(joints["RightHand"][:, 0]), 0.1)

    def test_a_hand_that_holds_stays_at_the_chest_or_the_head(self):
        # The thing hangs from the hand, the chest or the head. A hand that moves away from it lets it go.
        follows = {
            "businesswoman": {"Right": "Head", "Left": "Spine2"},
            "goat-owner": {"Right": "Spine2", "Left": "Spine2"},
            "grandfather": {"Left": "Spine2"},
            "market-trader": {"Left": "Head", "Right": "Spine2"},
        }
        self.assertEqual({name for name, clip in self.joints if clip == "walk_carry"}, {f"passenger-{name}" for name in follows})
        for name, hands in follows.items():
            for side, bone in hands.items():
                with self.subTest(name, side=side):
                    clips = [self.joints[f"passenger-{name}", clip] for clip in ("wait_carry", "walk_carry")]
                    away = np.concatenate([np.linalg.norm(joints[side + "Hand"] - joints[bone], axis=1) for joints in clips])
                    self.assertLess(np.ptp(away), 0.01)

    def test_the_head_under_the_tray_never_tilts(self):
        turns = self.heads["passenger-market-trader", "wait_carry"] + self.heads["passenger-market-trader", "walk_carry"]
        self.assertLess(max(turns[0].rotation_difference(turn).angle for turn in turns), 0.02)

    def test_the_hand_on_the_walking_stick_goes_with_the_left_foot(self):
        joints = self.joints["passenger-grandfather", "walk_carry"]
        self.assertGreater(np.corrcoef(joints["RightHand"][:, 1], joints["LeftToeBase"][:, 1])[0, 1], 0.95)


class CleanPusher(unittest.TestCase):
    """The man who pushes the handcart: his hands stay on its bar while he walks."""

    def test_the_hands_hold_the_bar_during_the_whole_loop(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "recipes/meshes").mkdir(parents=True)
            (root / "models").mkdir()
            copy_person("handcart-pusher", root)
            result = run(root)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            skeleton, _, actions = load_character(root / "models/clean/handcart-pusher.glb")
        self.assertEqual(sorted(actions), ["catch_breath", "push", "run", "run_tired", "walk"])
        poses = read_poses(skeleton, actions["push"], 0, round(actions["push"].frame_range[1]))
        names = list(skeleton.pose.bones.keys())
        joints = np.array([joints_of(skeleton, pose) for pose in poses])
        for side, across in (("Left", 0.27), ("Right", -0.27)):
            wrist = joints[:, names.index(f"mixamorig:{side}Hand")]
            # The bar is 0.32 m in front of him and 0.95 m high. A wrist is 9 cm behind it and just above.
            np.testing.assert_allclose(wrist, np.broadcast_to([across, -0.23, 0.99], wrist.shape), atol=0.02)


class CleanCarriers(unittest.TestCase):
    """The people who hold something while they walk: the hand never tilts, so neither does the thing."""

    def test_the_hand_that_holds_keeps_its_direction(self):
        holding = {"street-seller": "Left", "old-woman": "Left", "mother": "Left", "herder": "Left", "tyre-boy": "Right"}
        for name, side in holding.items():
            with self.subTest(name), tempfile.TemporaryDirectory() as folder:
                root, model = Path(folder), f"crossing-{name}"
                (root / "recipes/meshes").mkdir(parents=True)
                (root / "models").mkdir()
                copy_person(model, root)
                result = run(root)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                skeleton, _, actions = load_character(root / f"models/clean/{model}.glb")
                clips = [clip for clip in actions if clip.endswith("_carry")]
                self.assertEqual(sorted(clips), ["run_carry"] * (name == "tyre-boy") + ["stand_carry", "walk_carry"])
                for clip in clips:
                    turns = []
                    for pose in read_poses(skeleton, actions[clip], 0, round(actions[clip].frame_range[1])):
                        joints_of(skeleton, pose)
                        turns.append(skeleton.pose.bones[f"mixamorig:{side}Hand"].matrix.to_quaternion())
                    self.assertLess(max(turns[0].rotation_difference(turn).angle for turn in turns), 0.03, clip)


class CleanWaiting(unittest.TestCase):
    """Those who wait: at the side of the road, at a police check, or on a chair."""

    def test_the_feet_of_who_waits_stay_on_the_ground(self):
        models = {"crossing-schoolgirl": ["stand", "stand_arm_up"], "crossing-mother": ["stand", "stand_carry"]}
        models |= {"uniform-honest": ["stand"], "uniform-corrupt": ["stand", "sit", "sit_order"], "bandit-cap-revealed": ["stand"]}
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "recipes/meshes").mkdir(parents=True)
            (root / "models").mkdir()
            for name in models:
                shutil.copy(ROOT / f"recipes/meshes/{name}.toml", root / "recipes/meshes")
                for path in (ROOT / "models").glob(f"{name}*"):
                    shutil.copy(path, root / "models")
            result = run(root)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            for name, clips in models.items():
                skeleton, body, actions = load_character(root / f"models/clean/{name}.glb")
                bones = [bone.removeprefix("mixamorig:") for bone in skeleton.pose.bones.keys()]
                for clip in clips:
                    with self.subTest(name, clip=clip):
                        self.check(skeleton, body, bones, read_poses(skeleton, actions[clip], 0, round(actions[clip].frame_range[1])), clip)

    def check(self, skeleton, body, bones, poses, clip):
        joints = np.array([joints_of(skeleton, pose) for pose in poses])
        feet = joints[:, [bones.index(f"{side}Foot") for side in ("Left", "Right")]]
        self.assertLess(np.abs(feet - feet[0]).max(), 0.005)
        shown = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
        low = min((body.matrix_world @ vert.co).z for vert in shown.to_mesh().vertices)
        shown.to_mesh_clear()
        self.assertAlmostEqual(low, 0, delta=0.03)
        hand, head = (joints[:, bones.index(name), 2] for name in ("RightHand", "Head"))
        if clip == "stand_arm_up":
            self.assertGreater((hand - head).min(), 0.1)
        if clip.startswith("sit"):
            # The chairs of the game are 0.43 m high, and the middle of the hips is above the seat.
            self.assertAlmostEqual(joints[0, bones.index("Hips"), 2], 0.56, delta=0.01)


if __name__ == "__main__":
    unittest.main(argv=["character-tests"])
