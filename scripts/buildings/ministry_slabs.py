"""The two long ministries: one under a folded roof of concrete, and one between two blue towers of stairs."""

import math

from . import fittings, grand, looks, office_parts, things
from .grand import WHITE_WALL, rounded
from .office_parts import FRAME, OCHRE, SAND_WALL, SOFT_BLUE, UMBER, column, fin, folded, window
from .solid import moved

WIDE = 17.0
TURNS = (0.0, math.pi)


def folds(s):
    with s.at(moved(y=3.02)):
        folded_house(s)


def folded_house(s):
    """Its body: five floors on a high foot, and columns that carry the roof."""
    deep, first, step, floors = 5.6, 1.8, 3.35, 5
    top = first + step * floors
    s.box((-WIDE - 0.5, WIDE + 0.5), (-deep - 1.2, deep + 1.0), (0.0, first - 0.02), grand.EARTH_FLOOR, 0, 0.05, 2)
    s.box((-WIDE, WIDE), (-deep + 0.05, deep - 0.05), (first - 0.1, top), looks.DARK, 0, 0)
    for way in (-1, 1):
        a, b = sorted((way * (WIDE - 0.38), way * (WIDE + 0.38)))
        s.box((a, b), (-deep - 0.75, deep + 0.75), (first - 0.08, top + 0.05), looks.CEMENT, 0, 0.05, 2)
        with s.at(moved(way * (WIDE + 0.38), turn=way * math.pi / 2)):
            for z in (first + step * i for i in range(1, floors)):
                s.box((-deep - 0.72, deep + 0.72), (-0.012, 0.0), (z - 0.03, z + 0.03), looks.CEMENT, -16, 0)
    for turn in TURNS:
        back = turn > 0
        with s.at(moved(turn=turn)), s.at(moved(y=-deep)):
            for i in range(floors + 1):
                z = first + step * i
                ends = [(-WIDE + 0.36, WIDE - 0.36)] if back else [(-WIDE + 0.36, -4.58), (4.58, WIDE - 0.36)]
                for a, b in ends:
                    low, high = z - (0.42 if i else 0.05), z + (0.62 if i < floors else 0.1)
                    s.box((a, b), (-0.62, 0.05), (low, high), SAND_WALL, s.random.uniform(-6, 0), 0.04, 2)
            for i in range(9):
                x = -WIDE + WIDE * 2 * (i + 1) / 10
                if back or abs(x) > 4.7:
                    s.box((x - 0.17, x + 0.17), (-1.15, 0.05), (first - 0.05, top + 0.1), looks.CEMENT, 0, 0.05, 2)
            for i in range(10):
                x = -WIDE + WIDE * 2 * (i + 0.5) / 10
                if not back and 3 < i < 6:
                    continue
                for f in range(floors):
                    window(s, x, first + step * f + 0.62, 3.02, 2.31, 2 if back else 4, FRAME, None if back else 0.68)
                    if s.random.random() < (0.14 if back else 0.2):
                        with s.at(moved(y=-0.62)):
                            fittings.cooler(s, x + s.random.choice((-0.9, 0.9)), first + step * f + 0.12, 1.0)
            for x in (-16.3, 16.3) if back else (-16.3, -5.0, 5.0, 16.3):
                with s.at(moved(y=-0.62)):
                    fittings.drain(s, x, first, top - 0.05, looks.WHITE, 0.07)
    folded(s, (-WIDE - 0.9, WIDE + 0.9), 14, (-deep - 2.0, deep + 2.0), top + 0.12, 1.35, 0.26, looks.CEMENT)
    entrance(s, deep, first, top)


