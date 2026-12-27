"""The large mosque: two floors of pointed arches, a green roof with a dome, a red portal and two minarets."""

import math

from . import civic, fittings, grand, looks, office_parts, openings, things
from .grand import WHITE_WALL
from .mosque_parts import (
    DOME_GREEN,
    GREEN,
    GREEN_FOOT,
    OCHRE,
    OLD_WALL,
    RED,
    CutRoof,
    arcade,
    doors,
    finial,
    frame,
    lancet,
    lattice,
    minaret,
    niche,
    pointed,
    rack,
    rail,
    shield,
)
from .solid import moved

WIDE, DEEP, HALL = 13.0, 9.0, 10.6
BASE, UPPER, TOP = 0.45, 4.45, 8.35
FLOORS = ((BASE, UPPER - 0.3, 2.45), (UPPER + 0.04, TOP - 0.08, 6.40))


def arches(ends, count, pier=0.56):
    step = (ends[1] - ends[0] - pier) / count
    return [ends[0] + pier / 2 + step * (i + 0.5) for i in range(count)]


def hall(s):
    """The walls behind the galleries, with their doors and screens."""
    found = {"front": [], "back": [], "left": [], "right": []}
    for f, z in enumerate((BASE, UPPER)):
        for i, x in enumerate(arches((-WIDE, WIDE), 9)):
            if abs(x) > HALL - 0.9:
                continue
            if i in (1, 4, 7):
                found["front"].append(doors(x, z, 0.95, 2.0, OLD_WALL, 1.15 if i == 4 and f == 0 else 0.0))
            else:
                found["front"].append(lattice(x, z + 1.0, 1.35, 1.5, 3, 4))
        for name, ends in (("left", (-DEEP + 0.02, DEEP - 0.44)), ("right", (-DEEP + 0.44, DEEP - 0.02))):
            for i, y in enumerate(arches(ends, 6)):
                across = -y if name == "left" else y
                # The hall begins behind the gallery of the front.
                if (y if name == "right" else -across) < -5.6:
                    continue
                if i % 2:
                    found[name].append(lattice(across, z + 1.0, 1.25, 1.5, 3, 4))
                else:
                    found[name].append(lancet(across, z + 0.95, 0.55, 0.95, OLD_WALL))
        for i in range(6):
            x = -WIDE + 0.5 + (2 * WIDE - 1) * (i + 0.5) / 6
            if abs(x) < HALL - 0.8:
                found["back"].append(lancet(-x, z + 1.1, 0.5, 1.0, OLD_WALL))
    civic.hull(s, (-HALL, HALL), (-6.6, DEEP), (BASE - 0.05, TOP), OLD_WALL, found, GREEN_FOOT, 1.35, 1)


def galleries(s):
    s.box((-WIDE - 1.0, WIDE + 1.0), (-DEEP - 1.2, DEEP + 0.8), (0, 0.22), looks.CEMENT, 0, 0.04, 2)
    s.box((-WIDE - 0.6, WIDE + 0.6), (-DEEP - 0.8, DEEP + 0.5), (0.2, BASE), looks.FLOOR, 0, 0.04, 2)
    for y in (-DEEP + 1.2, -DEEP + 2.2):
        s.box((-WIDE + 0.5, WIDE - 0.5), (y - 0.03, y + 0.03), (BASE - 0.01, BASE + 0.004), GREEN_FOOT, 0, 0)
    for a, b in ((-WIDE - 0.12, 0), (0.004, WIDE + 0.12)):
        s.box((a, b), (-DEEP - 0.12, DEEP + 0.1), (UPPER - 0.32, UPPER + 0.05), WHITE_WALL, 0, 0.04, 2)
        s.box((a, b), (-DEEP - 0.16, DEEP + 0.14), (TOP - 0.1, TOP + 0.2), WHITE_WALL, 0, 0.04, 2)
    for f, (low, high, spring) in enumerate(FLOORS):
        with s.at(moved(y=-DEEP)):
            found, r = arcade(s, (-WIDE, WIDE), (low, high), 9, 0.56, spring, (0, 0.42), OCHRE, foot=f == 0)
        for x in found:
            if f and abs(x) > 1:
                with s.at(moved(y=-DEEP + 0.2)):
                    rail(s, x, r, low)
            elif not f:
                lantern(s, x, -7.8, high)
        for way in (-1, 1):
            ends = (-DEEP + 0.44, DEEP - 0.02) if way > 0 else (-DEEP + 0.02, DEEP - 0.44)
            with s.at(moved(way * WIDE, turn=way * math.pi / 2)):
                found, r = arcade(s, ends, (low, high), 6, 0.56, spring, (0, 0.42), OCHRE, foot=f == 0)
                if f:
                    for x in found:
                        with s.at(moved(y=0.2)):
                            rail(s, x, r, low)
    for i in range(7):
        x = -WIDE + 0.5 + (2 * WIDE - 1) * i / 6
        s.box((x - 0.28, x + 0.28), (DEEP - 0.25, DEEP + 0.07), (BASE, TOP - 0.08), OCHRE, 0, 0.03)
    for way in (-1, 1):
        a, b = sorted((way * (HALL - 0.1), way * (WIDE - 0.1)))
        s.box((a, b), (DEEP - 0.4, DEEP - 0.02), (BASE, TOP), OCHRE, 0, 0)


