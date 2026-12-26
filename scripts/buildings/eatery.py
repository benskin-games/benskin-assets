"""The kitchen beside the road: a counter with pots, a wall of planks and a bench for the guests."""

import math

from mathutils import Vector

from . import cooking, courses, goods, looks, roofs, signs, things
from .solid import moved

LEFT, RIGHT, FRONT, BACK, FLOOR = -1.74, 1.76, -0.96, 1.45, 0.08
STRIPES = [looks.BLUE_PAINT, looks.BLUE_PAINT, looks.WHITE_PAINT]
TOP = 0.94


def walls(s):
    s.box((LEFT, RIGHT), (-0.95, 1.45), (0.0, FLOOR), looks.FLOOR, 0, 0.016, 2)
    with s.at(moved(y=BACK, turn=math.pi)):
        courses.upright(s, (-RIGHT, -LEFT), (FLOOR, 2.09), looks.WOOD, wide=0.19)
        for z in (0.40, 1.72):
            s.box((-RIGHT + 0.03, -LEFT - 0.03), (0.026, 0.075), (z, z + 0.08), looks.OLD_WOOD, 0, 0.005)
    for way, side in ((-1, LEFT), (1, RIGHT)):
        with s.at(moved(x=side, turn=way * math.pi / 2)):
            for ends, high in (((-0.33, 0.50), 1.10), ((0.50, BACK - 0.03), 2.10)):
                a, b = sorted((way * ends[0], way * ends[1]))
                courses.upright(s, (a, b), (FLOOR, high), looks.WOOD, wide=0.17)
                s.box((a + 0.01, b - 0.01), (0.026, 0.07), (high - 0.16, high - 0.08), looks.OLD_WOOD, 0, 0.005)
                s.box((a + 0.01, b - 0.01), (0.026, 0.07), (0.30, 0.38), looks.OLD_WOOD, 0, 0.005)
        for y, high in ((-1.05, 2.42), (0.50, 2.20), (1.37, 2.04)):
            x = side - way * 0.045
            s.tube(
                [(x + 0.006, y, 0.001), (x - 0.006, y, high * 0.5), (x, y, high)], 0.045, looks.OLD_WOOD, 0, 11, 0.039
            )


def counter(s):
    with s.at(moved(y=FRONT)):
        courses.upright(s, (LEFT + 0.06, RIGHT - 0.06), (FLOOR, 0.875), STRIPES, wide=0.19)
        s.box((LEFT + 0.07, RIGHT - 0.07), (0.026, 0.036), (FLOOR, 0.87), looks.OLD_WOOD, -12, 0)
        s.box((LEFT + 0.06, RIGHT - 0.06), (-0.022, -0.004), (0.80, 0.875), looks.BLUE_PAINT, 0, 0.004)
    for a, b, tone in ((-1.075, -0.862, 5), (-0.858, -0.645, -3), (-0.641, -0.43, 2)):
        s.box((LEFT - 0.05, RIGHT + 0.05), (a, b), (0.878, TOP), looks.WOOD, tone, 0.010, 2)
    cloth(s)
    cooking.pot(s, -1.16, -0.74, TOP, 0.235, 0.27)
    cooking.pot(s, -0.58, -0.74, TOP, 0.185, 0.20, cooking.SOOT, lid=False)
    cooking.dough_balls(s, 0.17, -0.77, TOP)
    cooking.pot(s, 1.02, -0.72, TOP, 0.20, 0.22)
    cooking.plates(s, 0.62, -0.62, TOP)
    cooking.flask(s, 1.46, -0.62, TOP, looks.RED)
    cooking.flask(s, 1.62, -0.76, TOP, looks.GREEN)
    for i in range(3):
        things.bowl(s, 1.36, -0.92, TOP + 0.018 * i, 0.085, (looks.YELLOW, looks.RED, looks.GREEN)[i], 0.06)
    goods.bottle(s, -1.56, -0.62, TOP, 0.032, 0.26, looks.RED, looks.WHITE)
    goods.bottle(s, -1.61, -0.80, TOP, 0.032, 0.26, looks.YELLOW, looks.RED)


def cloth(s):
    """A piece of oilcloth over a part of the counter."""
    a, b = -0.16, 0.50
    rows = []
    count = 24
    for y, z in (
        (-0.50, TOP + 0.003),
        (-1.074, TOP + 0.003),
        (-1.086, TOP - 0.004),
        (-1.088, TOP - 0.10),
        (-1.092, TOP - 0.21),
    ):
        fall = max(0.0, TOP - z)
        line = [
            (a + (b - a) * i / count, y - 0.012 * fall / 0.2 * (1 + math.sin(1.4 * i)), z) for i in range(count + 1)
        ]
        rows.append(line + [(p[0], p[1] + (0.003 if fall else 0), p[2] - (0 if fall else 0.002)) for p in line[::-1]])
    s.loft(rows, looks.RED_CLOTH)


