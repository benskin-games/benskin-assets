"""The gate of the bus station: two painted pillars and a beam with a bus on it, a guard's hut, and a mast of lamps."""

import math

from . import civic, fittings, furniture, looks, roofs, signs, things
from .solid import moved

PILLARS = (-7.02, 2.18)
MIDDLE, Y = -2.42, -0.5
HUT_X, HUT_Y = (3.58, 5.18), (-0.80, 0.80)
MAST = (6.38, 0.0)


def pillar(s, x, way):
    with s.at(moved(x, Y)):
        s.box((-0.75, 0.75), (-0.65, 0.65), (0.0, 0.50), looks.CEMENT, 0, 0.04, 2)
        s.box((-0.60, 0.60), (-0.50, 0.50), (0.45, 7.40), looks.YELLOW_WALL, 0, 0.03, 2)
        s.box((-0.625, 0.625), (-0.525, 0.525), (0.49, 1.60), looks.BLUE_BASE, 0, 0.02, 2)
        for low, high in ((1.58, 1.78), (4.10, 4.30)):
            s.box((-0.65, 0.65), (-0.55, 0.55), (low, high), looks.CREAM, 0, 0.025, 2)
        for grow, low, high in ((0.05, 7.10, 7.24), (0.10, 7.22, 7.40), (0.15, 7.38, 7.62)):
            s.box((-0.6 - grow, 0.6 + grow), (-0.5 - grow, 0.5 + grow), (low, high), looks.CEMENT, 0, 0.025, 2)
        # A raised frame in the plaster on each face, below and above the white band.
        for turn, half, out in (
            (0, 0.42, 0.50),
            (math.pi, 0.42, 0.50),
            (math.pi / 2, 0.32, 0.60),
            (-math.pi / 2, 0.32, 0.60),
        ):
            with s.at(moved(turn=turn)):
                for low, high in ((2.05, 3.85), (4.55, 6.80)):
                    if low > 4 and turn == -way * math.pi / 2:
                        continue
                    for a, b, c, d in (
                        (-half, half, low, low + 0.06),
                        (-half, half, high - 0.06, high),
                        (-half, -half + 0.06, low + 0.05, high - 0.05),
                        (half - 0.06, half, low + 0.05, high - 0.05),
                    ):
                        s.box((a, b), (-out - 0.022, -out + 0.02), (c, d), looks.YELLOW_WALL, 5, 0.008)
        for turn in (0, math.pi):
            with s.at(moved(turn=turn)), s.at(moved(y=-0.5)):
                fittings.papers(s, 0.0, 2.7, 6)
                things.fallen_plaster(s, 0.12 * way, 5.2, 0.42, 0.55)
            with s.at(moved(turn=turn)), s.at(moved(y=-0.525)):
                things.fallen_plaster(s, -0.2 * way, 1.0, 0.45, 0.40)
        # The bracket below the beam, as a quarter of an arch.
        inner = 0.58 * way
        turns = [math.pi / 2 * i / 7 for i in range(8)]
        arch = [(inner + way * 1.35 * (1 - math.cos(q)), 4.05 + 1.35 * math.sin(q)) for q in turns]
        s.plate([(inner, 5.42), *arch, (inner + way * 1.35, 5.42)], (-0.36, 0.36), looks.YELLOW_WALL, -5)


def star(s, x, z, r, look, y=0.0, thick=0.05):
    points = [(r if j % 2 == 0 else r * 0.4, j * math.pi / 5) for j in range(10)]
    s.plate([(x + q * math.sin(a), z + q * math.cos(a)) for q, a in points], (y - thick, y + 0.01), look)


def bus(s, x, z):
    """A small bus in relief, with its load on the roof."""
    s.box((x - 1.30, x + 1.30), (-0.10, 0.0), (z + 0.14, z + 0.78), looks.WHITE_PAINT, 0, 0.05, 2)
    s.box((x - 1.31, x + 1.31), (-0.112, 0.0), (z + 0.14, z + 0.38), looks.RED_PAINT, 0, 0.02)
    for i in range(5):
        a = x - 1.18 + 0.44 * i
        s.box((a, a + 0.36), (-0.114, -0.05), (z + 0.45, z + 0.70), looks.GLASS, 0, 0.012)
    s.box((x + 1.04, x + 1.22), (-0.116, -0.05), (z + 0.24, z + 0.70), looks.GLASS, 6, 0.012)
    for e in (-0.80, 0.78):
        with s.at(moved(x + e, -0.05, z + 0.17, tilt=math.pi / 2)):
            s.turned([(0.17, -0.02), (0.19, 0.0), (0.19, 0.07), (0.16, 0.085)], looks.RUBBER, 0, 16)
            s.turned([(0.09, 0.0), (0.08, 0.095)], looks.WHITE, -8, 12)
    for i, look in enumerate((looks.BLUE, looks.YELLOW, looks.GREEN, looks.CARDBOARD, looks.RED)):
        a = x - 0.95 + 0.38 * i
        s.box((a, a + 0.34), (-0.09, 0.0), (z + 0.77, z + 0.92 + 0.05 * (i % 2)), look, 0, 0.02)


