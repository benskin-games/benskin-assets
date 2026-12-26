"""The water tower of a town: a round tank on eight legs, with a ladder in a cage and a tap for the neighbours."""

import math

from . import civic, looks, openings, signs, things
from .solid import moved

LEGS = ((3.0, 0.2), (2.72, 4.6), (2.55, 8.6), (2.66, 12.6), (2.9, 16.6))
TANK = ((1.2, 15.6), (2.9, 16.4), (4.86, 17.6), (4.98, 17.9), (4.98, 21.6))
SIDES = 32


def reach(z):
    """How far from the middle a leg stands at this height."""
    for (a, low), (b, high) in zip(LEGS, LEGS[1:]):
        if z <= high:
            return a + (b - a) * (z - low) / (high - low)
    return LEGS[-1][0]


def leg(s, angle):
    """A square leg with its corners cut, cast in pieces of which the joints still show."""
    with s.at(moved(turn=angle)):
        cuts = [0.2 + 16.4 * i / 8 for i in range(9)]
        for low, high in zip(cuts, cuts[1:]):
            rings = []
            for z in (low, high - 0.012):
                x, h = reach(z), 0.25 + 0.05 * (1 - z / 17)
                c = h - 0.05
                line = [(h, -c), (h, c), (c, h), (-c, h), (-h, c), (-h, -c), (-c, -h), (c, -h)]
                rings.append([(x + a, b, z) for a, b in line])
            s.loft(rings, looks.CEMENT, s.random.uniform(-5, 5))
        s.box((2.55, 3.45), (-0.45, 0.45), (0.1, 0.62), looks.CEMENT, -6, 0.04, 2)


def braces(s):
    for z in (5.4, 10.8):
        r = reach(z)
        half = r * math.sin(math.pi / 8)
        for i in range(8):
            with s.at(moved(turn=2 * math.pi * (i + 0.5) / 8)):
                e = r * math.cos(math.pi / 8)
                s.box((e - 0.17, e + 0.17), (-half + 0.13, half - 0.13), (z - 0.22, z + 0.22), looks.CEMENT, 0, 0.025)
        for i in range(4):
            with s.at(moved(turn=math.pi / 4 * i)):
                s.box(
                    (0.5, r - 0.2), (-0.11, 0.11), (z - 0.18 - 0.004 * i, z + 0.18 - 0.004 * i), looks.CEMENT, -5, 0.018
                )
                s.box(
                    (-r + 0.2, -0.5),
                    (-0.11, 0.11),
                    (z - 0.18 - 0.004 * i, z + 0.18 - 0.004 * i),
                    looks.CEMENT,
                    -5,
                    0.018,
                )


def shaft(s):
    """The pipes of the water in the middle, around a hollow post."""
    s.turned([(0.62, 0.2), (0.62, 0.5), (0.5, 0.56), (0.5, 16.3)], looks.CEMENT, -5, 20)
    for i in range(5):
        s.turned(
            [(0.515, 3.0 * i + 1.9), (0.535, 3.0 * i + 1.93), (0.535, 3.0 * i + 2.0), (0.515, 3.0 * i + 2.03)],
            looks.CEMENT,
            6,
            20,
        )
    for angle, r, look in ((-1.2, 0.13, looks.STEEL_BLUE), (-2.0, 0.10, looks.STEEL_BLUE), (0.4, 0.06, looks.TIN)):
        x, y = 0.72 * math.cos(angle), 0.72 * math.sin(angle)
        s.tube([(x, y, 0.2), (x, y, 16.4)], r, look, 0, 12)
        for i in range(9):
            z = 1.0 + 1.85 * i
            s.tube([(x, y, z), (x, y, z + 0.07)], r + 0.035, looks.IRON, 0, 12)


