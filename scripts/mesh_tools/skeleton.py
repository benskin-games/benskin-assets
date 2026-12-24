"""The skeletons that a character can have, and how a character is loaded."""

import bpy

from mesh_tools.shape import Rejected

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