def entrance(s, deep, first, top):
    s.box((-4.6, 4.6), (-deep - 2.2, -deep + 2.6), (first - 0.06, top + 2.3), UMBER, 0, 0.03)
    with s.at(moved(y=-deep - 2.2)):
        for x in (-3.45, -1.15, 1.15, 3.45):
            for i in range(5):
                z = first + 3.95 + 2.72 * i
                s.box((x - 0.82, x + 0.82), (-0.012, 0.0), (z - 0.02, z + 2.12), looks.DARK, 0, 0)
                with s.at(moved(y=-0.014)):
                    window(s, x, z, 1.6, 2.1, 2, FRAME, 0.6)
                s.box((x - 0.86, x + 0.86), (-0.4, 0.0), (z + 2.17, z + 2.57), OCHRE, 0, 0.035, 2)
        inner = [(-0.2, top + 2.2), (-0.2, first - 0.04)]
        for x in (-4.6, -2.3, 0, 2.3, 4.6):
            low = (
                [(1.5, first - 0.04), (1.0, first + 2.6), (0.8, first + 7)]
                if x
                else [(0.8, first + 3.9), (0.8, first + 8)]
            )
            line = [*low, (0.85, top - 3), (1.6, top + 2.2)]
            with s.at(moved(x, -0.1)):
                fin(s, line, inner if x else [(-0.2, top + 2.2), (-0.2, first + 3.9)], (0.6, 0.5), looks.CEMENT, 0, 4)
        office_parts.glass_front(s, 0, first, 4.2, 2.8, 4, 4)
        s.box((-4.2, 4.2), (-0.03, 0.0), (first + 2.85, first + 3.3), UMBER, -6, 0)
        for x in (-3.1, 3.1):
            office_parts.light(s, x, first + 2.6)
        s.box((-3.45, -2.6), (-0.04, 0.0), (first + 1.25, first + 1.85), grand.GOLD, 0, 0.008)
    folded(s, (-6.6, 6.6), 4, (-deep - 5.0, -deep + 3.0), top + 2.35, 1.9, 0.3, looks.CEMENT, 4)
    folded(s, (-4.4, 4.4), 5, (-deep - 5.6, -deep - 2.2), first + 3.35, 0.55, 0.2, SAND_WALL, 0, False)
    line = [(0.3, first - 0.05), (0.3, first + 0.12), (0.17, first + 0.22), (0.15, first + 3.0), (0.26, first + 3.36)]
    for x in (-3.9, 3.9):
        column(s, x, -deep - 5.2, line, SAND_WALL)
    s.box((-5.4, 5.4), (-deep - 5.7, -deep - 1.1), (0, first - 0.005), grand.EARTH_FLOOR, 0, 0.03)
    count, wide = 9, 0.27
    for i in range(count):
        y = -deep - 5.7 - wide * (count - i)
        s.box(
            (-5.4, 5.4),
            (y, -deep - 5.66),
            (first * i / (count + 1), first * (i + 1) / (count + 1)),
            grand.EARTH_FLOOR,
            0,
            0.02,
        )
    for x in (-5.2, -1.8, 1.8, 5.2):
        for up in (0.5, 0.95):
            points = [
                (x, -deep - 8.05, 0.05 + up),
                (x, -deep - 5.8, first + up - 0.05),
                (x, -deep - 5.0, first + up - 0.05),
            ]
            s.tube(points, 0.032, FRAME, 0, 8)
        for u in (0, 0.5, 1):
            y, z = -deep - 8.05 + 2.25 * u, (first - 0.05) * u
            s.tube([(x, y, z + 0.02), (x, y, z + 1.0)], 0.028, FRAME, 0, 6)
    for way in (-1, 1):
        points = [(way * 5.5, -deep - 1.05, first - 0.03), (way * 17.2, -deep - 1.05, first - 0.03)]
        fittings.handrail(s, points, FRAME, 0.95, 1.5)
        office_parts.pot(s, way * 4.95, -deep - 3.4, first, 1.1)
    office_parts.flags(s, (7.5, 10.8, 14.1), -deep - 4.2, 9.5)
    office_parts.seat(s, -11.5, -deep - 1.75, 0.0)
    for points in (
        [
            (-15.5, -deep - 1.2, top - 0.7),
            (-11.9, -deep - 1.22, top - 0.75),
            (-8.5, -deep - 1.2, top - 0.7),
            (-5.1, -deep - 1.2, top - 3.6),
        ],
        [(5.1, -deep - 1.2, 8.3), (8.5, -deep - 1.22, 8.4), (11.9, -deep - 1.2, 8.3), (15.3, -deep - 1.22, 5.0)],
    ):
        grand.lines(s, points, 0.25, 0.02)


