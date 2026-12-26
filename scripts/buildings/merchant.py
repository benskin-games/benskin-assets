"""The house of an old trading company: arches below, a gallery above, and a wide red roof with four slopes."""

import math

from . import civic, fittings, goods, looks, openings, roofs, signs, things
from .solid import moved

X, FRONT, WALL, BACK = (-7.0, 7.0), -4.5, -2.3, 4.5
FLOOR, UPPER, TOP = 0.45, 4.15, 7.3
EAVES = (8.0, 5.5, TOP)
CORNER = 4.4


class Edition:
    """What differs between the two houses."""

    def __init__(self, corners, spring, high, sign, wood):
        self.corners, self.spring, self.high, self.sign, self.wood = corners, spring, high, sign, wood
        self.ends = (-CORNER, CORNER) if corners else X


def arch(a, b, spring, steps=12):
    """The points of a half circle from a to b that starts at the height `spring`."""
    r, x = (b - a) / 2, (a + b) / 2
    turns = [math.pi * i / steps for i in range(steps + 1)]
    return [(x - r * math.cos(q), spring + r * math.sin(q)) for q in turns]


def arcade(s, ends, count, pier, spring, z, deep):
    """A wall of arches that stands at y = 0, each with a raised rim and small capitals."""
    low, high = z
    step = (ends[1] - ends[0] - pier) / count
    outline, gaps = [(ends[0], low)], []
    for i in range(count):
        a = ends[0] + pier + step * i
        gaps.append((a, a + step - pier))
        outline += [(a, low), *arch(a, a + step - pier, spring), (a + step - pier, low)]
    s.plate([*outline, (ends[1], low), (ends[1], high), (ends[0], high)], (0.0, deep), looks.CREAM)
    for a, b in gaps:
        inner, outer = arch(a, b, spring), arch(a - 0.13, b + 0.13, spring)
        for n in range(len(inner) - 1):
            rings = [
                [(*p, y) for p, y in ((inner[k], -0.045), (outer[k], -0.045), (outer[k], 0.01), (inner[k], 0.01))]
                for k in (n, n + 1)
            ]
            s.loft([[(x, y, c) for x, c, y in ring] for ring in rings], looks.CREAM, 6 if n % 2 else -2)
        x, c = (a + b) / 2, spring + (b - a) / 2
        s.plate(
            [(x - 0.09, c - 0.03), (x + 0.09, c - 0.03), (x + 0.13, c + 0.24), (x - 0.13, c + 0.24)],
            (-0.08, 0.02),
            looks.CEMENT,
        )
    for i in range(count + 1):
        x = ends[0] + pier / 2 + step * i
        for grow, c, d in ((0.05, spring - 0.16, spring - 0.06), (0.08, spring - 0.07, spring - 0.005)):
            e = pier / 2 + grow
            s.box(
                (max(x - e, ends[0] - 0.05), min(x + e, ends[1] + 0.05)),
                (-grow, deep + grow),
                (c, d),
                looks.CREAM,
                3,
                0.012,
            )
        e = pier / 2 + 0.04
        s.box(
            (max(x - e, ends[0] - 0.03), min(x + e, ends[1] + 0.03)),
            (-0.04, deep + 0.04),
            (low - 0.005, low + 0.62),
            looks.GREY_WALL,
            0,
            0.02,
        )
    return gaps


def ground(s):
    s.box((-7.3, 7.3), (-4.8, 4.8), (0.0, FLOOR), looks.FLOOR, 0, 0.03, 2)
    s.box((-1.3, 1.3), (-5.44, -4.75), (0.0, 0.15), looks.CEMENT, 0, 0.025, 2)
    s.box((-1.3, 1.3), (-5.12, -4.75), (0.14, 0.30), looks.CEMENT, -6, 0.025, 2)
    for i in range(16):
        for j in range(3):
            a, b = -6.88 + 0.86 * i, -4.72 + 0.80 * j
            tone = -12 if (i + j) % 2 else 4
            s.box((a + 0.005, a + 0.855), (b + 0.005, b + 0.795), (FLOOR - 0.01, FLOOR + 0.006), looks.CEMENT, tone, 0)


