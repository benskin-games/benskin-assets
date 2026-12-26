"""Two small shops under one roof: a barber who works in the open, and a grocery with its shutter down."""

import math

from mathutils import Vector

from . import looks, openings, roofs, signs, things
from .barber import inside
from .solid import moved

WIDE, FRONT, BACK, FLOOR, HIGH = 2.80, -1.39, 2.31, 0.22, 2.92
BARBER, GROCERY = (-2.35, -0.75, FLOOR, 2.30), (0.45, 2.40, FLOOR, 2.40)
BAND = 0.82
ACROSS = Vector((1, 0, 0))


class Lean:
    """The top of a side wall, below a roof that falls towards the back. `way` is the side."""

    bends = ()

    def __init__(self, way):
        self.way = way

    def __call__(self, x):
        return 3.10 - (self.way * x - FRONT) * 0.072


def floor(s):
    s.box((-2.90, 2.90), (-2.34, 2.39), (0.0, FLOOR), looks.FLOOR, 0, 0.02, 2)
    s.box((-0.80, 0.80), (-2.64, -2.30), (0.0, 0.11), looks.FLOOR, 5, 0.016, 2)


def front(s):
    with s.at(moved(y=FRONT)):
        a, b = BARBER, GROCERY
        s.wall((-WIDE, 0.0), (0.10, 3.06), (0, 0.16), looks.BLUE_WALL, [a])
        s.wall((0.0, WIDE), (0.10, 3.06), (0, 0.16), looks.RUST_WALL, [b])
        s.wall((-WIDE - 0.02, 0.0), (0.12, BAND), (-0.02, 0.05), looks.BLUE_BASE, [(a[0], a[1], 0, 3)], round_=0.009)
        s.wall((0.0, WIDE + 0.02), (0.12, BAND), (-0.02, 0.05), looks.OXBLOOD, [(b[0], b[1], 0, 3)], round_=0.009)
        inside(s, a)
        s.box((a[0], a[1]), (-0.012, 0.18), (FLOOR - 0.02, FLOOR + 0.012), looks.CEMENT, -4, 0.005)
        x, w = (b[0] + b[1]) / 2, b[1] - b[0]
        openings.room(s, x, FLOOR, w, b[3] - b[2], 0.2)
        openings.roller(s, x, FLOOR, w - 0.06, 1.96)
        rolled_up(s, a)
        things.meter(s, 0.225, 1.45)
        things.lamp(s, -0.38, 2.06)
        prices(s, -0.38, 1.02)
        signs.sign_small(s, 2.60, 1.52, 0.30, 0.42, looks.YELLOW_PAINT, "CRÉDIT\nTÉL.", looks.RED)
        things.fallen_plaster(s, -2.58, 1.42, 0.13, 0.30, 4)
        things.fallen_plaster(s, 0.22, 1.08, 0.13, 0.12, 6)


def rolled_up(s, door):
    """The barber's own shutter, rolled into its box, with a rail at each side."""
    x, w = (door[0] + door[1]) / 2, door[1] - door[0]
    s.box((x - w / 2 - 0.05, x + w / 2 + 0.05), (-0.22, 0.02), (2.22, 2.47), looks.SHUTTER, -6, 0.02, 2)
    s.box((x - w / 2 + 0.03, x + w / 2 - 0.03), (-0.05, -0.015), (2.13, 2.24), looks.SHUTTER, -16, 0.006)
    for e in (x - w / 2, x + w / 2):
        s.box((e - 0.035, e + 0.035), (-0.055, 0.03), (FLOOR, 2.23), looks.SHUTTER, -18, 0.006)


def prices(s, x, z):
    """The barber's prices, painted by hand on a board."""
    s.box((x - 0.27, x + 0.27), (-0.022, 0.0), (z, z + 0.80), looks.WHITE_PAINT, 0, 0.004)
    signs.words(s, "COUPE", x, z + 0.70, 0.075, looks.RED, -0.022, 0.003, 0.46)
    for i, line in enumerate(("Homme", "Enfant", "Barbe", "Dégradé", "Teinture")):
        signs.words(s, line, x, z + 0.56 - 0.115 * i, 0.048, looks.BLUE, -0.022, 0.003, 0.44)


def sides(s):
    for way in (-1, 1):
        with s.at(moved(x=way * WIDE, turn=way * math.pi / 2)):
            ends = sorted((way * FRONT, way * BACK))
            x = way * 0.94
            s.wall(
                (ends[0] + 0.15, ends[1] - 0.15),
                (0.10, HIGH),
                (0, 0.16),
                looks.BLUE_WALL,
                [openings.hole(x, 1.45, 0.75, 0.70)],
                Lean(way),
            )
            s.wall((ends[0] + 0.045, ends[1] - 0.045), (0.12, BAND), (-0.02, 0.05), looks.BLUE_BASE, round_=0.009)
            openings.window(
                s,
                x,
                1.45,
                0.75,
                0.70,
                looks.WOOD,
                looks.BLUE_PAINT if way < 0 else None,
                cloth=looks.RED_CLOTH,
                roofed=True,
                open_=(2.95, 0),
            )
            things.fallen_plaster(s, way * -0.62, 1.30, 0.28, 0.36, 5 + way)
            things.fallen_plaster(s, way * 1.92, 2.20, 0.17, 0.24, 9 + way)


