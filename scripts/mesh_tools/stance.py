"""The open stance of the men: their feet stand apart and point outwards, in the clips where they stand or go."""

import math

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

UP = Vector((0, 0, 1))
SIDES = {"Left": 1, "Right": -1}  # the left of a person is `+x`
# For each kind of clip: how far apart the ankles are, as a share of the width of the hips, and how far
# each foot points outwards, in degrees. Who goes fast puts the feet closer to one line.
STAND, WALK, RUN = (1.8, 30), (1.35, 24), (1.0, 16)
KINDS = {name: STAND for name in ("stand", "stand_carry", "wait", "wait_carry", "wave", "pay", "catch_breath")}
KINDS |= {name: WALK for name in ("walk", "walk_carry", "push")}
KINDS |= {name: RUN for name in ("run", "run_carry", "run_tired")}
# The foot of a flat shoe points up by 1. A shoe that tilts more than this does not count.
FLAT = 0.9
# A leg never becomes quite straight, because the knee would snap.
REACH = 0.998


def bone_of(name):
    return f"mixamorig:{name}"


def shoe_direction(body, side):
    """Finds where a shoe points at rest, on the ground: its longest direction, away from the heel."""
    groups = {body.vertex_groups[bone_of(side + name)].index for name in ("Foot", "ToeBase")}
    shoe = [vert.co for vert in body.data.vertices if sum(g.weight for g in vert.groups if g.group in groups) > 0.5]
    places = np.array([(body.matrix_world @ place)[:2] for place in shoe])
    _, _, axes = np.linalg.svd(places - places.mean(axis=0), full_matrices=False)
    along = Vector((*axes[0], 0)).normalized()
    # Forward is `-y` in Blender.
    return along if along.y < 0 else -along


def frame(along, ahead):
    """A turned set of axes: one along a bone, one to where the knee points."""
    along = along.normalized()
    ahead = (ahead - along * ahead.dot(along)).normalized()
    return Matrix((along, ahead, along.cross(ahead))).transposed()


def bend(hip, target, thigh, shin, ahead, reach):
    """Where the knee is, when the ankle is on the target and the knee points ahead, then where the ankle is."""
    way = target - hip
    far = min(way.length, (thigh + shin) * reach)
    way.normalize()
    along = (thigh**2 - shin**2 + far**2) / (2 * far)
    aside = (ahead - way * ahead.dot(way)).normalized()
    return hip + way * along + aside * math.sqrt(max(0, thigh**2 - along**2)), hip + way * far


class Leg:
    """One leg in one pose, in the space of the skeleton. With the parts of an arm, `reach` moves a hand too."""

    def __init__(self, skeleton, side, parts=("UpLeg", "Leg", "Foot")):
        self.names = [bone_of(side + part) for part in parts]
        bones = [skeleton.pose.bones[name] for name in self.names]
        self.hip, self.knee, self.ankle = (bone.head.copy() for bone in bones)
        self.turns = [bone.matrix.to_quaternion() for bone in bones]
        self.above = bones[0].parent.matrix.to_quaternion()
        at_rest = [bone.bone.matrix_local.to_quaternion() for bone in bones]
        parents = [bones[0].parent.bone.matrix_local.to_quaternion(), *at_rest[:2]]
        self.offsets = [parent.inverted() @ turn for parent, turn in zip(parents, at_rest)]
        self.hinge = self.turns[0] @ at_rest[0].inverted() @ Vector((1, 0, 0))
        self.length = (self.knee - self.hip).length + (self.ankle - self.knee).length

    def drop_to(self, target):
        """How far the hips must go down, so that the ankle reaches the target."""
        away = target - self.hip
        across = away.xy.length
        return max(0, -away.z - math.sqrt(max(0, (self.length * REACH) ** 2 - across**2)))

    def move(self, target, turn, drop):
        """Turns the leg outwards, then puts the ankle on the target. Returns the new turn of each bone."""
        outwards = Quaternion(UP, turn)
        hip = self.hip - UP * drop
        thigh, shin = outwards @ (self.knee - self.hip), outwards @ (self.ankle - self.knee)
        # The knee bends or stretches, so that the leg is as long as the way to the target.
        a, b, far = thigh.length, shin.length, min((target - hip).length, self.length * REACH)
        bend = math.acos(max(-1, min(1, (far**2 - a**2 - b**2) / (2 * a * b))))
        axis = (thigh.cross(shin) / (a * b) + outwards @ self.hinge * 0.05).normalized()
        stretch = Quaternion(axis, bend - thigh.angle(shin))
        swing = (thigh + stretch @ shin).rotation_difference(target - hip)
        return [swing @ outwards @ self.turns[0], swing @ stretch @ outwards @ self.turns[1], outwards @ self.turns[2]]

    def reach(self, target, drop):
        """Puts the ankle on the target, while the knee and the foot point where they did. Returns the new turn of each bone."""
        hip = self.hip - UP * drop
        way = (self.ankle - self.hip).normalized()
        thigh, shin = self.knee - self.hip, self.ankle - self.knee
        # In a leg that is almost straight, only the hinge tells where the knee points.
        ahead = thigh - way * thigh.dot(way) + way.cross(self.hinge) * 0.01
        knee, ankle = bend(hip, target, thigh.length, shin.length, ahead, REACH)
        turns = [
            (frame(now, ahead) @ frame(old, ahead).inverted()).to_quaternion() @ turn
            for now, old, turn in zip((knee - hip, ankle - knee), (thigh, shin), self.turns)
        ]
        return [*turns, self.turns[2]]

    def turns_in_clip(self, turns):
        """The turns that a clip holds: each one is told from the bone above."""
        above = [self.above, *turns[:2]]
        return {name: (up @ offset).inverted() @ turn for name, up, offset, turn in zip(self.names, above, self.offsets, turns)}


