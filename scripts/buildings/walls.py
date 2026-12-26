"""Walls around a yard, their gates, and the booth of a guard. Each stands along x, on the ground."""

import math

from . import looks, openings, signs, things
from .solid import moved

SHARDS = (looks.BEER_GREEN, looks.BEER, looks.GLASS)


def both_sides(s, y=0.0, half=0.09):
    """The two faces of a wall, one after the other: what is built stands at y = 0 of its own side."""
    for turn in (0.0, math.pi):
        with s.at(moved(y=y)), s.at(moved(turn=turn)), s.at(moved(y=-half)):
            yield 1 if turn == 0.0 else -1


def plastered(s, x, look=looks.CREAM, foot=looks.RUST_WALL, high=2.30, base=0.36, shards=True):
    """A plastered wall under a cap with two slopes. Broken glass stands in the cement on top."""
    a, b = x
    s.box((a, b), (-0.09, 0.09), (0.005, high + 0.02), look, 0, 0.010)
    s.box((a - 0.002, b + 0.002), (-0.112, 0.112), (0.005, base), foot, 0, 0.016, 2)
    side = [(-0.135, high), (0.135, high), (0.140, high + 0.045), (0.02, high + 0.105), (-0.02, high + 0.105)]
    side.append((-0.140, high + 0.045))
    count = max(1, round((b - a) / 1.4))
    step = (b - a) / count
    for i in range(count):
        s.loft([[(e, y, z) for y, z in side] for e in (a + step * i, a + step * (i + 1) - 0.004)], looks.CEMENT)
    if shards:
        at = a + 0.05
        while at < b - 0.04:
            shard(s, at, high + 0.095)
            at += s.random.uniform(0.045, 0.10)


def shard(s, x, z):
    r, y = s.random, s.random.uniform(-0.03, 0.03)
    wide, high, turn = r.uniform(0.012, 0.028), r.uniform(0.045, 0.11), r.uniform(0, math.pi)
    lean = (r.uniform(-0.02, 0.02), r.uniform(-0.02, 0.02))
    across, thick = (math.cos(turn), math.sin(turn)), 0.003
    rings = []
    for z_, q, c in ((z - 0.01, 1.0, 0.0), (z + high * 0.55, 0.85, 0.5), (z + high, 0.12, 1.0)):
        p = (x + lean[0] * c, y + lean[1] * c)
        rings.append(
            [
                (
                    p[0] + across[0] * wide * q * i - across[1] * thick * j,
                    p[1] + across[1] * wide * q * i + across[0] * thick * j,
                    z_,
                )
                for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))
            ]
        )
    s.loft(rings, SHARDS[r.randrange(3)])


def pillar(s, x, half=(0.17, 0.18), high=2.55, look=looks.CREAM, foot=None, globe=False):
    a, b = half
    s.box((x - a, x + a), (-b, b), (0.005, high), look, 2, 0.018, 2)
    if foot:
        s.box((x - a - 0.018, x + a + 0.018), (-b - 0.018, b + 0.018), (0.005, 0.40), foot, 0, 0.014, 2)
    for z, out, thick in ((high - 0.10, 0.025, 0.04), (high, 0.055, 0.065)):
        s.box((x - a - out, x + a + out), (-b - out, b + out), (z, z + thick), looks.CEMENT, 5, 0.014, 2)
    z = high + 0.063
    s.loft(
        [
            [(x - p, -q, c), (x + p, -q, c), (x + p, q, c), (x - p, q, c)]
            for p, q, c in ((a + 0.02, b + 0.02, z), (0.05, 0.05, z + 0.055))
        ],
        looks.CEMENT,
        3,
    )
    if globe:
        with s.at(moved(x, 0, z + 0.045)):
            s.turned([(0.05, 0.0), (0.045, 0.02), (0.025, 0.035), (0.025, 0.08), (0.055, 0.095)], looks.IRON, 0, 14)
            s.turned(
                [(0.05, 0.085), (0.088, 0.125), (0.10, 0.175), (0.085, 0.225), (0.045, 0.262), (0.01, 0.272)],
                looks.BULB,
                0,
                16,
            )