def tank(s):
    s.turned([(1.19, 15.55), *TANK, (4.9, 21.64)], looks.CREAM, 0, SIDES)
    # The joints of the boards into which the concrete was poured.
    for z in (18.75, 19.9, 20.95):
        s.turned([(4.97, z - 0.03), (5.005, z - 0.018), (5.005, z + 0.018), (4.97, z + 0.03)], looks.CEMENT, 0, SIDES)
    s.turned([(4.97, 19.02), (5.015, 19.04), (5.015, 19.80), (4.97, 19.82)], looks.BLUE_BASE, 0, SIDES)
    s.turned(
        [(4.85, 21.55), (5.17, 21.58), (5.18, 21.92), (5.10, 21.97), (3.2, 22.42), (0.7, 23.0)], looks.CEMENT, 4, SIDES
    )
    for i in range(16):
        with s.at(moved(turn=2 * math.pi * (i + 0.5) / 16)):
            s.loft(
                [
                    [
                        (1.35, y, 15.56),
                        (2.95, y, 16.32),
                        (4.84, y, 17.50),
                        (4.95, y, 17.80),
                        (5.05, y, 17.62),
                        (4.95, y, 17.38),
                        (2.95, y, 16.17),
                    ]
                    for y in (-0.09, 0.09)
                ],
                looks.CEMENT,
                0,
            )
    s.turned([(3.32, 16.45), (3.36, 16.38), (3.36, 16.30), (2.4, 16.05), (2.4, 16.3)], looks.CEMENT, -4, SIDES)
    for text, middle in (("ASHIA EAU", -math.pi / 2), ("EAU POTABLE", math.pi / 2)):
        for i, letter in enumerate(text):
            if letter != " ":
                angle = middle + 0.125 * (i - (len(text) - 1) / 2)
                with s.at(moved(5.012 * math.cos(angle), 5.012 * math.sin(angle), turn=angle + math.pi / 2)):
                    signs.words(s, letter, 0, 19.42, 0.52, looks.WHITE, 0.012, 0.02)


def top(s):
    """The lid, the pipes for air, the rail along the edge and the rod for the lightning."""
    s.turned([(0.62, 22.9), (0.62, 23.35), (0.72, 23.37), (0.72, 23.44), (0.1, 23.66)], looks.STEEL_BLUE, 0, 16)
    s.tube([(0, 0, 23.6), (0, 0, 25.2)], 0.022, looks.IRON, 0, 7)
    count = 24
    ring = [
        (4.98 * math.cos(2 * math.pi * i / count), 4.98 * math.sin(2 * math.pi * i / count)) for i in range(count + 1)
    ]
    for a, b in zip(ring, ring[1:]):
        s.tube([(*a, 21.94), (*a, 22.86)], 0.020, looks.WHITE_IRON, 0, 6)
        for z in (22.42, 22.86):
            s.tube([(*a, z), (*b, z)], 0.018, looks.WHITE_IRON, 0, 6)
    for x, y in ((2.6, 1.0), (-2.2, 1.7)):
        s.tube(
            [(x, y, 22.3), (x, y, 22.95), (x + 0.12, y, 23.05), (x + 0.24, y, 22.95), (x + 0.24, y, 22.82)],
            0.06,
            looks.IRON,
            0,
            8,
        )


