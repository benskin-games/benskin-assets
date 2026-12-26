"""Puts the soles on the ground: in the clips where a person stands or goes, the foot that carries lies flat."""

import math

import numpy as np
from mathutils import Quaternion, Vector

from mesh_tools.stance import KINDS, RUN, SIDES, STAND, UP, Leg, bone_of, show

# The points of the sole: no higher than this at rest, in metres.
SOLE = 0.04
# In a run, a foot carries while it goes backwards and is this near to its lowest place.
CARRIES = 0.08
# The way of the hips is evened over this share of the loop.
EVEN = 1 / 3
# In these clips, the hands hold a thing that stays at its height.
HOLDS = {"push"}
ARM = ("Arm", "ForeArm", "Hand")
# A foot this much higher than the one that carries is no longer pulled to the ground, in metres.
PULLED = 0.04
# A foot never turns by more than this. More means that the clip lifts the heel on purpose.
MOST = math.radians(20)


class Foot:
    """The sole of one foot, and the bones that move it."""

    def __init__(self, skeleton, body, side):
        self.skeleton = skeleton
        self.names = [bone_of(side + part) for part in ("Foot", "ToeBase")]
        self.rests = [skeleton.pose.bones[name].bone.matrix_local for name in self.names]
        points, weights = [], []
        for vert in body.data.vertices:
            place = body.matrix_world @ vert.co
            share = {body.vertex_groups[group.group].name: group.weight for group in vert.groups}
            if place.z < SOLE and sum(share.get(name, 0) for name in self.names) > 0.6:
                points.append((*place, 1))
                weights.append(share)
        self.points = np.array(points)
        # A point of the sole can follow the shin a little too.
        self.holders = sorted({name for share in weights for name in share})
        self.weights = np.array([[share.get(name, 0) for name in self.holders] for share in weights])
        self.weights /= self.weights.sum(axis=1, keepdims=True)

    def turns(self):
        """How the foot and the toes are turned since the rest, in the pose that shows."""
        return [self.skeleton.pose.bones[name].matrix @ rest.inverted() for name, rest in zip(self.names, self.rests)]

    def lowest(self):
        """The height of the lowest point of the sole, in the pose that shows."""
        bones = [self.skeleton.pose.bones[name] for name in self.holders]
        rows = [np.array(bone.matrix @ bone.bone.matrix_local.inverted())[2] for bone in bones]
        return float((self.points @ np.array(rows).T * self.weights).sum(axis=1).min())


def flat(turns):
    """The turn, seen from the shoe, that lays it flat in the middle of these poses."""
    ups = [turn.to_quaternion().inverted() @ UP for turn in turns]
    middle = Vector(np.median(np.array(ups), axis=0)).normalized()
    turn = UP.rotation_difference(middle)
    return Quaternion(turn.axis, min(turn.angle, MOST)) if turn.angle > 1e-4 else Quaternion()


def turn_since_rest(pose, name, rest, turn):
    """Turns one bone by a turn that is told at rest, in the space of the skeleton."""
    place, old = pose[name]
    own = rest.to_quaternion()
    pose[name] = (place, old @ own.inverted() @ turn @ own)


def lay_flat(skeleton, foot, poses, carries):
    """Turns the foot, then its toes, by the same amount in every pose, so that they lie flat when they carry."""
    for bone, (name, rest) in enumerate(zip(foot.names, foot.rests)):
        turns = []
        for pose, is_down in zip(poses, carries):
            if is_down:
                show(skeleton, pose)
                turns.append(foot.turns()[bone])
        turn = flat(turns)
        for pose in poses:
            turn_since_rest(pose, name, rest, turn)


def heights(skeleton, feet, poses):
    """The lowest point of each foot in each pose, and how far back its ankle is."""
    low, back = [], []
    for pose in poses:
        show(skeleton, pose)
        low.append([foot.lowest() for foot in feet.values()])
        back.append([skeleton.pose.bones[foot.names[0]].head.y for foot in feet.values()])
    return np.array(low), np.array(back)


def carrying(low, back, runs):
    """In which poses each foot carries. The clip stays in place, so a foot on the ground goes backwards."""
    # The last pose is the first one again.
    way = np.roll(back[:-1], -1, axis=0) - np.roll(back[:-1], 1, axis=0)
    carries = np.vstack([way, way[:1]]) > 0
    # In a run, both feet go backwards in the air too.
    return carries & (low < low.min(axis=0) + CARRIES) if runs else carries


