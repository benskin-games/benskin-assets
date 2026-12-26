"""The monument of a crossroads: three blades of concrete that lean on each other, under a wheel, on a round island."""

import math

from . import looks, signs, things
from .solid import moved

BLADES = (
    (-math.pi / 6, looks.BLUE_BASE, 0.0),
    (math.pi / 2, looks.RED_WALL, 0.9),
    (7 * math.pi / 6, looks.YELLOW_WALL, 0.0),
)
# Distance from the middle, half its width and half its thickness at four heights.
SHAPE = ((1.45, 0.62, 0.26, 1.3), (1.05, 0.50, 0.22, 4.5), (0.78, 0.38, 0.18, 8.0), (0.95, 0.22, 0.14, 11.0))
WHEEL = 13.3


def across(z, more):
    """The measures of a blade at a height, on a smooth line through the four that are given."""
    heights = [row[3] + (more if i == 3 else 0) for i, row in enumerate(SHAPE)]
    result = []
    for k in range(3):
        total = 0.0
        for i, a in enumerate(heights):
            part = SHAPE[i][k]
            for j, b in enumerate(heights):
                if j != i:
                    part *= (z - b) / (a - b)
            total += part
        result.append(total)
    return result


def blade(s, turn, look, more):
    with s.at(moved(turn=turn)):
        low, high, count = 1.3, 11.0 + more, 8
        for n in range(count):
            a, b = low + (high - low) * n / count, low + (high - low) * (n + 1) / count
            rings = []
            for i in range(4):
                z = a + (b - 0.012 - a) * i / 3
                x, w, t = across(z, more)
                c = 0.035
                line = [
                    (-t, -w + c),
                    (-t + c, -w),
                    (t - c, -w),
                    (t, -w + c),
                    (t, w - c),
                    (t - c, w),
                    (-t + c, w),
                    (-t, w - c),
                ]
                rings.append([(x + p, q, z) for p, q in line])
            s.loft(rings, look, s.random.uniform(-5, 5))
            # The joint between two pieces shows raw concrete.
            x, w, t = across(b, more)
            if n < count - 1:
                s.box((x - t + 0.02, x + t - 0.02), (-w + 0.02, w - 0.02), (b - 0.03, b + 0.018), looks.CEMENT, -10, 0)
        for way in (-1, 1):
            rows = []
            for i in range(13):
                z = 1.36 + (high - 0.15 - 1.36) * i / 12
                x, w, t = across(z, more)
                rows.append(
                    [
                        (x + p, way * (w * 0.62 + q), z)
                        for p, q in ((t - 0.01, -0.03), (t + 0.045, -0.022), (t + 0.045, 0.022), (t - 0.01, 0.03))
                    ]
                )
            s.loft(rows, looks.CREAM)
        x, w, t = across(2.6, more)
        with s.at(moved(x + t + 0.03, 0, 0, turn=math.pi / 2)):
            for z in (3.4, 5.2, 7.0):
                a, b, c = across(z, more)
                with s.at(moved(0, (x + t) - (a + c) + 0.04, z, tilt=math.pi / 2)):
                    s.turned(
                        [(b * 0.42, -0.03), (b * 0.42, 0.02), (b * 0.34, 0.035), (b * 0.34, -0.03)], looks.CREAM, 0, 18
                    )
                    s.turned([(b * 0.12, -0.03), (b * 0.12, 0.045)], looks.CREAM, 0, 10)
            things.fallen_plaster(s, (-0.2, 0.15, 0.05)[round(more > 0) + (turn > 2)], 2.35, 0.38, 0.5)
            s.box((-0.42, 0.42), (-0.10, 0.10), (1.36, 1.86), looks.PALE_STONE, 0, 0.02, 2)


def hexagon(s, r, z, look):
    """One step with six sides, clad with tiles."""
    s.turned([(r - 0.04, z[0]), (r - 0.04, z[1] - 0.05), (r - 0.10, z[1] - 0.04)], looks.CEMENT, -14, 6)
    half, out = r * math.sin(math.pi / 6), r * math.cos(math.pi / 6)
    for k in range(6):
        with s.at(moved(turn=k * math.pi / 3)):
            rows = max(1, round((z[1] - z[0]) / 0.29))
            count = round(2 * half / 0.34)
            for i in range(count):
                a, b = -half + 2 * half * i / count, -half + 2 * half * (i + 1) / count
                for j in range(rows):
                    if s.random.random() < 0.05:
                        continue
                    c, d = z[0] + (z[1] - 0.05 - z[0]) * j / rows, z[0] + (z[1] - 0.05 - z[0]) * (j + 1) / rows
                    s.box(
                        (a + 0.006, b - 0.006),
                        (-out - 0.012, -out + 0.03),
                        (c + 0.006, d - 0.006),
                        look,
                        s.random.uniform(-9, 5),
                        0.005,
                    )
            line = [
                (-half - 0.02, -out - 0.04),
                (half + 0.02, -out - 0.04),
                (half * 0.80, -out * 0.80),
                (-half * 0.80, -out * 0.80),
            ]
            s.loft([[(x, y, c) for x, y in line] for c in (z[1] - 0.06, z[1])], look, s.random.uniform(-6, 4))


