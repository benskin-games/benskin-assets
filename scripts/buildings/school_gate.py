"""The gate of the lycée: two giant pencils that hold its name, two leaves of steel, and walls that pupils painted."""

import math

from . import boards, grand, looks, signs, things
from .hospital_gate import wall as plain_wall
from .school import BROWN, LEAF, OCHRE
from .solid import mixed, moved

YELLOW = (looks.YELLOW[0], "coat")
CUT_WOOD = (mixed(laterite_dust=0.60, wall_cream=0.34, laterite=0.06), "wood")
STEEL = (LEAF[0], "steel")
HIGH, OUT = 3.6, 2.62


def pencil(s, x):
    """An eraser in a ring of tin, six yellow sides, the cut wood and the blue lead."""
    s.box((x - 0.55, x + 0.55), (-0.55, 0.55), (0.0, 0.22), looks.CEMENT, 0, 0.03, 2)
    with s.at(moved(x, 0, 0, turn=math.pi / 6)):
        s.turned([(0.40, 0.21), (0.44, 0.28), (0.44, 0.64)], (looks.RED[0], "coat"), 0, 24)
        ring = [(0.44, 0.62)]
        for z in (0.70, 0.79, 0.88):
            ring += [(0.465, z), (0.44, z + 0.045)]
        s.turned([*ring, (0.43, 0.98)], looks.TIN, 0, 24)
        s.turned([(0.46, 0.96), (0.46, 5.34)], YELLOW, 0, 6)
        s.turned([(0.455, 5.33), (0.16, 6.22)], CUT_WOOD, 0, 18)
        # The paint ends in waves where the knife cut it.
        for i in range(6):
            a = math.pi / 3 * i + math.pi / 6
            c, d = math.cos(a), math.sin(a)
            r = 0.46 * math.cos(math.pi / 6)
            points = [(-0.23, 5.33), (0.23, 5.33), (0.17, 5.47), (0.0, 5.56), (-0.17, 5.47)]
            rings = []
            for lift in (-0.01, 0.012):
                rings.append(
                    [
                        (c * (r + lift - (z - 5.33) * 0.30) - d * e, d * (r + lift - (z - 5.33) * 0.30) + c * e, z)
                        for e, z in points
                    ]
                )
            s.loft(rings, YELLOW, -4)
        s.turned([(0.165, 6.21), (0.09, 6.40), (0.012, 6.56)], (looks.BLUE[0], "coat"), 0, 18)


def name(s):
    """The curved beam between the pencils."""
    line = [(-2.62 + 5.24 * i / 20, HIGH - 0.05 + 0.62 * math.sin(math.pi * i / 20)) for i in range(21)]
    s.plate([*line, *[(x, z + 0.98) for x, z in line[::-1]]], (-0.16, 0.16), grand.WHITE_WALL)
    for up in (0.0, 0.98):
        s.tube([(x, 0, z + up) for x, z in line], 0.10, (BROWN[0], "coat"), 0, 10)
    for turn in (0.0, math.pi):
        with s.at(moved(turn=turn)), s.at(moved(y=-0.16)):
            text = "LYCÉE CLASSIQUE"
            wide = [{"I": 0.45, "Q": 1.3, "C": 1.1, "U": 1.1, " ": 0.8}.get(letter, 1.0) for letter in text]
            for i, letter in enumerate(text):
                x = -2.1 + 4.2 * (sum(wide[:i]) + wide[i] / 2) / sum(wide)
                z = HIGH + 0.44 + 0.62 * math.sin(math.pi * (x + 2.62) / 5.24)
                lean = -math.atan(0.62 * math.pi / 5.24 * math.cos(math.pi * (x + 2.62) / 5.24))
                if letter != " ":
                    with s.at(moved(x, 0, z, roll=lean)):
                        signs.words(s, letter, 0, 0, 0.36, (looks.BLUE[0], "coat"), 0.0, 0.03)


def leaf(s, way, turn):
    with s.at(moved(way * 2.68, 0.05, 0, turn=turn)):

        def x(a, b):
            return sorted((-way * a, -way * b))

        s.box(x(0.03, OUT), (-0.012, 0.012), (0.16, 1.58), STEEL, -5, 0)
        for z in (0.12, 0.84, 1.55, 2.35):
            s.box(x(0.02, OUT), (-0.04, 0.04), (z, z + 0.07), STEEL, 0, 0.008)
        for a in (0.05, OUT - 0.02):
            s.box(x(a - 0.04, a + 0.04), (-0.045, 0.045), (0.10, 2.45), STEEL, 0, 0.008)
        for i in range(17):
            a = 0.18 + (OUT - 0.33) * i / 16
            top = 2.56 + 0.12 * math.sin(math.pi * i / 16)
            s.tube([(-way * a, 0, 1.60), (-way * a, 0, top - 0.09)], 0.014, STEEL, 0, 6)
            s.tube([(-way * a, 0, top - 0.10), (-way * a, 0, top)], 0.024, STEEL, 5, 6, 0.002)
        for i in range(5):
            a = 0.32 + 0.5 * i
            s.box(x(a - 0.02, a + 0.02), (-0.03, 0.03), (0.19, 1.55), STEEL, -4, 0)
        for z in (0.5, 2.0):
            s.tube([(-way * -0.02, 0, z - 0.08), (-way * -0.02, 0, z + 0.08)], 0.03, looks.IRON, 0, 8)


