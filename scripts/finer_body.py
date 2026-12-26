"""Makes the fine copy of a person or an animal: more triangles, from the detailed model that it came from.

Run it inside Blender: `finer_body.py -- BODY.glb DETAILED.glb AFTER.glb [--triangles 24000] [--kind animal]`.
BODY is the person or animal of the game. DETAILED is the model from which `bake_body.py` made BODY. AFTER has the
skeleton of BODY and the layout of its picture, so the picture and every coat of BODY fit it. It holds no
picture and no clip.
"""

import argparse
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).parent))
from animal_joints import keep_feet_apart, part_feet, weigh_face
from bake_body import follow, islands, join_corners, lighter, load, only, points, stand_like, tidy_weights
from mesh_tools.animal_parts import ANIMALS

# How far the two surfaces may be from each other, in shares of the height.
REACH = 0.012
# Two places belong together when their surfaces look the same way: the cosine between them.
SAME_WAY = 0.3
# The two surfaces are laid on each other in this many steps, with the nearest share of the corners.
STEPS, NEAREST = 8, 0.85
# The light of a corner is read this far on the way to the middle of its triangle, so that each side of a
# crease gets its own.
INWARDS = 0.25
# Two sides of a corner share their light when they differ less than this: the cosine of 35 degrees.
ONE_LIGHT = 0.82


def faces_of(thing):
    """The corners of each triangle, and its normal."""
    thing.data.calc_loop_triangles()
    faces = np.array([face.vertices for face in thing.data.loop_triangles])
    corners = points(thing)[faces]
    normals = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
    return faces, normals / np.maximum(np.linalg.norm(normals, axis=1, keepdims=True), 1e-12)


def tree_of(corners, faces):
    return BVHTree.FromPolygons([Vector(corner) for corner in corners], [tuple(face) for face in faces.tolist()])


def lay_on(detailed, body, placed=False):
    """Moves the detailed model exactly onto the body. Returns the gap that is left, in metres."""
    if not placed:
        stand_like(detailed, body)
    join_corners(detailed)
    faces, _ = faces_of(detailed)
    here, wanted = points(detailed), points(body)
    for _ in range(STEPS):
        tree = tree_of(here, faces)
        hits = [tree.find_nearest(Vector(corner)) for corner in wanted]
        away = np.array([hit[3] for hit in hits])
        near = away <= np.quantile(away, NEAREST)
        ours, theirs = np.array([hit[0] for hit in hits])[near], wanted[near]
        middle, target = ours.mean(axis=0), theirs.mean(axis=0)
        scale = ((ours - middle) * (theirs - target)).sum() / ((ours - middle) ** 2).sum()
        here = (here - middle) * scale + target
    detailed.data.vertices.foreach_set("co", here.astype(np.float32).ravel())
    detailed.data.update()
    return float(np.median(away))


class Layout:
    """Where each place of the body is in its picture."""

    def __init__(self, body):
        mesh = body.data
        self.reach = REACH * body.dimensions.z
        self.faces, self.normals = faces_of(body)
        self.corners = points(body)[self.faces]
        self.tree = tree_of(points(body), self.faces)
        loops = np.array([face.loops for face in mesh.loop_triangles])
        self.uv = np.array([loop.uv for loop in mesh.uv_layers.active.data])[loops]
        piece_of = {face: number for number, piece in enumerate(islands(mesh)) for face in piece}
        self.pieces = np.array([piece_of[face.polygon_index] for face in mesh.loop_triangles])

    def face_at(self, place, normal):
        """The triangle of the body that belongs to this place of the detailed model."""
        place, normal = Vector(place), Vector(normal)
        if normal.length:
            hits = [self.tree.ray_cast(place, way, self.reach) for way in (normal, -normal)]
            hits = [hit for hit in hits if hit[0] and hit[1].dot(normal) > SAME_WAY]
            if hits:
                return min(hits, key=lambda hit: hit[3])[2]
        near = [hit for hit in self.tree.find_nearest_range(place, self.reach) if hit[1].dot(normal) > SAME_WAY]
        return min(near, key=lambda hit: hit[3])[2] if near else self.tree.find_nearest(place)[2]

    def read(self, faces, places):
        """The place in the picture, for places on or beside these triangles."""
        one, two, three = self.corners[faces].transpose(1, 0, 2)
        right, up, away = two - one, three - one, places - one
        a, b, c = (right * right).sum(1), (right * up).sum(1), (up * up).sum(1)
        d, e = (away * right).sum(1), (away * up).sum(1)
        room = np.maximum(a * c - b * b, 1e-18)
        along, across = (c * d - b * e) / room, (a * e - b * d) / room
        uv = self.uv[faces]
        return uv[:, 0] + along[:, None] * (uv[:, 1] - uv[:, 0]) + across[:, None] * (uv[:, 2] - uv[:, 0])


