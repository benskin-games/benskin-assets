"""The stadium: the stand with its seats and its roof, and the open steps on the other side."""

import math

from mathutils import Vector

from . import civic, looks, roofs, signs, things, works
from .solid import mixed, moved

# The colours of the country: dark blue, red earth and gold.
NAVY = (mixed(sky_night=0.72, cloth_blue=0.28), "plaster")
EARTH_RED = (mixed(laterite=0.70, bike_red=0.22, laterite_wet=0.08), "plaster")
# The seats of the stand: rows, how deep and how high each is, and where the first begins.
ROWS, DEEP, UP = 5, 1.1, 0.52
FIRST, FLOOR, BACK = -5.7, 1.25, 2.2
FRONT, HIGH, HALF = 5.0, 5.2, 22.0
WAYS = (-13.2, -4.4, 4.4, 13.2)
SEATS = tuple((look[0], "plain") for look in (looks.GREEN, looks.WHITE, looks.RED, looks.WHITE, looks.YELLOW))


def steps(s, x, rows, first, low, deep, up, back, look=looks.CEMENT, piece=8.8):
    """Large steps of concrete, cast in pieces."""
    outline = [(first, 0.0), (first, low)]
    for i in range(rows):
        y, z = first + deep * i, low + up * i
        outline += [(y, z), (y + deep, z)] if i else [(y + deep, z)]
    outline += [(back, low + up * (rows - 1)), (back, 0.0)]
    line = [p for i, p in enumerate(outline) if p not in outline[:i]]
    count = round((x[1] - x[0]) / piece)
    for i in range(count):
        ends = [x[0] + (x[1] - x[0]) * (i + e) / count + (0.004, -0.004)[e] for e in (0, 1)]
        s.loft([[(e, y, z) for y, z in line] for e in ends], look, s.random.uniform(-6, 4))
        for j in range(rows):
            y, z = first + deep * j, low + up * j
            s.box((ends[0] + 0.004, ends[1] - 0.004), (y - 0.02, y + 0.05), (z - 0.07, z + 0.012), look, 6, 0.012)


def seat(s, x, y, z, wide, look):
    """A shell of plastic: a rounded seat, and a back that leans."""
    line = (
        (0.02, 0.30),
        (0.0, 0.34),
        (0.03, 0.365),
        (0.30, 0.35),
        (0.38, 0.38),
        (0.46, 0.66),
        (0.48, 0.75),
        (0.505, 0.755),
        (0.50, 0.66),
        (0.42, 0.355),
        (0.32, 0.315),
        (0.05, 0.325),
    )
    tone = s.random.uniform(-14, 6)
    s.loft([[(x + e, y + a, z + b) for a, b in line] for e in (0.0, wide)], look, tone)


def seats(s):
    ends = [-HALF + 0.35, *(q for a in WAYS for q in (a - 0.75, a + 0.75)), HALF - 0.35]
    for i, look in enumerate(SEATS):
        a, b = ends[2 * i], ends[2 * i + 1]
        count = round((b - a) / 0.62)
        step = (b - a) / count
        for row in range(ROWS):
            y, z = FIRST + DEEP * row + 0.44, FLOOR + UP * row
            for d in (0.14, 0.30):
                s.box((a + 0.04, b - 0.04), (y + d - 0.02, y + d + 0.02), (z + 0.27, z + 0.31), looks.IRON, 0, 0)
            for j in range(0, count + 1, 3):
                x = min(a + step * j, b - 0.06) + 0.03
                s.box((x - 0.02, x + 0.02), (y + 0.16, y + 0.28), (z, z + 0.28), looks.IRON, 0, 0)
            for j in range(count):
                if s.random.random() < 0.03:
                    continue
                seat(s, a + step * j + 0.05, y, z, step - 0.10, look)
    for a in WAYS:
        for row in range(1, ROWS):
            y, z = FIRST + DEEP * row, FLOOR + UP * (row - 1)
            s.box((a - 0.62, a + 0.62), (y - 0.52, y + 0.01), (z - 0.03, z + UP / 2), looks.CEMENT, -5, 0.015)
        for row in range(ROWS):
            y, z = FIRST + DEEP * row, FLOOR + UP * row
            s.box(
                (a - 0.6, a + 0.6),
                (y - 0.026, y + 0.09),
                (z - 0.05, z + 0.017),
                looks.YELLOW_PAINT,
                s.random.uniform(-10, 4),
                0.006,
            )


