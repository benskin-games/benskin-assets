"""What people throw away or keep outside: rubbish, bins, a fridge, ashes, a fence, flowers and a place to wash.

The street is at -y. Each function builds all that stands together, because it wears one picture.
"""

import math

from . import looks
from .site import heap, on_the_ground, stone
from .solid import mixed, moved
from .terrace import arm, back, seat
from .things import barrel, bowl

BLACK_BAG = (mixed(charcoal=0.84, asphalt=0.16), "plain")
BLUE_BAG = (mixed(cloth_blue=0.74, sky_day=0.18, charcoal=0.08), "plain")
PALE_BAG = (mixed(wall_cream=0.74, sheet_metal=0.16, sky_day=0.10), "plain")
WASTE = (mixed(laterite_wet=0.50, laterite=0.22, charcoal=0.28), "earth")
ASH = (mixed(asphalt=0.62, wall_cream=0.26, charcoal=0.12), "earth")
SOOT = (mixed(charcoal=0.92, laterite_wet=0.08), "earth")
BIN_GREEN = (mixed(foliage=0.80, charcoal=0.16, sheet_metal=0.04), "plain")
SKIP_GREEN = (mixed(foliage=0.76, charcoal=0.14, laterite=0.10), "paint")
ENAMEL = (mixed(wall_cream=0.90, sheet_metal=0.10), "paint")
LINER = (mixed(sky_day=0.30, wall_cream=0.62, sheet_metal=0.08), "plain")
PET = (mixed(sky_day=0.56, wall_cream=0.40, foliage=0.04), "plain")
PEEL = (mixed(ripe_plantain=0.88, laterite_wet=0.12), "plain")
CHAIR_YELLOW = (mixed(ripe_plantain=0.88, laterite=0.12), "plain")
SCREEN = (mixed(charcoal=0.66, sky_night=0.20, sheet_metal=0.14), "glass")
SOIL = (mixed(laterite_wet=0.60, charcoal=0.30, laterite=0.10), "earth")
PETALS = (
    (mixed(bike_red=0.92, wall_cream=0.08), "plain"),
    (mixed(ripe_plantain=0.90, wall_cream=0.10), "plain"),
    (mixed(bike_red=0.44, cloth_blue=0.20, wall_cream=0.36), "plain"),
)


def bag(s, x, y, z, r, look, tone=0.0):
    """A full rubbish bag: it sags, it has creases, and a knot with two ears closes it."""
    q = s.random
    a0, a1, a2 = (q.uniform(0, math.tau) for _ in range(3))
    with s.at(moved(x, y, z, turn=q.uniform(0, math.tau), tilt=q.uniform(-0.25, 0.25))):
        rows = []
        for up, wide in (
            (0.0, 0.62),
            (0.05, 0.86),
            (0.28, 1.04),
            (0.62, 1.0),
            (0.95, 0.76),
            (1.18, 0.42),
            (1.30, 0.15),
            (1.36, 0.09),
        ):
            ring = []
            for k in range(20):
                a = math.tau * k / 20
                fold = 1 + 0.07 * math.sin(3 * a + a0 + up) + 0.045 * math.sin(6 * a + a1 - 2 * up)
                fold += (0.02 + 0.05 * max(0.0, up - 0.5)) * math.sin(10 * a + a2) * (1.4 - up)
                ring.append((r * wide * fold * math.cos(a), r * wide * fold * math.sin(a), r * up * 0.92))
            rows.append(ring)
        s.loft(rows, look, tone)
        top = r * 1.24
        for k in range(3):
            a, w = math.tau * k / 3 + a0, 0.30 * r
            tip = [
                (0, 0, top - 0.01),
                (0.10 * r * math.cos(a), 0.10 * r * math.sin(a), top + 0.10 * r),
                (w * math.cos(a), w * math.sin(a), top + 0.16 * r),
            ]
            s.tube(tip, 0.07 * r, look, 4, 6, 0.10 * r)


