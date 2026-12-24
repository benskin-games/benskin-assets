"""Tests of scripts/clean_characters.py. They run inside Blender: `just mesh-tests`."""

import math
import os
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
import zlib
from pathlib import Path

import bpy
import numpy as np
from mathutils import Quaternion, Vector

ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import clean_characters as script

# The clips of the driver, and how many poses each has.
DRIVER_CLIPS = {"anger": 131, "catch_breath": 80, "pay": 156, "repair": 61, "repair_kneel": 53, "run": 20, "run_tired": 25}
DRIVER_CLIPS |= {"steer": 31, "steer_bent": 31, "wait": 91, "walk": 32}


def run(root, name="clean_characters", seed="0"):
    command = [bpy.app.binary_path, "--background", "--factory-startup", "--python-exit-code", "1"]
    command += ["--python", ROOT / f"scripts/{name}.py", "--", "--root", root]
    return subprocess.run(command, capture_output=True, text=True, env=os.environ | {"PYTHONHASHSEED": seed})


def copy_person(name, root):
    """Copies the recipe of a person, the mesh and the other coats."""
    shutil.copy(ROOT / f"recipes/meshes/{name}.toml", root / "recipes/meshes")
    for path in (ROOT / f"models/{name}.glb", *(ROOT / "models").glob(f"{name}-*.png")):
        shutil.copy(path, root / "models")


def corners(body):
    """Lists the place, the texture point and the weights of each corner."""
    names = [group.name for group in body.vertex_groups]
    uv = body.data.uv_layers.active.data
    found = []
    for loop in body.data.loops:
        vert = body.data.vertices[loop.vertex_index]
        weights = {names[group.group]: group.weight for group in vert.groups}
        found.append([*vert.co, *uv[loop.index].uv, *(weights.get(name, 0) for name in sorted(script.BONES))])
    return np.array(found)


def farthest(corners, others):
    """How far any corner is from the nearest of the others, in its place, its texture point or a weight."""
    most = 0
    for some in np.array_split(corners, 40):
        nearest = ((some[:, None, :5] - others[None, :, :5]) ** 2).sum(axis=-1).argmin(axis=1)
        most = max(most, np.abs(some - others[nearest]).max())
    return most