def shut_window(x, z, w, h, wood, open_=(0.0, 0.0), cloth=None):
    """A window behind two leaves with slats. An angle of 0 is a leaf that is shut."""

    def draw(s):
        civic.dark(s, x, z, w, h)
        if any(open_):
            openings.louvres(s, x, z + 0.05, w - 0.1, h - 0.1, round(h / 0.15))
        civic.frame(s, x, z, w, h, wood, 0.05)
        civic.ledge(s, x, z, w)
        s.box((x - w / 2 - 0.10, x + w / 2 + 0.10), (-0.07, 0.03), (z + h + 0.02, z + h + 0.12), looks.CREAM, 5, 0.015)
        for way, angle in zip((-1, 1), open_):
            out = 0.012 if angle else -0.055
            with s.at(moved(x + way * (w / 2 + out), -0.045, z + 0.01, turn=way * angle)):
                openings.shutter(s, -way * (w / 2 + (-0.004 if angle else -0.058)), h - 0.02, wood, 6)

    return civic.Opening(x, z, w, h, draw)


def store(s):
    """What one sees through the open door in the middle: sacks and a shelf of goods."""
    openings.room(s, 0, FLOOR, 1.2, 2.45, 1.5, looks.INSIDE, floor=looks.FLOOR)
    for z in (1.0, 1.5, 2.0):
        s.box((-0.6, 0.6), (1.25, 1.62), (z, z + 0.03), looks.PALE_WOOD, 0, 0)
        fittings.stock(s, (-0.58, 0.58), 1.44, z + 0.03, 0.34)
    goods.sack(s, 0.34, 1.0, FLOOR, turn=0.2)
    goods.sack(s, -0.36, 0.95, FLOOR, turn=-0.3)


def body(s, it):
    wood, spots = it.wood, (-0.4, 2.4)
    front = [
        civic.door(0, FLOOR, 1.2, 2.45, wood, wood, 1.25, 2, store),
        *(civic.door(x, FLOOR, 1.2, 2.45, wood, wood, 0.0, 2) for x in (-3.2, 3.2)),
        *(civic.door(x, UPPER, 1.1, 2.2, wood, wood, 1.3 * (x > 0), 2, simple=True) for x in (-3.2, 0, 3.2)),
    ]

    def side(way):
        angles = [(0, 0), (2.9, 2.8), (2.95, 0), (0, 0)]
        s.random.shuffle(angles)
        rows = [(way * y, z) for z in (1.45, 4.9) for y in spots]
        return [shut_window(y, z, 0.9, 1.5, wood, angles.pop()) for y, z in rows]

    back = [
        civic.door(4.6, FLOOR, 1.0, 2.2, wood, wood),
        *(shut_window(x, 1.45, 0.9, 1.4, wood, a) for x, a in ((1.6, (0, 0)), (-1.6, (2.9, 2.9)), (-4.6, (0, 0)))),
        *(
            shut_window(x, 4.9, 0.9, 1.5, wood, a)
            for x, a in ((4.6, (2.8, 2.95)), (1.6, (0, 0)), (-1.6, (2.9, 0)), (-4.6, (0, 0)))
        ),
    ]
    walls = {"front": front, "back": back, "left": side(-1), "right": side(1)}
    civic.hull(s, X, (WALL, BACK), (0.44, TOP), looks.CREAM, walls, looks.GREY_WALL, 1.05)
    for name in ("back", "left", "right"):
        place, ends = civic.side(name, X, (WALL, BACK))
        with s.at(place):
            inset = 0.02 if name == "back" else 0.0
            s.box(
                (ends[0] - 0.06 + inset, ends[1] + 0.06 - inset), (-0.07, 0.03), (3.88, UPPER), looks.CREAM, 0, 0.03, 2
            )
            low, high = ends[0] + 0.12, ends[1] - 0.12
            things.fallen_plaster(s, low + 1.1, 1.25, 0.8, 0.5)
            things.fallen_plaster(s, high - 1.0, 3.55, 0.7, 0.4)
            fittings.drain(s, low + 0.12, FLOOR, 7.15, looks.ZINC)


