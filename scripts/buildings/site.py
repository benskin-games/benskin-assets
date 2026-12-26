"""What builders pile up beside a house: sand, blocks, steel, gravel, cement, a mixer and a scaffold.

The street is at -y. Each function builds all that stands together, because it wears one picture.
"""

import functools
import math

from . import looks, masses
from .furniture import block
from .solid import mixed, moved
from .things import bucket

WET_SAND = (mixed(laterite_dust=0.52, laterite=0.18, wall_cream=0.10, asphalt=0.20), "earth")
DARK_GRAVEL = (mixed(asphalt=0.80, charcoal=0.10, laterite_dust=0.10), "concrete")
PAPER = (mixed(laterite_dust=0.50, wall_cream=0.44, asphalt=0.06), "cloth")
ORANGE_PAINT = (mixed(bike_red=0.62, ripe_plantain=0.26, laterite=0.12), "paint")


def on_the_ground(build):
    """For a group of things: what sinks into the ground is flat there."""

    @functools.wraps(build)
    def grounded(s):
        build(s)
        for vert in s.mesh.verts:
            vert.co.z = max(0.0, vert.co.z)

    return grounded


def stone(s, x, y, z, r, look, flat=0.75, sides=6):
    """One broken stone."""
    q, turn = s.random, s.random.uniform(0, math.tau)
    with s.at(moved(x, y, z, turn=turn, tilt=q.uniform(-0.4, 0.4))):
        rings, shape = [], ((-0.9, 0.42), (-0.35, 0.95), (0.40, 0.90), (0.92, 0.40))
        for up, wide in shape if sides > 5 else ((-0.6, 0.7), (0.1, 1.0), (0.85, 0.42)):
            ring = []
            for i in range(sides):
                a = math.tau * i / sides
                b = r * wide * q.uniform(0.80, 1.18)
                ring.append((b * math.cos(a), b * math.sin(a), r * flat * (up + q.uniform(-0.12, 0.12))))
            rings.append(ring)
        s.loft(rings, look, q.uniform(-14, 12))


def height(t):
    """How high a heap is at the share t of its radius: a slope, a round top and a foot that runs out."""
    slope = max(0.0, 1.0 - t)
    return slope**1.15 * (1 - 0.28 * math.exp(-((t / 0.22) ** 2))) / 0.86


def skin(rx, ry, high, seed):
    """The surface of a heap: the point at the share t of its radius, in the direction a."""

    def point(t, a):
        wide = t * (1 + 0.07 * math.sin(2 * a + seed) + 0.05 * math.sin(5 * a + 1.7 * seed))
        run = 0.055 * math.sin(3 * a + seed) + 0.040 * math.sin(7 * a + 2.1 * seed + 3 * t)
        small = 0.018 * math.sin(17 * a + 9 * t + seed) + 0.012 * math.sin(31 * a - 13 * t)
        lift = (run + small) * t * max(0.0, 1.25 - t) * 1.6
        return rx * wide * math.cos(a), ry * wide * math.sin(a), max(0.0, high * (height(t) + lift))

    return point


def heap(s, x, y, rx, ry, high, look, seed=1.0, rough=0.012, sides=56, rows=18):
    """Loose earth or sand as it slides, with lumps and small runs all over its slopes. Gives its surface."""
    point, rings = skin(rx, ry, high, seed), []
    for i in range(rows + 1):
        t = 1.0 - (i / rows) ** 0.9 * 0.985
        ring = []
        for j in range(sides):
            a, b, c = point(t, math.tau * j / sides)
            ring.append(
                (x + a, y + b, max(0.004 if i else 0.0, c + s.random.uniform(-rough, rough) * min(1.0, 6 * (1 - t))))
            )
        rings.append(ring)
    s.loft(rings, look)
    return point


def shovel(s, x, y, z, turn, lean):
    """A shovel that somebody pushed into a heap. Its blade is half in."""
    with s.at(moved(x, y, z, turn=turn, tilt=lean)):
        s.tube([(0, 0, 0.10), (0.004, 0, 0.55), (0, 0, 1.02)], 0.0165, looks.PALE_WOOD, 0, 10)
        s.tube([(0, 0, 0.02), (0, 0, 0.24)], 0.021, looks.IRON, 0, 10, 0.019)
        s.tube([(-0.065, 0, 1.03), (0.065, 0, 1.03)], 0.015, looks.PALE_WOOD, -5, 8)
        rows = []
        for up, wide in ((0.06, 0.105), (0.0, 0.118), (-0.13, 0.116), (-0.22, 0.080), (-0.27, 0.012)):
            line = [(wide * k / 4, 0.016 * (1 - (k / 4) ** 2)) for k in range(-4, 5)]
            rows.append([(a, b, up) for a, b in line] + [(a, b - 0.004, up) for a, b in line[::-1]])
        s.loft(rows, looks.TIN, -14)