def razor_coil(s, x, z, r=0.20, pitch=0.29):
    """A coil of wire with blades, drawn out along the top of a wall."""
    a, b = x
    turns, steps = (b - a) / pitch, 13
    count = round(turns * steps)

    def at(i):
        t = 2 * math.pi * i / steps
        return a + (b - a) * i / count, r * math.cos(t), z + r * math.sin(t)

    s.tube([at(i) for i in range(count + 1)], 0.0045, looks.TIN, -16, 4)
    for i in range(1, count, 2):
        (x0, y0, z0), (x1, y1, z1) = at(i), at(i + 1)
        t = 2 * math.pi * (i + 0.5) / steps
        out = (0.0, math.cos(t), math.sin(t))
        mid = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
        ends = ((-0.030, 0.012), (0.030, 0.012), (0.018, -0.012), (-0.018, -0.012))
        s.loft(
            [[(mid[0] + c + d, mid[1] + out[1] * e, mid[2] + out[2] * e) for c, e in ends] for d in (-0.0012, 0.0012)],
            looks.TIN,
            -6,
        )


def barbed(s, x, high=2.50, look=looks.GREY_WALL, foot=looks.OXBLOOD):
    """A higher wall with a coil of razor wire between arms of steel that lean out."""
    a, b = x
    plastered(s, x, look, foot, high, 0.40, shards=False)
    count = max(1, round((b - a) / 1.26))
    for i in range(count + 1):
        e = a + 0.10 + (b - a - 0.20) * i / count
        s.box((e - 0.045, e + 0.045), (-0.05, 0.05), (high + 0.085, high + 0.115), looks.IRON, 5, 0.004)
        for way in (-1, 1):
            s.tube(
                [(e, 0, high + 0.10), (e, way * 0.05, high + 0.26), (e, way * 0.225, high + 0.60)],
                0.013,
                looks.IRON,
                0,
                6,
            )
    for way in (-1, 1):
        for y, z in ((0.10, 0.36), (0.205, 0.565)):
            s.tube([(a + 0.02, way * y, high + z), (b - 0.02, way * y, high + z)], 0.003, looks.IRON, 6, 4)
    razor_coil(s, (a + 0.06, b - 0.06), high + 0.345)


