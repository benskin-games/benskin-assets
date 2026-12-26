"""The power station: a hall for the engines, two bundles of burnt pipes, coolers with fans, and an office."""

import math

from . import civic, fittings, looks, roofs, signs, things, works
from .solid import moved

HALL = works.Hall((-13, 13), (-1.2, 9.4), 8.2, 1.9)
STACK, HIGH = (6.4, -6.2), 27.0


def hall(s):
    found = {
        "front": [
            works.shut_gate(0, 0.14, 3.4, 4.4),
            *(works.louvre(x, 5.95, 2.2, 1.1) for x in (-10.8, -3.4, 3.4, 10.8)),
            civic.door(-11.6, 0.14, 1.0, 2.1, works.BLUE, works.STEEL),
        ],
        "back": [works.louvre(x, 5.0, 1.8, 0.9) for x in (-9.75, -3.25, 3.25, 9.75)],
        "left": [works.louvre(e, 4.9, 1.8, 0.9) for e in (-6.6, -1.8)],
        "right": [works.louvre(e, 4.9, 1.8, 0.9) for e in (1.8, 6.6)],
    }
    works.hall(s, HALL, works.SHEET_WALL, found, 4)
    # The long vent on the ridge, with slats at both sides and a small roof of its own.
    y, low, high = HALL.ridge, HALL.top - 0.30, HALL.top + 0.55
    s.box((-10.5, 10.5), (y - 0.70, y + 0.70), (low, high), looks.DARK, 0, 0)
    for way in (-1, 1):
        for i in range(4):
            with s.at(moved(0, y + way * 0.76, low + 0.35 + 0.17 * i, tilt=way * 0.75)):
                s.box((-10.5, 10.5), (-0.003, 0.003), (-0.10, 0.10), looks.ZINC, s.random.uniform(-9, 4), 0)
        for i in range(9):
            x = -10.5 + 21 * i / 8
            s.box((x - 0.03, x + 0.03), sorted((y + way * 0.70, y + way * 0.86)), (low, high + 0.03), works.BLUE, 0, 0)
        slope = roofs.Slope((-10.9, 10.9), (y + way * 1.15, high + 0.02), (y, high + 0.40))
        roofs.sheets(s, slope, 1.6, 1, 0.265, 0.02, 3, look=works.SHEETS, by_chance=True)
    roofs.ridge(s, (-10.9, 10.9), y, high + 0.42, (0.33, 0.33), 0.2, 3.0)


def stack(s, way):
    """Three burnt pipes in a frame of steel, with a ladder and a gangway near the top."""
    x, y = way * STACK[0], STACK[1]
    look, wide = works.BLUE, 1.25

    def at(z):
        return wide * (1 - 0.14 * z / HIGH)

    with s.at(moved(x, y)):
        s.box((-1.55, 1.55), (-1.55, 1.55), (0.1, 0.26), looks.CEMENT, 0, 0.02)
        corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))
        for a, b in corners:
            s.tube([(a * wide, b * wide, 0.2), (a * at(HIGH), b * at(HIGH), HIGH)], 0.10, look, 0, 8)
            s.box(
                (a * wide - 0.2, a * wide + 0.2), (b * wide - 0.2, b * wide + 0.2), (0.25, 0.29), looks.IRON, 0, 0.004
            )
        count = 9
        for i in range(count):
            low, high = (HIGH - 0.25) * i / count + 0.35 * (i == 0), (HIGH - 0.25) * (i + 1) / count
            for (a, b), (c, d) in zip(corners, (*corners[1:], corners[0])):
                p, q = at(low), at(high)
                s.tube([(a * q, b * q, high), (c * q, d * q, high)], 0.055, look, -5, 6)
                ends = (
                    [(a * p, b * p, low), (c * q, d * q, high)]
                    if i % 2
                    else [(c * p, d * p, low), (a * q, b * q, high)]
                )
                s.tube(ends, 0.040, look, 5, 6)
        for i, (a, b) in enumerate(((-0.42, -0.42), (0.42, -0.42), (0.0, 0.44))):
            top = HIGH + 0.9 + 0.3 * i
            with s.at(moved(a, b)):
                line, pieces = [(0.38, 0.2)], 9
                for n in range(1, pieces):
                    z = top * n / pieces
                    line += [(0.38, z - 0.03), (0.40, z), (0.38, z + 0.03)]
                s.turned(
                    [*line, (0.38, top), (0.45, top + 0.28), (0.41, top + 0.29), (0.33, top - 0.05)],
                    works.BURNT,
                    (0, 8, -6)[i],
                    16,
                )
                for z in (HIGH * 0.25, HIGH * 0.5, HIGH * 0.75):
                    s.turned([(0.385, z), (0.43, z + 0.01), (0.43, z + 0.17), (0.385, z + 0.18)], look, -4, 16)
        gangway(s, HIGH * 0.8, at(HIGH * 0.8) + 0.72)
        works.ladder(s, 0.45, -wide - 0.12, (0.26, HIGH * 0.8), True)
        s.tube([(at(HIGH), -at(HIGH), HIGH - 0.1), (at(HIGH), -at(HIGH), HIGH + 0.15)], 0.09, looks.IRON, 0, 8)
        s.tube([(at(HIGH), -at(HIGH), HIGH + 0.15), (at(HIGH), -at(HIGH), HIGH + 0.42)], 0.12, looks.RED, 14, 10, 0.05)


