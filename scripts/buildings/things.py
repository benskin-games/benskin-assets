"""What people put on and around their house. In the wall functions the wall stands at y = 0."""

import math

from mathutils import Vector

from . import looks
from .solid import moved


def fallen_plaster(s, x, z, w, h, seed=1):
    """A hole in the plaster: the grey blocks behind it, with their joints, inside a broken rim."""
    r, n = s.random, 22
    edge = [
        (0.5 + 0.12 * math.sin(3 * a + seed) + 0.07 * math.sin(5 * a + 2 * seed) + r.uniform(-0.035, 0.035), a)
        for a in (2 * math.pi * i / n for i in range(n))
    ]
    outline = [(x + q * w * math.cos(a), z + q * h * math.sin(a)) for q, a in edge]
    rows = []
    for grow, y in ((1.0, 0.004), (1.05, -0.004), (1.12, -0.004), (1.17, 0.004)):
        rows.append([(x + (a - x) * grow, y, z + (c - z) * grow) for a, c in outline])
    new, made = s.mesh.faces.new, [[s.vert(p) for p in row] for row in rows]
    s.close(
        [
            new((made[i][j], made[i][(j + 1) % n], made[(i + 1) % 4][(j + 1) % n], made[(i + 1) % 4][j]))
            for i in range(4)
            for j in range(n)
        ],
        looks.GREY_BLOCK,
        14,
    )
    s.plate(outline, (-0.0015, 0.01), looks.GREY_BLOCK, -30)
    tall, long = 0.19, 0.39

    def inside(a, c):
        return (
            math.hypot((a - x) / w, (c - z) / h)
            < edge[int((math.atan2((c - z) / h, (a - x) / w) % (2 * math.pi)) / (2 * math.pi) * n) % n][0] - 0.01
        )

    row = math.floor((z - h) / tall)
    while row * tall < z + h:
        shift = long / 2 * (row % 2)
        column = math.floor((x - w) / long)
        while column * long < x + w:
            grid = [
                (column * long + shift + long * u, row * tall + tall * v)
                for u in (0.03, 0.27, 0.5, 0.73, 0.97)
                for v in (0.05, 0.35, 0.65, 0.95)
            ]
            kept = [p for p in grid if inside(*p)]
            if len(kept) > 2:
                a, b = min(p[0] for p in kept), max(p[0] for p in kept)
                c, d = min(p[1] for p in kept), max(p[1] for p in kept)
                if b - a > 0.05 and d - c > 0.04:
                    s.box(
                        (a, b), (-0.007 - r.uniform(0, 0.003), 0.01), (c, d), looks.GREY_BLOCK, r.uniform(-14, 6), 0.004
                    )
            column += 1
        row += 1


def bulb(s, x, y, z, up=0.35):
    """A bare bulb on its cable."""
    s.tube([(x, y, z + up), (x + 0.004, y, z + up / 2), (x, y, z + 0.07)], 0.004, looks.RUBBER, 0, 5)
    with s.at(moved(x, y, z)):
        s.turned([(0.014, 0.085), (0.017, 0.075), (0.017, 0.045), (0.014, 0.04)], looks.RUBBER, 6, 10)
        s.turned(
            [(0.013, 0.042), (0.022, 0.028), (0.031, 0.006), (0.028, -0.014), (0.016, -0.027), (0.004, -0.031)],
            looks.BULB,
            20,
            12,
        )


def meter(s, x, z, lead=0.62):
    """The meter for electricity, with its window, its fuse and the pipes of its cables."""
    s.box((x - 0.15, x + 0.15), (-0.030, 0.0), (z, z + 0.44), looks.WOOD, 6, 0.006)
    s.box((x - 0.085, x + 0.085), (-0.125, -0.028), (z + 0.17, z + 0.40), looks.WHITE, -6, 0.014, 2)
    s.box((x - 0.055, x + 0.055), (-0.131, -0.120), (z + 0.28, z + 0.36), looks.GLASS, 0, 0.003)
    s.box((x - 0.06, x + 0.06), (-0.085, -0.028), (z + 0.03, z + 0.13), looks.RUBBER, 8, 0.008)
    s.tube(
        [(x + 0.03, -0.045, z + 0.40), (x + 0.03, -0.028, z + 0.56), (x + 0.03, -0.022, z + 1.02)],
        0.012,
        looks.WHITE,
        -8,
        7,
    )
    s.tube(
        [
            (x - 0.03, -0.045, z + 0.40),
            (x - 0.04, -0.028, z + 0.52),
            (x - 0.26, -0.022, z + 0.60),
            (x - lead, -0.022, z + 0.61),
        ],
        0.007,
        looks.RUBBER,
        4,
        6,
    )


