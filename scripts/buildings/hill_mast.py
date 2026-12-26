"""The mast of the radio on the hill: a lattice of red and white steel in a yard with a wall, on a base of stones."""

import math

from mathutils import Vector

from . import civic, fittings, looks, masonry, roofs, signs, things, walls
from .solid import moved

# The yard reaches further to the front than to the back, for its steps.
SHIFT, BASE, HIGH = 0.395, 0.70, 38.0
LEVELS = [BASE + 27 * i / 6 for i in range(7)] + [31.2]
CORNERS = ((-1, -1), (1, -1), (1, 1), (-1, 1))
YARD_X, YARD_Y = (-4.37, 4.37), (-3.87, 3.87)


def half(z):
    """Half the width of the mast at a height."""
    return 1.75 - (1.75 - 0.42) * min(1, (z - BASE) / 27)


def base(s):
    s.box((-4.56, 4.56), (-4.06, 4.06), (0.0, 0.62), looks.MORTAR, -20, 0)
    for name in ("front", "back", "left", "right"):
        place, ends = civic.side(name, (-4.58, 4.58), (-4.08, 4.08))
        inset = 0.03 if name in ("left", "right") else 0
        with s.at(place):
            masonry.rubble(s, (ends[0] + inset, ends[1] - inset), (0.01, 0.60), high=0.20, long=0.36)
    for x in range(4):
        for y in range(3):
            a, b = -4.66 + 2.33 * x, -4.16 + 2.7733 * y
            s.box(
                (a, a + 2.322),
                (b, b + 2.765),
                (0.60, BASE + s.random.uniform(-0.004, 0.004)),
                looks.CEMENT,
                s.random.uniform(-6, 5),
                0.02,
            )
    for i in range(3):
        s.box(
            (-1.2 + 0.004 * i, 1.2 - 0.004 * i),
            (-4.94 + 0.27 * i, -4.10),
            (0.0, BASE * (i + 1) / 4),
            looks.CEMENT,
            -4 * (i % 2),
            0.02,
            2,
        )


def steel(s, a, b, r, look, tone=0.0, sides=6):
    s.tube([a, b], r, look, tone, sides)


def lattice(s):
    """Seven sections: four legs with plates where they meet, crossed bars and bars across."""
    for i, (low, high) in enumerate(zip(LEVELS, LEVELS[1:])):
        look = looks.RED_PAINT if i % 2 == 0 else looks.WHITE_PAINT
        r = 0.095 if i < 5 else 0.07
        for a, b in CORNERS:
            p, q = half(low), half(high)
            steel(s, (a * p, b * p, low + 0.004), (a * q, b * q, high - 0.004), r, look, sides=10)
            if i == 0:
                s.box(
                    (a * p - 0.32, a * p + 0.32),
                    (b * p - 0.32, b * p + 0.32),
                    (BASE - 0.02, BASE + 0.24),
                    looks.CEMENT,
                    -4,
                    0.03,
                    2,
                )
                s.box(
                    (a * p - 0.2, a * p + 0.2),
                    (b * p - 0.2, b * p + 0.2),
                    (BASE + 0.23, BASE + 0.262),
                    looks.ZINC,
                    -20,
                    0.004,
                )
            else:
                for z in (low - 0.045, low + 0.012):
                    steel(s, (a * p, b * p, z), (a * p, b * p, z + 0.033), r + 0.075, looks.ZINC, -10, 10)
                for k in range(6):
                    t = k * math.pi / 3
                    x, y = a * p + (r + 0.045) * math.cos(t), b * p + (r + 0.045) * math.sin(t)
                    steel(s, (x, y, low - 0.07), (x, y, low + 0.075), 0.013, looks.IRON, 0, 5)
        parts = 3 if i < 3 else 2 if i < 5 else 1
        for (a0, b0), (a1, b1) in zip(CORNERS, (*CORNERS[1:], CORNERS[0])):
            for j in range(parts):
                za, zb = low + (high - low) * j / parts, low + (high - low) * (j + 1) / parts

                def at(a, b, z, f=1.0):
                    return (a * half(z) * f, b * half(z) * f, z)

                steel(s, at(a0, b0, za + 0.06), at(a1, b1, zb - 0.06), 0.032, look, -6)
                steel(s, at(a1, b1, za + 0.06, 0.962), at(a0, b0, zb - 0.06, 0.962), 0.032, look, -9)
                steel(s, at(a0, b0, zb, 0.99), at(a1, b1, zb, 0.99), 0.040, look, -3)
                middle = (za + zb) / 2
                x, y = (a0 + a1) / 2 * half(middle) * 0.98, (b0 + b1) / 2 * half(middle) * 0.98
                flat = abs(a0 - a1) > 0.5
                s.box(
                    (x - (0.10 if flat else 0.045), x + (0.10 if flat else 0.045)),
                    (y - (0.045 if flat else 0.10), y + (0.045 if flat else 0.10)),
                    (middle - 0.1, middle + 0.1),
                    look,
                    -12,
                    0.006,
                )


