"""Tests of scripts/clean_characters.py on an animal with coats. They run inside Blender."""

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
# First: it puts the scripts on the path.
from character_helpers import ROOT, run
import clean_characters as script
from mesh_tools.clips import joints as joints_of
from mesh_tools.clips import JUMP, read_poses
from mesh_tools.skeleton import MOST_BONES, load_character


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
        for name in ("zebu.glb", "zebu-fine.glb", "zebu-black.png", "zebu-brown.png"):
            shutil.copy(ROOT / "models" / name, cls.root / "models")
        cls.result = run(cls.root)
        assert cls.result.returncode == 0, cls.result.stdout + cls.result.stderr
        cls.clean = cls.root / "models/clean"
        cls.skeleton, cls.body, cls.actions = load_character(cls.clean / "zebu.glb", "four-legs")

    def ground(self):
        shown = self.body.evaluated_get(bpy.context.evaluated_depsgraph_get())
        low = min((self.body.matrix_world @ vert.co).z for vert in shown.to_mesh().vertices)
        shown.to_mesh_clear()
        return low

    def test_each_loop_closes_and_keeps_the_hooves_on_the_ground(self):
        self.assertEqual(sorted(self.actions), ["drink", "idle", "run", "walk"])
        for name in ("idle", "run", "walk"):  # `drink` has its own tests
            action = self.actions[name]
            poses = read_poses(self.skeleton, action, 0, round(action.frame_range[1]))
            joints = np.array([joints_of(self.skeleton, pose) for pose in poses])
            self.assertLess(np.linalg.norm(joints[0] - joints[-1], axis=-1).max(), JUMP, name)
            grounds = []
            for pose in poses:
                joints_of(self.skeleton, pose)
                grounds.append(self.ground())
            self.assertGreater(min(grounds), -0.03, name)
            self.assertLess(min(grounds), 0.03, name)
            if name != "run":  # a run has moments in the air
                self.assertLess(max(grounds), 0.03, name)

    def test_the_light_copy_has_half_the_triangles_and_the_same_shape_bones_and_clips(self):
        shapes, bones, clips = [], [], []
        for name in ("zebu", "zebu-light"):
            skeleton, body, actions = load_character(self.clean / f"{name}.glb", "four-legs")
            triangles = sum(len(face.vertices) - 2 for face in body.data.polygons)
            for vert in body.data.vertices:
                self.assertLessEqual(sum(group.weight > 0 for group in vert.groups), MOST_BONES)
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


if __name__ == "__main__":
    unittest.main(argv=["character-tests"])
