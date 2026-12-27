"""Twenty metres of the edge of the quay. It repeats along the water, so both of its ends are flat and equal."""

import math

from . import looks
from .port_goods import ROPE
from .port_parts import BLACK, YELLOW
from .solid import mixed, moved

TOP = 3.2
QUAY = (mixed(asphalt=0.50, wall_cream=0.30, laterite_dust=0.20), "concrete")
WET = (mixed(asphalt=0.52, foliage=0.24, charcoal=0.24), "concrete")


def lorry_tyre(s, x, y, z, r=0.62):
    """The tyre of a lorry against the wall, with its ribs."""
    with s.at(moved(x, y, z, tilt=math.pi / 2)):
        line = [
            (0.34, -0.13),
            (0.50, -0.155),
            (0.585, -0.14),
            (r, -0.08),
            (r, 0.08),
            (0.585, 0.14),
            (0.50, 0.155),
            (0.34, 0.13),
        ]
        sides = 24
        rows = []
        for i in range(sides):
            a = 2 * math.pi * i / sides
            rows.append([s.vert((q * math.cos(a), q * math.sin(a), d)) for q, d in line])
        new, n = s.mesh.faces.new, len(line)
        s.close(
            [
                new((rows[i][j], rows[i][(j + 1) % n], rows[(i + 1) % sides][(j + 1) % n], rows[(i + 1) % sides][j]))
                for i in range(sides) for j in range(n)
            ],
            looks.RUBBER,
        )  # fmt: skip
        for i in range(sides):
            with s.at(moved(turn=2 * math.pi * (i + 0.5) / sides)):
                s.box(
                    (r - 0.03, r + 0.012),
                    (-0.05, 0.05),
                    (-0.09 + 0.02 * (i % 2), 0.07 + 0.02 * (i % 2)),
                    looks.RUBBER,
                    6,
                    0,
                )


def chain(s, a, b, look=looks.RUSTY):
    """Links in turn, each across the one before it."""
    count = max(2, round(math.dist(a, b) / 0.105))
    for i in range(count):
        p = [m + (n - m) * (i + 0.5) / count for m, n in zip(a, b)]
        wide, deep = (0.035, 0.012) if i % 2 else (0.012, 0.035)
        s.box(
            (p[0] - wide, p[0] + wide),
            (p[1] - deep, p[1] + deep),
            (p[2] - 0.066, p[2] + 0.066),
            look,
            4 * (i % 2),
            0.006,
        )


def bollard(s, x, y):
    with s.at(moved(x, y)):
        line = [
            (0.42, 0),
            (0.42, 0.05),
            (0.27, 0.10),
            (0.21, 0.20),
            (0.21, 0.38),
            (0.34, 0.50),
            (0.37, 0.58),
            (0.33, 0.66),
            (0.14, 0.70),
        ]
        s.turned([(r, TOP + z) for r, z in line], YELLOW, 0, 24)
        for i in range(6):
            a = math.pi * i / 3
            s.tube([(0.35 * math.cos(a), 0.35 * math.sin(a), TOP + z) for z in (0.04, 0.095)], 0.035, looks.RUSTY, 0, 6)


def quay_wall(s):
    with s.at(moved(y=-1.25)):
        for i in range(8):
            a, b = -10 + 2.5 * i, -7.5 + 2.5 * i
            ends = (a + 0.008 * (i > 0), b - 0.008 * (i < 7))
            s.box(ends, (0.0, 3.0), (0.62, TOP - 0.42), QUAY, s.random.uniform(-5, 4), 0)
            s.box(ends, (-0.015, 3.0), (0.0, 0.62), WET, s.random.uniform(-6, 5), 0)
        s.box((-9.99, 9.99), (0.03, 2.9), (0.1, TOP - 0.5), looks.DARK, 0, 0)
        for i in range(4):
            a, b = -10 + 5 * i, -5 + 5 * i
            s.box((a + 0.01 * (i > 0), b - 0.01 * (i < 3)), (-0.28, 3.0), (TOP - 0.42, TOP), QUAY, 6 - 3 * i % 5, 0)
        for i in range(20):
            s.box((-10 + i, -9 + i), (-0.10, 0.16), (TOP, TOP + 0.13), (YELLOW, BLACK)[i % 2], 0, 0)
        for x in (-7.5, -2.5, 2.5, 7.5):
            lorry_tyre(s, x, -0.17, 0.95)
            lorry_tyre(s, x, -0.44, 2.05)
            for e in (-0.30, 0.30):
                s.box((x + e - 0.05, x + e + 0.05), (-0.30, -0.27), (TOP - 0.22, TOP - 0.08), looks.IRON, 0, 0.008)
                chain(s, (x + e, -0.34, TOP - 0.10), (x + e, -0.40, 2.5))
                chain(s, (x + e, -0.30, 1.75), (x + e, -0.20, 1.35))
        for x in (-5, 5):
            bollard(s, x, 0.95)
        rope(s)
        # The ladder goes down to the water.
        for e in (-0.24, 0.24):
            line = [
                (e, 0.35, TOP + 0.02),
                (e, 0.33, TOP + 0.55),
                (e, -0.02, TOP + 0.68),
                (e, -0.38, TOP + 0.50),
                (e, -0.42, 0.15),
            ]
            s.tube(line, 0.028, YELLOW, 0, 8)
        for i in range(10):
            s.tube([(-0.24, -0.42, 0.35 + 0.3 * i), (0.24, -0.42, 0.35 + 0.3 * i)], 0.018, YELLOW, -4, 6)
        for z in (1.0, 2.4):
            for e in (-0.24, 0.24):
                s.box((e - 0.02, e + 0.02), (-0.42, 0.0), (z - 0.03, z + 0.03), YELLOW, -8, 0)
        # Drains, and stones that broke off the edge.
        for x in (-8.9, 6.3):
            s.box((x - 0.22, x + 0.22), (1.75, 2.05), (TOP, TOP + 0.006), looks.IRON, 0, 0)
            for i in range(6):
                s.box(
                    (x - 0.19 + 0.065 * i, x - 0.16 + 0.065 * i),
                    (1.78, 2.02),
                    (TOP + 0.006, TOP + 0.010),
                    looks.DARK,
                    0,
                    0,
                )


def rope(s):
    """A rope with three turns around one bollard. It hangs over the edge."""
    line = [
        (
            -5 + 0.255 * math.cos(2 * math.pi * i / 13),
            0.95 + 0.255 * math.sin(2 * math.pi * i / 13),
            TOP + 0.15 + 0.0052 * i,
        )
        for i in range(40)
    ]
    line += [(-5.35, 0.4, TOP + 0.20), (-5.8, 0.0, TOP + 0.17), (-6.2, -0.36, TOP), (-6.35, -0.42, TOP - 0.9)]
    s.tube([*line, (-6.4, -0.40, 0.6), (-6.45, -0.40, 0.05)], 0.034, ROPE, 0, 8)
