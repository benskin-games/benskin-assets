"""The shop of a quarter: an open room with a counter, and shelves full of goods behind it."""

import math

from mathutils import Vector

from . import goods, looks, openings, roofs, signs, things
from .solid import moved

WIDE, FRONT, BACK, FLOOR = 2.60, -1.40, 2.50, 0.25
OPEN, DOOR = (-1.94, 1.01, FLOOR, 2.42), (1.40, 2.22, FLOOR, 2.27)
BAND, DEEP = 0.85, 1.65
ACROSS = Vector((1, 0, 0))


class Lean:
    """The top of a side wall, below a roof that falls towards the back."""

    bends = ()

    def __init__(self, way):
        self.way = way

    def __call__(self, x):
        return 3.175 - (self.way * x - FRONT) * 0.066


def floor(s):
    s.box((-2.69, 2.71), (-2.55, 2.58), (0.0, FLOOR), looks.FLOOR, 0, 0.02, 2)
    s.box((-0.79, 0.81), (-2.85, -2.53), (0.0, 0.13), looks.FLOOR, 5, 0.016, 2)


def front(s):
    a, b, z, _ = OPEN
    with s.at(moved(y=FRONT)):
        s.wall((-WIDE, WIDE), (0.10, 3.10), (0, 0.16), looks.YELLOW_WALL, [OPEN, DOOR])
        cuts = [(a - 0.001, b + 0.001, 0, 3), (DOOR[0] - 0.001, DOOR[1] + 0.001, 0, 3)]
        s.wall((-WIDE - 0.02, WIDE + 0.02), (0.12, BAND), (-0.02, 0.05), looks.OXBLOOD, cuts, round_=0.009)
        openings.room(s, (a + b) / 2, z, b - a, OPEN[3] - z, DEEP - 0.16, looks.INSIDE, floor=looks.FLOOR)
        s.box((a, b), (-0.012, 0.18), (z - 0.02, z + 0.012), looks.CEMENT, -4, 0.005)
        x, w = (DOOR[0] + DOOR[1]) / 2, DOOR[1] - DOOR[0]
        openings.room(s, x, z, w, DOOR[3] - z)
        openings.frame(s, x, z, w, DOOR[3] - z, looks.WOOD, 0.05, 0.03, foot=False)
        with s.at(moved(DOOR[0] + 0.055, 0.02, z + 0.012)):
            openings.leaf(s, w - 0.11, DOOR[3] - z - 0.07, looks.BLUE_PAINT)
        things.fallen_plaster(s, -2.27, 1.52, 0.22, 0.27, 3)
        things.fallen_plaster(s, 2.42, 2.62, 0.13, 0.20, 8)
        things.fallen_plaster(s, 1.20, 0.98, 0.13, 0.13, 5)
        signs.sign_small(s, 1.205, 1.60, 0.27, 0.42, looks.WHITE_BOARD, "PAIN\nCHAUD", looks.RED)
        things.meter(s, -2.27, 1.88, 0.02)
        inside(s)


