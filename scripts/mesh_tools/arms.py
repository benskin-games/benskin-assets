"""Keeps the arms outside the clothes: a clip made for a thin body pushes the hands of others into a wide robe."""

import itertools
import math

import bpy
import numpy as np
from mathutils import Quaternion, Vector
from mathutils.bvhtree import BVHTree

from mesh_tools.stance import SIDES, bone_of, show

# These hold a thing that does not move with the hand, or reach into a pocket, so the hands stay where they are.
FIXED = {"steer", "steer_bent", "push", "repair", "pay"}
# Here the hands rest on the thighs, so they look for a free place there instead of leaving the legs.
RESTING = {"ride"}
# How far the elbow bends, and the arm rises and swings out, on this search, in degrees.
ELBOWS, RISES, OUTS = range(-60, 61, 12), range(-24, 41, 8), range(0, 31, 10)
# A wrist this near the bone of the thigh rests on it, in metres.
NEAR = 0.188
# And never further than this while the legs move, in metres.
FURTHEST = 0.197
# Another clip follows at each end of these, so the arms start and end where they were.
JOINED = {"repair_kneel"}
# A hand hangs at least this far from the cloth, in metres, because its fingers bend towards it.
ROOM = 0.012
# Deeper than this is no arm in a sleeve of its own robe, in metres.
DEEPEST = 0.25
# In a longer clip than this, only every second pose is looked at. The others take what lies between.
SHORT = 45
MOST_TRIES = 5
# No arm swings further out than this, in degrees.
MOST = 40
# How long the arm takes to swing out and back, in poses.
SOFT = 6
FORWARD, UP = Vector((0, -1, 0)), Vector((0, 0, 1))


class Arms:
    """Which points of a body are its lower arms, and which triangles are neither arm."""

    def __init__(self, skeleton, body):
        self.skeleton, self.body = skeleton, body
        names = {group.index: group.name for group in body.vertex_groups}
        lower, whole = {}, {}
        for side in SIDES:
            lower[side] = {index for index, name in names.items() if side in name and ("ForeArm" in name or "Hand" in name)}
            lower[side] |= {index for index, name in names.items() if side in name and ("Finger" in name or "Thumb" in name)}
            whole[side] = lower[side] | {index for index, name in names.items() if name in (bone_of(f"{side}Arm"), bone_of(f"{side}Shoulder"))}
        verts = body.data.vertices

        def follows(groups):
            return np.array([sum(it.weight for it in vert.groups if it.group in groups) for vert in verts])

        self.points = {side: np.flatnonzero(follows(lower[side]) > 0.9) for side in SIDES}
        fore = {index for index, name in names.items() if "ForeArm" in name}
        self.is_hand = follows(fore) < 0.5
        arm = follows(whole["Left"] | whole["Right"]) > 0.35
        self.rest = [tuple(face.vertices) for face in body.data.polygons if not arm[list(face.vertices)].any()]

    def places(self, pose):
        show(self.skeleton, pose)
        shown = self.body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        places = np.empty(3 * len(shown.vertices), np.float32)
        shown.vertices.foreach_get("co", places)
        turn = np.array(self.body.matrix_world)
        return places.reshape(-1, 3) @ turn[:3, :3].T + turn[:3, 3]

    def swings(self, pose):
        """How far each arm must swing out in this pose, in radians, until its skin is out of the clothes."""
        places = self.places(pose)
        tree = BVHTree.FromPolygons(places.tolist(), self.rest)
        hips = self.skeleton.matrix_world @ self.skeleton.pose.bones[bone_of("Hips")].matrix
        ahead = (hips.to_quaternion() @ self.skeleton.data.bones[bone_of("Hips")].matrix_local.to_quaternion().inverted()) @ FORWARD
        found = {}
        for side, outside in SIDES.items():
            shoulder = self.skeleton.matrix_world @ self.skeleton.pose.bones[bone_of(f"{side}Arm")].head
            out = left_of(ahead) * outside
            found[side] = 0.0
            for place in places[self.points[side]][::2]:
                deep = inside(tree, Vector(place), out, ahead)
                if deep > 0:
                    far = max((Vector(place) - shoulder).length, 0.15)
                    found[side] = max(found[side], (deep + ROOM) / far)
        return found, ahead

    def swing(self, pose, side, angle, ahead):
        """The same pose, with one arm further out by this angle."""
        return self.turn(pose, f"{side}Arm", ahead, angle * SIDES[side])

    def turn(self, pose, name, axis, angle):
        """The same pose, with one bone turned around an axis of the world."""
        if abs(angle) < 1e-4:
            return pose
        show(self.skeleton, pose)
        name = bone_of(name)
        bone = self.skeleton.pose.bones[name]
        into = self.skeleton.matrix_world.to_quaternion().inverted()
        turn = Quaternion(into @ axis, angle) @ bone.matrix.to_quaternion()
        above = bone.parent.matrix.to_quaternion() @ bone.parent.bone.matrix_local.to_quaternion().inverted() @ bone.bone.matrix_local.to_quaternion()
        return pose | {name: (pose[name][0], above.inverted() @ turn)}

    def joints(self, side, *names):
        """The places of these joints of one side, in the pose that shows."""
        return [self.skeleton.matrix_world @ self.skeleton.pose.bones[bone_of(side + name)].head for name in names]

    def from_the_thighs(self, pose):
        """How far the further wrist is from the bone of its thigh."""
        show(self.skeleton, pose)
        return max(from_bone(*self.joints(side, "Hand", "UpLeg", "Leg")) for side in SIDES)

    def rest_on_the_thighs(self, pose, near):
        """The turns of each arm that bring the hands out of the clothes and keep them on the legs."""
        places = self.places(pose)
        tree = BVHTree.FromPolygons(places.tolist(), self.rest)
        hips = self.skeleton.matrix_world @ self.skeleton.pose.bones[bone_of("Hips")].matrix
        ahead = (hips.to_quaternion() @ self.skeleton.data.bones[bone_of("Hips")].matrix_local.to_quaternion().inverted()) @ FORWARD
        left = left_of(ahead)
        turns = []
        for side, outside in SIDES.items():
            shoulder, elbow, wrist, hip, knee = self.joints(side, "Arm", "ForeArm", "Hand", "UpLeg", "Leg")
            looked = self.points[side][::4]
            points = np.vstack([places[looked], wrist])
            # A sleeve may touch the robe beside it. A hand inside it catches the eye.
            weights = np.where(self.is_hand[looked], 1.0, 0.3)
            most = max(near, from_bone(wrist, hip, knee))

            def cost(angles):
                bend, rise, out = (math.radians(angle) for angle in angles)
                spin = np.array((Quaternion(ahead * outside, out) @ Quaternion(-left, rise)).to_matrix())
                moved = (points - elbow) @ np.array(Quaternion(-left, bend).to_matrix()).T + np.array(elbow - shoulder)
                moved = moved @ spin.T + shoulder
                deepest = 0.0
                for place, weight in zip(map(Vector, moved[:-1]), weights):
                    beside = inside(tree, place, left * outside, ahead)
                    if beside:
                        deepest = max(deepest, weight * min(beside, inside(tree, place, UP, left) or beside))
                away = from_bone(Vector(moved[-1]), hip, knee)
                return 1000 * max(deepest - 0.003, 0) + 3000 * max(away - most, 0) + 5 * away + sum(abs(angle) for angle in angles) / 60

            best = min(itertools.product(ELBOWS, RISES, OUTS), key=cost)
            for step in (5, 2.5, 1.5):
                around = [(angle - step, angle, angle + step) for angle in best]
                best = min(itertools.product(*around), key=cost)
            bend, rise, out = best
            turns += [(f"{side}ForeArm", -left, bend), (f"{side}Arm", -left, rise), (f"{side}Arm", ahead * outside, out)]
        return turns


