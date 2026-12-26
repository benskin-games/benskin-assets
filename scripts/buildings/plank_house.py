"""A house of painted boards on a cement floor, with a narrow roof over its front."""

import math

from mathutils import Vector

from . import courses, furniture, looks, openings, roofs, things
from .solid import moved

# The wall, the roof and the floor stand where the game expects them.
MIDDLE, WIDE, FRONT, BACK, FLOOR = -0.06, 3.49, -1.88, 3.11, 0.34
RIDGE, HEAD = 0.635, 3.0
ACROSS = Vector((1, 0, 0))
SIDE_WINDOW = (1.015, 1.20, 0.96, 1.10)


class Edition:
    """What differs between the two houses."""

    def __init__(self, top, eave, door, window, posts, wood):
        self.top, self.eave, self.door, self.window = top, eave, door, window
        self.posts, self.wood = posts, wood
        self.eaves = ((-2.00, 3.01), (3.60, eave))


def floor(s):
    s.box((-3.62, 3.62), (-3.22, 3.23), (0.0, FLOOR), looks.FLOOR, 0, 0.025, 2)


def boarded(s, across, holes, top=None):
    s.wall(across, (FLOOR - 0.04, HEAD), (0.004, 0.09), looks.OLD_WOOD, holes, top, round_=0.004)
    courses.boards(s, across, (FLOOR + 0.02, HEAD), looks.WHITE_BOARD, holes, top)


def shutters(s, x, z, w, h, look, open_):
    """A window without glass: two leaves of planks, dark behind them."""
    openings.room(s, x, z, w, h, thick=0.09)
    openings.frame(s, x, z, w, h, looks.OLD_WOOD, 0.05, 0.05, 0.09)
    s.box((x - w / 2 - 0.07, x + w / 2 + 0.07), (-0.115, 0.02), (z - 0.045, z - 0.006), looks.OLD_WOOD, 4, 0.006)
    for way, angle in zip((-1, 1), open_):
        with s.at(moved(x + way * (w / 2 - 0.045), -0.058, z + 0.055, turn=way * angle)):
            courses.plank_leaf(s, -way * (w / 2 - 0.05), h - 0.11, look, (0.2, 0.8), 0.15)


def front(s, it):
    door = (it.door - 0.53, it.door + 0.53, FLOOR, 2.47)
    with s.at(moved(y=FRONT)):
        windows = [(-2.35, 1.17, 1.0, 1.16), (it.window, 1.17, 1.0, 1.16)]
        boarded(s, (-WIDE, WIDE), [door, *(openings.hole(*w) for w in windows)])
        shutters(s, *windows[0], it.wood, (0.0, 0.0))
        shutters(s, *windows[1], it.wood, (0.0, 0.62))
        openings.room(s, it.door, FLOOR, 1.06, 2.13, thick=0.09, floor=looks.FLOOR)
        openings.frame(s, it.door, FLOOR, 1.06, 2.13, looks.OLD_WOOD, 0.07, 0.05, 0.09, foot=False)
        with s.at(moved(it.door - 0.455, -0.012, FLOOR + 0.012)):
            openings.leaf(s, 0.91, 2.04, it.wood, ((0.06, 0.44), (0.50, 0.94)))
        for way in (-1, 1):
            s.box(
                (way * WIDE - 0.05, way * WIDE + 0.05), (-0.065, 0.05), (FLOOR, HEAD + 0.02), looks.OLD_WOOD, 0, 0.005
            )
        s.box((it.door - 0.75, it.door + 0.75), (-1.72, -1.33), (0.0, 0.17), looks.CEMENT, -4, 0.02, 2)
        # In front of the boards, which stand out of the wall.
        with s.at(moved(y=-0.034)):
            things.meter(s, it.door + 0.92, 1.44, 0.30)
            things.lamp(s, it.door, 2.66)
        things.sandals(s, it.door - 0.18, -0.42, FLOOR, 0.3, looks.RED)
        things.broom(s, WIDE - 0.22, -0.16, FLOOR, 0.10)


def seats(s, it):
    if it.posts:
        furniture.armchair(s, -1.66, -2.42, FLOOR, 0.14, it.wood)
        furniture.armchair(s, 1.40, -2.54, FLOOR, -0.42, it.wood)
        things.bowl(s, 2.72, -2.40, FLOOR, 0.21, looks.WHITE)
    else:
        furniture.armchair(s, -1.76, -2.50, FLOOR, 0.11, it.wood)
        furniture.armchair(s, -2.92, -2.52, FLOOR, -0.10, it.wood)
        things.bucket(s, 2.86, -2.16, FLOOR, looks.BLUE)