def bottle(s, x, y, z, look, cap=looks.RED, tilt=math.pi / 2, h=0.24):
    """A plastic bottle that somebody dropped, a little crushed."""
    q = s.random
    with s.at(moved(x, y, z, turn=q.uniform(0, math.tau), tilt=tilt)):
        rows, r = [], 0.033 * h / 0.24
        for up, wide in (
            (0, 0.86),
            (0.03, 1.0),
            (0.24, 0.98),
            (0.40, 0.80),
            (0.55, 1.0),
            (0.72, 0.94),
            (0.86, 0.42),
            (0.92, 0.38),
        ):
            dent = q.uniform(0.62, 1.0)
            rows.append(
                [
                    (r * wide * math.cos(a), r * wide * dent * math.sin(a), h * up)
                    for a in (math.tau * k / 10 for k in range(10))
                ]
            )
        s.loft(rows, look)
        s.turned([(r * 0.46, h * 0.91), (r * 0.46, h), (r * 0.38, h * 1.01)], cap, 0, 9)


def can(s, x, y, z, look):
    q = s.random
    with s.at(moved(x, y, z + 0.030, turn=q.uniform(0, math.tau), tilt=math.pi / 2)):
        flat = q.uniform(0.6, 1.0)
        s.turned([(0.024, 0), (0.031, 0.008), (0.028, 0.055), (0.031, 0.105), (0.024, 0.115)], look, 0, 12, flat)


def paper(s, x, y, z, size, look):
    """A crumpled sheet or a torn bag that lies flat."""
    q = s.random
    with s.at(moved(x, y, z, turn=q.uniform(0, math.tau), tilt=q.uniform(-0.1, 0.1))):
        count, rows = 6, []
        waves = [q.uniform(0, math.tau) for _ in range(3)]
        for i in range(count):
            a = size * (i / (count - 1) - 0.5)
            line = []
            for j in range(count):
                b = 0.72 * size * (j / (count - 1) - 0.5)
                up = (
                    0.10
                    * size
                    * (1.1 + math.sin(26 * a + waves[0]) * math.cos(31 * b + waves[1]) + 0.3 * math.sin(60 * (a + b)))
                )
                line.append((a + q.uniform(-0.06, 0.06) * size, b + q.uniform(-0.06, 0.06) * size, up))
            rows.append(line + [(p, r, u - 0.003) for p, r, u in line[::-1]])
        s.loft(rows, look)


def peel(s, x, y, z):
    """A banana skin: four strips that fall from one stem."""
    with s.at(moved(x, y, z, turn=s.random.uniform(0, math.tau))):
        for k in range(4):
            a, rows = math.tau * k / 4 + 0.3 * math.sin(k), []
            for t, up, wide in ((0.0, 0.040, 0.007), (0.3, 0.048, 0.013), (0.65, 0.020, 0.015), (1.0, 0.004, 0.004)):
                d = 0.13 * t
                p, q = d * math.cos(a), d * math.sin(a)
                m, n = -math.sin(a) * wide, math.cos(a) * wide
                rows.append([(p + m, q + n, up), (p, q, up + 0.006), (p - m, q - n, up), (p, q, up - 0.002)])
            s.loft(rows, PEEL, -4 * k)
        s.tube([(0, 0, 0.038), (0.012, 0, 0.062)], 0.006, looks.WOOD, 0, 6)


def carton(s, x, y, z, turn, w=0.17, d=0.13, h=0.18, tilt=0.0):
    """An open cardboard box with its four flaps."""
    look = looks.CARDBOARD
    with s.at(moved(x, y, z, turn=turn, tilt=tilt)):
        s.box((-w, w), (-d, d), (0, 0.006), look, -6, 0)
        for place, half, deep in (
            (moved(y=-d), w, h),
            (moved(y=d, turn=math.pi), w, h),
            (moved(x=w, turn=math.pi / 2), d, h),
            (moved(x=-w, turn=-math.pi / 2), d, h),
        ):
            with s.at(place):
                s.box((-half, half), (0, 0.006), (0, deep), look, s.random.uniform(-6, 5), 0)
                with s.at(moved(z=deep, tilt=s.random.uniform(0.5, 2.0))):
                    s.box((-half + 0.004, half - 0.004), (0, 0.005), (0, d * 0.85), look, s.random.uniform(-6, 5), 0)


