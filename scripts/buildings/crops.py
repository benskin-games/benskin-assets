"""Where farmers dry cocoa, and where they wash and pack bananas."""

import math

from mathutils import Matrix, Vector

from . import furniture, goods, looks, poles, roofs, stalls, works
from .poles import lashing, pole
from .solid import mixed, moved
from .warehouse import pallet

BEANS = (mixed(laterite_wet=0.74, charcoal=0.26), "earth")
BLUE_BAG = (mixed(cloth_blue=0.60, sky_day=0.40), "plain")


def cocoa(s):
    with s.at(moved(0.13)):
        dryer(s)


def dryer(s):
    """Three floors that roll out into the sun, and one half of a roof under which they roll when it rains."""
    wide, z, left, right, split = 2.5, 0.85, -4.6, 4.6, -0.1
    posts = [left + 0.15 + (right - left - 0.3) * i / 6 for i in range(7)]
    for y in (-wide / 2 + 0.1, wide / 2 - 0.1):
        pole(s, (left - 0.1, y, z), (split + 0.2, y, z), 0.055)
        pole(s, (split, y, z + 0.01), (right + 0.1, y, z), 0.055)
        for x in posts:
            pole(s, (x, y, 0.004), (x, y, z - 0.03 if x > split else 1.88), 0.072, sides=10)
    for x in posts:
        pole(s, (x + 0.12, -wide / 2 - 0.12, z - 0.10), (x + 0.12, wide / 2 + 0.12, z - 0.10), 0.045)
        for way in (-1, 1):
            lashing(s, (x + 0.06, way * (wide / 2 - 0.1), z - 0.06), (0, 0, 1), 0.13, 3)
    level = z + 0.17
    tray(s, split + 0.25, split + 2.45, level, wide)
    tray(s, split + 2.52, right + 0.02, level, wide)
    tray(s, left + 0.3, split - 0.1, level, wide, beans=False)
    for i, (x, y) in enumerate(((-3.7, -0.45), (-3.35, 0.55), (-2.4, 0.35), (-2.55, -0.55), (-1.3, -0.1))):
        goods.sack(s, x, y, level + 0.03, 0.25, 0.72, 0.7 * i, look=(looks.SACK[0], "cloth") if i % 2 else JUTE)
    half, top, over = wide / 2, 2.87, 0.35
    pitch = 0.85 / half
    for y in (-half + 0.1, half - 0.1):
        pole(s, (left - 0.1, y, 1.92), (split + 0.1, y, 1.92), 0.042)
    for x in (left + 0.15, left + 1.63, split - 0.16):
        for way in (-1, 1):
            pole(
                s,
                (x + 0.09, way * (half + 0.16), top - (half + 0.16) * pitch - 0.07),
                (x + 0.09, way * 0.02, top - 0.07),
                0.036,
            )
    for way in (-1, 1):
        slope = roofs.Slope((left - 0.35, split + 0.13), (way * (half + over), top - (half + over) * pitch), (0, top))
        roofs.sheets(s, slope, 0.8, 1, 0.115, 0.016, 5, look=works.SHEETS, by_chance=True)
        roofs.nails(s, slope, (0.2, slope.long - 0.2), 0.6)
    roofs.ridge(s, (left - 0.36, split + 0.13), 0, top + 0.02, (pitch, pitch), 0.16, 1.6)
    # The wooden rake that turns the beans.
    pole(s, (split + 1.9, -wide / 2 - 0.36, 0.05), (split + 2.2, -wide / 2 - 0.07, 1.75), 0.018)
    s.box((split + 1.6, split + 2.2), (-wide / 2 - 0.40, -wide / 2 - 0.35), (0.004, 0.12), looks.PALE_WOOD, 0, 0.005)


JUTE = (mixed(laterite_dust=0.66, wall_cream=0.14, asphalt=0.20), "cloth")


