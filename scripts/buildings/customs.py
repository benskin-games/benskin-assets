"""The customs house: two floors, a gallery on the upper one, and a roof of old sheets over both."""

import math

from . import civic, fittings, looks, openings, police_hut, roofs, school, signs, things, works
from .solid import mixed, moved

WIDE, DEEP = 7.5, 4.0
BASE, UPPER, TOP = 0.35, 3.74, 6.95
EDGE = -DEEP - 2.3
POSTS = -DEEP - 2.05
RIDGE, RISE = -0.9, 2.11
CREAM = (mixed(wall_cream=0.74, ripe_plantain=0.10, laterite_dust=0.16), "plaster")
BLUE_FOOT = (mixed(cloth_blue=0.66, sky_day=0.12, charcoal=0.22), "plaster")
BLUE = looks.STEEL_BLUE
OLD_SHEETS = [looks.ZINC, looks.ZINC, looks.ZINC, looks.RED_SHEET, looks.ZINC]


def walls(s):
    """The lower windows have bars, the upper ones have blades of glass."""

    def row(xs, z, upper):
        cloths = (looks.WAX_PRINT, None, looks.PALE_CLOTH, None)
        if upper:
            return [civic.blades(x, z, 1.15, 1.25, BLUE, cloth=cloths[i % 4], step=0.21) for i, x in enumerate(xs)]
        return [civic.panes(x, z, 1.15, 1.25, BLUE, 2, barred=True) for x in xs]

    low, up = BASE + 1.0, UPPER + 1.0
    front = (-5.7, -2.9, 2.9, 5.7)
    back = (-5.2, -1.8, 1.8, 5.2)
    sides = {
        "front": [
            *row(front, low, False), *row(front, up, True),
            civic.door(0, BASE, 2.0, 2.35, BLUE, looks.WHITE_PAINT, 1.25, 2, inside=counter, simple=True),
            civic.door(0, UPPER, 2.0, 2.35, BLUE, looks.WHITE_PAINT, 0.0, 2, simple=True),
        ],
        "back": [*row(back, low, False), *row(back, up, True)],
        "left": [*row((-1.9, 1.9), low, False), *row((-1.9, 1.9), up, True)],
        "right": [*row((-1.9, 1.9), low, False), *row((-1.9, 1.9), up, True)],
    }  # fmt: skip
    civic.hull(s, (-WIDE, WIDE), (-DEEP, DEEP), (BASE - 0.05, TOP), CREAM, sides, BLUE_FOOT, 1.15, steps=1)
    for name in ("back", "left", "right"):
        place, ends = civic.side(name, (-WIDE, WIDE), (-DEEP, DEEP))
        with s.at(place):
            s.box((ends[0] - 0.05, ends[1] + 0.05), (-0.05, 0.05), (UPPER - 0.24, UPPER), looks.CEMENT, 0, 0.012)


def counter(s):
    """The hall that one sees through the open door: a counter with papers, and shelves full of files."""
    openings.room(s, 0, BASE, 1.96, 2.32, 2.2, looks.INSIDE, 0.05, floor=looks.FLOOR)
    s.box((-0.95, 0.95), (1.05, 1.45), (BASE + 0.92, BASE + 0.98), looks.WOOD, 0, 0.01)
    s.box((-0.95, 0.95), (1.10, 1.40), (BASE, BASE + 0.92), looks.OLD_WOOD, 0, 0.01)
    for level in range(4):
        z = BASE + 0.62 + 0.42 * level
        s.box((-0.95, 0.95), (1.92, 2.18), (z, z + 0.03), looks.PALE_WOOD, 0, 0)
        for i in range(12):
            look = (looks.CARDBOARD, looks.WHITE, looks.GREEN, looks.CARDBOARD, looks.BLUE)[(5 * i + level) % 5]
            x = -0.88 + 0.148 * i
            s.box((x, x + 0.12), (1.95, 2.16), (z + 0.03, z + 0.26 + 0.05 * ((i + level) % 3)), look, 0, 0)
    for x, high in ((-0.55, 0.05), (0.1, 0.11), (0.6, 0.03)):
        s.box((x - 0.12, x + 0.12), (1.12, 1.34), (BASE + 0.98, BASE + 0.98 + high), looks.WHITE, 0, 0.004)


