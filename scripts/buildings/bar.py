"""A bar beside the road: a deep room with its counter and its fridge, behind a terrace under sheets."""

import math

from mathutils import Vector

from . import goods, looks, openings, roofs, signs, things
from .shop_row import Lean
from .solid import moved

WIDE, FRONT, BACK, FLOOR = 3.0, -1.17, 2.83, 0.25
# The hole goes a little below the floor, or two faces lie in one plane.
OPEN = (-2.30, 1.50, FLOOR - 0.015, 2.50)
BASE = 0.85
ACROSS = Vector((1, 0, 0))
POSTS, POST_Y = (-2.90, -1.0, 1.0, 2.90), -2.71
AWNING = roofs.Slope((-3.22, 3.22), (-3.0, 2.475), (-1.15, 2.93))


class Falling(Lean):
    """The top of a side wall, a little higher than that of the shops."""

    def __call__(self, x):
        return 3.24 - (self.way * x - FRONT) * 0.066


def floor(s):
    s.box((-3.10, 3.10), (-2.87, 2.91), (0.0, FLOOR), looks.FLOOR, 0, 0.022, 2)
    s.box((-0.80, 0.80), (-3.17, -2.83), (0.0, 0.13), looks.FLOOR, 5, 0.018, 2)


def front(s):
    a, b, _, top = OPEN
    with s.at(moved(y=FRONT)):
        s.wall((-WIDE, WIDE), (0.10, 3.20), (0, 0.16), looks.RED_WALL, [OPEN])
        s.wall((-WIDE - 0.02, WIDE + 0.02), (0.12, BASE), (-0.022, 0.05), looks.CREAM, [(a, b, 0, 3)], round_=0.010)
        openings.room(s, (a + b) / 2, FLOOR, b - a, 2.25, 1.74, looks.RED_INSIDE, floor=looks.FLOOR)
        things.fallen_plaster(s, 2.62, 2.24, 0.24, 0.24, 3)
        things.fallen_plaster(s, -2.66, 2.10, 0.18, 0.28, 8)
        things.fallen_plaster(s, 1.72, 1.06, 0.13, 0.15, 5)
        signs.sign_small(s, 2.10, 1.92, 0.66, 0.42, looks.WHITE_BOARD, "BIÈRE\nFRAÎCHE", looks.BLUE)
        signs.sign_small(s, -2.62, 1.66, 0.34, 0.26, looks.YELLOW_PAINT, "CRÉDIT\nDEMAIN", looks.RED)
        things.meter(s, 2.76, 1.30, lead=0.10)
    for x, turn in ((-2.63, 0.10), (2.05, -0.08)):
        speakers(s, x, -1.45, turn)
    for i in range(3):
        things.crate(s, 2.66, -1.41, FLOOR + 0.262 * i, (looks.RED, looks.GREEN, looks.YELLOW)[i], i == 2, 0.42, 0.32)


def speakers(s, x, y, turn):
    """Two boxes one over the other, each with its cones behind a grille of rings."""
    with s.at(moved(x, y, FLOOR, turn=turn)):
        for z, w, h, r in ((0.0, 0.26, 0.74, 0.185), (0.755, 0.23, 0.54, 0.135)):
            s.box((-w, w), (-0.20, 0.20), (z + 0.012, z + h), looks.RUBBER, 8, 0.016, 2)
            for cone, q in (((0, z + h * 0.40), r), ((0, z + h * 0.83), r * 0.38)):
                with s.at(moved(cone[0], -0.203, cone[1], tilt=math.pi / 2)):
                    s.turned(
                        [(q * 1.10, -0.004), (q * 1.10, 0.012), (q * 0.98, 0.016), (q * 0.96, 0.004)],
                        looks.TIN,
                        -20,
                        24,
                    )
                    s.turned(
                        [
                            (q * 0.95, -0.002),
                            (q * 0.95, 0.007),
                            (q * 0.42, 0.0035),
                            (q * 0.30, 0.016),
                            (q * 0.05, 0.022),
                        ],
                        looks.RUBBER,
                        22,
                        24,
                    )
            for a in (-w + 0.03, w - 0.03):
                for c in (z + 0.04, z + h - 0.03):
                    s.box((a - 0.028, a + 0.028), (-0.206, -0.17), (c - 0.028, c + 0.028), looks.IRON, 6, 0.005)
        s.tube(
            [(0.12, 0.19, 0.95), (0.16, 0.24, 0.7), (0.20, 0.25, 0.2), (0.42, 0.26, 0.012)], 0.007, looks.RUBBER, 0, 6
        )


