"""The light copy of a finished building, which shows from afar with the same picture."""

import bmesh
import bpy
import numpy as np

from .layout import groups

# A part that is smaller than this along its second longest side is thinner than a pixel, in metres.
THIN = 0.018
# The same for its longest side.
SHORT = 0.065


def seen_from_afar(mesh):
    """Whether each point belongs to a part that still shows from 45 metres away."""
    points = np.array([v.co for v in mesh.vertices])
    part = groups(len(points), [(e.vertices[0], e.vertices[1]) for e in mesh.edges])
    seen = np.zeros(len(points), bool)
    order = np.argsort(part, kind="stable")
    for verts in np.split(order, np.nonzero(np.diff(part[order]))[0] + 1):
        spread = points[verts] - points[verts].mean(0)
        sides = np.sort(np.ptp(spread @ np.linalg.eigh(spread.T @ spread)[1], axis=0))
        seen[verts] = sides[2] > SHORT and sides[1] > THIN
    return seen


def between_patches(shape):
    """The edges where the picture jumps from one patch to another."""
    where = shape.loops.layers.uv.active
    if where is None:
        return []

    def jumps(edge):
        if len(edge.link_loops) != 2:
            return False
        one, other = edge.link_loops
        ends = [(one, other.link_loop_next), (one.link_loop_next, other)]
        return any((a[where].uv - b[where].uv).length > 1e-5 for a, b in ends)

    return [edge for edge in shape.edges if jumps(edge)]


def light_copy(thing, most):
    """Leaves out what nobody sees from afar, then joins faces until at most `most` triangles are left.

    The patches of the picture come apart first, because an edge that is open keeps its place. Otherwise the thin
    sheets of a roof shrink to splinters.
    """
    copy = thing.copy()
    copy.data = thing.data.copy()
    copy.name = copy.data.name = f"{thing.name}-light"
    bpy.context.scene.collection.objects.link(copy)
    seen = seen_from_afar(copy.data)
    shape = bmesh.new()
    shape.from_mesh(copy.data)
    shape.verts.ensure_lookup_table()
    bmesh.ops.delete(shape, geom=[v for v, stays in zip(shape.verts, seen) if not stays], context="VERTS")
    bmesh.ops.split_edges(shape, edges=between_patches(shape))
    shape.to_mesh(copy.data)
    shape.free()
    left = len(copy.data.polygons)
    if left > most:
        fewer = copy.modifiers.new("fewer", "DECIMATE")
        fewer.ratio = most / left
        fewer.use_collapse_triangulate = True
        with bpy.context.temp_override(object=copy, active_object=copy, selected_objects=[copy]):
            bpy.ops.object.modifier_apply(modifier="fewer")
    # Joined faces may leave two of the same three corners.
    copy.data.validate()
    copy.data.set_sharp_from_angle(angle=0.6)
    print("LIGHT", copy.name, len(thing.data.polygons), "to", left, "to", len(copy.data.polygons), "triangles")
    return copy
