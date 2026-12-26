"""Gives an animal all its joints: legs that bend without tearing, a jaw, eyelids, ears, wings and toes.

Run it inside Blender: `animal_joints.py -- BEFORE.glb AFTER.glb`. The name of BEFORE says which animal it is:
see `mesh_tools/animal_parts.py`. AFTER has the same surface and picture, new bones after those of BEFORE, and
the same clips, in which the new bones move too: see `mesh_tools/animal_moves.py`. Run it once on a body.
"""

import argparse
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

sys.path.insert(0, str(Path(__file__).parent))
from bake_body import only, points, tidy_weights
from mesh_tools.animal_moves import move_parts
from mesh_tools.animal_parts import ANIMALS, LID_DEPTH, jaw_share, lid_share, step
from mesh_tools.clips import read_poses, write_clips
from mesh_tools.skeleton import load_character

# Bones that lead on along the body, when a bone has several children.
TRUNK = ("spine", "chest", "neck", "head")
# How wide an ear is, in shares of its length, and the edge over which it ends.
EAR_WIDE, EAR_FADES = 0.55, 0.9
# The most points that the heat may miss, as a share of all of them.
MOST_COLD = 0.05
# A piece that touches nothing is loose when it has less than this share of the points.
LOOSE = 0.02
# How high a body stands while the heat flows, in metres.
HEAT_HEIGHT = 5
# A toe ends where the foot reaches this much farther than on both sides, in degrees around the ankle.
TOE_APART = 28
# The toes are lower than this, in shares of the height of the ankle.
TOES_UNDER = 0.9
# The feet of a bird end at this share of its height.
FEET = 0.12
# In how many places to look for the thinnest skin between two feet.
SLICES = 60
# How far each foot moves back from the cut, in shares of the height, so that the two never join again.
GAP = 0.006
# Where a wing bone lies between the skin and the middle of the body.
UNDER_THE_SKIN = 0.75


class Rig:
    """The skeleton while it gets its bones. Places are in metres."""

    def __init__(self, skeleton):
        self.skeleton = skeleton
        self.into = skeleton.matrix_world.inverted()

    def __enter__(self):
        only(self.skeleton)
        bpy.ops.object.mode_set(mode="EDIT")
        self.bones = self.skeleton.data.edit_bones
        return self

    def __exit__(self, *_):
        bpy.ops.object.mode_set(mode="OBJECT")

    def add(self, name, parent, start, end):
        bone = self.bones.new(name)
        bone.parent = self.bones[parent]
        bone.head, bone.tail = self.into @ Vector(start), self.into @ Vector(end)


def weights_of(body, name):
    index = body.vertex_groups[name].index
    return np.array([next((it.weight for it in vert.groups if it.group == index), 0) for vert in body.data.vertices])


def share_out(body, name, share):
    """Gives a bone its share of each point, and takes it from the other bones of the point."""
    group = body.vertex_groups.get(name) or body.vertex_groups.new(name=name)
    for vert, part in zip(body.data.vertices, share):
        if part <= 0.002:
            continue
        for other in vert.groups:
            other.weight *= 1 - part
        group.add([vert.index], float(part), "ADD")


def give_back(body, name, keeps, to):
    """Gives a part of what follows one bone to another one."""
    share = weights_of(body, name)
    group, other = body.vertex_groups[name], body.vertex_groups[to]
    for vert in np.nonzero((share > 0) & (keeps < 1))[0].tolist():
        group.add([vert], float(share[vert] * keeps[vert]), "REPLACE")
        other.add([vert], float(share[vert] * (1 - keeps[vert])), "ADD")


def eye_places(body, parts):
    """The middle of each eye on the skin, and the way it looks."""
    tree = BVHTree.FromPolygons([Vector(place) for place in points(body)], [tuple(face.vertices) for face in body.data.polygons])
    found = []
    for eye in parts.eyes:
        place, normal, *_ = tree.find_nearest(Vector(eye))
        found.append((np.array(place), np.array(normal)))
    return found


