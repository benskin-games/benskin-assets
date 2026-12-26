"""A house of fired bricks under a high roof with four slopes. Its veranda is wide, and a wall closes its yard."""

import math

from . import courses, furniture, looks, openings, roofs, things, walls
from .solid import moved

WIDE, FRONT, BACK, FLOOR, HIGH = 4.19, -1.48, 3.91, 0.50, 3.26
MIDDLE = 0.12
EAVES = (4.85, 4.45, 3.06)
POSTS, POST_Y = (-4.0, -1.35, 1.35, 4.0), -3.485
BRICK = {"high": 0.186, "long": 0.40}


def floor(s):
    s.box((-4.45, 4.45), (-3.93, 4.17), (0.0, FLOOR), looks.FLOOR, 0, 0.025, 2)
    s.box((-1.10, 1.10), (-4.56, -3.88), (0.0, 0.17), looks.FLOOR, 5, 0.018, 2)
    s.box((-1.10, 1.10), (-4.24, -3.88), (0.16, 0.335), looks.FLOOR, -4, 0.018, 2)


def bricked(s, across, holes, inset=0.0):
    lintels = [(a - 0.14, b + 0.14, d, d + 0.12) for a, b, _, d in holes]
    s.wall(
        (across[0] + inset, across[1] - inset), (FLOOR - 0.1, HIGH), (0, 0.16), looks.GREY_BLOCK, holes, round_=0.008
    )
    courses.bricks(s, across, (FLOOR + 0.02, HIGH), looks.FIRED_BRICK, holes + lintels, **BRICK)
    for a, b, c, d in lintels:
        s.box((a, b), (-0.034, 0.02), (c, d), looks.CEMENT, 4, 0.010, 2)


def front(s):
    with s.at(moved(y=FRONT)):
        door = (-0.65, 0.65, FLOOR - 0.02, 2.72)
        window = (1.10, 1.30)
        bricked(s, (-WIDE, WIDE), [door, *(openings.hole(x, 1.30, *window) for x in (-2.70, 2.70))])
        openings.room(s, 0, FLOOR, 1.30, 2.22, 0.9, looks.INSIDE, floor=looks.FLOOR)
        openings.frame(s, 0, FLOOR, 1.30, 2.22, looks.GREEN_PAINT, 0.07, 0.04, foot=False)
        for way, angle in ((-1, 0.0), (1, 1.15)):
            with s.at(moved(way * 0.575, 0.01, FLOOR + 0.012, turn=way * angle)):
                openings.leaf(s, -way * 0.57, 2.12, looks.GREEN_PAINT, handle=way > 0)
        openings.curtain(s, 0.29, FLOOR + 0.05, 0.54, 2.06, looks.PALE_CLOTH, 0.13, 5, 0.9)
        for x, open_ in ((-2.70, (2.95, 2.75)), (2.70, (3.03, 2.98))):
            openings.window(
                s, x, 1.30, *window, looks.WHITE_PAINT, looks.GREEN_PAINT, True, looks.RED_CLOTH, False, open_
            )
        things.lamp(s, 0.98, 2.30)
        things.meter(s, -3.86, 1.50, lead=0.14)


def sides(s):
    for way in (-1, 1):
        with s.at(moved(x=way * WIDE, turn=way * math.pi / 2)):
            ends = sorted((way * FRONT, way * BACK))
            spots = [(way * y, 1.33, 0.95, 1.25) for y in (0.115, 2.515)]
            bricked(s, ends, [openings.hole(*spot) for spot in spots], 0.15)
            for i, spot in enumerate(spots):
                openings.window(
                    s,
                    *spot,
                    looks.WHITE_PAINT,
                    looks.GREEN_PAINT,
                    i == 0,
                    looks.PALE_CLOTH,
                    False,
                    (3.0, 2.9 - 0.2 * i),
                )


def back(s):
    with s.at(moved(y=BACK, turn=math.pi)):
        door, spots = (-0.45, 0.45, FLOOR - 0.02, 2.58), [(x, 1.45, 0.90, 1.0) for x in (-2.6, 2.6)]
        bricked(s, (-WIDE, WIDE), [door, *(openings.hole(*spot) for spot in spots)])
        openings.room(s, 0, FLOOR, 0.90, 2.08)
        openings.frame(s, 0, FLOOR, 0.90, 2.08, looks.GREEN_PAINT, 0.055, 0.03, foot=False)
        with s.at(moved(-0.39, 0.02, FLOOR + 0.012)):
            openings.leaf(s, 0.78, 2.0, looks.GREEN_PAINT)
        for spot in spots:
            openings.window(s, *spot, looks.WHITE_PAINT, None)