def back(s):
    with s.at(moved(y=BACK, turn=math.pi)):
        door = (0.80, 1.60, FLOOR, 2.22)
        s.wall((-WIDE, WIDE), (0.10, 2.84), (0, 0.16), looks.BLUE_WALL, [door, openings.hole(-1.4, 1.45, 0.75, 0.77)])
        s.wall(
            (-WIDE - 0.02, WIDE + 0.02),
            (0.12, BAND),
            (-0.02, 0.05),
            looks.BLUE_BASE,
            [(0.796, 1.604, 0, 3)],
            round_=0.009,
        )
        openings.window(s, -1.4, 1.45, 0.75, 0.77, looks.WOOD, None, cloth=looks.PALE_CLOTH)
        openings.room(s, 1.20, FLOOR, 0.80, 2.00)
        openings.frame(s, 1.20, FLOOR, 0.80, 2.00, looks.WOOD, 0.05, 0.03, foot=False)
        with s.at(moved(0.86, 0.02, FLOOR + 0.012)):
            openings.leaf(s, 0.68, 1.92, looks.GREEN_PAINT)
        things.fallen_plaster(s, 0.1, 1.5, 0.40, 0.34, 3)


def awning(s):
    slope = roofs.Slope((-2.99, 2.98), (-2.53, 2.55), (-1.40, 2.92))
    roofs.sheets(s, slope, courses=1, wide=0.80)
    roofs.timber(s, slope, every=0.9, purlins=2)
    roofs.nails(s, slope, (0.13, slope.long - 0.14))
    roofs.fascia(s, (-2.95, 2.94), -2.50, 2.51, 0.11)
    for x in (-2.60, 0.0, 2.60):
        s.tube(
            [(x + 0.01, -2.25, FLOOR - 0.01), (x - 0.008, -2.25, 1.4), (x, -2.25, 2.56)],
            0.046,
            looks.OLD_WOOD,
            0,
            12,
            0.040,
        )
        s.box((x - 0.085, x + 0.085), (-2.335, -2.165), (FLOOR - 0.01, FLOOR + 0.13), looks.CEMENT, 0, 0.02, 2)
    s.tube([(-2.88, -2.25, 2.545), (0, -2.25, 2.535), (2.88, -2.25, 2.55)], 0.040, looks.OLD_WOOD, -6, 10)


def roof(s):
    slope = roofs.Slope((-3.02, 3.02), (2.63, 2.86), (-1.46, 3.155))
    roofs.sheets(s, slope)
    roofs.timber(s, slope, every=1.0)
    roofs.nails(s, slope, (0.14, slope.long * 0.5, slope.long - 0.16))
    roofs.fascia(s, (-2.98, 2.98), 2.59, 2.82, 0.11)
    for x in (-2.985, 2.985):
        roofs.beam(s, slope.at(x, 0.02, -0.02), slope.at(x, slope.long, -0.02), ACROSS, slope.up, 0.012, 0.13)
    for x, along, kind in ((-1.7, 1.2, "stone"), (1.2, 2.4, "tyre"), (2.1, 0.9, "stone"), (-0.4, 3.0, "stone")):
        roofs.weight(s, slope, x, along, kind)


def boards(s):
    with s.at(moved(y=-1.485)):
        signs.sign(s, -1.415, 2.93, 2.55, 0.58, looks.BLUE_PAINT, "COIFFURE", looks.WHITE, looks.WOOD, looks.RED)
        signs.sign(s, 1.425, 2.93, 2.55, 0.58, looks.GREEN_PAINT, "BOUTIQUE", looks.YELLOW, looks.WOOD, looks.RUBBER)
    for x in (-2.45, -0.40, 0.40, 2.45):
        s.box((x - 0.02, x + 0.02), (-1.486, -1.45), (2.85, 3.47), looks.OLD_WOOD, 0, 0.004)


def build(s):
    floor(s)
    front(s)
    sides(s)
    back(s)
    awning(s)
    roof(s)
    boards(s)
    things.bench(s, 1.42, -1.71, FLOOR, 1.4)
    things.crate(s, 2.52, -1.70, FLOOR, looks.RED)
    things.crate(s, 2.52, -1.70, FLOOR + 0.262, looks.YELLOW, bottles=True)
    things.sandals(s, -0.45, -1.75, FLOOR, 0.5, looks.GREEN)
    things.plant(s, -2.60, -1.68, FLOOR, 0.9)
