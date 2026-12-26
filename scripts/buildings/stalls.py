"""The two stalls of a market street: fruit under sheets, and cloth under a striped canvas."""

import math

from . import goods, looks, roofs, things
from .container import CLOTHS, folded, hanging
from .solid import moved

# The stripes of the canvas.
CANVAS = ((looks.PALE_CLOTH[0], "plain"), (looks.BLUE_PAINT[0], "plain"))
FALL = math.atan2(0.17, 0.94)
FOOT, HEAD = (-0.79, 0.655), (0.15, 0.825)


def on_the_boards(y):
    """The height of the sloping table at y."""
    return FOOT[1] + (y - FOOT[0]) * (HEAD[1] - FOOT[1]) / (HEAD[0] - FOOT[0])


def frame(s, tall=2.25, low=1.95, y=(-0.645, 0.855)):
    """Four posts of rough wood, and the table on its own legs."""
    for x in (-1.35, 1.35):
        for e, high in zip(y, (tall, low)):
            lean = s.random.uniform(-0.010, 0.010)
            s.tube([(x + lean, e, 0.001), (x - lean, e, high * 0.5), (x, e, high)], 0.040, looks.OLD_WOOD, 0, 10, 0.034)
    with s.at(moved(0, FOOT[0], FOOT[1], tilt=FALL)):
        step = 0.955 / 6
        for i in range(6):
            out = s.random.uniform(-0.012, 0.012)
            s.box(
                (-1.29 + out, 1.29 + out),
                (step * i + 0.003, step * (i + 1) - 0.003),
                (0.0, 0.024),
                looks.WOOD,
                s.random.uniform(-7, 7),
                0.005,
            )
        for x in (-1.10, 0.0, 1.10):
            s.box((x - 0.022, x + 0.022), (0.01, 0.945), (-0.055, 0.0), looks.OLD_WOOD, 0, 0.004)
        s.box((-1.31, 1.31), (-0.030, -0.004), (-0.055, 0.085), looks.WOOD, 4, 0.006)
        for x in (-1.30, 1.30):
            s.box((x - 0.012, x + 0.012), (0.0, 0.95), (-0.02, 0.075), looks.WOOD, -5, 0.005)
    for x in (-1.10, 0.0, 1.10):
        for y_, top in ((-0.66, on_the_boards(-0.66)), (0.03, on_the_boards(0.03))):
            s.box((x - 0.028, x + 0.028), (y_ - 0.025, y_ + 0.025), (0.001, top - 0.055), looks.OLD_WOOD, 0, 0.006)
        s.box((x - 0.012, x + 0.012), (-0.64, 0.02), (0.22, 0.265), looks.OLD_WOOD, -6, 0.004)


def heap(s, x, y, look, r=0.043, side=3):
    """Fruit in a small pyramid, as traders sell it: one price for one heap."""
    with s.at(moved(x, y, on_the_boards(y) + 0.026, tilt=FALL, turn=s.random.uniform(-0.2, 0.2))):
        for level in range(side):
            many = side - level
            for i in range(many * many):
                a, b = ((q - (many - 1) / 2) * 2.02 * r for q in divmod(i, many))
                goods.fruit(s, a, b, level * 1.44 * r, r * s.random.uniform(0.94, 1.05), look, 8)


def finger(s, points, look, r=0.019):
    """One plantain: a bent body with a stalk and a dark tip."""
    s.loft(
        [
            [
                (p[0] + r * q * math.cos(a), p[1] + r * q * math.sin(a), p[2])
                for a in (2 * math.pi * j / 6 for j in range(6))
            ]
            for p, q in zip(points, (0.35, 0.75, 1.0, 1.0, 0.75, 0.22))
        ],
        look,
        s.random.uniform(-10, 8),
    )


def bunch(s, x, y, z, look, hands=4):
    """A stem of plantains on a rope: hands of fingers all around it."""
    s.tube([(x, y, z + 0.38), (x, y, z), (x + 0.01, y, z - 0.10 * hands)], 0.012, looks.OLD_WOOD, 0, 6)
    for hand in range(hands):
        top, reach = z - 0.09 * hand, 0.075 - 0.006 * hand
        for i in range(9):
            a = 2 * math.pi * (i + 0.5 * (hand % 2)) / 9
            line = [
                (x + math.cos(a) * d, y + math.sin(a) * d, top + e)
                for d, e in (
                    (0.012, 0.0),
                    (reach * 0.7, -0.015),
                    (reach, -0.055),
                    (reach * 1.05, -0.10),
                    (reach * 0.95, -0.145),
                    (reach * 0.85, -0.17),
                )
            ]
            finger(s, line, look)


def lying(s, x, y, look, count=5):
    """A hand of plantains that lies on the boards."""
    with s.at(moved(x, y, on_the_boards(y) + 0.030, tilt=FALL)):
        for row in range(2):
            for i in range(count - row):
                e = (i - (count - 1 - row) / 2) * 0.041
                rows = []
                for t, q in ((0, 0.35), (0.15, 0.85), (0.5, 1.0), (0.85, 0.8), (1, 0.22)):
                    p = (e * (0.55 + 0.6 * t), -0.11 + 0.23 * t, 0.018 + 0.033 * row + 0.035 * 4 * t * (1 - t))
                    rows.append(
                        [
                            (p[0] + 0.019 * q * math.cos(a), p[1], p[2] + 0.019 * q * math.sin(a))
                            for a in (2 * math.pi * j / 6 for j in range(6))
                        ]
                    )
                s.loft(rows, look, s.random.uniform(-10, 8))