def tray(s, a, b, z, wide, beans=True):
    """A floor of boards on small wheels, with a rim. The beans lie in the waves that a rake left."""
    count = 9
    for i in range(count):
        y = [-wide / 2 + 0.02 + (wide - 0.04) * (i + e) / count + (0.003, -0.003)[e] for e in (0, 1)]
        s.box((a + 0.02, b - 0.02), y, (z, z + 0.032), looks.PALE_WOOD, s.random.uniform(-14, 6), 0)
    for way in (-1, 1):
        s.box(
            (a, b),
            sorted((way * wide / 2, way * (wide / 2 + 0.03))),
            (z - 0.01, z + 0.19),
            looks.PALE_WOOD,
            s.random.uniform(-9, 5),
            0.005,
        )
        for x in (a + 0.35, b - 0.35):
            s.tube(
                [(x, way * (wide / 2 - 0.13), z - 0.06), (x, way * (wide / 2 - 0.07), z - 0.06)],
                0.058,
                looks.IRON,
                0,
                14,
            )
    for x in (a, b - 0.03):
        s.box(
            (x, x + 0.03), (-wide / 2, wide / 2), (z - 0.01, z + 0.18), looks.PALE_WOOD, s.random.uniform(-9, 5), 0.005
        )
    if not beans:
        return
    rows = []
    for i in range(13):
        x = a + 0.035 + (b - a - 0.07) * i / 12
        ring = [(x, -wide / 2 + 0.005, z + 0.02)]
        for j in range(81):
            y = -wide / 2 + 0.005 + (wide - 0.01) * j / 80
            wave = 0.030 * math.sin(2 * math.pi * 8 * j / 80 + 0.5 * math.sin(2.1 * x))
            ring.append((x, y, z + 0.085 + wave + s.random.uniform(-0.007, 0.007)))
        rows.append([*ring, (x, wide / 2 - 0.005, z + 0.02)])
    s.loft(rows, BEANS)
    for _ in range(160):
        x, y = s.random.uniform(a + 0.1, b - 0.1), s.random.uniform(-wide / 2 + 0.1, wide / 2 - 0.1)
        with s.at(moved(x, y, z + 0.108, turn=s.random.uniform(0, 3))):
            s.loft(
                [
                    [(-0.018, 0, 0), (0, -0.010, 0), (0.018, 0, 0), (0, 0.010, 0)],
                    [(-0.008, 0, 0.014), (0, -0.005, 0.016), (0.008, 0, 0.014), (0, 0.005, 0.016)],
                ],
                BEANS,
                s.random.uniform(-14, 26),
            )


WIDE, DEEP, WALL, RISE, OUT = 13.0, 7.6, 3.5, 1.75, 4.25


def arch(q, r=0.0):
    """A point of the bent roof, from front to back, `r` above its frame."""
    return -(OUT + r) * math.cos(q), WALL + (RISE + r) * math.sin(q)


