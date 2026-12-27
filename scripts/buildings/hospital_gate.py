"""The gate of the hospital: a beam with its name on two posts, a barrier, the house of the guard, and walls."""

import math

from . import boards, civic, fittings, grand, looks, openings, signs, things, works
from .grand import BLUE_FOOT, BLUE_WOOD, GREEN_SIGN, WHITE_WALL
from .solid import moved

HIGH = 4.9
RED_BAND, WHITE_BAND = works.RED, works.WHITE


def pillar(s, x, high, half):
    s.box((x - half, x + half), (-half, half), (0.0, high), WHITE_WALL, 0, 0.025, 2)
    e = half + 0.045
    s.box((x - e, x + e), (-e, e), (0.0, 1.0), BLUE_FOOT, 0, 0.025)
    e = half + 0.11
    s.box((x - e, x + e), (-e, e), (high - 0.02, high + 0.16), looks.CEMENT, 0, 0.03, 2)


def wall(s, a, b, high=2.10, look=WHITE_WALL, foot=BLUE_FOOT):
    """A wall of blocks under plaster, with a painted foot and a cap with two slopes."""
    s.box((a, b), (-0.11, 0.11), (0.0, high), look, 0, 0.012)
    s.box((a + 0.01, b - 0.01), (-0.135, 0.135), (0.0, 0.75), foot, 0, 0.014)
    side = [(-0.18, high), (0.18, high), (0.18, high + 0.06), (0.0, high + 0.17), (-0.18, high + 0.06)]
    count = max(1, round((b - a) / 1.5))
    for i in range(count):
        c, d = a + (b - a) * i / count, a + (b - a) * (i + 1) / count - 0.005
        s.loft([[(e, y, z) for y, z in side] for e in (c, d)], looks.CEMENT, s.random.uniform(-8, 4))


def beam(s):
    """The beam over the street. Both of its sides carry the name."""
    s.box((-5.3, 5.3), (-0.42, 0.42), (HIGH + 0.14, HIGH + 0.34), looks.CEMENT, 0, 0.03, 2)
    s.box((-5.1, 5.1), (-0.34, 0.34), (HIGH + 0.33, HIGH + 1.62), BLUE_FOOT, 0, 0.02)
    s.box((-5.3, 5.3), (-0.42, 0.42), (HIGH + 1.60, HIGH + 1.78), looks.CEMENT, 0, 0.03, 2)
    for turn in (0.0, math.pi):
        with s.at(moved(turn=turn)), s.at(moved(y=-0.34)):
            signs.words(s, "HÔPITAL DE DISTRICT", 0.55, HIGH + 0.92, 0.60, (looks.WHITE[0], "coat"), 0.0, 0.045, 8.0)
            fittings.cross(s, -4.45, 0, HIGH + 0.97, 0.86, GREEN_SIGN, WHITE_WALL)
            things.fallen_plaster(s, 4.7, HIGH + 0.62, 0.4, 0.4)
    for x in (-3.3, 3.3):
        with s.at(moved(x, 0, HIGH + 0.02)):
            s.turned([(0.02, 0.0), (0.15, 0.01), (0.20, 0.06), (0.17, 0.13)], looks.BULB, 0, 14)


def barrier(s):
    """A pole in red and white that is half up, with a weight of concrete at its other end."""
    s.box((-3.35, -2.95), (-1.35, -0.95), (0.0, 1.05), looks.CEMENT, 0, 0.03, 2)
    s.tube([(-3.15, -1.64, 1.0), (-3.15, -0.9, 1.0)], 0.05, looks.IRON, 0, 10)
    with s.at(moved(-3.15, -1.5, 1.0, roll=-0.62)):
        for i in range(9):
            ends = [(0.02 + 0.66 * i, 0, 0), (0.016 + 0.66 * (i + 1), 0, 0)]
            s.tube(ends, 0.06, RED_BAND if i % 2 == 0 else WHITE_BAND, 0, 10)
        s.box((-1.1, 0.05), (-0.035, 0.035), (-0.045, 0.045), looks.IRON, 0, 0.006)
        s.box((-1.2, -0.79), (-0.14, 0.14), (-0.23, 0.19), looks.CEMENT, 0, 0.025)
        s.tube([(5.85, 0, -0.06), (5.85, 0, -0.75), (5.83, 0.02, -1.4)], 0.008, looks.YELLOW, 0, 4)


