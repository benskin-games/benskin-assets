"""A fire between three stones, the pot that stands on it, and a branch that fell on the road."""

import math

from mathutils import Vector

from . import looks
from .cooking import ALUMINIUM, EMBER, SOOT
from .cooking import pot as cooking_pot
from .poles import limb
from .site import heap, on_the_ground, stone
from .solid import mixed, moved

ASH = (mixed(asphalt=0.52, wall_cream=0.34, laterite_dust=0.14), "earth")
HEARTHSTONE = (mixed(asphalt=0.62, charcoal=0.16, wall_cream=0.22), "plain")
LEAVES = (mixed(foliage=0.88, ripe_plantain=0.12), "coat")
DARK_LEAVES = (mixed(foliage=0.86, charcoal=0.14), "coat")
BARK = (mixed(laterite_wet=0.40, asphalt=0.40, laterite_dust=0.20), "wood")
HEARTWOOD = (mixed(laterite_dust=0.56, wall_cream=0.30, laterite=0.14), "wood")


def fire(s):
    q = s.random
    heap(s, 0, 0, 0.30, 0.28, 0.035, ASH, seed=3.3, rough=0.005, sides=34, rows=9)
    # Three stones carry the pot.
    for i, r in enumerate((0.108, 0.104, 0.110)):
        a = math.tau * i / 3 + 0.5
        rings = []
        for z, wide in (
            (-0.02, 0.86),
            (0.03, 1.0),
            (0.085, 0.98),
            (0.135, 0.86),
            (0.160, 0.66),
            (0.170, 0.36),
        ):
            ring_ = []
            for j in range(14):
                t = math.tau * j / 14
                own = (
                    r * wide * (1 + 0.10 * math.sin(2 * t + 2 * i) + 0.06 * math.sin(3 * t + i)) * q.uniform(0.96, 1.04)
                )
                ring_.append(
                    (
                        0.215 * math.cos(a) + own * math.cos(t),
                        0.205 * math.sin(a) + own * math.sin(t),
                        z,
                    )
                )
            rings.append(ring_)
        s.loft(rings, HEARTHSTONE, (-10, 4, -3)[i])
    # The wood: each stick is black where it burns.
    for i, (a, long, r) in enumerate(
        (
            (1.55, 0.40, 0.027),
            (3.62, 0.44, 0.030),
            (5.72, 0.43, 0.026),
            (5.35, 0.36, 0.019),
        )
    ):
        way = Vector((math.cos(a), math.sin(a), 0))
        near, far = (
            way * 0.05 + Vector((0, 0, 0.066)),
            way * long + Vector((0, 0, r + 0.004)),
        )
        middle = near.lerp(far, 0.36)
        limb(
            s,
            [middle, middle.lerp(far, 0.5) + Vector((0, 0, 0.004)), far],
            [r * 0.96, r, r * 0.94],
            BARK,
            6 * (-1) ** i,
            11,
            3,
            False,
        )
        limb(
            s,
            [near, near.lerp(middle, 0.55), middle + way * 0.004],
            [r * 0.55, r * 0.84, r * 1.0],
            SOOT,
            0,
            11,
            3,
        )
        s.tube([far, far + way * 0.002], r * 0.72, HEARTWOOD, 0, 11)
    for i in range(34):
        a, r = q.uniform(0, math.tau), 0.115 * math.sqrt(q.random())
        hot = r < 0.07
        look = EMBER if i % 3 == 0 and hot else SOOT if i % 3 else looks.ORANGE if hot else ASH
        stone(
            s,
            r * math.cos(a),
            r * math.sin(a),
            0.036 + 0.018 * q.random(),
            q.uniform(0.012, 0.024),
            look,
            0.8,
            5,
        )


def pot(s):
    r, h = 0.205, 0.275
    cooking_pot(s, 0, 0, 0.0, r, h, ALUMINIUM)
    # Soot covers what the flames reach.
    s.turned(
        [
            (r * 0.60, -0.002),
            (r * 0.815, 0.009),
            (r * 0.985, h * 0.28),
            (r * 1.004, h * 0.36),
            (r * 0.99, h * 0.40),
        ],
        SOOT,
        0,
        26,
    )


@on_the_ground
def cooking(s):
    """The fire with its pot, which stands on the stones."""
    fire(s)
    with s.at(moved(z=0.17)):
        pot(s)


def leaf(s, at, way, long, look, droop=0.3):
    """One leaf: a pointed blade with a fold along its middle."""
    way = Vector(way).normalized()
    side = way.cross(Vector((0, 0, 1)))
    side = side.normalized() if side.length > 0.01 else Vector((1, 0, 0))
    up, rows = side.cross(way), []
    for t, wide in ((0.0, 0.04), (0.35, 1.0), (0.70, 0.72), (1.0, 0.03)):
        p = Vector(at) + way * long * t - Vector((0, 0, droop * long * t * t))
        e = side * long * 0.21 * wide
        rows.append(
            [
                p - e + up * 0.10 * long * wide,
                p,
                p + e + up * 0.10 * long * wide,
                p - up * 0.004,
            ]
        )
    s.loft(rows, look, s.random.uniform(-22, 14))