def lamp(s, x, z):
    """A lamp in a cage beside a door."""
    with s.at(moved(x, -0.03, z, tilt=math.pi / 2)):
        s.turned([(0.075, -0.03), (0.08, -0.01), (0.08, 0.012), (0.068, 0.020)], looks.WHITE_IRON, -10, 16)
        s.turned([(0.062, 0.018), (0.060, 0.045), (0.042, 0.072), (0.010, 0.082)], looks.BULB, 14, 14)
    for e in (-0.03, 0.03):
        s.tube(
            [
                (x + e, -0.045, z - 0.068),
                (x + e, -0.105, z - 0.045),
                (x + e, -0.122, z),
                (x + e, -0.105, z + 0.045),
                (x + e, -0.045, z + 0.068),
            ],
            0.0035,
            looks.IRON,
            0,
            5,
        )
    s.tube([(x, -0.02, z + 0.07), (x, -0.018, z + 0.42)], 0.008, looks.WHITE, -8, 6)


def barrel(s, x, y, look=looks.BLUE, r=0.27, h=0.86, water=0.70):
    """An open drum with its ribs, and rain water in it."""
    with s.at(moved(x, y)):
        outer = [(r - 0.012, 0.0), (r, 0.012)]
        for rib in (0.32, 0.64):
            outer += [
                (r, h * rib - 0.025),
                (r + 0.014, h * rib - 0.010),
                (r + 0.014, h * rib + 0.010),
                (r, h * rib + 0.025),
            ]
        outer += [(r, h - 0.02), (r + 0.010, h - 0.008), (r + 0.006, h + 0.004), (r - 0.012, h), (r - 0.018, h * water)]
        s.turned(outer, look, 0, 24)
        s.turned([(r - 0.012, h * water - 0.02), (r - 0.012, h * water + 0.004)], looks.GLASS, -10, 24)


def bowl(s, x, y, z, r, look, deep=0.11):
    with s.at(moved(x, y, z)):
        s.turned(
            [
                (r * 0.60, 0.0),
                (r * 0.66, 0.006),
                (r * 0.93, deep * 0.8),
                (r, deep),
                (r * 0.985, deep + 0.008),
                (r * 0.91, deep * 0.82),
                (r * 0.62, 0.014),
            ],
            look,
            0,
            20,
        )


def bucket(s, x, y, z, look, r=0.14, h=0.27):
    with s.at(moved(x, y, z)):
        s.turned(
            [
                (r * 0.74, 0.0),
                (r * 0.77, 0.008),
                (r * 0.98, h - 0.03),
                (r * 1.05, h - 0.026),
                (r * 1.05, h),
                (r * 0.96, h),
                (r * 0.93, h - 0.04),
                (r * 0.72, 0.02),
            ],
            look,
            0,
            20,
        )
        s.tube(
            [
                (-r * 1.03, 0, h - 0.015),
                (-r * 0.9, -0.05, h + 0.02),
                (0, -r * 0.98, h - 0.02),
                (r * 0.9, -0.05, h + 0.02),
                (r * 1.03, 0, h - 0.015),
            ],
            0.0045,
            looks.IRON,
            0,
            5,
        )


def broom(s, x, y, z, lean=0.12):
    """A bundle of palm ribs, tied in the middle."""
    r = s.random
    for i in range(16):
        a = 2 * math.pi * i / 16
        foot = Vector((x + 0.075 * math.cos(a) * r.uniform(0.4, 1.1), y + 0.03 * math.sin(a), z))
        s.tube(
            [
                foot,
                (x + 0.016 * math.cos(a), y + 0.010 * math.sin(a) + lean * 0.5, z + 0.45),
                (x + 0.022 * math.cos(a), y + 0.012 * math.sin(a) + lean, z + 0.88 + r.uniform(-0.05, 0.05)),
            ],
            0.0045,
            looks.WOOD,
            20 + r.uniform(-10, 12),
            4,
            0.003,
        )
    for h in (0.52, 0.60):
        s.tube(
            [(x, y + lean * h / 0.9, z + h - 0.012), (x, y + lean * h / 0.9, z + h + 0.012)], 0.024, looks.RED, 0, 10
        )


def sandals(s, x, y, z, turn, look):
    """Two rubber sandals, not quite side by side."""
    for e, more in ((-0.06, 0.06), (0.065, -0.14)):
        with s.at(moved(x + e, y + more * 0.4, z, turn=turn + more)):
            sole = [
                (-0.030, -0.13),
                (0.030, -0.13),
                (0.040, -0.06),
                (0.034, 0.02),
                (0.046, 0.10),
                (0.026, 0.142),
                (-0.018, 0.142),
                (-0.040, 0.09),
                (-0.030, 0.0),
                (-0.038, -0.07),
            ]
            s.loft([[(a, b, c) for a, b in sole] for c in (0.0, 0.018)], look, 0)
            for way in (-1, 1):
                s.tube(
                    [(way * 0.038, 0.0, 0.016), (way * 0.028, 0.045, 0.045), (0.0, 0.085, 0.018)],
                    0.006,
                    looks.WHITE,
                    -10,
                    5,
                )


