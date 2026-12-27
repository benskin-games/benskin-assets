"""The two cranes of the port: the blue one that empties ships and the red one on tyres over the stacks."""

import math

from . import fittings, looks, signs, works
from .port_parts import (
    BLACK,
    BLUE,
    LETTERS,
    RED,
    STEEL,
    WHITE,
    YELLOW,
    beam,
    floodlight,
    girder,
    spreader,
    stairs,
    striped,
    waves,
    wheel,
)
from .solid import moved

LOW, TOP = 11.0, 23.0
SEA, LAND = -26.5, 25.0
X = (1, 0, 0)
Y = (0, 1, 0)


def rail(s, points, look=YELLOW, every=2.4):
    fittings.handrail(s, points, look, 1.05, every, (0.52, 1.0), 0.022)


def legs(s):
    for x in (-6.5, 6.5):
        for y in (0, 15):
            wide = (1.15, 1.20) if y == 0 else (1.0, 1.05)
            girder(s, (x, y, 1.9), (x, y, TOP), *wide, BLUE, Y, 5.3)
            beam(s, (x - 2.3, y, 1.82), (x + 2.3, y, 1.82), 0.80, 0.55, BLUE)
            for q in (-1.55, 1.55):
                bogie(s, x + q, y)
            for way in (-1, 1):
                a, b = sorted((x + way * 2.77, x + way * 3.13))
                striped(s, (a, b), (y - 0.30, y + 0.30), (0.62, 1.10), 4, flat=True)
        girder(s, (x, 0.55, LOW), (x, 14.5, LOW), 0.95, 1.35, BLUE)
        girder(s, (x, 0.6, TOP - 0.8), (x, 14.5, TOP - 0.8), 0.80, 1.20, BLUE)
        beam(s, (x, 0.7, LOW + 0.7), (x, 14.4, TOP - 1.5), 0.42, 0.42, BLUE)
        girder(s, (x, 0.5, TOP + 0.2), (x * 0.36, 3.2, 35.2), 0.72, 0.72, BLUE, Y)
        girder(s, (x, 14.8, TOP + 0.2), (x * 0.36, 3.9, 35.0), 0.42, 0.42, BLUE)
    for y in (0, 15):
        girder(s, (-5.9, y, LOW), (5.9, y, LOW), 1.0, 1.5, BLUE)
        girder(s, (-6.0, y, TOP - 0.75), (6.0, y, TOP - 0.75), 1.0, 1.4, BLUE)
        for x in (-3.8, 0.0, 3.8):
            floodlight(s, x, y - 0.66 if y == 0 else y + 0.66, LOW - 0.5, 0 if y == 0 else math.pi, 1.4)
    beam(s, (-2.9, 3.5, 35.2), (2.9, 3.5, 35.2), 0.9, 0.9, BLUE)
    beam(s, (-4.2, 2.2, 30.3), (4.2, 2.2, 30.3), 0.42, 0.42, BLUE)


def bogie(s, x, y):
    """A truck with two iron wheels on the rail."""
    beam(s, (x - 1.15, y, 0.92), (x + 1.15, y, 0.92), 0.62, 0.66, RED, soft=0.06)
    s.box((x - 0.35, x + 0.35), (y - 0.36, y + 0.36), (1.25, 1.64), BLUE, -5, 0.02)
    for way in (-1, 1):
        s.tube([(x, y + way * 0.34, 1.02), (x, y + way * 0.42, 1.02)], 0.13, looks.IRON, 0, 10)
        for w in (-0.68, 0.68):
            s.tube([(x + w, y + way * 0.30, 0.44), (x + w, y + way * 0.37, 0.44)], 0.09, looks.IRON, 4, 8)
    for w in (-0.68, 0.68):
        with s.at(moved(x + w, y, 0.44, tilt=math.pi / 2)):
            s.turned(
                [(0.36, -0.16), (0.435, -0.15), (0.40, -0.10), (0.40, 0.10), (0.435, 0.15), (0.36, 0.16)],
                looks.RUSTY,
                0,
                16,
            )