def weigh_face(body, parts):
    """Gives the jaw and the eyelids their skin. It needs only the shape, so any copy of the animal can take it."""
    places = points(body)
    head = weights_of(body, "head") + (weights_of(body, "jaw") if "jaw" in body.vertex_groups else 0)
    for name in ("jaw", "lid.L", "lid.R"):
        if name in body.vertex_groups:
            give_back(body, name, np.zeros(len(places)), "head")
    if parts.jaw:
        share_out(body, "jaw", jaw_share(places, parts.jaw) * step(0.2, 0.6, head))
    for side, (eye, outwards) in zip("LR", eye_places(body, parts)):
        share_out(body, f"lid.{side}", lid_share(places, eye, outwards, parts.eye))


def ear_ends(body, skeleton, ear):
    """Where an ear starts and ends. A bone of the file starts it, and its farthest point ends it."""
    if not isinstance(ear, str):
        return ear
    start = np.array(skeleton.matrix_world @ skeleton.data.bones[ear].head_local)
    share = weights_of(body, ear)
    places = points(body)[share > 0.5 * share.max()]
    return start, places[np.linalg.norm(places - start, axis=1).argmax()]


def where_feet_touch(mesh, low):
    """Where the skin between two feet is thinnest, from left to right. None when they do not touch."""
    edges = np.array([[vert.co for vert in edge.verts] for edge in mesh.edges if all(vert.co.z < low for vert in edge.verts)])
    left, right = edges[..., 0].max(axis=1), edges[..., 0].min(axis=1)
    thin = {}
    for across in np.linspace(right.min() / 2, left.max() / 2, SLICES):
        cut = edges[(right < across) & (left > across)]
        if not len(cut):
            return None
        share = (across - cut[:, 0, 0]) / (cut[:, 1, 0] - cut[:, 0, 0])
        rim = cut[:, 0, 1:] + share[:, None] * (cut[:, 1, 1:] - cut[:, 0, 1:])
        thin[across] = np.prod(np.ptp(rim, axis=0))
    return min(thin, key=thin.get)


def part_feet(body):
    """Cuts two feet that touch: the service made one skin of them. Each side gets a cap of one colour."""
    low = FEET * body.dimensions.z
    mesh = bmesh.new()
    mesh.from_mesh(body.data)
    mesh.transform(body.matrix_world)
    across = where_feet_touch(mesh, low)
    if across is not None:
        joined = [face for face in mesh.faces if all(vert.co.z < low for vert in face.verts) and min(vert.co.x for vert in face.verts) < across < max(vert.co.x for vert in face.verts)]
        near = {*joined, *(edge for face in joined for edge in face.edges), *(vert for face in joined for vert in face.verts)}
        cut = bmesh.ops.bisect_plane(mesh, geom=list(near), plane_co=(across, 0, 0), plane_no=(1, 0, 0))["geom_cut"]
        bmesh.ops.split_edges(mesh, edges=[it for it in cut if isinstance(it, bmesh.types.BMEdge)])
        rims = [edge for edge in mesh.edges if edge.is_boundary and all(abs(vert.co.x - across) < 1e-6 and vert.co.z < low for vert in edge.verts)]
        for vert in {vert for edge in rims for vert in edge.verts}:
            side = np.mean([face.calc_center_median().x for face in vert.link_faces]) - across
            vert.co.x += float(np.copysign(GAP * body.dimensions.z, side))
        layer = mesh.loops.layers.uv.active
        for cap in bmesh.ops.holes_fill(mesh, edges=rims, sides=0)["faces"]:
            colour = next(other[layer].uv.copy() for other in cap.loops[0].vert.link_loops if other.face is not cap)
            for part in bmesh.ops.triangulate(mesh, faces=[cap])["faces"]:
                for loop in part.loops:
                    loop[layer].uv = colour
        mesh.transform(body.matrix_world.inverted())
        mesh.to_mesh(body.data)
    mesh.free()


