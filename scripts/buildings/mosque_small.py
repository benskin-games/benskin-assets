"""The gate of the mosque, the first small mosque of the quarter, and the place to wash before prayer."""

import math

from . import civic, fittings, grand, looks, office_parts, roofs, things
from .grand import GOLD, WHITE_WALL
from .mosque_parts import (
    GREEN,
    GREEN_FOOT,
    OCHRE,
    OLD_WALL,
    RED,
    ROOF_GREEN,
    TILE,
    CutRoof,
    arcade,
    doors,
    finial,
    frame,
    kettle,
    lancet,
    lattice,
    niche,
    pointed,
    rack,
    shield,
)
from .solid import mixed, moved

OLD_SHEET = (mixed(laterite=0.30, laterite_wet=0.36, sheet_metal=0.34), "sheet")
WATER = (mixed(sky_day=0.6, sky_night=0.2, sheet_metal=0.2), "glass")
TURNS = (0.0, math.pi)


def grille(s, x, r, z, spring):
    """Bars that fill a pointed arch."""
    line = pointed(x, r - 0.06, spring, 10)

    def top(e):
        for (a, c), (b, d) in zip(line, line[1:]):
            if a <= e <= b:
                return c + (d - c) * (e - a) / max(1e-6, b - a)
        return spring

    for i in range(13):
        e = x - (r - 0.08) + 2 * (r - 0.08) * i / 12
        s.box((e - 0.014, e + 0.014), (-0.014, 0.014), (z, top(e)), looks.IRON, 0, 0)
    for c in (z + 0.08, z + 1.0, spring):
        s.box((x - r + 0.05, x + r - 0.05), (-0.025, 0.025), (c - 0.03, c + 0.03), looks.IRON, 0, 0)
    s.box((x - 0.06, x + 0.06), (-0.06, 0.04), (z + 0.95, z + 1.12), GOLD, 0, 0.01)
    grand.ribbon(s, line, 0.06, (-0.03, 0.03), looks.IRON)


def gate(s):
    with s.at(moved(0, -0.13)):
        whole_gate(s)


def whole_gate(s):
    wall(s)
    for way in (-1, 1):
        grille(s, way * 4.85, 1.2, 0.06, 2.6)
        leaf(s, way)
        guard_room(s, way)


def wall(s):
    y0, y1 = -0.45, 0.45
    line = [
        (-6.6, 0),
        (-6.05, 0),
        *pointed(-4.85, 1.2, 2.6, 10),
        (-3.65, 0),
        (-2.2, 0),
        *pointed(0, 2.2, 2.9, 14),
        (2.2, 0),
    ]
    line += [(3.65, 0), *pointed(4.85, 1.2, 2.6, 10), (6.05, 0), (6.6, 0)]
    s.plate([*line, (6.6, 5.1), (0.75, 7.9), (-0.75, 7.9), (-6.6, 5.1)], (y0, y1), RED)
    cap = [(-6.85, 5.02), (-0.82, 7.9), (0.82, 7.9), (6.85, 5.02)]
    s.plate([*cap, *((x, z + 0.26) for x, z in cap[::-1])], (y0 - 0.14, y1 + 0.14), WHITE_WALL)
    for turn in TURNS:
        with s.at(moved(turn=turn)), s.at(moved(y=y0)):
            for x, r, spring in ((-4.85, 1.2, 2.6), (0, 2.2, 2.9), (4.85, 1.2, 2.6)):
                frame(s, x, r, spring, WHITE_WALL, 0.17, (-0.07, 0.02), None, 14 if r > 2 else 10)
            frame(s, 0, 2.42, 2.9, GREEN_FOOT, 0.07, (-0.04, 0.02), None, 14)
            shield(s, 6.75, 0.57)
            for x in (-6.33, -2.93, 2.93, 6.33):
                pillar = [(0.27, 0), (0.27, 0.22), (0.18, 0.32), (0.165, 2.3), (0.26, 2.5), (0.27, 2.62)]
                office_parts.column(s, x, -0.24, pillar, WHITE_WALL, 18)
                s.box((x - 0.32, x + 0.32), (-0.55, 0.02), (2.6, 2.76), WHITE_WALL, 0, 0.03, 2)
            for x, z, w, h in ((-3.0, 4.6, 0.7, 0.9), (3.3, 5.3, 0.5, 0.6), (-5.6, 4.6, 0.6, 0.35)):
                things.fallen_plaster(s, x, z, w, h)