def wheelbarrow(s):
    """An iron wheelbarrow with some sand left in it. Its wheel looks towards -x."""
    tray = looks.TIN

    def rim(z, x0, x1, half, soft=0.05):
        points = []
        for (a, b), first in zip(((x1, half), (x0, half), (x0, -half), (x1, -half)), range(4)):
            for k in range(4):
                t = math.pi / 2 * (first + k / 3)
                cx, cy = a - math.copysign(soft, a - (x0 + x1) / 2), b - math.copysign(soft, b)
                points.append((cx + soft * math.cos(t), cy + soft * math.sin(t), z))
        return points

    outer = [
        (0.34, -0.26, 0.28, 0.17),
        (0.36, -0.30, 0.30, 0.19),
        (0.63, -0.50, 0.42, 0.32),
        (0.645, -0.515, 0.43, 0.33),
    ]
    inner = [(0.64, -0.50, 0.42, 0.318), (0.375, -0.295, 0.295, 0.183)]
    s.loft([rim(*it) for it in outer + inner], tray)
    s.loft([rim(0.37, -0.29, 0.29, 0.18), rim(0.45, -0.34, 0.33, 0.215), rim(0.49, -0.20, 0.20, 0.10)], WET_SAND)
    for way in (-1, 1):
        frame = [
            (-0.72, way * 0.055, 0.21),
            (-0.30, way * 0.15, 0.32),
            (0.32, way * 0.235, 0.36),
            (0.90, way * 0.29, 0.60),
        ]
        s.tube(frame, 0.017, looks.RUSTY, 0, 9)
        s.tube([(0.74, way * 0.273, 0.533), (0.925, way * 0.293, 0.612)], 0.023, looks.RUBBER, 0, 10)
        leg = [
            (0.10, way * 0.21, 0.345),
            (0.24, way * 0.225, 0.02),
            (0.36, way * 0.225, 0.02),
            (0.43, way * 0.245, 0.40),
        ]
        s.tube(leg, 0.013, looks.RUSTY, -6, 7)
        s.tube([(-0.66, way * 0.063, 0.22), (-0.42, way * 0.20, 0.50)], 0.010, looks.RUSTY, 4, 6)
        for a in (-0.18, 0.16):
            with s.at(moved(a, way * 0.17, 0.352)):
                s.turned([(0.012, 0), (0.012, 0.012), (0.006, 0.016)], looks.IRON, 0, 8)
    s.tube([(0.30, -0.225, 0.02), (0.30, 0.225, 0.02)], 0.011, looks.RUSTY, 0, 6)
    with s.at(moved(-0.72, 0, 0.21, tilt=math.pi / 2)):
        tyre = [
            (0.125, -0.030),
            (0.170, -0.036),
            (0.200, -0.022),
            (0.207, 0.0),
            (0.200, 0.022),
            (0.170, 0.036),
            (0.125, 0.030),
        ]
        s.turned(tyre, looks.RUBBER, 0, 32)
        s.turned([(0.128, -0.020), (0.128, 0.020)], looks.RUSTY, 0, 24)
        s.turned([(0.028, -0.065), (0.028, 0.065)], looks.IRON, 0, 14)
        for i in range(24):
            with s.at(moved(turn=math.tau * i / 24)):
                s.box((0.198, 0.211), (-0.012, 0.012), (-0.022, 0.022), looks.RUBBER, 6, 0)


@on_the_ground
def sand(s):
    with s.at(moved(0, 1.0)):
        rx, ry, high = 1.24, 1.04, 0.86
        point = heap(s, 0, 0, rx, ry, high, looks.SAND, 1.3)
        heap(s, 0.62, -0.62, 0.52, 0.40, 0.17, WET_SAND, 4.0, 0.006, 34, 9)
        x, y, z = point(0.34, -1.0)
        shovel(s, x, y, z + 0.02, 0.5, 0.28)
        for _ in range(60):
            a, t = s.random.uniform(0, math.tau), s.random.uniform(0.80, 1.16)
            x, y, z = point(t, a)
            stone(s, x, y, max(z, 0.004), s.random.uniform(0.008, 0.026), looks.SAND)
    with s.at(moved(0.2, -1.4, turn=-math.pi / 2 + 0.3)):
        wheelbarrow(s)


