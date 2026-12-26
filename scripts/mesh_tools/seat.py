"""Seats a client on the bike: close behind the driver, with the feet on the step."""

import math

import bpy
import numpy as np
from mathutils import Quaternion, Vector

from mesh_tools.ground import Foot
from mesh_tools.stance import SIDES, UP, bend, bone_of, frame, show

# The clip that needs it. The bike looks towards `-y`, and the origin of a client is 0.60 m behind that of the bike.
RIDE = "ride"
# The front of the step for the feet of clients, on the left: `guards` in `bike/body.py` builds it.
STEP = Vector((0.195, -0.180, 0.376))
# The front of the body comes this near to the back of the driver. The hips move by this much at least and at most.
BACK_OF_THE_DRIVER = -0.375
CLOSER = (0.09, 0.13)
# What stands on that place, as a share of the way from the ankle to the ball: the heel. How far the toes point outwards.
HEEL, OUT = 0.15, 12
# Someone who sits sideways has both feet on the step of the left side, one behind the other.
BEHIND = Vector((0.010, 0.125, 0))
FORWARD = Vector((0, -1, 0))
# A knee on the seat never becomes quite straight.
REACH = 0.97


class Sitter:
    """The skeleton of a client, and which points of the body could touch the driver."""

    def __init__(self, skeleton, body):
        self.skeleton, self.body = skeleton, body
        self.feet = {side: Foot(skeleton, body, side) for side in SIDES}
        self.rest = {bone.name: bone.bone.matrix_local for bone in skeleton.pose.bones}
        names = {group.index: group.name for group in body.vertex_groups}
        trunk = {index for index, name in names.items() if any(part in name for part in ("Hips", "Spine"))}
        self.trunk = np.array([sum(it.weight for it in vert.groups if it.group in trunk) > 0.8 for vert in body.data.vertices])

    def at_rest(self, name):
        return self.rest[bone_of(name)].to_translation()

    def ahead(self):
        """Where the hips look, in the pose that shows."""
        hips = self.skeleton.pose.bones[bone_of("Hips")].matrix.to_quaternion()
        return (hips @ self.rest[bone_of("Hips")].to_quaternion().inverted()) @ FORWARD

    def closer(self):
        """How far the client must move ahead to sit behind the driver."""
        shown = self.body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        front = min(vert.co.y for vert, is_trunk in zip(shown.vertices, self.trunk) if is_trunk)
        return min(max(front - BACK_OF_THE_DRIVER, CLOSER[0]), CLOSER[1])

    def foot(self, side, looks, is_aside):
        """Where the ankle goes, and how the foot turns."""
        outside = SIDES[side]
        yaw = math.atan2(looks.x, -looks.y) if is_aside else math.radians(OUT) * outside
        turn = Quaternion(UP, yaw)
        ankle, ball = self.at_rest(f"{side}Foot"), self.at_rest(f"{side}ToeBase")
        sole = ankle.lerp(ball, HEEL)
        sole.z = 0
        place = Vector((STEP.x * (1 if is_aside else outside), STEP.y, STEP.z))
        # Sideways, the right leg is the front one.
        if is_aside and side == "Left":
            place += BEHIND
        target = place + turn @ (ankle - sole)
        # The lowest point of the shoe touches the step.
        target.z = STEP.z - min((turn @ (Vector(point[:3]) - ankle)).z for point in self.feet[side].points)
        return target, turn

    def sit(self, pose, closer, is_aside, looks):
        """The same pose on the seat behind the driver."""
        hips = bone_of("Hips")
        place, turn = pose[hips]
        pose = pose | {hips: (place + self.rest[hips].to_quaternion().inverted() @ (FORWARD * closer), turn)}
        show(self.skeleton, pose)
        above = self.skeleton.pose.bones[hips].matrix.to_quaternion()
        for side, outside in SIDES.items():
            names = [bone_of(side + part) for part in ("UpLeg", "Leg", "Foot")]
            rests = [self.rest[name] for name in names]
            old = [rest.to_translation() for rest in rests]
            hip = self.skeleton.pose.bones[names[0]].head.copy()
            target, foot = self.foot(side, looks, is_aside)
            knees = looks + UP * 0.8 if is_aside else Vector((0.55 * outside, -1, 0.45))
            knee, ankle = bend(hip, target, (old[1] - old[0]).length, (old[2] - old[1]).length, knees, REACH)
            turns = [
                (frame(knee - hip, knees) @ frame(old[1] - old[0], FORWARD).inverted()).to_quaternion() @ rests[0].to_quaternion(),
                (frame(ankle - knee, knees) @ frame(old[2] - old[1], FORWARD).inverted()).to_quaternion() @ rests[1].to_quaternion(),
                foot @ rests[2].to_quaternion(),
            ]
            holders = [(above, self.rest[hips]), (turns[0], rests[0]), (turns[1], rests[1])]
            for name, rest, turn, (holder, holder_rest) in zip(names, rests, turns, holders):
                offset = holder_rest.to_quaternion().inverted() @ rest.to_quaternion()
                pose[name] = (pose[name][0], (holder @ offset).inverted() @ turn)
            pose[bone_of(side + "ToeBase")] = (Vector(), Quaternion())
        return pose


def take_the_seat(skeleton, body, poses, name):
    """Moves a client who rides close to the driver, and puts the feet on the step."""
    if name != RIDE:
        return poses
    sitter = Sitter(skeleton, body)
    show(skeleton, poses[0])
    looks = sitter.ahead()
    is_aside = looks.x > 0.7
    closer = sitter.closer()
    print(f"  {name}: {closer:.2f} m closer to the driver, {'sideways' if is_aside else 'astride'}, with the feet on the step")
    return [sitter.sit(pose, closer, is_aside, looks) for pose in poses]
