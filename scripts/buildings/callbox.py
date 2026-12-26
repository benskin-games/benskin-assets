"""The yellow box on four legs where people buy credit and make a call."""

import math

from . import courses, goods, looks, openings, signs, things
from .plank_shop import telephone
from .solid import moved

LEFT, RIGHT, FRONT, BACK = -0.88, 0.62, -0.29, 0.86
FOOT, LEDGE, HIGH = 0.18, 1.02, 2.12
YELLOW = looks.YELLOW_PAINT
MIDDLE = (LEFT + RIGHT) / 2


def box(s):
    for x in (LEFT + 0.045, RIGHT - 0.045):
        for y in (FRONT + 0.045, BACK - 0.045):
            s.box((x - 0.038, x + 0.038), (y - 0.038, y + 0.038), (0.0, HIGH), YELLOW, -6, 0.006)
    s.box((LEFT + 0.03, RIGHT - 0.03), (FRONT + 0.03, BACK - 0.03), (FOOT, FOOT + 0.03), looks.OLD_WOOD, 0, 0.004)
    with s.at(moved(y=FRONT)):
        courses.upright(s, (LEFT, RIGHT), (FOOT, LEDGE), YELLOW, wide=0.19, thick=0.018)
        s.box((LEFT - 0.006, RIGHT + 0.006), (-0.016, -0.004), (FOOT + 0.04, FOOT + 0.20), looks.BLUE_PAINT, 0, 0.003)
        posters(s)
    for way, side in ((-1, LEFT), (1, RIGHT)):
        with s.at(moved(x=side, turn=way * math.pi / 2)):
            ends = sorted((way * FRONT, way * BACK))
            courses.upright(s, ends, (FOOT, HIGH - 0.01), YELLOW, wide=0.19, thick=0.018)
            s.box((ends[0], ends[1]), (-0.016, -0.004), (FOOT + 0.04, FOOT + 0.20), looks.BLUE_PAINT, 0, 0.003)
            s.box((ends[0] + 0.05, ends[1] - 0.05), (0.019, 0.030), (FOOT + 0.02, HIGH - 0.02), YELLOW, -22, 0)
            signs.words(s, "CALL BOX", way * 0.30, 1.40, 0.15, looks.BLUE, -0.004, 0.003, 0.95)
    with s.at(moved(y=BACK, turn=math.pi)):
        courses.upright(s, (-RIGHT, -LEFT), (FOOT, HIGH - 0.01), YELLOW, wide=0.19, thick=0.018)
        s.box((-RIGHT + 0.05, -LEFT - 0.05), (0.019, 0.030), (FOOT + 0.02, HIGH - 0.02), YELLOW, -22, 0)
        for z in (0.42, 1.62):
            s.box((-RIGHT + 0.03, -LEFT - 0.03), (-0.024, -0.004), (z, z + 0.07), YELLOW, -8, 0.004)


def posters(s):
    """Printed sheets on the front, a little torn and not quite straight."""
    for x, board, ink, big, small, turn in (
        (-0.55, looks.RUBBER, looks.RED, "100", "UNITÉS", 0.02),
        (-0.13, looks.WHITE, looks.BLUE, "24/7", "TRANSFERT", -0.015),
        (0.29, looks.BLUE, looks.WHITE, "SIM", "ICI", 0.03),
    ):
        with s.at(moved(x, -0.006, 0.68, roll=turn)):
            s.box((-0.165, 0.165), (-0.003, 0.002), (-0.195, 0.195), board, 0, 0)
            s.box((-0.135, 0.135), (-0.0045, 0.0), (-0.165, -0.085), ink, 0, 0)
            signs.words(s, small, 0, -0.125, 0.042, board, -0.0045, 0.0015, 0.24)
            signs.words(s, big, 0, 0.05, 0.12, ink, -0.003, 0.0015, 0.27)
            for a in (-0.15, 0.15):
                s.box((a - 0.006, a + 0.006), (-0.006, 0), (0.176, 0.186), looks.IRON, 0, 0)


def ledge(s):
    s.box((LEFT - 0.05, RIGHT + 0.05), (-0.57, -0.13), (LEDGE, LEDGE + 0.045), looks.WOOD, 6, 0.010, 2)
    s.box((LEFT + 0.03, RIGHT - 0.03), (-0.14, BACK - 0.03), (LEDGE, LEDGE + 0.02), looks.WOOD, -14, 0.003)
    for x in (LEFT + 0.12, RIGHT - 0.12):
        s.tube([(x, FRONT - 0.005, 0.80), (x, -0.42, 0.93), (x, -0.52, LEDGE)], 0.011, looks.IRON, 0, 7)
    top = LEDGE + 0.045
    telephone(s, -0.67, -0.40, top, 0.25)
    telephone(s, -0.50, -0.42, top, -0.1)
    goods.jar(s, -0.27, -0.36, top, looks.RED, 0.068, 0.17, looks.YELLOW)
    goods.jar(s, -0.10, -0.37, top, looks.WHITE, 0.068, 0.17, looks.GREEN)
    s.box((0.08, 0.40), (-0.50, -0.28), (top, top + 0.035), looks.WOOD, 8, 0.004)
    for i in range(8):
        with s.at(moved(0.12 + 0.034 * i, -0.39, top + 0.037, turn=0.06 * (i % 3 - 1), roll=-0.25)):
            s.box((-0.022, 0.022), (-0.075, 0.075), (0.0, 0.003), goods.PRINTS[i % 6], 0, 0)
    book(s, 0.51, -0.36, top)


