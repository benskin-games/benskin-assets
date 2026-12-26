"""A house of two floors: a shop behind a rolled shutter, and a home above it with a balcony."""

import math

from . import furniture, looks, openings, roofs, signs, things
from .solid import moved

# The walls, the floors and the balcony stand where the game expects them.
WIDE, FRONT, BACK, FLOOR, HIGH = 4.0, -3.25, 3.75, 0.20, 6.12
UPPER = 3.20
BASE = 0.80
BALCONY = (-3.60, 1.40, -4.35)
POSTS = (-3.55, 1.35)
POST_Y = -4.24
WINDOW = (1.0, 1.10)
LEVELS = (1.15, 4.15)
ROOF = roofs.Hipped(4.6, 4.1, 6.10, 7.68)
MIDDLE = 0.25


def floor(s):
    s.box((-4.15, 4.15), (-4.05, 3.85), (0.0, FLOOR), looks.FLOOR, 0, 0.022, 2)
    for x in POSTS:
        s.box((x - 0.16, x + 0.16), (POST_Y - 0.14, POST_Y + 0.16), (0.0, FLOOR + 0.10), looks.CEMENT, -5, 0.02, 2)


def shell(s, across, holes, base_holes=(), inset=0.0):
    """One side of the house: the wall over both floors and its painted foot. `inset` leaves room for the next walls."""
    s.wall((across[0] + inset, across[1] - inset), (0.10, HIGH), (0, 0.16), looks.CREAM, holes)
    out = 0.052 if inset else -0.02
    foot = (across[0] + out, across[1] - out)
    s.wall(foot, (0.12, BASE), (-0.025, 0.05), looks.OXBLOOD, base_holes, round_=0.012)


def band(s):
    out = 0.045
    x, y = (-WIDE - out, WIDE + out), (FRONT - out, BACK + out)
    for a, b in (((x[0], x[1]), (y[0], FRONT + 0.05)), ((x[0], x[1]), (BACK - 0.05, y[1]))):
        s.box(a, b, (3.05, 3.24), looks.CEMENT, 4, 0.015, 2)
    for a in ((x[0], -WIDE + 0.05), (WIDE - 0.05, x[1])):
        s.box(a, (FRONT + 0.051, BACK - 0.051), (3.05, 3.24), looks.CEMENT, 2, 0.015, 2)


def front(s):
    with s.at(moved(y=FRONT)):
        shop, door = (-3.40, -0.80, FLOOR, 2.50), (0.55, 1.45, FLOOR, 2.25)
        out = (-1.62, -0.58, UPPER + 0.03, 5.25)
        shell(
            s,
            (-WIDE, WIDE),
            [
                shop,
                door,
                out,
                openings.hole(2.90, LEVELS[0], *WINDOW),
                openings.hole(-3.0, LEVELS[1], 0.9, 1.10),
                openings.hole(2.70, LEVELS[1], *WINDOW),
            ],
            [(shop[0] - 0.004, shop[1] + 0.004, 0.0, 3.0), (door[0] - 0.004, door[1] + 0.004, 0.0, 3.0)],
        )
        s.box((shop[0], shop[1]), (0.10, 0.14), (FLOOR, 2.50), looks.DARK, 0, 0)
        with s.at(moved(y=0.05)):
            openings.roller(s, -2.10, FLOOR, 2.52, 2.30)
        signs.sign_small(s, -0.20, 1.62, 0.50, 0.24, looks.WHITE_BOARD, "A LOUER", looks.RED)
        openings.room(s, 1.0, FLOOR, 0.90, 2.05)
        openings.frame(s, 1.0, FLOOR, 0.90, 2.05, looks.GREEN_PAINT, 0.055, 0.03, foot=False)
        with s.at(moved(0.61, 0.02, FLOOR + 0.012)):
            openings.leaf(s, 0.78, 1.96, looks.GREEN_PAINT)
        openings.window(s, 2.90, LEVELS[0], *WINDOW, looks.WOOD, None, cloth=looks.PALE_CLOTH)
        things.lamp(s, 1.78, 2.20)
        things.meter(s, 3.72, 1.36, lead=0.18)
        upstairs(s, out)
        things.fallen_plaster(s, 1.98, 0.98, 0.22, 0.18, 4)
        things.fallen_plaster(s, 0.72, 5.62, 0.42, 0.24, 6)
        things.fallen_plaster(s, 3.62, 3.72, 0.24, 0.30, 9)


