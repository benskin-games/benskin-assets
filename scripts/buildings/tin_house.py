"""The most common house of the towns: two rooms, red doors and a roof of sheets."""

import math

from mathutils import Vector

from . import looks, openings, roofs, signs, things
from .solid import moved

# The wall, the roof and the floor stand where the game expects them.
WIDE, FRONT, BACK, FLOOR = 3.50, -2.75, 3.25, 0.25
RIDGE, TOP = 0.265, 4.07
EAVES = ((-3.72, 2.70), (3.74, 2.87))
BASE = 0.75
ACROSS = Vector((1, 0, 0))
DOOR = (0.05, 1.15, FLOOR, 2.35)


def floor(s):
    s.box((-3.65, 3.65), (-3.65, 3.35), (0.0, FLOOR), looks.FLOOR, 0, 0.025, 2)
    # A step in front of the door, poured later than the floor.
    s.box((-0.10, 1.30), (-3.74, -3.62), (0.0, 0.13), looks.CEMENT, -4, 0.02, 2)


def walls_with_base(s, across, top, holes, base_holes, high=None):
    """A plastered wall and the painted base in front of its foot."""
    s.wall(across, (0.18, top), (0, 0.16), looks.CREAM, holes, high)
    s.wall(
        (across[0] - 0.02, across[1] + 0.02), (0.20, BASE), (-0.022, 0.05), looks.RUST_WALL, base_holes, round_=0.012
    )


def front(s):
    with s.at(moved(y=FRONT)):
        left, right = (-1.90, 1.25, 1.10, 1.00), (2.40, 1.30, 0.80, 0.90)
        walls_with_base(
            s,
            (-WIDE, WIDE),
            2.99,
            [DOOR, openings.hole(*left), openings.hole(*right), (-2.20, -1.60, 2.52, 2.74)],
            [(DOOR[0] - 0.004, DOOR[1] + 0.004, 0.0, 3.0)],
        )
        openings.vent(s, -1.90, 2.52)
        openings.window(s, *left, looks.WOOD, None, cloth=looks.PALE_CLOTH)
        openings.window(s, *right, looks.RED_PAINT, looks.RED_PAINT, cloth=looks.WAX_PRINT, open_=(2.96, 2.72))
        entrance(s)
        signs.words(s, "B 27", -2.98, 2.05, 0.12, looks.BLUE, -0.004, 0.003)
        things.lamp(s, 0.60, 2.60)
        things.meter(s, -0.98, 1.36, 0.34)
        things.fallen_plaster(s, -3.12, 1.10, 0.34, 0.42, 4)
        things.fallen_plaster(s, 1.62, 2.62, 0.38, 0.18, 9)
        things.broom(s, 3.28, -0.13, FLOOR, 0.10)
        things.sandals(s, 0.30, -0.30, FLOOR, 0.25, looks.BLUE)
        things.sandals(s, 0.92, -0.24, FLOOR, -0.4, looks.YELLOW)
        things.bench(s, -1.95, -0.30, FLOOR, 1.30)
        things.bucket(s, -3.10, -0.30, FLOOR, looks.GREEN)
        things.bowl(s, -2.98, -0.62, FLOOR, 0.19, looks.WHITE)


def entrance(s):
    x, w, h = (DOOR[0] + DOOR[1]) / 2, DOOR[1] - DOOR[0], DOOR[3] - DOOR[2]
    openings.room(s, x, FLOOR, w, h, 1.35, looks.INSIDE, floor=looks.FLOOR)
    openings.frame(s, x, FLOOR, w, h, looks.RED_PAINT, 0.055, 0.03, foot=False)
    openings.curtain(s, x, FLOOR + 0.05, w - 0.12, h - 0.14, looks.PALE_CLOTH, 0.10, 8, 0.66)
    for way, angle in ((-1, 2.98), (1, 2.70)):
        with s.at(moved(x + way * (w / 2 - 0.02), -0.045, FLOOR + 0.015, turn=way * angle)):
            openings.leaf(s, -way * 0.53, h - 0.07, looks.RED_PAINT, handle=way > 0)
    s.box((DOOR[0], DOOR[1]), (-0.10, 0.0), (FLOOR - 0.02, FLOOR + 0.022), looks.CEMENT, -6, 0.008)