def leaf(s, way):
    """One of the two leaves in the middle. It is open towards the yard."""
    with s.at(moved(way * 2.16, 0.40, 0, turn=way * (math.pi / 2 - 0.10))):
        a, b = sorted((0, way * 2.05))
        for z in (0.12, 1.15, 2.75):
            s.box((a, b), (-0.03, 0.03), (z, z + 0.07), looks.IRON, 0, 0.008)
        for i in range(12):
            x, top = way * (0.03 + 0.181 * i), 2.85 + 0.32 * math.sin(i / 11 * math.pi / 2)
            s.box((x - 0.015, x + 0.015), (-0.015, 0.015), (0.1, top), looks.IRON, 0, 0)
        s.box((a + 0.02, b - 0.02), (-0.012, 0.012), (0.16, 1.14), (GREEN[0], "steel"), 0, 0)


def guard_room(s, way):
    """A room for the guard on one side, and one for lost shoes and mats on the other."""
    x0, x1 = sorted((way * 6.75, way * 10.9))
    a, b, middle = -1.0, 1.7, way * 8.825
    s.box((x0 - 0.15, x1 + 0.15), (a - 0.8, b + 0.1), (0, 0.18), looks.CEMENT, 0, 0.03, 2)
    found = {
        "front": [
            civic.door(middle - way * 1.2, 0.18, 0.95, 2.1, looks.WOOD),
            lattice(middle + way * 0.65, 1.15, 1.5, 1.1, 5, 4),
        ],
        "back": [lattice(-middle + e, 1.3, 1.1, 1.0, 4, 3) for e in (-0.9, 0.9)],
    }
    civic.hull(s, (x0, x1), (a, b), (0.1, 3.05), RED, found, looks.BROWN_BASE, 0.85)
    s.box((x0 - 0.06, x1 + 0.06), (a - 0.06, b + 0.06), (3.0, 3.28), WHITE_WALL, 0, 0.04, 2)
    slope = roofs.Slope((x0 - 0.05, x1 + 0.05), (a - 1.15, 2.38), (a + 0.02, 2.82))
    roofs.sheets(s, slope, 0.9, 1, 0.18, 0.018, 4, look=ROOF_GREEN)
    for x in (x0 + 0.15, middle, x1 - 0.15):
        s.tube([(x, a, 2.0), (x, a - 1.05, 2.38)], 0.025, looks.IRON, 0, 6)
        s.tube([(x, a, 2.76), (x, a - 1.1, 2.36)], 0.02, looks.IRON, 0, 6)
    things.bench(s, middle + way * 0.65, a - 0.45, 0.18, 1.9, 0.36, looks.OLD_WOOD)
    with s.at(moved(y=a)):
        things.lamp(s, middle - way * 0.35, 2.3)
        things.fallen_plaster(s, middle + way * 1.55, 2.55, 0.5, 0.35)
    if way < 0:
        kettle(s, middle + 0.3, a - 0.55, 0.18, 0.6, looks.GREEN)
        kettle(s, middle + 0.62, a - 0.5, 0.18, 2.2, looks.RED, looks.YELLOW)
    e, f = sorted((way * 10.93, way * 13.4))
    s.box((e, f), (-0.12, 0.12), (0, 2.0), RED, 0, 0.015)
    s.box((e - 0.02, f + 0.04), (-0.2, 0.2), (1.98, 2.14), WHITE_WALL, 0, 0.025)
    x = way * 13.4
    s.box((x - 0.25, x + 0.25), (-0.25, 0.25), (0, 2.35), RED, 0, 0.025, 2)
    s.box((x - 0.32, x + 0.32), (-0.32, 0.32), (2.33, 2.5), WHITE_WALL, 0, 0.03, 2)
    with s.at(moved(y=-0.12)):
        things.fallen_plaster(s, way * 12.1, 1.2, 0.9, 0.6)