def food(s):
    frame(s)
    for x, y, look in (
        (-1.10, -0.60, looks.RED),
        (-0.78, -0.62, looks.ORANGE),
        (-0.98, -0.28, looks.ORANGE),
        (-0.62, -0.28, looks.RED),
        (-1.12, 0.03, looks.RED),
        (-0.76, 0.04, looks.YELLOW),
        (0.62, -0.62, looks.GREEN),
        (0.95, -0.60, looks.YELLOW),
        (0.72, -0.28, looks.GREEN),
        (1.08, -0.27, looks.YELLOW),
        (0.68, 0.04, looks.ORANGE),
        (1.05, 0.04, looks.GREEN),
    ):
        heap(s, x, y, look, 0.047 if look != looks.RED else 0.042)
    for x, y, look in (
        (-0.36, -0.62, looks.YELLOW),
        (-0.08, -0.60, looks.GREEN),
        (0.22, -0.62, looks.YELLOW),
        (-0.30, -0.30, looks.GREEN),
        (0.00, -0.28, looks.YELLOW),
        (0.30, -0.30, looks.GREEN),
        (-0.34, 0.02, looks.YELLOW),
        (0.02, 0.03, looks.GREEN),
        (0.34, 0.02, looks.YELLOW),
    ):
        lying(s, x, y, look)
    bunch(s, 1.02, -0.48, 1.94, looks.GREEN)
    bunch(s, -0.76, -0.44, 1.94, looks.YELLOW, 3)
    s.tube([(-1.35, -0.48, 2.20), (0.0, -0.47, 2.185), (1.35, -0.48, 2.20)], 0.022, looks.OLD_WOOD, 0, 8)
    goods.box_of_fruit(s, -0.55, 0.42, 0.001, looks.ORANGE, sides=7)
    goods.box_of_fruit(s, 0.60, 0.46, 0.001, looks.RED, turn=0.12, sides=7)
    goods.sack(s, 1.12, 0.50, 0.001, 0.17, 0.48)
    slope = roofs.Slope((-1.66, 1.66), (1.10, 1.965), (-1.10, 2.39))
    roofs.sheets(s, slope, courses=1, wide=0.83)
    roofs.timber(s, slope, every=1.0, purlins=3)
    roofs.nails(s, slope, (0.14, slope.long * 0.5, slope.long - 0.14))
    for x, along in ((-0.9, 1.3), (0.8, 0.8)):
        roofs.weight(s, slope, x, along, "stone")
    things.bulb(s, 0.30, -0.80, 1.86, 0.42)


def canvas(s, stripes=6):
    """A canvas in stripes over ropes. It sags between the posts, and its edge hangs down in front."""
    wide = 3.18 / stripes
    line = (
        [(1.075, 1.90), (1.06, 1.965)]
        + [(1.06 - 2.10 * i / 12, 1.965 + 0.355 * i / 12 - 0.055 * math.sin(math.pi * i / 12)) for i in range(1, 13)]
        + [(-1.055, 2.27), (-1.062, 2.17)]
    )
    for i in range(stripes):
        xs = [-1.59 + wide * (i + j / 6) for j in range(7)]

        def lift(x, y):
            return 0.030 * math.cos(2 * math.pi * x / 2.7) * (1 - (y / 1.1) ** 2)

        rows = []
        for n, (y, z) in enumerate(line):
            edge = 0.02 * math.sin(9 * i) if n in (0, len(line) - 1) else 0.0
            points = [
                (
                    x,
                    y + (0.012 * math.sin(11 * x) if n in (0, len(line) - 1) else 0),
                    z - lift(x, y) + edge * (x - xs[0]),
                )
                for x in xs
            ]
            rows.append(
                [(p[0], p[1], p[2] + 0.002) for p in points]
                + [(p[0], p[1] + (0.003 if n < 2 else 0.0), p[2] - 0.003) for p in points[::-1]]
            )
        s.loft(rows, CANVAS[i % 2])
    for x in (-1.35, 1.35):
        s.tube([(x, -0.645, 2.19), (x, 0.855, 1.943)], 0.024, looks.OLD_WOOD, 0, 8)
    for y, z in ((-0.645, 2.17), (0.855, 1.938)):
        s.tube([(-1.45, y, z), (0, y, z - 0.012), (1.45, y, z)], 0.024, looks.OLD_WOOD, -5, 8)


def cloth(s):
    frame(s, 2.215, 1.96)
    for row, y in enumerate((-0.57, -0.14)):
        for i in range(7):
            with s.at(
                moved(-1.10 + 0.366 * i, y, on_the_boards(y) + 0.027, tilt=FALL, turn=s.random.uniform(-0.07, 0.07))
            ):
                folded(s, 0, 0, 0, 0.31, 0.36, 3 + (3 * i + 2 * row) % 4)
    c = CLOTHS
    for x, h, bands in (
        (-1.08, 0.78, (c[0], c[2], c[0], c[5])),
        (-0.42, 0.66, (c[1], c[5], c[1], c[2])),
        (0.34, 0.76, (c[4], c[5], c[4], c[1])),
        (1.06, 0.70, (c[3], c[2], c[3], c[0])),
    ):
        hanging(s, x, -0.60, 2.135, 0.42, h, bands)
    s.tube([(-1.36, -0.60, 2.125), (0, -0.60, 2.115), (1.36, -0.60, 2.125)], 0.012, looks.IRON, 0, 7)
    canvas(s)
    goods.sack(s, 0.95, 0.52, 0.001, 0.20, 0.50, 0.3, CANVAS[1])
    things.bulb(s, 0.30, -0.78, 1.86, 0.36)
