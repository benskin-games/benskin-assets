"""What waits on the quay: a pile of trunks, and sacks, barrels, crates, a drum of cable and rope."""

import math

from . import looks, signs, works
from .port_parts import beam
from .port_stacks import lying
from .solid import mixed, moved

BARK = (mixed(laterite_wet=0.46, asphalt=0.34, laterite_dust=0.20), "wood")
CUT = (mixed(laterite_dust=0.56, wall_cream=0.22, laterite=0.22), "wood")
HEART = (mixed(laterite=0.50, laterite_dust=0.36, laterite_wet=0.14), "wood")
ROPE = (mixed(laterite_dust=0.60, wall_cream=0.26, asphalt=0.14), "cloth")
LOG = 0.52


def trunk(s, x, y, z, radius, long, turn):
    """A trunk with a rough skin and its rings on the sawn ends."""
    sides = 20
    knots = [1 + s.random.uniform(-0.055, 0.045) for _ in range(sides)]
    bend = s.random.uniform(-0.03, 0.03), s.random.uniform(-0.03, 0.03)
    with s.at(moved(x - long / 2, y, z, roll=math.pi / 2)), s.at(moved(turn=turn)):

        def ring(t, grow=1.0):
            line = []
            for j, knot in enumerate(knots):
                a, r = 2 * math.pi * j / sides, radius * knot * (1 - 0.05 * t) * grow
                swell = 1 + 0.02 * math.sin(7 * t + 2.1 * j)
                line.append((
                    r * swell * math.cos(a) + bend[0] * math.sin(math.pi * t),
                    r * swell * math.sin(a) + bend[1] * math.sin(math.pi * t), long * t,
                ))  # fmt: skip
            return line

        s.loft([ring(0, 0.95), *(ring(t) for t in (0.004, 0.2, 0.4, 0.6, 0.8, 0.996)), ring(1, 0.95)], BARK)
        for end, out in ((0, -1), (1, 1)):
            for grow, look, step in (
                (0.90, CUT, 0.006),
                (0.62, HEART, 0.010),
                (0.58, CUT, 0.013),
                (0.30, HEART, 0.017),
            ):
                face = [(p[0], p[1], p[2] + out * step) for p in ring(end, grow)]
                s.loft([[(p[0], p[1], long * end - out * 0.004) for p in face], face], look)
        # The mark of the forester, painted on some of them.
        if s.random.random() < 0.5:
            s.box((-0.16, 0.16), (-0.03, 0.03), (long + 0.015, long + 0.022), looks.RED, 0, 0)


def log_pile(s):
    for count, level in ((5, 0), (4, 1), (3, 2)):
        for i in range(count):
            radius = LOG * s.random.uniform(0.92, 1.0)
            y = (i - (count - 1) / 2) * 1.09
            x, long = s.random.uniform(-0.12, 0.12), s.random.uniform(7.7, 8.5)
            trunk(s, x, y, LOG + 0.008 + level * 0.925, radius, long, s.random.uniform(0, 6))
    for x in (-2.7, 2.7):
        for way in (-1, 1):
            beam(s, (x, way * 2.84, 0.004), (x, way * 2.90, 1.5), 0.16, 0.16, works.OXIDE, (1, 0, 0), 0.01)
            beam(s, (x, way * 2.84, 0.05), (x, way * 2.98, 0.05), 0.34, 0.08, works.OXIDE, soft=0.01)
        s.box((x - 0.09, x + 0.09), (-2.76, 2.76), (0.0, 0.05), looks.OLD_WOOD, 0, 0.01)
    # Bark that fell off lies on the ground.
    for _ in range(14):
        x, way = s.random.uniform(-3.6, 3.6), s.random.choice((-1, 1))
        with s.at(moved(x, way * s.random.uniform(2.85, 3.0), 0.0, turn=s.random.uniform(-0.5, 0.5))):
            s.box((-0.12, 0.12), (-0.03, 0.03), (0.0, 0.02), BARK, s.random.uniform(-10, 8), 0.004)


def pallet(s, high=0.125):
    for y in (-0.5, 0.0, 0.5):
        for x in (-0.53, 0.0, 0.53):
            s.box((x - 0.07, x + 0.07), (y - 0.05, y + 0.05), (0.018, 0.085), looks.PALE_WOOD, -9, 0.004)
        s.box((-0.6, 0.6), (y - 0.05, y + 0.05), (0.0, 0.018), looks.PALE_WOOD, -5, 0.003)
        s.box((-0.6, 0.6), (y - 0.05, y + 0.05), (0.085, 0.103), looks.PALE_WOOD, -5, 0.003)
    for i in range(6):
        x = -0.6 + 0.206 * i
        s.box((x, x + 0.17), (-0.55, 0.55), (0.103, high), looks.PALE_WOOD, s.random.uniform(-9, 7), 0.004)


