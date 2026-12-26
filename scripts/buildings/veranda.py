"""A family house with a veranda that a bike can ride through, so its floor stays free."""

import math

from mathutils import Vector

from . import looks, openings, roofs, signs, things
from .solid import moved

# The wall, the roof and the floor stand where the game expects them.
WIDE, FRONT, BACK, HIGH, FLOOR, EDGE = 4.98, -1.28, 3.72, 2.90, 0.16, -3.87
RIDGE, TOP = 1.22, 4.07
EAVES = ((-1.56, 2.955), (4.15, 2.84))
WINDOW = (1.25, 1.10, 1.00)
BASE = 0.86
ACROSS = Vector((1, 0, 0))


class Gable:
    """The height of a side wall, just below the sheets. `way` is the side: 1 is to the right."""

    bends = ()

    def __init__(self, way):
        self.way, self.bends = way, (way * RIDGE,)

    def __call__(self, x):
        y = self.way * x
        out, low = EAVES[0] if y < RIDGE else EAVES[1]
        return low + (TOP - low) * abs(y - out) / abs(RIDGE - out) - 0.03


def floor(s):
    s.box((-WIDE - 0.02, WIDE + 0.02), (EDGE, BACK + 0.10), (0.0, FLOOR), looks.FLOOR, 0, 0.02, 2)
    for way in (-1, 1):
        a, b = way * (WIDE + 0.024), way * 6.10
        profile = [(a, 0.0), (b, 0.0), (b, 0.012), (a + way * 0.05, FLOOR - 0.004), (a, FLOOR - 0.004)]
        s.loft([[(x, y, z) for x, z in profile] for y in (EDGE + 0.03, FRONT - 0.02)], looks.FLOOR, 6)


def posts(s):
    for x in (-4.86, -1.62, 1.62, 4.86):
        y = -3.73

        def square(h, z):
            return [
                (x + a * h, y + b * h, z)
                for a, b in ((-0.8, -1), (0.8, -1), (1, -0.8), (1, 0.8), (0.8, 1), (-0.8, 1), (-1, 0.8), (-1, -0.8))
            ]

        s.loft([square(0.13, 0.15), square(0.13, 0.58), square(0.118, 0.61), square(0.10, 0.62)], looks.OXBLOOD)
        s.loft([square(0.10, 0.60), square(0.097, 2.24)], looks.CREAM, 2)
        s.loft([square(0.105, 2.22), square(0.135, 2.27), square(0.135, 2.33), square(0.12, 2.35)], looks.CREAM, -4)
    s.box((-WIDE, WIDE), (-3.80, -3.66), (2.34, 2.46), looks.OLD_WOOD, -4, 0.006)


def front(s):
    z, w, h = WINDOW
    with s.at(moved(y=FRONT)):
        doors = [(-0.75, 0.35, FLOOR, 2.25), (2.92, 3.88, FLOOR, 2.25)]
        vents = [(-3.50, -2.90, 2.46, 2.68), (1.40, 2.00, 2.46, 2.68)]
        s.wall(
            (-WIDE, WIDE),
            (0.10, HIGH + 0.12),
            (0, 0.16),
            looks.CREAM,
            [*doors, openings.hole(-3.20, z, w, h), openings.hole(1.70, z, w, h), *vents],
        )
        s.wall(
            (-WIDE - 0.025, WIDE + 0.025),
            (0.12, BASE),
            (-0.028, 0.05),
            looks.OXBLOOD,
            [(a - 0.004, b + 0.004, 0.0, 3.0) for a, b, *_ in doors],
            round_=0.012,
        )
        for x in (-3.20, 1.70):
            openings.vent(s, x, 2.46)
        openings.window(
            s, -3.20, z, w, h, looks.BLUE_PAINT, looks.BLUE_PAINT, cloth=looks.PALE_CLOTH, open_=(3.02, 2.75)
        )
        openings.window(s, 1.70, z, w, h, looks.WOOD, None, cloth=looks.RED_CLOTH)
        double_door(s, -0.20, doors[0])
        openings.room(s, 3.40, FLOOR, 0.96, 2.05)
        openings.frame(s, 3.40, FLOOR, 0.96, 2.09, looks.GREEN_PAINT, 0.055, 0.03, foot=False)
        with s.at(moved(3.40 - 0.42, 0.02, FLOOR + 0.012)):
            openings.leaf(s, 0.84, 2.00, looks.GREEN_PAINT)
        signs.words(s, "14", 3.40, 1.66, 0.10, looks.WHITE, -0.021, 0.003)
        things.lamp(s, 2.62, 2.12)
        things.meter(s, 4.38, 1.42)
        things.fallen_plaster(s, -4.62, 1.28, 0.26, 0.30, 2)
        things.fallen_plaster(s, 0.72, 2.45, 0.34, 0.20, 5)
        things.broom(s, 4.72, -0.14, FLOOR, 0.10)
        things.sandals(s, -1.62, -0.24, FLOOR, 0.3, looks.BLUE)
        things.sandals(s, 2.72, -0.20, FLOOR, -0.2, looks.RED)
        calendar(s, 0.98, 1.50)