def sides(s):
    for way in (-1, 1):
        with s.at(moved(x=way * WIDE, turn=way * math.pi / 2)):
            ends = sorted((way * FRONT, way * BACK))
            window = (way * 0.55, 1.25, 1.10, 1.00)
            s.wall(
                (ends[0] + 0.15, ends[1] - 0.15),
                (0.18, 3.0),
                (0, 0.16),
                looks.CREAM,
                [openings.hole(*window)],
                roofs.Gable(way, RIDGE, TOP, EAVES),
            )
            s.wall((ends[0] + 0.045, ends[1] - 0.045), (0.20, BASE), (-0.02, 0.05), looks.RUST_WALL, round_=0.012)
            leaves = looks.RED_PAINT if way > 0 else None
            cloth = looks.RED_CLOTH if way < 0 else looks.PALE_CLOTH
            openings.window(s, *window, looks.WOOD, leaves, roofed=True, cloth=cloth, open_=(2.9, 3.0))
            openings.vent(s, way * RIDGE, 3.20, 0.60, 0.22)
            things.fallen_plaster(s, way * 2.30, 1.05, 0.40, 0.46, 6 + way)
            things.fallen_plaster(s, way * -1.70, 2.30, 0.26, 0.30, 12 + way)


def back(s):
    with s.at(moved(y=BACK, turn=math.pi)):
        door, window = (-2.45, -1.60, FLOOR, 2.27), (1.70, 1.35, 0.90, 0.80)
        walls_with_base(
            s, (-WIDE, WIDE), 2.99, [door, openings.hole(*window)], [(door[0] - 0.004, door[1] + 0.004, 0.0, 3.0)]
        )
        x, w = (door[0] + door[1]) / 2, door[1] - door[0]
        openings.room(s, x, FLOOR, w, 2.02)
        openings.frame(s, x, FLOOR, w, 2.02, looks.WOOD, 0.055, 0.03, foot=False)
        with s.at(moved(door[0] + 0.03, 0.02, FLOOR + 0.012)):
            openings.leaf(s, w - 0.06, 1.95, looks.WOOD, ((0.05, 0.30), (0.36, 0.62), (0.68, 0.94)))
        openings.window(s, *window, looks.WOOD, None, cloth=looks.WAX_PRINT)
        things.fallen_plaster(s, 0.15, 1.20, 0.52, 0.40, 3)
        things.fallen_plaster(s, 2.95, 2.35, 0.30, 0.24, 8)


def roof(s):
    x = (-3.88, 3.88)
    slopes = [roofs.Slope(x, low, (RIDGE, TOP)) for low in EAVES]
    for slope in slopes:
        roofs.sheets(s, slope, courses=2)
        roofs.timber(s, slope, purlins=4)
        roofs.nails(s, slope, (0.14, slope.long * 0.35, slope.long * 0.68, slope.long - 0.16))
    roofs.ridge(s, (-3.89, 3.89), RIDGE, TOP + 0.022, (0.34, 0.34))
    roofs.fascia(s, (-3.82, 3.82), -3.69, 2.67, 0.13)
    roofs.fascia(s, (-3.82, 3.82), 3.71, 2.84, 0.13)
    for way in (-1, 1):
        for slope in slopes:
            edge = [slope.at(way * 3.83, along, -0.035) for along in (0.0, slope.long)]
            roofs.beam(s, *edge, ACROSS, slope.up, 0.012, 0.15)
    for index, along, x_, kind in (
        (0, 0.9, -2.7, "stone"),
        (0, 2.1, 0.9, "stone"),
        (0, 3.1, 2.6, "tyre"),
        (1, 0.8, 1.7, "stone"),
        (1, 2.4, -1.4, "tyre"),
        (1, 1.5, -3.0, "stone"),
    ):
        roofs.weight(s, slopes[index], x_, along, kind)


def build(s):
    floor(s)
    front(s)
    sides(s)
    back(s)
    roof(s)