def lantern(s, x, y, z):
    s.tube([(x, y, z), (x, y, z - 0.34)], 0.012, looks.IRON, 0, 5)
    with s.at(moved(x, y, z)):
        s.turned([(0.05, -0.55), (0.14, -0.46), (0.13, -0.36), (0.03, -0.30)], looks.BULB, 0, 12)


def portal(s):
    """The red front of the middle: an arch of two floors, screens on its sides, and two white pillars."""
    y0, y1 = -DEEP - 1.75, -DEEP + 0.02
    line = pointed(0, 1.62, 4.6, 14)
    top = [(2.75, 9.35), (1.5, 9.35), (0, 10.35), (-1.5, 9.35), (-2.75, 9.35)]
    foot = BASE - 0.05
    s.plate([(-2.75, foot), (-1.62, foot), *line, (1.62, foot), (2.75, foot), *top], (y0, y1), RED)
    cap = [(-2.92, 9.33), (-1.52, 9.33), (0, 10.36), (1.52, 9.33), (2.92, 9.33)]
    s.plate([*cap, *((x, z + 0.2) for x, z in cap[::-1])], (y0 - 0.14, y1), WHITE_WALL)
    with s.at(moved(y=y0)):
        frame(s, 0, 1.62, 4.6, WHITE_WALL, 0.26, (-0.12, 0.03), foot, 14)
        frame(s, 0, 1.90, 4.6, GREEN_FOOT, 0.07, (-0.05, 0.02), foot, 14)
        shield(s, 8.35)
        for way in (-1, 1):
            for z in (1.6, 3.4, 5.2):
                x = way * 2.33
                s.box((x - 0.26, x + 0.26), (-0.05, 0.05), (z, z + 1.35), OLD_WALL, 0, 0.018)
                with s.at(moved(y=-0.05)):
                    s.box((x - 0.17, x + 0.17), (-0.006, 0), (z + 0.15, z + 1.2), looks.DARK, 0, 0)
                    for i in range(3):
                        e = x - 0.17 + 0.17 * i
                        s.box((e - 0.018, e + 0.018), (-0.05, 0), (z + 0.13, z + 1.22), GREEN, 0, 0)
                    for i in range(6):
                        c = z + 0.15 + 0.21 * i
                        s.box((x - 0.19, x + 0.19), (-0.042, 0), (c - 0.018, c + 0.018), GREEN, 5, 0)
            pillar = [(0.30, 0.44), (0.30, 0.62), (0.20, 0.72), (0.185, 4.2), (0.29, 4.45), (0.30, 4.62)]
            office_parts.column(s, way * 2.42, -0.32, pillar, WHITE_WALL, 18)
            s.box((way * 2.42 - 0.36, way * 2.42 + 0.36), (-0.66, 0.02), (4.6, 4.8), WHITE_WALL, 0, 0.03, 2)
            ball = [(0.15, 4.8), (0.26, 4.95), (0.24, 5.2), (0.10, 5.42), (0.02, 5.5)]
            office_parts.column(s, way * 2.42, -0.32, ball, DOME_GREEN, 14)
        things.fallen_plaster(s, 1.75, 8.35, 0.5, 0.6)
        things.fallen_plaster(s, -2.15, 7.4, 0.5, 0.35)
    s.box((-3.3, 3.3), (y0 - 0.9, -DEEP - 0.7), (0.2, BASE - 0.01), looks.CEMENT, 0, 0.03, 2)
    for i in range(2):
        e = 3.5 - 0.1 * i
        s.box((-e, e), (y0 - 1.7 + 0.4 * i, y0 - 0.8), (0, 0.15 + 0.15 * i), looks.CEMENT, -4 + 7 * i, 0.03, 2)
    for way in (-1, 1):
        rack(s, way * 4.2, -DEEP - 0.45, BASE, 1.5)
        office_parts.pot(s, way * 3.6, y0 + 0.2, BASE, 1.15)
        with s.at(moved(y=-DEEP)):
            office_parts.light(s, way * 4.35, 3.35)
        fittings.bench(s, way * 8.6, -7.1, BASE, 1.8)