def ladder(s):
    """The ladder in the middle, with rings that guard who climbs, and the cables beside it."""
    for x in (-0.19, 0.19):
        steel(s, (x, -0.02, BASE), (x, -0.02, 31.1), 0.026, looks.ZINC, -8)
    for i in range(100):
        z = BASE + 0.3 + 0.30 * i
        steel(s, (-0.19, -0.02, z), (0.19, -0.02, z), 0.013, looks.ZINC, 0, 5)
    turns = [math.pi + math.pi * j / 7 for j in range(8)]
    for i in range(20):
        z = BASE + 2.4 + 1.35 * i
        if half(z) > 0.72:
            s.tube([(0.33 * math.cos(q), -0.02 + 0.62 * math.sin(q), z) for q in turns], 0.012, looks.ZINC, 0, 4)
    for i, (x, r) in enumerate(((-0.12, 0.028), (-0.05, 0.034), (0.03, 0.028), (0.10, 0.022))):
        steel(s, (x, 0.14, BASE + 2.45), (x, 0.14, 30.9 - 2.5 * i), r, looks.RUBBER, 5 * i, 7)
        s.tube(
            [(x - 1.95, 1.9, 2.95 + 0.02 * i), (x - 1.2, 1.25 + 0.07 * i, 3.05), (x, 0.2, 3.05), (x, 0.14, 3.25)],
            r * 0.9,
            looks.RUBBER,
            5 * i,
            7,
        )
    for i in range(15):
        z = BASE + 3 + 1.8 * i
        s.box((-0.2, 0.2), (0.10, 0.185), (z, z + 0.035), looks.ZINC, -12, 0)


def platform(s):
    """A round floor of grating below the top, with a rail."""
    s.turned([(0.94, 30.90), (0.95, 30.93), (0.95, 30.99), (0.60, 31.0)], looks.ZINC, -12, 24)
    for z, r in ((31.45, 0.016), (31.88, 0.022)):
        points = [(0.92 * math.cos(math.pi * i / 10), 0.92 * math.sin(math.pi * i / 10), z) for i in range(21)]
        for a, b in zip(points, points[1:]):
            steel(s, a, b, r, looks.ZINC)
    for i in range(10):
        q = math.pi * i / 5
        steel(
            s,
            (0.92 * math.cos(q), 0.92 * math.sin(q), 30.97),
            (0.92 * math.cos(q), 0.92 * math.sin(q), 31.9),
            0.02,
            looks.ZINC,
        )
    for i, (low, high, r) in enumerate(((31.0, 34.4, 0.17), (34.4, 36.4, 0.11), (36.4, 37.88, 0.045))):
        look = looks.WHITE_PAINT if i % 2 == 0 else looks.RED_PAINT
        steel(s, (0, 0, low), (0, 0, high - 0.004), r, look, 0, 14)
        steel(s, (0, 0, high - 0.05), (0, 0, high), r + 0.06, looks.ZINC, -8, 12)
    # The aerials of the radio, in three storeys, to all four sides.
    for z in (31.95, 32.75, 33.55):
        for k in range(4):
            with s.at(moved(z=z, turn=k * math.pi / 2)):
                s.tube([(0.14, 0, 0), (0.66, 0, 0)], 0.022, looks.ZINC, 0, 7)
                for y in (-0.05, 0.05):
                    s.tube([(0.64, y, -0.40), (0.64, y, 0.40)], 0.017, looks.ZINC, 6, 7)
                s.box((0.60, 0.68), (-0.075, 0.075), (-0.04, 0.04), looks.WHITE, -10, 0.01)