def boom(s):
    """The two girders over the ship and over the quay, with their walks and the bars that hold them."""
    z = TOP + 0.85
    for x in (-2.35, 2.35):
        girder(s, (x, SEA, z), (x, LAND, z), 0.80, 1.55, BLUE, piece=5.7)
        s.box((x - 0.09, x + 0.09), (SEA + 0.6, LAND - 0.6), (TOP + 1.62, TOP + 1.76), looks.RUSTY, 0, 0)
        for y, z0, y0 in ((-10.6, 35.4, 3.2), (-23.2, 35.5, 3.1), (22.6, 35.4, 3.8)):
            s.tube([(x * 0.98, y0, z0), (x, y, TOP + 1.9)], 0.13, BLUE, 0, 10)
            for e in (-0.17, 0.17):
                s.box((x + e - 0.03, x + e + 0.03), (y - 0.35, y + 0.35), (TOP + 1.6, TOP + 2.15), RED, 0, 0.01)
            s.tube([(x - 0.25, y, TOP + 1.95), (x + 0.25, y, TOP + 1.95)], 0.07, looks.IRON, 0, 8)
        way = 1 if x > 0 else -1
        a, b = sorted((x + way * 0.46, x + way * 1.30))
        s.box((a, b), (SEA + 0.2, LAND - 0.4), (TOP + 0.52, TOP + 0.56), STEEL, 0, 0)
        rail(s, [(x + way * 1.26, SEA + 0.3, TOP + 0.56), (x + way * 1.26, LAND - 0.5, TOP + 0.56)], every=2.9)
        for i in range(12):
            y = SEA + 1 + i * 4.45
            beam(s, (x + way * 0.40, y, TOP + 0.45), (x + way * 1.28, y, TOP + 0.45), 0.09, 0.14, BLUE)
        for y in (-22.0, -8.0, 20.0):
            floodlight(s, x + way * 1.0, y, TOP + 0.35, 0.0, 1.3)
    for y in (SEA + 0.35, -18.5, -6.5, 19.5, LAND - 0.35):
        beam(s, (-1.94, y, TOP + 0.8), (1.94, y, TOP + 0.8), 0.6, 0.8, BLUE)
    for a, b in ((-26, -18.7), (-18.3, -6.7), (-6.3, -0.8)):
        beam(s, (-1.9, a, TOP + 1.3), (1.9, b, TOP + 1.3), 0.16, 0.16, BLUE)
        beam(s, (1.9, a, TOP + 1.1), (-1.9, b, TOP + 1.1), 0.12, 0.12, BLUE)
    striped(s, (-2.35, 2.35), (SEA - 0.32, SEA - 0.03), (TOP + 0.35, TOP + 1.35), 10)
    with s.at(moved(y=SEA - 0.32)):
        s.box((-0.85, 0.85), (-0.03, 0.0), (TOP + 0.42, TOP + 1.28), WHITE, 0, 0.01)
        signs.words(s, "40 T", 0, TOP + 0.85, 0.58, (looks.DARK[0], "coat"), -0.03, 0.006, 1.5)
    # The ropes of the trolley run over the whole boom, and its cable hangs in loops.
    for x in (-0.5, 0.5):
        s.tube([(x, SEA + 0.5, TOP + 0.75), (x, 11.2, TOP + 2.4)], 0.018, looks.IRON, -10, 5)
    line = [(-1.72, -11.0 + 0.42 * i, TOP + 0.1 - 0.85 * abs(math.sin(math.pi * i / 6))) for i in range(43)]
    s.tube(line, 0.035, BLACK, 0, 5)


def machine_house(s):
    """The house of the winches at the land side, in folded white sheets."""
    low, high = TOP + 1.78, TOP + 5.30
    x, y = 3.3, (11.2, 19.0)
    s.box((-x + 0.02, x - 0.02), (y[0] + 0.05, y[1] - 0.05), (low, low + 0.2), BLUE, 0, 0.02)
    for place, wide in (
        (moved(0, y[0]), (-x, x)), (moved(0, y[1], turn=math.pi), (-x, x)),
        (moved(x, 0, turn=math.pi / 2), y), (moved(-x, 0, turn=-math.pi / 2), (-y[1], -y[0])),
    ):  # fmt: skip
        with s.at(place):
            waves(s, wide, (low + 0.1, high), WHITE, 0.035, 0.34)
    s.box((-3.42, 3.42), (11.08, 19.12), (high, high + 0.16), BLUE, 0, 0.03)
    for way in (-1, 1):
        with s.at(moved(way * x, turn=way * math.pi / 2)):
            for y0 in (12.4, 17.8):
                a = way * y0
                s.box((a - 0.60, a + 0.60), (-0.06, 0.0), (TOP + 3.35, TOP + 4.55), BLUE, 0, 0.012)
                s.box((a - 0.53, a + 0.53), (-0.065, -0.05), (TOP + 3.42, TOP + 4.48), looks.DARK, 0, 0)
                for i in range(7):
                    z = TOP + 3.44 + 0.15 * i
                    s.box((a - 0.53, a + 0.53), (-0.10, -0.06), (z, z + 0.035), WHITE, -5, 0)
            s.box((way * 15.1 - 1.9, way * 15.1 + 1.9), (-0.03, 0.0), (TOP + 2.25, TOP + 3.1), BLUE, 0, 0.01)
            signs.words(s, "PORT AUTONOME", way * 15.1, TOP + 2.67, 0.46, LETTERS, -0.03, 0.006, 3.5)
    with s.at(moved(y=11.2)):
        s.box((-0.5, 0.5), (-0.06, 0.0), (TOP + 1.95, TOP + 4.1), BLUE, -6, 0.015)
        s.box((-0.25, 0.25), (-0.07, -0.05), (TOP + 3.3, TOP + 3.8), looks.GLASS, 0, 0)
        s.tube([(0.36, -0.10, TOP + 2.9), (0.36, -0.10, TOP + 3.15)], 0.016, looks.IRON, 0, 5)
    top = high + 0.17
    rail(s, [(-3.3, 11.2, top), (3.3, 11.2, top), (3.3, 19.0, top), (-3.3, 19.0, top), (-3.3, 11.2, top)])
    for y0 in (13.4, 16.8):
        works.turbine(s, 0.0, y0, top + 0.1, 0.34)