def island(s):
    count = 32
    for i in range(count):
        with s.at(moved(turn=2 * math.pi * (i + 0.5) / count)):
            look = looks.RED_WALL if i // 2 % 2 else looks.CREAM
            s.box((4.33, 4.70), (-0.425, 0.425), (0.0, 0.33), look, s.random.uniform(-9, 3), 0.04, 2)
    s.turned([(4.42, 0.02), (4.38, 0.25), (3.6, 0.31), (2.4, 0.34)], looks.CLAY, -6, 40)
    # Stones, tufts of grass and small bushes.
    for i in range(170):
        q, r = s.random.uniform(0, 2 * math.pi), s.random.uniform(3.0, 4.2)
        with s.at(moved(r * math.cos(q), r * math.sin(q), 0.26, turn=q)):
            for _ in range(5):
                lean, turn, high = s.random.uniform(0.05, 0.17), s.random.uniform(0, 6.3), s.random.uniform(0.12, 0.30)
                x, y = math.cos(turn), math.sin(turn)
                s.loft(
                    [
                        [(-0.014 * y, 0.014 * x, 0), (0.014 * y, -0.014 * x, 0), (0.006 * x, 0.006 * y, 0)],
                        [
                            (x * lean - 0.004 * y, y * lean + 0.004 * x, high),
                            (x * lean + 0.004 * y, y * lean - 0.004 * x, high),
                            (x * lean, y * lean, high + 0.02),
                        ],
                    ],
                    looks.LEAF,
                    s.random.uniform(-22, 12),
                )
    for i in range(6):
        q = 0.35 + i * math.pi / 3
        bush(s, 3.45 * math.cos(q), 3.45 * math.sin(q), 0.28, 0.42)


def bush(s, x, y, z, r):
    """A low bush: many leaves that point to all sides."""
    for i in range(60):
        turn, up = s.random.uniform(0, 2 * math.pi), s.random.uniform(0.1, 1.45)
        with s.at(moved(x, y, z, turn=turn, tilt=up)):
            long, w = r * s.random.uniform(0.75, 1.1), 0.045
            s.loft(
                [
                    [(-w * e, long * t, 0.0), (0, long * t, -0.012), (w * e, long * t, 0.0), (0, long * t, 0.006)]
                    for t, e in ((0.30, 0.2), (0.65, 1.0), (1.0, 0.1))
                ],
                looks.LEAF,
                s.random.uniform(-26, 14),
            )


def chain(s):
    """Posts around the steps, with a chain that hangs between them."""
    spots = [(3.12 * math.cos(i * math.pi / 3), 3.12 * math.sin(i * math.pi / 3)) for i in range(7)]
    for a, b in zip(spots, spots[1:]):
        with s.at(moved(*a, 0.28)):
            s.turned(
                [(0.08, 0.0), (0.075, 0.55), (0.10, 0.58), (0.10, 0.64), (0.05, 0.72), (0.02, 0.75)], looks.CREAM, 0, 10
            )
        for i in range(24):
            t = (i + 0.5) / 24
            z = 0.80 - 0.28 * 4 * t * (1 - t)
            x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            turn = math.atan2(b[1] - a[1], b[0] - a[0])
            with s.at(moved(x, y, z, turn=turn, tilt=0.0 if i % 2 else math.pi / 2)):
                s.box((-0.075, 0.075), (-0.012, 0.012), (-0.028, 0.028), looks.IRON, 0, 0.004)


def middle(s):
    """The ring that holds the blades together, and the pole of the wheel."""
    sides = 24
    for i in range(sides):
        with s.at(moved(turn=2 * math.pi * (i + 0.5) / sides)):
            half = 1.22 * math.tan(math.pi / sides)
            s.box((1.0, 1.22), (-half + 0.004, half - 0.004), (6.86, 7.14), looks.CREAM, s.random.uniform(-5, 3), 0.02)
    for k in range(3):
        q = math.pi / 6 + 2 * math.pi * k / 3
        s.tube(
            [(0.05 * math.cos(q), 0.05 * math.sin(q), 7.0), (1.05 * math.cos(q), 1.05 * math.sin(q), 7.0)],
            0.05,
            looks.IRON,
            0,
            8,
        )
        s.tube(
            [(0.05 * math.cos(q), 0.05 * math.sin(q), 6.2), (1.05 * math.cos(q), 1.05 * math.sin(q), 6.92)],
            0.03,
            looks.IRON,
            0,
            8,
        )
    for a, b, r in ((1.3, 7.2, 0.11), (7.15, 12.2, 0.085)):
        s.tube([(0, 0, a), (0, 0, b)], r, looks.ZINC, -8, 12)
        s.tube([(0, 0, a + 0.02), (0, 0, a + 0.14)], r + 0.05, looks.ZINC, -14, 12)