def old(s):
    with s.at(moved(0.28, -0.48)):
        old_mosque(s)


def old_mosque(s):
    """Worn plaster, a square tower with teeth, and a roof of old sheets behind a wall with steps."""
    w, y0, y1, h = 4.0, -3.2, 6.6, 3.9
    s.box((-w - 0.4, w + 0.4), (y0 - 2.7, y1 + 0.3), (0, 0.35), looks.CEMENT, 0, 0.04, 2)
    across, r = arcade(s, (-w, w - 2.2), (0.35, 3.35), 3, 0.42, 1.95, (y0 - 2.2, y0 - 1.86), OLD_WALL)
    windows = [lancet(y, 1.5, 0.42, 1.1, OLD_WALL) for y in (-1.4, 1.4, 4.4)]
    found = {
        "front": [
            doors(across[1], 0.35, 0.72, 1.7, OLD_WALL, 0.9, looks.GREEN_PAINT),
            *(lattice(x, 1.25, 0.85, 1.1) for x in (across[0], across[2])),
        ],
        "back": [lattice(x, 1.6, 1.0, 1.1) for x in (-1.9, 1.9)],
        "right": windows,
        "left": [lancet(-y, 1.5, 0.42, 1.1, OLD_WALL) for y in (-1.4, 1.4, 4.4)],
    }
    civic.hull(s, (-w, w), (y0, y1), (0.3, h), OLD_WALL, found, GREEN_FOOT, 1.05)
    s.box((-w - 0.12, w - 2.2), (y0 - 2.34, y0 + 0.02), (3.3, 3.52), WHITE_WALL, 0, 0.035, 2)
    s.box((-w, -w + 0.34), (y0 - 1.87, y0), (2.6, 3.31), OLD_WALL, 0, 0)
    s.box((-w, -w + 0.34), (y0 - 0.4, y0), (0.35, 2.61), OLD_WALL, 0, 0)
    steps = [
        (-w - 0.05, h - 0.1),
        (-w - 0.05, h + 0.55),
        (-w + 0.9, h + 0.55),
        (-w + 0.9, h + 1.05),
        (-w + 1.9, h + 1.05),
    ]
    steps += [(-w + 1.9, h + 1.6), (w - 2.3, h + 1.6), (w - 2.3, h - 0.1)]
    s.plate(steps, (y0 - 0.12, y0 + 0.16), OLD_WALL)
    for (a, c), (b, _) in (steps[1:3], steps[3:5], steps[5:7]):
        s.box((a - 0.06, b + 0.06), (y0 - 0.20, y0 + 0.24), (c - 0.01, c + 0.13), WHITE_WALL, 0, 0.025, 2)
    with s.at(moved(y=y0 - 0.12)):
        niche(s, -0.15, h + 0.35, 0.38, 0.27)
        things.fallen_plaster(s, -2.6, h + 0.25, 0.5, 0.5)
    tower(s, w - 1.05, y0 - 1.1)
    old_roof(s, w, y0, y1, h)
    rack(s, across[0] - 0.05, y0 - 0.45, 0.35, 1.0, 2)
    for i in range(2):
        s.box(
            (-w + 0.1, w - 2.2), (y0 - 3.02 + 0.28 * i, y0 - 2.4), (0, 0.12 + 0.11 * i), looks.CEMENT, -3 + 5 * i, 0.025
        )
    things.barrel(s, -w - 0.75, y0 + 0.6, looks.BLUE, 0.30, 0.88)
    kettle(s, -w - 0.75, y0 + 0.13, 0, -0.6, looks.GREEN)
    kettle(s, -w - 0.42, y0 - 0.1, 0, -2.0, looks.RED, looks.YELLOW)
    with s.at(moved(y=y1, turn=math.pi)):
        things.fallen_plaster(s, 0.2, 1.4, 0.7, 0.9)