def gallery(s, it):
    a, b = it.ends
    s.box((-7.06, 7.06), (FRONT - 0.10, WALL + 0.02), (3.86, UPPER - 0.05), looks.CEMENT, 0, 0.03, 2)
    s.box((-7.10, 7.10), (FRONT - 0.14, FRONT + 0.05), (UPPER - 0.09, UPPER + 0.03), looks.CREAM, 0, 0.025, 2)
    xs = [a + 0.25 + (b - a - 0.5) * i / 6 for i in range(7)]
    y = FRONT + 0.17
    for x in xs:
        s.box((x - 0.15, x + 0.15), (y - 0.15, y + 0.15), (UPPER, 7.12), looks.CREAM, 0, 0.03, 2)
        for grow, c, d in ((0.05, UPPER + 0.01, UPPER + 0.24), (0.04, 6.78, 6.86), (0.08, 6.85, 6.97)):
            e = 0.15 + grow
            s.box((x - e, x + e), (y - e, y + e), (c, d), looks.CREAM, 4, 0.02)
    s.box((a, b), (y - 0.14, y + 0.14), (7.02, TOP - 0.02), looks.OLD_WOOD, 0, 0.012)
    for p, q in zip(xs, xs[1:]):
        balusters(s, (p + 0.16, q - 0.16), y, it)
        # Two small braces under the beam.
        for x, way in ((p + 0.15, 1), (q - 0.15, -1)):
            s.plate(
                [(x, 6.5), (x + way * 0.06, 6.5), (x + way * 0.42, 7.0), (x + way * 0.42, 7.06), (x, 7.06)],
                (y - 0.035, y + 0.035),
                it.wood,
            )
    if not it.corners:
        for way in (-1, 1):
            place = moved(way * 6.83, 0, turn=math.pi / 2)
            with s.at(place):
                balusters(s, (FRONT + 0.34, WALL - 0.02), 0.0, it)
                s.box((FRONT + 0.3, WALL), (-0.12, 0.12), (7.03, TOP - 0.03), looks.OLD_WOOD, 0, 0.012)
    s.box((a + 0.02, b - 0.02), (FRONT + 0.32, WALL), (7.20, 7.23), looks.OLD_WOOD, -8, 0)
    for x in (-3.2, 0.0, 3.2):
        things.bulb(s, x, -3.3, 6.75, 0.45)
    things.bench(s, -1.6, -2.75, UPPER, 1.6)
    things.plant(s, 1.55, -4.0, UPPER, 1.0)
    things.washing(
        s, (-4.0, -2.9, 6.2), (-1.4, -2.9, 6.2), ((0.1, 0.8, 0.9, looks.WAX_PRINT), (0.5, 0.6, 0.7, looks.PALE_CLOTH))
    )


def balusters(s, x, y, it):
    """The rail of the gallery between two posts."""
    s.box(x, (y - 0.08, y + 0.08), (UPPER, UPPER + 0.12), looks.CREAM, 0, 0.015)
    s.box(x, (y - 0.10, y + 0.10), (UPPER + 0.90, UPPER + 1.02), looks.CREAM, 2, 0.02, 2)
    if it.corners:
        count = max(2, round((x[1] - x[0]) / 0.26))
        for i in range(count):
            with s.at(moved(x[0] + (x[1] - x[0]) * (i + 0.5) / count, y, UPPER)):
                line = [
                    (0.055, 0.11),
                    (0.055, 0.20),
                    (0.035, 0.24),
                    (0.075, 0.42),
                    (0.065, 0.52),
                    (0.032, 0.72),
                    (0.055, 0.80),
                    (0.055, 0.91),
                ]
                s.turned(line, looks.CREAM, 0, 6)
    else:
        with s.at(moved(y=y - 0.08)):
            civic.pierced(
                (x[0] + x[1]) / 2, UPPER + 0.12, x[1] - x[0], 0.78, max(3, round((x[1] - x[0]) / 0.33)), 2, looks.CREAM
            ).draw(s)


def corners(s, it):
    """Two closed rooms beside the arches, with a frame of timber upstairs."""
    for way in (-1, 1):
        x = sorted((way * 7.05, way * CORNER))
        y = (FRONT - 0.15, WALL + 0.05)
        middle, sides = (x[0] + x[1]) / 2, "right" if way > 0 else "left"
        below = {
            "front": [shut_window(middle, 1.4, 0.8, 1.4, it.wood)],
            sides: [shut_window(way * -3.45, 1.4, 0.8, 1.4, it.wood, (2.9, 2.9))],
        }
        civic.hull(s, x, y, (0.44, 3.87), looks.CREAM, below, looks.GREY_WALL, 1.05)
        upper = {
            "front": [shut_window(middle, UPPER + 0.95, 0.9, 1.35, it.wood, (2.6, 2.5))],
            sides: [shut_window(way * -3.45, UPPER + 0.95, 0.9, 1.35, it.wood)],
        }
        inner = (x[0] + 0.04, x[1] - 0.04), (y[0] + 0.04, y[1])
        civic.hull(s, *inner, (UPPER - 0.02, TOP - 0.02), looks.CREAM, upper)
        for name in ("front", sides):
            place, ends = civic.side(name, *inner)
            with s.at(place):
                timbers(s, ends, middle if name == "front" else way * -3.45)
        with s.at(moved(y=y[0])):
            things.fallen_plaster(s, middle + 0.75 * way, 3.2 if way > 0 else 1.25, 0.55, 0.4)