def keep_feet_apart(body):
    """Takes the skin of one foot of a bird off the bones of the other foot."""
    mesh = bmesh.new()
    mesh.from_mesh(body.data)
    mesh.transform(body.matrix_world)
    left = {vert for vert in mesh.verts if vert.co.z < FEET * body.dimensions.z}
    names = {group.index: group.name for group in body.vertex_groups}
    while left:
        foot = open_ends = {left.pop()}
        while open_ends:
            open_ends = {edge.other_vert(vert) for vert in open_ends for edge in vert.link_edges} & left
            left -= open_ends
            foot = foot | open_ends
        mine, other = (".L", ".R") if np.mean([vert.co.x for vert in foot]) > 0 else (".R", ".L")
        for vert in foot:
            wrong = [(it.group, it.weight) for it in body.data.vertices[vert.index].groups if names[it.group].endswith(other)]
            for group, weight in wrong:
                body.vertex_groups[group].remove([vert.index])
                body.vertex_groups[f"foot{mine}"].add([vert.index], weight, "ADD")
    mesh.free()


def toes_of(body, ankle):
    """The joints of the toes of a bird, on the ground around its ankle."""
    places = points(body)
    # A spur of a cock is higher than its toes.
    low = places[places[:, 2] < TOES_UNDER * ankle[2]]
    low = low[np.sign(low[:, 0]) == np.sign(ankle[0])]
    away = low[:, :2] - ankle[:2]
    far, turn = np.linalg.norm(away, axis=1), np.degrees(np.arctan2(away[:, 0], -away[:, 1]))
    tips = []
    for index in np.argsort(-far):
        apart = [abs((turn[index] - turn[tip] + 180) % 360 - 180) for tip in tips]
        if far[index] > 0.35 * far.max() and all(it > TOE_APART for it in apart):
            tips.append(index)
        if len(tips) == 4:
            break
    return [toe_line(low, ankle, low[tip]) for tip in tips]


def toe_line(low, ankle, tip):
    """The three joints of a toe, inside its flesh: heat only flows from a bone that the skin encloses."""
    start = np.array([*(ankle[:2] + (tip[:2] - ankle[:2]) * 0.12), 0.45 * ankle[2]])
    middle = (start + tip) / 2
    near = np.linalg.norm(low[:, :2] - middle[:2], axis=1) < 0.25 * np.linalg.norm(tip - start)
    if near.any():
        middle[2] = low[near, 2].mean()
    return start, middle, tip + (middle - tip) * 0.15


def add_bones(body, skeleton, parts):
    """Adds the bones that Meshy leaves out, after those of the file. Returns the ears by side."""
    at = {bone.name: np.array(skeleton.matrix_world @ bone.head_local) for bone in skeleton.data.bones}
    ears = {side: ear_ends(body, skeleton, ear) for side, ear in parts.ears.items()}
    toes = {side: toes_of(body, at[f"foot.{side}"]) for side in "LR"} if parts.wing else {}
    eyes = eye_places(body, parts)
    places = points(body)
    with Rig(skeleton) as rig:
        for side, (start, end) in ears.items():
            if not isinstance(parts.ears[side], str):
                rig.add(f"ear.{side}", "head", start, end)
        if parts.jaw:
            (front, low), _, (back, high) = parts.jaw
            middle = float(np.mean([eye[0][0] for eye in eyes]))
            rig.add("jaw", "head", (middle, back, high), (middle, front, low))
        for side, (eye, outwards) in zip("LR", eyes):
            rig.add(f"lid.{side}", "head", eye - outwards * LID_DEPTH * parts.eye, eye)
        for side, sign in zip("LR", (1, -1)):
            for number, (start, middle, tip) in enumerate(toes.get(side, ()), 1):
                rig.add(f"toe{number}.{side}", f"foot.{side}", start, middle)
                rig.add(f"claw{number}.{side}", f"toe{number}.{side}", middle, tip)
            if parts.wing:
                ends = []
                for ahead, up in parts.wing:
                    near = np.linalg.norm(places[:, 1:] - [ahead, up], axis=1) < 0.05 * np.ptp(places[:, 1])
                    ends.append((sign * UNDER_THE_SKIN * np.abs(places[near, 0]).max(), ahead, up))
                rig.add(f"wing.{side}", "hips", *ends)
    return ears


