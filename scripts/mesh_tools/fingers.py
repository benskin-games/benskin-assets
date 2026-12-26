"""Real fingers for the people whose hands are one stiff piece: three bones in each, and how they lie in each clip.

At rest, a person stands like a T: the arms point sideways, the palms down and the thumbs forward.
"""

import math

import bpy
import numpy as np
from mathutils import Quaternion, Vector

from mesh_tools.shape import Rejected
from mesh_tools.skeleton import MOST_BONES

SIDES = {"Left": 1, "Right": -1}  # the left of a person is `+x`
FINGERS = ("Index", "Middle", "Ring", "Pinky")
DIGITS = ("Thumb", *FINGERS)
# Where the four fingers lie apart, in shares of the hand from the wrist to the longest tip.
APART = 0.68
BEYOND_THE_THUMB = 0.82
# Where the first joint of each finger is, in the same shares, and those of the others on the way to its tip.
KNUCKLES = dict(zip(FINGERS, (0.52, 0.52, 0.50, 0.47)))
JOINTS = (0.0, 0.45, 0.73)
# The thumb starts beside the wrist: how far along the hand, and how far to its side in shares of its width.
THUMB_ROOT, THUMB_JOINTS = (0.17, 0.22), (0.0, 0.42, 0.72)
# Points closer than this are one, in metres.
SAME = 0.00001
# Over which share of a finger a joint bends the skin.
SOFT = 0.13
# How far each joint is bent, in degrees: the first, the second and the last one of a finger, then the
# same for the thumb. The little finger bends most.
OPEN = ((4, 6, 4), (0, 4, 4))
LOOSE = ((16, 26, 14), (8, 12, 10))
FIST = ((48, 62, 34), (22, 26, 22))
HOLD = ((38, 52, 30), (18, 24, 20))
# What the hands do in each clip: the left one, then the right one.
HANDS = {name: (LOOSE, LOOSE) for name in ("stand", "wait", "walk", "catch_breath", "sit", "ride", "idle")}
HANDS |= {name: (FIST, FIST) for name in ("run", "run_tired", "anger")}
HANDS |= {name: (HOLD, HOLD) for name in ("push", "steer", "steer_bent", "repair", "repair_kneel", "stand_carry", "walk_carry", "run_carry", "wait_carry")}
HANDS |= {name: (LOOSE, OPEN) for name in ("wave", "stop_order", "sit_order", "stand_arm_up", "walk_arm_up")}
MORE_FOR = dict(zip(FINGERS, (0.85, 1.0, 1.08, 1.15)))
# Loose hands open and close a little with each step, by this share of the first joint. The other joints
# keep still, so that the clips stay small.
LIVELY = 0.45


def smooth(low, high, value):
    share = np.clip((value - low) / (high - low), 0, 1)
    return share * share * (3 - 2 * share)


