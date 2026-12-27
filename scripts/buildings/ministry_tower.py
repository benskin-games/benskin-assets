"""The tall ministry: thirteen floors of glass between curved fins of ochre concrete, on a base of its own."""

import math

from . import fittings, grand, looks, office_parts, two_storey, works
from .grand import rounded
from .office_parts import FRAME, OCHRE, SAND_WALL, UMBER, fin
from .solid import moved

FLOORS, FIRST, STEP = 13, 5.0, 3.25
TOP = FIRST + FLOORS * STEP
FRONT_POSTS = (-7.35, -6.1, -4.2, -2.65, -0.85, 0.85, 2.65, 4.2, 6.1, 7.35)
END_POSTS = (-6.15, -4.9, -2.3, -1.1, 1.1, 2.3, 4.9, 6.15)


def half_x(z):
    return 7.6 - (z - FIRST) / (TOP - FIRST)


def half_y(z):
    return 6.4 - (z - FIRST) / (TOP - FIRST)


def faces():
    """The four sides: the place of each, how far away its wall is, and its posts."""
    yield 0.0, half_y, half_x, FRONT_POSTS
    yield math.pi, half_y, half_x, FRONT_POSTS
    yield math.pi / 2, half_x, half_y, END_POSTS
    yield -math.pi / 2, half_x, half_y, END_POSTS


def base(s):
    grand.slab(s, 11.3, 9.6, 1.2, (0.0, 0.45), grand.EARTH_FLOOR, soft=0.07)
    grand.slab(s, 8.55, 7.15, 1.0, (0.4, FIRST - 0.55), looks.DARK, soft=0.01)
    rings = []
    for x, y, r, z in (
        (10.1, 8.5, 1.2, -0.62),
        (10.4, 8.8, 1.4, -0.5),
        (10.4, 8.8, 1.4, -0.02),
        (10.3, 8.7, 1.35, 0.1),
    ):
        rings.append([(a, b, FIRST + z) for a, b in rounded(x, y, r, 6)])
    s.loft(rings, SAND_WALL)
    for turn, away, wide, doors in (
        (0.0, 7.2, 14.7, 4),
        (math.pi, 7.2, 14.7, 0),
        (math.pi / 2, 8.6, 12.2, 0),
        (-math.pi / 2, 8.6, 12.2, 0),
    ):
        with s.at(moved(turn=turn)), s.at(moved(y=-away)):
            if doors:
                office_parts.glass_front(s, 0, 0.45, 4.6, 2.9, 4, 4)
                s.box((-2.4, 2.4), (-0.03, 0.0), (3.45, FIRST - 0.6), UMBER, 0, 0.006)
                for way in (-1, 1):
                    office_parts.glass_front(s, way * 4.87, 0.45, 5.0, FIRST - 1.08, 5)
            else:
                office_parts.glass_front(s, 0, 0.45, wide, FIRST - 1.08, round(wide / 0.98))
    fittings.step(s, 0, -9.55, 6.4, 0.45, 2, 0.36, grand.EARTH_FLOOR)
    for way in (-1, 1):
        grand.planter(s, (way * 4.4 - 0.8, way * 4.4 + 0.8), (-9.2, -8.4), 1.0, 0.5, 0.75)
        for y in (-7.4, 0, 7.4):
            line = [(0.5, 0.40), (0.5, 0.55), (0.34, 0.7), (0.32, FIRST - 1.0), (0.5, FIRST - 0.6)]
            office_parts.column(s, way * 9.3, y, line, SAND_WALL, 18)