def dome(s):
    CutRoof((WIDE + 1.25, DEEP + 1.075), (4.7, 4.7), TOP + 0.42, TOP + 2.32).draw(s, 1.24, 0.41, 0.045, 3.4)
    s.box((-4.75, 4.75), (-4.75, 4.75), (TOP + 2.0, TOP + 2.55), WHITE_WALL, 0, 0.06, 2)
    z = TOP + 2.5
    s.turned([(4.45, z - 0.05), (4.45, z + 0.15), (4.2, z + 0.25)], WHITE_WALL, 0, 44)
    s.turned([(4.2, z + 0.2), (4.2, z + 1.8)], OCHRE, 0, 44)
    s.turned([(4.2, z + 1.75), (4.45, z + 1.85), (4.5, z + 2.0), (4.3, z + 2.1), (4.0, z + 2.1)], WHITE_WALL, 0, 44)
    for i in range(12):
        with s.at(moved(turn=math.tau * i / 12)), s.at(moved(y=-4.19)):
            niche(s, 0, z + 0.45, 0.36, 0.55, looks.GLASS, WHITE_WALL, 0.11)
            s.box((-0.02, 0.02), (-0.04, 0), (z + 0.45, z + 1.45), GREEN, 0, 0)
            s.box((-0.36, 0.36), (-0.035, 0), (z + 0.86, z + 0.9), GREEN, 0, 0)
    line = [
        (4.02, 2.05),
        (4.16, 2.6),
        (4.18, 3.2),
        (4.04, 3.9),
        (3.70, 4.65),
        (3.15, 5.35),
        (2.42, 5.95),
        (1.60, 6.42),
        (0.85, 6.78),
        (0.35, 7.05),
        (0.12, 7.35),
    ]
    s.turned([(r, z + c) for r, c in line], DOME_GREEN, 0, 48)
    # The dome is made of sheets, and a rib covers each of their joints.
    for i in range(16):
        a = math.tau * i / 16
        rows = []
        for r, c in line[1:-1]:
            u, v, e = math.cos(a), math.sin(a), 0.045
            rows.append(
                [
                    (u * q - v * p, v * q + u * p, z + c)
                    for q, p in ((r - 0.02, -e), (r + 0.05, -e * 0.6), (r + 0.05, e * 0.6), (r - 0.02, e))
                ]
            )
        s.loft(rows, DOME_GREEN, -10)
    for c, r in ((3.9, 4.04), (5.35, 3.15)):
        rings = []
        for j in range(33):
            a = math.tau * j / 32
            rings.append(
                [
                    (math.cos(a) * q, math.sin(a) * q, z + c + h)
                    for q, h in ((r - 0.05, -0.04), (r + 0.035, -0.04), (r + 0.02, 0.04), (r - 0.07, 0.04))
                ]
            )
        s.loft(rings, DOME_GREEN, -6)
    finial(s, 0, 0, z + 7.3, 1.7)


def build(s):
    with s.at(moved(x=0.27, y=1.01)):
        galleries(s)
        hall(s)
        portal(s)
        dome(s)
        minaret(s, -WIDE - 2.6, -DEEP + 1.0, 10.2, 17.0, 20.4, 1.06)
        minaret(s, WIDE + 2.4, DEEP - 2.2, 8.6, 14.2, 17.0, 0.88)
        for way in (-1, 1):
            with s.at(moved(way * WIDE, turn=way * math.pi / 2)):
                for y in (-6.05, 3.2):
                    fittings.drain(s, way * y, 0.45, TOP - 0.1, looks.WHITE, 0.07, -0.13)
        with s.at(moved(y=DEEP, turn=math.pi)):
            for x, z in ((-6.0, 1.9), (3.2, 5.0), (7.2, 0.9)):
                things.fallen_plaster(s, x, z, 0.8, 0.5)
            fittings.cooler(s, 1.9, 3.6, 1.2)
            openings.vent(s, -2.1, 7.6)
        grand.lines(s, [(-15.4, -7.0, 17.6), (-4.4, -3.6, 10.6), (4.4, 3.0, 10.6), (15.0, 6.6, 14.9)], 0.3, 0.02)