def litter(s, place, count, z=0.004):
    """Small things that lie around. `place` gives a point for each."""
    q = s.random
    for i in range(count):
        x, y = place()
        kind = i % 7
        if kind in (0, 4):
            bottle(
                s,
                x,
                y,
                z + 0.030,
                PET if i % 3 else looks.BEER_GREEN,
                (looks.BLUE, looks.RED)[i % 2],
                h=q.uniform(0.18, 0.27),
            )
        elif kind == 1:
            can(s, x, y, z, (looks.RED, looks.TIN, looks.GREEN)[i % 3])
        elif kind == 6:
            peel(s, x, y, z)
        else:
            look = (PALE_BAG, looks.CARDBOARD, BLUE_BAG, looks.WHITE_BOARD, BLACK_BAG)[i % 5]
            paper(s, x, y, z, q.uniform(0.09, 0.20), look)


def field(s, x, y):
    """Points at random between two values on each axis."""
    return lambda: (s.random.uniform(*x), s.random.uniform(*y))


def around(s, rx, ry, near=0.92, far=1.18):
    def place():
        a, t = s.random.uniform(0, math.tau), s.random.uniform(near, far)
        return rx * t * math.cos(a), ry * t * math.sin(a)

    return place


def dump(s):
    """A heap at the corner of a quarter: earth, bags in three colours, boxes and all that rolled down."""
    q, rx, ry, high = s.random, 0.88, 0.92, 0.66
    point = heap(s, 0, 0, rx, ry, high, WASTE, 0.7, 0.028, 40, 12)
    bags = (
        (0.05, 0.3, 0.21, 0),
        (0.46, 0.5, 0.20, 0),
        (0.50, 1.7, 0.22, 2),
        (0.52, 2.8, 0.19, 1),
        (0.50, 3.9, 0.23, 0),
        (0.55, 5.0, 0.20, 1),
        (0.80, 5.8, 0.18, 0),
        (0.86, 2.2, 0.16, 0),
        (0.84, 4.4, 0.17, 2),
    )
    for t, a, r, look in bags:
        x, y, z = point(t, a)
        bag(s, x, y, z - 0.05, r, (BLACK_BAG, BLUE_BAG, PALE_BAG)[look], q.uniform(-5, 5))
    for t, a in ((0.30, 1.1), (0.72, 0.1), (0.76, 3.3)):
        x, y, z = point(t, a)
        carton(s, x, y, z - 0.02, a, tilt=q.uniform(-0.4, 0.4))
    for i in range(30):
        x, y, z = point(q.uniform(0.35, 0.98), q.uniform(0, math.tau))
        litter(s, lambda x=x, y=y: (x, y), 1 + i % 2, z)
    litter(s, around(s, rx, ry), 22)


@on_the_ground
def rubbish(s):
    with s.at(moved(0, 0.85)):
        dump(s)
    with s.at(moved(0.1, -1.1)):
        litter(s, field(s, (-0.70, 0.70), (-0.80, 0.80)), 30)


