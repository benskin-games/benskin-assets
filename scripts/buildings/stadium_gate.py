"""The gate of the stadium with its two booths and its football, and the wall around it."""

import math

import bmesh
from mathutils import Vector

from . import civic, fittings, looks, signs, things, works
from .solid import moved
from .stadium import EARTH_RED, NAVY


def booth(s, way):
    """One of the two houses that sell tickets, with a leaf of the open gate behind it."""
    a, b = sorted((way * 3.6, way * 6.9))
    x, y = (a + b) / 2, (-1.5, 1.5)
    found = {
        name: [civic.panes(way_ * x, 1.32, 1.45, 1.0, looks.WHITE_PAINT, 3, barred=True)]
        for name, way_ in (("front", 1), ("back", -1))
    }
    found["left" if way > 0 else "right"] = [civic.door(0.4 * way, 0.1, 0.85, 2.05, works.BRIGHT_BLUE, works.WHITE)]
    civic.hull(s, (a, b), y, (0.0, 3.32), looks.CREAM, found, NAVY, 0.85)
    s.box((a - 0.3, b + 0.3), (-1.8, 1.8), (3.30, 3.50), looks.CEMENT, 0, 0.05, 3)
    s.box((a - 0.02, b + 0.02), (-1.52, 1.52), (3.48, 3.62), looks.CEMENT, -4, 0.02)
    with s.at(moved(x, y[0])):
        signs.sign(s, 0, 2.58, 2.5, 0.54, (looks.BLUE[0], "paint"), "GUICHET", looks.WHITE, works.WHITE)
        s.box((-0.85, 0.85), (-0.30, 0.02), (1.20, 1.27), looks.WOOD, 0, 0.012)
        things.lamp(s, way * 1.35, 2.35)
        fittings.papers(s, -way * 1.2, 1.45, 3)
    x = way * 3.45
    for i in range(12):
        y, high = 1.62 + 0.25 * i, 2.30 + 0.30 * math.sin(math.pi * i / 11)
        s.tube([(x, y, 0.14), (x, y, high)], 0.017, works.BRIGHT_BLUE, 0, 6)
        s.loft(
            [
                [(x + r * math.cos(q), y + r * math.sin(q), z) for q in (0, 1.57, 3.14, 4.71)]
                for r, z in ((0.012, high - 0.02), (0.034, high + 0.03), (0.004, high + 0.14))
            ],
            works.YELLOW,
        )
    for z in (0.24, 1.25, 2.12):
        s.box((x - 0.022, x + 0.022), (1.56, 4.41), (z - 0.025, z + 0.025), works.BRIGHT_BLUE, -4, 0.004)


def ball(s, x, y, z, r):
    """A football of leather: twelve dark pieces between twenty light ones, each a little swollen."""
    shape = bmesh.new()
    bmesh.ops.create_icosphere(shape, subdivisions=1, radius=1)
    shape.verts.ensure_lookup_table()
    middle = Vector((x, y, z))

    def patch(line, look):
        heart = sum(line, Vector()).normalized()
        rings = []
        for t, out in ((1.0, 0.975), (0.95, 1.0), (0.62, 1.012), (0.2, 1.016)):
            ring = []
            for a, b in zip(line, [*line[1:], line[0]]):
                ring += [heart.lerp(a.lerp(b, u), t).normalized() * out * r + middle for u in (0.0, 0.34, 0.67)]
            rings.append(ring)
        s.loft([[middle + (p - middle) * 0.93 for p in rings[0]], *rings], look)

    for vert in shape.verts:
        n = vert.co.normalized()
        u = n.orthogonal().normalized()
        w = n.cross(u)
        near = sorted((e.other_vert(vert).co for e in vert.link_edges), key=lambda c: math.atan2(c.dot(w), c.dot(u)))
        patch([(vert.co * 2 + c).normalized() for c in near], looks.DARK)
    for face in shape.faces:
        a, b, c = (v.co for v in face.verts)
        patch([(p * 2 + q).normalized() for p, q in ((a, b), (b, a), (b, c), (c, b), (c, a), (a, c))], looks.WHITE)
    shape.free()


def gate(s):
    """Its middle lies between the front of the booths and the end of the open leaves."""
    with s.at(moved(y=-1.31)):
        arch(s)