def trolley(s):
    """The trolley with its cabin of glass, and the container that it carries."""
    y = -13.5
    s.box((-2.0, 2.0), (y - 2.2, y + 2.2), (TOP - 0.30, TOP + 0.02), RED, 0, 0.03)
    s.box((-1.5, 1.5), (y - 1.3, y + 1.3), (TOP + 0.02, TOP + 0.62), RED, -6, 0.04)
    for a in (-1.72, 1.72):
        for b in (-1.8, 1.8):
            s.tube([(a - 0.12, y + b, TOP + 0.2), (a + 0.12, y + b, TOP + 0.2)], 0.2, looks.RUSTY, 0, 12)
    c = y + 3.6
    beam(s, (0, y + 2.1, TOP - 0.15), (0, c + 1.1, TOP - 0.15), 1.6, 0.26, RED)
    cabin(s, 0, c, TOP - 2.95, 2.62)
    spreader(s, 0, y, 14.2, TOP - 0.31, 12.19, "red", "ASHIA")


def cabin(s, x, y, z, high, wide=1.1, deep=1.2):
    """The place of the driver: glass to the front, to the sides and in the floor."""
    s.box((x - wide, x + wide), (y - deep, y + deep), (z, z + 0.16), WHITE, 0, 0.02)
    s.box((x - wide, x + wide), (y - deep, y + deep), (z + high - 0.3, z + high), WHITE, 0, 0.03)
    s.box((x - wide, x + wide), (y + 0.35, y + deep), (z + 0.16, z + high - 0.3), WHITE, -3, 0.02)
    for a in (-wide, wide - 0.08):
        s.box((x + a, x + a + 0.08), (y - deep, y - deep + 0.08), (z + 0.16, z + high - 0.3), WHITE, 0, 0)
    s.box(
        (x - wide + 0.03, x + wide - 0.03), (y - deep + 0.03, y + 0.35), (z + 0.16, z + high - 0.3), looks.GLASS, 0, 0
    )
    for a in (-0.35, 0.35):
        s.box((x + a - 0.025, x + a + 0.025), (y - deep, y - deep + 0.05), (z + 0.16, z + high - 0.3), WHITE, -8, 0)
    s.box((x - wide - 0.012, x + wide + 0.012), (y - deep - 0.012, y + deep), (z + 0.55, z + 0.62), RED, 0, 0)
    s.tube([(x + 0.5, y - deep - 0.02, z + 0.7), (x + 0.1, y - deep - 0.02, z + 1.5)], 0.012, BLACK, 0, 4)


def tower_of_stairs(s):
    """Flights of steps beside one leg, up to the boom."""
    z = 1.9
    for i in range(7):
        there = i % 2 == 0
        a, b = (1.5, 5.6) if there else (5.6, 1.5)
        x = 7.35 if there else 8.10
        stairs(s, (x if not there else 7.35, a, z), (x if not there else 7.35, b, z + 3.0), 0.75 if there else 0.75)
        z += 3.0
        y = (5.62, 6.6) if there else (0.5, 1.48)
        s.box((6.95, 8.25), y, (z - 0.05, z), STEEL, 0, 0.01)
        out = 6.56 if there else 0.54
        near = out - 0.9 if there else out + 0.9
        rail(s, [(8.2, near, z), (8.2, out, z), (7.05, out, z)])
        beam(s, (6.9, sum(y) / 2, z - 0.12), (8.2, sum(y) / 2, z - 0.12), 0.10, 0.14, BLUE)
    s.box((7.25, 8.25), (0.5, 1.48), (1.83, 1.88), STEEL, 0, 0.01)
    beam(s, (5.9, 1.0, 1.75), (8.25, 1.0, 1.75), 0.14, 0.12, BLUE)