def show(skeleton, pose):
    for name, (place, turn) in pose.items():
        bone = skeleton.pose.bones[name]
        bone.location, bone.rotation_quaternion = place, turn
    bpy.context.view_layer.update()


def open_stance(skeleton, poses, name, shoes):
    """Moves the feet of a clip apart and turns them outwards, by the same amount in every pose.

    So the feet still go straight ahead and never slide. `shoes` tells where each shoe points at rest.
    The feet never come closer or point further inwards than in the clip, and the hips go
    down as little as the legs need.
    """
    if name not in KINDS:
        return poses
    share, out = KINDS[name]
    legs, points = [], {side: Vector((0, 0, 0)) for side in SIDES}
    skeleton.animation_data.action = None
    for pose in poses:
        show(skeleton, pose)
        legs.append({side: Leg(skeleton, side) for side in SIDES})
        for side in SIDES:
            foot = skeleton.pose.bones[bone_of(side + "Foot")]
            since_rest = foot.matrix.to_quaternion() @ foot.bone.matrix_local.to_quaternion().inverted()
            # Only a flat foot shows where the man points it. In a run, the shoe in the air points behind him.
            points[side] += since_rest @ shoes[side] * max(0, (since_rest @ UP).z - FLAT)
    apart = np.mean([(pose["Left"].ankle - pose["Right"].ankle).x for pose in legs])
    width = (legs[0]["Left"].hip - legs[0]["Right"].hip).length
    step = max(0, share * width - apart) / 2
    turns = {}
    for side, outside in SIDES.items():
        now = outside * math.atan2(points[side].x, -points[side].y)
        turns[side] = outside * max(0, math.radians(out) - now)
    targets = [{side: pose[side].ankle + Vector((step * SIDES[side], 0, 0)) for side in SIDES} for pose in legs]
    drop = max(pose[side].drop_to(target[side]) for pose, target in zip(legs, targets) for side in SIDES)
    root = skeleton.pose.bones[bone_of("Hips")].bone.matrix_local.to_quaternion()
    opened = []
    for pose, leg, target in zip(poses, legs, targets):
        pose = dict(pose)
        place, turn = pose[bone_of("Hips")]
        pose[bone_of("Hips")] = (place - root.inverted() @ (UP * drop), turn)
        for side in SIDES:
            for bone, turn in leg[side].turns_in_clip(leg[side].move(target[side], turns[side], drop)).items():
                pose[bone] = (pose[bone][0], turn)
        opened.append(pose)
    left, right = math.degrees(turns["Left"]), -math.degrees(turns["Right"])
    print(f"  {name}: feet {2 * step:.2f} m wider, turned {left:.0f} and {right:.0f} degrees, hips {drop:.3f} m lower")
    return opened