def ring(s, r, thick, deep, sides, look):
    """An upright ring of a square section around the hub."""
    rows = []
    for i in range(sides):
        a = 2 * math.pi * i / sides
        rows.append(
            [
                s.vert((q * math.cos(a), y, WHEEL + q * math.sin(a)))
                for q, y in (
                    (r - thick, -deep * 0.7),
                    (r, -deep),
                    (r + thick, -deep * 0.7),
                    (r + thick, deep * 0.7),
                    (r, deep),
                    (r - thick, deep * 0.7),
                )
            ]
        )
    new = s.mesh.faces.new
    s.close(
        [
            new((rows[i][j], rows[i][(j + 1) % 6], rows[(i + 1) % sides][(j + 1) % 6], rows[(i + 1) % sides][j]))
            for i in range(sides)
            for j in range(6)
        ],
        look,
    )


def wheel(s):
    """The wheel of a motorcycle, as large as two men: a tyre, a rim, spokes and a hub."""
    ring(s, 1.16, 0.10, 0.13, 40, looks.YELLOW_PAINT)
    ring(s, 1.00, 0.045, 0.09, 40, looks.WHITE_PAINT)
    for i in range(40):
        with s.at(moved(0, 0, WHEEL)), s.at(moved(roll=2 * math.pi * i / 40)):
            s.box((-0.05, 0.05), (-0.10, 0.10), (1.235, 1.285), looks.YELLOW_PAINT, -8, 0)
    for i in range(6):
        with s.at(moved(0, 0, WHEEL)), s.at(moved(roll=math.pi * i / 3 + math.pi / 6)):
            s.loft(
                [
                    [(-w, -d, z), (w, -d, z), (w, d, z), (-w, d, z)]
                    for w, d, z in ((0.085, 0.075, 0.12), (0.05, 0.05, 0.6), (0.075, 0.06, 0.99))
                ],
                looks.YELLOW_PAINT,
            )
    with s.at(moved(0, 0, WHEEL, tilt=math.pi / 2)):
        s.turned(
            [(0.10, -0.20), (0.22, -0.17), (0.24, -0.08), (0.24, 0.08), (0.22, 0.17), (0.10, 0.20)],
            looks.YELLOW_PAINT,
            4,
            20,
        )
        s.turned([(0.05, -0.25), (0.05, 0.25)], looks.IRON, 0, 8)


def plaque(s):
    with s.at(moved(0, -2.62, 0.30, tilt=-0.35)):
        s.box((-0.62, 0.62), (0.0, 0.16), (0.0, 0.62), looks.PALE_STONE, 0, 0.02, 2)
        s.box((-0.54, 0.54), (-0.025, 0.02), (0.07, 0.55), looks.DARK, 10, 0.006)
        signs.words(s, "ASHIA", 0, 0.42, 0.16, looks.YELLOW, -0.025, 0.012)
        signs.words(s, "LE GRAND VIRAGE", 0, 0.20, 0.085, looks.YELLOW, -0.025, 0.010, 0.95)


def lamps(s):
    for q in (math.pi / 2 - 0.45, 7 * math.pi / 6 + 0.45, -math.pi / 6 - 0.45):
        with s.at(moved(3.75 * math.cos(q), 3.75 * math.sin(q), 0.26, turn=q - math.pi / 2)):
            s.box((-0.2, 0.2), (-0.16, 0.16), (0, 0.12), looks.CEMENT, 0, 0.02)
            for e in (-0.17, 0.17):
                s.box((e - 0.01, e + 0.01), (-0.03, 0.03), (0.10, 0.36), looks.IRON, 0, 0)
            with s.at(moved(0, 0, 0.33, tilt=0.8)):
                s.box((-0.155, 0.155), (-0.10, 0.02), (-0.13, 0.13), looks.IRON, 5, 0.02)
                s.box((-0.13, 0.13), (-0.115, -0.09), (-0.105, 0.105), looks.BULB, 0, 0.004)


def build(s):
    island(s)
    hexagon(s, 2.7, (0.2, 0.85), looks.CREAM)
    hexagon(s, 2.05, (0.85, 1.35), looks.CREAM)
    for turn, look, more in BLADES:
        blade(s, turn, look, more)
    middle(s)
    wheel(s)
    plaque(s)
    chain(s)
    lamps(s)
