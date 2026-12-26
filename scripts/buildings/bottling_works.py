"""The bottling works: a hall in cream and red, three tall tanks of steel, and a giant bottle on the roof."""

import math

from . import civic, fittings, looks, roofs, signs, things, works
from .solid import mixed, moved
from .warehouse import pallet

X, Y, HIGH = (-13.0, 3.4), (-5.4, 7.4), 8.6
BAY = (X[1] - X[0]) / 5
RED = looks.RED_WALL
STAINLESS = (mixed(sheet_metal=0.88, wall_cream=0.12), "steel")
BOTTLE = (-4.8, -3.0)
GREEN_GLASS = (looks.BEER_GREEN[0], "steel")
SILOS, SILO_Y = (5.3, 8.6, 11.9), 1.6


def bay(i):
    return X[0] + BAY * (i + 0.5)


def walls(s):
    def window(x, z, w=2.1, h=1.2):
        return works.glazing(x, z, w, h, 5, 2, works.WHITE)

    front = [window(bay(i), 5.4) for i in range(5)]
    front += [works.shut_gate(bay(i), 0.14, 2.6, 3.5) for i in (1, 2)]
    front += [window(bay(i), 2.7) for i in (0, 3)]
    front += [civic.door(bay(4), 0.14, 1.4, 2.3, works.BRIGHT_BLUE, works.WHITE, leaves=2)]
    found = {
        "front": front,
        "back": [window(-bay(i), 5.4) for i in range(5)],
        "left": [window(e, 5.4) for e in (-5.0, -1.0, 3.0)],
        "right": [window(e, 5.4) for e in (-3.0, 1.0, 5.0)],
    }
    civic.hull(s, X, Y, (0.1, HIGH), looks.CREAM, found, RED, 1.2)
    fittings.terrace(s, X, Y, HIGH, 0.70, RED)
    for name, places in (("front", range(6)), ("back", range(6))):
        place, ends = civic.side(name, X, Y)
        with s.at(place):
            for i in places:
                x = ends[0] + BAY * i
                a, b = max(x - 0.2, ends[0] - 0.03), min(x + 0.2, ends[1] + 0.03)
                s.box((a, b), (-0.15, 0.0), (0.1, HIGH - 0.02), looks.CREAM, 0, 0.015)
                s.box((a - 0.02, b + 0.02), (-0.18, 0.0), (0.1, 1.24), RED, 0, 0.015)
    fittings.band(s, X, Y, (4.55, 4.75), RED, 0.05)


def front(s):
    y = Y[0]
    slope = roofs.Slope((-10.2, -2.9), (y - 2.0, 4.05), (y - 0.16, 4.50))
    roofs.sheets(s, slope, 1.0, 1, 0.25, 0.022, 3, look=works.SHEETS, by_chance=True)
    for x in (-10.0, -6.55, -3.1):
        s.tube([(x, y - 0.1, 5.25), (x, y - 1.8, 4.12)], 0.028, looks.IRON, 0, 7)
        s.box((x - 0.035, x + 0.035), (y - 1.95, y - 0.1), (3.95, 4.02), looks.IRON, 0, 0.004)
    for d, z in ((-1.9, 4.0), (-0.3, 4.38)):
        s.box((-10.15, -2.95), (y + d - 0.03, y + d + 0.03), (z - 0.07, z), looks.IRON, 0, 0)
    small = roofs.Slope((0.5, 3.0), (y - 1.2, 2.72), (y - 0.02, 3.05))
    roofs.sheets(s, small, 0.84, 1, 0.21, 0.02, 3, look=works.RED_SHEETS, by_chance=True)
    for x in (0.62, 2.88):
        s.tube([(x, y - 0.02, 2.35), (x, y - 1.05, 2.74)], 0.022, looks.IRON, 0, 6)
    with s.at(moved(y=y - 0.17)):
        signs.sign(s, bay(3) + 0.02, 7.15, 5.6, 0.95, looks.WHITE_BOARD, "BRASSERIE DU VIRAGE", looks.RED, works.RED)
    with s.at(moved(y=y)):
        for i in (1, 2):
            signs.sign_small(s, bay(i) - 1.52, 2.0, 0.32, 0.42, looks.WHITE_BOARD, str(i), looks.RED)
        things.lamp(s, bay(4) - 1.1, 2.4)
        things.meter(s, 3.0, 1.0)
    for x in (-11.95, -8.05, -4.55):
        works.bollard(s, x, y - 1.2)