def upstairs(s, door):
    openings.window(
        s, -3.0, LEVELS[1], 0.9, 1.10, looks.BLUE_PAINT, looks.BLUE_PAINT, False, looks.RED_CLOTH, True, (2.95, 3.02)
    )
    openings.window(
        s, 2.70, LEVELS[1], *WINDOW, looks.BLUE_PAINT, looks.BLUE_PAINT, False, looks.WAX_PRINT, True, (3.03, 2.72)
    )
    wide, high = door[1] - door[0], door[3] - door[2]
    openings.room(s, -1.10, door[2], wide, high, 1.2, looks.INSIDE, floor=looks.FLOOR)
    openings.frame(s, -1.10, door[2], wide, high, looks.OXBLOOD, 0.055, 0.03, foot=False)
    openings.curtain(s, -1.10, door[2] + 0.05, wide - 0.12, high - 0.14, looks.PALE_CLOTH, 0.10, 8, 0.66)
    for way, angle in ((-1, 2.90), (1, 2.72)):
        with s.at(moved(-1.10 + way * (wide / 2 - 0.02), -0.045, door[2] + 0.015, turn=way * angle)):
            openings.leaf(s, -way * 0.50, high - 0.07, looks.RED_PAINT, handle=way > 0)
    things.lamp(s, 0.02, 4.95)


def balcony(s):
    x0, x1, y = BALCONY
    s.box((x0, x1), (y, FRONT + 0.02), (3.02, UPPER), looks.CEMENT, 0, 0.02, 2)
    s.box((x0 + 0.03, x1 - 0.03), (y + 0.10, y + 0.24), (2.82, 3.03), looks.CEMENT, -6, 0.012)
    for x in POSTS:
        s.box((x - 0.09, x + 0.09), (POST_Y - 0.09, POST_Y + 0.09), (FLOOR, 2.84), looks.CREAM, 2, 0.02, 2)
        s.box((x - 0.10, x + 0.10), (POST_Y - 0.10, POST_Y + 0.10), (FLOOR + 0.05, 0.80), looks.OXBLOOD, 0, 0.015, 2)
        s.box((x - 0.12, x + 0.12), (POST_Y - 0.12, POST_Y + 0.12), (2.70, 2.83), looks.CREAM, -3, 0.015, 2)
    rail(s, (x0 + 0.05, y + 0.06), (x1 - 0.05, y + 0.06))
    for x in (x0 + 0.05, x1 - 0.05):
        rail(s, (x, y + 0.06), (x, FRONT + 0.01), ends=False)
    things.washing(
        s,
        (x0 + 0.25, y + 0.30, 5.02),
        (0.95, y + 0.30, 5.00),
        [
            (0.52, 0.50, 0.62, looks.PALE_CLOTH),
            (0.68, 0.62, 0.80, looks.WAX_PRINT),
            (0.86, 0.40, 0.52, looks.RED_CLOTH),
        ],
        0.10,
    )
    for x, z in ((x0 + 0.25, 5.02), (0.95, 5.00)):
        s.tube([(x, y + 0.30, UPPER - 0.01), (x, y + 0.30, z + 0.04)], 0.014, looks.IRON, 0, 7)
    things.plant(s, -3.28, -3.98, UPPER, 0.85)
    things.plant(s, 1.10, -4.02, UPPER, 0.7)
    furniture.armchair(s, 0.30, -3.70, UPPER, 0.4)
    s.tube([(-0.35, y - 0.05, 3.08), (-0.35, y + 0.10, 3.10)], 0.022, looks.WHITE, -10, 8)