def beam(s):
    half = 4.02
    with s.at(moved(MIDDLE, Y)):
        s.box((-half, half), (-0.42, 0.42), (5.30, 6.86), looks.YELLOW_WALL, 0, 0.025, 2)
        s.box((-half, half), (-0.45, 0.45), (5.27, 5.52), looks.BLUE_BASE, 0, 0.025, 2)
        s.box((-half, half), (-0.47, 0.47), (6.72, 6.92), looks.CREAM, 0, 0.025, 2)
        for i in range(5):
            a = -half + 2 * half * i / 5
            s.box(
                (a + 0.004, a + 2 * half / 5 - 0.004),
                (-0.52, 0.52),
                (6.91, 6.98 + 0.004 * (i % 2)),
                looks.CEMENT,
                0,
                0.014,
            )
        for turn, text in ((0, "GARE ROUTIÈRE"), (math.pi, "BON VOYAGE")):
            with s.at(moved(turn=turn)), s.at(moved(y=-0.42)):
                signs.words(s, text, 1.15, 6.12, 0.52, looks.RED, 0.0, 0.05, 4.4)
                bus(s, -2.55, 5.68)
                star(s, -3.78, 6.35, 0.17, looks.RED, 0.0)
                star(s, 3.72, 6.12, 0.20, looks.RED, 0.0)
                things.fallen_plaster(s, 2.2 - 0.6 * turn, 5.72, 0.55, 0.22)
        # Two horns call the buses.
        for x, turn in ((-1.4, 0.35), (1.6, -0.3), (0.2, math.pi)):
            s.tube([(x, 0, 6.95), (x, 0, 7.42)], 0.022, looks.IRON, 0, 7)
            with s.at(moved(x, 0, 7.36, turn=turn, tilt=math.pi / 2)):
                s.turned(
                    [
                        (0.05, -0.16),
                        (0.06, 0.02),
                        (0.10, 0.20),
                        (0.20, 0.36),
                        (0.205, 0.37),
                        (0.17, 0.355),
                        (0.05, 0.18),
                    ],
                    looks.WHITE,
                    -6,
                    16,
                )
        s.tube([(-3.9, 0.3, 7.05), (0, 0.32, 6.99), (4.4, 0.3, 7.05)], 0.012, looks.RUBBER, 0, 5)


def hut(s):
    walls = {
        "front": [civic.blades(4.38, 1.25, 0.95, 0.85, looks.BLUE_PAINT, True)],
        "left": [civic.door(-0.15, 0.15, 0.75, 1.95, looks.STEEL_BLUE, looks.BLUE_PAINT, 0.9)],
        "right": [civic.blades(0.0, 1.25, 0.8, 0.8, looks.BLUE_PAINT, True)],
        "back": [civic.pierced(-4.38, 1.6, 0.75, 0.5, 3, 2)],
    }
    s.box((HUT_X[0] - 0.1, HUT_X[1] + 0.1), (HUT_Y[0] - 0.1, HUT_Y[1] + 0.1), (0, 0.15), looks.FLOOR, 0, 0.02, 2)
    civic.hull(s, HUT_X, HUT_Y, (0.13, 2.42), looks.CREAM, walls, looks.BLUE_BASE, 0.80)
    slope = roofs.Slope((3.33, 5.43), (-1.24, 2.40), (1.10, 2.76))
    s.box((HUT_X[0] + 0.02, HUT_X[1] - 0.02), (0.62, 0.78), (2.40, 2.63), looks.CREAM, -5, 0.01)
    for x in (HUT_X[0] + 0.08, HUT_X[1] - 0.08):
        with s.at(moved(x, turn=math.pi / 2)):
            s.plate([(HUT_Y[0] + 0.02, 2.40), (0.70, 2.40), (0.70, 2.62)], (-0.06, 0.06), looks.CREAM, -5)
    roofs.sheets(s, slope, courses=1, pitch=0.13)
    roofs.timber(s, slope, purlins=3)
    roofs.nails(s, slope, (0.15, 1.2, 2.2))
    roofs.weight(s, slope, 4.8, 1.4, "stone")
    roofs.weight(s, slope, 3.9, 0.8, "tyre")
    with s.at(moved(y=HUT_Y[0])):
        signs.sign_small(s, 4.38, 2.14, 0.9, 0.17, looks.WHITE, "GUICHET", looks.BLUE)
        things.fallen_plaster(s, 5.0, 1.1, 0.25, 0.4)
    furniture.block(s, 5.5, -0.5, 0.0, 0.3)