def left_of(ahead):
    return Vector((-ahead.y, ahead.x, 0)).normalized()


def from_bone(place, start, end):
    """How far a place is from the line between two joints."""
    way = end - start
    share = min(max((place - start).dot(way) / way.length_squared, 0), 1)
    return (place - start - share * way).length


def inside(tree, place, out, ahead):
    """How deep a point is below the cloth beside it. 0 when it is outside."""
    depths = []
    for way in (out, (out + 0.6 * ahead).normalized(), (out - 0.6 * ahead).normalized()):
        _, normal, _, away = tree.ray_cast(place, way, DEEPEST)
        if normal is not None and normal.dot(way) > 0:
            depths.append(away)
    return depths[0] if len(depths) == 3 else 0.0


def smooth(angles, is_loop):
    """The least that is enough in each pose, without a jerk: the largest angle nearby, then its mean."""
    kernel = np.hanning(2 * SOFT + 3)[1:-1]
    mode = "wrap" if is_loop else "edge"
    padded = np.pad(angles, 2 * SOFT, mode=mode)
    most = np.array([padded[at : at + 2 * SOFT + 1].max() for at in range(len(padded) - 2 * SOFT)])
    return np.convolve(most, kernel / kernel.sum(), mode="valid")


def clear_arms(arms, poses, name, is_loop):
    """Swings the arms of a clip out of the clothes. Returns its poses, and the widest swing in degrees."""
    if name in FIXED:
        return poses, 0.0
    if name in RESTING:
        # Someone who rides moves little, so one place does for the whole clip. The legs may still leave the hand.
        near = NEAR
        for _ in range(2):
            turns, now = arms.rest_on_the_thighs(poses[0], near), poses
            for bone, axis, angle in turns:
                now = [arms.turn(pose, bone, axis, math.radians(angle)) for pose in now]
            over = max(map(arms.from_the_thighs, now)) - FURTHEST
            if over <= 0:
                break
            near -= over
        return now, max(abs(angle) for *_, angle in turns)
    step = 1 if len(poses) <= SHORT else 2
    looked = sorted({*range(0, len(poses), step), len(poses) - 1})
    ends = np.minimum(np.arange(len(poses)), np.arange(len(poses))[::-1]) / (2 * SOFT)
    free = np.minimum(ends, 1) if name in JOINED else 1
    total = {side: np.zeros(len(poses)) for side in SIDES}
    now = poses
    for _ in range(MOST_TRIES):
        found = [arms.swings(now[at]) for at in looked]
        if max(max(angles.values()) for angles, _ in found) < math.radians(0.3):
            break
        ways = [found[min(at // step, len(found) - 1)][1] for at in range(len(poses))]
        for side in SIDES:
            more = np.interp(np.arange(len(poses)), looked, [angles[side] for angles, _ in found])
            total[side] = np.minimum(total[side] + smooth(more, is_loop) * free, math.radians(MOST))
        now = [arms.swing(arms.swing(pose, "Left", left, way), "Right", right, way) for pose, left, right, way in zip(poses, total["Left"], total["Right"], ways)]
    return now, math.degrees(max(total["Left"].max(), total["Right"].max()))
