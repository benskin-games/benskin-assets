"""Three tanks of fuel in a basin of concrete, with their stairs, pipes and valves."""

import math

from mathutils import Vector

from . import looks, signs, works
from .solid import moved

DARK_STEEL = (looks.IRON[0], "steel")
FOOT = (9.6, 6.2)
YELLOW, RED = (-4.9, 0.55), (-4.5, 0.55)


def basin(s):
    x, y = FOOT
    works.slab(s, (-x + 0.1, x - 0.1), (-y + 0.1, y - 0.1), high=0.12)
    for a, b, long in (
        ((-x, x), (-y, -y + 0.3), 0),
        ((-x, x), (y - 0.3, y), 0),
        ((-x, -x + 0.3), (-y + 0.3, y - 0.3), 1),
        ((x - 0.3, x), (-y + 0.3, y - 0.3), 1),
    ):
        ends = (a, b)[long]
        count = 5 if not long else 3
        for i in range(count):
            piece = tuple(ends[0] + (ends[1] - ends[0]) * (i + e) / count + (0.006, -0.006)[e] for e in (0, 1))
            s.box(
                *((piece, b) if not long else (a, piece)), (0.0, 1.03), looks.CEMENT, s.random.uniform(-8, 5), 0.018, 2
            )
    for e in (-6.4, -3.0, 5.6):
        with s.at(moved(e, -y)):
            signs.sign_small(s, 0, 0.36, 0.62, 0.42, looks.YELLOW, "DANGER\nFEU", looks.DARK)


def tank(s, x, y, r, h, look):
    """The round wall in rings of plates that are welded, its roof, its manhole and the rail on top."""
    with s.at(moved(x, y)):
        s.turned([(r + 0.14, 0.1), (r + 0.14, 0.30), (r + 0.11, 0.33), (r * 0.5, 0.33)], looks.CEMENT, 0, 40)
        rows = 4
        line = [(r, 0.32)]
        for i in range(1, rows):
            c = 0.32 + (h - 0.32) * i / rows
            line += [(r, c - 0.012), (r + 0.012, c), (r, c + 0.012)]
        s.turned([*line, (r, h - 0.02), (r + 0.06, h), (r + 0.06, h + 0.05), (r, h + 0.06)], look, 0, 48)
        s.turned([(r + 0.0, h + 0.045), (r * 0.6, h + 0.24), (0.14, h + 0.36), (0.02, h + 0.36)], look, -6, 40)
        for i in range(rows):
            low, high = (0.32 + (h - 0.32) * (i + e) / rows for e in (0, 1))
            for j in range(max(3, round(r * 1.7))):
                q = 2 * math.pi * (j + 0.5 * (i % 2)) / max(3, round(r * 1.7)) + 0.4
                d = around(q)
                s.tube([(d[0] * r, d[1] * r, low + 0.01), (d[0] * r, d[1] * r, high - 0.01)], 0.011, look, -5, 5)
        with s.at(moved(z=1.25, turn=0.52)):
            works.pipe(s, [(0, -r + 0.05, 0), (0, -r - 0.20, 0)], 0.33, look, sides=18)
            works.flange(s, (0, -r - 0.20, 0), Vector((0, -1, 0)), 0.33)
        works.pipe(
            s,
            [
                (r * 0.35, 0.2, h + 0.15),
                (r * 0.35, 0.2, h + 0.72),
                (r * 0.35 + 0.32, 0.2, h + 0.72),
                (r * 0.35 + 0.32, 0.2, h + 0.52),
            ],
            0.075,
            look,
            0.13,
            10,
        )
        s.turned(
            [(0.30, h + 0.28), (0.30, h + 0.44), (0.34, h + 0.45), (0.34, h + 0.49), (0.02, h + 0.50)], look, 5, 18
        )
        count = 20 if r > 2 else 9
        ring = [
            (math.cos(2 * math.pi * i / count) * (r - 0.05), math.sin(2 * math.pi * i / count) * (r - 0.05))
            for i in range(count)
        ]
        for i, (a, b) in enumerate(ring):
            s.tube([(a, b, h + 0.02), (a, b, h + 1.07)], 0.019, works.YELLOW, 0, 6)
        for up in (0.55, 1.05):
            s.tube([(a, b, h + up) for a, b in (*ring, ring[0])], 0.021, works.YELLOW, 0, 6)


def around(q):
    """The way that an angle points."""
    return math.cos(q), math.sin(q)