def dishes(s):
    for z, turn, size in ((13.5, 0.4, 1.15), (18.2, 2.3, 0.95), (23.0, -1.0, 0.8), (26.4, 1.2, 0.5)):
        way = Vector((math.sin(turn), -math.cos(turn), 0))
        with s.at(moved(way.x * (half(z) + 0.42), way.y * (half(z) + 0.42), z, turn=turn)):
            with s.at(moved(tilt=math.pi / 2)):
                line = [
                    (0.10, -0.24),
                    (0.45, -0.165),
                    (0.80, 0.06),
                    (0.93, 0.24),
                    (0.96, 0.25),
                    (0.96, 0.30),
                    (0.90, 0.30),
                    (0.76, 0.12),
                    (0.58, 0.0),
                    (0.32, -0.11),
                    (0.06, -0.15),
                ]
                s.turned([(r * size, up * size) for r, up in line], looks.WHITE, -4, 26)
                s.turned(
                    [
                        (0.035, -0.2 * size),
                        (0.03, 0.40 * size),
                        (0.085, 0.42 * size),
                        (0.08, 0.50 * size),
                        (0.02, 0.52 * size),
                    ],
                    looks.TIN,
                    0,
                    10,
                )
            for q in (0.5, 2.6, 4.7):
                r = 0.86 * size
                s.tube([(r * math.cos(q), -0.25 * size, r * math.sin(q)), (0, -0.46 * size, 0)], 0.010, looks.TIN, 0, 5)
            s.tube([(0, 0.2 * size, 0), (0, 0.55 + 0.1 * size, 0)], 0.055, looks.ZINC, 0, 9)
            s.box((-0.5 * size, 0.5 * size), (0.36, 0.46), (-0.06, 0.06), looks.ZINC, -12, 0.01)
            s.tube([(0, 0.32, -0.42 * size), (0, 0.32, 0.42 * size)], 0.045, looks.ZINC, -6, 9)
    for q in (0.3, 2.4, 4.5):
        with s.at(moved(z=29.2, turn=q)):
            s.box((-0.14, 0.14), (-0.80, -0.66), (-0.95, 0.95), looks.WHITE, -4, 0.03, 2)
            for z in (-0.6, 0.6):
                s.tube([(0, -0.1, z), (0, -0.67, z)], 0.028, looks.ZINC, 0, 7)
            for x in (-0.07, 0, 0.07):
                s.tube([(x, -0.73, -0.94), (x, -0.70, -1.12), (x * 0.4, -0.2, -1.3)], 0.012, looks.RUBBER, 0, 5)
    lamp(s, 0, 0, 37.86, 0.075)
    for way in (-1, 1):
        e = half(16.5) + 0.17
        lamp(s, way * e, -e, 16.45, 0.10)
        s.tube([(way * (e - 0.17), -e + 0.17, 16.4), (way * e, -e, 16.4)], 0.025, looks.ZINC, 0, 6)


def lamp(s, x, y, z, r):
    """A red lamp that warns aeroplanes."""
    with s.at(moved(x, y, z)):
        s.turned([(r * 1.1, -0.06), (r * 1.1, 0.0), (r * 0.9, 0.01)], looks.IRON, 0, 10)
        s.turned([(r * 0.9, 0.0), (r, r * 0.6), (r * 0.7, r * 1.4), (r * 0.15, r * 1.75)], looks.RED, 16, 10)


