"""Cleans the characters of models/ into models/clean/. Runs inside Blender: `just meshes`.

A character is a model whose recipe has a `height_m`. It keeps its skeleton, and its texture keeps
the colours that a person approved. An animal is a character too, on a skeleton of its own. `clean_meshes.py` cleans every other model.
"""

import argparse
import re
import sys
import tomllib
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
from clean_meshes import TEXTURE_LIMIT
from mesh_tools.colours import to_lab, to_srgb
from mesh_tools.shape import Rejected
from mesh_tools.texture import (
    ORIGINAL_SIZE,
    covered_texels,
    save_original,
    save_small,
    set_texture,
    shrink,
    spread,
    texture_span,
)
from small_files import shrink_glb

# The clips of Meshy have 30 poses a second. Another rate would move their first and last pose.
RATE = 30
ROOT_BONE = "mixamorig:Hips"
# The bones that every character has, so that a gesture made for one of them plays on all.
SIDES = ("Shoulder", "Arm", "ForeArm", "Hand", "UpLeg", "Leg", "Foot", "ToeBase")
BONES = {f"mixamorig:{name}" for name in ("Hips", "Spine", "Spine1", "Spine2", "Neck", "Head")}
BONES |= {f"mixamorig:{side}{name}" for side in ("Left", "Right") for name in SIDES}
# The skeleton that Meshy gives to an animal with four legs.
ANIMAL_BONES = {"hips", "spine2", "chest", "neck1", "head"} | {
    f"{end}{name}.{side}" for end in ("front", "rear") for name in ("Upr", "Lwr", "Horselink", "Toe") for side in "LR"
}
# Meshy has no skeleton for a bird: a Blender script made this one.
BIRD_BONES = {"hips", "neck", "head", "tail"} | {f"{name}.{side}" for name in ("leg", "shank", "foot") for side in "LR"}
# For each skeleton that a recipe can name: the bone that carries the movement, and the bones it must have.
SKELETONS = {"person": (ROOT_BONE, BONES), "four-legs": ("hips", ANIMAL_BONES), "bird": ("hips", BIRD_BONES)}
# The graphics chip mixes four bones for each point.
MOST_BONES = 4
# How far the height and the ground may be from the recipe, in metres.
TOLERANCE = 0.01
# How many poses before the end of a loop melt into the poses before its start.
BLEND = 6
# How far a bone may jump where a loop starts again, in metres.
JUMP = 0.02
# The bones of a hand that can close, and the most points of a finger that is a piece of its own.
FINGER_BONE = re.compile(r"(Fingers\d|Thumb)$")
MOST_OF_A_FINGER = 60