def mast(s):
    x, y = MAST
    with s.at(moved(x, y)):
        s.box((-0.55, 0.55), (-0.55, 0.55), (0.0, 0.45), looks.CEMENT, 0, 0.05, 2)
        s.turned([(0.44, 0.44), (0.44, 0.48), (0.30, 0.49)], looks.ZINC, -8, 16)
        for i in range(8):
            q = 2 * math.pi * i / 8
            s.tube(
                [(0.37 * math.cos(q), 0.37 * math.sin(q), 0.45), (0.37 * math.cos(q), 0.37 * math.sin(q), 0.56)],
                0.025,
                looks.IRON,
                0,
                6,
            )
        for a, b, r, e in ((0.46, 6.1, 0.29, 0.235), (6.0, 12.1, 0.225, 0.17), (12.0, 18.35, 0.16, 0.105)):
            s.tube([(0, 0, a), (0, 0, b)], r, looks.ZINC, 0, 14, e)
            s.tube([(0, 0, a), (0, 0, a + 0.10)], r + 0.02, looks.ZINC, -12, 14)
        s.box((-0.12, 0.12), (-0.34, -0.22), (0.9, 1.6), looks.STEEL_GREEN, 0, 0.012)
        for i in range(40):
            z = 2.6 + 0.38 * i
            r = 0.30 - 0.0105 * z
            way = 1 if i % 2 else -1
            s.tube(
                [(way * r * 0.8, 0, z), (way * (r + 0.17), 0, z), (way * (r + 0.17), 0, z + 0.04)],
                0.011,
                looks.IRON,
                0,
                5,
            )
        head(s, 17.78)


def head(s, z):
    """A ring that carries eight lamps, as a basket around the top."""
    for h, r in ((0.0, 1.10), (-0.42, 0.95)):
        ring = [(r * math.cos(2 * math.pi * i / 20), r * math.sin(2 * math.pi * i / 20), z + h) for i in range(21)]
        for a, b in zip(ring, ring[1:]):
            s.tube([a, b], 0.028, looks.ZINC, -6, 6)
    for i in range(4):
        q = math.pi / 2 * i + 0.4
        s.tube(
            [(0.08 * math.cos(q), 0.08 * math.sin(q), z), (1.10 * math.cos(q), 1.10 * math.sin(q), z)],
            0.026,
            looks.ZINC,
            0,
            6,
        )
        s.tube(
            [(0.1 * math.cos(q), 0.1 * math.sin(q), z - 0.7), (0.95 * math.cos(q), 0.95 * math.sin(q), z - 0.42)],
            0.02,
            looks.ZINC,
            0,
            6,
        )
    for i in range(8):
        with s.at(moved(turn=i * math.pi / 4 + 0.2)):
            s.tube([(0, -1.10, z), (0, -1.16, z + 0.16)], 0.02, looks.IRON, 0, 6)
            with s.at(moved(0, -1.17, z + 0.10, tilt=0.55)):
                s.box((-0.23, 0.23), (-0.10, 0.06), (-0.19, 0.19), looks.IRON, 6, 0.02)
                s.box((-0.20, 0.20), (-0.108, -0.09), (-0.16, 0.16), looks.BULB, 0, 0.006)
                for e in (-0.12, 0, 0.12):
                    s.box((e - 0.012, e + 0.012), (0.05, 0.10), (-0.15, 0.15), looks.IRON, -6, 0)
                s.box((-0.25, 0.25), (-0.18, 0.02), (0.18, 0.20), looks.IRON, 0, 0)


def build(s):
    pillar(s, PILLARS[0], 1)
    pillar(s, PILLARS[1], -1)
    beam(s)
    hut(s)
    mast(s)