def book(s, x, y, z):
    """The notebook where the trader writes each call, with its pen."""
    with s.at(moved(x, y, z, turn=-0.3)):
        for way in (-1, 1):
            s.box(sorted((way * 0.002, way * 0.085)), (-0.06, 0.06), (0.0, 0.008), looks.WHITE, 0, 0.002)
        for i in range(6):
            s.box((0.012, 0.075), (-0.045 + 0.017 * i, -0.042 + 0.017 * i), (0.008, 0.0088), looks.BLUE, 0, 0)
        s.tube([(-0.06, -0.04, 0.012), (-0.01, 0.04, 0.012)], 0.0035, looks.BLUE, 0, 6)


def inside(s):
    shelf = 1.54
    s.box((LEFT + 0.05, RIGHT - 0.05), (0.62, BACK - 0.03), (shelf - 0.025, shelf), looks.PALE_WOOD, 0, 0.004)
    goods.shelf_of_goods(s, (LEFT + 0.07, RIGHT - 0.07), 0.74, shelf, 0.34, 3)
    s.box((LEFT + 0.05, RIGHT - 0.05), (0.55, BACK - 0.03), (1.20, 1.222), looks.PALE_WOOD, -5, 0.004)
    goods.shelf_of_goods(s, (LEFT + 0.07, RIGHT - 0.07), 0.70, 1.222, 0.26, 1)
    s.tube([(LEFT + 0.03, -0.20, 2.03), (RIGHT - 0.03, -0.20, 2.03)], 0.005, looks.IRON, 0, 5)
    for i, x in enumerate((-0.80, -0.72, -0.64, 0.38, 0.46, 0.54)):
        goods.sachets(s, x, -0.20, 2.03, 4 + i % 3, goods.PRINTS[(2 * i + 1) % 6])
    things.bulb(s, 0.22, -0.02, 1.87, 0.20)


def roof(s):
    s.box((LEFT - 0.10, RIGHT + 0.10), (FRONT - 0.11, BACK + 0.10), (HIGH, HIGH + 0.05), YELLOW, 0, 0.008)
    s.box((LEFT - 0.11, RIGHT + 0.11), (FRONT - 0.12, BACK + 0.11), (HIGH + 0.05, HIGH + 0.062), looks.ZINC, 0, 0.003)
    with s.at(moved(MIDDLE, FRONT - 0.005, HIGH - 0.012, tilt=0.17)):
        half = (RIGHT - LEFT) / 2
        s.box((-half, half), (-0.66, 0.0), (-0.018, 0.0), YELLOW, 6, 0.004)
        for y in (-0.58, -0.08):
            s.box((-half + 0.03, half - 0.03), (y - 0.03, y + 0.03), (-0.036, -0.018), YELLOW, -8, 0.004)
    for x in (LEFT + 0.07, RIGHT - 0.07):
        s.tube([(x, FRONT - 0.01, 1.56), (x, -0.60, 1.80), (x, -0.88, 1.98)], 0.008, looks.IRON, 0, 6)
    with s.at(moved(y=-0.245)):
        signs.sign(
            s, MIDDLE, 2.20, 1.74, 0.48, looks.BLUE_PAINT, "CALL BOX", looks.WHITE, looks.WHITE_PAINT, looks.RUBBER
        )
    for x in (-0.75, 0.49):
        s.box((x - 0.018, x + 0.018), (-0.243, -0.21), (2.16, 2.62), looks.OLD_WOOD, 0, 0.003)
        s.tube([(x, -0.22, 2.55), (x, 0.10, 2.35), (x, 0.38, 2.18)], 0.007, looks.IRON, 0, 5)


def stool(s, x, y):
    """A stool cast in one piece of plastic."""
    with s.at(moved(x, y)):
        s.turned(
            [(0.150, 0.0), (0.156, 0.008), (0.128, 0.36), (0.140, 0.40), (0.134, 0.418), (0.110, 0.420), (0.05, 0.414)],
            looks.BLUE,
            0,
            28,
        )
        for i in range(8):
            a = 2 * math.pi * i / 8
            with s.at(moved(0.138 * math.cos(a), 0.138 * math.sin(a), 0.0, turn=a)):
                s.box((-0.004, 0.009), (-0.012, 0.012), (0.05, 0.33), looks.BLUE, -8, 0.003)


def build(s):
    box(s)
    ledge(s)
    inside(s)
    roof(s)
    stool(s, 0.855, -0.465)
    openings.ring(s, RIGHT + 0.012, 0.70, 1.02, 0.024, 0.005, looks.IRON)