def arch(s):
    """Two booths, and an arch over the way in, with a football on it."""
    for way in (-1, 1):
        booth(s, way)
    section = (
        (5.02, -0.30),
        (5.02, 0.30),
        (5.08, 0.36),
        (5.52, 0.36),
        (5.58, 0.30),
        (5.58, -0.30),
        (5.52, -0.36),
        (5.08, -0.36),
    )
    count = 40
    turns = [math.pi * i / count for i in range(count + 1)]
    s.loft([[(math.cos(t) * r, y, 3.55 + math.sin(t) * (r - 2.45)) for r, y in section] for t in turns], looks.CREAM)
    for way in (-1, 1):
        line = ((5.18, 0.34), (5.42, 0.34), (5.42, 0.385), (5.18, 0.385))
        s.loft(
            [[(math.cos(t) * r, way * y, 3.55 + math.sin(t) * (r - 2.45)) for r, y in line] for t in turns], EARTH_RED
        )
    s.tube([(-4.2, 0, 4.15), (4.2, 0, 4.15)], 0.055, works.STEEL, 0, 12)
    s.box((-2.1, 2.1), (-0.115, 0.115), (4.22, 5.32), works.YELLOW, 0, 0.03, 2)
    for way in (0, 1):
        with s.at(moved(turn=math.pi * way)):
            signs.words(s, "STADE", 0, 4.77, 0.82, looks.BLUE, -0.115, 0.05)
            for a, b, c, d in (
                (-2.1, 2.1, 4.22, 4.29),
                (-2.1, 2.1, 5.25, 5.32),
                (-2.1, -2.03, 4.29, 5.25),
                (2.03, 2.1, 4.29, 5.25),
            ):
                s.box((a, b), (-0.14, -0.10), (c, d), works.RED, 0, 0.004)
    for x in (-1.6, 1.6):
        s.tube([(x, 0, 5.28), (x, 0, 6.52)], 0.028, works.STEEL, 0, 8)
    s.turned([(0.52, 6.62), (0.52, 6.70), (0.40, 6.78), (0.36, 6.80)], looks.CEMENT, 0, 24)
    ball(s, 0, 0, 7.37, 0.80)


def wall(s, words=None):
    """Eight metres of the wall around the stadium, painted on both sides."""
    high = 2.5
    for a, b in ((-3.86, -0.02), (0.02, 3.86)):
        s.box((a, b), (-0.09, 0.09), (0.0, high), looks.CREAM, s.random.uniform(-4, 3), 0.01)
        s.box((a, b), (-0.115, 0.115), (0.0, 0.55), NAVY, s.random.uniform(-4, 3), 0.012)
        s.box((a, b), (-0.17, 0.17), (high - 0.01, high + 0.10), looks.CEMENT, 0, 0.022, 2)
    for x in (-3.88, 0.0, 3.88):
        half = 0.12 if x else 0.15
        s.box((x - half, x + half), (-0.19, 0.19), (0.0, high + 0.17), looks.CREAM, -4, 0.02, 2)
        s.loft(
            [
                [(x + a * half * u, b * 0.19 * u, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                for u, z in ((1.0, high + 0.165), (1.02, high + 0.21), (0.5, high + 0.28))
            ],
            looks.CEMENT,
        )
    irons = (-3.65, -2.75, -1.85, -0.95, 0.35, 1.25, 2.15, 3.05, 3.65)
    for x in irons:
        lean = s.random.uniform(-0.02, 0.02)
        s.tube([(x, 0, high + 0.06), (x + lean, lean, high + 0.36)], 0.012, looks.IRON, 0, 6)
    for z in (0.24, 0.33):
        s.tube([(x, 0, high + z - 0.012 * (i % 2)) for i, x in enumerate(irons)], 0.006, looks.IRON, 0, 5)
        for i in range(34):
            x = -3.6 + 0.217 * i
            s.tube(
                [(x - 0.022, -0.02, high + z - 0.016), (x + 0.022, 0.02, high + z + 0.012)], 0.0035, looks.IRON, 0, 3
            )
    for turn in (0, math.pi):
        with s.at(moved(y=-0.09 if not turn else 0.09, turn=turn)):
            if words:
                for x, board, text, ink in (
                    (-1.95, NAVY, words[0], looks.WHITE),
                    (1.95, EARTH_RED, words[1], looks.YELLOW),
                ):
                    s.box((x - 1.62, x + 1.62), (-0.022, 0.0), (0.84, 2.24), looks.WHITE_PAINT, 0, 0.006)
                    s.box((x - 1.55, x + 1.55), (-0.030, 0.0), (0.91, 2.17), (board[0], "paint"), 0, 0.004)
                    signs.words(s, text, x, 1.55, 0.62, ink, -0.030, 0.008, 2.8)
            else:
                for j, look in enumerate((NAVY, EARTH_RED, looks.YELLOW_WALL)):
                    for a, b in ((-3.74, -0.17), (0.17, 3.74)):
                        s.box((a, b), (-0.010, 0.0), (0.66 + 0.13 * j, 0.78 + 0.13 * j), look, 0, 0)
                for x, z, w in ((-2.6, 1.55, 0.62), (1.5, 1.40, 0.70), (3.1, 1.95, 0.34)):
                    things.fallen_plaster(s, x * (1 if not turn else -1), z, w, w * 0.8, int(z * 9))


def wall_with_words(s):
    wall(s, ("ALLEZ", "LES ZEBUS"))