def gangway(s, z, q):
    for i, (x, y) in enumerate(
        (
            ((-q, q), (-q, -q + 0.6)),
            ((-q, q), (q - 0.6, q)),
            ((-q, -q + 0.6), (-q + 0.6, q - 0.6)),
            ((q - 0.6, q), (-q + 0.6, q - 0.6)),
        )
    ):
        s.box(x, y, (z - 0.05, z), works.STEEL, -4 * i, 0.006)
    e = q - 0.03
    works.rail(s, [(-e, -e, z), (e, -e, z), (e, e, z), (-e, e, z), (-e, -e, z)])


def ducts(s):
    """Four wide pipes, wrapped in tin, that bring the smoke from the engines to the stacks."""
    for way in (-1, 1):
        x = way * STACK[0]
        for side in (-1, 1):
            u = x + side * 2.0
            points = works.rounded([(u, -1.0, 4.3), (u, -4.0, 4.3), (x + side * 0.35, -5.95, 3.7)], 1.2, 6)
            s.tube(points, 0.46, works.SILVER, 4, 18)
            for y in (-1.25, -1.9, -2.55):
                s.tube([(u, y - 0.03, 4.3), (u, y + 0.03, 4.3)], 0.475, works.SILVER, -8, 18)
            s.tube([(u, -1.35, 4.3), (u, -1.27, 4.3)], 0.60, looks.IRON, 0, 18)
            for e in (-0.42, 0.42):
                s.box((u + e - 0.05, u + e + 0.05), (-2.45, -2.33), (0.12, 4.0), works.BLUE, 0, 0.01)
            s.box((u - 0.5, u + 0.5), (-2.49, -2.29), (3.72, 3.86), works.BLUE, 0, 0.01)


