"""The shape of a mesh: loading, checks, size, and its parts, sides and holes."""

from collections import defaultdict

import bmesh
import bpy
import numpy as np

# A round part turns less than this from one face to the next, in radians: 80 degrees.
ROUND_TURN = 1.4


class Rejected(Exception):
    """The mesh breaks a rule, so no clean version is written."""


def load(source):
    """Imports one GLB as a single object, with the vertices of its seams joined again."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source), import_shading="FLAT")
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    if len(meshes) != 1 or len(meshes[0].data.materials) != 1:
        raise Rejected("expected one mesh with one material")
    thing = meshes[0]
    thing.data.transform(thing.matrix_world)
    thing.parent = None
    thing.matrix_world.identity()
    thing.name = thing.data.name = source.stem
    mesh = bmesh.new()
    mesh.from_mesh(thing.data)
    bmesh.ops.remove_doubles(mesh, verts=mesh.verts, dist=max(thing.dimensions) * 1e-5)
    mesh.faces.ensure_lookup_table()
    return thing, mesh


def check_shape(mesh, limit, sheets=False):
    """Counts the triangles. Only a mesh with sheets, such as leaves and cloth, may have open edges."""
    triangles = sum(len(face.verts) - 2 for face in mesh.faces)
    if triangles > limit:
        raise Rejected(f"{triangles} triangles, over the limit of {limit}")
    holes = sum(len(edge.link_faces) != 2 for edge in mesh.edges)
    if holes and not sheets:
        raise Rejected(f"a part has a hole: {holes} edges do not join two faces")
    return triangles


def resize(mesh, length):
    """Sets the longest horizontal side, and puts the origin on the ground in the centre."""
    points = np.array([vert.co for vert in mesh.verts])
    low, high = points.min(axis=0), points.max(axis=0)
    centre = [(low[0] + high[0]) / 2, (low[1] + high[1]) / 2, low[2]]
    points = (points - centre) * (length / max(high[:2] - low[:2]))
    for vert, point in zip(mesh.verts, points):
        vert.co = point
    return np.ptp(points, axis=0)


def find_parts(mesh):
    """Lists the faces of each part. A part is a group of faces that touch."""
    parts, seen = [], set()
    for first in mesh.faces:
        if first in seen:
            continue
        seen.add(first)
        part = [first]
        for face in part:
            for near in (f for edge in face.edges for f in edge.link_faces if f not in seen):
                seen.add(near)
                part.append(near)
        parts.append(part)
    return parts


def round_off(mesh):
    """Lets the light flow over the parts without a sharp edge, such as a fruit. The others stay flat."""
    mesh.normal_update()
    for part in find_parts(mesh):
        edges = {edge for face in part for edge in face.edges}
        if all(edge.calc_face_angle(np.pi) < ROUND_TURN for edge in edges):
            for thing in (*part, *edges):
                thing.smooth = True


def find_sides(part):
    """Groups the faces of a part by the direction they look at: up, down, left..."""
    sides = defaultdict(list)
    for face in part:
        axis = max(range(3), key=lambda i: abs(face.normal[i]))
        sides[axis, face.normal[axis] > 0].append(face)
    return list(sides.values())


def is_flat(face, flat):
    """Says whether this script added the face, so the old texture has nothing for it."""
    return flat is not None and face[flat] == 1


def longest_side(piece):
    """The longest side of the box around a piece, in metres."""
    points = np.array([vert.co for face in piece for vert in face.verts])
    return np.ptp(points, axis=0).max()


def middle_of(piece):
    points = np.array([vert.co for face in piece for vert in face.verts])
    return (points.min(axis=0) + points.max(axis=0)) / 2


def within(point, box):
    return all(low <= value <= high for low, value, high in zip(box[:3], point, box[3:]))


def pieces_at(mesh, box):
    """Lists the pieces whose middle is in a box: x, y and z of one corner, then of the other."""
    found = [piece for piece in find_parts(mesh) if within(middle_of(piece), box)]
    if not found:
        raise Rejected(f"no piece has its middle in the box {box}")
    return found


def find_holes(mesh):
    """Lists the holes. Each one is the loops around it, and passes once by each vertex."""
    after = defaultdict(list)
    for edge in mesh.edges:
        if len(edge.link_faces) == 1:
            after[edge.link_loops[0].vert].append(edge.link_loops[0])
    holes = []
    while start := next((vert for vert in mesh.verts if after.get(vert)), None):
        path, here = [], start
        while after[here]:
            path.append(after[here].pop())
            here = path[-1].link_loop_next.vert
            closed = next((i for i, loop in enumerate(path) if loop.vert is here), None)
            if closed is not None:
                holes.append(path[closed:])
                del path[closed:]
        if path:
            raise Rejected("a hole does not close")
    return holes