@on_the_ground
def container(s):
    """The steel container of the town, with ribs and wheels, full to its edge."""

    def ring(z, less):
        x, y = 1.28 - 0.16 * (1 - (z - 0.18) / 1.02) - less, 0.70 - 0.14 * (1 - (z - 0.18) / 1.02) - less
        return [(x, y, z), (-x, y, z), (-x, -y, z), (x, -y, z)]

    with s.at(moved(0, 0.85)):
        s.loft([ring(0.18, 0.0), ring(1.20, 0.0), ring(1.20, 0.025), ring(0.86, 0.025)], SKIP_GREEN)
        for y in (-0.70, 0.70):
            s.box((-1.33, 1.33), (y - 0.035, y + 0.035), (1.165, 1.225), SKIP_GREEN, 3, 0.010)
        for x in (-1.28, 1.28):
            s.box((x - 0.035, x + 0.035), (-0.70, 0.70), (1.165, 1.225), SKIP_GREEN, 3, 0.010)
        for i in range(7):
            t = (i - 3) / 3
            for way in (-1, 1):
                s.tube([(t * 1.08, way * 0.575, 0.19), (t * 1.20, way * 0.712, 1.18)], 0.026, SKIP_GREEN, -3, 4)
        for way in (-1, 1):
            for y in (-0.30, 0.30):
                s.tube([(way * 1.135, y * 0.9, 0.19), (way * 1.292, y, 1.18)], 0.026, SKIP_GREEN, -3, 4)
            s.tube(
                [
                    (way * 1.32, -0.24, 0.92),
                    (way * 1.39, -0.20, 0.92),
                    (way * 1.39, 0.20, 0.92),
                    (way * 1.32, 0.24, 0.92),
                ],
                0.018,
                looks.IRON,
                0,
                8,
            )
            for y in (-0.42, 0.42):
                s.box((way * 0.86 - 0.06, way * 0.86 + 0.06), (y - 0.05, y + 0.05), (0.13, 0.185), looks.IRON, 0, 0.005)
                with s.at(moved(way * 0.86, y, 0.085, tilt=math.pi / 2)):
                    s.turned(
                        [(0.050, -0.026), (0.080, -0.026), (0.085, 0.0), (0.080, 0.026), (0.050, 0.026)],
                        looks.RUBBER,
                        0,
                        18,
                    )
        with s.at(moved(z=0.86)):
            point = heap(s, 0, 0, 1.16, 0.60, 0.30, WASTE, 2.0, 0.02, 40, 9)
            for t, a, r, look in (
                (0.10, 0.0, 0.22, 0),
                (0.62, 0.2, 0.22, 0),
                (0.60, 2.9, 0.21, 1),
                (0.50, 1.5, 0.19, 2),
                (0.50, 4.6, 0.20, 0),
                (0.82, 5.8, 0.17, 1),
            ):
                x, y, z = point(t, a)
                bag(s, x, y, z - 0.03, r, (BLACK_BAG, BLUE_BAG, PALE_BAG)[look])
            x, y, z = point(0.40, 2.2)
            carton(s, x, y, z, 0.6, tilt=0.3)
            for _ in range(16):
                x, y, z = point(s.random.uniform(0.2, 0.85), s.random.uniform(0, math.tau))
                litter(s, lambda x=x, y=y: (x, y), 1, z)
    for x, y, r, look in (
        (-1.10, -0.08, 0.20, BLACK_BAG),
        (-0.78, -0.24, 0.17, BLACK_BAG),
        (1.16, -0.10, 0.18, BLUE_BAG),
    ):
        bag(s, x, y, 0.0, r, look)
    with s.at(moved(0.2, -0.85)):
        litter(s, field(s, (-0.8, 0.8), (-0.7, 0.6)), 26)


def fridge(s):
    """An old fridge on its back rail, on its side: its door lies in front of it and rust eats its shell."""
    x0, x1, y0, y1, h = -0.74, 0.74, -0.14, 0.46, 0.60
    for c in ((0.0, 0.035), (h - 0.035, h)):
        s.box((x0, x1), (y0, y1), c, ENAMEL, 0, 0.014, 2)
    for a in ((x0, x0 + 0.045), (x1 - 0.045, x1)):
        s.box(a, (y0 + 0.004, y1 - 0.004), (0.03, h - 0.03), ENAMEL, -3, 0.008)
    s.box((x0 + 0.03, x1 - 0.03), (y1 - 0.05, y1 - 0.004), (0.03, h - 0.03), ENAMEL, -6, 0.004)
    for z in (0.036, h - 0.044):
        s.box((x0 + 0.046, x1 - 0.046), (y0 + 0.03, y1 - 0.052), (z, z + 0.008), LINER, 0, 0)
    s.box((x0 + 0.046, x1 - 0.046), (y1 - 0.060, y1 - 0.050), (0.044, h - 0.044), LINER, -4, 0)
    s.box((0.30, 0.33), (y0 + 0.02, y1 - 0.06), (0.044, h - 0.044), LINER, 3, 0.003)
    for x in (-0.36, -0.02):
        for i in range(9):
            z = 0.07 + 0.057 * i
            s.tube([(x, y0 + 0.06, z), (x + 0.02, y1 - 0.07, z)], 0.004, looks.TIN, 0, 5)
        s.tube([(x, y0 + 0.06, 0.05), (x, y0 + 0.06, h - 0.05)], 0.006, looks.TIN, 0, 5)
    s.box((0.52, 0.76), (y1 - 0.02, y1 + 0.13), (0.10, 0.44), looks.DARK, 0, 0.02, 2)
    line = []
    for i in range(12):
        z = 0.08 + 0.040 * i
        ends = (-0.66, 0.44) if i % 2 else (0.44, -0.66)
        line += [(ends[0], y1 + 0.03, z), (ends[1], y1 + 0.03, z)]
    s.tube(line, 0.0055, looks.RUBBER, 0, 5)
    with s.at(moved(0.12, -0.42, 0.012, turn=0.16, tilt=0.05)):
        s.box((-0.44, 0.44), (-0.17, 0.17), (0.0, 0.052), ENAMEL, 0, 0.014, 2)
        s.box((-0.40, 0.40), (-0.135, 0.135), (0.050, 0.066), LINER, 0, 0.004)
        s.box((0.30, 0.42), (-0.196, -0.168), (0.012, 0.040), looks.TIN, 0, 0.005)
        for x in (-0.2, 0.1):
            s.box((x - 0.012, x + 0.012), (-0.12, 0.12), (0.066, 0.10), LINER, -8, 0.003)