def load_character(source, kind="person"):
    """Imports one GLB, and returns its skeleton, its only mesh and its clips by name."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = RATE
    bpy.ops.import_scene.gltf(filepath=str(source), disable_bone_shape=True)
    things = bpy.context.scene.objects
    skeletons = [thing for thing in things if thing.type == "ARMATURE"]
    meshes = [thing for thing in things if thing.type == "MESH"]
    if len(skeletons) != 1 or len(meshes) != 1 or len(meshes[0].data.materials) != 1:
        raise Rejected("expected one skeleton and one mesh with one material")
    if kind not in SKELETONS:
        raise Rejected(f"no skeleton is called {kind}: choose one of {', '.join(SKELETONS)}")
    missing = SKELETONS[kind][1] - {bone.name for bone in skeletons[0].data.bones}
    if missing:
        raise Rejected(f"the skeleton has no bone {min(missing)}")
    return skeletons[0], meshes[0], {action.name: action for action in bpy.data.actions}


def root_of(skeleton):
    """Names the bone that carries the movement of the whole body."""
    return next(root for root, _ in SKELETONS.values() if root in skeleton.data.bones)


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


def read_texture(image):
    """Returns the colours of an image, in Lab."""
    if tuple(image.size) != (ORIGINAL_SIZE, ORIGINAL_SIZE):
        raise Rejected(f"expected one texture of {ORIGINAL_SIZE} pixels")
    pixels = np.empty(len(image.pixels), np.float32)
    image.pixels.foreach_get(pixels)
    return to_lab(pixels.reshape(ORIGINAL_SIZE, ORIGINAL_SIZE, -1)[..., :3].astype(float))


def clean_texture(body, width, coats):
    """Fills the empty texels with the nearest colour, so that no small size mixes them in.

    Returns the texture of the file and that of each coat, which has the same layout, then the small
    copies of them.
    """
    images = [node.image for node in body.data.materials[0].node_tree.nodes if node.type == "TEX_IMAGE" and node.image]
    if len(images) != 1:
        raise Rejected("expected one texture")
    labs = [read_texture(image) for image in (images[0], *(bpy.data.images.load(str(coat)) for coat in coats))]
    mesh = bmesh.new()
    mesh.from_mesh(body.data)
    bmesh.ops.triangulate(mesh, faces=mesh.faces)
    uv = mesh.loops.layers.uv.active
    known = covered_texels(mesh, uv)
    span = texture_span(mesh, uv)
    mesh.free()
    small = [to_srgb(spread(*shrink(lab, known, width))) for lab in labs]
    set_texture(body, small[0])
    return [to_srgb(spread(lab, known)) for lab in labs], small, span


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
                if bone_name == root:
                    bone.keyframe_insert("location", frame=frame)
        action = skeleton.animation_data.action
        track = skeleton.animation_data.nla_tracks.new()
        track.name = name
        strip = track.strips.new(name, 0, action)
        strip.action_slot = action.slots[0]
        skeleton.animation_data.action = None
    for bone in skeleton.pose.bones:
        bone.matrix_basis.identity()


def split_fingers(body):
    """Moves the fingers that are pieces of their own to another object: with fewer triangles, nobody could
    count them any more. Returns this object, or None."""
    digits = {group.index for group in body.vertex_groups if FINGER_BONE.search(group.name)}
    if not digits:
        return None
    mesh = bmesh.new()
    mesh.from_mesh(body.data)
    # A flat face has points of its own in the file.
    bmesh.ops.remove_doubles(mesh, verts=mesh.verts, dist=1e-5)
    mesh.to_mesh(body.data)
    mesh.verts.ensure_lookup_table()
    mesh.verts.index_update()
    weights = mesh.verts.layers.deform.active
    fingers, seen = set(), set()
    for start in mesh.verts:
        if start in seen:
            continue
        piece, left = {start}, [start]
        while left:
            for edge in left.pop().link_edges:
                for vert in edge.verts:
                    if vert not in piece:
                        piece.add(vert)
                        left.append(vert)
        seen |= piece
        if len(piece) <= MOST_OF_A_FINGER and any(digits & set(vert[weights].keys()) for vert in piece):
            fingers |= {vert.index for vert in piece}
    if not fingers:
        mesh.free()
        return None
    hand = body.copy()
    hand.data = body.data.copy()
    bpy.context.collection.objects.link(hand)
    for thing, keeps in ((body, False), (hand, True)):
        part = bmesh.new()
        part.from_mesh(thing.data)
        part.verts.ensure_lookup_table()
        gone = [vert for vert in part.verts if (vert.index in fingers) != keeps]
        bmesh.ops.delete(part, geom=gone, context="VERTS")
        if keeps:
            bmesh.ops.triangulate(part, faces=part.faces)
        part.to_mesh(thing.data)
        part.free()
    mesh.free()
    return hand


def lighten(body, most):
    """Leaves at most this many triangles, and keeps the texture layout and the bones of what is left."""
    fingers = split_fingers(body)
    if fingers:
        most -= len(fingers.data.polygons)
    mesh = bmesh.new()
    mesh.from_mesh(body.data)
    # The file has a point for each side of a seam. Apart, they would open when their triangles go.
    bmesh.ops.remove_doubles(mesh, verts=mesh.verts, dist=1e-5)
    bmesh.ops.triangulate(mesh, faces=mesh.faces)
    before = len(mesh.faces)
    mesh.to_mesh(body.data)
    mesh.free()
    bpy.context.view_layer.objects.active = body
    fewer = body.modifiers.new("Fewer", "DECIMATE")
    fewer.ratio = most / before
    fewer.use_collapse_triangulate = True
    # Before the bones move the mesh.
    bpy.ops.object.modifier_move_to_index(modifier=fewer.name, index=0)
    bpy.ops.object.modifier_apply(modifier=fewer.name)
    # A point that replaces two others follows the bones of both.
    bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL", limit=MOST_BONES)
    bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL", lock_active=False)
    # Welding can leave two triangles on the same points.
    body.data.validate()
    left = len(body.data.polygons)
    if left > most:
        raise Rejected(f"the light copy still has {left} triangles, over {most}")
    if fingers:
        left += len(fingers.data.polygons)
        bpy.ops.object.select_all(action="DESELECT")
        fingers.select_set(True)
        body.select_set(True)
        bpy.context.view_layer.objects.active = body
        bpy.ops.object.join()
    return left


def light_copy(target):
    """The same character with fewer triangles, for the slowest phones."""
    return target.with_name(f"{target.stem}-light.glb")


def small_coat(target, coat):
    """The texture of a coat at the size of the one that the clean mesh shows, for a game that does not stream."""
    return target.with_name(f"{target.stem}-{coat}-small.png")


def small_texture(target):
    """The texture that the clean mesh and its light copy show."""
    return target.with_name(f"{target.stem}-small.png")


def export(target, texture):
    bpy.ops.export_scene.gltf(
        filepath=str(target),
        export_format="GLB",
        export_extras=True,
        export_animation_mode="NLA_TRACKS",
        export_optimize_animation_size=True,
    )
    shrink_glb(target, texture.name)


def clean(source, target, recipe):
    width = recipe.get("texture", 512)
    if width not in (64, 128, 256, 512, TEXTURE_LIMIT):
        raise Rejected(f"a texture of {width} pixels: it must be a power of two from 64 to {TEXTURE_LIMIT}")
    skeleton, body, actions = load_character(source, recipe.get("skeleton", "person"))
    skeleton.animation_data_clear()
    for bone in skeleton.pose.bones:
        bone.matrix_basis.identity()
    coats = {name: source.with_name(f"{source.stem}-{name}.png") for name in recipe.get("coats", [])}
    for name, path in coats.items():
        if not path.is_file():
            raise Rejected(f"the coat {name} has no file {path.name}")
    triangles = check_body(skeleton, body, recipe)
    originals, small, span = clean_texture(body, width, coats.values())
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
    export(target, small_texture(target))
    for path, original in zip([target.with_suffix(".png"), *(target.with_name(coat.name) for coat in coats.values())], originals):
        save_original(path, original)
    for path, texture in zip([small_texture(target), *(small_coat(target, name) for name in coats)], small):
        save_small(path, texture)
    if "light" in recipe:
        triangles = f"{triangles} and {lighten(body, recipe['light'])}"
        export(light_copy(target), small_texture(target))
    return f"{triangles} triangles, {len(clips)} clips, {len(coats)} more coat(s), {target.stat().st_size} bytes, texture over {span} m"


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
        coats = [target.with_name(f"{path.stem}-{coat}.png") for coat in recipe.get("coats", [])]
        coats += [small_coat(target, coat) for coat in recipe.get("coats", [])]
        for old in (target, light_copy(target), target.with_suffix(".png"), small_texture(target), *coats):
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