def rail(s, a, b, ends=True, high=0.90):
    """A rail of iron rods with a ring between two of them, from a to b on the ground."""
    long = math.dist(a, b)
    count = round(long / 0.125)
    with s.at(moved(a[0], a[1], UPPER, turn=math.atan2(b[1] - a[1], b[0] - a[0]))):
        for c, r in ((0.09, 0.012), (high - 0.17, 0.010), (high, 0.021)):
            s.tube([(-0.01, 0, c), (long + 0.01, 0, c)], r, looks.IRON, 0, 8)
        for i in range(0 if ends else 1, count + 1):
            x = long * i / count
            post = i % 8 == 0
            s.tube([(x, 0, -0.01), (x, 0, high)], 0.015 if post else 0.0075, looks.IRON, 0 if post else 5, 6)
        for i in range(count):
            openings.ring(s, long * (i + 0.5) / count, 0, high - 0.085, 0.045, 0.005, looks.IRON, 8)


def sides(s):
    for way in (-1, 1):
        with s.at(moved(x=way * WIDE, turn=way * math.pi / 2)):
            ends = sorted((way * FRONT, way * BACK))
            middles = (way * -1.25, way * 1.75)
            shell(
                s,
                ends,
                [openings.hole(x, z, *WINDOW) for x in middles for z in LEVELS],
                inset=0.15,
            )
            for i, x in enumerate(middles):
                for z in LEVELS:
                    above = z > 3
                    painted = looks.BLUE_PAINT if above and (i + (way > 0)) % 2 else None
                    openings.window(
                        s,
                        x,
                        z,
                        *WINDOW,
                        painted or looks.WOOD,
                        painted,
                        not above,
                        (looks.PALE_CLOTH, looks.RED_CLOTH, looks.WAX_PRINT)[(i + above + (way > 0)) % 3],
                        True,
                        (2.95, 3.05),
                    )
            things.fallen_plaster(s, way * 0.30, 1.25, 0.34, 0.42, 3 + way)
            things.fallen_plaster(s, way * 2.95, 5.45, 0.26, 0.30, 7 + way)
            things.fallen_plaster(s, way * -2.55, 3.72, 0.30, 0.22, 12 + way)
    with s.at(moved(x=WIDE, turn=math.pi / 2)):
        cooler(s, 0.25, 3.62)


def cooler(s, x, z):
    """The outer half of an air cooler on two brackets, with its fan behind a grille and its pipes."""
    for e in (x - 0.28, x + 0.28):
        s.box((e - 0.015, e + 0.015), (-0.40, 0.0), (z - 0.03, z), looks.IRON, 0, 0.003)
        s.tube([(e, -0.36, z - 0.02), (e, -0.01, z - 0.30)], 0.010, looks.IRON, 0, 6)
    s.box((x - 0.40, x + 0.40), (-0.37, -0.08), (z, z + 0.54), looks.WHITE, -4, 0.018, 2)
    with s.at(moved(x - 0.10, -0.372, z + 0.27, tilt=math.pi / 2)):
        s.turned([(0.215, -0.004), (0.215, 0.004)], looks.DARK, 0, 24)
        s.turned([(0.05, 0.0), (0.045, 0.012)], looks.WHITE, -8, 14)
    for r in (0.07, 0.11, 0.15, 0.19, 0.225):
        openings.ring(s, x - 0.10, -0.383, z + 0.27, r, 0.004, looks.WHITE, 24)
    for i in range(8):
        s.box((x + 0.20, x + 0.36), (-0.376, -0.366), (z + 0.08 + 0.05 * i, z + 0.095 + 0.05 * i), looks.DARK, 0, 0)
    s.tube(
        [
            (x + 0.40, -0.18, z + 0.12),
            (x + 0.50, -0.14, z + 0.10),
            (x + 0.52, -0.04, z + 0.35),
            (x + 0.52, 0.02, z + 0.9),
        ],
        0.020,
        looks.WHITE,
        -14,
        8,
    )