def post(s, x, y):
    s.box((x - 0.20, x + 0.20), (y - 0.20, y + 0.20), (FLOOR - 0.01, 1.36), looks.CREAM, 0, 0.018, 2)
    s.box((x - 0.262, x + 0.262), (y - 0.262, y + 0.262), (1.36, 1.49), looks.CEMENT, 5, 0.018, 2)
    s.loft(
        [
            [(x - r, y - r, z), (x + r, y - r, z), (x + r, y + r, z), (x - r, y + r, z)]
            for r, z in ((0.185, 1.48), (0.150, 3.02))
        ],
        looks.CREAM,
        2,
    )
    for r, z in ((0.19, 2.94), (0.262, 3.02)):
        s.box((x - r, x + r), (y - r, y + r), (z, z + 0.085), looks.CREAM, -4, 0.014, 2)


def veranda(s, look):
    for x in POSTS:
        post(s, x, POST_Y)
    low = [((-3.80, -1.55), (-3.60, -3.37)), ((1.55, 3.80), (-3.60, -3.37))]
    low += [((x - 0.115, x + 0.115), (-3.28, FRONT - 0.005)) for x in (-4.0, 4.0)]
    for x, y in low:
        s.box(x, y, (FLOOR - 0.01, 1.30), look, 0, 0.012)
        across = x[1] - x[0] > y[1] - y[0]
        a, b = (0.0, 0.045) if across else (0.045, 0.0)
        s.box((x[0] - a, x[1] + a), (y[0] - b, y[1] + b), (1.30, 1.375), looks.CEMENT, 4, 0.016, 2)
    s.box((-4.10, 4.10), (POST_Y - 0.11, POST_Y + 0.11), (3.10, 3.26), looks.OLD_WOOD, 0, 0.010)
    furniture.armchair(s, 2.55, -2.45, FLOOR, 0.15)
    furniture.armchair(s, 3.30, -2.30, FLOOR, -0.35)
    things.plant(s, -1.75, -2.98, FLOOR, 1.0)
    things.plant(s, 1.80, -3.02, FLOOR, 0.9)
    things.plant(s, -3.62, -2.98, FLOOR, 1.15)
    things.sandals(s, 0.88, -1.80, FLOOR, 0.3, looks.BLUE)
    things.bulb(s, -2.0, -2.5, 2.72, 0.44)


def roof(s, look, high):
    shape = roofs.Hipped(*EAVES, high)
    with s.at(moved(y=MIDDLE)):
        roofs.hipped(s, shape, 0.88, 0.147, 0.018, 4, 2.9, look)
        x, y = shape.half
        inner = (-WIDE + 0.02, WIDE - 0.02, FRONT - MIDDLE + 0.02, BACK - MIDDLE - 0.02)
        roofs.soffit(s, x - 0.03, y - 0.03, inner, 3.16, 0.30)
        for quarter in range(4):
            half, out = (x, y) if quarter % 2 == 0 else (y, x)
            with s.at(moved(turn=quarter * math.pi / 2)):
                roofs.fascia(s, (-half + 0.012, half - 0.012), -out + 0.014, 3.065, 0.15)
        slopes = list(shape.sides())
        for side, x_, along, kind in (
            (0, 1.3, 1.2, "stone"),
            (1, -0.8, 2.0, "stone"),
            (2, 0.4, 1.5, "tyre"),
            (3, 0.9, 1.1, "stone"),
        ):
            turn, slope, _ = slopes[side]
            with s.at(moved(turn=turn)):
                roofs.weight(s, slope, x_, along, kind)


def house(low, sheets, high):
    def shapes(s):
        floor(s)
        front(s)
        sides(s)
        back(s)
        veranda(s, low)
        roof(s, sheets, high)

    return shapes


def build(s):
    walls.around(s, house(looks.RUST_WALL, looks.ZINC, 6.04), 1.1, number="5")


def second(s):
    walls.around(
        s,
        house(looks.CREAM, looks.RED_SHEET, 5.74),
        1.1,
        walls.barbed,
        look=looks.STEEL_BLUE,
        pillars=looks.GREY_WALL,
        foot=looks.OXBLOOD,
        number="38",
    )
