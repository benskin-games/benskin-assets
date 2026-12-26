"""The roofs of two small markets, over tables of cement with fruit, cloth, basins and sacks."""

import math

from . import container, crops, goods, looks, poles, roofs, things, works
from .solid import moved

FRUIT = (looks.RED, looks.ORANGE, looks.GREEN, looks.YELLOW)
BASINS = (looks.BLUE, looks.RED, looks.WHITE, looks.GREEN, looks.TIN)
FILLED = (looks.ORANGE, looks.PALE_CLOTH, looks.CLAY, looks.GREEN, looks.YELLOW)


def pyramid(s, x, y, z, look, r=0.058):
    """Ten fruits: six, three and one on top."""
    u = 2.02 * r
    deep = u * math.sqrt(3) / 2
    for layer, side in enumerate((3, 2, 1)):
        for j in range(side):
            for i in range(side - j):
                a, b = (i + j / 2 - (side - 1) / 2) * u, j * deep - (side - 1) * deep / 3
                goods.fruit(s, x + a, y + b, z + layer * u * 0.80, r, look, 9)


def basin(s, x, y, z, look, filled):
    """An enamel basin with grain or flour in a heap."""
    with s.at(moved(x, y, z)):
        line = [(0.19, 0.0), (0.22, 0.01), (0.31, 0.20), (0.345, 0.205), (0.345, 0.217), (0.30, 0.215), (0.28, 0.17)]
        s.turned(line, look, 0, 20)
        s.turned([(0.285, 0.18), (0.21, 0.27), (0.11, 0.33), (0.01, 0.35)], filled, 0, 18)


def hands(s, x, y, z, count):
    for i in range(count):
        with s.at(moved(x + 0.30 * i, y + 0.10 * (i % 2), z, turn=0.4 * (i % 3)) @ crops.scale(1.35)):
            crops.hand(s, looks.YELLOW if i % 2 else looks.GREEN)


def table(s, x, y, z, wide, deep, legs):
    """A table top that was cast in one piece, on walls."""
    s.box((x - wide / 2, x + wide / 2), (y - deep / 2, y + deep / 2), (z - 0.10, z), looks.CEMENT, 0, 0.022, 2)
    for e in legs:
        s.box(
            (x + e - 0.11, x + e + 0.11),
            (y - deep / 2 + 0.13, y + deep / 2 - 0.13),
            (0.15, z - 0.09),
            looks.CEMENT,
            s.random.uniform(-9, 3),
            0.018,
        )


def town(s):
    """The shed with ten round pillars, painted blue at their feet."""
    works.slab(s, (-7.2, 7.2), (-3.4, 3.4), looks.CEMENT, 0.16, 3.6)
    pillars = [-6.55 + 13.1 * i / 4 for i in range(5)]
    for x in pillars:
        for way in (-1, 1):
            y = way * 2.95
            with s.at(moved(x, y)):
                s.turned([(0.18, 0.15), (0.17, 0.21), (0.125, 0.25), (0.115, 2.86)], looks.CREAM, 0, 18)
                s.turned(
                    [(0.124, 0.24), (0.127, 0.25), (0.124, 0.95), (0.117, 0.955)],
                    (looks.BLUE_PAINT[0], "plaster"),
                    0,
                    18,
                )
            s.tube([(x, way * 3.65, 2.86), (x, way * 0.03, 4.27)], 0.05, looks.OLD_WOOD, 0, 8)
            s.tube([(x, way * 0.05, 3.05), (x, way * 1.45, 3.62)], 0.036, looks.OLD_WOOD, -6, 8)
        s.box((x - 0.055, x + 0.055), (-3.35, 3.35), (2.85, 2.98), looks.OLD_WOOD, 0, 0.008)
        s.tube([(x, 0, 2.96), (x, 0, 4.24)], 0.045, looks.OLD_WOOD, 0, 8)
    s.box((-7.0, 7.0), (-0.04, 0.04), (2.98, 3.06), looks.OLD_WOOD, 0, 0.006)
    cover(s, 7.6, 3.95, 2.88, 4.47, works.SHEETS, 1.05, 0.21)
    for x in (-3.4, 3.4):
        for way in (-1, 1):
            table(s, x, way * 1.75, 0.98, 5.5, 1.16, (-2.2, 0.0, 2.2))
        things.bulb(s, x, 0, 2.62)
    z = 0.982
    for i, look in enumerate((looks.RED, looks.ORANGE, looks.RED, looks.GREEN)):
        pyramid(s, -5.75 + 0.46 * i, -1.85, z, look)
        pyramid(s, -5.60 + 0.46 * i, -1.45, z, look)
    hands(s, -3.55, -1.8, z, 7)
    basin(s, -1.05, -1.75, z, looks.BLUE, looks.CLAY)
    for i in range(3):
        basin(s, 1.2 + 0.80 * i, -1.75, z, BASINS[(i + 4) % 5], FILLED[(i + 1) % 5])
    for i, count in enumerate((7, 5, 8, 6)):
        container.folded(s, 3.75 + 0.62 * i, -1.75, z, 0.50, 0.46, count)
        container.folded(s, -5.7 + 0.62 * i, 1.75, z, 0.50, 0.46, count - 1)
    pyramid(s, -2.75, 1.70, z, looks.GREEN)
    pyramid(s, -2.10, 1.75, z, looks.YELLOW)
    basin(s, -1.30, 1.75, z, looks.YELLOW, looks.PALE_CLOTH)
    hands(s, 1.1, 1.7, z, 6)
    basin(s, 3.55, 1.75, z, looks.WHITE, looks.RED)
    basin(s, 4.35, 1.75, z, looks.BLUE, looks.ORANGE)
    container.folded(s, 5.4, 1.75, z, 0.56, 0.46, 6)
    for x, y, turn in ((-0.30, -1.98, 0.2), (0.30, -1.80, 1.2), (0.05, 1.90, 2.0)):
        goods.sack(s, x, y, 0.16, 0.25, 0.72, turn)
    for x, y in ((-4.4, -2.75), (2.2, -2.72)):
        things.bench(s, x, y, 0.16, 1.2, 0.26)