def beer(s, x, y, z, number):
    goods.bottle(
        s,
        x,
        y,
        z,
        0.032,
        0.28,
        (looks.BEER, looks.BEER_GREEN, looks.BEER)[number % 3],
        (looks.YELLOW, looks.WHITE, looks.RED)[number % 3],
        10,
    )


def inside(s):
    # The counter, of boards painted blue.
    a, b, y0, y1 = -2.24, 0.06, -0.62, -0.22
    s.box((a, b), (y0, y1), (FLOOR, 1.18), looks.BLUE_PAINT, 0, 0.008)
    count = 5
    step = (b - a) / count
    for i in range(count):
        c, d = a + step * i + 0.035, a + step * (i + 1) - 0.035
        for e, f in (
            ((c, d), (FLOOR + 0.10, FLOOR + 0.16)),
            ((c, d), (1.04, 1.10)),
            ((c, c + 0.06), (FLOOR + 0.16, 1.04)),
            ((d - 0.06, d), (FLOOR + 0.16, 1.04)),
        ):
            s.box(e, (y0 - 0.016, y0 + 0.004), f, looks.BLUE_PAINT, 6, 0.005)
    s.box((a - 0.04, b + 0.12), (y0 - 0.09, y1 + 0.08), (1.18, 1.235), looks.WOOD, 4, 0.014, 2)
    for i, (x, y) in enumerate(((-1.92, -0.52), (-1.83, -0.44), (-0.92, -0.55), (-0.22, -0.46))):
        beer(s, x, y, 1.235, i)
    for x, y in ((-1.70, -0.55), (-0.80, -0.50), (-0.10, -0.57), (-0.71, -0.56)):
        glass(s, x, y, 1.235)
    radio(s, -1.32, -0.36, 1.235)
    # Shelves full of bottles.
    for level, z in enumerate((1.28, 1.70)):
        s.box((-2.22, 0.32), (0.40, 0.69), (z - 0.028, z), looks.WOOD, 0, 0.005)
        for x in (-2.05, -0.95, 0.18):
            s.box((x - 0.012, x + 0.012), (0.44, 0.695), (z - 0.14, z - 0.028), looks.IRON, 0, 0.003)
        x, number = -2.14, level
        while x < 0.26:
            if s.random.random() < 0.88:
                beer(s, x, 0.55 + s.random.uniform(-0.02, 0.02), z, number // 5 + level)
            x, number = x + 0.083, number + 1
    for x in (-1.9, -1.35, -0.75):
        things.crate(s, x, 0.45, FLOOR, looks.RED if x < -1 else looks.YELLOW, True)
        things.crate(s, x, 0.45, FLOOR + 0.262, looks.GREEN if x < -1.5 else looks.RED, True)
    fridge(s, 0.99, 0.23)


def glass(s, x, y, z):
    with s.at(moved(x, y, z)):
        s.turned([(0.026, 0), (0.028, 0.004), (0.036, 0.11), (0.033, 0.11), (0.026, 0.02)], looks.WHITE_IRON, 6, 14)


def radio(s, x, y, z):
    s.box((x - 0.17, x + 0.17), (y - 0.05, y + 0.05), (z, z + 0.19), looks.TIN, -14, 0.014, 2)
    for e in (x - 0.10, x + 0.10):
        with s.at(moved(e, y - 0.051, z + 0.085, tilt=math.pi / 2)):
            s.turned([(0.055, 0), (0.055, 0.004), (0.02, 0.002)], looks.RUBBER, 10, 18)
    s.box((x - 0.035, x + 0.035), (y - 0.055, y - 0.045), (z + 0.13, z + 0.165), looks.DARK, 0, 0)
    s.tube([(x + 0.14, y + 0.03, z + 0.18), (x + 0.24, y + 0.05, z + 0.55)], 0.003, looks.TIN, 0, 5)


def fridge(s, x, y, w=0.72, deep=0.66, h=1.80, rows=2):
    """A tall fridge for drinks, lit from inside, with a glass door that shows its shelves."""
    a, b, c, d, z = x - w / 2, x + w / 2, y - deep / 2, y + deep / 2, FLOOR + 0.02
    for e, f, g in (
        ((a, a + 0.05), (c, d), (z, z + h)),
        ((b - 0.05, b), (c, d), (z, z + h)),
        ((a + 0.05, b - 0.05), (d - 0.05, d), (z, z + h)),
        ((a + 0.05, b - 0.05), (c, d - 0.05), (z, z + 0.26)),
        ((a + 0.05, b - 0.05), (c, d - 0.05), (z + h - 0.24, z + h)),
    ):
        s.box(e, f, g, looks.RED_PAINT, 0, 0.012)
    s.box((a + 0.052, b - 0.052), (d - 0.062, d - 0.052), (z + 0.26, z + h - 0.24), looks.WHITE, 14, 0)
    for i in range(5):
        s.box(
            (a + 0.10, b - 0.10),
            (c - 0.004, c + 0.004),
            (z + 0.06 + 0.035 * i, z + 0.075 + 0.035 * i),
            looks.DARK,
            0,
            0,
        )
    for level in range(4):
        up = z + 0.27 + 0.325 * level
        s.box((a + 0.055, b - 0.055), (c + 0.06, d - 0.07), (up, up + 0.012), looks.WHITE_IRON, 0, 0)
        for i in range(7):
            for row in range(rows):
                beer(s, a + 0.105 + 0.085 * i, c + 0.14 + 0.13 * row, up + 0.012, level + (i > 3))
    low, high = z + 0.27, z + h - 0.25
    for e, g in (
        ((a + 0.02, a + 0.07), (low, high)),
        ((b - 0.07, b - 0.02), (low, high)),
        ((a + 0.07, b - 0.07), (low, low + 0.05)),
        ((a + 0.07, b - 0.07), (high - 0.05, high)),
    ):
        s.box(e, (c - 0.035, c - 0.002), g, looks.TIN, -10, 0.006)
    s.tube(
        [
            (a + 0.045, c - 0.035, z + 0.80),
            (a + 0.045, c - 0.075, z + 0.83),
            (a + 0.045, c - 0.075, z + 1.09),
            (a + 0.045, c - 0.035, z + 1.12),
        ],
        0.010,
        looks.RUBBER,
        0,
        7,
    )
    signs.words(s, "FRAIS", x, z + h - 0.12, 0.11, looks.WHITE, c - 0.001, 0.004, 0.5)


def sides(s):
    for way in (-1, 1):
        with s.at(moved(x=way * WIDE, turn=way * math.pi / 2)):
            ends = sorted((way * FRONT, way * BACK))
            spot = way * 1.65
            s.wall(
                (ends[0] + 0.15, ends[1] - 0.15),
                (0.10, 2.9),
                (0, 0.16),
                looks.RED_WALL,
                [openings.hole(spot, 1.35, 0.80, 0.80)],
                Falling(way),
            )
            s.wall((ends[0] + 0.052, ends[1] - 0.052), (0.12, BASE), (-0.022, 0.05), looks.CREAM, round_=0.010)
            openings.window(s, spot, 1.35, 0.80, 0.80, looks.WOOD, None, cloth=looks.PALE_CLOTH, roofed=True)
            things.fallen_plaster(s, way * 0.15, 1.95, 0.44, 0.34, 4 + way)
            things.fallen_plaster(s, way * 2.42, 1.05, 0.24, 0.28, 9 + way)
    with s.at(moved(x=WIDE, turn=math.pi / 2)):
        signs.words(s, "BAR", 0.15, 1.28, 0.42, looks.YELLOW, 0.0, 0.003)


def back(s):
    with s.at(moved(y=BACK, turn=math.pi)):
        door = (-1.95, -1.05, FLOOR - 0.015, 2.27)
        s.wall((-WIDE, WIDE), (0.10, 2.98), (0, 0.16), looks.RED_WALL, [door, openings.hole(1.4, 1.50, 0.70, 0.60)])
        s.wall(
            (-WIDE - 0.02, WIDE + 0.02),
            (0.12, BASE),
            (-0.022, 0.05),
            looks.CREAM,
            [(door[0] - 0.004, door[1] + 0.004, 0, 3)],
            round_=0.010,
        )
        openings.room(s, -1.5, FLOOR, 0.9, 2.02)
        openings.frame(s, -1.5, FLOOR, 0.9, 2.02, looks.BLUE_PAINT, 0.055, 0.03, foot=False)
        with s.at(moved(-1.89, 0.02, FLOOR + 0.012)):
            openings.leaf(s, 0.78, 1.93, looks.BLUE_PAINT)
        openings.window(s, 1.4, 1.50, 0.70, 0.60, looks.WOOD, None)
        things.fallen_plaster(s, 0.25, 1.75, 0.46, 0.36, 7)


def awning(s):
    roofs.sheets(s, AWNING, courses=1)
    roofs.timber(s, AWNING, every=1.0, purlins=2)
    roofs.nails(s, AWNING, (0.13, AWNING.long - 0.16))
    for x in POSTS:
        s.box(
            (x - 0.05, x + 0.05), (POST_Y - 0.05, POST_Y + 0.05), (FLOOR - 0.01, 2.40), looks.YELLOW_PAINT, 0, 0.012, 2
        )
        s.box(
            (x - 0.085, x + 0.085),
            (POST_Y - 0.085, POST_Y + 0.085),
            (FLOOR - 0.01, FLOOR + 0.12),
            looks.CEMENT,
            0,
            0.018,
            2,
        )
    s.box((-3.10, 3.10), (POST_Y - 0.04, POST_Y + 0.04), (2.385, 2.47), looks.OLD_WOOD, 0, 0.008)
    pennants(s)
    things.bulb(s, -1.1, -1.76, 2.20, 0.46)
    things.bulb(s, 1.9, -2.36, 2.08, 0.44)


def pennants(s):
    """A string with small flags, from post to post."""
    flags = (looks.GREEN, looks.RED, looks.YELLOW)
    y, number = POST_Y - 0.075, 0
    for a, b in zip(POSTS, POSTS[1:]):

        def at(t, a=a, b=b):
            return a + (b - a) * t, 2.40 - 0.13 * 4 * t * (1 - t)

        s.tube([(at(i / 10)[0], y, at(i / 10)[1]) for i in range(11)], 0.003, looks.WHITE, -10, 4)
        for i in range(6):
            (x0, z0), (x1, z1) = at((i + 0.18) / 6), at((i + 0.82) / 6)
            swing = s.random.uniform(-0.03, 0.03)
            tip = ((x0 + x1) / 2 + swing, (z0 + z1) / 2 - 0.20)
            s.loft(
                [
                    [
                        (x0, y + e, z0),
                        (x1, y + e, z1),
                        (tip[0] + 0.004, y + e + swing, tip[1]),
                        (tip[0] - 0.004, y + e + swing, tip[1]),
                    ]
                    for e in (-0.0015, 0.0015)
                ],
                flags[number % 3],
            )
            number += 1


def roof(s):
    slope = roofs.Slope((-3.24, 3.24), (3.16, 3.055), (-1.25, 3.33))
    roofs.sheets(s, slope)
    roofs.timber(s, slope, every=1.05)
    roofs.nails(s, slope, (0.14, slope.long * 0.5, slope.long - 0.16))
    roofs.fascia(s, (-3.20, 3.20), 3.12, 3.02, 0.12)
    for x in (-3.21, 3.21):
        roofs.beam(s, slope.at(x, 0.02, -0.02), slope.at(x, slope.long, -0.02), ACROSS, slope.up, 0.012, 0.14)
        roofs.beam(
            s,
            AWNING.at(x * 0.995, 0.02, -0.02),
            AWNING.at(x * 0.995, AWNING.long, -0.02),
            ACROSS,
            AWNING.up,
            0.012,
            0.09,
        )
    for x, along, kind in ((-2.0, 1.3, "stone"), (0.7, 2.6, "tyre"), (2.2, 1.0, "stone"), (-0.6, 3.3, "stone")):
        roofs.weight(s, slope, x, along, kind)
    with s.at(moved(y=-1.29)):
        signs.sign(s, 0, 2.98, 3.20, 0.90, looks.YELLOW_PAINT, "BAR", looks.RED, looks.GREEN_PAINT, looks.RUBBER)
    for x in (-1.40, 1.40):
        s.box((x - 0.022, x + 0.022), (-1.286, -1.245), (2.92, 3.84), looks.OLD_WOOD, 0, 0.005)
        s.tube([(x, -1.25, 3.72), (x, -0.62, 3.31)], 0.012, looks.IRON, 0, 6)


def build(s):
    floor(s)
    front(s)
    inside(s)
    sides(s)
    back(s)
    awning(s)
    roof(s)