def back(s):
    with s.at(moved(y=BACK, turn=math.pi)):
        small = (0.70, 0.60)
        shell(
            s,
            (-WIDE, WIDE),
            [
                openings.hole(2.2, LEVELS[0], *WINDOW),
                openings.hole(2.2, LEVELS[1], *WINDOW),
                openings.hole(-1.6, 1.65, *small),
                openings.hole(-1.6, 4.65, *small),
            ],
        )
        for z, cloth in zip(LEVELS, (looks.RED_CLOTH, looks.PALE_CLOTH)):
            openings.window(s, 2.2, z, *WINDOW, looks.WOOD, None, z < 3, cloth, True)
            openings.window(s, -1.6, z + 0.5, *small, looks.WOOD, None, z < 3)
        drain = -2.35
        s.tube([(drain, -0.06, 0.02), (drain, -0.06, 5.75)], 0.045, looks.WHITE, -12, 10)
        for z in (0.55, 3.45):
            s.tube(
                [(drain, -0.06, z), (drain + 0.35, -0.06, z + 0.16), (drain + 0.40, 0.03, z + 0.17)],
                0.036,
                looks.WHITE,
                -12,
                9,
            )
        for z in (0.9, 2.4, 4.1, 5.5):
            s.box((drain - 0.06, drain + 0.06), (-0.112, 0.0), (z, z + 0.025), looks.IRON, 0, 0.004)
        things.fallen_plaster(s, 0.35, 1.45, 0.50, 0.40, 7)
        things.fallen_plaster(s, -3.10, 4.35, 0.30, 0.42, 11)
        things.barrel(s, -3.55, -0.39)


def roof(s):
    with s.at(moved(y=MIDDLE)):
        roofs.hipped(s, ROOF)
        x, y = ROOF.half
        roofs.soffit(
            s, x - 0.03, y - 0.03, (-WIDE + 0.02, WIDE - 0.02, FRONT - MIDDLE + 0.02, BACK - MIDDLE - 0.02), 6.045
        )
        for quarter in range(4):
            half, out = (x, y) if quarter % 2 == 0 else (y, x)
            with s.at(moved(turn=quarter * math.pi / 2)):
                roofs.fascia(s, (-half + 0.012, half - 0.012), -out + 0.014, 6.105, 0.15)
        for way in (0, math.pi):
            with s.at(moved(turn=way)):
                roofs.gutter(s, (-x + 0.02, x - 0.10), -y - 0.055, 6.075, 0.055)
        slopes = [(turn, slope) for turn, slope, _ in ROOF.sides()]
        for side, x_, along, kind in (
            (0, -1.6, 1.4, "stone"),
            (0, 1.9, 1.9, "tyre"),
            (1, 0.6, 1.2, "stone"),
            (2, 0.8, 2.2, "stone"),
            (3, -0.9, 1.7, "tyre"),
        ):
            turn, slope = slopes[side]
            with s.at(moved(turn=turn)):
                roofs.weight(s, slope, x_, along, kind)
    low = ROOF.low - 0.09
    roofs.pipe(
        s, [(4.42, -3.905, low), (4.40, -3.86, 5.86), (4.07, -3.32, 5.62), (4.07, -3.32, 0.42), (4.10, -3.42, 0.24)]
    )
    roofs.pipe(
        s, [(-4.42, 4.405, low), (-4.40, 4.36, 5.86), (-4.07, 3.83, 5.62), (-4.07, 3.83, 0.42), (-4.10, 3.93, 0.24)]
    )
    dish(s, -3.72, FRONT, 5.72)


def dish(s, x, y, z, r=0.32):
    """A dish for television on its arm."""
    s.tube([(x, y + 0.02, z - 0.18), (x, y - 0.20, z - 0.18), (x, y - 0.20, z)], 0.017, looks.IRON, 0, 8)
    with s.at(moved(x, y - 0.24, z, turn=-0.5, tilt=1.05)):
        s.turned(
            [
                (0.05, 0.0),
                (r * 0.6, 0.03),
                (r, 0.085),
                (r + 0.006, 0.092),
                (r - 0.004, 0.094),
                (r * 0.6, 0.038),
                (0.04, 0.008),
            ],
            looks.WHITE,
            -8,
            24,
        )
        s.tube([(0, -r * 0.9, 0.07), (0, -0.10, 0.34)], 0.008, looks.IRON, 0, 6)
        s.tube([(0, -0.11, 0.32), (0, -0.09, 0.38)], 0.022, looks.WHITE, -14, 10)


def build(s):
    floor(s)
    front(s)
    band(s)
    balcony(s)
    sides(s)
    back(s)
    roof(s)
