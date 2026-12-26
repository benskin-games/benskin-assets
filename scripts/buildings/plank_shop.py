"""The shop of painted planks that sells credit for telephones, with a flap that stands open."""

import math

from mathutils import Vector

from . import courses, goods, looks, openings, roofs, signs, things
from .solid import moved

LEFT, RIGHT, FRONT, BACK, FLOOR = -2.19, 2.20, -1.38, 1.88, 0.22
OPEN, DOOR = (-1.79, 0.60, 1.05, 2.22), (1.00, 1.80, FLOOR, 2.26)
DEEP = 1.30
BLUE = [looks.BLUE_PAINT, looks.BLUE_PAINT, looks.BLUE_PAINT]
PLANKS = (looks.WOOD[0] * 0.86, "wood")


class Lean:
    """The top of a side wall, below a roof that falls towards the back."""

    bends = ()

    def __init__(self, way):
        self.way = way

    def __call__(self, x):
        return 2.715 - (self.way * x - FRONT) * 0.094


def walls(s):
    s.box((LEFT, RIGHT + 0.01), (-1.55, 1.90), (0.0, FLOOR), looks.FLOOR, 0, 0.02, 2)
    with s.at(moved(y=FRONT)):
        courses.upright(s, (LEFT, RIGHT), (FLOOR, 2.70), BLUE, [OPEN, DOOR])
        s.wall((LEFT + 0.03, RIGHT - 0.03), (FLOOR, 2.66), (0.032, 0.07), looks.DARK, [OPEN, DOOR], round_=0.001)
        a, b, low, high = OPEN
        room = PLANKS
        openings.room(s, (a + b) / 2, low, b - a, high - low, DEEP - 0.07, room, 0.07)
        for x in (a + 0.02, b - 0.02):
            s.box((x - 0.022, x + 0.022), (-0.006, 0.075), (low, high), looks.BLUE_PAINT, -5, 0.004)
        s.box((a, b), (-0.006, 0.075), (high - 0.05, high), looks.BLUE_PAINT, -5, 0.004)
        inside(s)
        openings.room(s, 1.40, FLOOR, 0.80, 2.04, 0.2, looks.DARK, 0.07)
        with s.at(moved(DOOR[0] + 0.012, -0.012, FLOOR + 0.015)):
            courses.plank_leaf(s, 0.776, 2.01, looks.WHITE_PAINT, (0.12, 0.50, 0.88), 0.19)
        s.box((1.70, 1.76), (-0.034, -0.026), (1.18, 1.30), looks.IRON, 0, 0.002)
        openings.ring(s, 1.73, -0.045, 1.19, 0.026, 0.006, looks.IRON)
        with s.at(moved(y=-0.030)):
            signs.sign_small(s, 1.36, 1.50, 0.34, 0.26, looks.RED_PAINT, "RECHARGE\nICI", looks.WHITE)
        flap(s)
        ledge(s)
        things.lamp(s, 2.02, 2.10)
    for way, side in ((-1, LEFT), (1, RIGHT)):
        with s.at(moved(x=side, turn=way * math.pi / 2)):
            ends = sorted((way * FRONT, way * BACK))
            hole = openings.hole(way * 0.55, 1.45, 0.62, 0.52)
            courses.upright(s, ends, (FLOOR, 2.60), BLUE, [hole], Lean(way))
            s.wall(
                (ends[0] + 0.04, ends[1] - 0.04),
                (FLOOR, 2.3),
                (0.032, 0.06),
                looks.DARK,
                [hole],
                Lean(way),
                round_=0.001,
            )
            openings.room(s, way * 0.55, 1.45, 0.62, 0.52, 0.25, looks.DARK, 0.06)
            openings.frame(s, way * 0.55, 1.45, 0.62, 0.52, looks.WHITE_PAINT, 0.045, 0.012, 0.05)
            openings.bars(s, way * 0.55, 1.45, 0.62, 0.52, 4)
    with s.at(moved(y=BACK, turn=math.pi)):
        courses.upright(s, (-RIGHT, -LEFT), (FLOOR, 2.40), BLUE)
        s.wall((-RIGHT + 0.03, -LEFT - 0.03), (FLOOR, 2.38), (0.032, 0.06), looks.DARK, round_=0.001)
        for z in (0.55, 1.95):
            s.box((-RIGHT + 0.06, -LEFT - 0.06), (-0.026, -0.004), (z, z + 0.09), looks.BLUE_PAINT, -8, 0.004)


def flap(s):
    """The shutter hangs at its upper edge, and two sticks hold it open."""
    a, b, _, high = OPEN
    top, low = Vector((0, -0.015, high + 0.24)), Vector((0, -0.80, high + 0.035))
    way, side = (low - top).normalized(), Vector((1, 0, 0))
    up = Vector((0, way.z, -way.y))
    count = 9
    step = (b - a + 0.06) / count
    for i in range(count):
        c, d = a - 0.03 + step * i + 0.002, a - 0.03 + step * (i + 1) - 0.002
        long = (low - top).length + s.random.uniform(-0.012, 0.012)
        rows = []
        for t in (0.0, long):
            p = top + way * t
            rows.append([p + side * e + up * h for e, h in ((c, 0), (d, 0), (d, 0.02), (c, 0.02))])
        s.loft(rows, looks.WHITE_PAINT)
    for t in (0.10, 0.66):
        p, q = top + way * t, top + way * (t + 0.08)
        s.loft(
            [[(x, *(e + up * h).yz) for e, h in ((p, 0), (q, 0), (q, -0.02), (p, -0.02))] for x in (a, b)],
            looks.WHITE_PAINT,
            -8,
        )
    for x in (a + 0.10, b - 0.10):
        s.tube([(x, -0.01, 1.62), (x + 0.004, -0.36, 1.95), (x, -0.70, high + 0.045)], 0.013, looks.OLD_WOOD, 0, 7)
        s.box((x - 0.03, x + 0.03), (-0.03, 0.0), (high + 0.18, high + 0.26), looks.IRON, 0, 0.003)