def double_door(s, x, door):
    w, h = door[1] - door[0], door[3] - door[2]
    openings.room(s, x, FLOOR, w, h, 1.35, looks.INSIDE, floor=looks.FLOOR)
    openings.frame(s, x, FLOOR, w, h, looks.BLUE_PAINT, 0.055, 0.03, foot=False)
    openings.curtain(s, x, FLOOR + 0.05, w - 0.12, h - 0.14, looks.WAX_PRINT, 0.10, 8, 0.58)
    for way, angle in ((-1, 2.95), (1, 2.80)):
        with s.at(moved(x + way * (w / 2 - 0.02), -0.045, FLOOR + 0.015, turn=way * angle)):
            openings.leaf(s, -way * 0.53, h - 0.07, looks.BLUE_PAINT, handle=way > 0)
    s.box((door[0], door[1]), (-0.10, 0.0), (FLOOR - 0.02, FLOOR + 0.022), looks.CEMENT, -6, 0.008)


def calendar(s, x, z):
    s.box((x - 0.12, x + 0.12), (-0.036, -0.030), (z, z + 0.34), looks.WHITE, 0, 0)
    s.box((x - 0.11, x + 0.11), (-0.039, -0.034), (z + 0.15, z + 0.33), looks.GREEN, 6, 0)
    for i in range(4):
        s.box((x - 0.10, x + 0.10), (-0.038, -0.034), (z + 0.025 + 0.03 * i, z + 0.036 + 0.03 * i), looks.RUBBER, 40, 0)


def sides(s):
    z, w, h = WINDOW
    for way in (-1, 1):
        with s.at(moved(x=way * WIDE, turn=way * math.pi / 2)):
            ends = sorted((way * FRONT, way * BACK))
            across = (ends[0] + 0.15, ends[1] - 0.15)
            middles = (way * 0.02, way * 2.32)
            s.wall(
                across,
                (0.10, HIGH + 0.03),
                (0, 0.16),
                looks.CREAM,
                [openings.hole(x, z, w, h) for x in middles],
                Gable(way),
            )
            s.wall((ends[0] + 0.045, ends[1] - 0.045), (0.12, BASE), (-0.025, 0.05), looks.OXBLOOD, round_=0.012)
            for i, x in enumerate(middles):
                painted = looks.BLUE_PAINT if (i + (way > 0)) % 2 else None
                openings.window(
                    s,
                    x,
                    z,
                    w,
                    h,
                    painted or looks.WOOD,
                    painted,
                    roofed=True,
                    cloth=(looks.PALE_CLOTH, looks.RED_CLOTH)[i],
                    open_=(2.9, 3.05),
                )
            openings.vent(s, way * RIDGE, 3.28, 0.66, 0.24)
            things.fallen_plaster(s, way * 1.18, 1.34, 0.30, 0.42, 3 + way)
            things.fallen_plaster(s, way * 3.35, 2.45, 0.24, 0.20, 8 + way)


