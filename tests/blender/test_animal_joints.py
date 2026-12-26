"""Tests of the joints of the animals in models/. They run inside Blender: `just mesh-tests`."""

import sys
import unittest
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from bake_body import points
from mesh_tools.animal_parts import ANIMALS
from mesh_tools.clips import joints, read_poses
from mesh_tools.skeleton import load_character

# The longest that an edge may get in a clip: this many times its length, and this share of the height more.
STRETCH, SLACK = 3.0, 0.1


def load(name):
    return load_character(ROOT / f"models/{name}.glb", "bird" if ANIMALS[name].wing else "four-legs")


def wear_fine(name, skeleton):
    """The fine copy of the animal, on the skeleton of the plain one, whose clips it plays."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(ROOT / f"models/{name}-fine.glb"), disable_bone_shape=True)
    fine = next(thing for thing in bpy.data.objects if thing not in before and thing.type == "MESH")
    fine.parent = fine.modifiers[0].object = skeleton
    return fine


def shown(body):
    copy = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    places = np.array([body.matrix_world @ vert.co for vert in copy.to_mesh().vertices])
    copy.to_mesh_clear()
    return places


class AnimalJoints(unittest.TestCase):
    def test_no_skin_tears_in_a_step(self):
        for name in ANIMALS:
            skeleton, body, actions = load(name)
            self.steps(name, skeleton, body, actions, 4)
            self.steps(f"{name}-fine", skeleton, wear_fine(name, skeleton), actions, 8)

    def steps(self, name, skeleton, body, actions, every):
        skeleton.data.pose_position = "REST"
        bpy.context.view_layer.update()
        edges = np.array([edge.vertices for edge in body.data.edges])
        rest = points(body)
        length = np.linalg.norm(rest[edges[:, 0]] - rest[edges[:, 1]], axis=1)
        most = STRETCH * length + SLACK * np.ptp(rest[:, 2])
        skeleton.data.pose_position = "POSE"
        for clip in ("walk", "run"):
            poses = read_poses(skeleton, actions[clip], 0, round(actions[clip].frame_range[1]))
            for pose in poses[::every]:
                joints(skeleton, pose)
                places = shown(body)
                now = np.linalg.norm(places[edges[:, 0]] - places[edges[:, 1]], axis=1)
                self.assertFalse((now > most).any(), f"{name}, {clip}: {(now / most).max():.2f}")

    def test_the_toes_of_a_bird_stay_on_the_ground(self):
        for name in (name for name, parts in ANIMALS.items() if parts.wing):
            skeleton, body, actions = load(name)
            for clip in ("walk", "run", "idle"):
                lows = []
                for pose in read_poses(skeleton, actions[clip], 0, round(actions[clip].frame_range[1])):
                    joints(skeleton, pose)
                    lows.append(shown(body)[:, 2].min())
                self.assertGreater(min(lows), -0.01, f"{name}: {clip}")

    def test_every_part_has_skin_and_moves(self):
        for name, parts in ANIMALS.items():
            skeleton, body, actions = load(name)
            wanted = {"lid.L", "lid.R"} | {ear if isinstance(ear, str) else f"ear.{side}" for side, ear in parts.ears.items()}
            wanted |= {"jaw"} if parts.chews else set()
            wanted |= {f"{part}.{side}" for part in ("wing", "toe1", "toe2") for side in "LR"} if parts.wing else set()
            wanted |= {bone.name for bone in skeleton.data.bones if bone.name.startswith(("toe", "claw"))}
            moves = dict.fromkeys(wanted, 0)
            for clip in ("idle", "run"):
                poses = read_poses(skeleton, actions[clip], 0, round(actions[clip].frame_range[1]))
                for bone in wanted:
                    turns = [pose[bone][1] for pose in poses]
                    moves[bone] = max(moves[bone], *(np.degrees(turns[0].rotation_difference(turn).angle) for turn in turns))
            for bone, most in moves.items():
                self.assertGreater(most, 2, f"{name}: {bone}")
                # A coarse toe can have all its points on one of its two bones.
                groups = {body.vertex_groups[one].index for one in (bone, bone.replace("claw", "toe"), bone.replace("toe", "claw")) if one in body.vertex_groups}
                skin = sum(it.weight for vert in body.data.vertices for it in vert.groups if it.group in groups)
                self.assertGreater(skin, 0.5, f"{name}: {bone}")

    def test_a_blink_closes_the_eye(self):
        for name, parts in ANIMALS.items():
            skeleton, body, actions = load(name)
            open_eye, closed = read_poses(skeleton, actions["idle"], 0, round(actions["idle"].frame_range[1])), []
            still = min(open_eye, key=lambda pose: pose["lid.L"][1].angle)
            shut = max(open_eye, key=lambda pose: pose["lid.L"][1].angle)
            group = body.vertex_groups["lid.L"].index
            lid = [any(it.group == group and it.weight > 0.6 for it in vert.groups) for vert in body.data.vertices]
            for turns in (still, shut):
                joints(skeleton, {**still, "lid.L": turns["lid.L"], "lid.R": turns["lid.R"]})
                closed.append(shown(body)[lid][:, 2].mean())
            self.assertGreater(closed[0] - closed[1], 0.8 * parts.eye, name)


if __name__ == "__main__":
    unittest.main(argv=["test_animal_joints"])
