"""Cleans the characters of models/ into models/clean/. Runs inside Blender: `just meshes`.

A character is a model whose recipe has a `height_m`. It keeps its skeleton, and its texture keeps
the colours that a person approved. `clean_meshes.py` cleans every other model.
"""

import argparse
import sys
import tomllib
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
from clean_meshes import (
    ORIGINAL_SIZE,
    TEXTURE_LIMIT,
    Rejected,
    save_original,
    set_texture,
    shrink,
    spread,
    texels,
    texture_span,
    to_lab,
    to_srgb,
)

# The clips of Meshy have 30 poses a second. Another rate would move their first and last pose.
RATE = 30
ROOT_BONE = "mixamorig:Hips"
# The bones that every character has, so that a gesture made for one of them plays on all.
SIDES = ("Shoulder", "Arm", "ForeArm", "Hand", "UpLeg", "Leg", "Foot", "ToeBase")
BONES = {f"mixamorig:{name}" for name in ("Hips", "Spine", "Spine1", "Spine2", "Neck", "Head")}
BONES |= {f"mixamorig:{side}{name}" for side in ("Left", "Right") for name in SIDES}
# The graphics chip mixes four bones for each point.
MOST_BONES = 4
# How far the height and the ground may be from the recipe, in metres.
TOLERANCE = 0.01
# How many poses before the end of a loop melt into the poses before its start.
BLEND = 6
# How far a bone may jump where a loop starts again, in metres.
JUMP = 0.02


