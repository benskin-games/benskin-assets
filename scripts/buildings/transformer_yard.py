"""The yard where high voltage becomes low: two transformers, a frame for the cables, and a hut behind a fence."""

import math

from mathutils import Vector

from . import civic, looks, signs, works
from .solid import mixed, moved

FOOT = (8.4, 6.2)
GATE = (-3.2, 0.0)
GREY = (mixed(sheet_metal=0.52, asphalt=0.36, sky_night=0.12), "steel")
CERAMIC = (mixed(laterite_wet=0.72, charcoal=0.28), "plain")
COPPER = (mixed(laterite=0.50, laterite_wet=0.30, ripe_plantain=0.20), "iron")
FRAME = (-6.6, 2.6)
HANGS = (-4.6, -2.0, 0.6)


def fence(s):
    """A low wall with posts and mesh of wire on it, and arms with barbed wire that lean out."""
    x, y = FOOT[0] - 0.12, FOOT[1] - 0.12
    runs = (
        ((-x, -y), (GATE[0], -y)),
        ((GATE[1], -y), (x, -y)),
        ((x, -y), (x, y)),
        ((x, y), (-x, y)),
        ((-x, y), (-x, -y)),
    )
    for a, b in runs:
        long, turn = math.dist(a, b), math.atan2(b[1] - a[1], b[0] - a[0])
        with s.at(moved(*a, turn=turn)):
            s.box(
                (-0.09, long - 0.09 if (b[0] == a[0]) or b[1] > 0 else long),
                (-0.10, 0.10),
                (0.0, 0.72),
                looks.CEMENT,
                s.random.uniform(-5, 3),
                0.015,
                2,
            )
            count = max(2, round(long / 2.05))
            for i in range(count + (b[1] < 0)):
                e = long * i / count
                s.box(
                    (e - 0.055, e + 0.055), (-0.055, 0.055), (0.70, 2.25), looks.CEMENT, s.random.uniform(-6, 6), 0.012
                )
                s.tube([(e, 0, 2.2), (e, -0.04, 2.62) if abs(a[0]) > 8 else (e, 0.02, 2.62)], 0.018, looks.IRON, 0, 5)
            for z in (0.80, 1.45, 2.16):
                s.tube([(0, -0.06, z), (long, -0.06, z)], 0.007, looks.IRON, 0, 4)
            mesh(s, (0.0, long), (0.78, 2.18))
            for i in range(3):
                z = 2.30 + 0.13 * i
                s.tube([(long * k / 12, 0.0, z - 0.025 * (k % 2)) for k in range(13)], 0.006, looks.IRON, 0, 4)


def mesh(s, x, z, step=0.19):
    """Crossed wires. Their ends lie on the edge of the field."""
    high = z[1] - z[0]
    count = int((x[1] - x[0] + high) / step)
    for i in range(count):
        for way in (0, 1):
            a = x[0] - high + step * (i + 0.5)
            ends = []
            for e in (max(a, x[0]), min(a + high, x[1])):
                u = e - a
                ends.append((e, z[0] + (u if way else high - u)))
            (p, q), (r, t) = ends
            if r - p > 0.05:
                y = -0.066 + 0.012 * way
                w = 0.005
                s.loft(
                    [[(e - w, y, c + w), (e + w, y, c - w), (e, y + 0.006, c)] for e, c in ((p, q), (r, t))],
                    looks.TIN,
                    -4,
                )


def gate(s):
    y = -FOOT[1] + 0.12
    with s.at(moved(y=y)):
        for e in GATE:
            s.box((e - 0.13, e + 0.13), (-0.12, 0.13), (0.0, 2.5), looks.CEMENT, 4, 0.018, 2)
            s.loft(
                [
                    [(e - 0.15, -0.095, 2.5), (e + 0.15, -0.095, 2.5), (e + 0.15, 0.15, 2.5), (e - 0.15, 0.15, 2.5)],
                    [(e - 0.03, 0.0, 2.6), (e + 0.03, 0.0, 2.6), (e + 0.03, 0.05, 2.6), (e - 0.03, 0.05, 2.6)],
                ],
                looks.CEMENT,
            )
        a, b = GATE[0] + 0.16, GATE[1] - 0.16
        middle = (a + b) / 2
        for p, q in ((a, middle - 0.015), (middle + 0.015, b)):
            for e in (p + 0.025, q - 0.025):
                s.tube([(e, 0, 0.18), (e, 0, 2.3)], 0.026, works.BRIGHT_BLUE, 0, 8)
            for z in (0.2, 1.05, 2.28):
                s.tube([(p, 0, z), (q, 0, z)], 0.024, works.BRIGHT_BLUE, 0, 8)
            s.box((p + 0.05, q - 0.05), (-0.005, 0.005), (0.22, 1.03), works.BRIGHT_BLUE, -6, 0)
            with s.at(moved(y=0.06)):
                mesh(s, (p + 0.05, q - 0.05), (1.07, 2.26))
        s.tube([(middle - 0.08, -0.05, 1.12), (middle + 0.08, -0.05, 1.12)], 0.02, looks.IRON, 0, 6)
        s.box((middle - 0.05, middle + 0.05), (-0.10, -0.05), (0.94, 1.08), works.YELLOW, 0, 0.01)