def cover(s, x, y, low, top, look, wide=0.92, pitch=0.18):
    """Two slopes of sheets with their purlins, nails, stones and the bent sheet on the ridge."""
    slopes = [roofs.Slope((-x, x), (way * y, low), (0, top)) for way in (-1, 1)]
    for slope in slopes:
        roofs.sheets(s, slope, wide, 2, pitch, 0.018, 4, look=look, by_chance=True)
        for along in (0.3, slope.long * 0.5, slope.long - 0.4):
            s.tube([slope.at(-x + 0.1, along, -0.075), slope.at(x - 0.1, along, -0.075)], 0.036, looks.OLD_WOOD, 0, 7)
        roofs.nails(s, slope, (0.3, slope.long * 0.5, slope.long - 0.4), 0.8)
    pitch_ = (top - low) / y
    roofs.ridge(s, (-x - 0.05, x + 0.05), 0, top + 0.03, (pitch_, pitch_))
    roofs.weight(s, slopes[0], -x * 0.6, 1.2, "stone")
    roofs.weight(s, slopes[1], x * 0.5, 1.6, "block")


def hill(s):
    """The shed of the market on the hill, with posts of wood and old brown sheets."""
    works.slab(s, (-4.75, 4.75), (-2.95, 2.95), looks.CEMENT, 0.18, 3.2)
    for x in (-4.2, -1.4, 1.4, 4.2):
        for way in (-1, 1):
            y = way * 2.45
            poles.pole(s, (x, y, 0.17), (x, y, 2.82), 0.09, sides=11)
            s.box((x - 0.17, x + 0.17), (y - 0.17, y + 0.17), (0.17, 0.48), looks.CEMENT, 0, 0.03, 2)
            poles.pole(s, (x, way * 2.42, 2.15), (x, way * 1.9, 2.70), 0.042)
            poles.lashing(s, (x, y, 2.74), (0, 0, 1), 0.125, 4)
            s.tube([(x, way * 3.1, 2.76), (x, way * 0.03, 3.68)], 0.045, looks.OLD_WOOD, 0, 8)
        poles.pole(s, (x, -2.62, 2.74), (x, 2.62, 2.74), 0.062)
        poles.pole(s, (x, 0, 2.78), (x, 0, 3.64), 0.05)
    for way in (-1, 1):
        poles.pole(s, (-4.62, way * 2.45, 2.86), (0.05, way * 2.45, 2.86), 0.06)
        poles.pole(s, (-0.05, way * 2.45, 2.87), (4.62, way * 2.45, 2.86), 0.06)
    cover(s, 4.85, 3.22, 2.76, 3.81, [looks.RED_SHEET, looks.RED_SHEET, looks.RED_SHEET, looks.ZINC], 0.88, 0.15)
    for way in (-1, 1):
        for x, wide in ((-2.825, 2.35), (0.0, 2.3), (2.825, 2.35)):
            table(s, x, way * 1.62, 0.93, wide, 0.84, (-wide / 2 + 0.25, wide / 2 - 0.25))
    for x, counts in ((-2.8, (5, 7, 4)), (0.0, (4, 6, 8)), (2.8, (6, 5, 7))):
        for i, count in enumerate(counts):
            container.folded(s, x - 0.70 + 0.70 * i, 1.62, 0.932, 0.56, 0.48, count)
    for x, y, size, turn in (
        (-3.3, 0.0, 1.0, 0),
        (-2.6, 0.12, 0.9, 1),
        (0.7, 0.15, 1.0, 2),
        (3.1, -0.1, 1.0, 3),
        (3.75, 0.2, 0.85, 4),
    ):
        goods.sack(s, x, y, 0.18, 0.27 * size, 0.74 * size, turn, look=looks.SACK if turn % 2 else crops.JUTE)
    things.bench(s, 0.0, -0.75, 0.18, 1.3, 0.28)
    z = 0.932
    for i, look in enumerate((looks.RED, looks.ORANGE, looks.RED)):
        pyramid(s, -3.65 + 0.44 * i, -1.80, z, look)
        pyramid(s, -3.55 + 0.44 * i, -1.42, z, look)
    basin(s, -2.10, -1.62, z, looks.BLUE, looks.CLAY)
    hands(s, -0.75, -1.70, z, 4)
    basin(s, 0.70, -1.62, z, looks.WHITE, looks.GREEN)
    for i, look in enumerate((looks.GREEN, looks.YELLOW)):
        pyramid(s, 2.05 + 0.46 * i, -1.62, z, look, 0.062)
    basin(s, 3.10, -1.62, z, looks.RED, looks.PALE_CLOTH)
    pyramid(s, 3.70, -1.62, z, looks.ORANGE)