def reel(s):
    """The drum that rolls up the cable for the power, between two legs."""
    with s.at(moved(-5.0, 13.9, 3.6, tilt=math.pi / 2)):
        for z in (-0.22, 0.18):
            s.turned([(1.25, z), (1.32, z + 0.02), (1.25, z + 0.04), (0.2, z + 0.04), (0.2, z)], YELLOW, 0, 26)
        s.turned([(0.35, -0.18), (0.95, -0.17), (0.95, 0.17), (0.35, 0.18)], BLACK, 0, 24)
    beam(s, (-5.0, 14.3, 1.5), (-5.0, 14.3, 3.9), 0.3, 0.2, BLUE, Y)
    beam(s, (-5.5, 14.3, 1.6), (-4.2, 14.3, 1.6), 0.4, 0.3, BLUE)


def quay_crane(s):
    with s.at(moved(y=0.95)):
        legs(s)
        boom(s)
        machine_house(s)
        trolley(s)
        tower_of_stairs(s)
        reel(s)
        for x in (-1.6, 1.6):
            s.tube([(x, 3.5, 35.6), (x, 3.5, 37.4)], 0.05, RED, 0, 8)
            with s.at(moved(x, 3.5)):
                s.turned([(0.10, 37.4), (0.16, 37.5), (0.16, 37.75), (0.06, 37.85)], looks.RED, 10, 10)


SPAN, UP = 11.6, 16.4


def yard_legs(s):
    for x in (-SPAN, SPAN):
        way = 1 if x > 0 else -1
        for y in (-3.5, 3.5):
            girder(s, (x, y, 1.75), (x, y * 0.92, UP), 0.78, 0.95, RED, X, 5)
        beam(s, (x, -5.0, 1.62), (x, 5.0, 1.62), 0.72, 0.82, RED)
        beam(s, (x, -3.1, 9.6), (x, 3.1, 9.6), 0.40, 0.46, RED)
        beam(s, (x, -3.2, 2.1), (x, 3.1, 9.3), 0.24, 0.24, RED)
        beam(s, (x, 3.2, 9.9), (x, -3.0, 15.9), 0.20, 0.20, RED)
        for y in (-4.1, 4.1):
            for q in (-0.98, 0.98):
                wheel(s, x, y + q, 0.80, 0.80, 0.52, way, lugs=22)
            s.box((x - 0.42, x + 0.42), (y - 0.28, y + 0.28), (0.70, 1.25), RED, -5, 0.02)
            e = sorted((y / 4.1 * 5.02, y / 4.1 * 5.12))
            striped(s, (x - 0.62, x + 0.62), e, (0.42, 2.35), 8, flat=True)
        s.box((x - 0.30, x + 0.30), (-5.4, 5.4), (2.05, 2.10), STEEL, 0, 0.01)
        s.box(
            (x + way * 0.36, x + way * 0.42) if way > 0 else (x - 0.42, x - 0.36), (-0.9, 0.9), (9.1, 10.1), WHITE, 0, 0
        )
        with s.at(moved(x + way * 0.42, turn=way * math.pi / 2)):
            signs.words(s, "12", 0, 9.6, 0.72, (looks.DARK[0], "coat"), 0.0, 0.006, 1.4)
    # The engine at one side, and the box with the switches at the other.
    s.box((-SPAN - 1.75, -SPAN - 0.42), (-2.1, 2.1), (2.0, 4.2), WHITE, 0, 0.03)
    s.box((-SPAN - 1.80, -SPAN - 0.38), (-2.16, 2.16), (4.2, 4.28), RED, 0, 0.02)
    with s.at(moved(-SPAN - 1.75, turn=-math.pi / 2)):
        for x in (-1.0, 1.0):
            s.box((x - 0.78, x + 0.78), (-0.02, 0.0), (2.32, 3.78), looks.DARK, 0, 0)
            for i in range(8):
                s.box((x - 0.78, x + 0.78), (-0.06, -0.02), (2.36 + 0.18 * i, 2.41 + 0.18 * i), WHITE, -5, 0)
    s.tube([(-SPAN - 1, 1.5, 4.2), (-SPAN - 1, 1.5, 5.3), (-SPAN - 1.25, 1.5, 5.55)], 0.10, looks.RUSTY, 0, 10)
    s.box((SPAN + 0.42, SPAN + 1.35), (-1.6, 1.6), (2.0, 3.9), WHITE, 0, 0.03)
    with s.at(moved(SPAN + 1.35, turn=math.pi / 2)):
        s.box((-0.72, 0.72), (-0.02, 0.0), (2.85, 3.42), RED, 0, 0.01)
        signs.words(s, "STOP", 0, 3.13, 0.34, LETTERS, -0.02, 0.005, 1.2)
        for x in (-1.0, 1.0):
            s.box((x - 0.4, x + 0.4), (-0.015, 0.0), (2.1, 2.75), WHITE, -7, 0.01)
    works.ladder(s, SPAN + 0.62, 2.95, (2.1, UP + 0.4), False, YELLOW)
    stairs(s, (SPAN + 0.55, -4.9, 0.35), (SPAN + 0.55, -3.1, 2.05), 0.6)