def stairs(s, deep, first, step, floors, top):
    """The two blue towers. Their stairs get light through hollow blocks."""
    for way in (-1, 1):
        x = way * (WIDE - 0.2)

        def ring(hx, hy, r, z):
            return [(a, b, z) for a, b in rounded(hx, hy, r, 7, x, -0.2)]

        s.loft([ring(1.95, deep + 1.7, 0.9, 0.25), ring(1.95, deep + 1.7, 0.9, top + 3.0)], SOFT_BLUE)
        foot = ((2.03, 1.78, 0.93, 0.26), (2.03, 1.78, 0.93, 0.95), (1.96, 1.71, 0.9, 1.0))
        s.loft([ring(a, deep + b, r, z) for a, b, r, z in foot], looks.CEMENT)
        cap = ((2.0, 1.75, 0.9, 2.9), (2.17, 1.92, 0.95, 3.0), (2.17, 1.92, 0.95, 3.25), (2.1, 1.85, 0.9, 3.32))
        s.loft([ring(a, deep + b, r, top + z) for a, b, r, z in cap], WHITE_WALL)
        for turn, y in ((0.0, -deep - 1.9), (math.pi, -deep - 1.5)):
            with s.at(moved(turn=turn)), s.at(moved(x if turn == 0 else -x, y)):
                for f in range(floors):
                    screen(s, first + 0.7 + step * f)
                things.fallen_plaster(s, 0.75, 3.1, 0.5, 0.7)


def screen(s, z, cols=5, rows=7, wide=1.3, high=1.95):
    s.box((-wide / 2, wide / 2), (-0.012, 0.0), (z, z + high), looks.DARK, 0, 0)
    for i in range(cols + 1):
        x = -wide / 2 + wide * i / cols
        s.box((x - 0.035, x + 0.035), (-0.12, 0.0), (z - 0.035, z + high + 0.035), WHITE_WALL, 0, 0)
    for i in range(rows + 1):
        c = z + high * i / rows
        s.box((-wide / 2 - 0.05, wide / 2 + 0.05), (-0.11, 0.0), (c - 0.035, c + 0.035), WHITE_WALL, -3, 0)


def towers(s):
    with s.at(moved(y=1.6)):
        towered_house(s)