def insulator(s, points, look=CERAMIC, r=0.095, discs=7):
    """A chain of discs that keeps the cable away from the steel, from the first point to the second."""
    a, b = (Vector(p) for p in points)
    turn = (b - a).to_track_quat("Z", "Y").to_matrix().to_4x4()
    turn.translation = a
    long = (b - a).length
    with s.at(turn):
        line = [(0.03, 0.0)]
        for i in range(discs):
            z = long * (i + 0.5) / discs
            line += [(0.035, z - 0.030), (r, z - 0.012), (r, z + 0.002), (0.035, z + 0.028)]
        s.turned([*line, (0.03, long)], look, 0, 12)


def transformer(s, x, y):
    """A tank of steel with fins that cool its oil, a small tank above, and its insulators."""
    with s.at(moved(x, y)):
        s.box((-1.55, 1.55), (-1.25, 1.25), (0.1, 0.34), looks.CEMENT, 0, 0.03, 2)
        for e in (-0.7, 0.7):
            s.box((e - 0.09, e + 0.09), (-0.95, 0.95), (0.34, 0.46), looks.IRON, 0, 0.01)
        s.box((-1.05, 1.05), (-0.62, 0.62), (0.46, 2.02), GREY, 0, 0.03, 2)
        s.box((-1.13, 1.13), (-0.70, 0.70), (2.0, 2.08), GREY, -5, 0.012)
        for i in range(12):
            e = -1.06 + 2.12 * i / 11
            for d in (-0.66, 0.66):
                s.tube([(e, d, 1.98), (e, d, 2.11)], 0.018, looks.IRON, 0, 6)
        for way in (-1, 1):
            for i in range(13):
                e = -0.93 + 1.86 * i / 12
                s.box(
                    (e - 0.013, e + 0.013),
                    sorted((way * 0.64, way * 1.02)),
                    (0.62, 1.84),
                    GREY,
                    s.random.uniform(-7, 5),
                    0.005,
                )
            for z in (0.72, 1.74):
                s.tube([(-0.96, way * 0.98, z), (0.96, way * 0.98, z)], 0.035, GREY, -4, 8)
        s.tube([(-0.62, 0.42, 2.72), (0.86, 0.42, 2.72)], 0.24, GREY, 5, 18, 0.03)
        for e in (-0.35, 0.6):
            s.box((e - 0.04, e + 0.04), (0.34, 0.50), (2.06, 2.55), looks.IRON, 0, 0.006)
        works.pipe(s, [(0.12, 0.42, 2.5), (0.12, 0.42, 2.3), (0.12, 0.1, 2.05)], 0.04, GREY, 0.1, 8)
        s.tube([(-0.64, 0.42, 2.72), (-0.66, 0.42, 2.72)], 0.09, looks.WHITE, 0, 14)
        for i, e in enumerate((-0.75, 0.0, 0.75)):
            top = (e * 1.12, -0.52, 3.08)
            insulator(s, ((e, -0.25, 2.07), top), discs=8)
            s.tube([top, (top[0], top[1] - 0.03, top[2] + 0.16)], 0.028, COPPER, 0, 8)
            insulator(s, ((e * 0.7, 0.16, 2.07), (e * 0.7, 0.16, 2.42)), looks.WHITE, 0.055, 4)
        s.box((0.5, 0.95), (-1.20, -1.04), (0.8, 1.42), GREY, 6, 0.012)
        with s.at(moved(y=-1.03)):
            signs.sign_small(s, -0.35, 1.25, 0.42, 0.36, looks.YELLOW, "HAUTE\nTENSION", looks.DARK)


def girders(s):
    """The frame of steel that carries the cables: two posts and a beam, each of four bars with crossed ones between."""
    for x in FRAME:
        s.box((x - 0.45, x + 0.45), (-3.05, -2.15), (0.1, 0.36), looks.CEMENT, 0, 0.025, 2)
        lattice(s, (x, -2.6, 0.3), (x, -2.6, 7.18), 0.21, 9)
        s.box((x - 0.28, x + 0.28), (-2.88, -2.32), (0.36, 0.39), looks.IRON, 0, 0.004)
    lattice(s, (FRAME[0] - 0.2, -2.6, 7.0), (FRAME[1] + 0.2, -2.6, 7.0), 0.18, 12)
    for x in HANGS:
        insulator(s, ((x, -2.6, 6.80), (x, -2.6, 6.08)), CERAMIC, 0.12, 6)
        s.tube([(x, -2.6, 6.10), (x, -2.6, 5.97)], 0.03, looks.IRON, 0, 8)
    # From the frame down to the first transformer, over to the second.
    for i, x in enumerate(HANGS):
        ends = (-4.4 + (-0.84, 0.0, 0.84)[i], 1.05, 3.22), (0.4 + (-0.84, 0.0, 0.84)[i], 1.05, 3.22)
        for t, end in enumerate(ends):
            sag(s, (x, -2.6, 6.0), end, 0.35)


