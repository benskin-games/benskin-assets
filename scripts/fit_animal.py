"""Puts the skeleton of an animal into a new detailed model, so that it can wear it.

Run it inside Blender: `fit_animal.py -- BEFORE.glb DETAILED.glb SKELETON.glb PLACED.glb`. The name of BEFORE
says which animal it is: see `mesh_tools/animal_fits.py`. SKELETON is BEFORE with its joints where the new
model has them. PLACED is the new model at the size of the game, around those joints. Bones only change place
and never turn, so the clips stay right. Next come `bake_body.py --here` and `animal_joints.py`.
"""

import argparse
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
from bake_body import load, only, points
from mesh_tools.animal_fits import FITS

# How far around a joint its leg or tail may reach, and how thick a slice through it is, in units of the detailed model.
REACH, SLICE = 0.13, 0.012
# Joints of a leg from the free part down. The skin around them shows where their middle is.
FREE = ("Horselink", "Toe", "Foot", "shank", "foot")
# A joint inside the body lies between the leg below and this share of the way to the skin.
INSIDE = 0.55
# The feet of a bird.
FEET = ("foot.L", "foot.R")
# Which joint of a leg shows where the leg stands, if one stands ahead of the other.
SHOWS = {"front": "frontHorselink.L", "rear": "rearHorselink.L"}


def slice_middle(cloud, y, z, sign=0):
    """The middle, as x and y, of what is around a place, on one side of the body or on both."""
    near = (np.abs(cloud[:, 2] - z) < SLICE) & (np.abs(cloud[:, 1] - y) < REACH)
    if sign:
        near &= cloud[:, 0] * sign > 0
    found = cloud[near][:, :2]
    if not len(found):
        raise SystemExit(f"fit-animal: nothing around y {y}, z {z}")
    return (found.min(axis=0) + found.max(axis=0)) / 2


def middle_line(cloud, joints):
    """Where the middle of the animal is. A tail that hangs to one side moves the middle of its box."""
    y, z = next(joints[name] for name in ("chest", "neck") if name in joints)
    return slice_middle(cloud, y, z)[0]


def leg_places(cloud, joints, side):
    """The joints of the legs on one side, with their width."""
    sign = 1 if side == "L" else -1
    ahead = {}
    for part, name in SHOWS.items():
        if name in joints:
            both = [slice_middle(cloud, *joints[name], way)[1] for way in (sign, -sign)]
            ahead[part] = (both[0] - both[1]) / 2
    found = {}
    # From the ground up, because what is inside the body follows what is under it.
    for name, (y, z) in sorted(((name, place) for name, place in joints.items() if name.endswith(".L") and not name.startswith("ear")), key=lambda it: it[1][1]):
        part = next((part for part in ahead if name.startswith(part)), None)
        moved = y + (ahead[part] if part and not name.startswith((f"{part}Upr",)) else 0)
        if name[:-2].endswith(FREE):
            across = slice_middle(cloud, moved, z, sign)[0]
        else:
            near = (np.abs(cloud[:, 2] - z) < 3 * SLICE) & (np.abs(cloud[:, 1] - moved) < 3 * SLICE)
            across = (last_of(found, name) + INSIDE * sign * np.abs(cloud[near, 0]).max()) / 2
        found[f"{name[:-2]}.{side}"] = (across, moved, z)
    return found


def last_of(found, name):
    """The width of the highest joint below that belongs to the same leg."""
    front = name.startswith(("front", "clavicle"))
    same = [place[0] for other, place in found.items() if other.startswith(("front", "clavicle")) == front]
    return same[-1]


def places_of(cloud, fit):
    """Where each bone starts in the detailed model, as x, y and z."""
    found = {}
    for name, (y, z) in fit.joints.items():
        across = fit.beside.get(name, 0)
        if name.startswith("tail_") or (name.startswith("tail") and name != "tail"):
            across = slice_middle(cloud, y, z)[0]
        if name.startswith("ear"):
            found[f"{name[:-2]}.R"] = (-across, y, z)
        if not name.endswith(".L") or name.startswith("ear"):
            found[name] = (across, y, z)
    for side in "LR":
        found |= leg_places(cloud, fit.joints, side)
    return {name: np.array(place) for name, place in found.items()}


def move_bones(skeleton, model, places):
    """Moves each bone without a turn, and the skin with it, so that the skin still says what follows what."""
    world = skeleton.matrix_world.to_3x3()
    start = {bone.name: skeleton.matrix_world @ bone.head_local for bone in skeleton.data.bones}
    missing = set(start) - set(places) - {"root"}
    if missing:
        raise SystemExit(f"fit-animal: no place for {', '.join(sorted(missing))}")
    move = {name: Vector(places[name]) - place if name in places else Vector() for name, place in start.items()}
    names, into = {group.index: group.name for group in model.vertex_groups}, model.matrix_world.inverted().to_3x3()
    for vert in model.data.vertices:
        whole = sum(group.weight for group in vert.groups) or 1
        vert.co += into @ sum((move[names[group.group]] * (group.weight / whole) for group in vert.groups), Vector())
    only(skeleton)
    bpy.ops.object.mode_set(mode="EDIT")
    bones = skeleton.data.edit_bones
    ends = {bone.name: (bone.head.copy(), bone.tail.copy()) for bone in bones}
    for bone in bones:
        bone.use_connect = False
    for bone in bones:
        step = world.inverted() @ move[bone.name]
        bone.head, bone.tail = (end + step for end in ends[bone.name])
    bpy.ops.object.mode_set(mode="OBJECT")


def main():
    options = argparse.ArgumentParser()
    for name in ("before", "detailed", "skeleton", "placed"):
        options.add_argument(name, type=Path)
    options = options.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    fit = FITS[options.before.stem]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = 30
    model, skeleton = load(options.before)
    skeleton.data.pose_position = "REST"
    bpy.context.view_layer.update()
    detailed, _ = load(options.detailed)
    cloud = points(detailed)
    cloud[:, 0] -= middle_line(cloud, fit.joints)
    places = places_of(cloud, fit)
    if "chest" in places:
        # Four legs: the middle of the length stays where it was. A bird keeps its feet in place.
        old, new = (np.mean([cloud_of[:, 1].min(), cloud_of[:, 1].max()]) for cloud_of in (points(model), cloud))
    else:
        old = np.mean([(skeleton.matrix_world @ skeleton.data.bones[name].head_local).y for name in FEET])
        new = np.mean([places[name][1] for name in FEET])
    shift = np.array([0, old - new * fit.scale, -cloud[:, 2].min() * fit.scale])
    cloud = cloud * fit.scale + shift
    places = {name: place * fit.scale + shift for name, place in places.items()}
    move_bones(skeleton, model, places)
    detailed.parent = None
    detailed.matrix_world.identity()
    detailed.data.vertices.foreach_set("co", cloud.astype(np.float32).ravel())
    skeleton.data.pose_position = "POSE"
    for things, path in (((detailed,), options.placed), ((skeleton, model), options.skeleton)):
        only(*things)
        bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", use_selection=True, export_animation_mode="ACTIONS")
    print(f"fit-animal: {options.before.stem}: scale {fit.scale}, moved by {shift[1]:.4f} and {shift[2]:.4f}, box {cloud.min(axis=0).round(3)} to {cloud.max(axis=0).round(3)}")


if __name__ == "__main__":
    main()
