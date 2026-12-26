"""The clips of a character: cut to their poses, kept in place, and closed when they loop."""

import bpy
import numpy as np
from mathutils import Vector

from mesh_tools.shape import Rejected
from mesh_tools.skeleton import root_of

# How many poses before the end of a loop melt into the poses before its start.
BLEND = 6
# How far a bone may jump where a loop starts again, in metres.
JUMP = 0.02
# A bone that moves more than this in a clip keeps its way, in metres: the shoulders of a dog that drinks slide.
SLIDES = 0.001


def read_poses(skeleton, action, first, last):
    """Lists the place and the turn of each bone, for each pose of a clip."""
    skeleton.animation_data_create()
    skeleton.animation_data.action = action
    skeleton.animation_data.action_slot = action.slots[0]
    poses = []
    for frame in range(first, last + 1):
        bpy.context.scene.frame_set(frame)
        poses.append({bone.name: (bone.location.copy(), bone.rotation_quaternion.copy()) for bone in skeleton.pose.bones})
    return poses


def stay_in_place(skeleton, poses, first, loops):
    """Takes the way forward out of a clip that starts at the pose `first`: the game moves the character.

    A loop loses its mean speed and keeps its sway. Any other clip starts at the origin.
    """
    root = root_of(skeleton)
    turn = skeleton.data.bones[root].matrix_local.to_3x3()
    places = np.array([turn @ pose[root][0] for pose in poses])
    if loops:
        speed = (places[-1] - places[first]) / (len(poses) - 1 - first)
        places[:, :2] -= (np.arange(len(poses))[:, None] - first) * speed[:2]
        places[:, :2] -= places[first:-1, :2].mean(axis=0)
    else:
        places[:, :2] -= places[first, :2]
    for pose, place in zip(poses, places):
        pose[root] = (turn.inverted() @ Vector(place), pose[root][1])


def close_loop(poses):
    """Melts the last poses into those that come before the start, and returns the loop alone."""
    before, loop = poses[1 : BLEND + 1], poses[BLEND:]
    for step, (pose, earlier) in enumerate(zip(loop[-BLEND:], before), 1):
        for name, (place, turn) in pose.items():
            other_place, other_turn = earlier[name]
            pose[name] = (place.lerp(other_place, step / BLEND), turn.slerp(other_turn, step / BLEND))
    return loop


def joints(skeleton, pose):
    """Lists where each bone starts in a pose."""
    skeleton.animation_data.action = None
    for name, (place, turn) in pose.items():
        bone = skeleton.pose.bones[name]
        bone.location, bone.rotation_quaternion = place, turn
    bpy.context.view_layer.update()
    return np.array([bone.head for bone in skeleton.pose.bones])


def clean_clip(skeleton, name, action, wanted):
    """Cuts one clip to its poses, keeps it in place, and closes it when it is a loop."""
    first, last = wanted.get("poses", [round(value) for value in action.frame_range])
    loops = wanted.get("loop", True)
    if not action.frame_range[0] - 0.01 <= first < last <= action.frame_range[1] + 0.01:
        raise Rejected(f"the clip {name} has no poses {first} to {last}")
    # A loop cut out of a longer clip never ends where it starts. A whole clip already does.
    before = BLEND if loops and "poses" in wanted else 0
    if first < before:
        raise Rejected(f"the loop {name} needs {BLEND} poses before its start")
    poses = read_poses(skeleton, action, first - before, last)
    if not wanted.get("keep_place", False):
        stay_in_place(skeleton, poses, before, loops)
    if before:
        poses = close_loop(poses)
    if loops:
        jump = np.linalg.norm(joints(skeleton, poses[0]) - joints(skeleton, poses[-1]), axis=-1).max()
        if jump > JUMP:
            raise Rejected(f"the loop {name} jumps by {jump:.2f} m where it starts again")
    return poses


def write_clips(skeleton, clips):
    """Replaces every clip of the file by the clean ones, each in a track of its own."""
    root = root_of(skeleton)
    metre = skeleton.matrix_world.to_scale()[0]
    skeleton.animation_data_clear()
    for action in list(bpy.data.actions):
        bpy.data.actions.remove(action)
    for name, poses in clips.items():
        skeleton.animation_data_create().action = bpy.data.actions.new(name)
        turns = {}
        sliding = {bone_name for pose in poses for bone_name, (place, _) in pose.items() if place.length * metre > SLIDES}
        for frame, pose in enumerate(poses):
            for bone_name, (place, turn) in pose.items():
                bone = skeleton.pose.bones[bone_name]
                # Two opposite quaternions are the same turn, but not the same way to it.
                if bone_name in turns:
                    turn.make_compatible(turns[bone_name])
                turns[bone_name] = turn
                bone.location, bone.rotation_quaternion = place, turn
                bone.keyframe_insert("rotation_quaternion", frame=frame)
                if bone_name == root or bone_name in sliding:
                    bone.keyframe_insert("location", frame=frame)
        action = skeleton.animation_data.action
        track = skeleton.animation_data.nla_tracks.new()
        track.name = name
        strip = track.strips.new(name, 0, action)
        strip.action_slot = action.slots[0]
        skeleton.animation_data.action = None
    for bone in skeleton.pose.bones:
        bone.matrix_basis.identity()