def inside(s):
    a, b, z, high = OPEN
    counter(s, z)
    for i, (up, room) in enumerate(((0.42, 0.30), (0.77, 0.38), (1.20, 0.40), (1.64, 0.32))):
        s.box((a + 0.01, b - 0.01), (DEEP - 0.30, DEEP - 0.01), (z + up - 0.028, z + up), looks.WOOD, 4 - 3 * i, 0.004)
        s.box(
            (a + 0.01, b - 0.01),
            (DEEP - 0.312, DEEP - 0.298),
            (z + up - 0.036, z + up + 0.012),
            looks.PALE_WOOD,
            0,
            0.003,
        )
        # The counter hides the left of the lowest shelf.
        goods.shelf_of_goods(s, (a + 0.05 if i else 0.30, b - 0.05), DEEP - 0.17, z + up, room, i)
    for x in (a + 0.022, (a + b) / 2, b - 0.022):
        s.box((x - 0.018, x + 0.018), (DEEP - 0.292, DEEP - 0.262), (z, high - 0.08), looks.WOOD, -8, 0.004)
    s.tube([(a + 0.02, 0.10, high - 0.13), (b - 0.02, 0.10, high - 0.13)], 0.008, looks.IRON, 0, 6)
    for i, x in enumerate((-1.78, -1.69, -1.60, -1.51, 0.52, 0.61, 0.70, 0.79, 0.88)):
        goods.sachets(s, x, 0.10, high - 0.135, 5 + (i * 3) % 4, goods.PRINTS[i % 6])
    things.bulb(s, -0.42, 0.62, high - 0.52, 0.50)
    things.crate(s, 0.72, 1.12, z, looks.RED, bottles=True)
    things.crate(s, 0.72, 1.12, z + 0.262, looks.YELLOW, bottles=True)


def counter(s, z):
    """Boards in a frame, with a wide top, and what stands on it."""
    a, b, front_, back = -1.92, 0.36, 0.12, 0.55
    s.box((a, b), (front_ + 0.03, back), (z, z + 0.87), looks.BLUE_PAINT, -14, 0.004)
    count = 5
    step = (b - a) / count
    for i in range(count + 1):
        x = min(max(a + step * i, a + 0.036), b - 0.036)
        s.box((x - 0.035, x + 0.035), (front_, front_ + 0.04), (z + 0.09, z + 0.80), looks.BLUE_PAINT, 0, 0.005)
    for low, high in ((0.0, 0.09), (0.80, 0.872)):
        s.box((a, b), (front_ - 0.004, front_ + 0.04), (z + low, z + high), looks.BLUE_PAINT, 3, 0.005)
    s.box((a - 0.012, b + 0.05), (front_ - 0.07, back + 0.06), (z + 0.872, z + 0.925), looks.WOOD, 6, 0.012, 2)
    top = z + 0.925
    for i, (look, lid) in enumerate(((looks.RED, looks.BLUE), (looks.YELLOW, looks.RED), (looks.WHITE, looks.GREEN))):
        goods.jar(s, -1.70 + 0.27 * i, 0.30, top, look, 0.105, 0.27, lid)
    goods.scale(s, -0.62, 0.33, top)
    for i in range(5):
        with s.at(moved(-0.27 + 0.085 * i, 0.32, top + 0.035, turn=0.1 * (i % 3) - 0.1, tilt=math.pi / 2)):
            loaf = [
                (0.012, -0.19),
                (0.030, -0.165),
                (0.038, -0.09),
                (0.040, 0.0),
                (0.038, 0.09),
                (0.030, 0.165),
                (0.012, 0.19),
            ]
            s.turned(loaf, looks.CLAY if i % 2 else looks.ORANGE, 14, 12)


def sides(s):
    for way in (-1, 1):
        with s.at(moved(x=way * WIDE, turn=way * math.pi / 2)):
            ends = sorted((way * FRONT, way * BACK))
            x = way * 1.25
            hole = openings.hole(x, 1.55, 0.80, 0.70)
            s.wall((ends[0] + 0.15, ends[1] - 0.15), (0.10, 2.90), (0, 0.16), looks.YELLOW_WALL, [hole], Lean(way))
            s.wall((ends[0] + 0.045, ends[1] - 0.045), (0.12, BAND), (-0.02, 0.05), looks.OXBLOOD, round_=0.009)
            leaves = looks.BLUE_PAINT if way < 0 else None
            openings.window(s, x, 1.55, 0.80, 0.70, looks.WOOD, leaves, cloth=looks.PALE_CLOTH, roofed=True)
            things.fallen_plaster(s, way * -0.35, 1.95, 0.40, 0.32, 5 + way)
            things.fallen_plaster(s, way * 0.45, 0.62, 0.26, 0.16, 9 + way)