def washing(s, a, b, cloths, sag=0.16):
    """A line with clothes on it, each with two pegs and a few folds."""
    a, b = Vector(a), Vector(b)

    def down(t):
        return a.lerp(b, t) - Vector((0, 0, sag * 4 * t * (1 - t)))

    s.tube([down(i / 12) for i in range(13)], 0.004, looks.WHITE, -14, 4)
    way = (b - a).normalized()
    out = Vector((-way.y, way.x, 0))
    for t, w, h, look in cloths:
        part = w / (b - a).length
        top = [down(t + part * i / 10) for i in range(11)]
        rows = []
        for q in (0.0, 0.08, 0.35, 0.7, 1.0):
            line = [
                p + out * 0.022 * q**0.6 * math.sin(1.9 * i + 7 * t) - Vector((0, 0, h * q * (1 + 0.03 * math.sin(i))))
                for i, p in enumerate(top)
            ]
            rows.append([p - out * 0.003 for p in line] + [p + out * 0.003 for p in line[::-1]])
        s.loft(rows, look)
        for i in (1, 9):
            p = top[i]
            s.box(
                (p.x - 0.006, p.x + 0.006),
                (p.y - 0.010, p.y + 0.010),
                (p.z - 0.045, p.z + 0.018),
                looks.WOOD,
                24,
                0.002,
            )


def plant(s, x, y, z, size=1.0, leaves=17):
    """A clay pot with a plant of long leaves."""
    with s.at(moved(x, y, z)):
        q = size
        s.turned(
            [
                (0.10 * q, 0),
                (0.105 * q, 0.01),
                (0.145 * q, 0.20 * q),
                (0.165 * q, 0.205 * q),
                (0.165 * q, 0.245 * q),
                (0.145 * q, 0.245 * q),
                (0.135 * q, 0.21 * q),
            ],
            looks.CLAY,
            0,
            20,
        )
        for i in range(leaves):
            a, long = 2.4 * i, size * s.random.uniform(0.30, 0.55)
            up = s.random.uniform(0.5, 1.25)
            way, side = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
            rows = []
            for t, w in ((0, 0.25), (0.25, 0.8), (0.55, 1.0), (0.82, 0.6), (1.0, 0.05)):
                p = way * long * (0.05 + 0.75 * t) + Vector((0, 0, 0.21 * q + long * (up * t - 0.75 * t * t)))
                e = side * 0.034 * size * w
                rows.append([p - e, p - Vector((0, 0, 0.006)), p + e, p + Vector((0, 0, -0.010))])
            s.loft(rows, looks.LEAF, s.random.uniform(-26, 12))


def bench(s, x, y, z, w=1.4, deep=0.30, look=looks.WOOD):
    """A bench of two boards on four legs, with a bar between them."""
    for i, e in enumerate((-deep / 2, 0.006)):
        s.box((x - w / 2, x + w / 2), (y + e, y + e + deep / 2 - 0.006), (z + 0.42, z + 0.455), look, 8 - 9 * i, 0.007)
    for a in (x - w / 2 + 0.14, x + w / 2 - 0.14):
        s.box((a - 0.02, a + 0.02), (y - deep / 2 + 0.02, y + deep / 2 - 0.02), (z + 0.36, z + 0.42), look, -8, 0.005)
        for e, lean in ((-1, -0.035), (1, 0.035)):
            foot = y + e * (deep / 2 - 0.05)
            s.loft(
                [
                    [
                        (a + p, foot + q + lean * (1 - t), z + 0.40 * t)
                        for p, q in ((-0.022, -0.02), (0.022, -0.02), (0.022, 0.02), (-0.022, 0.02))
                    ]
                    for t in (0, 1)
                ],
                look,
                -6,
            )
    s.box((x - w / 2 + 0.14, x + w / 2 - 0.14), (y - 0.015, y + 0.015), (z + 0.14, z + 0.19), look, -10, 0.005)


def crate(s, x, y, z, look, bottles=False, w=0.40, deep=0.30, h=0.25):
    """A plastic crate with openings in its sides, for twelve bottles."""
    a, b, c, d = x - w / 2, x + w / 2, y - deep / 2, y + deep / 2
    s.box((a, b), (c, d), (z, z + 0.018), look, -8, 0.004)
    for low, high in ((0.018, 0.085), (0.165, h)):
        for p, q in (
            ((a, b), (c, c + 0.014)),
            ((a, b), (d - 0.014, d)),
            ((a, a + 0.014), (c + 0.014, d - 0.014)),
            ((b - 0.014, b), (c + 0.014, d - 0.014)),
        ):
            s.box(p, q, (z + low, z + high), look, 0, 0.004)
    for e in (a, a + w / 3, b - w / 3, b):
        near = min(max(e, a + 0.016), b - 0.016)
        for f in (c + 0.010, d - 0.010):
            s.box((near - 0.014, near + 0.014), (f - 0.011, f + 0.011), (z + 0.018, z + h), look, -4, 0.003)
    if bottles:
        for i in range(12):
            p, q = a + 0.065 + 0.09 * (i % 4), c + 0.06 + 0.09 * (i // 4)
            if s.random.random() < 0.85:
                with s.at(moved(p, q, z + 0.02)):
                    s.turned(
                        [
                            (0.028, 0),
                            (0.030, 0.01),
                            (0.030, 0.15),
                            (0.014, 0.215),
                            (0.013, 0.265),
                            (0.016, 0.268),
                            (0.016, 0.280),
                        ],
                        (looks.GREEN, looks.WOOD)[i % 2],
                        -10,
                        10,
                    )