def rooms(s):
    """The house behind the steps, whose front looks to the road at the back of the stand."""
    wide = (2 * HALF - 0.7) / 7
    middle = [-HALF + 0.35 + wide * (i + 0.5) for i in range(7)]
    back = []
    for i, x in enumerate(middle):
        if i == 3:
            back.append(civic.door(-x, 0.05, 2.9, 2.95, works.BRIGHT_BLUE, works.WHITE, leaves=2))
            continue
        back.append(civic.pierced(-x, 3.72, 2.6, 0.78, 9, 3))
        if i in (1, 5):
            back.append(civic.door(-x, 0.05, 2.1, 2.55, works.RED, works.WHITE, leaves=2))
        else:
            back.append(civic.panes(-x, 1.32, 1.9, 1.10, looks.WHITE_PAINT, 3, barred=True))
    civic.hull(s, (-HALF, HALF), (BACK + 0.01, FRONT), (0.02, HIGH), looks.CREAM, {"back": back}, NAVY, 0.95)
    s.box((-HALF - 0.16, HALF + 0.16), (BACK + 0.02, FRONT + 0.36), (HIGH, HIGH + 0.22), looks.CEMENT, 0, 0.03, 2)
    with s.at(moved(y=FRONT, turn=math.pi)):
        for i in range(8):
            x = -HALF + 0.35 + wide * i
            s.box((x - 0.24, x + 0.24), (-0.30, 0.0), (0.0, HIGH - 0.01), looks.CREAM, -5, 0.03, 2)
            s.box((x - 0.27, x + 0.27), (-0.33, 0.0), (0.0, 0.95), NAVY, 0, 0.025)
            if i < 7:
                s.box((x + 0.24, x + wide - 0.24), (-0.10, 0.0), (2.98, 3.14), NAVY, 0, 0.012)
        for i, x in enumerate(middle):
            if i in (0, 2, 4, 6):
                s.box((x - 1.5, x + 1.5), (-0.60, 0.0), (2.62, 2.72), looks.CEMENT, -6, 0.015)
                signs.sign_small(s, x - 1.75, 1.6, 0.62, 0.36, looks.WHITE_BOARD, "GUICHET", looks.BLUE)
                s.box((x - 1.05, x + 1.05), (-0.28, 0.0), (1.20, 1.27), looks.WOOD, 0, 0.01)
        for way in (-1, 1):
            with s.at(moved(way * 1.78, -0.56)):
                s.turned(
                    [(0.20, 0.0), (0.20, 0.25), (0.15, 0.30), (0.15, 3.1), (0.20, 3.2), (0.20, 3.27)], EARTH_RED, 0, 18
                )
        s.box((-2.2, 2.2), (-0.82, 0.02), (3.27, 3.50), EARTH_RED, 5, 0.03, 2)
        for i in range(2):
            s.box((-1.5, 1.5), (-0.88 + 0.32 * i, 0.0), (0.0, 0.10 + 0.10 * i), looks.CEMENT, -4 * i, 0.012)
        with s.at(moved(y=-0.03)):
            signs.words(s, "STADE", 0, 4.30, 0.95, looks.RED, 0.03, 0.07)
        for x in (middle[1], middle[5]):
            things.lamp(s, x - 1.6, 2.2)