def shaft(s):
    """The glass of each floor between its posts, and the band of plaster under it."""
    s.loft(
        [[(x, y, z) for x, y in rounded(half_x(z) - 0.10, half_y(z) - 0.10, 0.95, 5)] for z in (FIRST, TOP)], looks.DARK
    )
    for f in range(FLOORS):
        z = FIRST + STEP * f
        low, high = z + 0.60, z + STEP - 0.50
        for turn, away, half, posts in faces():
            with s.at(moved(turn=turn)):
                for a, b in zip(posts, posts[1:]):
                    share = half(low) / half(FIRST)
                    y = -away((low + high) / 2)
                    # A pane at a corner is short, and stands where the glass begins to turn.
                    a, b = max(a * share, -half(low) + 0.95), min(b * share, half(low) - 0.95)
                    if b - a < 0.15:
                        continue
                    lean = -math.atan((away(low) - away(high)) / (high - low))
                    with s.at(moved((a + b) / 2, y, (low + high) / 2, tilt=lean)):
                        c, d = (b - a) / 2, (high - low) / 2 + 0.2
                        s.box((-c, c), (-0.02, 0.0), (-d, d), looks.GLASS, s.random.uniform(-10, 10), 0)
                        if s.random.random() < 0.34:
                            up = s.random.choice((-0.5, 0.1, 0.4)) * d
                            s.box(
                                (-c + 0.06, c - 0.06),
                                (-0.028, -0.02),
                                (up, d),
                                s.random.choice(office_parts.BLINDS),
                                0,
                                0,
                            )
    for turn, away, half, posts in faces():
        with s.at(moved(turn=turn)):
            for x in posts[1:-1]:
                rings = []
                for z in (FIRST + 0.2, TOP):
                    c, y = x * half(z) / half(FIRST), -away(z)
                    rings.append([(c - 0.05, y - 0.13, z), (c + 0.05, y - 0.13, z), (c + 0.05, y, z), (c - 0.05, y, z)])
                s.loft(rings, FRAME)
    for sx in (-1, 1):
        for sy in (-1, 1):
            rings = []
            for z in (FIRST + 0.2, TOP):
                cx, cy, r = sx * (half_x(z) - 0.95), sy * (half_y(z) - 0.95), 0.97
                turns = [math.pi / 2 * i / 5 for i in range(6)]
                rings.append([(cx, cy, z), *((cx + sx * r * math.cos(a), cy + sy * r * math.sin(a), z) for a in turns)])
            s.loft(rings, looks.GLASS)
    for i in range(FLOORS + 1):
        z = FIRST + i * STEP - (0.55 if i else 0)
        top = z + (1.25 if 0 < i < FLOORS else 0.9)
        rings = []
        for d, c in ((-0.3, z), (0, z + 0.1), (0, top - 0.22), (0.13, top - 0.14), (0.13, top - 0.05), (-0.3, top)):
            rings.append([(x, y, c) for x, y in rounded(half_x(c) + 0.42 + d, half_y(c) + 0.42 + d, 1.15, 5)])
        s.loft(rings, UMBER, s.random.uniform(-5, 4))


def fins(s):
    outer = ((4.0, 0.4), (3.0, 3.4), (1.9, 8.0), (1.12, 16.0), (0.95, 27.0), (1.35, 42.0), (1.9, TOP + 3.6))
    inner = [(-0.35, TOP + 1.2), (-0.5, 30.0), (-0.5, 0.4)]
    for turn, away, share, places in (
        (0.0, half_y, 1.0, (-5.1, -1.75, 1.75, 5.1)),
        (math.pi, half_y, 1.0, (-5.1, -1.75, 1.75, 5.1)),
        (math.pi / 2, half_x, 0.92, (-3.4, 0, 3.4)),
        (-math.pi / 2, half_x, 0.92, (-3.4, 0, 3.4)),
    ):
        line = [(out * share + 0.55 * (1 - z / TOP), z) for out, z in outer]
        for x in places:
            with s.at(moved(turn=turn)), s.at(moved(x, -away(TOP) - 0.55)):
                fin(s, line, inner, (0.62, 0.40), OCHRE, s.random.uniform(-3, 3), 4, 0.05)
                # The joints between the lengths in which each fin was poured.
                for i in range(1, 6):
                    z = 0.4 + 7.6 * i
                    out = max(o for o, c in office_parts.smooth(line, 4) if abs(c - z) < 3.0)
                    half = (0.62 - 0.22 * z / (TOP + 3.6)) / 2 + 0.006
                    s.box((-half, half), (-out + 0.12, 0.45), (z, z + 0.05), looks.CEMENT, -14, 0)