def small_door(s):
    """The way for people on foot. Its leaf of bars stands open."""
    with s.at(moved(4.72, turn=1.15 - math.pi * 0)):
        for z in (0.15, 1.1, 2.12):
            s.box((0.03, 1.5), (-0.025, 0.025), (z, z + 0.05), works.BRIGHT_BLUE, 0, 0.006)
        for i in range(12):
            x = 0.05 + 1.43 * i / 11
            s.tube([(x, 0, 0.14), (x, 0, 2.30)], 0.013, works.BRIGHT_BLUE, 0, 6)
        s.box((0.06, 1.46), (-0.008, 0.008), (0.18, 1.1), works.BRIGHT_BLUE, -6, 0)


def lodge(s):
    """The house of the guard, with a window on the street and a chair beside its door."""
    x, y = (7.0, 10.0), (-1.3, 1.5)
    s.box((x[0] - 0.2, x[1] + 0.2), (y[0] - 0.25, y[1] + 0.25), (0.0, 0.2), looks.FLOOR, 0, 0.02)
    front = [
        civic.blades(8.0, 1.15, 1.35, 1.05, looks.WHITE_PAINT, True),
        civic.door(9.35, 0.2, 0.9, 2.1, BLUE_WOOD, open_=0.5),
    ]
    sides = {
        "front": front,
        "left": [civic.panes(-0.2, 1.2, 1.2, 1.0, looks.WHITE_PAINT, 2, True)],
        "right": [civic.panes(0.2, 1.2, 1.2, 1.0, looks.WHITE_PAINT, 2, True)],
        "back": [civic.blades(-7.7, 1.5, 0.8, 0.6, looks.WHITE_PAINT, True)],
    }
    civic.hull(s, x, y, (0.12, 2.95), WHITE_WALL, sides, BLUE_FOOT, 1.0)
    s.box((x[0] - 0.45, x[1] + 0.45), (y[0] - 0.55, y[1] + 0.45), (2.93, 3.11), looks.CEMENT, 0, 0.04, 2)
    with s.at(moved(y=y[1], turn=math.pi)):
        fittings.cooler(s, -9.1, 1.7, 1.2)
    with s.at(moved(y=y[0])):
        signs.sign_small(s, 8.0, 2.42, 1.1, 0.32, looks.WHITE_BOARD, "GARDIEN", looks.BLUE)
        things.lamp(s, 8.82, 2.25)


def prices(s):
    """The rules of the house and its prices, painted on a board."""
    s.box((-8.46, -6.14), (-0.17, -0.09), (0.88, 2.02), looks.WOOD, 0, 0.01)
    s.box((-8.38, -6.22), (-0.185, -0.10), (0.95, 1.95), looks.WHITE_BOARD, 0, 0.005)
    with s.at(moved(y=-0.185)):
        signs.words(s, "VISITES", -7.3, 1.80, 0.13, looks.BLUE, 0.0, 0.004)
        for i, text in enumerate(("6H - 8H   12H - 14H", "CARNET OBLIGATOIRE", "MOTOS AU PAS", "SILENCE")):
            signs.words(s, text, -7.3, 1.56 - 0.155 * i, 0.085, looks.DARK, 0.0, 0.003, 1.95)
    with s.at(moved(y=-0.11)):
        fittings.papers(s, -11.0, 1.35, 5)


def gate(s):
    with s.at(moved(y=-0.05)):
        for x in (-4.2, 4.2):
            pillar(s, x, HIGH, 0.45)
        beam(s)
        barrier(s)
        pillar(s, 6.5, 2.9, 0.28)
        small_door(s)
        lodge(s)
        for a, b in ((10.02, 14.0), (-9.14, -4.68), (-13.94, -9.66)):
            wall(s, a, b)
        for x in (14.2, -9.4, -14.2):
            pillar(s, x, 2.35, 0.24)
        prices(s)
        with s.at(moved(y=-0.11)):
            for x, z, w, h in ((-5.4, 1.55, 0.6, 0.5), (12.6, 1.5, 0.8, 0.5), (-12.9, 1.75, 0.6, 0.4)):
                things.fallen_plaster(s, x, z, w, h)
        for x in (-4.2, 4.2):
            boards.foot(s, x + 0.62, -0.62, 0.16)
        openings.ring(s, -3.15, -1.62, 1.35, 0.05, 0.01, looks.IRON, 10)
        grand.lines(s, [(-4.2, 0.46, HIGH - 0.4), (4.2, 0.46, HIGH - 0.3), (8.5, 0.6, 3.15)], 0.12)
