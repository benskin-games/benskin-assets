"""The two low ministries behind their fence: one between curved fins of burnt red, and an old house with galleries."""

import math

from . import civic, fittings, grand, looks, office_parts, roofs, two_storey, works
from .grand import WHITE_WALL, rounded
from .office_parts import BURNT, FRAME, OCHRE, SAND_WALL, UMBER, column, fin
from .solid import moved

WIDE, DEEP = 12.4, 5.2
GREEN_WOOD = looks.GREEN_PAINT


def screen(s, x, z):
    """A net of burnt clay before a window, which keeps the sun out."""
    for j in range(5):
        u = x - 1.05 + 0.525 * j
        s.box((u - 0.035, u + 0.035), (-0.62, -0.5), (z - 0.25, z + 2.35), BURNT, s.random.uniform(-6, 2), 0)
    for j in range(5):
        v = z + 0.02 + 0.53 * j
        s.box((x - 1.12, x + 1.12), (-0.6, -0.52), (v - 0.03, v + 0.03), BURNT, s.random.uniform(-4, 4), 0)
    for e in (x - 1.05, x + 1.05):
        s.box((e - 0.02, e + 0.02), (-0.55, 0.0), (z + 1.0, z + 1.06), looks.IRON, 0, 0)


def fins(s):
    with s.at(moved(y=3.22)):
        house_of_fins(s)


def house_of_fins(s):
    top = 11.6
    s.box((-WIDE - 0.7, WIDE + 0.7), (-DEEP - 1.9, DEEP + 1.2), (0, 0.35), grand.EARTH_FLOOR, 0, 0.05, 2)
    s.box((-WIDE + 0.8, WIDE - 0.8), (-DEEP + 0.9, DEEP - 0.4), (0.3, 3.7), looks.DARK, 0, 0)
    s.box((-WIDE, WIDE), (-DEEP, DEEP), (4.3, top - 0.5), UMBER, 0, 0.02)
    with s.at(moved(y=-DEEP + 0.9)):
        office_parts.glass_front(s, 0, 0.35, 4.4, 2.8, 4, 4)
        s.box((-2.25, 2.25), (-0.03, 0.0), (3.15, 3.65), OCHRE, 0, 0.005)
        for way in (-1, 1):
            office_parts.glass_front(s, way * 6.9, 0.35, 9.3, 3.25, 8)
            office_parts.light(s, way * 2.7, 2.9)
    with s.at(moved(turn=math.pi)), s.at(moved(y=-DEEP + 0.4)):
        office_parts.glass_front(s, 0, 0.35, 23.0, 3.25, 18)
    for way in (-1, 1):
        with s.at(moved(way * (WIDE - 0.8), 0.25, turn=way * math.pi / 2)):
            office_parts.glass_front(s, 0, 0.35, 9.0, 3.25, 7)
    for steps in (
        ((0.3, 1.3, 0.6, 3.55), (0.5, 1.5, 0.7, 3.68), (0.5, 1.5, 0.7, 4.35), (0.42, 1.42, 0.66, 4.45)),
        (
            (0.15, 0.35, 0.5, 10.9),
            (0.35, 0.55, 0.6, 11.02),
            (0.35, 0.55, 0.6, 11.86),
            (0.27, 0.47, 0.55, 11.95),
            (0.02, 0.22, 0.4, 11.95),
            (-0.03, 0.17, 0.4, 11.72),
        ),
    ):
        s.loft([[(x, y, z) for x, y in rounded(WIDE + a, DEEP + b, r, 5)] for a, b, r, z in steps], SAND_WALL)
    outer = [(2.0, 0.3), (1.62, 1.4), (1.25, 2.8), (1.0, 4.8), (0.85, 7.2), (1.0, 9.8), (1.45, 12.2), (2.1, 14.3)]
    inner = [(1.78, 14.38), (1.0, 12.9), (0.4, top), (-0.1, 9), (-0.1, 4.0), (0.25, 2), (0.6, 0.3)]
    for turn in (0.0, math.pi):
        with s.at(moved(turn=turn)), s.at(moved(y=-DEEP)):
            for i in range(9):
                x = -WIDE + 2 * WIDE * (i + 0.5) / 9
                for z in (4.95, 8.0):
                    s.box((x - 1.07, x + 1.07), (-0.012, 0), (z - 0.02, z + 2.12), looks.DARK, 0, 0)
                    with s.at(moved(y=-0.014)):
                        office_parts.window(s, x, z, 2.1, 2.1, 3, FRAME, 0.66)
                    screen(s, x, z)
            for i in range(10):
                with s.at(moved(-WIDE + 2 * WIDE * i / 9, -0.35)):
                    fin(s, outer, inner, (0.5, 0.34), BURNT, s.random.uniform(-3, 4), 3, 0.045)
    for way in (-1, 1):
        with s.at(moved(way * WIDE, turn=way * math.pi / 2)):
            for z in (4.95, 8.0):
                for y in (-3.2, 0, 3.2):
                    s.box((y - 0.87, y + 0.87), (-0.012, 0), (z - 0.02, z + 1.92), looks.DARK, 0, 0)
                    with s.at(moved(y=-0.014)):
                        office_parts.window(s, y, z, 1.7, 1.9, 2, FRAME, 0.66, out=0.12)
                    civic.ledge(s, y, z - 0.03, 1.7)
                fittings.cooler(s, 1.6, z + 0.1, 1.0)
            fittings.drain(s, 4.6, 4.5, 10.8)
    grand.slab(s, 2.4, 1.5, 0.5, (3.2, 3.5), OCHRE, 0, -DEEP - 1.7, soft=0.06)
    for x in (-1.9, 1.9):
        column(s, x, -DEEP - 2.8, [(0.28, 0), (0.28, 0.15), (0.16, 0.25), (0.14, 2.9), (0.26, 3.24)], SAND_WALL)
    fittings.step(s, 0, -DEEP - 1.9, 5.5, 0.35, 2, 0.36, grand.EARTH_FLOOR)
    for x in (-7, 3):
        s.box((x - 1.1, x + 1.1), (-1.2, 1.0), (top + 0.1, top + 1.3), (looks.ZINC[0], "steel"), 0, 0.03)
        works.turbine(s, x, -0.1, top + 1.28, 0.42)
    fittings.tank(s, 8, 1, top + 0.12, 1.0, 2.1)
    office_parts.dish(s, -9.5, 2.5, top + 0.1)
    office_parts.dish(s, 10.5, -2, top + 0.1, 0.5)
    points = [(-12.2, 7.4), (-6.9, 7.5), (-1.4, 7.4), (4.1, 7.5)]
    grand.lines(s, [(x, -DEEP - 0.75, z) for x, z in points], 0.25, 0.02)
    for x in (-3.4, 3.4):
        office_parts.pot(s, x, -DEEP - 1.55, 0.35, 1.05)
    for x in (-7.6, 7.6):
        office_parts.seat(s, x, -DEEP + 0.3, 0.36)
    office_parts.yard(s, -13.47, -7.4)