def head(s):
    grand.slab(s, half_x(TOP) + 0.2, half_y(TOP) + 0.2, 1.1, (TOP + 0.3, TOP + 0.62), SAND_WALL)
    grand.slab(s, 3.6, 2.8, 0.5, (TOP + 0.6, TOP + 3.0), SAND_WALL)
    grand.slab(s, 3.95, 3.15, 0.5, (TOP + 2.95, TOP + 3.3), UMBER, soft=0.08)
    for turn in (0.0, math.pi):
        with s.at(moved(turn=turn)):
            for x in (-2, 0, 2):
                s.box((x - 0.75, x + 0.75), (-2.82, -2.79), (TOP + 1.05, TOP + 2.45), looks.DARK, 0, 0)
                for j in range(8):
                    with s.at(moved(x, -2.86, TOP + 1.14 + 0.175 * j, tilt=0.6)):
                        s.box((-0.72, 0.72), (-0.07, 0.07), (-0.008, 0.008), FRAME, 0, 0)
    for x, y in ((-5.2, 3.3), (5.0, 3.0)):
        fittings.tank(s, x, y, TOP + 0.62, 0.8, 1.5)
    low, high = TOP + 3.2, TOP + 8.4

    def leg(j, z):
        a, r = 2 * math.pi * j / 3, 0.5 - 0.4 * (z - low) / (high - low)
        return r * math.cos(a), r * math.sin(a), z

    for j in range(3):
        for i in range(4):
            ends = [leg(j, low + (high - low) * (i + k) / 4) for k in (0, 1)]
            s.tube(ends, 0.045, works.WHITE if i % 2 else works.RED, 0, 6)
    for q in range(9):
        for j in range(3):
            a, b = low + 0.4 + 0.56 * q, low + 0.4 + 0.56 * (q + 1)
            s.tube([leg(j, a), leg((j + 1) % 3, a)], 0.018, looks.IRON, 0, 4)
            if q < 8:
                s.tube([leg(j, a), leg((j + 1) % 3, b)], 0.014, looks.IRON, 0, 4)
    s.tube([(0, 0, high - 0.2), (0, 0, TOP + 10.5)], 0.07, works.WHITE, 0, 8, 0.03)
    s.turned([(0.03, TOP + 10.45), (0.09, TOP + 10.5), (0.09, TOP + 10.62), (0.02, TOP + 10.68)], works.RED, 0, 10)
    for a, z in ((0.6, 5.0), (2.6, 6.0), (4.4, 4.4)):
        with s.at(moved(0.62 * math.cos(a), 0.62 * math.sin(a), TOP + z, turn=a + math.pi / 2, tilt=math.pi / 2)):
            s.turned([(0.3, -0.15), (0.42, -0.1), (0.44, 0.05), (0.40, 0.1), (0.02, 0.2)], works.WHITE, -4, 18)
    with s.at(moved(2.6, -2.2, TOP + 3.5)):
        two_storey.dish(s, 0, 0, 0.1, 0.6)


def build(s):
    base(s)
    shaft(s)
    fins(s)
    head(s)
    for i, (x, turn) in enumerate(
        ((-3.3, 1), (3.4, 1), (-3.5, 1), (3.3, 1), (0.2, 1), (-3.3, 1), (3.4, 0), (-3.4, 0), (0.0, 0))
    ):
        z = FIRST + STEP * (1 + (2 * i) % 11) + 0.75
        with s.at(moved(turn=math.pi * turn)), s.at(moved(y=-half_y(z) - 0.42)):
            fittings.cooler(s, x, z - 0.4, 1.0)
