"""The hall of a chief: walls of raffia poles, carved posts all around, and a roof of straw as high as a tower."""

import math

from . import looks, openings, things
from .solid import mixed, moved

STRAW = [
    (mixed(laterite_dust=0.52, ripe_plantain=0.10, asphalt=0.38), "wood"),
    (mixed(laterite_dust=0.50, ripe_plantain=0.06, asphalt=0.44), "wood"),
    (mixed(laterite_dust=0.48, laterite_wet=0.08, asphalt=0.44), "wood"),
]
RAFFIA = (mixed(laterite_dust=0.60, laterite=0.18, asphalt=0.22), "wood")
WALL, HALF, HIGH = 4.45, 6.5, 4.0
ROOF = ((6.5, 4.0), (5.2, 5.0), (4.1, 6.2), (3.1, 7.7), (2.2, 9.4), (1.4, 11.3), (0.7, 13.2), (0.12, 14.9))


def radius(z):
    """Half the width of the roof at this height."""
    for (a, low), (b, high) in zip(ROOF, ROOF[1:]):
        if z <= high:
            return a + (b - a) * (z - low) / (high - low)
    return ROOF[-1][0]


def outline(q, z):
    """A point of the unit shape: a square with soft corners at the foot of the roof, round at its top."""
    n = 2.0 + 5.0 * max(0.0, 1 - (z - 4.0) / 8.5) ** 1.5
    c, d = math.cos(q), math.sin(q)
    r = (abs(c) ** n + abs(d) ** n) ** (-1 / n)
    return r * c, r * d