def low_wall(s):
    y = FIRST - 0.16
    for i in range(10):
        a, b = (-HALF - 0.1 + (2 * HALF + 0.2) * (i + e) / 10 for e in (0, 1))
        s.box((a + 0.003, b - 0.003), (y - 0.13, y + 0.13), (0.0, 1.52), looks.CREAM, s.random.uniform(-6, 3), 0.025, 2)
        s.box(
            (a + 0.003, b - 0.003),
            (y - 0.145, y + 0.02),
            (1.0, 1.36),
            (looks.BLUE[0], "plaster"),
            s.random.uniform(-6, 3),
            0.008,
        )
    works.rail(s, [(-HALF + 0.05, y, 1.5), (HALF - 0.05, y, 1.5)], works.STEEL, 0.62, 2.9)


def roof(s):
    """Sheets on beams that reach far over the seats."""
    y0, y1, z0, z1 = FIRST - 1.06, FRONT + 1.03, 9.72, 8.35
    slope = roofs.Slope((-HALF - 1.2, HALF + 1.2), (y1, z1), (y0, z0))
    roofs.sheets(s, slope, 1.45, 4, 0.363, 0.030, 3, look=works.SHEETS, by_chance=True)

    def at(y):
        return z1 + (z0 - z1) * (y1 - y) / (y1 - y0) - 0.06

    for i in range(7):
        x = -HALF + 1.0 + (2 * HALF - 2.0) * i / 6
        post = BACK + 1.0
        s.box((x - 0.16, x + 0.16), (post - 0.22, post + 0.22), (HIGH + 0.2, at(post) - 1.0), looks.CREAM, 0, 0.03, 2)
        s.box((x - 0.24, x + 0.24), (post - 0.3, post + 0.3), (at(post) - 1.02, at(post) - 0.95), looks.IRON, 0, 0.006)
        top = [Vector((x, y, at(y) - 0.12)) for y in (y1 - 0.15, y0 + 0.15)]
        s.tube(top, 0.075, works.STEEL, 0, 8)
        low = [(y1 - 0.3, 0.24), (post, 0.92), (-1.4, 0.84), (y0 + 0.4, 0.24)]
        s.tube([(x, y, at(y) - h) for y, h in low], 0.065, works.STEEL, -5, 8)
        y, down, line = y1 - 0.9, False, []
        while y > y0 + 0.9:
            depth = next(h0 + (h1 - h0) * (a - y) / (a - b) for (a, h0), (b, h1) in zip(low, low[1:]) if a >= y >= b)
            line.append((x, y, at(y) - (depth if down else 0.12)))
            y, down = y - 0.72, not down
        for a, b in zip(line, line[1:]):
            s.tube([a, b], 0.034, works.STEEL, 4, 6)
    for i in range(6):
        y = y0 + 0.5 + (y1 - y0 - 1.0) * i / 5
        s.box(
            (slope.x[0] + 0.1, slope.x[1] - 0.1), (y - 0.03, y + 0.03), (at(y) - 0.05, at(y) + 0.03), works.STEEL, -4, 0
        )
    roofs.gutter(s, slope.x, y1 + 0.05, z1 - 0.02, 0.09)
    for way in (-1, 1):
        x = way * (HALF + 0.24)
        roofs.pipe(
            s,
            [
                (x, y1 + 0.03, z1 - 0.12),
                (x, y1 - 0.2, z1 - 0.5),
                (x, 4.35, HIGH + 1.0),
                (x, 4.2, HIGH + 0.6),
                (x, 4.2, 0.1),
            ],
            0.055,
        )
    s.box((slope.x[0], slope.x[1]), (y0 - 0.06, y0 + 0.01), (z0 - 0.84, z0 + 0.09), works.YELLOW, 0, 0.012, 2)
    with s.at(moved(y=y0 - 0.06)):
        signs.words(s, "STADE MUNICIPAL", 0, z0 - 0.37, 0.62, looks.DARK, 0.01, 0.04)
        for way in (-1, 1):
            signs.words(s, "ALLEZ LES ZEBUS", way * 14.2, z0 - 0.37, 0.42, looks.RED, 0.01, 0.03)
    for i in range(6):
        x = -HALF + 4.5 + (2 * HALF - 9.0) * i / 5
        s.box((x - 0.35, x + 0.35), (-3.4, -3.2), (at(-3.3) - 0.36, at(-3.3) - 0.26), works.STEEL, 0, 0.012)
        s.box((x - 0.31, x + 0.31), (-3.37, -3.23), (at(-3.3) - 0.385, at(-3.3) - 0.355), looks.BULB, 0, 0.006)