def television(s):
    """A television with a broken tube, and a plastic chair that lost a leg."""
    with s.at(moved(-0.42, 0.0, turn=0.14)):
        s.box((-0.33, 0.33), (-0.22, 0.02), (0.0, 0.52), looks.DARK, 0, 0.018, 2)
        s.loft(
            [
                [(a * w, y, 0.27 + b * h) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
                for y, w, h in ((0.02, 0.315, 0.245), (0.12, 0.28, 0.21), (0.25, 0.17, 0.13), (0.30, 0.13, 0.10))
            ],
            looks.DARK,
            -4,
        )
        s.box((-0.265, 0.265), (-0.235, -0.215), (0.105, 0.475), looks.DARK, 9, 0.008)
        s.box((-0.235, 0.235), (-0.238, -0.225), (0.135, 0.445), SCREEN, 0, 0.004)
        q, n = s.random, 14
        hole = [
            (q.uniform(0.05, 0.13) * math.cos(math.tau * k / n), q.uniform(0.05, 0.12) * math.sin(math.tau * k / n))
            for k in range(n)
        ]
        s.plate([(0.03 + a, 0.30 + b) for a, b in hole], (-0.2405, -0.236), SOOT)
        for i in range(7):
            a = math.tau * i / 7 + 0.3
            s.tube(
                [
                    (0.03 + 0.10 * math.cos(a), -0.2395, 0.30 + 0.09 * math.sin(a)),
                    (0.03 + 0.21 * math.cos(a), -0.2395, 0.30 + 0.14 * math.sin(a)),
                ],
                0.0016,
                looks.WHITE,
                0,
                4,
            )
        for i in range(3):
            with s.at(moved(0.14 + 0.05 * i, -0.235, 0.055, tilt=math.pi / 2)):
                s.turned([(0.015, -0.002), (0.015, 0.014), (0.010, 0.018)], looks.TIN, 0, 12)
        for i in range(12):
            s.box((-0.24 + 0.021 * i, -0.230 + 0.021 * i), (-0.224, -0.216), (0.035, 0.080), SOOT, 0, 0)
        for way in (-1, 1):
            s.tube([(0.0, -0.05, 0.52), (way * 0.24, -0.02, 0.66 - 0.05 * (way > 0))], 0.003, looks.TIN, 0, 5)
    with s.at(moved(0.42, 0.10, 0.245, turn=0.5, tilt=-1.50)):
        with s.at(moved(z=-0.20)):
            seat(s, CHAIR_YELLOW)
            back(s, CHAIR_YELLOW)
            for way in (-1, 1):
                arm(s, way, CHAIR_YELLOW)


@on_the_ground
def machines(s):
    with s.at(moved(0, 0.4)):
        fridge(s)
    with s.at(moved(0, -0.7)):
        television(s)


@on_the_ground
def ashes(s):
    """Where a quarter burns its rubbish: a grey ring, a black heart and what did not burn."""
    q = s.random
    heap(s, 0, 0, 0.80, 0.80, 0.055, ASH, 1.0, 0.006, 44, 9)
    point = heap(s, 0.02, 0.0, 0.46, 0.44, 0.25, SOOT, 2.4, 0.022, 36, 11)
    for _ in range(90):
        t, a = q.uniform(0.1, 1.5), q.uniform(0, math.tau)
        x, y, z = point(t, a)
        stone(s, x, y, max(z, 0.045 * (1.7 - t)), q.uniform(0.010, 0.032), SOOT if q.random() < 0.6 else ASH, 0.6, 5)
    for i in range(9):
        a, long = q.uniform(0, math.tau), q.uniform(0.10, 0.24)
        x, y, z = point(q.uniform(0.2, 0.8), a + 1)
        way = (long * math.cos(a), long * math.sin(a), q.uniform(0.0, 0.10))
        s.tube(
            [(x, y, z + 0.015), (x + way[0], y + way[1], z + 0.02 + way[2])],
            0.014,
            SOOT if i % 3 else looks.OLD_WOOD,
            0,
            7,
            0.010,
        )
    for i in range(4):
        x, y, z = point(q.uniform(0.6, 1.2), 1.6 * i)
        can(s, x, y, max(z, 0.03), looks.RUSTY)
    for i in range(3):
        ring = [
            (0.17 * math.cos(a) + 0.10, 0.15 * math.sin(a) + 0.12, 0.20 + 0.012 * i + 0.03 * math.sin(2 * a + i))
            for a in (math.tau * k / 20 for k in range(21))
        ]
        s.tube(ring, 0.002, looks.RUSTY, 0, 4)


@on_the_ground
def wheeled_bin(s):
    """A wheeled bin of green plastic, too full to close."""

    def ring(z, less=0.0):
        t = z / 0.98
        x, y = 0.215 + 0.055 * t - less, 0.24 + 0.075 * t - less
        soft, points = 0.045, []
        for i, (a, b) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            for k in range(5):
                c = math.pi / 2 * (i + k / 4)
                points.append((a * (x - soft) + soft * math.cos(c), b * (y - soft) + soft * math.sin(c), z))
        return points

    s.loft(
        [
            ring(0.03, 0.02),
            ring(0.05),
            ring(0.92),
            ring(0.925, -0.022),
            ring(0.965, -0.022),
            ring(0.97, -0.012),
            ring(0.97, 0.012),
            ring(0.80, 0.014),
        ],
        BIN_GREEN,
    )
    for i in range(3):
        a = -0.13 + 0.13 * i
        s.loft(
            [
                [(a - 0.014, y0, z), (a + 0.014, y0, z), (a + 0.010, y0 - 0.012, z), (a - 0.010, y0 - 0.012, z)]
                for y0, z in ((-0.252, 0.10), (-0.292, 0.64))
            ],
            BIN_GREEN,
            -3,
        )
    s.box((-0.13, 0.13), (-0.318, -0.300), (0.70, 0.86), BIN_GREEN, 6, 0.006)
    s.tube(
        [(-0.24, 0.345, 0.935), (-0.24, 0.385, 0.955), (0.24, 0.385, 0.955), (0.24, 0.345, 0.935)],
        0.014,
        BIN_GREEN,
        -4,
        8,
    )
    for way in (-1, 1):
        with s.at(moved(way * 0.215, 0.30, 0.105, roll=math.pi / 2)):
            s.turned(
                [(0.060, -0.022), (0.098, -0.024), (0.105, 0.0), (0.098, 0.024), (0.060, 0.022)], looks.RUBBER, 0, 24
            )
            s.turned([(0.058, -0.014), (0.058, 0.014)], looks.GREY, 0, 16)
    s.tube([(-0.22, 0.30, 0.105), (0.22, 0.30, 0.105)], 0.010, looks.IRON, 0, 8)
    # The lid leans on what sticks out.
    with s.at(moved(0, 0.355, 0.975, tilt=-1.22)):
        s.box((-0.285, 0.285), (-0.665, 0.0), (0.0, 0.020), BIN_GREEN, 3, 0.008, 2)
        s.box((-0.255, 0.255), (-0.63, -0.04), (0.018, 0.040), BIN_GREEN, 0, 0.012, 2)
        for x in (-0.15, 0.0, 0.15):
            s.box((x - 0.012, x + 0.012), (-0.60, -0.06), (0.038, 0.050), BIN_GREEN, -3, 0.003)
    for x, y, r, look in (
        (-0.08, 0.06, 0.17, BLACK_BAG),
        (0.09, -0.08, 0.13, PALE_BAG),
        (-0.07, -0.16, 0.13, BLUE_BAG),
    ):
        bag(s, x, y, 0.83, r, look)
    bottle(s, 0.14, 0.12, 0.96, PET, looks.BLUE, 0.5)
    litter(s, around(s, 0.46, 0.50, 0.75, 1.0), 6)


def flower(s, x, y, z, look, r=0.036):
    q = s.random
    lean = q.uniform(-0.05, 0.05), q.uniform(-0.05, 0.05)
    high = q.uniform(0.13, 0.27)
    s.tube(
        [(x, y, z), (x + lean[0] * 0.5, y + lean[1] * 0.5, z + high * 0.6), (x + lean[0], y + lean[1], z + high)],
        0.0035,
        looks.GREEN,
        0,
        5,
    )
    with s.at(moved(x + lean[0], y + lean[1], z + high, tilt=q.uniform(-0.6, 0.3), roll=q.uniform(-0.4, 0.4))):
        for k in range(7):
            with s.at(moved(turn=math.tau * k / 7)):
                rows = [
                    [(d, w, u), (d, 0, u + 0.003), (d, -w, u), (d, 0, u - 0.002)]
                    for d, w, u in (
                        (0.004, 0.003, 0),
                        (0.45 * r, 0.30 * r, 0.004),
                        (0.82 * r, 0.26 * r, 0.008),
                        (r, 0.06 * r, 0.004),
                    )
                ]
                s.loft(rows, look, q.uniform(-7, 5))
        s.turned([(0.011, 0.0), (0.009, 0.007), (0.002, 0.010)], looks.YELLOW, -10, 9)


def blade(s, x, y, z, a, long, wide, look):
    """A leaf that bends over."""
    rows = []
    for t, up, w in ((0.0, 0.0, 0.25), (0.25, 0.42, 0.85), (0.55, 0.72, 1.0), (0.8, 0.74, 0.7), (1.0, 0.60, 0.06)):
        d = long * 0.75 * t
        p, q, m, n = x + d * math.cos(a), y + d * math.sin(a), -math.sin(a) * wide * w, math.cos(a) * wide * w
        h = z + long * up * 0.75
        rows.append([(p + m, q + n, h), (p, q, h - 0.006), (p - m, q - n, h), (p, q, h - 0.009)])
    s.loft(rows, look, s.random.uniform(-10, 9))


def tyre_pot(s, turn):
    """An old tyre, painted white, with flowers in it."""
    q = s.random
    with s.at(moved(turn=turn)):
        shape = [
            (0.205, 0.03),
            (0.225, 0.005),
            (0.290, 0.0),
            (0.318, 0.025),
            (0.322, 0.075),
            (0.318, 0.135),
            (0.290, 0.160),
            (0.225, 0.157),
            (0.205, 0.130),
        ]
        s.turned(shape, looks.WHITE_PAINT, 0, 40)
        for k in range(36):
            with s.at(moved(turn=math.tau * k / 36)):
                s.box((0.312, 0.329), (-0.016, 0.016), (0.030, 0.130), looks.WHITE_PAINT, -3, 0.003)
        s.turned([(0.215, 0.02), (0.215, 0.118), (0.12, 0.132), (0.01, 0.138)], SOIL, 0, 24)
        for k in range(30):
            a, d = 2.399963 * k, 0.17 * math.sqrt(k / 30)
            blade(
                s,
                d * math.cos(a),
                d * math.sin(a),
                0.125,
                a + q.uniform(-0.6, 0.6),
                q.uniform(0.12, 0.22),
                0.022,
                looks.LEAF if k % 3 else looks.GREEN,
            )
        for k in range(17):
            a, d = 2.399963 * k + 0.7, 0.17 * math.sqrt(k / 17)
            flower(s, d * math.cos(a), d * math.sin(a), 0.13, PETALS[k % 3])


@on_the_ground
def flowers(s):
    with s.at(moved(0, 0.45)):
        tyre_pot(s, 0.0)
    with s.at(moved(0, -0.45)):
        tyre_pot(s, 2.0)


def panel(s):
    """2.4 metres of fence along x: stakes, rails and thorny branches that somebody wove between them."""
    q = s.random
    for i in range(4):
        x = -1.12 + 0.747 * i
        lean = q.uniform(-0.04, 0.04)
        s.tube(
            [(x, 0, 0), (x + lean, q.uniform(-0.02, 0.02), 0.7), (x + lean * 0.6, 0, 1.28 + q.uniform(-0.08, 0.04))],
            0.040,
            looks.WOOD,
            q.uniform(-8, 6),
            10,
            0.032,
        )
    for z in (0.30, 0.68, 1.06):
        bend = q.uniform(-0.03, 0.03)
        s.tube(
            [(-1.21, -0.035, z), (-0.4, 0.03, z + bend), (0.4, -0.03, z - bend), (1.21, 0.035, z + bend)],
            0.022,
            looks.OLD_WOOD,
            0,
            8,
        )
    for i in range(34):
        x = -1.14 + 2.28 * i / 33 + q.uniform(-0.03, 0.03)
        way, high = (-1) ** i, q.uniform(0.95, 1.36)
        line = [(x + q.uniform(-0.05, 0.05), way * (-1) ** k * 0.034, high * k / 4) for k in range(5)]
        s.tube(line, 0.0095, looks.WOOD if i % 3 else looks.OLD_WOOD, q.uniform(-10, 8), 6, 0.004)
        for _ in range(4):
            k = q.uniform(0.35, 0.98)
            a, b = line[min(3, int(4 * k))], line[min(3, int(4 * k)) + 1]
            f = 4 * k - min(3, int(4 * k))
            p = [m + (n - m) * f for m, n in zip(a, b)]
            tip = (p[0] + q.uniform(-0.12, 0.12), p[1] + q.uniform(-0.05, 0.05), p[2] + q.uniform(0.04, 0.13))
            s.tube([p, tip], 0.004, looks.WOOD, 0, 4, 0.0012)
            if q.random() < 0.4:
                blade(s, *tip, q.uniform(0, math.tau), 0.055, 0.013, looks.LEAF)


@on_the_ground
def fence(s):
    for y, turn in ((1.22, math.pi / 2), (-1.22, -math.pi / 2)):
        with s.at(moved(0, y, turn=turn)):
            panel(s)


def jerrycan(s, x, y, turn):
    """A yellow can of 20 litres that once held palm oil. Half the country carries its water in it."""
    look = looks.YELLOW

    def ring(z, less):
        points, soft = [], 0.032
        a, b = 0.137 - less, 0.088 - less
        for i, (m, n) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            for k in range(4):
                c = math.pi / 2 * (i + k / 3)
                points.append((m * (a - soft) + soft * math.cos(c), n * (b - soft) + soft * math.sin(c), z))
        return points

    with s.at(moved(x, y, turn=turn)):
        rows = [ring(0.0, 0.014), ring(0.012, 0.0), ring(0.075, 0.0), ring(0.085, 0.006), ring(0.095, 0.0)]
        rows += [
            ring(0.150, 0.0),
            ring(0.160, 0.006),
            ring(0.170, 0.0),
            ring(0.265, 0.0),
            ring(0.300, 0.012),
            ring(0.318, 0.034),
        ]
        s.loft(rows, look)
        s.tube([(-0.085, 0, 0.306), (-0.075, 0, 0.352), (0.030, 0, 0.356), (0.048, 0, 0.310)], 0.014, look, -3, 10)
        with s.at(moved(0.085, 0, 0.306)):
            s.turned([(0.026, 0), (0.024, 0.022), (0.030, 0.024), (0.030, 0.052), (0.026, 0.056)], looks.RED, 0, 16)
        s.box((-0.070, 0.060), (-0.0905, -0.080), (0.180, 0.250), looks.RED, 0, 0)
        s.box((-0.050, 0.040), (-0.0915, -0.080), (0.200, 0.230), look, 0, 0)


@on_the_ground
def wash(s):
    """Where somebody washes: a drum of water, basins and two cans."""
    barrel(s, -0.5, 0.7, r=0.285, h=0.89, water=0.82)
    with s.at(moved(0.35, 0.6)):
        for i, look in enumerate((looks.BLUE, looks.GREEN, looks.RED)):
            bowl(s, 0.01 * i, 0, 0.085 * i, 0.315 - 0.03 * i, look, 0.17)
    bowl(s, 0.10, 0.12, 0.0, 0.26, looks.WHITE, 0.13)
    with s.at(moved(0.10, 0.12, 0.085)):
        s.turned([(0.20, -0.02), (0.212, 0.0)], looks.GLASS, 12, 24)
    jerrycan(s, 0.70, -0.05, 0.4)
    jerrycan(s, -0.72, 0.0, -0.3)
    with s.at(moved(0.36, 0.16, 0.0)):
        s.box((-0.045, 0.045), (-0.03, 0.03), (0.0, 0.035), looks.YELLOW, 6, 0.010, 2)