def go_on_the_ground(low, carries):
    """How far the hips, then each foot on its own, go down in each pose of a walk or a run."""
    steps = np.arange(len(low))
    on_ground = carries.any(axis=1)
    # The toes of the foot that swings can be lower than the foot that carries. In the air of a run, it changes evenly.
    lowest = np.where(carries, low, np.inf).min(axis=1)
    ground = np.interp(steps, steps[on_ground], lowest[on_ground], period=len(steps) - 1)
    loop = ground[:-1]
    half = round(len(loop) * EVEN / 2)
    hips = np.convolve(np.r_[loop[-half:], loop, loop[: half + 1]], np.full(2 * half + 1, 1 / (2 * half + 1)), "valid")
    rest = low - hips[:, None]
    # How high each foot should be: on the ground, or as far above it as in the clip.
    high = low - ground[:, None]
    pull = np.clip(1 - high / PULLED, 0, 1)
    return hips, np.where(high < 0, rest, rest * pull + (rest - high) * (1 - pull))


def stand_on_the_ground(skeleton, body, poses, name):
    """Lays the feet flat and puts them on the ground, in a clip where a person stands or goes."""
    if name not in KINDS:
        return poses
    skeleton.animation_data_create().action = None
    poses = [dict(pose) for pose in poses]
    feet = {side: Foot(skeleton, body, side) for side in SIDES}
    before, back = heights(skeleton, feet, poses)
    hands = hold(skeleton, poses) if name in HOLDS else []
    stands, runs = KINDS[name] == STAND, KINDS[name] == RUN
    carries = np.ones_like(before, bool) if stands else carrying(before, back, runs)
    # A foot lies flat while it carries alone.
    alone = carries if stands else carries & ~carries[:, ::-1]
    for foot, is_down in zip(feet.values(), np.where(alone.any(axis=0), alone, carries).T):
        lay_flat(skeleton, foot, poses, is_down)
    low, _ = heights(skeleton, feet, poses)
    if stands:
        ways = np.tile(np.median(low, axis=0), (len(poses), 1))
    else:
        hips, ways = go_on_the_ground(low, carries)
        lower_the_hips(skeleton, poses, hips)
    lengthen_the_legs(skeleton, poses, ways)
    if hands:
        hold(skeleton, poses, hands)
    print(f"  {name}: the soles were up to {before.min(axis=1).max():.3f} m above the ground, each foot moves by up to {abs(ways).max():.3f} m")
    return poses


def lower_the_hips(skeleton, poses, down):
    root = bone_of("Hips")
    turn = skeleton.pose.bones[root].bone.matrix_local.to_quaternion().inverted()
    for pose, way in zip(poses, down):
        pose[root] = (pose[root][0] - turn @ (UP * way), pose[root][1])


def hold(skeleton, poses, places=None):
    """Lists where both hands are in each pose. With such a list, it puts the hands back there."""
    found = []
    for number, pose in enumerate(poses):
        show(skeleton, pose)
        arms = [Leg(skeleton, side, ARM) for side in SIDES]
        found.append([arm.ankle for arm in arms])
        for arm, place in zip(arms, places[number] if places else []):
            for bone, turn in arm.turns_in_clip(arm.reach(place, 0)).items():
                pose[bone] = (pose[bone][0], turn)
    return found


def lengthen_the_legs(skeleton, poses, ways):
    """Moves each foot down by its own way in each pose, and the hips as little as the legs need."""
    legs = []
    for pose in poses:
        show(skeleton, pose)
        legs.append([Leg(skeleton, side) for side in SIDES])
    targets = [[leg.ankle - UP * way for leg, way in zip(pair, down)] for pair, down in zip(legs, ways)]
    drop = max(leg.drop_to(target) for pair, goals in zip(legs, targets) for leg, target in zip(pair, goals))
    lower_the_hips(skeleton, poses, np.full(len(poses), drop))
    for pose, pair, goals in zip(poses, legs, targets):
        for leg, target in zip(pair, goals):
            for bone, turn in leg.turns_in_clip(leg.reach(target, drop)).items():
                pose[bone] = (pose[bone][0], turn)