def sag(s, a, b, deep):
    a, b = Vector(a), Vector(b)
    points = [a.lerp(b, i / 8) - Vector((0, 0, deep * 4 * (i / 8) * (1 - i / 8))) for i in range(9)]
    s.tube(points, 0.016, looks.RUBBER, 0, 6)


def lattice(s, a, b, half, count, look=works.STEEL):
    a, b = Vector(a), Vector(b)
    way = (b - a).normalized()
    side = Vector((0, 1, 0))
    other = way.cross(side)
    corners = [(side * p + other * q) * half for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for c in corners:
        s.tube([a + c, b + c], 0.032, look, 0, 5)
    for i in range(count):
        p, q = a.lerp(b, i / count), a.lerp(b, (i + 1) / count)
        for k in range(4):
            c, d = corners[k], corners[(k + 1) % 4]
            s.tube([p + c, q + d] if (i + k) % 2 else [p + d, q + c], 0.017, look, 4, 4)


def hut(s):
    x, y = (4.4, 7.6), (-0.6, 3.6)
    found = {
        "front": [
            civic.door(5.5, 0.14, 1.0, 2.1, works.BRIGHT_BLUE, looks.IRON),
            works.louvre(6.85, 0.55, 0.9, 1.5, works.BRIGHT_BLUE),
        ],
        "back": [works.louvre(-6.0, 1.9, 1.4, 0.5)],
        "left": [works.louvre(-1.5, 1.9, 1.3, 0.5)],
        "right": [works.louvre(1.5, 1.9, 1.3, 0.5)],
    }
    civic.hull(s, x, y, (0.1, 2.80), looks.CREAM, found, looks.BLUE_BASE, 0.7)
    s.box((x[0] - 0.28, x[1] + 0.28), (y[0] - 0.35, y[1] + 0.28), (2.78, 2.95), looks.CEMENT, 0, 0.02, 2)
    for i in range(2):
        with s.at(moved(5.2 + 1.6 * i, 1.8, 2.94)):
            s.turned([(0.16, 0.0), (0.16, 0.22), (0.27, 0.24), (0.05, 0.36)], looks.TIN, 0, 14)
    with s.at(moved(y=y[0])):
        signs.sign_small(s, 5.5, 1.35, 0.36, 0.42, looks.YELLOW, "DANGER\nDE MORT", looks.DARK)
        s.tube([(4.62, -0.03, 0.15), (4.62, -0.03, 2.8)], 0.03, looks.IRON, 0, 8)
    for i in range(3):
        works.pipe(
            s,
            [(4.44, 0.6 + 0.3 * i, 0.9), (3.9, 0.6 + 0.3 * i, 0.9), (3.9, 0.6 + 0.3 * i, 0.14)],
            0.045,
            looks.RUBBER,
            0.2,
            8,
        )


def warning(s):
    """The triangle with the lightning, on the fence beside the gate."""
    with s.at(moved(3.6, -FOOT[1] + 0.03, 1.22)):
        s.plate([(-0.42, 0.0), (0.42, 0.0), (0.0, 0.74)], (-0.02, 0.0), looks.DARK)
        s.plate([(-0.34, 0.045), (0.34, 0.045), (0.0, 0.645)], (-0.026, -0.018), looks.YELLOW)
        s.plate(
            [(0.05, 0.50), (-0.09, 0.27), (0.0, 0.27), (-0.04, 0.09), (0.10, 0.33), (0.01, 0.33)],
            (-0.032, -0.024),
            looks.DARK,
        )


def build(s):
    works.slab(s, (-FOOT[0], FOOT[0]), (-FOOT[1], FOOT[1]), works.GRAVEL)
    fence(s)
    gate(s)
    girders(s)
    for x in (-4.4, 0.4):
        transformer(s, x, 1.6)
    hut(s)
    warning(s)
    for i in range(2):
        works.drum(s, 7.3, -3.2 + 0.7 * i, look=(works.BRIGHT_BLUE, works.OXIDE)[i])
    # A reel of cable that somebody left here.
    with s.at(moved(5.6, -3.6, 0.72, tilt=math.pi / 2, turn=0.5)):
        s.turned(
            [
                (0.02, -0.34),
                (0.58, -0.34),
                (0.58, -0.29),
                (0.38, -0.285),
                (0.38, 0.285),
                (0.58, 0.29),
                (0.58, 0.34),
                (0.02, 0.34),
            ],
            looks.PALE_WOOD,
            0,
            24,
        )
        s.turned([(0.37, -0.28), (0.46, -0.27), (0.46, 0.27), (0.37, 0.28)], looks.RUBBER, 0, 22)