def stairs(s, x, y, r, h):
    """Steps of steel that wind up around a tank, between two bent beams, with a rail outside."""
    count, start, turn = 27, -2.6, 0.24 / r * 1.02
    inner, outer, hand, middle = [], [], [], []
    for i in range(count):
        a, z = start + turn * i, 0.42 + (h - 0.36) * i / (count - 1)
        d = around(a)

        def at(out, up, d=d, z=z):
            return x + d[0] * (r + out), y + d[1] * (r + out), z + up

        with s.at(moved(*at(0.47, 0), turn=a)):
            s.box((-0.37, 0.37), (-0.14, 0.14), (-0.02, 0.012), works.STEEL, s.random.uniform(-8, 6), 0.004)
        inner.append(at(0.08, -0.05))
        outer.append(at(0.86, -0.05))
        hand.append(at(0.86, 0.98))
        middle.append(at(0.86, 0.50))
        if i % 3 == 0:
            s.tube([at(0.86, -0.05), at(0.86, 0.98)], 0.019, works.YELLOW, 0, 6)
        if i % 5 == 2:
            s.tube([at(0.86, -0.08), at(0.0, -0.75)], 0.025, works.STEEL, -6, 6)
    for line, thick, look in (
        (inner, 0.035, works.STEEL),
        (outer, 0.035, works.STEEL),
        (hand, 0.023, works.YELLOW),
        (middle, 0.017, works.YELLOW),
    ):
        s.tube(line, thick, look, 0, 7)


def pipes(s):
    for (y, z), look, x, reach in ((YELLOW, works.YELLOW, -7.0, 2.7), (RED, works.RED, -6.1, 1.35)):
        works.pipe(s, [(x, y + reach, z), (x, y, z), (5.9, y, z)], 0.12, look, 0.35, 14, (0.6, 1.12, 1.45, 1.80))
        works.flange(s, (5.9, y, z), Vector((1, 0, 0)), 0.12)
    for y, z in (YELLOW, RED):
        works.pipe(
            s, [(3.0 + (y - YELLOW[0]), y, z), (3.0 + (y - YELLOW[0]), -2.2, z)], 0.10, looks.IRON, flanges=(0.5,)
        )
    works.pipe(s, [(5.4, -4.5, 0.55), (5.4, -3.4, 0.55), (6.4, -3.4, 0.55)], 0.09, looks.IRON, 0.25)
    for e in (-5.5, -1.5, 2.2):
        s.box((e - 0.12, e + 0.12), (-5.12, -4.28), (0.1, 0.43), looks.CEMENT, 0, 0.02)
    for x, y in ((0.0, RED[0]), (3.9, YELLOW[0]), (-3.4, YELLOW[0])):
        with s.at(moved(x, y, 0.55)):
            s.turned(
                [(0.02, -0.19), (0.16, -0.17), (0.19, 0.0), (0.16, 0.14), (0.09, 0.2), (0.09, 0.30), (0.02, 0.31)],
                looks.IRON,
                6,
                16,
            )
            works.handwheel(s, 0, 0, 0.62)


def lamp(s, way):
    x = way * 9.02
    s.box((x - 0.13, x + 0.13), (-5.78, -5.52), (0.1, 0.16), looks.IRON, 0, 0.005)
    works.pipe(s, [(x, -5.65, 0.14), (x, -5.65, 4.42), (x - way * 0.7, -5.65, 4.42)], 0.045, works.STEEL, 0.4, 10)
    a, b = sorted((x - way * 0.62, x - way * 1.05))
    s.box((a, b), (-5.78, -5.52), (4.36, 4.47), looks.IRON, 0, 0.02, 2)
    s.box((a + 0.04, b - 0.04), (-5.75, -5.55), (4.335, 4.362), looks.BULB, 0, 0.005)


def build(s):
    basin(s)
    tank(s, -5.0, 0.3, 3.4, 6.6, works.OXIDE)
    stairs(s, -5.0, 0.3, 3.4, 6.6)
    tank(s, 3.0, 0.8, 3.1, 6.6, DARK_STEEL)
    stairs(s, 3.0, 0.8, 3.1, 6.6)
    tank(s, 7.6, -3.4, 1.35, 4.2, works.SILVER)
    works.ladder(s, 7.6, -4.9, (0.12, 4.2))
    pipes(s)
    for way in (-1, 1):
        lamp(s, way)
    for i, look in enumerate((works.BRIGHT_BLUE, works.OXIDE, works.YELLOW)):
        works.drum(s, 7.4 + 0.66 * i, 3.9 + 0.3 * (i % 2), look=look)