def wooden_crate(s, x, y, z, wide, deep, high, turn, mark=None):
    """A crate of boards with a frame on each side."""
    with s.at(moved(x, y, z, turn=turn)):
        a, b = wide / 2, deep / 2
        s.box((-a + 0.03, a - 0.03), (-b + 0.03, b - 0.03), (0.02, high - 0.03), looks.DARK, 0, 0)
        rows = max(3, round(high / 0.17))
        for place, half in (
            (moved(y=-b), a), (moved(y=b, turn=math.pi), a),
            (moved(x=a, turn=math.pi / 2), b), (moved(x=-a, turn=-math.pi / 2), b),
        ):  # fmt: skip
            with s.at(place):
                for i in range(rows):
                    low, up = high * i / rows + 0.005, high * (i + 1) / rows - 0.005
                    s.box((-half, half), (0.002, 0.026), (low, up), looks.PALE_WOOD, s.random.uniform(-10, 7), 0.003)
                for e in (-half + 0.045, half - 0.045):
                    s.box((e - 0.045, e + 0.045), (-0.022, 0.004), (0.0, high), looks.PALE_WOOD, -8, 0.004)
                beam(
                    s, (-half + 0.09, -0.008, 0.05), (half - 0.09, -0.008, high - 0.05), 0.022, 0.08,
                    looks.PALE_WOOD, soft=0.003, tone=-4,
                )  # fmt: skip
        for i in range(5):
            c = -a + wide * i / 5
            s.box(
                (c + 0.004, c + wide / 5 - 0.004),
                (-b, b),
                (high - 0.02, high + 0.006),
                looks.PALE_WOOD,
                4 - 3 * i % 7,
                0.003,
            )
        if mark:
            with s.at(moved(y=-b)):
                signs.words(s, mark, 0.0, high * 0.78, 0.13, (looks.DARK[0], "coat"), 0.0, 0.003, wide * 0.7)


def cable_drum(s):
    """A drum of cable that lies on its rim."""
    with s.at(moved(2.15, -0.55, 0.80, turn=0.42)), s.at(moved(tilt=math.pi / 2)):
        for low in (-0.45, 0.37):
            s.turned(
                [(0.785, low), (0.80, low + 0.012), (0.80, low + 0.068), (0.785, low + 0.08)], looks.PALE_WOOD, 0, 28
            )
            face = low - 0.012 if low < 0 else low + 0.08
            for i in range(9):
                c = -0.72 + 0.16 * i
                half = math.sqrt(max(0.0, 0.76**2 - max(abs(c), abs(c + 0.15)) ** 2))
                if half > 0.1:
                    s.box(
                        (c, c + 0.15), (-half, half), (face, face + 0.012), looks.PALE_WOOD, s.random.uniform(-9, 7), 0
                    )
            for i in range(6):
                a = math.pi * i / 3
                p = (0.40 * math.cos(a), 0.40 * math.sin(a))
                s.tube([(*p, face - 0.012), (*p, face + 0.024)], 0.022, looks.RUSTY, 0, 6)
            s.tube([(0, 0, face - 0.02), (0, 0, face + 0.03)], 0.09, looks.RUSTY, 0, 10)
        for i in range(11):
            c = -0.37 + 0.0672 * i
            s.turned(
                [(0.50, c), (0.565, c + 0.012), (0.565, c + 0.055), (0.50, c + 0.067)], looks.RUBBER, 6 * (i % 2), 24
            )


def coil(s, x, y, rows=3, radius=0.46):
    """Thick rope, laid ring over ring, with its end on the ground."""
    line = []
    for i in range(rows * 20 + 1):
        a = 2 * math.pi * i / 20
        r = radius - 0.02 * math.sin(3 * a) - 0.012 * (i // 20)
        line.append((x + r * math.cos(a), y + r * math.sin(a), 0.05 + 0.085 * i / 20))
    s.tube(line, 0.05, ROPE, 0, 7)
    inner = [(x + 0.28 * math.cos(0.4 * i), y + 0.28 * math.sin(0.4 * i), 0.05 + 0.004 * i) for i in range(17)]
    s.tube(inner, 0.05, ROPE, -6, 7)


def goods(s):
    with s.at(moved(-0.09, 0.02)):
        with s.at(moved(-2.1, -0.9, turn=0.14)):
            pallet(s)
            for level in range(5):
                for i in range(2):
                    for j in range(2):
                        e = 0.29
                        lying(
                            s, -e + 2 * e * i, -e + 2 * e * j, 0.125 + 0.205 * level,
                            (math.pi / 2 if level % 2 else 0) + s.random.uniform(-0.05, 0.05), 0.60, 0.55, 0.22,
                        )  # fmt: skip
        with s.at(moved(-0.45, -1.0, turn=-0.07)):
            pallet(s)
            for x, y, look in (
                (-0.29, -0.26, works.BRIGHT_BLUE), (0.31, -0.26, works.BRIGHT_BLUE),
                (-0.29, 0.28, works.RED), (0.31, 0.28, works.BRIGHT_BLUE),
            ):  # fmt: skip
                works.drum(s, x, y, 0.125, look)
        works.drum(s, 0.52, -0.02, 0.0, works.YELLOW)
        works.drum(s, 1.02, 0.62, 0.0, works.OXIDE)
        wooden_crate(s, -1.9, 0.75, 0.0, 1.25, 1.05, 1.0, 0.05, "FRAGILE")
        wooden_crate(s, -1.75, 0.72, 1.006, 0.95, 0.80, 0.72, 0.10)
        wooden_crate(s, -0.45, 0.85, 0.0, 1.0, 1.0, 0.85, -0.09, "ASHIA")
        cable_drum(s)
        coil(s, 1.75, 1.0)
