"""Painted signs and their letters."""

import bpy


def words(s, text, x, z, high, look, y=0.0, thick=0.006, most=None, font=None):
    """Painted letters on a board at y, with their middle at x and z."""
    curve = bpy.data.curves.new("words", "FONT")
    curve.body, curve.align_x, curve.resolution_u, curve.size = text, "CENTER", 5 if high > 0.15 else 2, high / 0.7
    if font:
        curve.font = font
    thing = bpy.data.objects.new("words", curve)
    bpy.context.collection.objects.link(thing)
    mesh = thing.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    wide = max(v.co.x for v in mesh.vertices) - min(v.co.x for v in mesh.vertices)
    fit = min(1.0, most / wide) if most else 1.0
    points = [(x + v.co.x * fit, z + v.co.y - high / 2) for v in mesh.vertices]
    front = [s.vert((a, y - thick, b)) for a, b in points]
    back = [s.vert((a, y + 0.002, b)) for a, b in points]
    faces, seen = [], {}
    for polygon in mesh.polygons:
        around = list(polygon.vertices)
        for made, order in ((front, around), (back, around[::-1])):
            faces.append(s.mesh.faces.new([made[i] for i in order]))
        for a, b in zip(around, around[1:] + around[:1]):
            seen[(a, b)] = True
    for a, b in seen:
        if (b, a) not in seen:
            faces.append(s.mesh.faces.new((front[a], front[b], back[b], back[a])))
    s.close(faces, look)
    bpy.data.objects.remove(thing)
    bpy.data.curves.remove(curve)


def sign(s, x, z, w, h, board, text, letters, rim, shade=None):
    """A painted board in a frame, held off the wall."""
    s.box((x - w / 2, x + w / 2), (-0.022, 0.0), (z, z + h), board, 0, 0.004)
    for a, b, c, d in (
        (x - w / 2, x + w / 2, z, z + 0.035),
        (x - w / 2, x + w / 2, z + h - 0.035, z + h),
        (x - w / 2, x - w / 2 + 0.035, z + 0.035, z + h - 0.035),
        (x + w / 2 - 0.035, x + w / 2, z + 0.035, z + h - 0.035),
    ):
        s.box((a, b), (-0.040, 0.004), (c, d), rim, 0, 0.005)
    if shade:
        words(s, text, x + 0.018, z + h / 2 - 0.018, h * 0.46, shade, -0.022, 0.003, w - 0.36)
    words(s, text, x, z + h / 2, h * 0.46, letters, -0.022, 0.007, w - 0.36)


def sign_small(s, x, z, w, h, board, text, look):
    """A small painted plate with a few short lines."""
    s.box((x - w / 2, x + w / 2), (-0.016, 0.0), (z, z + h), board, 0, 0.003)
    lines = text.split("\n")
    for i, line in enumerate(lines):
        words(s, line, x, z + h * (1 - (i + 0.5) / len(lines)), h * 0.24, look, -0.016, 0.003, w * 0.84)