def gate(s, look=looks.STEEL_GREEN, pillars=looks.CREAM, foot=looks.RUST_WALL, number="12"):
    """Two leaves of sheet steel with a smaller door in one of them, under spikes, between two pillars."""
    for x in (-2.0, 2.0):
        pillar(s, x, (0.20, 0.20), 2.70, pillars, foot, True)
    for way in (-1, 1):
        x0, x1 = sorted((way * 0.018, way * 1.775))
        for a, b in ((x0, x0 + 0.05), (x1 - 0.05, x1)):
            s.box((a, b), (-0.028, 0.028), (0.08, 2.12), look, 0, 0.006)
        for z in (0.08, 1.03, 2.07):
            s.box((x0 + 0.05, x1 - 0.05), (-0.026, 0.026), (z, z + 0.05), look, 0, 0.006)
        # The lower half is ribbed, the upper half flat with a diamond.
        line, count = [], 11
        step = (x1 - x0 - 0.10) / count
        for i in range(count):
            e = x0 + 0.05 + step * i
            line += [(e, 0.0), (e + step * 0.55, 0.0), (e + step * 0.65, 0.016), (e + step * 0.90, 0.016)]
        line.append((x1 - 0.05, 0.0))
        s.loft(
            [[(e, y - 0.010, z) for e, y in line] + [(e, y - 0.007, z) for e, y in line[::-1]] for z in (0.125, 1.035)],
            look,
            -4,
        )
        s.box((x0 + 0.045, x1 - 0.045), (-0.004, 0.004), (1.075, 2.075), look, 3, 0)
        middle = (x0 + x1) / 2
        for y in (-0.012, 0.012):
            for c, d in (
                ((-0.62, 1.575), (0, 1.99)),
                ((0, 1.99), (0.62, 1.575)),
                ((0.62, 1.575), (0, 1.16)),
                ((0, 1.16), (-0.62, 1.575)),
            ):
                s.tube([(middle + c[0], y, c[1]), (middle + d[0], y, d[1])], 0.011, look, 7, 6)
            openings.ring(s, middle, y, 1.575, 0.17, 0.010, look, 20)
            openings.ring(s, middle, y, 1.575, 0.09, 0.008, looks.YELLOW_PAINT, 14)
        for i in range(12):
            e = x0 + 0.07 + (x1 - x0 - 0.14) * i / 11
            high = 2.46 + 0.07 * math.sin(math.pi * i / 11)
            s.tube([(e, 0, 2.11), (e, 0, high - 0.09)], 0.009, look, 0, 6)
            s.loft(
                [
                    [(e + q * p, q * r, z) for p, r in ((-1, 0), (0, -0.4), (1, 0), (0, 0.4))]
                    for q, z in ((0.008, high - 0.10), (0.022, high - 0.06), (0.001, high))
                ],
                looks.YELLOW_PAINT,
                0,
            )
        s.box((x0 + 0.02, x1 - 0.02), (-0.008, 0.008), (2.26, 2.29), look, 2, 0.002)
        for z in (0.35, 1.80):
            s.tube([(way * 1.79, -0.01, z - 0.07), (way * 1.79, -0.01, z + 0.07)], 0.020, looks.IRON, 0, 9)
    # The small door in the right leaf, the lock, the handle and the bolt in the ground.
    for a, b, c, d in ((0.10, 0.125, 0.16, 1.98), (0.865, 0.89, 0.16, 1.98)):
        s.box((a, b), (-0.034, -0.020), (c, d), look, -9, 0.003)
    s.box((0.10, 0.89), (-0.034, -0.020), (1.955, 1.98), look, -9, 0.003)
    s.box((0.13, 0.24), (-0.042, -0.010), (1.06, 1.24), looks.IRON, 8, 0.004)
    s.tube([(0.16, -0.04, 1.20), (0.16, -0.085, 1.20), (0.27, -0.087, 1.195)], 0.009, looks.TIN, 0, 7)
    s.box((-0.22, 0.09), (-0.052, -0.030), (1.32, 1.355), looks.IRON, 0, 0.004)
    s.box((-0.10, -0.03), (-0.070, -0.045), (1.22, 1.30), looks.YELLOW, -12, 0.006)
    s.tube([(-0.05, -0.04, 0.02), (-0.05, -0.04, 0.55), (-0.09, -0.055, 0.56)], 0.009, looks.IRON, 0, 6)
    with s.at(moved(y=-0.20)):
        signs.sign_small(s, 2.0, 1.72, 0.22, 0.16, looks.BLUE_PAINT, number, looks.WHITE)
        s.box((1.97, 2.03), (-0.022, 0.0), (1.42, 1.51), looks.WHITE, -8, 0.005)
        s.box((1.985, 2.015), (-0.028, -0.018), (1.45, 1.48), looks.RUBBER, 0, 0.002)


def yard_wall(s):
    """Two metres of wall with a pillar at its right end. Many stand side by side."""
    plastered(s, (-1.018, 0.70))
    pillar(s, 0.845, (0.150, 0.18))
    for way in both_sides(s):
        things.fallen_plaster(s, way * -0.42, 0.72, 0.36, 0.30, 5 + way)
        things.fallen_plaster(s, way * 0.36, 1.92, 0.20, 0.22, 9 + way)