def stand(s):
    steps(s, (-HALF, HALF), ROWS, FIRST, FLOOR, DEEP, UP, BACK)
    seats(s)
    low_wall(s)
    rooms(s)
    roof(s)


def terrace(s):
    """Open steps, for those who paid less, with benches whose paint people wore off."""
    half, rows, deep, up, first, low, back = 16.0, 6, 0.80, 0.44, -2.58, 0.75, 2.82
    top = low + up * (rows - 1)
    steps(s, (-half, half), rows, first, low, deep, up, back, piece=8.0)
    ways = (-8.0, 0.0, 8.0)
    for row in range(rows):
        for i, look in enumerate(
            ((looks.GREEN[0], "plaster"), looks.RED_WALL, looks.YELLOW_WALL, (looks.BLUE[0], "plaster"))
        ):
            a, b = -half + 0.2 + 8 * i + (0.45 if i else 0), -half + 7.8 + 8 * i - (0.45 if i < 3 else 0)
            for j in range(3):
                p, q = (a + (b - a) * (j + e) / 3 for e in (0, 1))
                y, z = first + deep * row, low + up * row
                s.box(
                    (p + 0.015, q - 0.015),
                    (y - 0.035, y + 0.36),
                    (z - 0.10, z + 0.055),
                    look,
                    s.random.uniform(-10, 5),
                    0.018,
                    2,
                )
    for a in ways:
        for row in range(rows):
            y, z = first + deep * row, low + up * (row - 1)
            s.box((a - 0.55, a + 0.55), (y - 0.36, y + 0.02), (max(0.0, z - 0.02), z + 0.23), looks.CEMENT, -5, 0.02, 2)
    s.box((-half - 0.05, half + 0.05), (back, back + 0.16), (0.0, top + 0.40), looks.CREAM, 0, 0.012)
    s.box((-half - 0.05, half + 0.05), (back + 0.1, back + 0.18), (0.0, 0.8), NAVY, 0, 0.01)
    s.box((-half - 0.12, half + 0.12), (back - 0.07, back + 0.23), (top + 0.40, top + 0.53), looks.CEMENT, 0, 0.025, 2)
    works.rail(
        s, [(-half + 0.1, back + 0.08, top + 0.52), (half - 0.1, back + 0.08, top + 0.52)], works.STEEL, 0.8, 2.0
    )
    for i in range(9):
        x = -half + 0.25 + (2 * half - 0.5) * i / 8
        s.loft(
            [
                [(x + a * 0.17, back + 0.14 + d, z) for a, d in ((-1, 0), (1, 0), (1, out), (-1, out))]
                for z, out in ((0.0, 0.52), (0.5, 0.50), (top + 0.2, 0.18))
            ],
            looks.CEMENT,
            -4,
        )

    def ground(y):
        return low + (top - low) * (y - first) / (deep * (rows - 1))

    for a in (-half + 0.06, *(w + q for w in ways for q in (-0.6, 0.6)), half - 0.06):
        s.tube(
            [
                (a, first + 0.1, low),
                (a, first + 0.1, ground(first + 0.1) + 0.78),
                (a, first + 0.22, ground(first + 0.22) + 0.92),
                (a, back - 0.3, ground(back - 0.3) + 0.92),
            ],
            0.026,
            works.YELLOW,
            0,
            8,
        )
        for row in (2, 4):
            y = first + deep * row + 0.12
            s.tube([(a, y, low + up * row), (a, y, ground(y) + 0.92)], 0.022, works.YELLOW, 0, 7)
    works.rail(s, [(-half, first - 0.85, 0.012), (half, first - 0.85, 0.012)], works.STEEL, 1.0, 2.0)