def share_layout(detailed, body):
    """Gives the detailed model the layout of the body.

    A triangle on a seam belongs to one side of it, and reaches a little over the edge of its piece, where the
    picture goes on for some texels.
    """
    layout = Layout(body)
    mesh = detailed.data
    faces, normals = faces_of(detailed)
    corners = points(detailed)
    own = np.array([layout.face_at(place, normal) for place, normal in zip(corners, (vert.normal for vert in mesh.vertices))])
    of_face = np.array([layout.face_at(place, normal) for place, normal in zip(corners[faces].mean(axis=1), normals)])
    pieces = np.repeat(layout.pieces[of_face], 3)
    verts = faces.ravel()
    source = np.where(layout.pieces[own[verts]] == pieces, own[verts], np.repeat(of_face, 3))
    uv = layout.read(source, corners[verts])
    # All triangles of a piece must agree about a corner, or the piece falls apart.
    _, which = np.unique(np.stack([verts, pieces], axis=1), axis=0, return_inverse=True)
    which = which.reshape(-1)
    count = np.bincount(which)
    uv = np.stack([np.bincount(which, uv[:, axis]) / count for axis in (0, 1)], axis=1)[which]
    while mesh.uv_layers:
        mesh.uv_layers.remove(mesh.uv_layers[0])
    places = np.zeros((len(mesh.loops), 2), np.float32)
    places[np.array([face.loops for face in mesh.loop_triangles]).ravel()] = uv
    mesh.uv_layers.new(name="UVMap").data.foreach_set("uv", places.ravel())


class Light:
    """How the light falls on the detailed model."""

    def __init__(self, detailed):
        self.faces, self.normals = faces_of(detailed)
        self.corners = points(detailed)
        self.tree = tree_of(self.corners, self.faces)
        self.reach = REACH * detailed.dimensions.z / 2
        self.smooth = np.array([vert.normal for vert in detailed.data.vertices])

    def at(self, place, normal):
        place, normal = Vector(place), Vector(normal)
        hits = [self.tree.ray_cast(place, way, self.reach) for way in (normal, -normal)]
        hits = [hit for hit in hits if hit[0] and hit[1].dot(normal) > SAME_WAY]
        if not hits:
            return normal
        _, _, face, _ = min(hits, key=lambda hit: hit[3])
        light = Vector(self.smooth[self.faces[face]].sum(axis=0)).normalized()
        return light if light.dot(normal) > SAME_WAY else normal


def take_light(body, light):
    """Lights each corner as the detailed model is lit there. A crease stays sharp, and the rest is smooth."""
    mesh = body.data
    around = [[] for _ in mesh.vertices]
    for face in mesh.polygons:
        for loop, vert in zip(face.loop_indices, face.vertices):
            place = mesh.vertices[vert].co.lerp(face.center, INWARDS)
            around[vert].append((loop, light.at(place, face.normal) * face.area))
    normals = np.zeros((len(mesh.loops), 3))
    for sides in around:
        groups = []
        for loop, side in sorted(sides, key=lambda it: -it[1].length):
            group = next((it for it in groups if it[0].normalized().dot(side.normalized()) > ONE_LIGHT), None)
            if group is None:
                groups.append(group := [Vector(), []])
            group[0] += side
            group[1].append(loop)
        for total, loops in groups:
            normals[loops] = total.normalized()
    mesh.normals_split_custom_set(normals)


def save(fine, skeleton, name, path):
    """Writes the fine copy under the name of the plain one: its shape and its skeleton only."""
    for thing in list(bpy.data.objects):
        if thing not in (fine, skeleton):
            bpy.data.objects.remove(thing)
    # The plain file holds the picture and the clips.
    fine.data.materials.clear()
    for action in list(bpy.data.actions):
        bpy.data.actions.remove(action)
    bpy.data.orphans_purge()
    fine.name = fine.data.name = name
    fine.data.transform(skeleton.matrix_world.inverted())
    fine.parent = skeleton
    fine.modifiers.new("Armature", "ARMATURE").object = skeleton
    skeleton.data.pose_position = "POSE"
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", export_animations=False)


def main():
    options = argparse.ArgumentParser()
    options.add_argument("body", type=Path)
    options.add_argument("detailed", type=Path)
    options.add_argument("after", type=Path)
    options.add_argument("--triangles", type=int, default=24000)
    options.add_argument("--kind", choices=("person", "animal"), default="person")
    options.add_argument("--here", action="store_true", help="DETAILED already stands in its place, see fit_animal.py")
    options = options.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    body, skeleton = load(options.body)
    skeleton.data.pose_position = "REST"
    bpy.context.view_layer.update()
    fine, _ = load(options.detailed)
    gap = lay_on(fine, body, options.here)
    if options.kind == "animal" and ANIMALS[options.body.stem].wing:
        part_feet(fine)
    share_layout(fine, body)
    light = Light(fine)
    follow(fine, body)
    lighter(fine, options.triangles, options.kind)
    only(fine)
    tidy_weights(fine)
    if options.kind == "animal":
        # The few points of BODY around an eye are too coarse for a lid that closes.
        if ANIMALS[options.body.stem].wing:
            keep_feet_apart(fine)
        weigh_face(fine, ANIMALS[options.body.stem])
        tidy_weights(fine)
    take_light(fine, light)
    save(fine, skeleton, body.name, options.after)
    print(f"finer-body: {options.after.name}: {len(fine.data.polygons)} triangles, {1000 * gap:.2f} mm between the surfaces")


if __name__ == "__main__":
    main()