def towered_house(s):
    """Five floors of coloured panels on round pillars, between two towers of stairs."""
    deep, first, step, floors, n = 5.4, 4.2, 3.3, 5, 12
    top = first + step * floors
    s.box((-WIDE - 0.5, WIDE + 0.5), (-deep - 2.0, deep + 1.2), (0, 0.3), grand.EARTH_FLOOR, 0, 0.05, 2)
    s.box((-WIDE + 1.0, WIDE - 1.0), (-deep + 1.6, deep - 0.6), (0.2, first), looks.DARK, 0, 0)
    s.box((-WIDE + 0.5, WIDE - 0.5), (-deep + 0.06, deep - 0.06), (first - 0.1, top), looks.DARK, 0, 0)
    with s.at(moved(y=-deep + 1.6)):
        office_parts.glass_front(s, 0, 0.3, 5.2, 2.9, 4, 4)
        s.box((-2.65, 2.65), (-0.03, 0), (3.2, first - 0.3), OCHRE, 0, 0.006)
        for way in (-1, 1):
            office_parts.glass_front(s, way * 8.8, 0.3, 12.3, first - 0.7, 9)
        s.box((-3.6, -2.85), (-0.13, -0.09), (1.6, 2.2), grand.GOLD, 0, 0.006)
    with s.at(moved(turn=math.pi)), s.at(moved(y=-deep + 0.6)):
        office_parts.glass_front(s, 0, 0.3, 28.6, first - 0.7, 20)
    line = [(0.5, 0.25), (0.5, 0.4), (0.36, 0.5), (0.34, first - 0.8), (0.52, first - 0.34)]
    for i in range(8):
        column(s, -WIDE + 3.4 + i * (2 * WIDE - 6.8) / 7, -deep + 0.5, line, WHITE_WALL, 18)
    bay = (2 * WIDE - 4.6) / n
    for i in range(floors + 1):
        z = first + step * i
        for a, b in ((-WIDE + 1.6, -0.006), (0.006, WIDE - 1.6)):
            s.box(
                (a, b), (-deep - 1.15, deep + 1.15), (z - 0.36, z + 0.16), WHITE_WALL, s.random.uniform(-5, 0), 0.05, 2
            )
    for turn in TURNS:
        with s.at(moved(turn=turn)), s.at(moved(y=-deep)):
            for i in range(n + 1):
                x = -WIDE + 2.3 + bay * i
                s.box((x - 0.1, x + 0.1), (-1.05, 0.1), (first + 0.1, top - 0.3), WHITE_WALL, -3, 0.025)
            for i in range(n):
                x = -WIDE + 2.3 + bay * (i + 0.5)
                for f in range(floors):
                    z = first + step * f
                    look = SOFT_BLUE if (f + i // 3) % 2 else OCHRE
                    s.box((x - 1.12, x + 1.12), (-0.14, 0.1), (z + 0.12, z + 1.0), look, s.random.uniform(-5, 5), 0.015)
                    window(s, x, z + 1.06, 2.2, 1.80, 3 if turn == 0 else 2, FRAME, 0, False)
                    if s.random.random() < (0.15 if turn == 0 else 0.07):
                        with s.at(moved(y=-0.14)):
                            fittings.cooler(s, x + 0.3, z + 0.30, 0.2)
            fittings.handrail(s, [(-WIDE + 1.9, -1.0, top + 0.14), (WIDE - 1.9, -1.0, top + 0.14)], FRAME, 0.9, 1.6)
    stairs(s, deep, first, step, floors, top)
    crown(s, deep, top)
    porch(s, deep, first, top)


def crown(s, deep, top):
    """A thin roof that floats over the terrace."""
    for i in range(6):
        for y in (-3.6, 3.6):
            s.tube([(-10 + 4 * i, y, top + 0.1), (-10 + 4 * i, y, top + 1.65)], 0.13, WHITE_WALL, 0, 12)
    s.box((-3, 3), (-1.6, 2.6), (top + 0.1, top + 1.62), SAND_WALL, 0, 0.02)
    grand.slab(s, WIDE - 2.6, deep + 1.9, 1.0, (top + 1.58, top + 1.94), WHITE_WALL, soft=0.08, steps=7)
    fittings.tank(s, -5.2, 0.2, top + 0.15, 0.7, 1.35)
    office_parts.dish(s, -9, -1.5, top + 1.9)
    office_parts.dish(s, 8, 2, top + 1.9, 0.5)


def porch(s, deep, first, top):
    grand.slab(s, 5.4, 2.9, 1.2, (3.28, 3.74), OCHRE, 0, -deep - 2.2, 0, 0.09, 8)
    line = [(0.42, 0.25), (0.42, 0.4), (0.26, 0.52), (0.22, 2.9), (0.4, 3.32)]
    for x in (-4.4, 4.4):
        column(s, x, -deep - 4.2, line, WHITE_WALL, 18)
    s.box((-5.6, 5.6), (-deep - 5.0, -deep - 1.9), (0, 0.29), grand.EARTH_FLOOR, 0, 0.05, 2)
    for way in (-1, 1):
        grand.planter(s, (way * 8.2 - 1.6, way * 8.2 + 1.6), (-deep - 1.7, -deep - 1.0), 0.85, 0.55, 0.62)
        office_parts.pot(s, way * 4.6, -deep - 3.0, 0.29, 1.15)
        for turn in TURNS:
            with s.at(moved(turn=turn)), s.at(moved(way * 14.75, -deep - 0.02)):
                fittings.drain(s, 0, first + 0.2, top - 0.2, looks.WHITE, 0.07)
    for x in (-12.0, 13.2):
        office_parts.seat(s, x, -deep - 1.55, 0.3)
    office_parts.flags(s, (7.5, 10.8, 14.1), -deep - 4.2, 9.5)
    points = [(-14.5, top - 0.6), (-9.5, top - 0.55), (-4.2, top - 0.6), (-4.2, first + 0.2)]
    grand.lines(s, [(x, -deep - 1.2, z) for x, z in points], 0.25, 0.02)
