"""Tests of scripts/clean_characters.py. They run inside Blender: `just mesh-tests`."""

import math
import shutil
import sys
import tempfile
import tomllib
import unittest
import zlib
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, str(Path(__file__).parent))
# First: it puts the scripts on the path.
from character_helpers import ROOT, corners, farthest, run
import clean_characters as script
from mesh_tools.clips import joints as joints_of
from mesh_tools.clips import JUMP, read_poses
from mesh_tools.colours import to_lab
from mesh_tools.fewer import FINGER_BONE, lighten, split_fingers
from mesh_tools.shape import Rejected
from mesh_tools.skeleton import ROOT_BONE, load_character

# The clips of the driver, and how many poses each has.
DRIVER_CLIPS = {"anger": 131, "catch_breath": 80, "pay": 156, "repair": 61, "repair_kneel": 53, "run": 20, "run_tired": 25}
DRIVER_CLIPS |= {"steer": 31, "steer_bent": 31, "wait": 91, "walk": 32}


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
        _, body, _ = load_character(cls.root / "models/driver.glb")
        cls.corners_before = corners(body)
        cls.skeleton, cls.body, cls.actions = load_character(cls.target)
        cls.poses = {
            name: read_poses(cls.skeleton, action, 0, round(action.frame_range[1])) for name, action in cls.actions.items()
        }

    def joints(self, clip):
        return np.array([joints_of(self.skeleton, pose) for pose in self.poses[clip]])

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
            self.assertLess(np.linalg.norm(joints[0] - joints[-1], axis=-1).max(), JUMP, name)

    def test_no_bone_jumps_inside_a_clip(self):
        for name in self.poses:
            steps = np.linalg.norm(np.diff(self.joints(name), axis=0), axis=-1)
            self.assertLess(steps.max(), 0.35, name)  # a foot in a run: 10 m/s

    def test_the_character_stays_in_place(self):
        hips = list(self.skeleton.pose.bones.keys()).index(ROOT_BONE)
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
        found = [to_lab(np.array(image.pixels).reshape(image.size[1], image.size[0], -1)[..., :3]) for image in (small, large)]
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


class LightFingers(unittest.TestCase):
    """Someone whose fingers are pieces of their own."""

    def test_the_light_copy_keeps_every_finger(self):
        _, body, _ = load_character(ROOT / "models/rider-woman.glb")
        give_fingers(body)
        whole = body.copy()
        whole.data = body.data.copy()
        lighten(body, 2800)
        self.assertLessEqual(len(body.data.polygons), 2800)
        fingers = [split_fingers(copy) for copy in (whole, body)]
        self.assertNotIn(None, fingers)
        self.assertEqual(*[len(piece.data.polygons) for piece in fingers])


def give_fingers(body, how_many=4):
    """Puts loose fingers beside the hand: no model of today has fingers that are pieces of their own."""
    bone = next(group.index for group in body.vertex_groups if FINGER_BONE.search(group.name))
    mesh = bmesh.new()
    mesh.from_mesh(body.data)
    weights = mesh.verts.layers.deform.active
    for number in range(how_many):
        place = Matrix.Translation((2 + number * 0.05, 0, 0))
        for vert in bmesh.ops.create_uvsphere(mesh, u_segments=8, v_segments=6, radius=0.02, matrix=place)["verts"]:
            vert[weights][bone] = 1
    mesh.to_mesh(body.data)
    mesh.free()


class Refusals(unittest.TestCase):
    """What the recipe cannot cause: a file with another skeleton or a point without a bone."""

    def setUp(self):
        self.parts = load_character(ROOT / "models/driver.glb")
        self.recipe = tomllib.loads((ROOT / "recipes/meshes/driver.toml").read_text())

    def test_refuses_a_point_without_a_bone(self):
        skeleton, body, _ = self.parts
        for group in body.vertex_groups:
            group.remove([0])
        with self.assertRaisesRegex(Rejected, "follows 0 bones"):
            script.check_body(skeleton, body, self.recipe)

    def test_refuses_another_skeleton(self):
        self.parts[0].data.bones["mixamorig:Head"].name = "Head"
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "driver.glb"
            bpy.ops.export_scene.gltf(filepath=str(path))
            with self.assertRaisesRegex(Rejected, "no bone mixamorig:Head"):
                load_character(path)


if __name__ == "__main__":
    unittest.main(argv=["character-tests"])