def tower(s, x, y):
    b = 1.12
    with s.at(moved(x, y)):
        s.box((-b, b), (-b, b), (0.2, 8.0), OLD_WALL, 0, 0.035, 2)
        s.box((-b - 0.03, b + 0.03), (-b - 0.03, b + 0.03), (0.3, 1.05), GREEN_FOOT, 0, 0.02)
        for z in (3.95, 8.0):
            s.box((-b - 0.16, b + 0.16), (-b - 0.16, b + 0.16), (z, z + 0.2), WHITE_WALL, 0, 0.035, 2)
        for a in range(4):
            with s.at(moved(turn=a * math.pi / 2)), s.at(moved(y=-b)):
                niche(s, 0, 5.0, 0.42, 1.1, looks.DARK, WHITE_WALL, 0.11, 8)
                for i in range(5):
                    s.box((-0.40, 0.40), (-0.035, 0.0), (5.12 + 0.24 * i, 5.16 + 0.24 * i), GREEN, 0, 0)
                if a < 2:
                    s.box((-0.3, 0.3), (-0.012, 0), (1.7, 2.9), looks.DARK, 0, 0)
                    screen(s, 1.7, 0.6, 1.2)
                things.fallen_plaster(s, 0.55, (7.1, 3.2, 4.6, 6.9)[a], 0.5, 0.6)
                for i in range(5):
                    e = -b + 0.06 + (2 * b - 0.12) * i / 4
                    s.box(
                        (e - 0.13, e + 0.13), (-0.12, 0.06), (8.18, 8.62 if i % 2 == 0 else 8.40), WHITE_WALL, 0, 0.025
                    )
        s.turned(
            [(0.80, 8.15), (0.80, 8.35), (0.66, 8.45), (0.66, 9.75), (0.84, 9.85), (0.86, 10.0), (0.70, 10.05)],
            OLD_WALL,
            0,
            8,
        )
        for a in range(4):
            with s.at(moved(turn=a * math.pi / 2)), s.at(moved(y=-0.665)):
                niche(s, 0, 8.6, 0.17, 0.6, looks.DARK, None)
        s.turned([(0.76, 10.02), (0.60, 10.45), (0.34, 11.1), (0.10, 11.7), (0.05, 11.85)], ROOF_GREEN, 0, 8)
        finial(s, 0, 0, 11.8, 0.75)
        for a in (0.3, -1.3):
            grand.loudspeaker(s, math.sin(a), -math.cos(a), 8.95, a, 1.1)
            s.tube(
                [(math.sin(a) * 0.95, -math.cos(a) * 0.95, 8.3), (math.sin(a) * 0.95, -math.cos(a) * 0.95, 8.9)],
                0.02,
                looks.IRON,
                0,
                6,
            )


def screen(s, z, w, h):
    for i in range(4):
        e = -w / 2 + w * i / 3
        s.box((e - 0.028, e + 0.028), (-0.08, 0), (z - 0.03, z + h + 0.03), GREEN, 0, 0)
    for i in range(5):
        c = z + h * i / 4
        s.box((-w / 2 - 0.03, w / 2 + 0.03), (-0.07, 0), (c - 0.028, c + 0.028), GREEN, 4, 0)


def old_roof(s, w, y0, y1, h):
    ends = (y0 + 0.2, y1 + 0.5)
    for way, look in ((-1, [OLD_SHEET]), (1, [looks.ZINC, looks.ZINC, OLD_SHEET])):
        with s.at(moved(turn=way * math.pi / 2)):
            x = ends if way > 0 else (-ends[1], -ends[0])
            slope = roofs.Slope(x, (-w - 0.45, h + 0.0), (0.0, h + 1.40))
            roofs.sheets(s, slope, 1.0, 2, 0.2, 0.02, 4, look=look, by_chance=True)
            roofs.nails(s, slope, (0.15, 2.2, 4.0), 0.5)
            roofs.timber(s, slope, 1.6, 4)
    with s.at(moved(turn=math.pi / 2)):
        pitch = 1.4 / (w + 0.45)
        roofs.ridge(s, ends, 0.0, h + 1.44, (pitch, pitch), 0.24, 2.0)
    for y in (y0 + 0.2, y1 - 0.3):
        s.loft([[(-w + 0.05, e, h - 0.05), (w - 0.05, e, h - 0.05), (0, e, h + 1.22)] for e in (y, y + 0.28)], OLD_WALL)