def coolers(s, way):
    """A table of six fans over the ribs that cool the water."""
    x, y, z = sorted((way * 8.75, way * 14.35)), (-9.4, -5.8), 2.7
    for e in x:
        inner = e + (0.15 if e == x[0] else -0.15)
        for d in (-9.2, -7.6, -6.0):
            s.box((inner - 0.08, inner + 0.08), (d - 0.08, d + 0.08), (0.12, z), works.BLUE, 0, 0.01)
        s.tube([(inner, -9.2, 0.3), (inner, -7.6, 2.6), (inner, -6.0, 0.3)], 0.035, works.BLUE, 0, 6)
    s.box((x[0] + 0.05, x[1] - 0.05), (y[0] + 0.05, y[1] - 0.05), (z + 0.04, z + 0.70), looks.DARK, 0, 0)
    for i in range(34):
        e = x[0] + 0.1 + (x[1] - x[0] - 0.2) * i / 33
        s.box((e - 0.012, e + 0.012), y, (z + 0.06, z + 0.68), works.STEEL, s.random.uniform(-8, 6), 0)
    for low, high in ((z, z + 0.08), (z + 0.66, z + 0.75)):
        s.box((x[0], x[1]), (y[0] - 0.02, y[1] + 0.02), (low, high), works.STEEL, 0, 0.01)
    for i in range(3):
        for d in (-8.5, -6.7):
            with s.at(moved(x[0] + (x[1] - x[0]) * (i + 0.5) / 3, d, z + 0.74)):
                s.turned([(0.78, 0.0), (0.72, 0.30), (0.69, 0.30), (0.72, 0.02)], works.BLUE, 0, 20)
                s.turned([(0.69, 0.02), (0.69, 0.05)], looks.DARK, 0, 16)
                s.turned([(0.12, 0.05), (0.12, 0.2), (0.06, 0.23)], works.BLUE, 6, 10)
                for k in range(5):
                    with s.at(moved(z=0.14, turn=2 * math.pi * k / 5 + i)):
                        s.loft(
                            [
                                [(r, a, u), (r, b, v), (r, b, v + 0.012), (r, a, u + 0.012)]
                                for r, a, b, u, v in (
                                    (0.10, -0.05, 0.05, -0.03, 0.03),
                                    (0.64, -0.16, 0.16, -0.05, 0.05),
                                )
                            ],
                            works.STEEL,
                        )
                for r in (0.25, 0.45, 0.66):
                    ring = [(r * math.cos(math.pi * j / 8), r * math.sin(math.pi * j / 8), 0.31) for j in range(17)]
                    s.tube(ring, 0.007, looks.IRON, 0, 4)
                for k in range(3):
                    q = math.pi * k / 3
                    s.tube(
                        [
                            (-0.7 * math.cos(q), -0.7 * math.sin(q), 0.315),
                            (0.7 * math.cos(q), 0.7 * math.sin(q), 0.315),
                        ],
                        0.008,
                        looks.IRON,
                        0,
                        4,
                    )
    e = way * 9.2
    works.pipe(
        s, [(e, -5.75, 3.0), (e, -4.2, 3.0), (e, -4.2, 0.55), (e, -1.0, 0.55)], 0.11, works.BLUE, 0.3, 12, (0.4, 1.5)
    )


def office(s):
    x, y = (-3.1, 3.1), (-9.2, -5.4)
    found = {
        "front": [
            civic.door(0, 0.14, 1.1, 2.15, works.BLUE, works.WHITE),
            *(civic.blades(e, 1.45, 1.2, 1.0, barred=True) for e in (-1.9, 1.9)),
        ],
        "left": [civic.blades(7.9, 1.5, 0.9, 0.9, barred=True)],
        "right": [civic.blades(-7.9, 1.5, 0.9, 0.9, barred=True)],
    }
    civic.hull(s, x, y, (0.12, 3.24), looks.CREAM, found, looks.BLUE_BASE, 0.85)
    slope = roofs.Slope((-3.5, 3.5), (-9.75, 3.24), (-5.0, 4.0))
    roofs.sheets(s, slope, 1.0, 2, 0.2, 0.02, 4, look=works.SHEETS, by_chance=True)
    roofs.timber(s, slope, 1.4, 4)
    s.box((-3.05, 3.05), (-5.56, -5.42), (3.2, 3.86), looks.CREAM, 0, 0)
    for e in (-3.03, 3.03):
        with s.at(moved(e, turn=math.pi / 2)):
            s.plate([(-9.18, 3.2), (-5.45, 3.2), (-5.45, 3.86), (-9.18, 3.26)], (-0.06, 0.06), looks.CREAM)
    with s.at(moved(y=y[0])):
        signs.sign(s, 0, 2.62, 2.6, 0.42, looks.WHITE_BOARD, "ASHIA ENERGIE", looks.BLUE, works.BRIGHT_BLUE)
        signs.sign_small(s, 0.86, 1.6, 0.34, 0.42, looks.YELLOW, "HAUTE\nTENSION", looks.DARK)
        things.lamp(s, -0.85, 2.3)
        fittings.papers(s, -0.9, 1.6, 2)
    with s.at(moved(x[0], turn=-math.pi / 2)):
        fittings.cooler(s, 6.4, 1.9, 1.3)


def build(s):
    works.slab(s, (-15, 15), (-10.2, 10.2), works.GRAVEL)
    hall(s)
    ducts(s)
    for way in (-1, 1):
        stack(s, way)
        coolers(s, way)
        works.bollard(s, way * 4.6, -9.7)
    office(s)
    for i, look in enumerate((works.BRIGHT_BLUE, works.OXIDE, works.YELLOW, works.BRIGHT_BLUE, works.OXIDE)):
        works.drum(s, -14.0 + 0.66 * (i % 3), -2.75 + 0.68 * (i // 3), look=look)