def hut(s):
    """The room of the transmitter against the back wall, with its cooler and a roof of sheets."""
    x, y = (-4.05, -2.05), (0.7, 3.3)
    found = {
        "front": [civic.door(-3.02, BASE, 0.85, 2.0, looks.GREEN_PAINT, looks.STEEL_GREEN)],
        "right": [civic.blades(2.55, 1.7, 0.75, 0.6)],
    }
    civic.hull(s, x, y, (BASE - 0.01, 3.02), looks.CREAM, found, looks.GREY_WALL, BASE + 0.5)
    slopes = [
        roofs.Slope((-4.24, -1.86), (0.36, 3.02), (2.0, 3.44)),
        roofs.Slope((-4.24, -1.86), (3.64, 3.02), (2.0, 3.44)),
    ]
    for slope in slopes:
        roofs.sheets(s, slope, courses=1, look=[looks.ZINC, looks.ZINC, looks.RED_SHEET], by_chance=True)
        roofs.timber(s, slope, 0.7)
        roofs.nails(s, slope, (0.14, 0.85, 1.5))
    roofs.ridge(s, (-4.25, -1.85), 2.0, 3.46, (0.26, 0.26))
    for e in (x[0] + 0.06, x[1] - 0.06):
        with s.at(moved(e, turn=math.pi / 2)):
            s.plate([(0.72, 3.0), (3.28, 3.0), (2.0, 3.33)], (-0.05, 0.05), looks.CREAM)
    with s.at(moved(x[1], turn=math.pi / 2)):
        fittings.cooler(s, 1.35, 2.2, 1.3)
    with s.at(moved(y=y[0])):
        signs.sign_small(s, -2.32, 2.15, 0.34, 0.3, looks.YELLOW, "HAUTE\nTENSION", looks.DARK)
        things.lamp(s, -3.02, 2.88)


def yard(s):
    """The wall around the yard with its coil of blades, and the gate."""

    def wall(x):
        walls.plastered(s, x, looks.GREY_BLOCK, looks.RUST_WALL, 1.80, 0.4, shards=False)
        count = max(1, round((x[1] - x[0]) / 1.5))
        for i in range(count + 1):
            e = x[0] + 0.1 + (x[1] - x[0] - 0.2) * i / count
            s.tube([(e, 0, 1.88), (e, 0, 2.30)], 0.014, looks.IRON, 0, 6)
        walls.razor_coil(s, (x[0] + 0.05, x[1] - 0.05), 2.08, 0.16, 0.36)

    for x in ((YARD_X[0] - 0.07, -1.46), (1.46, YARD_X[1] + 0.07)):
        with s.at(moved(0, YARD_Y[0], BASE)):
            wall(x)
    with s.at(moved(0, YARD_Y[1], BASE)):
        wall((YARD_X[0] - 0.07, YARD_X[1] + 0.07))
    for x in YARD_X:
        with s.at(moved(x, 0, BASE, turn=math.pi / 2)):
            wall((YARD_Y[0] + 0.12, YARD_Y[1] - 0.12))
    for x in (-1.62, 1.62):
        with s.at(moved(x, YARD_Y[0], BASE)):
            s.box((-0.17, 0.17), (-0.16, 0.16), (0.0, 2.15), looks.CEMENT, 0, 0.03, 2)
            s.box((-0.23, 0.23), (-0.22, 0.22), (2.14, 2.26), looks.CEMENT, 5, 0.03, 2)
    for way in (-1, 1):
        with s.at(moved(way * 1.40, YARD_Y[0], BASE + 0.07, turn=0.0)):
            leaf(s, -way * 1.38)


def leaf(s, w):
    """One leaf of the gate: a frame of pipes, sheet steel below and rods above."""
    a, b = sorted((0, w))
    for x in (a + 0.03, b - 0.03):
        s.tube([(x, 0, 0), (x, 0, 1.75)], 0.028, looks.STEEL_GREEN, 0, 8)
    for z in (0.02, 0.92, 1.73):
        s.tube([(a + 0.03, 0, z), (b - 0.03, 0, z)], 0.026, looks.STEEL_GREEN, 0, 8)
    s.box((a + 0.04, b - 0.04), (-0.006, 0.006), (0.03, 0.91), looks.STEEL_GREEN, -6, 0)
    for i in range(1, 9):
        x = a + (b - a) * i / 9
        s.tube([(x, 0, 0.93), (x, 0, 1.92)], 0.010, looks.STEEL_GREEN, 5, 6)
    s.box((min(w, w * 0.90), max(w, w * 0.90)), (-0.04, -0.01), (0.88, 1.06), looks.IRON, 0, 0.006)


def build(s):
    with s.at(moved(y=SHIFT)):
        base(s)
        lattice(s)
        ladder(s)
        platform(s)
        dishes(s)
        hut(s)
        yard(s)