def twig(s, start, end, leaves, look):
    """A twig with pairs of leaves, and one leaf at its end."""
    start, end = Vector(start), Vector(end)
    middle = start.lerp(end, 0.5) + Vector((0, 0, 0.03))
    limb(s, [start, middle, end], [0.011, 0.007, 0.003], BARK, 8, 7, 3, False)
    way, q = (end - start).normalized(), s.random
    side = way.cross(Vector((0, 0, 1))).normalized()
    for i in range(leaves):
        t = 0.22 + 0.76 * i / leaves
        p = start.lerp(middle, 2 * t) if t < 0.5 else middle.lerp(end, 2 * t - 1)
        for e in (-1, 1):
            out = way * q.uniform(0.35, 0.8) + side * e + Vector((0, 0, q.uniform(-0.25, 0.55)))
            leaf(s, p, out, q.uniform(0.15, 0.23), look, q.uniform(0.1, 0.5))
    leaf(s, end, way, 0.18, look)


@on_the_ground
def branch(s):
    stem = [
        (-2.60, -0.02, 0.30),
        (-1.95, 0.05, 0.36),
        (-1.10, -0.06, 0.40),
        (-0.20, 0.02, 0.37),
        (0.70, 0.12, 0.33),
        (1.55, 0.02, 0.40),
        (2.20, -0.12, 0.52),
    ]
    limb(
        s,
        stem,
        [0.070, 0.066, 0.060, 0.052, 0.043, 0.030, 0.016],
        BARK,
        0,
        16,
        5,
        False,
    )
    # Where it broke off: pale wood and long splinters.
    s.tube([(-2.612, -0.02, 0.299), (-2.595, -0.02, 0.300)], 0.058, HEARTWOOD, 0, 14)
    for i in range(7):
        a = math.tau * i / 7
        y, z = -0.02 + 0.036 * math.cos(a), 0.30 + 0.036 * math.sin(a)
        s.tube(
            [(-2.59, y, z), (-2.625 - 0.012 * (i % 3), y * 1.1, z + 0.004)],
            0.012,
            HEARTWOOD,
            5 * (i % 3),
            5,
            0.002,
        )
    for x, y, z, tilt in ((-1.45, -0.04, 0.45, 0.3), (0.25, 0.10, 0.41, -0.7)):
        with s.at(moved(x, y, z, tilt=tilt)):
            s.turned(
                [(0.030, -0.05), (0.026, 0.0), (0.024, 0.035), (0.014, 0.040)],
                BARK,
                -8,
                9,
            )
            s.turned([(0.019, 0.034), (0.017, 0.042)], HEARTWOOD, 0, 9)
    boughs = (
        ((-0.95, -0.05, 0.40), (-0.55, -0.55, 0.50), (-0.25, -0.98, 0.42)),
        ((-0.35, 0.01, 0.38), (0.05, 0.50, 0.55), (0.45, 0.98, 0.60)),
        ((0.55, 0.10, 0.34), (0.95, -0.32, 0.45), (1.35, -0.85, 0.40)),
        ((1.05, 0.09, 0.35), (1.45, 0.45, 0.60), (1.90, 0.88, 0.66)),
        ((1.55, 0.02, 0.40), (1.95, 0.20, 0.62), (2.38, 0.38, 0.74)),
        ((1.95, -0.08, 0.47), (2.20, -0.38, 0.50), (2.42, -0.66, 0.42)),
        ((0.10, 0.05, 0.36), (0.40, -0.12, 0.62), (0.80, -0.30, 0.78)),
        ((2.20, -0.12, 0.52), (2.36, -0.10, 0.56), (2.50, -0.06, 0.60)),
    )
    q = s.random
    for i, line in enumerate(boughs):
        limb(s, line, [0.026, 0.018, 0.008], BARK, 4, 8, 4, False)
        a, b, c = (Vector(p) for p in line)
        look = LEAVES if i % 3 else DARK_LEAVES
        for k in range(4):
            t = 0.35 + 0.65 * k / 3
            p = a.lerp(b, 2 * t) if t < 0.5 else b.lerp(c, 2 * t - 1)
            way = (c - a).normalized()
            side = way.cross(Vector((0, 0, 1))).normalized() * (-1) ** k
            end = (
                p + way * q.uniform(0.10, 0.20) + side * q.uniform(0.12, 0.26) + Vector((0, 0, q.uniform(-0.10, 0.14)))
            )
            end.x, end.y = min(2.50, end.x), max(-1.05, min(1.05, end.y))
            end.z = max(0.10, end.z)
            twig(s, p, end, 3, look)
    for x, y, r in ((-1.98, 0.02, 0.17), (0.72, 0.10, 0.165)):
        stone(s, x, y, r * 0.72, r, HEARTHSTONE, 0.86, 9)
