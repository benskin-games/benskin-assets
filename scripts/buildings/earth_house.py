"""A small house of earth bricks without plaster, on a floor of beaten earth."""

import math

from mathutils import Vector

from . import courses, furniture, looks, openings, roofs, things
from .solid import moved

FLOOR = BASE = 0.215
ACROSS = Vector((1, 0, 0))


class Edition:
    """The measures of one house. Its walls, its roof and its floor stand where the game expects them."""

    def __init__(self, middle, wide, front, back, floor, roof, ridge, top, eaves, door, windows, pile):
        self.middle, self.wide, self.front, self.back = middle, wide, front, back
        self.floor, self.roof, self.ridge, self.top, self.eaves = floor, roof, ridge, top, eaves
        self.door, self.windows, self.pile = door, windows, pile

    def head(self, y):
        """The top of the wall at y, just below the sheets."""
        return roofs.Gable(1, self.ridge, self.top, self.eaves)(y) - 0.03


def floor(s, it):
    x, front, back = it.floor
    side = [(0.0, 0.0), (0.0, 0.10), (0.05, 0.18), (0.14, FLOOR)]
    s.loft(
        [[(-x + d, front + d, z), (x - d, front + d, z), (x - d, back - d, z), (-x + d, back - d, z)] for d, z in side],
        looks.CLAY,
        -6,
    )


def bricked(s, across, head, holes, top=None):
    s.wall(across, (BASE, head), (0.0, 0.16), looks.MORTAR, holes, top, round_=0.008)
    courses.bricks(s, across, (BASE + 0.005, head), looks.EARTH_BRICK, holes, top)


def planks(s, x, z, w, h, look, angle=0.0, both=True):
    """A hole in the bricks, closed with planks, under a beam of wood."""
    openings.room(s, x, z, w, h)
    openings.frame(s, x, z, w, h, looks.OLD_WOOD, 0.045, 0.03)
    s.box((x - w / 2 - 0.16, x + w / 2 + 0.16), (-0.034, 0.10), (z + h, z + h + 0.095), looks.OLD_WOOD, -3, 0.008)
    leaves = ((-1, w / 2 - 0.047), (1, w / 2 - 0.047)) if both else ((-1, w - 0.095),)
    for way, wide in leaves:
        with s.at(moved(x + way * (w / 2 - 0.045), -0.034, z + 0.05, turn=way * angle * (way > 0 or not both))):
            courses.plank_leaf(s, -way * wide, h - 0.10, look, (0.2, 0.8), 0.13)


def front(s, it):
    with s.at(moved(y=it.front)):
        x, w = it.door, 0.94
        door = (x - w / 2, x + w / 2, FLOOR, 2.24)
        lintels = [(x - w / 2 - 0.16, x + w / 2 + 0.16, 2.24, 2.335)]
        lintels += [(a - p / 2 - 0.16, a + p / 2 + 0.16, z + h, z + h + 0.095) for a, z, p, h in it.windows]
        holes = [door, *(openings.hole(*hole) for hole in it.windows)]
        across = (-it.wide, it.wide)
        s.wall(across, (BASE, it.head(it.front)), (0.0, 0.16), looks.MORTAR, holes, round_=0.008)
        courses.bricks(s, across, (BASE + 0.005, it.head(it.front)), looks.EARTH_BRICK, holes + lintels)
        for i, hole in enumerate(it.windows):
            planks(s, *hole, looks.PALE_WOOD, 0.75 if i == 0 else 0.0)
        openings.room(s, x, FLOOR, w, 2.24 - FLOOR, floor=looks.CLAY)
        openings.frame(s, x, FLOOR, w, 2.24 - FLOOR, looks.OLD_WOOD, 0.05, 0.03, foot=False)
        s.box((door[0] - 0.16, door[1] + 0.16), (-0.036, 0.10), (2.24, 2.335), looks.OLD_WOOD, -3, 0.008)
        with s.at(moved(door[0] + 0.045, -0.030, FLOOR + 0.015)):
            courses.plank_leaf(s, w - 0.09, 1.94, looks.PALE_WOOD, (0.22, 0.78))
        s.tube([(x + 0.30, -0.075, 1.18), (x + 0.30, -0.092, 1.22), (x + 0.30, -0.075, 1.30)], 0.007, looks.IRON, 0, 6)
        things.sandals(s, x + 0.16, -0.28, FLOOR, 0.2, looks.BLUE)
        things.bucket(s, x + 0.86, -0.25, FLOOR, looks.YELLOW)
        things.broom(s, -it.wide + 0.24, -0.15, FLOOR, 0.10)


