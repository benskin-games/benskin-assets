"""How the small parts of an animal move in its clips: it blinks, chews, turns an ear and closes its toes."""

import math

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

from mesh_tools.animal_parts import LID_DEPTH, step

LEFT, UP = Vector((1, 0, 0)), Vector((0, 0, 1))
# An idle clip of Meshy is short. This many of them in a row leave room for a look around.
IDLES, SHORT = 4, 60
# When an animal blinks, turns its left ear and its right one, as shares of the clip.
BLINKS = {"idle": (0.17, 0.62), "drink": (0.55,), "carried": (0.3, 0.8), "wallow": (0.1, 0.45, 0.5, 0.9), "peck": (0.5,)}
FLICKS = {"idle": ((0.33,), (0.74, 0.79)), "drink": ((0.25,), (0.7,)), "carried": ((0.2,), (0.6,)), "wallow": ((0.12, 0.85), (0.2, 0.92))}
# Half of a blink and of a turn of an ear, in poses. There are 30 in a second.
BLINK, FLICK = 3.5, 5
# The turns, in degrees.
EAR, EARS_BACK, EARS_SWAY = 24, 26, 5
CHEW_DOWN, CHEW_ASIDE, CHEWS_EACH_SECOND = 3, 2.5, 1.1
LOOK = 9
TOES, CLAWS = 38, 30
WING_RUNS, WING_SETTLES = 24, 9
# A foot that is this far off the ground has its toes closed, in shares of its highest place.
FOOT_UP = (0.12, 0.6)


def turn(skeleton, bone, axis, degrees):
    """The turn of a bone about an axis of the standing animal, as the clip holds it."""
    rest = (skeleton.matrix_world @ skeleton.data.bones[bone].matrix_local).to_3x3().normalized()
    way = Matrix.Rotation(math.radians(degrees), 3, axis)
    return (rest.transposed() @ way @ rest).to_quaternion()


def bumps(count, middles, half):
    """Rises to 1 at each middle and falls again, for each pose of a loop."""
    poses, value = np.arange(count), np.zeros(count)
    for middle in middles:
        away = np.abs(poses - round(middle * (count - 1)))
        value = np.maximum(value, 1 - step(0, half, away))
    return value


def lift_of(skeleton, poses, bone):
    """How far a foot is off the ground in each pose, from 0 to 1."""
    heights = []
    for pose in poses:
        for name, (place, turned) in pose.items():
            skeleton.pose.bones[name].location, skeleton.pose.bones[name].rotation_quaternion = place, turned
        bpy.context.view_layer.update()
        heights.append((skeleton.matrix_world @ skeleton.pose.bones[bone].head).z)
    heights = np.array(heights) - min(heights)
    return step(*FOOT_UP, heights / heights.max()) if heights.max() > 0.005 else heights * 0


def ear_bone(parts, side):
    ear = parts.ears[side]
    return ear if isinstance(ear, str) else f"ear.{side}"


def small_moves(skeleton, parts, clip, poses):
    """The turns that each bone gets on top of the clip: `bone, axis, degrees for each pose`."""
    count = len(poses)
    round_trip = 2 * np.pi * np.arange(count) / (count - 1)
    wave = np.sin(round_trip)
    blink = bumps(count, BLINKS.get(clip, ()), BLINK)
    closed = math.degrees(2 / LID_DEPTH)
    for side in "LR":
        bone = skeleton.data.bones[f"lid.{side}"]
        outwards = (skeleton.matrix_world.to_3x3() @ (bone.tail_local - bone.head_local)).normalized()
        yield f"lid.{side}", outwards.cross(UP).normalized(), -closed * blink
    for side, flicks, sign in zip("LR", FLICKS.get(clip, ((), ())), (1, -1)):
        if parts.ears:
            swing = EAR * bumps(count, flicks, FLICK) + (EARS_SWAY * np.sin(2 * round_trip) if clip in ("walk", "run") else 0)
            yield ear_bone(parts, side), UP, sign * (swing + (EARS_BACK if clip == "run" else 0))
    if parts.chews and clip in ("idle", "carried"):
        chewing = round_trip * round(CHEWS_EACH_SECOND * (count - 1) / 30)
        yield "jaw", LEFT, CHEW_DOWN * (1 - np.cos(chewing)) / 2
        yield "jaw", UP, CHEW_ASIDE * np.sin(chewing)
    if clip == "drink" and parts.jaw:
        yield "jaw", LEFT, CHEW_DOWN * (1 - np.cos(3 * round_trip)) / 2
    if clip == "idle":
        yield "neck" if parts.wing else "neck1", UP, LOOK * wave
        yield "head", UP, LOOK * np.sin(round_trip - 0.4) + LOOK * math.sin(0.4)
    if parts.wing:
        yield from bird_moves(skeleton, clip, poses, round_trip)


def bird_moves(skeleton, clip, poses, round_trip):
    """The wings open while a bird runs, and its toes close while the foot is off the ground."""
    count = len(poses)
    opens = {
        "run": WING_RUNS * (0.7 - 0.3 * np.cos(2 * round_trip)),
        "idle": WING_SETTLES * bumps(count, (0.45, 0.5), 6),
    }.get(clip)
    ahead = Vector((0, -1, 0))
    for side, sign in zip("LR", (1, -1)):
        if opens is not None:
            yield f"wing.{side}", ahead, sign * opens
            yield f"wing.{side}", UP, sign * opens * 0.6
        if clip not in ("walk", "run"):
            continue
        lift = lift_of(skeleton, poses, f"foot.{side}")
        for bone in skeleton.data.bones:
            if not (bone.name.startswith(("toe", "claw")) and bone.name.endswith(side)):
                continue
            way = (skeleton.matrix_world.to_3x3() @ (bone.tail_local - bone.head_local)).normalized()
            yield bone.name, UP.cross(way).normalized(), lift * (CLAWS if bone.name.startswith("claw") else TOES)


def move_parts(skeleton, parts, clip, poses):
    """Returns the poses of a clip in which the small parts move too."""
    if clip == "idle" and len(poses) < SHORT:
        poses = [pose for turn_ in range(IDLES) for pose in poses[1 if turn_ else 0 :]]
    poses = [{name: (place.copy(), turned.copy()) for name, (place, turned) in pose.items()} for pose in poses]
    for bone in skeleton.data.bones:
        for pose in poses:
            pose.setdefault(bone.name, (Vector(), Quaternion()))
    skeleton.animation_data_create().action = None
    for bone, axis, degrees in list(small_moves(skeleton, parts, clip, poses)):
        for pose, amount in zip(poses, degrees):
            place, turned = pose[bone]
            pose[bone] = (place, turned @ turn(skeleton, bone, axis, float(amount)))
    return poses