def layer(s, low, high, thick, count, hang):
    """One layer of straw around the roof. The ends of its bundles hang down unevenly."""
    r, points = s.random, []
    bundles = [r.uniform(-1, 1) for _ in range(count // 4 + 1)]
    for i in range(count):
        uneven = 0.6 * bundles[i // 4] + 0.4 * r.uniform(-1, 1)
        points.append((2 * math.pi * i / count, uneven, r.uniform(-1, 1)))
    under, tip, face, top = [], [], [], []
    for q, uneven, bump in points:
        z = low + hang * uneven
        x, y = outline(q, low)
        out = radius(low) + 0.030 * bump
        under.append((x * (out - thick * 1.5), y * (out - thick * 1.5), z + 0.10))
        tip.append((x * (out - 0.02), y * (out - 0.02), z))
        middle = (low + high) / 2
        x, y = outline(q, middle)
        out = radius(middle) + 0.030 * bump + 0.02
        face.append((x * out, y * out, middle))
        x, y = outline(q, high)
        out = max(0.03, radius(high) - thick)
        top.append((x * out, y * out, high))
    s.loft([under, tip, face, top], r.choice(STRAW), r.uniform(-8, 6))


def bundles(s, count=850):
    """Loose bundles that lie on the layers and end at any height, so that no edge runs around without a break."""
    r = s.random
    for _ in range(count):
        z = 4.0 + 9.2 * r.random() ** 1.9
        q, wide, long = r.uniform(0, 2 * math.pi), r.uniform(0.10, 0.24), r.uniform(0.5, 1.1)
        rows = []
        for t, out, narrow in ((0.0, 0.055, 1.0), (0.55, 0.045, 0.8), (1.0, -0.02, 0.4)):
            up = z + long * t * 0.62
            line = []
            for side in (-1, 1):
                turn = q + side * wide * narrow / (2 * radius(up) + 0.2)
                x, y = outline(turn, up)
                line.append((x, y, radius(up) + out, up))
            skin = [(x * e, y * e, u) for x, y, e, u in line]
            rows.append(skin + [(x * (e - 0.06), y * (e - 0.06), u) for x, y, e, u in line[::-1]])
        s.loft(rows, r.choice(STRAW), r.uniform(-16, 12))


def thatch(s):
    low, number = 4.0, 0
    while low < 14.4:
        step = 0.52 if low < 9 else 0.62
        count = max(40, round(radius(low) * 32))
        layer(s, low, min(low + step * 1.55, 14.95), 0.15 if low < 11 else 0.07, count, 0.075)
        low, number = low + step, number + 1
    bundles(s)
    # A knot of straw and a pot close the top, as rain would run in there.
    s.turned(
        [(0.20, 14.45), (0.26, 14.52), (0.17, 14.62), (0.22, 14.70), (0.10, 14.88), (0.03, 15.0)], looks.CLAY, 0, 12
    )
    for z in (6.9, 10.6):
        ring = [(radius(z) + 0.035, 2 * math.pi * i / 40) for i in range(41)]
        s.tube(
            [(r * outline(q, z)[0], r * outline(q, z)[1], z + 0.03 * math.sin(5 * q)) for r, q in ring],
            0.028,
            looks.OLD_WOOD,
            0,
            5,
        )


def frame_of_roof(s):
    """The poles below the straw, that one sees when one stands at the wall."""
    for k in range(4):
        with s.at(moved(turn=k * math.pi / 2)):
            for i in range(11):
                x = -5.0 + i
                lift = 0.02 if i % 2 else 0.0
                s.tube([(x, -6.25, 3.98 + lift), (x * 0.80, -4.4, 5.10 + lift)], 0.045, looks.OLD_WOOD, 0, 6)
            for y, z in ((-6.05, 3.92), (-5.40, 4.32), (-4.75, 4.70)):
                s.tube([(y + 0.05, y, z), (-y - 0.05, y, z)], 0.04, RAFFIA, 0, 6)
            s.box((-5.55, 5.55), (-5.52, -5.28), (3.98 - 0.003 * k, 4.16 - 0.003 * k), looks.OLD_WOOD, 0, 0.02)
    s.box((-4.5, 4.5), (-4.5, 4.5), (4.30, 4.40), looks.DARK, 0, 0)


def poles(s, x, z):
    """Poles of raffia side by side."""
    count = round((x[1] - x[0]) / 0.115)
    step = (x[1] - x[0]) / count
    for i in range(count):
        e = x[0] + step * (i + 0.5)
        lean = s.random.uniform(-0.008, 0.008)
        s.tube([(e, -0.03, z[0]), (e + lean, -0.03, z[1])], step * 0.50, RAFFIA, s.random.uniform(-14, 10), 6)


def diamond(s, x, z, size=0.42):
    """A woven field with a pattern of diamonds, tied on the poles."""
    s.box(
        (x - size - 0.06, x + size + 0.06),
        (-0.115, -0.05),
        (z - size - 0.06, z + size + 0.06),
        looks.OLD_WOOD,
        -8,
        0.01,
    )
    for r, look, out in (
        (size, looks.DARK, 0.125),
        (size * 0.72, looks.PALE_WOOD, 0.135),
        (size * 0.46, looks.OXBLOOD, 0.145),
        (size * 0.2, looks.PALE_WOOD, 0.155),
    ):
        s.plate([(x - r, z), (x, z - r), (x + r, z), (x, z + r)], (-out, -0.10), look)
    for a in (-1, 1):
        for b in (-1, 1):
            c, d = x + a * size * 0.98, z + b * size * 0.98
            s.plate([(c, d), (c - a * size * 0.5, d), (c, d - b * size * 0.5)], (-0.125, -0.10), looks.PALE_WOOD)


def walls(s):
    door = (-0.95, 0.95)
    for k in range(4):
        with s.at(moved(turn=k * math.pi / 2)), s.at(moved(y=-WALL)):
            s.box((-WALL + 0.02 * (k % 2), WALL - 0.02 * (k % 2)), (0.0, 0.10), (0.16, 4.32), looks.MORTAR, -20, 0)
            parts = ((-4.42, door[0]), (door[1], 4.42)) if k == 0 else ((-4.42, 4.42),)
            for part in parts:
                poles(s, part, (0.17, 4.30))
                for z in (0.62, 2.95, 3.55):
                    for up in (0.0, 0.075):
                        s.tube([(part[0], -0.095, z + up), (part[1], -0.095, z + up)], 0.034, looks.PALE_WOOD, -6, 6)
            for x in (-3.3, -1.75, 1.75, 3.3) if k == 0 else (-3.0, -1.0, 1.0, 3.0):
                diamond(s, x, 1.85)


def carved_post(s, x, y, seed):
    """A post cut from one trunk: figures that carry each other, under a head that carries the roof."""
    with s.at(moved(x, y)):
        s.turned([(0.24, 0.03), (0.26, 0.10), (0.20, 0.20)], looks.CEMENT, -10, 12)
        look = (looks.OLD_WOOD, looks.WOOD)[seed % 2]
        s.turned([(0.17, 0.16), (0.18, 0.5), (0.16, 0.62)], look, -8, 10)
        z = 0.60
        for part in range(3):
            kind = (seed + part) % 3
            if kind == 0:
                figure(s, z, look, seed + part)
            elif kind == 1:
                for i in range(5):
                    c = z + 0.2 * i
                    s.turned([(0.13, c), (0.195, c + 0.10), (0.13, c + 0.20)], look, 6 * (i % 2), 8)
            else:
                s.turned([(0.155, z), (0.155, z + 1.0)], look, -4, 10)
                for i in range(4):
                    for j in range(6):
                        with s.at(moved(z=z + 0.14 + 0.24 * i, turn=j * math.pi / 3 + i * 0.52)):
                            s.plate([(-0.07, 0), (0, -0.11), (0.07, 0), (0, 0.11)], (-0.185, -0.13), look, 10)
            z += 1.0
            s.turned([(0.16, z - 0.02), (0.19, z), (0.19, z + 0.05), (0.16, z + 0.07)], look, -10, 10)
        s.turned([(0.15, 3.62), (0.17, 3.75), (0.24, 3.95), (0.24, 4.0)], look, 4, 10)


def figure(s, z, look, seed):
    """A man who sits with his hands on his knees. He looks to the outside."""
    s.turned([(0.15, z), (0.16, z + 0.2), (0.12, z + 0.5), (0.09, z + 0.62)], look, 0, 9)
    with s.at(moved(z=z + 0.78)):
        s.turned([(0.05, -0.19), (0.12, -0.12), (0.145, 0.0), (0.14, 0.10), (0.15, 0.13), (0.09, 0.22)], look, 6, 10)
        s.box((-0.02, 0.02), (-0.18, -0.10), (-0.05, 0.05), look, 12, 0.006)
        s.box((-0.05, 0.05), (-0.155, -0.10), (-0.11, -0.085), looks.DARK, 0, 0)
        for way in (-1, 1):
            s.box((way * 0.055 - 0.025, way * 0.055 + 0.025), (-0.150, -0.10), (0.03, 0.055), looks.PALE_CLOTH, 0, 0)
            s.box((way * 0.145 - 0.018, way * 0.145 + 0.018), (-0.04, 0.03), (-0.05, 0.06), look, -8, 0.005)
    for way in (-1, 1):
        s.tube(
            [(way * 0.10, -0.02, z + 0.56), (way * 0.20, -0.06, z + 0.36), (way * 0.12, -0.21, z + 0.24)],
            0.036,
            look,
            3,
            6,
        )
        s.tube(
            [(way * 0.09, -0.08, z + 0.17), (way * 0.12, -0.23, z + 0.20), (way * 0.11, -0.19, z + 0.0)],
            0.045,
            look,
            -4,
            6,
        )


def posts(s):
    for k in range(4):
        with s.at(moved(turn=k * math.pi / 2)):
            for i in range(4):
                carved_post(s, -5.4 + 2.7 * i, -5.4, 3 * k + 2 * i + k)


def door(s):
    """The door stands above a high sill between two rows of carved heads."""
    with s.at(moved(y=-WALL)):
        openings.room(s, 0, 0.72, 1.2, 1.9, 0.05, thick=-0.15)
        s.box((-1.05, 1.05), (-0.34, -0.02), (0.17, 0.72), looks.OLD_WOOD, 0, 0.03, 2)
        for i in range(7):
            with s.at(moved(-0.84 + 0.28 * i, -0.34, 0.45)):
                s.plate([(-0.12, 0), (0, -0.16), (0.12, 0), (0, 0.16)], (-0.03, 0.02), looks.WOOD, 8)
        s.box((-1.0, 1.0), (-0.30, -0.02), (2.62, 3.05), looks.OLD_WOOD, 2, 0.03, 2)
        for i in range(5):
            head(s, -0.78 + 0.39 * i, 2.84, 0.15)
        for way in (-1, 1):
            s.box(sorted((way * 0.60, way * 0.98)), (-0.27, -0.02), (0.70, 2.64), looks.WOOD, -6, 0.02, 2)
            for z in (0.95, 1.38, 1.81, 2.24):
                head(s, way * 0.79, z + 0.06, 0.17, -0.27)
        # A curtain of raffia hangs to one side.
        openings.curtain(s, 0.0, 0.76, 1.16, 1.80, looks.RED_CLOTH, -0.17, 5, 0.45)


def head(s, x, z, r, y=-0.30):
    with s.at(moved(x, y, z)):
        s.turned(
            [(r * 0.45, -r), (r * 0.85, -r * 0.5), (r * 0.95, r * 0.1), (r * 0.9, r * 0.6), (r * 0.4, r)],
            looks.OLD_WOOD,
            8,
            9,
            0.8,
        )
        s.box((-0.016, 0.016), (-r - 0.03, -r * 0.6), (-0.04, 0.04), looks.OLD_WOOD, 14, 0.004)
        s.box((-0.045, 0.045), (-r * 0.96, -r * 0.5), (-r * 0.62, -r * 0.45), looks.DARK, 0, 0)
        for way in (-1, 1):
            s.box(
                (way * 0.055 - 0.022, way * 0.055 + 0.022), (-r * 1.0, -r * 0.5), (0.03, 0.055), looks.PALE_CLOTH, 0, 0
            )


def ground(s):
    s.box((-5.75, 5.75), (-5.75, 5.75), (0.0, 0.17), looks.RUST_WALL, -8, 0.03, 2)
    for k in range(4):
        with s.at(moved(turn=k * math.pi / 2)):
            x = -5.76
            while x < 5.50:
                wide = min(s.random.uniform(0.32, 0.6), 5.56 - x)
                s.box(
                    (x, x + wide - 0.02),
                    (-5.80 - s.random.uniform(0, 0.03), -5.54),
                    (0.002, 0.18 + s.random.uniform(0, 0.02)),
                    looks.GREY_BLOCK,
                    s.random.uniform(-14, 8),
                    0.03,
                )
                x += wide


def court(s):
    """A drum cut from a trunk, two stools, and pots by the door."""
    with s.at(moved(-2.3, -5.0, 0.18, turn=0.25)):
        for e in (-0.42, 0.42):
            s.box((e - 0.07, e + 0.07), (-0.16, 0.16), (0.0, 0.18), looks.OLD_WOOD, 0, 0.02)
        s.tube([(-0.72, 0, 0.42), (-0.68, 0, 0.42), (0.68, 0, 0.42), (0.72, 0, 0.42)], 0.25, looks.WOOD, 0, 14)
        s.box((-0.45, 0.45), (-0.03, 0.03), (0.62, 0.673), looks.DARK, 0, 0)
        for e in (-0.55, 0.55):
            s.tube([(e - 0.02, 0, 0.42), (e + 0.02, 0, 0.42)], 0.27, looks.OXBLOOD, 0, 14)
    for x, y in ((1.75, -4.95), (2.45, -5.0)):
        with s.at(moved(x, y, 0.18)):
            s.turned(
                [
                    (0.20, 0.0),
                    (0.21, 0.05),
                    (0.10, 0.09),
                    (0.13, 0.22),
                    (0.10, 0.34),
                    (0.21, 0.38),
                    (0.23, 0.44),
                    (0.18, 0.45),
                ],
                looks.WOOD,
                0,
                14,
            )
    for x, y, r in ((3.5, -4.95, 0.24), (4.0, -4.9, 0.18)):
        with s.at(moved(x, y, 0.18)):
            s.turned(
                [
                    (r * 0.5, 0),
                    (r * 0.95, r * 0.5),
                    (r, r * 0.95),
                    (r * 0.6, r * 1.6),
                    (r * 0.5, r * 1.75),
                    (r * 0.62, r * 1.95),
                    (r * 0.5, r * 1.9),
                ],
                looks.CLAY,
                0,
                16,
            )
    things.broom(s, -4.0, -4.62, 0.18)


def build(s):
    ground(s)
    walls(s)
    door(s)
    frame_of_roof(s)
    posts(s)
    thatch(s)
    court(s)
