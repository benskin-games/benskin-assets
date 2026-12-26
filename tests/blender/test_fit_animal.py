"""Tests of scripts/fit_animal.py. They run inside Blender: `just mesh-tests`."""

import sys
import unittest
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import fit_animal
from bake_body import load, only, points
from mesh_tools.animal_fits import FITS, Fit


class FitAnimal(unittest.TestCase):
    def setUp(self):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.model, self.skeleton = load(ROOT / "models/zebu.glb")
        self.skeleton.data.pose_position = "REST"
        bpy.context.view_layer.update()
        self.at = {bone.name: np.array(self.skeleton.matrix_world @ bone.head_local) for bone in self.skeleton.data.bones}

    def test_it_finds_how_wide_the_legs_stand(self):
        joints = {name: tuple(self.at[name][1:]) for name in FITS["zebu"].joints}
        # A detailed model has a point in every slice.
        finer = self.model.modifiers.new("Finer", "SUBSURF")
        finer.subdivision_type, finer.levels = "SIMPLE", 3
        self.model.modifiers.move(1, 0)
        only(self.model)
        bpy.ops.object.modifier_apply(modifier="Finer")
        found = fit_animal.places_of(points(self.model), Fit(1, joints, FITS["zebu"].beside))
        for side, sign in zip("LR", (1, -1)):
            for name in ("frontHorselink", "frontToe", "rearHorselink", "rearToe"):
                self.assertLess(abs(found[f"{name}.{side}"][0] - self.at[f"{name}.{side}"][0]), 0.04, name)
            self.assertGreater(sign * found[f"rearUpr.{side}"][0], 0.05)

    def test_a_joint_that_moves_takes_its_skin_along_and_never_turns(self):
        turns = {bone.name: bone.matrix_local.to_quaternion() for bone in self.skeleton.data.bones}
        head = self.model.vertex_groups["head"].index
        of_head = [any(group.group == head and group.weight > 0.99 for group in vert.groups) for vert in self.model.data.vertices]
        before = points(self.model)
        step = np.array([0, -0.1, 0.05])
        fit_animal.move_bones(self.skeleton, self.model, self.at | {"head": self.at["head"] + step})
        moved = points(self.model) - before
        self.assertGreater(sum(of_head), 50)
        np.testing.assert_allclose(moved[of_head], np.tile(step, (sum(of_head), 1)), atol=0.002)
        for bone in self.skeleton.data.bones:
            self.assertLess(turns[bone.name].rotation_difference(bone.matrix_local.to_quaternion()).angle, 0.01, bone.name)
        self.assertLess(np.linalg.norm(np.array(self.skeleton.matrix_world @ self.skeleton.data.bones["neck1"].head_local) - self.at["neck1"]), 0.001)

    def test_a_joint_without_a_place_stops_the_run(self):
        with self.assertRaises(SystemExit):
            fit_animal.move_bones(self.skeleton, self.model, {})

    def test_every_animal_stands_as_its_table_says(self):
        for name, fit in FITS.items():
            bpy.ops.wm.read_factory_settings(use_empty=True)
            _, skeleton = load(ROOT / f"models/{name}.glb")
            at = {bone.name: np.array(skeleton.matrix_world @ bone.head_local) for bone in skeleton.data.bones}
            # The two legs of a pair stand one ahead of the other, and the table holds their middle.
            middles = [np.mean([at[joint], at[f"{joint[:-2]}.R" if joint.endswith(".L") else joint]], axis=0) for joint in fit.joints]
            shifts = np.array([place[1:] for place in middles]) - fit.scale * np.array(list(fit.joints.values()))
            np.testing.assert_allclose(shifts, np.tile(np.median(shifts, axis=0), (len(shifts), 1)), atol=0.005, err_msg=name)


if __name__ == "__main__":
    unittest.main(argv=["test_fit_animal"])