def booth(s):
    """A guard looks out of its glass on three sides. Its door is behind."""
    s.box((-0.80, 0.80), (-0.73, 0.87), (0.0, 0.12), looks.FLOOR, 0, 0.018, 2)
    front, back, half, sill = -0.63, 0.77, 0.70, 1.0
    s.box((-half, half), (front, front + 0.10), (0.11, sill), looks.CREAM, 0, 0.014, 2)
    s.box((-half + 0.02, half - 0.02), (front - 0.014, front + 0.05), (0.115, 0.42), looks.OXBLOOD, 0, 0.010)
    for way in (-1, 1):
        x = sorted((way * half, way * (half - 0.10)))
        s.box(x, (front + 0.102, back), (0.11, sill), looks.CREAM, -2, 0.014, 2)
        foot = sorted((way * (half + 0.014), way * (half - 0.05)))
        s.box(foot, (front + 0.02, back - 0.02), (0.115, 0.42), looks.OXBLOOD, 0, 0.010)
        for y in (front + 0.05, back - 0.05):
            s.box(
                sorted((way * half, way * (half - 0.10))),
                (y - 0.05, y + 0.05),
                (sill - 0.01, 2.31),
                looks.CREAM,
                2,
                0.012,
            )
        side = sorted((way * (half - 0.045), way * (half - 0.055)))
        s.box(side, (front + 0.10, back - 0.10), (sill + 0.04, 2.27), looks.GLASS, 0, 0)
        rim = sorted((way * (half - 0.025), way * (half - 0.075)))
        for y in (front + 0.115, (front + back) / 2, back - 0.115):
            s.box(rim, (y - 0.018, y + 0.018), (sill, 2.30), looks.WHITE_IRON, 0, 0.004)
        s.box(rim, (front + 0.10, back - 0.10), (sill - 0.005, sill + 0.045), looks.WHITE_IRON, 0, 0.004)
    # In front, one pane is pushed aside.
    s.box((-0.60, 0.04), (front + 0.045, front + 0.053), (sill + 0.04, 2.27), looks.GLASS, 0, 0)
    for x in (-0.58, -0.02, 0.03, 0.58):
        s.box((x - 0.018, x + 0.018), (front + 0.025, front + 0.072), (sill, 2.30), looks.WHITE_IRON, 0, 0.004)
    s.box((-0.60, 0.60), (front + 0.025, front + 0.075), (sill - 0.005, sill + 0.045), looks.WHITE_IRON, 0, 0.004)
    s.box((-0.75, 0.75), (front - 0.14, front + 0.02), (sill - 0.02, sill + 0.022), looks.CEMENT, 4, 0.010, 2)
    s.box((-half + 0.10, 0.02), (back - 0.08, back), (0.11, 2.31), looks.CREAM, -5, 0.012)
    with s.at(moved(0.62, back - 0.04, 0.125, turn=math.pi)):
        openings.leaf(s, 0.58, 2.15, looks.BLUE_PAINT)
    s.box((-0.92, 0.92), (-0.93, 0.95), (2.30, 2.41), looks.CEMENT, 0, 0.020, 2)
    s.box((-0.94, 0.94), (-0.952, -0.930), (2.315, 2.425), looks.BLUE_PAINT, 0, 0.006)
    with s.at(moved(y=-0.952)):
        signs.words(s, "GARDIEN", 0, 2.37, 0.072, looks.WHITE, 0.0, 0.004)
    s.tube([(-0.12, -0.80, 2.275), (0.12, -0.80, 2.275)], 0.022, looks.BULB, 0, 9)
    s.box((-0.16, 0.16), (-0.83, -0.77), (2.285, 2.305), looks.WHITE, 0, 0.003)
    # A shelf with a thermos flask, a radio and the book for the names of the guests.
    s.box((-0.60, 0.60), (front + 0.10, front + 0.44), (0.90, 0.93), looks.WOOD, 0, 0.005)
    with s.at(moved(-0.42, front + 0.26, 0.93)):
        s.turned(
            [(0.05, 0.0), (0.055, 0.01), (0.055, 0.20), (0.04, 0.23), (0.045, 0.235), (0.045, 0.30), (0.02, 0.305)],
            looks.RED,
            0,
            14,
        )
    s.box((0.10, 0.34), (front + 0.16, front + 0.36), (0.93, 0.955), looks.BLUE, 0, 0.004)


def around(s, house, y, wall=plastered, booth_=False, **gate_):
    """A house at y behind a wall with a gate. The booth of a guard takes a piece of the right side."""
    with s.at(moved(y=y)):
        house(s)
    with s.at(moved(y=-5.9)):
        gate(s, **gate_)
        ends = ((-6.0, -2.205), (4.17 if booth_ else 2.205, 6.0))
        for x in ends:
            wall(s, x)
        look = looks.GREY_WALL if wall is barbed else looks.CREAM
        for x in (-6.165, 6.165):
            pillar(s, x, (0.165, 0.18), 2.66 if wall is barbed else 2.55, look)
        for way in both_sides(s):
            things.fallen_plaster(s, -way * 4.9, 1.45, 0.62, 0.48, 6 + way)
            things.fallen_plaster(s, -way * 3.1, 0.66, 0.40, 0.30, 11 + way)
            things.fallen_plaster(s, way * 5.35, 0.98, 0.46, 0.52, 15 + way)
    if booth_:
        with s.at(moved(3.22, -5.2)):
            booth(s)