class Hand:
    """Where the fingers of one hand are, in the space of the skeleton."""

    def __init__(self, skeleton, body, side):
        self.side = side
        self.group = f"mixamorig:{side}Hand"
        self.wrist = np.array(skeleton.data.bones[self.group].head_local)
        places, shares = weighted(skeleton, body, self.group)
        places = places[shares > 0.5] - self.wrist
        if len(places) < 40:
            raise Rejected(f"the {side.lower()} hand has only {len(places)} points")
        far = places[np.linalg.norm(places, axis=1) > 0.7 * np.linalg.norm(places, axis=1).max()]
        self.along = unit(far.mean(axis=0))
        # The thumb points forward, which is `-y`, and the palm down.
        self.palm = unit(np.array([0, 0, -1.0]) + self.along * self.along[2])
        self.thumbwards = np.cross(self.along, self.palm)
        self.thumbwards *= -1 if self.thumbwards[1] > 0 else 1
        places = self.seen(places + self.wrist)
        self.length = np.quantile(places[:, 0], 0.995)
        fingers = places[places[:, 0] > APART * self.length]
        # A long thumb reaches this far too, but never as far as the last joint of the index.
        ahead = fingers[fingers[:, 0] > BEYOND_THE_THUMB * self.length, 1]
        side = ahead.max() + 0.08 * np.ptp(ahead)
        fingers = fingers[(fingers[:, 0] > BEYOND_THE_THUMB * self.length) | (fingers[:, 1] < side)]
        self.lines = finger_lines(fingers)
        self.gap = float(np.mean(-np.diff([line[0] + line[1] * 0.85 * self.length for line in self.lines])))
        self.tips = {}
        near = nearest_line(fingers, self.lines)
        for number, name in enumerate(FINGERS):
            mine = fingers[near == number]
            self.tips[name] = mine[:, 0].max() if len(mine) else 0.9 * self.length
        self.bones = {name: self.finger(name, line, fingers[near == number]) for number, (name, line) in enumerate(zip(FINGERS, self.lines))}
        self.bones["Thumb"] = self.thumb(places)

    def seen(self, places):
        """Places as numbers along the hand, towards the thumb, and out of the palm."""
        return (places - self.wrist) @ np.stack([self.along, self.thumbwards, self.palm], axis=1)

    def back(self, place):
        return self.wrist + place[0] * self.along + place[1] * self.thumbwards + place[2] * self.palm

    def finger(self, name, line, places):
        """The three joints and the tip."""
        start, tip = KNUCKLES[name] * self.length, self.tips[name]
        height = float(np.median(places[:, 2])) if len(places) else 0.0
        return [np.array([at, line[0] + line[1] * at, height]) for at in (start + (tip - start) * share for share in (*JOINTS, 1))]

    def thumb(self, places):
        index = self.lines[0]
        beside = places[:, 1] - (index[0] + index[1] * places[:, 0])
        free = places[(beside > 0.8 * self.gap) & (places[:, 0] > 0.2 * self.length) & (places[:, 0] < 0.85 * self.length)]
        if len(free) < 5:
            free = places[places[:, 1] > np.quantile(places[:, 1], 0.97)]
        reach = free @ np.array([0.6, 0.8, 0])
        tip = free[reach >= np.quantile(reach, 0.93)].mean(axis=0)
        middle = np.mean([line[0] + line[1] * 0.3 * self.length for line in self.lines])
        root = np.array([THUMB_ROOT[0] * self.length, middle + THUMB_ROOT[1] * 4 * self.gap, tip[2] * 0.5])
        return [root + (tip - root) * share for share in (*THUMB_JOINTS, 1.03)]

    def shares(self, places, edges):
        """How much each point of the hand follows the hand itself, and each bone of each finger.

        `edges` are the pairs of points that the skin joins.
        """
        seen = self.seen(places)
        shares = {}
        # The thumb is what lies nearer to its line than to that of the index.
        root, tip = self.bones["Thumb"][0], self.bones["Thumb"][-1]
        way = tip - root
        along = (seen - root) @ way / (way @ way)
        away = np.linalg.norm(seen - root - np.clip(along, 0, 1)[:, None] * way, axis=1)
        index = np.abs(seen[:, 1] - self.lines[0][0] - self.lines[0][1] * np.maximum(seen[:, 0], 0.45 * self.length))
        thumb = smooth(1.15 * self.gap, 0.75 * self.gap, away) * smooth(-0.25 * self.gap, 0.35 * self.gap, index - away)
        beside = (seen[:, 1] - self.lines[0][0] - self.lines[0][1] * seen[:, 0]) / self.gap
        thumb = np.maximum(thumb, smooth(0.75, 1.0, beside) * smooth(0.3, 0.5, seen[:, 0] / self.length)) * smooth(0.0, 0.42, along)
        # The tip of the thumb can lie as near to the index, but the skin does not go from it to the index.
        others = np.flatnonzero((thumb < 0.5) & (seen[:, 0] > 0.5 * self.length))
        for piece in pieces(others, edges):
            around = edges[np.isin(edges, piece).any(axis=1)]
            if seen[piece, 0].max() < 0.85 * self.tips["Index"] and thumb[around].max(initial=0) > 0.5:
                thumb[piece] = 1
        for number, share in enumerate(chain(along, THUMB_JOINTS), 1):
            shares[f"Thumb{number}"] = thumb * share
        # Between the fingers the skin follows both, and beyond only its own.
        across = np.stack([np.abs(seen[:, 1] - line[0] - line[1] * seen[:, 0]) for line in self.lines]) / self.gap
        width = 0.10 + 0.30 * smooth(0.70, 0.52, seen[:, 0] / self.length)
        nearness = np.exp(-((across - across.min(axis=0)) / width) ** 2)
        nearness /= nearness.sum(axis=0)
        for name, near in zip(FINGERS, nearness):
            start = self.bones[name][0][0]
            along = (seen[:, 0] - start) / (self.tips[name] - start)
            bent = chain(along, JOINTS)
            for number, share in enumerate(bent, 1):
                shares[f"{name}{number}"] = (1 - thumb) * near * share
        return shares


