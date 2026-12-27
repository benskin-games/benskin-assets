"""The pieces of the port: containers, beams, stairs, striped steel, wheels and lamps.

A container has its lower front left corner at the origin. It is `long` in x, and its doors are at the right.
"""

import math

from mathutils import Vector

from . import looks, signs, works
from .solid import mixed, moved

BLUE, RED, YELLOW, WHITE = works.BRIGHT_BLUE, works.RED, works.YELLOW, works.WHITE
BLACK, STEEL = (looks.DARK[0], "steel"), works.STEEL
BOXES = {
    "red": (mixed(bike_red=0.62, laterite_wet=0.30, laterite=0.08), "steel"),
    "blue": (mixed(cloth_blue=0.72, sky_day=0.10, charcoal=0.18), "steel"),
    "gold": (mixed(ripe_plantain=0.70, laterite=0.30), "steel"),
    "green": (mixed(foliage=0.70, charcoal=0.22, sheet_metal=0.08), "steel"),
    "grey": (mixed(sheet_metal=0.62, wall_cream=0.18, asphalt=0.20), "steel"),
    "wine": (mixed(laterite_wet=0.72, bike_red=0.18, charcoal=0.10), "steel"),
}
LINES = {"blue": "WATA LINE", "red": "ASHIA", "grey": "ESCALE", "green": "KMC"}
LETTERS = (looks.WHITE[0], "coat")
WIDE, HIGH = 2.44, 2.59
FLOOR_WOOD = (mixed(laterite_wet=0.40, asphalt=0.36, laterite_dust=0.24), "wood")


def waves(s, x, z, look, deep=0.036, step=0.28, tone=0.0):
    """A wall of folded steel in one piece. Its outer side stands at y = 0 and looks to -y."""
    count = max(2, round((x[1] - x[0]) / step))
    step = (x[1] - x[0]) / count
    line = [(x[0], 0.0)]
    for i in range(count):
        a = x[0] + step * i
        line += [(a + step * p, q) for p, q in ((0.30, 0.0), (0.43, deep), (0.80, deep), (0.93, 0.0))]
    line += [(x[1], 0.0), (x[1], deep + 0.012), (x[0], deep + 0.012)]
    s.loft([[(p, q, c) for p, q in line] for c in z], look, tone)


def frame(s, long, look, fine=True):
    """The posts and rails of a container, with the cast blocks at its corners."""
    for x in (0.0, long - 0.14):
        for y in (0.0, WIDE - 0.14):
            s.box((x, x + 0.14), (y, y + 0.14), (0.115, HIGH - 0.115), look, -5, 0.010)
    for low, high in ((0.0, 0.15), (HIGH - 0.10, HIGH - 0.005)):
        for y in (0.004, WIDE - 0.074):
            s.box((0.14, long - 0.14), (y, y + 0.07), (low + 0.012, high), look, -8, 0.006)
        for x in (0.004, long - 0.074):
            s.box((x, x + 0.07), (0.14, WIDE - 0.14), (low + 0.012, high), look, -8, 0.006)
    for x in (-0.004, long - 0.166):
        for y in (-0.004, WIDE - 0.166):
            for z in (0.0, HIGH - 0.115):
                s.box((x, x + 0.17), (y, y + 0.17), (z, z + 0.115), looks.RUSTY, 0, 0.012 if fine else 0)
                if fine:
                    face = y - 0.002 if y < 1 else y + 0.164
                    s.box((x + 0.05, x + 0.12), (face, face + 0.008), (z + 0.035, z + 0.085), looks.DARK, 0, 0)


def leaf(s, wide, look, way=1, fine=True):
    """One door seen from outside: it looks to -y and runs from x = 0. Two bars shut it."""
    a, b = sorted((0.0, way * wide))
    s.box((a, b), (0.0, 0.045), (0.0, 2.27), look, 2, 0.006)
    for low, high in ((0.06, 0.70), (0.80, 1.44), (1.54, 2.20)) if fine else ():
        s.box((a + 0.08, b - 0.08), (-0.012, 0.004), (low, high), look, 5, 0.008)
    for part in (0.30, 0.76):
        x = way * wide * part
        s.tube([(x, -0.045, -0.06), (x, -0.045, 2.32)], 0.019, looks.WHITE_IRON, -8, 7)
        for z in (0.02, 0.74, 1.48, 2.18) if fine else (0.02, 2.18):
            s.box((x - 0.05, x + 0.05), (-0.07, 0.0), (z, z + 0.06), looks.IRON, 0, 0)
        s.box(sorted((x, x + way * 0.22)), (-0.078, -0.062), (0.98, 1.02), looks.WHITE_IRON, -14, 0)
    for z in (0.18, 0.84, 1.50, 2.08) if fine else ():
        s.tube([(way * 0.01, -0.012, z), (way * 0.01, -0.012, z + 0.12)], 0.022, looks.IRON, 0, 6)