def back(s):
    with s.at(moved(y=BACK, turn=math.pi)):
        door = (-0.45, 0.45, FLOOR, 2.25)
        s.wall(
            (-WIDE, WIDE),
            (0.10, HIGH + 0.08),
            (0, 0.16),
            looks.CREAM,
            [door, openings.hole(-3.0, 1.35, 0.9, 0.90), openings.hole(2.9, 1.35, 0.9, 0.90)],
        )
        s.wall(
            (-WIDE - 0.025, WIDE + 0.025),
            (0.12, BASE),
            (-0.025, 0.05),
            looks.OXBLOOD,
            [(-0.454, 0.454, 0.0, 3.0)],
            round_=0.012,
        )
        for x, look in ((-3.0, looks.PALE_CLOTH), (2.9, looks.RED_CLOTH)):
            openings.window(s, x, 1.35, 0.9, 0.90, looks.WOOD, None, cloth=look)
        openings.room(s, 0, FLOOR, 0.9, 2.09)
        openings.frame(s, 0, FLOOR, 0.9, 2.09, looks.WOOD, 0.055, 0.03, foot=False)
        with s.at(moved(-0.39, 0.02, FLOOR + 0.012)):
            openings.leaf(s, 0.78, 2.00, looks.WOOD, ((0.05, 0.30), (0.36, 0.62), (0.68, 0.94)))
        things.fallen_plaster(s, -1.75, 1.25, 0.42, 0.34, 7)
        things.washing(
            s,
            (1.0, -0.22, 2.25),
            (4.4, -0.22, 2.22),
            [
                (0.08, 0.5, 0.62, looks.PALE_CLOTH),
                (0.28, 0.75, 0.95, looks.WAX_PRINT),
                (0.55, 0.42, 0.55, looks.RED_CLOTH),
                (0.74, 0.55, 0.78, looks.PALE_CLOTH),
            ],
        )
        for x in (1.0, 4.4):
            s.tube([(x, 0.02, 2.25 if x < 2 else 2.22), (x, -0.23, 2.25 if x < 2 else 2.22)], 0.008, looks.IRON, 0, 6)
        things.barrel(s, -4.45, -0.33)
        things.bucket(s, -3.98, -0.26, 0.0, looks.RED)
        things.bowl(s, 1.0, -0.30, 0.0, 0.24, looks.WHITE)


def roof(s):
    x = (-5.35, 5.35)
    slopes = [
        roofs.Slope(x, EAVES[0], (RIDGE, TOP)),
        roofs.Slope(x, EAVES[1], (RIDGE, TOP)),
        roofs.Slope((-5.25, 5.25), (-4.13, 2.51), (-1.24, 2.86)),
    ]
    for i, slope in enumerate(slopes):
        roofs.sheets(s, slope, courses=1 if i == 0 else 2)
        roofs.timber(s, slope, purlins=3)
        roofs.nails(s, slope, (0.14, slope.long * 0.5, slope.long - 0.16))
    roofs.ridge(s, (-5.37, 5.37), RIDGE, TOP + 0.022, (0.40, 0.42))
    roofs.fascia(s, (-5.20, 5.20), -4.09, 2.47, 0.13)
    roofs.fascia(s, (-5.28, 5.28), 4.10, 2.80, 0.14)
    roofs.gutter(s, (-5.27, 5.20), -4.165, 2.455, 0.052)
    roofs.gutter(s, (-5.37, 5.30), 4.178, 2.79, 0.052)
    for way in (-1, 1):
        for low, high in (((-1.53, 2.90), (RIDGE, TOP - 0.04)), ((4.10, 2.80), (RIDGE, TOP - 0.04))):
            edge = roofs.Slope(x, low, high)
            roofs.beam(
                s, edge.at(way * 5.30, 0, 0.0), edge.at(way * 5.30, edge.long, 0.0), ACROSS, edge.up, 0.012, 0.15
            )
    roofs.pipe(
        s, [(5.12, -4.165, 2.40), (5.12, -4.12, 2.26), (5.12, -3.98, 2.14), (5.12, -3.96, 0.32), (5.20, -4.02, 0.16)]
    )
    for index, along, x_, kind in (
        (0, 1.1, -3.1, "stone"),
        (0, 2.0, 1.4, "tyre"),
        (1, 1.4, 2.6, "stone"),
        (1, 2.2, -2.2, "tyre"),
        (2, 1.0, -0.8, "stone"),
        (2, 1.7, 3.6, "stone"),
    ):
        roofs.weight(s, slopes[index], x_, along, kind)
    things.bulb(s, -0.2, -2.55, 2.12, 0.42)


def build(s):
    floor(s)
    posts(s)
    front(s)
    sides(s)
    back(s)
    roof(s)