def pieces(points, edges):
    """Splits these points into groups that the edges between them join."""
    group = {point: point for point in points.tolist()}

    def first(point):
        while group[point] != point:
            group[point] = point = group[group[point]]
        return point

    for one, other in edges.tolist():
        if one in group and other in group:
            group[first(one)] = first(other)
    found = {}
    for point in group:
        found.setdefault(first(point), []).append(point)
    return [np.array(piece) for piece in found.values()]


def edges_of(body, places, mine):
    """The edges between these points, by their number among them. A seam of the picture is no gap."""
    _, one = np.unique(np.round(places[mine] / SAME), axis=0, return_inverse=True)
    number = np.full(len(places), -1)
    number[mine] = np.arange(len(mine))
    edges = number[np.array([edge.vertices for edge in body.data.edges])]
    order = np.argsort(one.reshape(-1), kind="stable")
    twins = np.stack([order[:-1], order[1:]], axis=1)[np.diff(one.reshape(-1)[order]) == 0]
    return np.concatenate([edges[(edges >= 0).all(axis=1)], twins])


def chain(along, joints):
    """The share of each bone, for points this far on the way to the tip."""
    begun = [smooth(joint - SOFT, joint + SOFT, along) for joint in joints] + [np.zeros_like(along)]
    return [begun[at] - begun[at + 1] for at in range(len(joints))]


def unit(vector):
    return vector / np.linalg.norm(vector)


def weighted(skeleton, body, name):
    """The place of each point of the body, in the space of the skeleton, and how much it follows a bone."""
    into = skeleton.matrix_world.inverted() @ body.matrix_world
    places = np.array([into @ vert.co for vert in body.data.vertices])
    group = body.vertex_groups.get(name)
    shares = np.zeros(len(places))
    for vert in body.data.vertices if group else ():
        for it in vert.groups:
            if it.group == group.index:
                shares[vert.index] = it.weight
    return places, shares


def nearest_line(places, lines):
    return np.argmin([np.abs(places[:, 1] - line[0] - line[1] * places[:, 0]) for line in lines], axis=0)


def finger_lines(places):
    """Finds the lines of the four fingers, from the index to the little one: `across = start + slope * along`.

    They lie equally far apart and spread like a fan, so a short finger never takes the points of the next one.
    """
    low, high = np.quantile(places[:, 1], [0.01, 0.99])
    found = []
    # A bad start can end with one line between two fingers, so several starts compete.
    for gap in np.array([0.8, 1.0, 1.2]) * (high - low) / 4:
        for middle in (low + high) / 2 + np.array([-0.5, 0, 0.5]) * gap:
            lines = settle(places, [(middle - gap * (number - 1.5), 0.0) for number in range(4)])
            away = np.min([np.abs(places[:, 1] - line[0] - line[1] * places[:, 0]) for line in lines], axis=0)
            found.append((float(np.mean(away)), lines))
    return min(found, key=lambda it: it[0])[1]