def container(s, long, colour, sides="fblr", line=None, roof=True, fine=True):
    """`sides` are the walls that somebody can see: front, back, left and right.

    One that nobody can come near is not `fine`: it has no numbers and less on its doors.
    """
    look = BOXES[colour]
    frame(s, long, look, fine)
    z = (0.13, HIGH - 0.09)
    if "f" in sides:
        with s.at(moved(y=0.03)):
            waves(s, (0.13, long - 0.13), z, look)
            if line:
                side_name(s, long, line, fine)
    if "b" in sides:
        with s.at(moved(long, WIDE - 0.03, turn=math.pi)):
            waves(s, (0.13, long - 0.13), z, look)
            if line:
                side_name(s, long, line, fine)
    if "l" in sides:
        with s.at(moved(0.03, WIDE, turn=-math.pi / 2)):
            waves(s, (0.13, WIDE - 0.13), z, look)
            if line and fine:
                signs.words(s, line, WIDE / 2, 2.12, 0.17, LETTERS, 0.0, 0.004, 1.7)
    if "r" in sides:
        for y, way in ((0.13, 1), (WIDE - 0.13, -1)):
            with s.at(moved(long - 0.03, y, 0.15, turn=math.pi / 2)):
                leaf(s, 1.085, look, way, fine)
                if way < 0 and fine:
                    papers(s, -0.55)
    if roof:
        s.box((0.05, long - 0.05), (0.05, WIDE - 0.05), (HIGH - 0.06, HIGH - 0.03), look, 5, 0)
        for i in range(round(long / 0.6)):
            x = 0.30 + 0.6 * i
            s.box((x, x + 0.30), (0.16, WIDE - 0.16), (HIGH - 0.035, HIGH - 0.018), look, 8, 0.006)
    else:
        s.box((0.05, long - 0.05), (0.05, WIDE - 0.05), (HIGH - 0.06, HIGH - 0.03), look, 5, 0)


def side_name(s, long, line, fine=True):
    """The name of the shipping line, large, and the small number at the end."""
    size = 1.0 if long > 8 else 0.62
    signs.words(s, line, long * 0.46, 1.42, size, LETTERS, 0.0, 0.005, long * 0.62)
    if not fine:
        return
    number = f"{line[:3]}U {s.random.randrange(100000, 999999)}"
    signs.words(s, number, long - 0.95, 2.20, 0.13, LETTERS, 0.0, 0.004, 1.25)


def papers(s, x):
    """The number, and the plates with the weights."""
    for z, w, h in ((1.86, 0.62, 0.15), (1.62, 0.44, 0.09)):
        s.box((x - w / 2, x + w / 2), (-0.016, 0.0), (z, z + h), LETTERS, -4, 0)
    s.box((x - 0.14, x + 0.14), (-0.018, 0.0), (0.26, 0.48), looks.WHITE_IRON, -8, 0)


def beam(s, a, b, wide, high, look, up=(0, 0, 1), soft=0.035, tone=0.0):
    """A closed beam of steel with cut edges. `high` runs along `up`."""
    a, b, up = Vector(a), Vector(b), Vector(up)
    way = (b - a).normalized()
    up = (up - way * up.dot(way)).normalized()
    side = way.cross(up)
    w, h, e = wide / 2, high / 2, min(soft, wide / 4, high / 4)
    ring = [(-w + e, -h), (w - e, -h), (w, -h + e), (w, h - e), (w - e, h), (-w + e, h), (-w, h - e), (-w, -h + e)]
    s.loft([[p + side * x + up * z for x, z in ring] for p in (a, b)], look, tone)


def girder(s, a, b, wide, high, look, up=(0, 0, 1), piece=5.0):
    """A long beam, with the plates that join its pieces."""
    a, b = Vector(a), Vector(b)
    beam(s, a, b, wide, high, look, up)
    count, way = round((b - a).length / piece), (b - a).normalized()
    for i in range(1, count):
        p = a.lerp(b, i / count)
        beam(s, p - way * 0.22, p + way * 0.22, wide + 0.05, high + 0.05, look, up, 0.03, -9)


def striped(s, x, y, z, count=4, looks_=(YELLOW, BLACK), flat=False):
    """Steel in yellow and black. The stripes are upright, or lie over each other when `flat`."""
    for i in range(count):
        if flat:
            c = (z[0] + (z[1] - z[0]) * i / count, z[0] + (z[1] - z[0]) * (i + 1) / count)
            s.box(x, y, c, looks_[i % 2], 0, 0)
        else:
            c = (x[0] + (x[1] - x[0]) * i / count, x[0] + (x[1] - x[0]) * (i + 1) / count)
            s.box(c, y, z, looks_[i % 2], 0, 0)