def gallery(s):
    s.box((-WIDE - 0.05, WIDE + 0.05), (EDGE, -DEEP + 0.05), (UPPER - 0.24, UPPER), looks.CEMENT, 0, 0.02, 2)
    for i in range(6):
        x = -WIDE + 0.25 + (2 * WIDE - 0.5) * i / 5
        s.box((x - 0.18, x + 0.18), (POSTS - 0.18, POSTS + 0.18), (BASE - 0.02, UPPER - 0.22), CREAM, 0, 0.03, 2)
        s.box((x - 0.24, x + 0.24), (POSTS - 0.24, POSTS + 0.24), (BASE - 0.02, 0.85), BLUE_FOOT, 0, 0.025)
        s.box((x - 0.23, x + 0.23), (POSTS - 0.23, POSTS + 0.23), (UPPER - 0.40, UPPER - 0.23), CREAM, -6, 0.02)
        s.box((x - 0.09, x + 0.09), (POSTS - 0.09, POSTS + 0.09), (UPPER, TOP - 0.1), BLUE, 0, 0.012)
        for way in (-1, 1) if 0 < i < 5 else ((1,) if i == 0 else (-1,)):
            roofs.beam(
                s, *(roofs.Vector(p) for p in ((x, POSTS, TOP - 0.75), (x + way * 0.55, POSTS, TOP - 0.2))),
                roofs.Vector((0, 1, 0)), roofs.Vector((0, 0, 1)), 0.035, 0.09, BLUE,
            )  # fmt: skip
    s.box((-WIDE, WIDE), (POSTS - 0.11, POSTS + 0.11), (TOP - 0.24, TOP - 0.02), BLUE, 0, 0.015)
    a = WIDE - 0.1
    line = [(-a, -DEEP - 0.05, UPPER), (-a, POSTS, UPPER), (a, POSTS, UPPER), (a, -DEEP - 0.05, UPPER)]
    fittings.handrail(s, line, BLUE, 1.0, 2.9, (0.10, 1.0), 0.030)
    for i in range(72):
        x = -a + 0.1 + (2 * a - 0.2) * i / 71
        s.tube([(x, POSTS, UPPER + 0.1), (x, POSTS, UPPER + 1.0)], 0.011, BLUE, 0, 4)
    for x in (-a, a):
        for i in range(9):
            y = POSTS + 0.2 * (i + 0.5)
            s.tube([(x, y, UPPER + 0.1), (x, y, UPPER + 1.0)], 0.011, BLUE, 0, 4)
    with s.at(moved(y=EDGE - 0.02)):
        s.box((-1.95, 1.95), (-0.06, 0.02), (UPPER - 0.86, UPPER + 0.12), BLUE_FOOT, 0, 0.012)
        s.box((-1.88, 1.88), (-0.07, -0.05), (UPPER - 0.79, UPPER + 0.05), looks.WHITE_BOARD, 0, 0.006)
        signs.words(s, "DOUANE", 0, UPPER - 0.37, 0.52, (looks.BLUE[0], "coat"), -0.07, 0.012, 3.2)