def kitchen(s):
    s.box((-1.42, 1.44), (1.10, 1.385), (1.475, 1.50), looks.PALE_WOOD, 0, 0.004)
    for x in (-1.30, 0.0, 1.32):
        s.loft(
            [
                [(x + e, 1.385, 1.28), (x + e, 1.385, 1.475), (x + e, 1.13, 1.475), (x + e, 1.13, 1.45)]
                for e in (-0.014, 0.014)
            ],
            looks.OLD_WOOD,
        )
    goods.shelf_of_goods(s, (-1.38, 1.40), 1.25, 1.50, 0.34, 4)
    cooking.ladles(s, -0.62, 1.376, 1.36, 6)
    s.box((-1.55, 0.30), (0.90, 1.37), (0.78, 0.82), looks.WOOD, 0, 0.007)
    for x in (-1.50, 0.25):
        for y in (0.94, 1.33):
            s.box((x - 0.025, x + 0.025), (y - 0.025, y + 0.025), (FLOOR, 0.78), looks.OLD_WOOD, 0, 0.004)
    things.bowl(s, -1.26, 1.12, 0.82, 0.21, looks.RED, 0.13)
    things.bowl(s, -0.78, 1.14, 0.82, 0.19, looks.BLUE, 0.12)
    cooking.plates(s, -0.36, 1.14, 0.82, 14)
    things.bucket(s, 0.08, 1.13, 0.82, looks.GREEN)
    cooking.stove(s, 0.92, 0.98, FLOOR)
    cooking.pot(s, 0.92, 0.98, FLOOR + 0.285, 0.24, 0.28, cooking.SOOT)
    things.bucket(s, 1.42, 0.72, FLOOR, looks.BLUE, 0.17, 0.32)


def roof(s):
    slope = roofs.Slope((-2.05, 2.05), (1.73, 2.105), (-1.73, 2.655))
    roofs.sheets(s, slope)
    roofs.timber(s, slope, every=0.95)
    roofs.nails(s, slope, (0.14, slope.long * 0.5, slope.long - 0.14))
    roofs.fascia(s, (-2.02, 2.02), 1.70, 2.08, 0.09)
    for y, z in ((-1.05, 2.42), (1.37, 2.04)):
        s.tube([(-1.92, y, z), (0, y, z - 0.012), (1.94, y, z)], 0.042, looks.OLD_WOOD, -6, 10)
    for x in (-2.03, 2.03):
        roofs.beam(
            s, slope.at(x, 0.02, -0.02), slope.at(x, slope.long, -0.02), Vector((1, 0, 0)), slope.up, 0.012, 0.10
        )
    for x, along, kind in ((-1.2, 1.1, "stone"), (0.9, 2.0, "stone"), (0.2, 0.7, "tyre")):
        roofs.weight(s, slope, x, along, kind)
    with s.at(moved(y=-1.635)):
        signs.sign(s, 0.01, 2.13, 2.30, 0.44, looks.WHITE_BOARD, "REPAS", looks.RED, looks.WOOD, looks.YELLOW)
    for x in (-0.95, 0.97):
        s.tube([(x, -1.625, 2.50), (x, -1.62, 2.60)], 0.005, looks.IRON, 0, 5)
    things.bulb(s, 0.15, -0.55, 2.00, 0.36)


def menu(s):
    """What there is today, written with chalk."""
    with s.at(moved(1.42, FRONT - 0.03, 0.30, tilt=-0.03)):
        s.box((-0.21, 0.21), (-0.014, 0.0), (0.0, 0.50), looks.WOOD, 0, 0.005)
        s.box((-0.185, 0.185), (-0.017, -0.010), (0.025, 0.475), looks.RUBBER, 0, 0)
        for i, line in enumerate(("MENU", "Riz sauce", "Ndolè", "Beignets", "Haricots")):
            signs.words(s, line, 0, 0.42 - 0.087 * i, 0.055 if i == 0 else 0.042, looks.WHITE, -0.017, 0.0015, 0.32)


def build(s):
    walls(s)
    counter(s)
    kitchen(s)
    roof(s)
    menu(s)
    things.bench(s, 0.0, -1.47, 0.0, 2.45, 0.28)