def rods(s):
    """Ribbed steel for concrete, tied in a bundle, on two blocks. It lies along x."""
    r = s.random
    for i in range(20):
        y, z = 0.027 * (i % 7 - 3) + r.uniform(-0.006, 0.006), 0.222 + 0.020 * (i // 7)
        shift, sway = r.uniform(-0.10, 0.10), r.uniform(-0.05, 0.05)
        line = []
        for k in range(9):
            t = k / 8
            x = -2.24 + 4.48 * t + shift
            sag = 0.05 * max(0.0, abs(t - 0.5) - 0.28) / 0.22
            line.append((x, y + sway * (t - 0.5) ** 3 * 8, z - sag + r.uniform(-0.002, 0.002)))
        s.tube(line, 0.0075, looks.RUSTY if i % 4 else looks.IRON, r.uniform(-12, 12), 6)
    for x in (-1.25, 1.20):
        block(s, x, 0, 0.0, 0.1 * x)
    for x in (-1.8, -0.55, 0.5, 1.75):
        ring = [
            (x + 0.01 * math.cos(3 * a), 0.115 * math.cos(a), 0.240 + 0.050 * math.sin(a))
            for a in (math.tau * k / 14 for k in range(15))
        ]
        s.tube(ring, 0.003, looks.RUSTY, 10, 4)
        s.tube([(x, -0.03, 0.288), (x + 0.03, -0.06, 0.325)], 0.003, looks.RUSTY, 10, 4)


def trunks(s):
    """Straight trunks of eucalyptus that hold up the formwork, between four stakes."""
    r = s.random
    places = [(0.115 * (i - 3), 0.055) for i in range(7)] + [(0.115 * (i - 2.5), 0.150) for i in range(6)]
    places += [(0.115 * (i - 1.5), 0.245) for i in range(4)]
    for i, (y, z) in enumerate(places):
        shift, thick = r.uniform(-0.12, 0.12), r.uniform(0.043, 0.053)
        a, b = r.uniform(-0.02, 0.02), r.uniform(-0.008, 0.008)
        line = [(-1.70 + shift + 3.40 * k / 6, y + a * math.sin(1.1 * k + i), z + b * math.sin(k)) for k in range(7)]
        s.tube(line, thick, looks.PALE_WOOD if i % 3 else looks.WOOD, r.uniform(-14, 10), 12, thick * 0.80)
        for k in range(2):
            x = r.uniform(-1.4, 1.4)
            s.tube([(x, y, z + thick * 0.6), (x + 0.012, y + 0.01, z + thick * 1.25)], 0.012, looks.WOOD, -10, 6, 0.008)
    for x in (-1.05, 1.10):
        for way in (-1, 1):
            foot, lean = way * 0.425, r.uniform(-0.04, 0.04)
            s.tube([(x, foot, 0.0), (x + lean, foot + way * 0.01, 0.54)], 0.026, looks.WOOD, -8, 9, 0.021)


def block_pile(s):
    """New blocks, stacked for the masons, and a few that fell. The pile is long along x."""
    r = s.random
    for column, rows in enumerate((4, 4, 3, 2)):
        for row in range(rows):
            x, y = -0.70 + 0.215 * column + 0.02 * r.uniform(-1, 1), r.uniform(-0.012, 0.012)
            block(s, x, y, 0.197 * row, math.pi / 2 + r.uniform(-0.03, 0.03))
    for x, y, z, turn in ((0.30, 0.10, 0.0, 0.5), (0.62, -0.16, 0.0, -0.35), (0.52, 0.0, 0.197, 1.1)):
        block(s, x, y, z, turn)
    for _ in range(26):
        stone(s, r.uniform(-0.8, 0.9), r.uniform(-0.42, 0.42), 0.006, r.uniform(0.008, 0.024), looks.GREY_BLOCK)


@on_the_ground
def blocks(s):
    with s.at(moved(-0.95, 0, turn=math.pi / 2)):
        rods(s)
    with s.at(moved(-0.2, 0.4, turn=math.pi / 2)):
        trunks(s)
    with s.at(moved(0.75, -1.2, turn=math.pi / 2)):
        block_pile(s)


def gravel(s):
    """Broken stone: a heap whose skin is all single stones."""
    r, rx, ry, high = s.random, 0.93, 0.82, 0.58
    point = heap(s, 0, 0, rx, ry, high, DARK_GRAVEL, 2.2, 0.01, 40, 12)
    for i in range(620):
        # Stones lie as dense at the top as at the foot.
        a, t = 2.39996 * i, math.sqrt((i + 0.5) / 620)
        x, y, z = point(t, a + r.uniform(-0.05, 0.05))
        stone(s, x, y, z + 0.008, r.uniform(0.024, 0.038), looks.GRAVEL if i % 5 else DARK_GRAVEL, 0.75, 5)
    for _ in range(46):
        a, t = r.uniform(0, math.tau), r.uniform(0.98, 1.16)
        x, y, _ = point(t, a)
        stone(s, x, y, 0.010, r.uniform(0.012, 0.028), looks.GRAVEL)


def cement(s):
    """Bags of cement on a pallet. One is open, and its dust lies around it."""
    r = s.random
    for x in (-0.50, 0.0, 0.50):
        s.box((x - 0.045, x + 0.045), (-0.55, 0.55), (0.0, 0.085), looks.WOOD, 0, 0.004)
    for i in range(7):
        y = -0.50 + 0.167 * i
        s.box((-0.57, 0.57), (y - 0.052, y + 0.052), (0.086, 0.106), looks.PALE_WOOD, r.uniform(-12, 8), 0.003)
    for layer in range(4):
        for i in range(4 if layer < 3 else 3):
            x, y = (-0.28, 0.28)[i % 2], (-0.24, 0.24)[i // 2]
            bag(s, x + r.uniform(-0.012, 0.012), y + r.uniform(-0.012, 0.012), 0.106 + 0.118 * layer, i + layer)
    heap(s, -0.10, -0.66, 0.26, 0.12, 0.045, looks.CEMENT, 3.0, 0.003, 26, 7)


def bag(s, x, y, z, turn):
    """A paper bag of cement that lies flat, with its sewn ends and a printed band."""
    with s.at(moved(x, y, z, turn=math.pi * (turn % 2) + s.random.uniform(-0.03, 0.03))):
        rows = []
        for along, wide, thick in (
            (-0.268, 0.200, 0.006),
            (-0.258, 0.206, 0.012),
            (-0.225, 0.218, 0.094),
            (-0.15, 0.226, 0.116),
            (0.0, 0.228, 0.122),
            (0.15, 0.226, 0.116),
            (0.225, 0.218, 0.094),
            (0.258, 0.206, 0.012),
            (0.268, 0.200, 0.006),
        ):
            ring = []
            for k in range(20):
                a = math.tau * k / 20
                b, c = math.cos(a), math.sin(a)
                push = 1 / (abs(b) ** 5 + abs(c) ** 5) ** 0.2
                crease = 0.0025 * math.sin(9 * a + 60 * along)
                ring.append((along, wide * b * push, 0.060 + (thick / 2 + crease) * c * push))
            rows.append(ring)
        s.loft(rows, PAPER, s.random.uniform(-8, 6))
        for a, b in ((-0.10, -0.035), (0.035, 0.05)):
            s.box((a, b), (-0.15, 0.15), (0.110, 0.1225), looks.BLUE_PAINT, 0, 0)


def mixer(s):
    """A concrete mixer with its drum, its ring of teeth, its motor under a hood and its wheel to tip it."""
    paint = ORANGE_PAINT
    for y in (-0.36, 0.36):
        for way in (-1, 1):
            s.tube([(way * 0.42, y, 0.03), (way * 0.05, y * 0.98, 0.86)], 0.024, paint, 0, 9)
            s.box((way * 0.42 - 0.06, way * 0.42 + 0.06), (y - 0.05, y + 0.05), (0.0, 0.022), paint, -8, 0.004)
        s.tube([(-0.27, y, 0.34), (0.27, y, 0.34)], 0.017, paint, -4, 8)
        with s.at(moved(0, y, 0.87, tilt=math.pi / 2)):
            s.turned([(0.060, -0.035), (0.066, -0.028), (0.066, 0.028), (0.060, 0.035)], looks.IRON, 0, 18)
    for x in (-0.42, 0.42):
        s.tube([(x, -0.36, 0.045), (x, 0.36, 0.045)], 0.020, paint, -4, 8)
    for y in (-0.44, 0.44):
        with s.at(moved(0.44, y, 0.15, tilt=math.pi / 2)):
            s.turned(
                [(0.10, -0.028), (0.145, -0.028), (0.152, 0.0), (0.145, 0.028), (0.10, 0.028)], looks.RUBBER, 0, 24
            )
            s.turned([(0.102, -0.018), (0.102, 0.018)], paint, 0, 18)
    s.tube([(0.44, -0.46, 0.15), (0.44, 0.46, 0.15)], 0.014, looks.IRON, 0, 8)
    # The yoke carries the drum, which leans towards the street.
    s.tube(
        [(0, -0.38, 0.87), (0.02, -0.34, 0.66), (0.05, 0, 0.56), (0.02, 0.34, 0.66), (0, 0.38, 0.87)],
        0.028,
        paint,
        0,
        10,
    )
    with s.at(moved(0.0, 0, 0.93, roll=-0.62)):
        shell = [
            (0.16, -0.36),
            (0.25, -0.34),
            (0.335, -0.20),
            (0.35, -0.08),
            (0.352, 0.06),
            (0.335, 0.12),
            (0.205, 0.47),
        ]
        shell += [
            (0.212, 0.48),
            (0.205, 0.49),
            (0.194, 0.47),
            (0.322, 0.11),
            (0.336, 0.04),
            (0.320, -0.18),
            (0.10, -0.31),
        ]
        s.turned(shell, paint, 0, 36)
        s.turned([(0.352, -0.035), (0.372, -0.030), (0.372, 0.010), (0.352, 0.015)], looks.IRON, 0, 36)
        for i in range(44):
            with s.at(moved(turn=math.tau * i / 44)):
                s.box((0.368, 0.386), (-0.010, 0.010), (-0.028, 0.008), looks.IRON, 6, 0)
        for i in range(3):
            with s.at(moved(turn=math.tau * i / 3 + 0.5)):
                s.box((0.17, 0.30), (-0.004, 0.004), (-0.14, 0.24), looks.CEMENT, -10, 0)
        s.turned([(0.30, -0.22), (0.24, -0.15), (0.02, -0.13)], looks.CEMENT, 0, 24)
    s.box((-0.20, 0.20), (0.44, 0.64), (0.60, 0.98), paint, 6, 0.030, 2)
    for i in range(6):
        s.box((-0.12, 0.12), (0.632, 0.646), (0.68 + 0.035 * i, 0.692 + 0.035 * i), looks.DARK, 0, 0)
    s.tube([(-0.05, 0.40, 0.87), (-0.05, 0.47, 0.87)], 0.030, looks.IRON, 0, 12)
    # The wheel that tips the drum.
    with s.at(moved(0, -0.47, 0.87, tilt=math.pi / 2)):
        ring = [(0.27 * math.cos(a), 0.27 * math.sin(a), 0.0) for a in (math.tau * k / 32 for k in range(33))]
        s.tube(ring, 0.013, looks.IRON, 0, 8)
        s.turned([(0.034, -0.08), (0.034, 0.03), (0.02, 0.04)], looks.IRON, 0, 14)
        for i in range(4):
            a = math.tau * i / 4 + 0.4
            s.tube(
                [(0.03 * math.cos(a), 0.03 * math.sin(a), 0), (0.27 * math.cos(a), 0.27 * math.sin(a), 0)],
                0.009,
                looks.IRON,
                0,
                6,
            )


@on_the_ground
def concrete(s):
    with s.at(moved(0, 1.15)):
        gravel(s)
    with s.at(moved(-0.4, -0.4)):
        cement(s)
    with s.at(moved(0.3, -1.5)):
        mixer(s)
    bucket(s, 0.62, -0.42, 0.0, looks.RUBBER)
    bucket(s, 0.88, -0.62, 0.0, looks.RUBBER)


@on_the_ground
def scaffold(s):
    """A scaffold of round wood, nailed and tied, with two floors of boards and a ladder. It is long along y."""
    r = s.random
    with s.at(moved(turn=math.pi / 2)):
        for x in (-1.30, 0.0, 1.30):
            for y in (-0.55, 0.55):
                a, b = r.uniform(-0.03, 0.03), r.uniform(-0.03, 0.03)
                top = 3.68 - r.uniform(0.0, 0.22)
                s.tube(
                    [(x, y, 0.0), (x + a, y + b, top / 2), (x + a * 0.4, y, top)],
                    0.047,
                    looks.PALE_WOOD,
                    r.uniform(-12, 8),
                    12,
                    0.036,
                )
        for z in (1.18, 2.38, 3.18):
            for y in (-0.60, 0.60):
                sag = r.uniform(-0.03, 0.03)
                s.tube(
                    [(-1.44, y, z + sag), (0, y, z - 0.01), (1.44, y, z - sag)],
                    0.036,
                    looks.WOOD,
                    r.uniform(-10, 8),
                    10,
                    0.030,
                )
                for x in (-1.30, 0.0, 1.30):
                    tie(s, x, y * 0.955, z)
            if z < 3:
                for x in (-1.24, -0.42, 0.42, 1.24):
                    s.tube(
                        [(x, -0.78, z + 0.068), (x + r.uniform(-0.03, 0.03), 0.78, z + 0.068)],
                        0.032,
                        looks.WOOD,
                        r.uniform(-10, 8),
                        10,
                    )
                for i in range(4):
                    y, e = -0.40 + 0.265 * i, r.uniform(-0.06, 0.06)
                    s.box(
                        (-1.38 + e, 1.38 + e),
                        (y - 0.115, y + 0.115),
                        (z + 0.100, z + 0.128),
                        looks.OLD_WOOD,
                        r.uniform(-14, 8),
                        0.003,
                    )
        for y in (-0.63, 0.63):
            s.tube([(-1.32, y, 0.18), (1.32, y, 2.32)], 0.026, looks.WOOD, 0, 8)
        masses.ladder(s, (0.92, -1.0 + 0.12, 0.0), (0.92, -0.66, 2.75), 9, 0.40)
        bucket(s, -0.7, 0.05, 1.31, looks.RUBBER)
        bucket(s, -0.35, -0.22, 2.51, looks.RUBBER)


def tie(s, x, y, z):
    """A few turns of old rope where two trunks cross."""
    for i in range(3):
        e = 0.014 * (i - 1)
        ring = [
            (x + 0.058 * math.cos(a) + e, y + 0.075 * math.sin(a), z + 0.05 * math.cos(a) + e)
            for a in (math.tau * k / 12 for k in range(13))
        ]
        s.tube(ring, 0.007, looks.SACK, -16, 5)


@on_the_ground
def rubble(s):
    """What is left of a wall: broken blocks, lumps of mortar, bricks and bent steel."""
    r, rx, ry, high = s.random, 0.62, 0.58, 0.42
    point = heap(s, 0, 0, rx, ry, high, looks.CEMENT, 2.0, 0.03, 34, 10)
    for i in range(260):
        a, t = 2.39996 * i, math.sqrt((i + 0.5) / 260) * 1.08
        x, y, z = point(t, a)
        look = looks.FIRED_BRICK if i % 9 == 0 else (looks.GREY_BLOCK if i % 2 else looks.CEMENT)
        stone(s, x, y, z + 0.004, r.uniform(0.018, 0.058) * (1.2 - 0.5 * t), look)
    for i, (t, a) in enumerate(
        ((0.10, 0.4), (0.52, 1.5), (0.50, 3.0), (0.56, 4.3), (0.55, 5.5), (0.86, 0.6), (0.88, 3.7))
    ):
        x, y, z = point(t, a)
        with s.at(
            moved(x, y, z - 0.03, turn=a + r.uniform(-0.6, 0.6), tilt=r.uniform(-0.5, 0.5), roll=r.uniform(-0.35, 0.35))
        ):
            if i % 3 == 2:
                s.box((-0.11, 0.11), (-0.055, 0.055), (0.0, 0.07), looks.FIRED_BRICK, 0, 0.006)
            else:
                half_block(s)
    for a, high_ in ((0.6, 0.86), (1.9, 0.74), (4.2, 0.62)):
        x, y, _ = point(0.25, a)
        line = [(x, y, 0.22), (x * 1.5, y * 1.4, 0.46), (x * 2.6, y * 1.9, high_), (x * 3.4, y * 2.6, high_ - 0.10)]
        s.tube(line, 0.007, looks.RUSTY, 0, 6)


def half_block(s):
    """A concrete block that broke through one of its holes."""
    r = s.random
    for a in (-1, 1):
        s.box(
            (-0.10 + r.uniform(-0.01, 0.01), 0.10 + r.uniform(-0.04, 0.03)),
            sorted((a * 0.066, a * 0.098)),
            (0.0, 0.19),
            looks.GREY_BLOCK,
            0,
            0.006,
        )
    s.box((-0.115, -0.080), (-0.098, 0.098), (0.0, 0.19), looks.GREY_BLOCK, 0, 0.006)