def roof(s):
    x = (-WIDE - 0.5, WIDE + 0.5)
    front, rear = -DEEP - 2.75, DEEP + 0.75
    school.gable_roof(s, x, front, rear, RIDGE, TOP + 0.02, RISE, OLD_SHEETS, 1.0, 0.25, 2, 1.8)
    # The two ends under the sheets are shut with plaster, with slits for the air.
    for e, way in ((-WIDE + 0.09, -1), (WIDE - 0.09, 1)):
        z = TOP - 0.02
        line = [(-DEEP, z), (DEEP, z), (DEEP, z + 0.18), (RIDGE, TOP + RISE - 0.16), (-DEEP, z + 0.80)]
        s.loft([[(e + d, y, c) for y, c in line] for d in (-0.08, 0.08)], CREAM)
        with s.at(moved(e + way * 0.08, turn=way * math.pi / 2)):
            for i in range(5):
                z0 = TOP + 0.62 + 0.12 * i
                s.box((way * RIDGE - 0.35, way * RIDGE + 0.35), (-0.02, 0.0), (z0, z0 + 0.06), looks.DARK, 0, 0)
    roofs.gutter(s, x, front - 0.05, TOP - 0.01, 0.07)
    a = -WIDE - 0.2
    roofs.pipe(
        s,
        [(a, front, TOP - 0.1), (a, front + 0.1, TOP - 0.4), (a, POSTS - 0.25, TOP - 0.7), (a, POSTS - 0.25, 0.4)],
        0.045,
    )


def around(s):
    """What people left: benches for those who wait, coolers, lamps, notes and the flag."""
    s.box((-WIDE - 0.4, WIDE + 0.4), (-DEEP - 2.6, DEEP + 0.4), (0.0, BASE), looks.CEMENT, 0, 0.03, 2)
    for i in range(2):
        y = -DEEP - 2.6
        s.box(
            (-1.6, 1.6), (y - 0.32 * (i + 1), y - 0.32 * i + 0.01), (0.0, 0.23 - 0.115 * i), looks.CEMENT, 5 * i, 0.02
        )
    for x in (-6.4, -4.3, 4.3):
        things.bench(s, x, -DEEP - 0.42, BASE, 1.6)
    with s.at(moved(y=-DEEP)):
        fittings.papers(s, 1.75, BASE + 1.7, 5)
        s.box((-2.02, -1.42), (-0.02, 0.0), (BASE + 1.35, BASE + 1.95), looks.WHITE_BOARD, 0, 0.004)
        signs.words(s, "BUREAU 1", -1.72, BASE + 1.75, 0.09, looks.BLUE, -0.02, 0.003, 0.5)
        for x, z in ((-4.3, 2.75), (4.3, 2.75), (0, UPPER + 2.65)):
            fittings.tube_lamp(s, x, -0.03, z, 1.2)
    with s.at(moved(y=DEEP, turn=math.pi)):
        for x, z in ((-3.5, UPPER + 0.75), (3.5, UPPER + 0.75), (0, 1.7)):
            fittings.cooler(s, x, z)
        for x, z in ((-6.6, 2.3), (0.4, 5.4)):
            things.fallen_plaster(s, x, z, 0.5, 0.5)
        fittings.drain(s, 7.2, BASE, TOP)
    for way in (-1, 1):
        with s.at(moved(x=way * WIDE, turn=way * math.pi / 2)):
            fittings.cooler(s, 0, UPPER + 1.2)
            things.fallen_plaster(s, -3.2, 2.5, 0.4, 0.5)
    x, y = WIDE + 1.6, -DEEP - 2.2
    with s.at(moved(x, y)):
        s.turned([(0.32, 0), (0.32, 0.2), (0.27, 0.25), (0.10, 0.27)], looks.CEMENT, 0, 16)
        s.tube([(0, 0, 0.2), (0, 0, 9.55)], 0.06, works.WHITE, 0, 12, 0.04)
        s.turned([(0.02, 9.52), (0.07, 9.55), (0.06, 9.62), (0.01, 9.64)], looks.YELLOW, 0, 10)
        s.tube([(0.075, 0, 1.1), (0.065, 0, 9.4)], 0.007, looks.WHITE, -8, 4)
        police_hut.flag(s, 0.05, 0.0, 9.42, 1.92, 1.25)


def build(s):
    with s.at(moved(-1.53, 1.25)):
        walls(s)
        gallery(s)
        roof(s)
        around(s)