def bottle(s):
    """The bottle that everyone finds the way by, held by four cables."""
    x, y = BOTTLE
    z = HIGH + 0.70
    s.box((x - 1.5, x + 1.5), (y - 1.5, y + 1.5), (HIGH, z + 0.12), looks.CEMENT, 0, 0.03, 2)
    with s.at(moved(x, y, z)):
        line = [
            (1.0, 0.1),
            (1.09, 0.16),
            (1.12, 0.30),
            (1.12, 3.3),
            (1.105, 3.52),
            (1.05, 3.78),
            (0.95, 4.05),
            (0.81, 4.32),
            (0.66, 4.60),
            (0.53, 4.88),
            (0.45, 5.18),
            (0.405, 5.5),
            (0.385, 5.8),
            (0.375, 6.0),
            (0.43, 6.04),
            (0.44, 6.11),
            (0.43, 6.18),
            (0.38, 6.22),
        ]
        s.turned(line, GREEN_GLASS, 0, 36)
        s.turned([(1.12, 0.98), (1.14, 1.0), (1.14, 2.80), (1.12, 2.82)], works.YELLOW, 0, 36)
        for c in (1.08, 2.68):
            s.turned([(1.138, c), (1.150, c + 0.005), (1.150, c + 0.055), (1.138, c + 0.06)], works.RED, 0, 36)
        around(s, "VIRAGE", 1.155, 1.62, 0.56, works.RED)
        s.turned([(0.60, 4.42), (0.755, 4.45), (0.56, 4.86), (0.5, 4.86)], works.YELLOW, 4, 36)
        crown = [(2 * math.pi * i / 42, 0.035 * (i % 2)) for i in range(42)]
        s.loft(
            [
                [((r + o * f) * math.cos(q), (r + o * f) * math.sin(q), c) for q, o in crown]
                for r, c, f in (
                    (0.455, 6.14, 1.0),
                    (0.455, 6.28, 1.0),
                    (0.445, 6.42, 0.5),
                    (0.39, 6.55, 0.0),
                    (0.22, 6.62, 0.0),
                    (0.02, 6.63, 0.0),
                )
            ],
            works.RED,
        )
        for q in (0.8, 2.4, 3.9, 5.5):
            s.tube(
                [(1.9 * math.cos(q), 1.9 * math.sin(q), -0.68), (0.93 * math.cos(q), 0.93 * math.sin(q), 4.1)],
                0.014,
                looks.IRON,
                0,
                5,
            )
            s.box(
                (1.9 * math.cos(q) - 0.09, 1.9 * math.cos(q) + 0.09),
                (1.9 * math.sin(q) - 0.09, 1.9 * math.sin(q) + 0.09),
                (-0.70, -0.62),
                looks.IRON,
                0,
                0.005,
            )


def around(s, text, r, z, high, look):
    """Large letters around the bottle, each a little turned."""
    step = high * 0.90 / r
    for turn_ in (0.0, math.pi):
        for i, letter in enumerate(text):
            q = (i - (len(text) - 1) / 2) * step + turn_
            with s.at(moved(r * math.sin(q), -r * math.cos(q), turn=q)):
                signs.words(s, letter, 0, z, high, look, -0.005, 0.02)


def silo(s, x):
    y = SILO_Y
    with s.at(moved(x, y)):
        line = [
            (0.20, 1.05),
            (0.22, 1.05),
            (1.45, 3.25),
            (1.45, 5.02),
            (1.462, 5.04),
            (1.45, 5.06),
            (1.45, 8.4),
            (1.462, 8.42),
            (1.45, 8.44),
            (1.45, 10.4),
            (1.40, 10.75),
            (1.24, 11.03),
            (0.95, 11.25),
            (0.50, 11.40),
            (0.02, 11.45),
        ]
        s.turned(line, STAINLESS, 0, 36)
        for z in (3.32, 6.8, 10.3):
            s.turned([(1.44, z - 0.05), (1.49, z - 0.04), (1.49, z + 0.04), (1.44, z + 0.05)], works.BLUE, 0, 36)
        legs = [(1.32 * math.cos(a), 1.32 * math.sin(a)) for a in (0.6, 2.2, 3.75, 5.3)]
        for i, (a, b) in enumerate(legs):
            s.tube([(a, b, 0.12), (a, b, 3.9)], 0.095, works.BLUE, 0, 12)
            s.box((a - 0.2, a + 0.2), (b - 0.2, b + 0.2), (0.11, 0.2), looks.CEMENT, 0, 0.015)
            c, d = legs[(i + 1) % 4]
            s.tube([(a, b, 0.5), (c, d, 2.6)], 0.03, works.BLUE, -4, 6)
            s.tube([(c, d, 0.5), (a, b, 2.6)], 0.03, works.BLUE, 4, 6)
            s.tube([(a, b, 2.66), (c, d, 2.66)], 0.04, works.BLUE, 0, 7)
        works.pipe(s, [(0, 0, 1.2), (0, 0, 0.55), (0, -3.2, 0.55)], 0.09, STAINLESS, 0.3, 14, (1.35, 1.62))
        with s.at(moved(y=-1.25, z=0.55)):
            s.turned(
                [(0.02, -0.14), (0.13, -0.12), (0.15, 0.0), (0.12, 0.12), (0.06, 0.16), (0.06, 0.24), (0.02, 0.25)],
                looks.IRON,
                0,
                14,
            )
            works.handwheel(s, 0, 0, 0.5, 0.16)
        s.turned([(0.30, 11.38), (0.30, 11.5), (0.02, 11.52)], STAINLESS, -6, 18)
        for e in (-0.5, 0.5):
            s.box((e - 0.06, e + 0.06), (-0.1, 0.1), (11.30, 11.62), works.BLUE, 0, 0.006)