def sides(s, it):
    y, z, w, h = SIDE_WINDOW
    for way in (-1, 1):
        with s.at(moved(x=way * WIDE, turn=way * math.pi / 2)):
            ends = sorted((way * FRONT, way * BACK))
            across, window = (ends[0] + 0.03, ends[1] - 0.03), (way * y, z, w, h)
            gable = roofs.Gable(way, RIDGE, it.top, it.eaves)
            boarded(s, across, [openings.hole(*window)], gable)
            shutters(s, *window, it.wood, (0.0, 0.0) if way < 0 else (0.35, 0.0))
            for e in ends:
                s.box((e - 0.05, e + 0.05), (-0.065, 0.04), (FLOOR, HEAD - 0.02), looks.OLD_WOOD, 0, 0.005)


def back(s):
    with s.at(moved(y=BACK, turn=math.pi)):
        window = (1.70, 1.30, 0.80, 0.90)
        boarded(s, (-WIDE, WIDE), [openings.hole(*window)])
        shutters(s, *window, looks.WOOD, (0.0, 0.0))


def roof(s, it):
    x = (-3.98, 3.98)
    low, high = it.eaves
    slopes = [
        roofs.Slope(x, low, (RIDGE, it.top)),
        roofs.Slope(x, high, (RIDGE, it.top)),
        roofs.Slope(x, (-3.22, 2.76), (-1.90, 2.945)),
    ]
    for i, slope in enumerate(slopes):
        roofs.sheets(s, slope, courses=2 if i < 2 else 1)
        roofs.timber(s, slope, purlins=3 if i < 2 else 2)
        roofs.nails(s, slope, (0.14, slope.long * 0.5, slope.long - 0.16) if i < 2 else (0.13, slope.long - 0.24))
        for way in (-1, 1):
            edge = [slope.at(way * 3.93, along, -0.035) for along in (0.0, slope.long)]
            roofs.beam(s, *edge, ACROSS, slope.up, 0.012, 0.13)
    roofs.ridge(s, (-3.99, 3.99), RIDGE, it.top + 0.022, (0.44, 0.48))
    roofs.fascia(s, (-3.92, 3.92), 3.57, it.eave - 0.03, 0.12)
    roofs.fascia(s, (-3.92, 3.92), -3.19, 2.73, 0.12)
    if it.posts:
        s.box((-3.60, 3.60), (-3.13, -3.05), (2.57, 2.665), looks.OLD_WOOD, -4, 0.006)
        for e in (-3.40, 3.40):
            s.tube([(e, -3.09, FLOOR), (e + 0.01, -3.085, 1.4), (e, -3.09, 2.58)], 0.062, looks.OLD_WOOD, 4, 9, 0.052)
            s.box((e - 0.11, e + 0.11), (-3.20, -2.98), (FLOOR - 0.01, FLOOR + 0.07), looks.CEMENT, 0, 0.012)
    else:
        for e in (-3.40, -1.22, 1.00, 3.40):
            beam = [Vector((e, -1.95, 2.22)), Vector((e, -3.06, 2.67))]
            roofs.beam(s, *beam, ACROSS, Vector((0, 0.38, 0.92)), 0.026, 0.055)
    for index, x_, along in ((0, 1.9, 1.0), (0, -2.4, 1.9), (1, -1.2, 1.2), (1, 2.6, 2.1), (2, -0.6, 0.6)):
        roofs.weight(s, slopes[index], x_, along, "stone")
    if it.posts:
        roofs.weight(s, slopes[0], -0.4, 1.4, "tyre")


def build_from(s, it):
    with s.at(moved(x=MIDDLE)):
        floor(s)
        front(s, it)
        seats(s, it)
        sides(s, it)
        back(s)
        roof(s, it)
        for x, y, z in ((3.90, -1.06, 0.0), (3.90, -0.64, 0.0), (3.90, -0.90, 0.197)):
            furniture.block(s, x, y, z, math.pi / 2 + s.random.uniform(-0.06, 0.06))
        furniture.firewood(s, -1.9, 3.38, 0.0, 1.5, 0.62, 0.26)


def build(s):
    build_from(s, Edition(4.22, 2.86, -0.35, 1.90, False, looks.WOOD))


def second(s):
    build_from(s, Edition(4.56, 2.79, 0.0, 2.30, True, looks.GREEN_PAINT))
