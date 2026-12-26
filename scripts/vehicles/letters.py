"""Words as flat shapes, from the font that comes with Blender."""

import bpy
from mathutils import Vector


def shapes(words, high, round=3):
    """The triangles of some words, in a plane, with their middle at 0. `high` is the height of a capital, in metres."""
    curve = bpy.data.curves.new("words", "FONT")
    curve.body, curve.align_x, curve.resolution_u, curve.size = words, "CENTER", round, high / 0.7
    thing = bpy.data.objects.new("words", curve)
    bpy.context.collection.objects.link(thing)
    mesh = thing.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    mesh.calc_loop_triangles()
    found = [[(mesh.vertices[i].co.x, mesh.vertices[i].co.y - high / 2) for i in it.vertices] for it in mesh.loop_triangles]
    bpy.data.objects.remove(thing)
    bpy.data.curves.remove(curve)
    return found


def letters(v, words, at, across, up, high, colour, shade=1.0, round=1):
    """Puts words on a small thing, as faces that lie right on it."""
    for corners in shapes(words, high, 3 if v.is_fine else round):
        verts = [v.kit.mesh.verts.new(Vector(at) + across * x + up * y) for x, y in corners]
        face = v.kit.mesh.faces.new(verts)
        face.normal_update()
        if face.normal.dot(across.cross(up)) < 0:
            face.normal_flip()
        v.kit.paint(face, colour, shade)