def sides(s, it):
    for way in (-1, 1):
        with s.at(moved(x=way * it.wide, turn=way * math.pi / 2)):
            ends = sorted((way * it.front, way * it.back))
            window = (way * it.ridge, 1.25, 0.70, 0.75)
            x, z, w, h = window
            holes = [openings.hole(*window)]
            top = roofs.Gable(way, it.ridge, it.top, it.eaves)
            low = min(top(e) for e in ends) - 0.02
            s.wall((ends[0] + 0.15, ends[1] - 0.15), (BASE, low), (0.0, 0.16), looks.MORTAR, holes, top, round_=0.008)
            lintel = (x - w / 2 - 0.16, x + w / 2 + 0.16, z + h, z + h + 0.095)
            across = (ends[0] - 0.012, ends[1] + 0.012)
            courses.bricks(s, across, (BASE + 0.005, low), looks.EARTH_BRICK, [*holes, lintel], top)
            planks(s, *window, looks.PALE_WOOD, 0.0, both=False)


def back(s, it):
    with s.at(moved(y=it.back, turn=math.pi)):
        bricked(s, (-it.wide, it.wide), it.head(it.back), [])


def roof(s, it):
    x = (-it.roof, it.roof)
    slopes = [roofs.Slope(x, low, (it.ridge, it.top)) for low in it.eaves]
    for slope in slopes:
        roofs.sheets(s, slope, courses=2)
        roofs.timber(s, slope, purlins=3, every=1.3)
        roofs.nails(s, slope, (0.14, slope.long * 0.5, slope.long - 0.16))
    roofs.ridge(s, (-it.roof - 0.01, it.roof + 0.01), it.ridge, it.top + 0.022, (0.55, 0.52))
    for index, x_, along, kind in (
        (0, -0.72, 0.8, "stone"),
        (0, -0.24, 0.32, "stone"),
        (0, 0.16, 0.76, "stone"),
        (0, 0.62, 0.45, "tyre"),
        (1, 0.55, 0.70, "stone"),
        (1, -0.35, 0.40, "stone"),
        (1, 0.05, 0.62, "tyre"),
    ):
        roofs.weight(s, slopes[index], x_ * it.roof, along * slopes[index].long * 0.9, kind)


def build_from(s, it):
    with s.at(moved(x=it.middle)):
        floor(s, it)
        front(s, it)
        sides(s, it)
        back(s, it)
        roof(s, it)
    furniture.brick_pile(s, *it.pile)


def build(s):
    eaves = ((-2.55, 2.40), (2.88, 2.49))
    windows = [(0.10, 1.20, 0.80, 0.85), (1.90, 1.20, 0.80, 0.85)]
    build_from(
        s,
        Edition(0.0, 3.19, -1.95, 2.43, (3.65, -2.56, 2.79), 3.58, 0.24, 3.97, eaves, -1.70, windows, (2.52, -2.78)),
    )


def second(s):
    eaves = ((-2.91, 2.54), (2.91, 2.60))
    windows = [(1.20, 1.20, 0.80, 0.85)]
    build_from(
        s,
        Edition(
            -0.445, 2.795, -2.32, 2.47, (3.25, -2.93, 2.83), 3.17, 0.075, 3.77, eaves, -1.50, windows, (3.08, -2.76)
        ),
    )