def straight(skeleton, ears, parts):
    """A copy of the skeleton whose bones lead to the next joint. The file only knows where each one starts."""
    copy = skeleton.copy()
    copy.data = skeleton.data.copy()
    copy.animation_data_clear()
    bpy.context.collection.objects.link(copy)
    with Rig(copy) as rig:
        for bone in rig.bones:
            bone.use_connect = False
            trunk = [child for child in bone.children if child.name.startswith(TRUNK)]
            if trunk or len(bone.children) == 1:
                bone.tail = (trunk or bone.children)[0].head
        if parts.jaw:
            # The head leads to the lips. Else a muzzle that is long follows the neck.
            rig.bones["head"].tail = rig.bones["jaw"].tail
        for side, (_, end) in ears.items():
            ear = parts.ears[side]
            rig.bones[ear if isinstance(ear, str) else f"ear.{side}"].tail = rig.into @ Vector(end)
        for bone in rig.bones:
            if bone.length < 1e-3 / copy.matrix_world.to_scale()[0]:
                bone.tail = bone.head + Vector((0, 0, 0.01 / copy.matrix_world.to_scale()[0]))
            bone.use_deform = not bone.name.startswith(("root", "jaw", "lid"))
    return copy


def loose_points(mesh):
    """The points of small pieces that touch nothing, such as the whiskers of a cat."""
    left, pieces = set(mesh.verts), []
    while left:
        piece = open_ends = {left.pop()}
        while open_ends:
            open_ends = {edge.other_vert(vert) for vert in open_ends for edge in vert.link_edges} & left
            left -= open_ends
            piece = piece | open_ends
        pieces.append({vert.index for vert in piece})
    return {vert for piece in pieces if len(piece) < LOOSE * len(mesh.verts) for vert in piece}


def without_loose(body):
    """A copy of the body without its loose points, and which these are. Heat gives up on them."""
    copy = body.copy()
    copy.data = body.data.copy()
    bpy.context.collection.objects.link(copy)
    mesh = bmesh.new()
    mesh.from_mesh(copy.data)
    loose = loose_points(mesh)
    bmesh.ops.delete(mesh, geom=[vert for vert in mesh.verts if vert.index in loose], context="VERTS")
    mesh.to_mesh(copy.data)
    mesh.free()
    return copy, loose


def fill_gaps(body, loose=()):
    """Gives each point that no heat reached, such as one between two feathers, the bones of its nearest neighbour."""
    warm_ones, cold = [], []
    for vert in body.data.vertices:
        (warm_ones if sum(group.weight for group in vert.groups) > 0.01 else cold).append(vert.index)
    if len(cold) - len(loose) > MOST_COLD * len(body.data.vertices):
        raise SystemExit(f"animal-joints: no heat reached {len(cold)} points")
    tree = KDTree(len(warm_ones))
    for index in warm_ones:
        tree.insert(body.data.vertices[index].co, index)
    tree.balance()
    for index in cold:
        near = tree.find(body.data.vertices[index].co)[1]
        for group in body.data.vertices[near].groups:
            body.vertex_groups[group.group].add([index], group.weight, "REPLACE")


def warm(body, bones):
    """Shares the skin among the bones as heat would flow from them."""
    body.vertex_groups.clear()
    whole, loose = without_loose(body)
    heat(whole, bones)
    kept = [vert.index for vert in body.data.vertices if vert.index not in loose]
    for group in whole.vertex_groups:
        body.vertex_groups.new(name=group.name)
    for index, vert in zip(kept, whole.data.vertices):
        for group in vert.groups:
            body.vertex_groups[whole.vertex_groups[group.group].name].add([index], group.weight, "REPLACE")
    bpy.data.objects.remove(whole)
    fill_gaps(body, loose)