def back(s):
    with s.at(moved(y=BACK, turn=math.pi)):
        holes = [openings.hole(-1.35, 1.55, 0.80, 0.70)]
        s.wall((-WIDE, WIDE), (0.10, 2.90), (0, 0.16), looks.YELLOW_WALL, holes)
        s.wall((-WIDE - 0.02, WIDE + 0.02), (0.12, BAND), (-0.02, 0.05), looks.OXBLOOD, round_=0.009)
        openings.window(s, -1.35, 1.55, 0.80, 0.70, looks.WOOD, None, cloth=looks.RED_CLOTH)
        things.fallen_plaster(s, 0.55, 1.62, 0.46, 0.36, 3)
        openings.vent(s, 1.55, 2.38)


def awning(s):
    slope = roofs.Slope((-2.79, 2.79), (-2.74, 2.44), (-1.41, 2.88))
    roofs.sheets(s, slope, courses=1, wide=0.80)
    roofs.timber(s, slope, every=0.9, purlins=2)
    roofs.nails(s, slope, (0.13, slope.long - 0.14))
    roofs.fascia(s, (-2.75, 2.75), -2.71, 2.42, 0.11)
    for x in (-2.44, 2.46):
        s.tube(
            [(x + 0.01, -2.455, FLOOR - 0.01), (x - 0.01, -2.455, 1.35), (x, -2.455, 2.47)],
            0.046,
            looks.OLD_WOOD,
            0,
            12,
            0.040,
        )
        s.box((x - 0.085, x + 0.085), (-2.54, -2.37), (FLOOR - 0.01, FLOOR + 0.12), looks.CEMENT, 0, 0.02, 2)
    s.tube([(-2.70, -2.455, 2.455), (0, -2.455, 2.435), (2.70, -2.455, 2.455)], 0.040, looks.OLD_WOOD, -6, 10)


def roof(s):
    slope = roofs.Slope((-2.83, 2.83), (2.80, 2.965), (-1.47, 3.247))
    roofs.sheets(s, slope)
    roofs.timber(s, slope, every=1.0)
    roofs.nails(s, slope, (0.14, slope.long * 0.5, slope.long - 0.16))
    roofs.fascia(s, (-2.79, 2.79), 2.76, 2.93, 0.11)
    for x in (-2.80, 2.80):
        roofs.beam(s, slope.at(x, 0.02, -0.02), slope.at(x, slope.long, -0.02), ACROSS, slope.up, 0.012, 0.13)
    for x, along, kind in ((-1.6, 1.8, "stone"), (1.3, 2.5, "tyre"), (2.2, 0.8, "stone"), (-0.5, 3.1, "stone")):
        roofs.weight(s, slope, x, along, kind)


def board(s):
    with s.at(moved(y=-1.50)):
        signs.sign(
            s, -0.04, 2.90, 4.30, 0.77, looks.RED_PAINT, "BOUTIQUE", looks.WHITE, looks.YELLOW_PAINT, looks.RUBBER
        )
    for x in (-1.95, -0.65, 0.65, 1.90):
        s.box((x - 0.02, x + 0.02), (-1.497, -1.46), (2.82, 3.66), looks.OLD_WOOD, 0, 0.004)


def build(s):
    floor(s)
    front(s)
    sides(s)
    back(s)
    awning(s)
    roof(s)
    board(s)
    goods.box_of_fruit(s, 1.72, -2.02, FLOOR, looks.ORANGE, turn=0.12)
    things.crate(s, -2.22, -1.70, FLOOR, looks.RED, bottles=True)
    things.crate(s, -2.22, -1.70, FLOOR + 0.262, looks.BLUE)
    things.broom(s, 2.42, -1.56, FLOOR)
    goods.sack(s, 1.20, -1.78, FLOOR, turn=0.15, text="RIZ")
    things.sandals(s, 0.42, -1.75, FLOOR, 0.3, looks.BLUE)