class CleanDriver(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.root = Path(folder.name)
        for name in ("concepts", "meshes"):
            (cls.root / "recipes" / name).mkdir(parents=True)
            shutil.copy(ROOT / f"recipes/{name}/driver.toml", cls.root / "recipes" / name)
        shutil.copytree(ROOT / "style", cls.root / "style")
        (cls.root / "models").mkdir()
        shutil.copy(ROOT / "models/driver.glb", cls.root / "models")
        cls.recipe = cls.root / "recipes/meshes/driver.toml"
        cls.result = run(cls.root)
        assert cls.result.returncode == 0, cls.result.stdout + cls.result.stderr
        cls.target = cls.root / "models/clean/driver.glb"
        _, body, _ = script.load_character(cls.root / "models/driver.glb")
        cls.corners_before = corners(body)
        cls.skeleton, cls.body, cls.actions = script.load_character(cls.target)
        cls.poses = {
            name: script.read_poses(cls.skeleton, action, 0, round(action.frame_range[1])) for name, action in cls.actions.items()
        }

    def joints(self, clip):
        return np.array([script.joints(self.skeleton, pose) for pose in self.poses[clip]])

    def test_the_clips_of_the_recipe_are_in_the_file(self):
        self.assertEqual(sorted(self.actions), sorted(DRIVER_CLIPS))
        found = {name: len(poses) for name, poses in self.poses.items()}
        self.assertEqual(found, DRIVER_CLIPS)

    def test_the_shape_the_texture_layout_and_the_weights_stay(self):
        after = corners(self.body)
        self.assertEqual(after.shape, self.corners_before.shape)
        # The clean file rounds each number, so its corners can come in another order.
        self.assertLess(farthest(after, self.corners_before), 0.005)
        self.assertLess(farthest(self.corners_before, after), 0.005)

    def test_each_loop_ends_where_it_starts(self):
        for name in ("walk", "run", "run_tired", "repair"):
            joints = self.joints(name)
            self.assertLess(np.linalg.norm(joints[0] - joints[-1], axis=-1).max(), script.JUMP, name)

    def test_no_bone_jumps_inside_a_clip(self):
        for name in self.poses:
            steps = np.linalg.norm(np.diff(self.joints(name), axis=0), axis=-1)
            self.assertLess(steps.max(), 0.35, name)  # a foot in a run: 10 m/s

    def test_the_character_stays_in_place(self):
        hips = list(self.skeleton.pose.bones.keys()).index(script.ROOT_BONE)
        for name in self.poses:
            self.assertLess(np.abs(self.joints(name)[:, hips, :2]).max(), 0.25, name)

    def test_the_hands_of_the_driver_follow_the_handlebar_and_his_feet_stay(self):
        """`docs/reference/recipes.md` says where the bike is. He looks towards `-y` in Blender."""
        names = list(self.skeleton.pose.bones.keys())
        for name in ("steer", "steer_bent"):
            with self.subTest(name):
                self.check_hands_and_feet(names, self.joints(name))

    def test_the_kneel_ends_where_the_repair_starts(self):
        jump = np.linalg.norm(self.joints("repair_kneel")[-1] - self.joints("repair")[0], axis=-1)
        self.assertLess(jump.max(), 0.005)

    def test_the_driver_repairs_a_wheel_in_front_of_him(self):
        """`docs/reference/recipes.md` says where the wheel is: 0.42 m in front of him, its axle 0.31 m high."""
        names, joints = list(self.skeleton.pose.bones.keys()), self.joints("repair")
        axle = np.array([-0.02, -0.42, 0.31])
        for side in ("Left", "Right"):
            wrist = joints[:, names.index(f"mixamorig:{side}Hand")]
            # The hands come from his side of the wheel, and reach its edge or its axle.
            self.assertTrue((wrist[:, 1] > axle[1] + 0.05).all(), side)
            self.assertLess(np.linalg.norm(wrist - axle, axis=-1).max(), 0.42, side)
        knee, foot = (joints[:, names.index(f"mixamorig:{name}")] for name in ("RightLeg", "LeftFoot"))
        self.assertLess(knee[:, 2].max(), 0.12)
        self.assertLess(np.abs(foot - foot[0]).max(), 0.005)

    def check_hands_and_feet(self, names, joints):
        feet = joints[:, [names.index(f"mixamorig:{side}Foot") for side in ("Left", "Right")]]
        self.assertLess(np.abs(feet - feet[0]).max(), 0.005)
        # The line of the fork goes through this point of the bike, 0.17 m nearer to him in his file.
        axis, lean = Vector((0, -0.57, 0.82)), 0.4536
        fork = Vector((0, math.sin(lean), math.cos(lean)))
        for side, across in (("Left", 0.325), ("Right", -0.325)):
            grip = Vector((across, -0.415, 1.05)) - axis
            for pose, joint in enumerate(joints[:, names.index(f"mixamorig:{side}Hand")]):
                there = axis + Quaternion(fork, pose / 30 - 0.5) @ grip
                # The wrist is behind the grip, by about half a hand. At the ends, his arms are straight.
                self.assertLess((Vector(joint) - there).length, 0.15, f"{side}, pose {pose}")

    def test_the_small_texture_shows_the_colours_of_the_original(self):
        small = next(n.image for n in self.body.data.materials[0].node_tree.nodes if n.type == "TEX_IMAGE")
        large = bpy.data.images.load(str(self.target.with_suffix(".png")))
        self.assertEqual((small.size[0], large.size[0]), (512, 2048))
        found = [script.to_lab(np.array(image.pixels).reshape(image.size[1], image.size[0], -1)[..., :3]) for image in (small, large)]
        middle = [np.mean([self.body.data.uv_layers.active.data[i].uv[:] for i in face.loop_indices], axis=0) for face in self.body.data.polygons]
        middle = np.array(middle)
        shown = []
        for lab in found:
            column, row = (middle * len(lab)).astype(int).T
            shown.append(lab[row, column])
        self.assertLess(np.median(np.linalg.norm(shown[0] - shown[1], axis=-1)), 2)

    def test_the_texture_is_a_small_file_beside_the_mesh(self):
        """Players pay for each megabyte: the GLB holds no texture, and its light copy shares it."""
        texture = script.small_texture(self.target)
        self.assertNotIn(b"PNG", self.target.read_bytes())
        self.assertIn(texture.name.encode(), self.target.read_bytes())
        self.assertLess(texture.stat().st_size, 110_000)
        self.assertLess(len(zlib.compress(self.target.read_bytes(), 9)), 200_000)

    def test_the_weights_of_each_point_add_up_to_one(self):
        """Otherwise the point moves towards the feet."""
        for vert in self.body.data.vertices:
            self.assertAlmostEqual(sum(group.weight for group in vert.groups), 1, places=5)

    def test_the_other_script_leaves_the_character_alone(self):
        before = self.target.read_bytes()
        result = run(self.root, "clean_meshes")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("clean-meshes: 0 mesh(es)", result.stdout)
        self.assertEqual(self.target.read_bytes(), before)

    def test_the_same_input_gives_the_same_bytes(self):
        files = [self.target, self.target.with_suffix(".png"), script.small_texture(self.target)]
        first = [path.read_bytes() for path in files]
        run(self.root, seed="7")
        self.assertEqual([path.read_bytes() for path in files], first)

    def assert_refused(self, old, new, reason):
        files = [self.target, self.target.with_suffix(".png"), script.small_texture(self.target)]
        text, before = self.recipe.read_text(), [path.read_bytes() for path in files]
        self.assertEqual(text.count(old), 1)
        try:
            self.recipe.write_text(text.replace(old, new))
            result = run(self.root)
            self.assertEqual(result.returncode, 1)
            self.assertIn(reason, result.stdout)
            self.assertFalse(any(path.exists() for path in files))
        finally:
            self.recipe.write_text(text)
            for path, content in zip(files, before):
                path.write_bytes(content)

    def test_refuses_too_many_triangles(self):
        self.assert_refused("\ntriangles = 3500", "\ntriangles = 2900", "over the limit of 2900")

    def test_refuses_another_height(self):
        self.assert_refused("height_m = 1.75", "height_m = 1.60", "the recipe says 1.60 m")

    def test_refuses_a_missing_clip(self):
        self.assert_refused("walk = {}", "sit = {}", "the file has no clip sit")

    def test_refuses_poses_outside_the_clip(self):
        self.assert_refused("[79, 103]", "[79, 400]", "has no poses 79 to 400")

    def test_refuses_a_loop_without_poses_before_it(self):
        self.assert_refused("[79, 103]", "[2, 26]", "needs 6 poses before its start")

    def test_refuses_a_loop_that_jumps(self):
        self.assert_refused("catch_breath = { poses = [131, 210], loop = false }", "catch_breath = {}", "where it starts again")


class CleanRider(unittest.TestCase):
    """Someone whose fingers are pieces of their own."""

    def test_the_light_copy_keeps_every_finger(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "recipes/meshes").mkdir(parents=True)
            (root / "models").mkdir()
            copy_person("rider-woman", root)
            result = run(root)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            triangles = []
            for name in ("rider-woman", "rider-woman-light"):
                _, body, _ = script.load_character(root / f"models/clean/{name}.glb")
                fingers = script.split_fingers(body)
                self.assertIsNotNone(fingers, name)
                triangles.append(len(fingers.data.polygons))
        self.assertEqual(*triangles)


class CleanZebu(unittest.TestCase):
    """An animal: another skeleton, and more than one coat on the same mesh."""

    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.root = Path(folder.name)
        (cls.root / "recipes/meshes").mkdir(parents=True)
        (cls.root / "models").mkdir()
        cls.recipe = cls.root / "recipes/meshes/zebu.toml"
        shutil.copy(ROOT / "recipes/meshes/zebu.toml", cls.recipe)
        for name in ("zebu.glb", "zebu-black.png", "zebu-brown.png"):
            shutil.copy(ROOT / "models" / name, cls.root / "models")
        cls.result = run(cls.root)
        assert cls.result.returncode == 0, cls.result.stdout + cls.result.stderr
        cls.clean = cls.root / "models/clean"
        cls.skeleton, cls.body, cls.actions = script.load_character(cls.clean / "zebu.glb", "four-legs")

    def ground(self):
        shown = self.body.evaluated_get(bpy.context.evaluated_depsgraph_get())
        low = min((self.body.matrix_world @ vert.co).z for vert in shown.to_mesh().vertices)
        shown.to_mesh_clear()
        return low

    def test_each_loop_closes_and_keeps_the_hooves_on_the_ground(self):
        self.assertEqual(sorted(self.actions), ["drink", "idle", "run", "walk"])
        for name in ("idle", "run", "walk"):  # `drink` has its own tests
            action = self.actions[name]
            poses = script.read_poses(self.skeleton, action, 0, round(action.frame_range[1]))
            joints = np.array([script.joints(self.skeleton, pose) for pose in poses])
            self.assertLess(np.linalg.norm(joints[0] - joints[-1], axis=-1).max(), script.JUMP, name)
            grounds = []
            for pose in poses:
                script.joints(self.skeleton, pose)
                grounds.append(self.ground())
            self.assertGreater(min(grounds), -0.03, name)
            self.assertLess(min(grounds), 0.03, name)
            if name != "run":  # a run has moments in the air
                self.assertLess(max(grounds), 0.03, name)

    def test_the_light_copy_has_half_the_triangles_and_the_same_shape_bones_and_clips(self):
        shapes, bones, clips = [], [], []
        for name in ("zebu", "zebu-light"):
            skeleton, body, actions = script.load_character(self.clean / f"{name}.glb", "four-legs")
            triangles = sum(len(face.vertices) - 2 for face in body.data.polygons)
            for vert in body.data.vertices:
                self.assertLessEqual(sum(group.weight > 0 for group in vert.groups), script.MOST_BONES)
            places = np.array([body.matrix_world @ vert.co for vert in body.data.vertices])
            shapes.append((triangles, places.min(axis=0), places.max(axis=0)))
            bones.append(sorted(bone.name for bone in skeleton.data.bones))
            clips.append({clip: round(action.frame_range[1]) for clip, action in actions.items()})
        (full, low, high), (light, light_low, light_high) = shapes
        self.assertLessEqual(light, 1500)
        self.assertGreater(full, 1.9 * light)
        np.testing.assert_allclose((light_low, light_high), (low, high), atol=0.02)
        self.assertEqual(*bones)
        self.assertEqual(*clips)

    def test_each_coat_has_its_own_colours(self):
        light = []
        for name in ("zebu", "zebu-black", "zebu-brown"):
            image = bpy.data.images.load(str(self.clean / f"{name}.png"))
            self.assertEqual(tuple(image.size), (2048, 2048))
            light.append(np.median(script.read_texture(image)[..., 0]))
        self.assertGreater(light[0], light[2] + 20)
        self.assertGreater(light[2], light[1] + 5)

    def test_the_small_texture_of_a_coat_shows_its_colours(self):
        for name in ("zebu-black", "zebu-brown"):
            large, small = (bpy.data.images.load(str(self.clean / f"{name}{end}.png")) for end in ("", "-small"))
            self.assertEqual(tuple(small.size), (512, 512))
            light = [np.median(np.array(image.pixels).reshape(-1, 4)[:, :3], axis=0) for image in (large, small)]
            np.testing.assert_allclose(*light, atol=0.03)

    def assert_refused(self, old, new, reason):
        text = self.recipe.read_text()
        self.assertEqual(text.count(old), 1)
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            shutil.copytree(self.root / "recipes", root / "recipes")
            (root / "models").symlink_to(self.root / "models")
            (root / "recipes/meshes/zebu.toml").write_text(text.replace(old, new))
            kept = {path: path.read_bytes() for path in self.clean.iterdir()}
            result = run(root)
            for path, content in kept.items():
                path.write_bytes(content)
        self.assertEqual(result.returncode, 1)
        self.assertIn(reason, result.stdout)

    def test_refuses_a_coat_without_a_file(self):
        self.assert_refused('"brown"', '"blue"', "the coat blue has no file zebu-blue.png")

    def test_refuses_the_skeleton_of_a_person(self):
        self.assert_refused('skeleton = "four-legs"', 'skeleton = "person"', "the skeleton has no bone mixamorig:")

    def test_refuses_an_unknown_skeleton(self):
        self.assert_refused('skeleton = "four-legs"', 'skeleton = "snake"', "no skeleton is called snake")

    def test_refuses_the_skeleton_of_a_bird(self):
        self.assert_refused('skeleton = "four-legs"', 'skeleton = "bird"', "the skeleton has no bone ")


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
            skeleton, _, actions = script.load_character(root / f"models/clean/{name}.glb")
            bones = [bone.removeprefix("mixamorig:") for bone in skeleton.pose.bones.keys()]
            for clip in {"ride", "wave", "wait_carry", "walk_carry"} & set(actions):
                poses = script.read_poses(skeleton, actions[clip], 0, round(actions[clip].frame_range[1]))
                places, cls.heads[name, clip] = [], []
                for pose in poses:
                    places.append(script.joints(skeleton, pose))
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
            skeleton, _, actions = script.load_character(root / "models/clean/handcart-pusher.glb")
        self.assertEqual(sorted(actions), ["catch_breath", "push", "run", "run_tired", "walk"])
        poses = script.read_poses(skeleton, actions["push"], 0, round(actions["push"].frame_range[1]))
        names = list(skeleton.pose.bones.keys())
        joints = np.array([script.joints(skeleton, pose) for pose in poses])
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
                skeleton, _, actions = script.load_character(root / f"models/clean/{model}.glb")
                clips = [clip for clip in actions if clip.endswith("_carry")]
                self.assertEqual(sorted(clips), ["run_carry"] * (name == "tyre-boy") + ["stand_carry", "walk_carry"])
                for clip in clips:
                    turns = []
                    for pose in script.read_poses(skeleton, actions[clip], 0, round(actions[clip].frame_range[1])):
                        script.joints(skeleton, pose)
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
                skeleton, body, actions = script.load_character(root / f"models/clean/{name}.glb")
                bones = [bone.removeprefix("mixamorig:") for bone in skeleton.pose.bones.keys()]
                for clip in clips:
                    with self.subTest(name, clip=clip):
                        self.check(skeleton, body, bones, script.read_poses(skeleton, actions[clip], 0, round(actions[clip].frame_range[1])), clip)

    def check(self, skeleton, body, bones, poses, clip):
        joints = np.array([script.joints(skeleton, pose) for pose in poses])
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


class Refusals(unittest.TestCase):
    """What the recipe cannot cause: a file with another skeleton or a point without a bone."""

    def setUp(self):
        self.parts = script.load_character(ROOT / "models/driver.glb")
        self.recipe = tomllib.loads((ROOT / "recipes/meshes/driver.toml").read_text())

    def test_refuses_a_point_without_a_bone(self):
        skeleton, body, _ = self.parts
        for group in body.vertex_groups:
            group.remove([0])
        with self.assertRaisesRegex(script.Rejected, "follows 0 bones"):
            script.check_body(skeleton, body, self.recipe)

    def test_refuses_another_skeleton(self):
        self.parts[0].data.bones["mixamorig:Head"].name = "Head"
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "driver.glb"
            bpy.ops.export_scene.gltf(filepath=str(path))
            with self.assertRaisesRegex(script.Rejected, "no bone mixamorig:Head"):
                script.load_character(path)


if __name__ == "__main__":
    unittest.main(argv=["character-tests"])