def settle(places, lines):
    """Moves four lines until each lies in the middle of its points."""
    along = places[:, 0]
    for _ in range(60):
        near = nearest_line(places, lines)
        known = np.stack([np.ones_like(along), near, along, near * along], axis=1)
        start, step, slope, fan = np.linalg.lstsq(known, places[:, 1], rcond=None)[0]
        fresh = [(float(start + step * number), float(slope + fan * number)) for number in range(4)]
        if np.allclose(fresh, lines, atol=1e-6):
            break
        lines = fresh
    return lines


def has_fingers(skeleton):
    return any(bone.name.endswith(("Fingers1", "Index1")) for bone in skeleton.data.bones)


def add_fingers(skeleton, bodies, model):
    """Gives both hands fingers with bones. `model` is the body with the most triangles, which shows them best."""
    hands = [Hand(skeleton, model, side) for side in SIDES]
    bpy.context.view_layer.objects.active = skeleton
    bpy.ops.object.mode_set(mode="EDIT")
    for hand in hands:
        for digit in DIGITS:
            above = skeleton.data.edit_bones[hand.group]
            joints = [Vector(hand.back(joint)) for joint in hand.bones[digit]]
            for number, (head, tail) in enumerate(zip(joints, joints[1:]), 1):
                bone = skeleton.data.edit_bones.new(f"{hand.group}{digit}{number}")
                bone.head, bone.tail, bone.parent = head, tail, above
                above = bone
    bpy.ops.object.mode_set(mode="OBJECT")
    for body in bodies:
        for hand in hands:
            share_the_hand(skeleton, body, hand)
    return hands


def finger_bones():
    """The names of all bones that `add_fingers` adds."""
    return [f"mixamorig:{side}Hand{digit}{number}" for side in SIDES for digit in DIGITS for number in (1, 2, 3)]


def share_the_hand(skeleton, body, hand):
    places, before = weighted(skeleton, body, hand.group)
    mine = np.flatnonzero(before > 0)
    shares = hand.shares(places[mine], edges_of(body, places, mine))
    left = 1 - sum(shares.values())
    whole = body.vertex_groups[hand.group]
    for name, share in shares.items():
        group = body.vertex_groups.new(name=f"{hand.group}{name}")
        for vert, part in zip(mine.tolist(), share * before[mine]):
            if part > 0.01:
                group.add([vert], float(part), "REPLACE")
    for vert, part in zip(mine.tolist(), left * before[mine]):
        whole.add([vert], float(max(part, 0)), "REPLACE")
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.vertex_group_clean(group_select_mode="ALL", limit=0.004)
    bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL", limit=MOST_BONES)
    bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL", lock_active=False)


def bend(skeleton, hand, digit, number, angle):
    """The turn of one joint that bends it by this angle towards the palm."""
    bone = skeleton.data.bones[f"{hand.group}{digit}{number}"]
    along = np.array(bone.tail_local - bone.head_local)
    towards = hand.palm if digit != "Thumb" else 0.75 * hand.palm - 0.65 * hand.thumbwards
    axis = Vector(np.cross(unit(along), towards)).normalized()
    return Quaternion(bone.matrix_local.to_3x3().inverted() @ axis, math.radians(angle))


def close_hands(skeleton, hands, name, poses):
    """Lays the fingers in every pose of a clip."""
    kinds = HANDS.get(name, (LOOSE, LOOSE))
    # Whoever goes or breathes moves their loose fingers too, and a loop ends as it starts.
    for step, pose in enumerate(poses):
        swing = math.sin(2 * math.pi * step / max(len(poses) - 1, 1))
        for hand, kind in zip(hands, kinds):
            lively = 1 + LIVELY * swing * SIDES[hand.side] if kind is LOOSE else 1
            for digit in DIGITS:
                angles = kind[1] if digit == "Thumb" else kind[0]
                for number, angle in enumerate(angles, 1):
                    turn = bend(skeleton, hand, digit, number, angle * MORE_FOR.get(digit, 1) * (lively if number == 1 and digit != "Thumb" else 1))
                    pose[f"{hand.group}{digit}{number}"] = (Vector(), turn)
    return poses