def walkway(s):
    x, y, z = (3.45, 13.2), (1.1, 2.1), 11.66
    for d in y:
        s.box(x, (d - 0.04, d + 0.04), (z - 0.10, z + 0.02), works.BLUE, 0, 0.006)
    count = 26
    for i in range(count):
        a = x[0] + (x[1] - x[0]) * (i + 0.5) / count
        s.box(
            (a - 0.17, a + 0.17),
            (y[0] + 0.04, y[1] - 0.04),
            (z - 0.02, z + 0.015),
            works.STEEL,
            s.random.uniform(-9, 6),
            0.004,
        )
    a, b, c, d = x[0] + 0.05, x[1] - 0.05, y[0], y[1]
    works.rail(s, [(a, d, z), (b, d, z), (b, c, z)], every=1.9)
    works.rail(s, [(a, c, z), (12.3, c, z)], every=1.9)
    works.ladder(s, 12.75, 0.62, (0.12, 11.7), True)
    for h in (3.4, 6.8, 10.3):
        for e in (-0.23, 0.23):
            s.tube([(12.75 + e, 0.62, h), (12.55 + e * 0.6, 1.0, h)], 0.018, looks.IRON, 0, 5)
    works.pipe(
        s,
        [(X[1] - 0.05, -1.6, 2.2), (4.4, -1.6, 2.2), (4.4, -1.6, 0.55), (13.0, -1.6, 0.55)],
        0.13,
        STAINLESS,
        0.3,
        14,
        (0.5, 1.03),
    )
    works.flange(s, (13.0, -1.6, 0.55), moved().to_3x3().col[0], 0.13)


def crate(s, x, y, z, look):
    """A crate for bottles, seen from outside: walls with slots, and the caps on top."""
    w, d, h = 0.29, 0.21, 0.30
    s.box((x - w, x + w), (y - d, y + d), (z, z + h), look, s.random.uniform(-9, 7), 0.02)
    for a, b, c, e in (
        (x - w * 0.55, x + w * 0.55, y - d - 0.003, y - d + 0.01),
        (x - w * 0.55, x + w * 0.55, y + d - 0.01, y + d + 0.003),
    ):
        s.box((a, b), (c, e), (z + 0.19, z + 0.25), looks.DARK, 0, 0)
    for e in (x - w, x + w):
        s.box((e - 0.003, e + 0.003), (y - 0.1, y + 0.1), (z + 0.19, z + 0.25), looks.DARK, 0, 0)


def caps(s, x, y, z):
    for i in range(4):
        for j in range(3):
            a, b = x - 0.21 + 0.14 * i, y - 0.13 + 0.13 * j
            with s.at(moved(a, b, z)):
                s.turned([(0.034, 0.0), (0.017, 0.05), (0.017, 0.09), (0.002, 0.095)], looks.BEER_GREEN, 0, 7)


def crates(s):
    colours = (works.RED, works.YELLOW, works.RED, works.BRIGHT_BLUE)
    colours = tuple((look[0], "plain") for look in colours)
    for i, (x, y, rows) in enumerate(((5.2, -5.6, 5), (6.55, -5.6, 5), (7.9, -5.6, 3), (11.2, -5.9, 2))):
        pallet(s, x, y, 0.12)
        for j in range(rows):
            for a in (-0.3, 0.3):
                for b in (-0.22, 0.22):
                    crate(s, x + a, y + b, 0.245 + 0.305 * j, colours[(i + j) % 4])
                    if j == rows - 1:
                        caps(s, x + a, y + b, 0.245 + 0.305 * rows)


def build(s):
    works.slab(s, (-13.6, 13.6), (-8.2, 8.08), high=0.12)
    walls(s)
    front(s)
    bottle(s)
    for x in SILOS:
        silo(s, x)
    walkway(s)
    crates(s)
    for x, y, r in ((-10.5, 3.5, 0.92), (-8.0, 3.8, 0.92)):
        fittings.tank(s, x, y, HIGH, r)
    for x in (0.5, 1.9):
        works.turbine(s, x, 3.0, HIGH, 0.3)