def stairs(s, foot, head, wide, look=YELLOW, rail=True):
    """Steps of steel from one point to another, both on the left edge, with a rail at each side."""
    foot, head = Vector(foot), Vector(head)
    flat = Vector((head.x - foot.x, head.y - foot.y, 0))
    way = flat.normalized()
    right = Vector((way.y, -way.x, 0))
    count = max(2, round((head.z - foot.z) / 0.25))
    for i in range(count):
        p = foot.lerp(head, (i + 0.5) / count)
        beam(s, p, p + right * wide, 0.25, 0.03, STEEL, soft=0.005)
    for e in (0.0, wide):
        a, b = foot + right * e, head + right * e
        beam(s, a, b, 0.05, 0.20, look, soft=0.01)
        if rail:
            up = Vector((0, 0, 1.0))
            s.tube([a + up, b + up], 0.024, look, 3, 6)
            s.tube([a + up * 0.55, b + up * 0.55], 0.016, look, 0, 5)
            for t in (0.03, 0.5, 0.97):
                s.tube([a.lerp(b, t), a.lerp(b, t) + up], 0.020, look, -4, 5)


def wheel(s, x, y, z, r, thick, way=1, rim=WHITE, lugs=0):
    """A wheel of a machine. Its axle runs along x and the open side of the rim looks to `way`."""
    with s.at(moved(x, y, z, turn=0 if way > 0 else math.pi)), s.at(moved(roll=math.pi / 2)):
        t, r = thick / 2, r - 0.02 * (lugs > 0)
        s.turned(
            [(r * 0.62, -t), (r * 0.92, -t), (r, -t * 0.7), (r, t * 0.7), (r * 0.92, t), (r * 0.62, t)],
            looks.RUBBER,
            0,
            22,
        )
        s.turned([(r * 0.62, -t * 0.7), (r * 0.62, t * 0.85), (r * 0.55, t * 0.85), (r * 0.50, t * 0.3)], rim, -6, 18)
        s.turned([(r * 0.20, t * 0.2), (r * 0.20, t * 0.75), (r * 0.12, t * 0.85)], rim, -14, 10)
        for i in range(lugs):
            with s.at(moved(turn=2 * math.pi * i / lugs)):
                s.box((r * 0.90, r + 0.018), (-0.05, 0.05), (-t * 0.8, t * 0.8), looks.RUBBER, 5, 0)


def floodlight(s, x, y, z, turn=0.0, size=1.0):
    """A strong lamp that looks to -y and down."""
    with s.at(moved(x, y, z, turn=turn, tilt=-0.6)):
        a = 0.24 * size
        s.box((-a, a), (-0.02, 0.10), (-a * 0.7, a * 0.7), looks.TIN, -10, 0.015)
        s.box((-a * 0.88, a * 0.88), (-0.03, -0.015), (-a * 0.58, a * 0.58), looks.BULB, 0, 0)
        s.box((-0.03, 0.03), (0.08, 0.22), (-0.03, 0.03), looks.IRON, 0, 0)


def spreader(s, x, y, z, top, long, colour, line=None, turn=0.0):
    """A container on its ropes. The lower edge of the yellow frame that holds it is at z."""
    with s.at(moved(x, y, z, turn=turn)):
        with s.at(moved(-long / 2, -WIDE / 2, -HIGH - 0.03)):
            container(s, long, colour, line=line)
        for way in (-1, 1):
            beam(s, (-long / 2 + 0.02, way * 0.95, 0.16), (long / 2 - 0.02, way * 0.95, 0.16), 0.18, 0.24, YELLOW)
            e = way * (long / 2 - 0.12)
            beam(s, (e, -1.2, 0.16), (e, 1.2, 0.16), 0.24, 0.30, YELLOW)
        s.box((-1.3, 1.3), (-0.8, 0.8), (0.28, 0.70), YELLOW, -4, 0.03)
        s.box((-1.0, 1.0), (-0.5, 0.5), (0.70, 1.00), RED, 0, 0.03)
        s.box((-0.5, 0.3), (-0.35, 0.35), (1.0, 1.24), looks.TIN, -10, 0.02)
        for a in (-0.95, 0.95):
            for b in (-0.62, 0.62):
                with s.at(moved(a, b, 0.95, tilt=math.pi / 2)):
                    s.turned([(0.24, -0.05), (0.30, -0.045), (0.27, 0.0), (0.30, 0.045), (0.24, 0.05)], BLACK, 0, 14)
                for e in (-0.27, 0.27):
                    s.tube([(a + e, b, 0.95), (a + e, b, top - z)], 0.018, looks.IRON, -10, 5)