def ladder(s, angle):
    """A ladder up a leg and over the edge of the tank, inside a cage of hoops."""
    line = [(3.72, 0.3), (3.72, 16.3), (5.30, 17.7), (5.30, 22.9)]

    def at(z):
        for (a, low), (b, high) in zip(line, line[1:]):
            if z <= high:
                return a + (b - a) * (z - low) / (high - low)

    with s.at(moved(turn=angle)):
        for side in (-0.23, 0.23):
            s.tube([(r, side, z) for r, z in line], 0.024, looks.IRON, 0, 6)
        for i in range(74):
            z = 0.55 + 0.30 * i
            s.tube([(at(z), -0.23, z), (at(z), 0.23, z)], 0.012, looks.IRON, 4, 5)
        hoops = [2.6 + 1.1 * i for i in range(12)]
        turns = [-math.pi / 2 + math.pi * j / 8 for j in range(9)]
        for z in hoops:
            s.tube([(at(z) + 0.62 * math.cos(q), 0.34 * math.sin(q), z) for q in turns], 0.013, looks.IRON, 0, 4)
        for q in (turns[2], turns[4], turns[6]):
            points = [(at(z) + 0.62 * math.cos(q), 0.34 * math.sin(q), z) for z in (2.6, 14.7)]
            s.tube(points, 0.013, looks.IRON, 0, 4)
        for z in (2.0, 6.0, 10.0, 14.0):
            for side in (-0.23, 0.23):
                s.tube([(reach(z) + 0.2, side, z), (3.72, side, z)], 0.018, looks.IRON, 0, 5)


def foot(s):
    s.turned([(3.62, 0.0), (3.62, 0.17), (3.56, 0.23), (0.3, 0.27)], looks.FLOOR, 0, SIDES)
    x, y = (-0.95, 0.95), (-3.45, -2.1)
    walls = {
        "front": [civic.door(-0.3, 0.27, 0.8, 1.75, looks.GREEN_PAINT, looks.GREEN_PAINT, 0.5)],
        "left": [civic.pierced(2.75, 1.45, 0.6, 0.4, 3, 2)],
        "right": [civic.pierced(-2.75, 1.45, 0.6, 0.4, 3, 2)],
    }
    civic.hull(s, x, y, (0.2, 2.35), looks.CREAM, walls, looks.BLUE_BASE, 0.75)
    s.box((-1.1, 1.1), (-3.6, -1.95), (2.33, 2.46), looks.CEMENT, 0, 0.02, 2)
    with s.at(moved(y=y[0])):
        signs.sign_small(s, 0.55, 1.35, 0.42, 0.42, looks.YELLOW, "DANGER\nDEFENSE\nD'ENTRER", looks.DARK)
        things.lamp(s, 0.45, 2.1)
    # The tap for the neighbours, with what waits for water.
    with s.at(moved(2.75, -1.15, 0.24, turn=1.18)):
        s.box((-0.45, 0.45), (0.0, 0.22), (0, 1.0), looks.CEMENT, 0, 0.03, 2)
        s.box((-0.55, 0.55), (-0.62, 0.0), (0, 0.10), looks.CEMENT, -8, 0.02)
        for e in (-0.22, 0.22):
            s.tube([(e, 0.02, 0.80), (e, -0.14, 0.80), (e, -0.17, 0.70)], 0.018, looks.IRON, 6, 7)
            s.tube([(e - 0.05, -0.08, 0.86), (e + 0.05, -0.08, 0.86)], 0.009, looks.RED, 0, 5)
        things.bucket(s, -0.22, -0.28, 0.10, looks.BLUE)
        things.bucket(s, 0.24, -0.30, 0.10, looks.YELLOW)
    things.bucket(s, 1.45, -3.0, 0.23, looks.GREEN)
    for x, y, r in ((-1.9, -1.5, 0.16), (-1.55, -1.5, 0.16)):
        s.tube([(x, y, 0.23), (x, y, 0.62)], r, looks.STEEL_BLUE, 0, 12)
        openings.ring(s, x, y, 1.02, 0.17, 0.016, looks.RED, 14)
        s.tube([(x, y, 0.62), (x, y, 1.02)], 0.03, looks.IRON, 0, 7)
    s.tube([(-2.6, -1.5, 0.42), (-0.7, -1.5, 0.42), (-0.35, -0.75, 0.42)], 0.09, looks.STEEL_BLUE, -4, 10)


def build(s):
    foot(s)
    for i in range(8):
        leg(s, 2 * math.pi * i / 8)
    braces(s)
    shaft(s)
    tank(s)
    top(s)
    ladder(s, 0.0)