def timbers(s, ends, window):
    a, b = ends
    wood = looks.OLD_WOOD

    def upright(x, z=(UPPER + 0.1, TOP - 0.1), out=-0.05):
        s.box((x - 0.07, x + 0.07), (out, 0.02), z, wood, s.random.uniform(-6, 6), 0.012)

    for x in (a + 0.06, window - 0.6, window + 0.6, b - 0.06):
        upright(x)
    for z in (UPPER + 0.05, UPPER + 0.86, TOP - 0.18):
        s.box((a, b), (-0.055, 0.02), (z - 0.065, z + 0.065), wood, s.random.uniform(-6, 6), 0.012)
    for x0, x1 in ((a + 0.14, window - 0.68), (b - 0.14, window + 0.68)):
        if abs(x1 - x0) > 0.2:
            for z0, z1 in ((UPPER + 0.93, 6.2), (UPPER + 0.13, UPPER + 0.78)):
                way = 1 if x1 > x0 else -1
                s.plate([(x0, z0), (x0 + way * 0.12, z0), (x1, z1), (x1 - way * 0.12, z1)], (-0.04, 0.02), wood)


def roof(s, it):
    shape = roofs.Hipped(8.0, 5.5, TOP + 0.04, it.high)
    roofs.hipped(s, shape, 0.86, 0.25, 0.024, 4, 2.7, looks.RED_SHEET)
    x, y = shape.half
    roofs.soffit(s, x - 0.04, y - 0.04, (-7.0, 7.0, -4.5, 4.5), 7.16, 0.25)
    for quarter in range(4):
        half, out = (x, y) if quarter % 2 == 0 else (y, x)
        with s.at(moved(turn=quarter * math.pi / 2)):
            roofs.fascia(s, (-half + 0.014, half - 0.014), -out + 0.016, TOP + 0.03, 0.17)
    slopes = list(shape.sides())
    for quarter, x_, along in ((0, 2.0, 2.2), (0, -3.6, 1.2), (1, 0.5, 2.0), (2, 2.4, 1.6), (3, -1.0, 1.5)):
        with s.at(moved(turn=slopes[quarter][0])):
            roofs.weight(s, slopes[quarter][1], x_, along, "stone")


def forecourt(s, it):
    """What stands under the arches: a lamp in each, sacks, drums and a bench."""
    for x in (-1.66, 1.66):
        s.tube([(x, -3.9, 3.86), (x, -3.9, 3.25)], 0.008, looks.IRON, 0, 5)
        with s.at(moved(x, -3.9, 2.98)):
            s.turned([(0.03, 0.0), (0.09, 0.03), (0.11, 0.20), (0.13, 0.21), (0.04, 0.29)], looks.BULB, 0, 8)
            s.turned([(0.12, 0.19), (0.14, 0.20), (0.05, 0.30), (0.02, 0.31)], looks.IRON, 0, 8)
    things.barrel(s, -1.9, -2.75)
    for i, (x, y) in enumerate(((1.55, -2.7), (2.0, -2.75), (1.8, -3.1))):
        with s.at(moved(z=FLOOR)):
            goods.sack(s, x, y, 0, turn=0.4 * i)
    things.bench(s, -3.2, -3.0, FLOOR, 1.5) if it.corners else things.bench(s, -5.4, -2.8, FLOOR, 1.7)
    if not it.corners:
        for x in (5.0, 5.7):
            s.box((x - 0.3, x + 0.3), (-3.0, -2.45), (FLOOR, FLOOR + 0.55), looks.PALE_WOOD, 0, 0.01)
        s.box((5.05, 5.6), (-2.95, -2.5), (FLOOR + 0.55, FLOOR + 1.0), looks.CARDBOARD, 0, 0.012)


def build_from(s, it):
    ground(s)
    body(s, it)
    with s.at(moved(y=FRONT)):
        gaps = arcade(s, it.ends, 5, 0.5, it.spring, (0.44, 3.87), 0.45)
        with s.at(moved(y=-0.002)):
            x = gaps[2][0] + gaps[2][1]
            signs.words(s, it.sign, x / 2, 3.99, 0.17, looks.OXBLOOD, -0.14, 0.006)
    gallery(s, it)
    if it.corners:
        corners(s, it)
    else:
        for way in (-1, 1):
            with s.at(moved(way * 7.0, turn=way * math.pi / 2)):
                ends = sorted((way * (FRONT + 0.46), way * (WALL - 0.01)))
                arcade(s, ends, 1, 0.3, it.spring, (0.44, 3.87), 0.42)
    roof(s, it)
    forecourt(s, it)


def build(s):
    build_from(s, Edition(True, 2.35, 10.25, "COMPTOIR DU VIEUX PORT", looks.WOOD))


def second(s):
    build_from(s, Edition(False, 2.3, 10.45, "ETABLISSEMENTS DU SOLEIL", looks.GREEN_PAINT))