def bananas(s):
    works.slab(s, (-WIDE / 2 - 0.4, WIDE / 2 + 0.4), (-DEEP / 2 - 0.4, DEEP / 2 + 0.4), looks.CEMENT, 0.22, 3.4)
    posts = [-WIDE / 2 + 0.25 + 12.5 * i / 3 for i in range(4)]
    for x in posts:
        for y in (-DEEP / 2 + 0.2, DEEP / 2 - 0.2):
            s.tube([(x, y, 0.21), (x, y, WALL)], 0.08, works.STEEL, 0, 14)
            s.box((x - 0.17, x + 0.17), (y - 0.17, y + 0.17), (0.21, 0.235), looks.IRON, 0, 0.004)
            for a in (-0.12, 0.12):
                s.tube([(x + a, y - 0.12, 0.23), (x + a, y - 0.12, 0.27)], 0.014, looks.IRON, 0, 6)
        s.tube([(x, *arch(math.pi * i / 18, -0.10)) for i in range(19)], 0.045, works.STEEL, 0, 8)
        s.tube([(x, -DEEP / 2 + 0.2, WALL - 0.03), (x, DEEP / 2 - 0.2, WALL - 0.03)], 0.04, works.STEEL, 0, 8)
        for i in range(1, 6):
            y = -DEEP / 2 + 0.2 + 7.2 * i / 6
            up = WALL + (RISE - 0.10) * math.sqrt(1 - (y / (OUT - 0.10)) ** 2)
            s.tube([(x, y, WALL), (x, y, up)], 0.024, works.STEEL, 0, 6)
    for i in range(1, 10):
        y, z = arch(math.pi * i / 10, -0.045)
        s.tube([(-WIDE / 2 - 0.4, y, z), (WIDE / 2 + 0.4, y, z)], 0.026, works.STEEL, 0, 6)
    bent_roof(s)
    s.box((-WIDE / 2 + 0.3, WIDE / 2 - 0.3), (DEEP / 2 - 0.42, DEEP / 2 - 0.30), (0.21, 1.3), looks.CREAM, 0, 0.012)
    s.box(
        (-WIDE / 2 + 0.26, WIDE / 2 - 0.26), (DEEP / 2 - 0.46, DEEP / 2 - 0.26), (1.295, 1.37), looks.CEMENT, 0, 0.02, 2
    )
    y = -DEEP / 2 + 1.15
    s.tube([(-WIDE / 2 - 0.3, y, 2.62), (WIDE / 2 - 3.0, y, 2.62)], 0.03, works.STEEL, 0, 10)
    for x in posts[:3]:
        s.tube([(x, y, 2.62), (x, y, WALL - 0.03)], 0.022, works.STEEL, 0, 7)
    for i in range(6):
        hanging(s, -WIDE / 2 + 0.75 + 1.32 * i, y, i in (0, 1, 3))
    for x in (-3.6, 0.7):
        basin(s, x)
    cartons(s)
    table(s)
    for i in range(3):
        furniture.block(s, 5.9 + 0.05 * i, 2.7 - 0.45 * i, 0.22, 0.1 * i)


def bent_roof(s):
    """Sheets that are bent over the frame from front to back, each a little over its neighbour."""
    count, steps, waves = 14, 20, 4
    a, b = -WIDE / 2 - 0.55, WIDE / 2 + 0.55
    step = (b - a) / count
    for i in range(count):
        line = [
            (a + step * i - 0.02 + (step + 0.05) * j / (waves * 5), 0.024 * math.cos(2 * math.pi * j / 5))
            for j in range(waves * 5 + 1)
        ]
        lift, rings = 0.035 + 0.006 * (i % 2), []
        for k in range(steps + 1):
            q = math.pi * k / steps
            outside = [(x, *arch(q, lift + h + 0.006)) for x, h in line]
            inside = [(x, *arch(q, lift + h)) for x, h in line[::-1]]
            rings.append(outside + inside)
        s.loft(rings, s.random.choice(works.SHEETS), s.random.uniform(-8, 5))


def hanging(s, x, y, bag):
    """A stem of bananas on a hook that rolls along the rail. A blue sleeve keeps the insects off."""
    s.tube([(x, y - 0.05, 2.68), (x, y + 0.05, 2.68)], 0.055, looks.IRON, 0, 14)
    s.tube([(x, y - 0.045, 2.70), (x, y - 0.05, 2.55), (x, y - 0.02, 2.42)], 0.010, looks.IRON, 0, 6)
    if not bag:
        with s.at(moved(x, y, 2.36) @ scale(2.1)):
            stalls.bunch(s, 0, 0, -0.18, looks.GREEN, 5)
        return
    folds, start, rings = 26, s.random.uniform(0, 6), []
    for r, z in (
        (0.05, 0.0),
        (0.045, -0.06),
        (0.10, -0.12),
        (0.24, -0.28),
        (0.275, -0.55),
        (0.27, -0.85),
        (0.255, -1.10),
        (0.24, -1.17),
    ):
        ring = []
        for j in range(folds):
            own = r * (1 + 0.05 * math.sin(2.1 * j + start) + (0.08 if j % 2 else -0.06))
            ring.append(
                (x + own * math.cos(2 * math.pi * j / folds), y + own * math.sin(2 * math.pi * j / folds), 2.44 + z)
            )
        rings.append(ring)
    s.loft(rings, BLUE_BAG)
    lashing(s, (x, y, 2.37), (0, 0, 1), 0.058, 3, 0.008)


def scale(by):
    return Matrix.Scale(by, 4)