def wash(s):
    """Taps around a basin, under a green roof on pointed arches."""
    a = 2.75
    s.box((-a - 0.45, a + 0.45), (-a - 0.45, a + 0.45), (0, 0.22), looks.CEMENT, 0, 0.035, 2)
    for i in range(4):
        with s.at(moved(turn=i * math.pi / 2)):
            arcade(s, (-a, a - 0.36), (0.2, 3.25), 2, 0.36, 1.75, (-a, -a + 0.34), OCHRE, steps=12)
            s.box((-a - 0.05, a - 0.3), (-a - 0.06, -a + 0.4), (3.2, 3.4), WHITE_WALL, 0, 0.025)
    for x in (-1, 1):
        for y in (-1, 1):
            with s.at(moved(x * (a - 0.16), y * (a - 0.16))):
                s.box((-0.24, 0.24), (-0.24, 0.24), (0.2, 3.24), OCHRE, 0, 0.03, 2)
                s.box((-0.30, 0.30), (-0.30, 0.30), (0.2, 0.5), WHITE_WALL, -8, 0.025, 2)
                s.box((-0.29, 0.29), (-0.29, 0.29), (1.62, 1.79), WHITE_WALL, 0, 0.025, 2)
    CutRoof((a + 0.75, a + 0.75), (0.12, 0.12), 3.55, 5.30).draw(s, 0.88, 0.22, 0.022, 2.6)
    s.turned([(0.30, 5.2), (0.26, 5.42), (0.10, 5.6), (0.04, 5.7)], ROOF_GREEN, 0, 14)
    finial(s, 0, 0, 5.65, 0.7)
    s.turned([(1.30, 0.2), (1.30, 0.50), (1.24, 0.56), (1.12, 0.56), (1.08, 0.30), (0.62, 0.28)], TILE, 0, 32)
    s.turned([(0.60, 0.2), (0.60, 1.15), (0.66, 1.20), (0.66, 1.30), (0.56, 1.36), (0.10, 1.40)], TILE, 0, 32)
    for low in (0.62, 0.99):
        s.turned(
            [(0.59, low), (0.612, low + 0.01), (0.612, low + 0.13), (0.59, low + 0.14)], (looks.BLUE[0], "coat"), 0, 32
        )
    s.turned([(1.09, 0.33), (1.08, 0.345), (0.61, 0.35)], WATER, 0, 32)
    for i in range(8):
        with s.at(moved(turn=math.tau * (i + 0.5) / 8)):
            s.tube([(0, -0.58, 0.90), (0, -0.74, 0.90), (0, -0.79, 0.87), (0, -0.79, 0.80)], 0.022, looks.TIN, 0, 8)
            s.box((-0.05, 0.05), (-0.70, -0.68), (0.92, 0.96), looks.TIN, -6, 0.004)
            s.box((-0.20, 0.20), (-1.92, -1.58), (0.2, 0.50), looks.CEMENT, s.random.uniform(-6, 6), 0.03, 2)
    colours = (
        (looks.GREEN, looks.WHITE),
        (looks.RED, looks.YELLOW),
        (looks.BLUE, looks.WHITE),
        (looks.YELLOW, looks.GREEN),
    )
    for i in range(7):
        t = math.tau * i / 7 + 0.2
        kettle(s, 1.45 * math.sin(t), -1.45 * math.cos(t), 0.215, t * 2.3, *colours[i % 4])
    s.tube([(0, 0, 3.6), (0, 0, 2.9)], 0.01, looks.IRON, 0, 5)
    s.turned([(0.02, 2.62), (0.09, 2.70), (0.08, 2.82), (0.03, 2.92)], looks.BULB, 0, 12)
    fittings.tank(s, 0, 0, 1.38, 0.42, 0.7, looks.BLUE, 18)