def shutters(x, z, w, h, open_=(0.0, 0.0), cloth=None):
    """The window of the old house: panes behind two leaves with slats. An angle of 0 is a leaf that is shut."""

    def draw(s):
        civic.dark(s, x, z, w, h)
        if any(open_):
            civic.panes(x, z, w, h, looks.WHITE_PAINT, 2, cloth=cloth, across=1).draw(s)
        s.box((x - w / 2 - 0.10, x + w / 2 + 0.10), (-0.09, 0.03), (z - 0.09, z), WHITE_WALL, 0, 0.015)
        s.box((x - w / 2 - 0.10, x + w / 2 + 0.10), (-0.07, 0.03), (z + h + 0.01, z + h + 0.12), WHITE_WALL, 0, 0.015)
        for way, angle in zip((-1, 1), open_):
            with s.at(moved(x + way * w / 2, -0.03, z + 0.01, turn=way * angle)):
                slats(s, -way * (w / 2 - 0.004), h - 0.02)

    return civic.Opening(x, z, w, h, draw)


def slats(s, w, h, count=9):
    """One leaf on its hinge at x = 0."""
    a, b = sorted((0, w))
    for c, d in ((a, a + 0.065), (b - 0.065, b)):
        s.box((c, d), (-0.018, 0.018), (0, h), GREEN_WOOD, 3, 0)
    for c in (0, h / 2 - 0.035, h - 0.07):
        s.box((a + 0.065, b - 0.065), (-0.016, 0.016), (c, c + 0.07), GREEN_WOOD, 0, 0)
    step = (h - 0.14) / count
    for i in range(count):
        with s.at(moved(z=0.07 + step * (i + 0.5), tilt=0.62)):
            e = step * 0.62
            s.box((a + 0.065, b - 0.065), (-0.004, 0.004), (-e, e), GREEN_WOOD, s.random.uniform(-9, 5), 0)


