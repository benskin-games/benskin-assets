"""The light copy of a character: fewer triangles, but every finger."""

import re

import bmesh
import bpy
import numpy as np

from mesh_tools.shape import Rejected
from mesh_tools.skeleton import MOST_BONES

# The bones of a hand that can close, and the most points of a finger that is a piece of its own.
FINGER_BONE = re.compile(r"(Fingers\d|Thumb)$")
MOST_OF_A_FINGER = 60
# An end of the body may come this much closer when triangles go, in metres.
LOST_END = 0.01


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


def points_of(body):
    return np.array([vert.co for vert in body.data.vertices])


def keep_ends(body, before):
    """Moves a point back to each end of the body that went away, such as the tip of a horn."""
    now = points_of(body)
    for axis in range(3):
        for end, sign in ((before[:, axis].argmax(), 1), (before[:, axis].argmin(), -1)):
            if sign * before[end, axis] - (sign * now[:, axis]).max() > LOST_END:
                nearest = int(np.linalg.norm(now - before[end], axis=1).argmin())
                body.data.vertices[nearest].co = now[nearest] = before[end]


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
    whole = points_of(body)
    bpy.context.view_layer.objects.active = body
    fewer = body.modifiers.new("Fewer", "DECIMATE")
    fewer.ratio = most / before
    fewer.use_collapse_triangulate = True
    # Before the bones move the mesh.
    bpy.ops.object.modifier_move_to_index(modifier=fewer.name, index=0)
    bpy.ops.object.modifier_apply(modifier=fewer.name)
    keep_ends(body, whole)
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