def ledge(s):
    a, b, low, _ = OPEN
    s.box((a - 0.05, b + 0.06), (-0.35, 0.15), (low, low + 0.05), looks.WOOD, 5, 0.012, 2)
    for x in (a + 0.2, (a + b) / 2, b - 0.2):
        s.loft(
            [
                [(x + e, 0.0, low - 0.26), (x + e, 0.0, low), (x + e, -0.28, low), (x + e, -0.28, low - 0.03)]
                for e in (-0.018, 0.018)
            ],
            looks.OLD_WOOD,
        )
    top = low + 0.05
    for i, (look, cap) in enumerate(
        ((looks.RED, looks.WHITE), (looks.YELLOW, looks.RED), (looks.ORANGE, looks.WHITE)) * 2
    ):
        goods.bottle(s, -1.62 + 0.105 * i, -0.18 - 0.05 * (i % 2), top, 0.038, 0.29, look, cap)
    goods.jar(s, -0.80, -0.15, top, looks.WHITE, 0.085, 0.21, looks.BLUE)
    goods.jar(s, -0.59, -0.17, top, looks.GREEN, 0.085, 0.21, looks.YELLOW)
    telephone(s, -0.20, -0.18, top, 0.3)
    telephone(s, 0.02, -0.21, top, -0.2)
    s.box((0.22, 0.44), (-0.27, -0.12), (top, top + 0.03), looks.WHITE, 0, 0.003)
    for i in range(6):
        with s.at(moved(0.265 + 0.027 * i, -0.195, top + 0.03, turn=0.1 * (i % 3))):
            s.box((-0.024, 0.024), (-0.05, 0.05), (0.002 * i, 0.002 * i + 0.0018), goods.PRINTS[i], 0, 0)


def telephone(s, x, y, z, turn):
    """A plain telephone with buttons, on its charger."""
    with s.at(moved(x, y, z, turn=turn)):
        s.box((-0.030, 0.030), (-0.065, 0.065), (0.0, 0.017), looks.RUBBER, 6, 0.006, 2)
        s.box((-0.022, 0.022), (0.012, 0.050), (0.0165, 0.0185), looks.GLASS, 30, 0)
        for i in range(12):
            a, b = -0.016 + 0.016 * (i % 3), -0.048 + 0.014 * (i // 3)
            s.box((a - 0.006, a + 0.006), (b - 0.004, b + 0.004), (0.0165, 0.0195), looks.WHITE, 0, 0)
        s.tube([(0, 0.064, 0.008), (0.03, 0.12, 0.004), (0.10, 0.16, 0.004)], 0.0022, looks.RUBBER, 0, 4)


def inside(s):
    a, b, low, high = OPEN
    for i, up in enumerate((0.18, 0.60)):
        s.box((a + 0.02, b - 0.02), (DEEP - 0.27, DEEP - 0.01), (low + up - 0.025, low + up), looks.PALE_WOOD, 0, 0.004)
        goods.shelf_of_goods(s, (a + 0.05, b - 0.05), DEEP - 0.15, low + up, 0.36, i + 2)
    for i, x in enumerate((-1.68, -1.59, -1.50, 0.33, 0.42, 0.51)):
        goods.sachets(s, x, 0.05, high - 0.055, 4 + i % 3, goods.PRINTS[(i + 1) % 6])
    things.bulb(s, -0.60, 0.45, high - 0.40, 0.38)


def roof(s):
    slope = roofs.Slope((-2.52, 2.52), (2.17, 2.545), (-2.14, 2.935))
    roofs.sheets(s, slope)
    roofs.timber(s, slope, every=1.0)
    roofs.nails(s, slope, (0.14, slope.long * 0.5, slope.long - 0.16))
    roofs.fascia(s, (-2.49, 2.49), 2.14, 2.52, 0.10)
    for x in (-2.50, 2.50):
        roofs.beam(
            s, slope.at(x, 0.02, -0.02), slope.at(x, slope.long, -0.02), Vector((1, 0, 0)), slope.up, 0.012, 0.12
        )
    for x, along, kind in ((-1.5, 1.4, "tyre"), (1.0, 2.2, "stone"), (1.9, 0.9, "stone")):
        roofs.weight(s, slope, x, along, kind)
    with s.at(moved(y=-1.88)):
        signs.sign(s, 0.01, 2.90, 3.70, 0.62, looks.YELLOW_PAINT, "CRÉDIT", looks.RUBBER, looks.RED_PAINT, looks.WHITE)
    for x in (-1.59, 1.61):
        s.box((x - 0.025, x + 0.025), (-1.876, -1.83), (2.74, 3.50), looks.OLD_WOOD, 0, 0.004)


def build(s):
    walls(s)
    roof(s)
    things.bench(s, 1.36, -1.85, 0.0, 1.2, 0.28)
    things.crate(s, -1.61, -1.92, 0.0, looks.YELLOW, bottles=True)
    things.crate(s, -1.61, -1.92, 0.262, looks.RED, bottles=True)