def yard_bridge(s):
    for y in (-3.22, 3.22):
        way = 1 if y > 0 else -1
        girder(s, (-SPAN - 0.9, y, UP + 0.75), (SPAN + 0.9, y, UP + 0.75), 0.72, 1.45, RED, piece=4.9)
        s.box((-SPAN - 0.6, SPAN + 0.6), (y - 0.07, y + 0.07), (UP + 1.47, UP + 1.60), looks.RUSTY, 0, 0)
        a = sorted((y + way * 0.40, y + way * 1.10))
        s.box((-SPAN - 0.8, SPAN + 0.8), a, (UP + 1.40, UP + 1.45), STEEL, 0, 0)
        rail(s, [(-SPAN - 0.75, y + way * 1.06, UP + 1.45), (SPAN + 0.75, y + way * 1.06, UP + 1.45)])
        for i in range(9):
            x = -SPAN + i * 2.9
            beam(s, (x, y + way * 0.36, UP + 1.32), (x, y + way * 1.08, UP + 1.32), 0.08, 0.13, RED)
        for x in (-8.0, 8.0):
            floodlight(s, x, y + way * 0.5, UP + 0.1, 0 if way < 0 else math.pi, 1.4)
        with s.at(moved(3.5 * way, y + way * 0.36, turn=0 if way < 0 else math.pi)):
            signs.words(s, "PORT AUTONOME", 0, UP + 0.75, 0.80, LETTERS, 0.0, 0.035, 7.0)
    for x in (-SPAN - 0.6, SPAN + 0.6):
        beam(s, (x, -2.84, UP + 0.6), (x, 2.84, UP + 0.6), 0.6, 0.9, RED)


def yard_trolley(s):
    x, z = 4.6, UP + 1.62
    s.box((x - 2.0, x + 2.0), (-3.0, 3.0), (z, z + 0.33), YELLOW, 0, 0.03)
    s.box((x - 1.5, x + 1.5), (-2.2, 0.4), (z + 0.33, z + 1.48), WHITE, 0, 0.04)
    for y in (-1.5, -0.9, -0.3):
        s.box((x - 1.52, x + 1.52), (y - 0.2, y + 0.2), (z + 0.6, z + 1.2), looks.TIN, -14, 0.01)
    for y in (1.2, 2.2):
        with s.at(moved(x, y, z + 0.80, roll=math.pi / 2)):
            s.turned([(0.42, -1.3), (0.42, -1.2), (0.30, -1.18), (0.30, 1.18), (0.42, 1.2), (0.42, 1.3)], YELLOW, 0, 18)
            for i in range(12):
                a = -1.05 + 0.18 * i
                s.turned([(0.29, a), (0.315, a + 0.05), (0.315, a + 0.10), (0.29, a + 0.15)], looks.IRON, 0, 12)
    top = z + 0.33
    a, b = x - 1.95, x + 1.95
    rail(s, [(a, -2.95, top), (b, -2.95, top), (b, 2.95, top), (a, 2.95, top), (a, -2.95, top)])
    c = x + 3.1
    s.box((x + 2.0, c + 1.0), (-1.0, 1.0), (UP + 1.66, UP + 1.86), YELLOW, 0, 0.02)
    with s.at(moved(c, 0, turn=-math.pi / 2)):
        cabin(s, 0, 0, UP - 1.35, 3.0, 0.95, 0.92)
    spreader(s, x, 0, 9.2, UP + 1.62, 6.06, "blue", "WATA LINE", math.pi / 2)


def yard_crane(s):
    with s.at(moved(x=0.24)):
        yard_legs(s)
        yard_bridge(s)
        yard_trolley(s)