def house(s):
    with s.at(moved(y=4.48)):
        old_house(s)


def old_house(s):
    top, front = 8.6, -DEEP - 2.3
    s.box((-WIDE - 0.6, WIDE + 0.6), (-DEEP - 2.6, DEEP + 1.0), (0, 0.55), grand.EARTH_FLOOR, 0, 0.05, 2)
    bay = (2 * WIDE - 0.6) / 7
    places = [-WIDE + 0.3 + bay * (i + 0.5) for i in range(7)]
    found, back = [], []
    for i, x in enumerate(places):
        if i == 3:
            found.append(civic.door(x, 0.55, 2.0, 2.7, GREEN_WOOD, looks.WHITE_PAINT, 0.9, 2))
        else:
            found.append(
                shutters(
                    x, 1.35, 1.3, 1.75, ((2.7, 2.7), (0, 0), (0, 2.6))[i % 3], looks.PALE_CLOTH if i % 3 == 0 else None
                )
            )
        if i % 2:
            found.append(civic.door(x, 4.78, 1.2, 2.4, GREEN_WOOD, looks.WHITE_PAINT, 0.0, 2))
        else:
            found.append(shutters(x, 5.55, 1.3, 1.75, ((0, 0), (2.6, 2.6))[i % 4 // 2]))
    for z in (1.35, 5.55):
        for i in range(6):
            x = -WIDE + 2.1 + i * (2 * WIDE - 4.2) / 5
            back.append(
                shutters(x, z, 1.2, 1.7)
                if i % 2
                else civic.panes(x, z, 1.2, 1.7, looks.WHITE_PAINT, 2, across=1, barred=z < 2)
            )
    ends = [shutters(y, z, 1.15, 1.7) for z in (1.35, 5.55) for y in (-2.9, 0, 2.9)]
    sides = {"front": found, "back": back, "left": ends, "right": ends}
    civic.hull(s, (-WIDE, WIDE), (-DEEP, DEEP), (0.45, top), SAND_WALL, sides, looks.BROWN_BASE, 1.2, 1)
    galleries(s, places, bay, front, top)
    old_roof(s, front, top)
    gable(s, front, top)
    doorstep(s)
    with s.at(moved(turn=math.pi)), s.at(moved(y=-DEEP)):
        for x in (-6.2, 1.0):
            fittings.cooler(s, x, 4.3, 1.2)
    for way in (-1, 1):
        with s.at(moved(way * WIDE, turn=way * math.pi / 2)):
            fittings.drain(s, -4.9 if way > 0 else 4.9, 0.55, top)
        office_parts.seat(s, way * 5.4, -DEEP - 0.45, 0.56)
        office_parts.pot(s, way * 2.6, -DEEP - 2.95, 0.0, 1.15)
    office_parts.yard(s, -14.44, -8.4)


def galleries(s, places, bay, front, top):
    with s.at(moved(y=front)):
        for low, high in ((0.55, 4.4), (4.75, top - 0.05)):
            arches = [(x, bay / 2 - 0.3, low + 1.95, bay / 2 - 0.3) for x in places]
            grand.arcade(s, (-WIDE, WIDE), (low, high), (0, 0.38), SAND_WALL, arches, WHITE_WALL, wide=0.16, steps=12)
            for x, _, spring, rise in arches:
                s.box(
                    (x - 0.12, x + 0.12),
                    (-0.12, 0.05),
                    (spring + rise - 0.02, spring + rise + 0.33),
                    WHITE_WALL,
                    0,
                    0.025,
                )
            for i in range(8):
                x = -WIDE + bay * i
                s.box((x - 0.06, x + 0.66), (-0.08, 0.44), (low + 1.85, low + 2.01), WHITE_WALL, 0, 0.02)
                s.box((x - 0.05, x + 0.65), (-0.07, 0.43), (low, low + 0.3), WHITE_WALL, -6, 0.015)
        s.box((-WIDE - 0.12, WIDE + 0.12), (-0.14, 2.32), (4.36, 4.78), WHITE_WALL, 0, 0.05, 2)
        s.box((-WIDE - 0.12, WIDE + 0.12), (-0.14, 0.5), (top - 0.2, top + 0.08), WHITE_WALL, 0, 0.04, 2)
    for x in places:
        s.box((x - 1.48, x + 1.48), (front + 0.06, front + 0.32), (5.62, 5.74), WHITE_WALL, 0, 0.025, 2)
        s.box((x - 1.47, x + 1.47), (front + 0.08, front + 0.30), (4.77, 4.88), WHITE_WALL, -5, 0.01)
        for j in range(9):
            with s.at(moved(x - 1.31 + 0.3275 * j, front + 0.19)):
                line = [(0.075, 4.86), (0.045, 4.96), (0.09, 5.16), (0.04, 5.44), (0.075, 5.63)]
                s.turned(line, WHITE_WALL, 0, 6)
        s.tube([(x, -DEEP - 1.1, 4.38), (x, -DEEP - 1.1, 4.05)], 0.012, looks.IRON, 0, 5)
        with s.at(moved(x, -DEEP - 1.1)):
            s.turned([(0.05, 3.8), (0.13, 3.86), (0.14, 3.96), (0.05, 4.07)], looks.BULB, 0, 12)
    for way in (-1, 1):
        a, b = sorted((way * WIDE - 0.2, way * WIDE + 0.2))
        for low, high in ((0.55, 4.4), (4.75, top - 0.05)):
            s.box((a, b), (front + 0.37, -DEEP + 0.02), (low + 2.6, high), SAND_WALL, 0, 0.015)
        with s.at(moved(way * WIDE)):
            fittings.handrail(s, [(0, front + 0.42, 4.78), (0, -DEEP, 4.78)], looks.IRON, 0.95, 0.24)


def old_roof(s, front, top):
    """Four slopes of sheets, with caps of bent sheet over their edges."""
    low, high = front - 0.8, DEEP + 0.9
    half = (high - low) / 2
    middle = (low + high) / 2
    with s.at(moved(y=middle)):
        shape = roofs.Hipped(WIDE + 0.9, half, top + 0.12, top + 4.55)
        roofs.hipped(s, shape, 1.24, 0.31, 0.024, 3, 3.1)
        roofs.soffit(s, WIDE + 0.9, half, (-WIDE, WIDE, -DEEP - middle, DEEP - middle), top - 0.02, 0.3)


def gable(s, front, top):
    """The small gable over the door, with a round plate where a clock never came."""
    y = front - 0.85
    s.loft(
        [[(x, e, z) for x, z in ((-2.6, top + 0.1), (2.6, top + 0.1), (0, top + 1.98))] for e in (y, -2.0)], SAND_WALL
    )
    for way in (-1, 1):
        with s.at(moved(0, -3.6, 0, turn=way * math.pi / 2)):
            ends = sorted((way * (y - 0.3 + 3.6), way * (-1.4 + 3.6)))
            slope = roofs.Slope(ends, (-2.95, top + 0.03), (0.0, top + 2.16))
            roofs.sheets(s, slope, 1.0, 1, 0.25, 0.022, 4)
        rings = []
        for x, z in ((way * 2.9, top - 0.06), (0, top + 2.03)):
            rings.append([(x, y - 0.32, z), (x, y - 0.24, z), (x, y - 0.24, z + 0.2), (x, y - 0.32, z + 0.2)])
        s.loft(rings, WHITE_WALL)
    s.tube([(0, y - 0.33, top + 2.2), (0, -1.4, top + 2.2)], 0.09, looks.ZINC, 0, 8)
    with s.at(moved(0, y, top + 0.85, tilt=math.pi / 2)):
        s.turned([(0.5, -0.02), (0.5, 0.06), (0.42, 0.09), (0.40, 0.04), (0.38, 0.0)], WHITE_WALL, 0, 24)
        s.turned([(0.40, -0.02), (0.40, 0.045)], SAND_WALL, -8, 24)


def doorstep(s):
    fittings.step(s, 0, -DEEP - 2.6, 4.2, 0.55, 3, 0.36, grand.EARTH_FLOOR)
    with s.at(moved(y=-DEEP)):
        s.box((1.35, 2.0), (-0.04, 0.0), (1.9, 2.4), grand.GOLD, 0, 0.006)
    two_storey.dish(s, -WIDE - 0.1, 4.4, 8.0, 0.4)