def load_character(source):
    """Imports one GLB, and returns its skeleton, its only mesh and its clips by name."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = RATE
    bpy.ops.import_scene.gltf(filepath=str(source), disable_bone_shape=True)
    things = bpy.context.scene.objects
    skeletons = [thing for thing in things if thing.type == "ARMATURE"]
    meshes = [thing for thing in things if thing.type == "MESH"]
    if len(skeletons) != 1 or len(meshes) != 1 or len(meshes[0].data.materials) != 1:
        raise Rejected("expected one skeleton and one mesh with one material")
    missing = BONES - {bone.name for bone in skeletons[0].data.bones}
    if missing:
        raise Rejected(f"the skeleton has no bone {min(missing)}")
    return skeletons[0], meshes[0], {action.name: action for action in bpy.data.actions}


def check_body(skeleton, body, recipe):
    """Checks the limits of the recipe in the pose of the skeleton, without a clip."""
    triangles = sum(len(face.vertices) - 2 for face in body.data.polygons)
    if triangles > recipe["triangles"]:
        raise Rejected(f"{triangles} triangles, over the limit of {recipe['triangles']}")
    for vert in body.data.vertices:
        weights = [group.weight for group in vert.groups if group.weight > 0]
        if not 1 <= len(weights) <= MOST_BONES:
            raise Rejected(f"a point follows {len(weights)} bones: it must follow 1 to {MOST_BONES}")
    heights = [(body.matrix_world @ vert.co).z for vert in body.data.vertices]
    low, height = min(heights), max(heights) - min(heights)
    if abs(height - recipe["height_m"]) > TOLERANCE:
        raise Rejected(f"{height:.2f} m high, and the recipe says {recipe['height_m']:.2f} m")
    if abs(low) > TOLERANCE:
        raise Rejected(f"the feet are {low:.2f} m above the ground")
    return triangles


def clean_texture(body, width):
    """Fills the empty texels with the nearest colour, so that no small size mixes them in."""
    images = [node.image for node in body.data.materials[0].node_tree.nodes if node.type == "TEX_IMAGE" and node.image]
    if len(images) != 1 or tuple(images[0].size) != (ORIGINAL_SIZE, ORIGINAL_SIZE):
        raise Rejected(f"expected one texture of {ORIGINAL_SIZE} pixels")
    pixels = np.empty(len(images[0].pixels), np.float32)
    images[0].pixels.foreach_get(pixels)
    lab = to_lab(pixels.reshape(ORIGINAL_SIZE, ORIGINAL_SIZE, -1)[..., :3].astype(float))
    mesh = bmesh.new()
    mesh.from_mesh(body.data)
    bmesh.ops.triangulate(mesh, faces=mesh.faces)
    uv = mesh.loops.layers.uv.active
    known = np.zeros(lab.shape[:2], bool)
    for face in mesh.faces:
        x, y, _ = texels(face, uv, uv, ORIGINAL_SIZE)
        known[y, x] = True
    span = texture_span(mesh, uv)
    mesh.free()
    small = to_srgb(spread(*shrink(lab, known, width)))
    set_texture(body, small)
    return to_srgb(spread(lab, known)), span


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
    turn = skeleton.data.bones[ROOT_BONE].matrix_local.to_3x3()
    places = np.array([turn @ pose[ROOT_BONE][0] for pose in poses])
    if loops:
        speed = (places[-1] - places[first]) / (len(poses) - 1 - first)
        places[:, :2] -= (np.arange(len(poses))[:, None] - first) * speed[:2]
        places[:, :2] -= places[first:-1, :2].mean(axis=0)
    else:
        places[:, :2] -= places[first, :2]
    for pose, place in zip(poses, places):
        pose[ROOT_BONE] = (turn.inverted() @ Vector(place), pose[ROOT_BONE][1])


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
    skeleton.animation_data_clear()
    for action in list(bpy.data.actions):
        bpy.data.actions.remove(action)
    for name, poses in clips.items():
        skeleton.animation_data_create().action = bpy.data.actions.new(name)
        turns = {}
        for frame, pose in enumerate(poses):
            for bone_name, (place, turn) in pose.items():
                bone = skeleton.pose.bones[bone_name]
                # Two opposite quaternions are the same turn, but not the same way to it.
                if bone_name in turns:
                    turn.make_compatible(turns[bone_name])
                turns[bone_name] = turn
                bone.location, bone.rotation_quaternion = place, turn
                bone.keyframe_insert("rotation_quaternion", frame=frame)
                if bone_name == ROOT_BONE:
                    bone.keyframe_insert("location", frame=frame)
        action = skeleton.animation_data.action
        track = skeleton.animation_data.nla_tracks.new()
        track.name = name
        strip = track.strips.new(name, 0, action)
        strip.action_slot = action.slots[0]
        skeleton.animation_data.action = None
    for bone in skeleton.pose.bones:
        bone.matrix_basis.identity()


def clean(source, target, recipe):
    width = recipe.get("texture", 512)
    if width not in (64, 128, 256, 512, TEXTURE_LIMIT):
        raise Rejected(f"a texture of {width} pixels: it must be a power of two from 64 to {TEXTURE_LIMIT}")
    skeleton, body, actions = load_character(source)
    skeleton.animation_data_clear()
    for bone in skeleton.pose.bones:
        bone.matrix_basis.identity()
    triangles = check_body(skeleton, body, recipe)
    original, span = clean_texture(body, width)
    clips = {}
    for name, wanted in sorted(recipe["clips"].items()):
        if name not in actions:
            raise Rejected(f"the file has no clip {name}")
        clips[name] = clean_clip(skeleton, name, actions[name], wanted)
    write_clips(skeleton, clips)

    body.name = body.data.name = source.stem
    skeleton.name = skeleton.data.name = f"{source.stem}-skeleton"
    # The game reads it to choose the size that it streams.
    body["texture_span_m"] = span
    target.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=str(target),
        export_format="GLB",
        export_extras=True,
        export_animation_mode="NLA_TRACKS",
        export_optimize_animation_size=True,
    )
    save_original(target.with_suffix(".png"), original)
    return f"{triangles} triangles, {len(clips)} clips, {target.stat().st_size} bytes, texture over {span} m"


def main():
    options = argparse.ArgumentParser()
    options.add_argument("--root", type=Path, default=Path(__file__).parent.parent)
    options = options.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
    found = failures = 0
    for path in sorted((options.root / "recipes/meshes").glob("*.toml")):
        recipe = tomllib.loads(path.read_text())
        if "height_m" not in recipe:
            continue
        found += 1
        source, target = (options.root / folder / f"{path.stem}.glb" for folder in ("models", "models/clean"))
        for old in (target, target.with_suffix(".png")):
            old.unlink(missing_ok=True)
        try:
            print(f"{source.name}: {clean(source, target, recipe)}")
        except (Rejected, KeyError, RuntimeError) as error:
            failures += 1
            reason = f"the recipe has no {error}" if isinstance(error, KeyError) else error
            print(f"{source.name}: FAILED: {reason}")
    print(f"clean-characters: {found} character(s), {failures} problem(s)")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