def basin(s, x):
    """A basin of cement with water, in which hands of bananas swim."""
    a, b, c, d, low, high = x - 1.6, x + 1.6, 0.0, 1.85, 0.21, 0.95
    for ends, sides in (
        ((a, b), (c, c + 0.14)),
        ((a, b), (d - 0.14, d)),
        ((a, a + 0.14), (c + 0.14, d - 0.14)),
        ((b - 0.14, b), (c + 0.14, d - 0.14)),
    ):
        s.box(ends, sides, (low, high), looks.CEMENT, s.random.uniform(-5, 4), 0.02, 2)
    s.box((a + 0.1, b - 0.1), (c + 0.1, d - 0.1), (low + 0.1, high - 0.13), poles.WATER, 0, 0)
    for i in range(6):
        with s.at(
            moved(a + 0.5 + 0.44 * i, c + 0.55 + 0.38 * (i % 3), high - 0.13, turn=s.random.uniform(0, 6.2))
            @ scale(1.7)
        ):
            hand(s, looks.GREEN)
    s.tube(
        [(b - 0.25, d + 0.10, low), (b - 0.25, d + 0.10, 1.35), (b - 0.25, d - 0.22, 1.35), (b - 0.25, d - 0.22, 1.22)],
        0.022,
        works.STEEL,
        0,
        8,
    )
    s.box((b - 0.31, b - 0.19), (d + 0.04, d + 0.07), (1.22, 1.24), looks.RED_PAINT, 0, 0.004)


def hand(s, look, count=6):
    """A hand of bananas that lies down, side by side from one stalk."""
    for i in range(count):
        e = (i - (count - 1) / 2) * 0.041
        rows = []
        for t, q in ((0, 0.35), (0.15, 0.85), (0.5, 1.0), (0.85, 0.8), (1, 0.22)):
            p = Vector((e * (0.55 + 0.6 * t), -0.11 + 0.23 * t, 0.018 + 0.14 * t * (1 - t)))
            turns = [2 * math.pi * j / 6 for j in range(6)]
            rows.append([(p.x + 0.019 * q * math.cos(c), p.y, p.z + 0.019 * q * math.sin(c)) for c in turns])
        s.loft(rows, look, s.random.uniform(-10, 8))


def cartons(s):
    """Boxes with lids on a pallet, ready for the ship."""
    pallet(s, 4.73, -0.92, 0.215, 1.36, 1.0)
    for a in range(2):
        for b in range(2):
            for c in range((3, 3, 3, 2)[a * 2 + b]):
                x, y, z = 4.12 + 0.62 * a, -1.37 + 0.46 * b, 0.338 + 0.242 * c
                s.box((x, x + 0.56), (y, y + 0.40), (z, z + 0.20), looks.CARDBOARD, s.random.uniform(-9, 5), 0.004)
                s.box(
                    (x - 0.012, x + 0.572),
                    (y - 0.012, y + 0.412),
                    (z + 0.10, z + 0.235),
                    looks.CARDBOARD,
                    s.random.uniform(-3, 9),
                    0.006,
                )
                s.box((x + 0.18, x + 0.38), (y - 0.017, y - 0.010), (z + 0.13, z + 0.20), looks.GREEN, 0, 0)
                s.box((x + 0.06, x + 0.12), (y - 0.017, y - 0.010), (z + 0.15, z + 0.18), looks.DARK, 0, 0)


def table(s):
    for i in range(6):
        y = 0.55 + 0.15 * i
        s.box((3.3, 5.3), (y + 0.003, y + 0.147), (1.02, 1.055), looks.PALE_WOOD, s.random.uniform(-12, 6), 0.004)
    for x in (3.42, 5.18):
        for y in (0.67, 1.33):
            s.box((x - 0.03, x + 0.03), (y - 0.03, y + 0.03), (0.21, 1.02), works.STEEL, 0, 0.004)
        s.box((x - 0.025, x + 0.025), (0.7, 1.3), (0.92, 0.97), works.STEEL, 0, 0)
    for i in range(3):
        with s.at(moved(3.65 + 0.5 * i, 0.85 + 0.3 * (i % 2), 1.055, turn=2.1 * i) @ scale(1.6)):
            hand(s, looks.YELLOW if i == 1 else looks.GREEN)