def heat(body, bones):
    """Lets heat flow from the bones into the skin."""
    # Heat gives up on a body that is a few centimetres high.
    place = body.matrix_world.copy()
    larger = Matrix.Scale(HEAT_HEIGHT / body.dimensions.z, 4)
    for thing in (body, bones):
        thing.matrix_world = larger @ thing.matrix_world
    bpy.context.view_layer.update()
    only(body, bones)
    bpy.ops.object.parent_set(type="ARMATURE_AUTO")
    for modifier in list(body.modifiers):
        body.modifiers.remove(modifier)
    bones.matrix_world = larger.inverted() @ bones.matrix_world
    body.parent = None
    body.matrix_world = place


def weigh(body, skeleton, ears, parts):
    """Says again how each point follows the bones. Meshy mixed the tail with the thighs, and forgot some legs."""
    bones = straight(skeleton, ears, parts)
    warm(body, bones)
    bpy.data.objects.remove(bones)
    places = points(body)
    for side, (start, end) in ears.items():
        ear = parts.ears[side]
        way = np.array(end) - start
        along = np.clip((places - start) @ way / (way @ way), 0, 1)
        off = np.linalg.norm(places - start - along[:, None] * way, axis=1) / np.linalg.norm(way)
        keeps = 1 - step(EAR_WIDE, EAR_FADES, off)
        if parts.horns:
            high, middle = parts.horns
            keeps[(places[:, 2] > high) & (np.abs(places[:, 0]) < middle)] = 0
        give_back(body, ear if isinstance(ear, str) else f"ear.{side}", keeps, "head")
    if parts.wing:
        for side, sign in zip("LR", (1, -1)):
            give_back(body, f"wing.{side}", step(-0.05, 0.05, sign * places[:, 0] / np.ptp(places[:, 0])), "hips")
        keep_feet_apart(body)
    only(body)
    tidy_weights(body)
    weigh_face(body, parts)
    tidy_weights(body)


def main():
    options = argparse.ArgumentParser()
    options.add_argument("before", type=Path)
    options.add_argument("after", type=Path)
    options = options.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    name = options.before.stem
    parts = ANIMALS[name]
    skeleton, body, actions = load_character(options.before, "bird" if parts.wing else "four-legs")
    if "lid.L" in skeleton.data.bones:
        raise SystemExit(f"animal-joints: {name} already has all its joints")
    clips = {clip: read_poses(skeleton, action, 0, round(action.frame_range[1])) for clip, action in actions.items()}
    skeleton.animation_data_clear()
    for bone in skeleton.pose.bones:
        bone.matrix_basis.identity()
    skeleton.data.pose_position = "REST"
    bpy.context.view_layer.update()
    place = body.matrix_world.copy()
    body.parent = None
    body.matrix_world = place
    for modifier in list(body.modifiers):
        body.modifiers.remove(modifier)
    # The file has a point for each side of a seam. Heat needs one surface.
    only(body)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.remove_doubles(threshold=1e-5)
    bpy.ops.object.mode_set(mode="OBJECT")
    if parts.wing:
        part_feet(body)
    ears = add_bones(body, skeleton, parts)
    weigh(body, skeleton, ears, parts)
    body.data.transform(skeleton.matrix_world.inverted() @ body.matrix_world)
    body.matrix_world.identity()
    body.parent = skeleton
    body.matrix_parent_inverse.identity()
    body.modifiers.new("Armature", "ARMATURE").object = skeleton
    skeleton.data.pose_position = "POSE"
    write_clips(skeleton, {clip: move_parts(skeleton, parts, clip, poses) for clip, poses in clips.items()})
    bpy.ops.export_scene.gltf(filepath=str(options.after), export_format="GLB", export_animation_mode="NLA_TRACKS")
    print(f"animal-joints: {name}: {len(skeleton.data.bones)} bones, {len(body.data.polygons)} triangles")


if __name__ == "__main__":
    main()