def pictures(s):
    """What each class painted on the wall: a globe, a book, a ball and three hands of colours."""
    globe = boards.Painter(s, -0.11, -5.3, 1.42)
    globe.coat(boards.disc(0, 0, 0.46), boards.BLACK_PAINT)
    globe.coat(boards.disc(0, 0, 0.44), boards.BLUE_COAT)
    for land in (
        [
            (-0.12, 0.26),
            (0.10, 0.30),
            (0.20, 0.12),
            (0.16, -0.02),
            (0.08, -0.30),
            (0.0, -0.22),
            (-0.02, 0.0),
            (-0.16, 0.06),
        ],
        [(-0.36, 0.14), (-0.26, 0.24), (-0.22, 0.10), (-0.30, -0.02)],
        [(0.26, -0.10), (0.38, -0.06), (0.34, -0.22), (0.26, -0.20)],
    ):
        globe.coat(boards.soft(land), boards.GREEN_COAT)
    book = boards.Painter(s, -0.11, 5.3, 1.40)
    book.coat([(-0.70, -0.32), (0.0, -0.40), (0.70, -0.32), (0.70, 0.30), (0.0, 0.22), (-0.70, 0.30)], boards.RED_COAT)
    for way in (-1, 1):
        page = [(way * 0.02, -0.33), (way * 0.64, -0.26), (way * 0.64, 0.27), (way * 0.02, 0.20)]
        book.coat(page, boards.WHITE_COAT)
        for i in range(4):
            z = 0.12 - 0.11 * i
            book.coat(
                [(way * 0.09, z - 0.012), (way * 0.55, z + 0.03), (way * 0.55, z + 0.052), (way * 0.09, z + 0.012)],
                boards.BLACK_PAINT,
            )
    ball = boards.Painter(s, -0.11, 8.8, 1.42)
    ball.coat(boards.disc(0, 0, 0.36), boards.BLACK_PAINT)
    ball.coat(boards.disc(0, 0, 0.34), boards.WHITE_COAT)
    ball.coat(boards.disc(0, 0, 0.12, 5), boards.BLACK_PAINT)
    for i in range(5):
        a = math.tau * i / 5 + math.pi / 5
        ball.coat(boards.disc(0.27 * math.cos(a), 0.27 * math.sin(a), 0.075, 5), boards.BLACK_PAINT)
    for i, look in enumerate((boards.GREEN_COAT, boards.RED_COAT, boards.YELLOW_COAT)):
        hand = boards.Painter(s, -0.11, -9.35 + 0.62 * i, 1.42)
        hand.coat(boards.slab(-0.26, 0.26, -0.33, 0.33), boards.WHITE_COAT)
        fingers = [(-0.10, -0.20), (0.10, -0.20), (0.13, -0.05), (0.22, 0.05), (0.18, 0.09), (0.10, 0.02)]
        for j in range(4):
            c = 0.085 - 0.055 * j
            long = (0.18, 0.23, 0.22, 0.15)[j]
            fingers += [(c + 0.018, long), (c - 0.012, long + 0.02), (c - 0.022, long - 0.02), (c - 0.026, 0.05)]
        hand.coat(fingers, look)


def wall(s, a, b):
    plain_wall(s, a, b, 2.10, OCHRE, BROWN)


def pillar(s, x, high, half):
    s.box((x - half, x + half), (-half, half), (0.0, high), OCHRE, 0, 0.025, 2)
    e = half + 0.045
    s.box((x - e, x + e), (-e, e), (0.0, 1.0), BROWN, 0, 0.02)
    e = half + 0.10
    s.box((x - e, x + e), (-e, e), (high - 0.02, high + 0.15), looks.CEMENT, 0, 0.03, 2)


def build(s):
    with s.at(moved(y=0.97)):
        for x in (-3.1, 3.1):
            pencil(s, x)
        name(s)
        leaf(s, -1, -1.25)
        leaf(s, 1, 0.0)
        for way in (-1, 1):
            a, b = sorted((way * 3.52, way * 10.6))
            wall(s, a, b)
            pillar(s, way * 10.9, 2.4, 0.27)
            pillar(s, way * 7.1, 2.3, 0.20)
        pictures(s)
        with s.at(moved(y=-0.11)):
            things.fallen_plaster(s, 6.5, 1.0, 0.5, 0.4)
            things.fallen_plaster(s, -6.35, 1.75, 0.6, 0.35)
            things.fallen_plaster(s, -10.0, 1.0, 0.4, 0.3)
