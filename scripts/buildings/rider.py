"""The monument of the riders: a bike that climbs a road like a wave, with a mountain of luggage."""

import math

from mathutils import Vector

from . import looks
from .poles import limb
from .solid import moved
from .statues import BLACK, BLUE, BROWN, CHROME, FACE, GOLD, GREEN, ORANGE, RED, WHITE, ground, ring

FLAT = moved(tilt=math.pi / 2)
WHEEL, AXLE = 0.632, 1.32


def height(x):
    """How high the road is."""
    return 0.62 + 2.75 * max(0.0, (3.15 - x) / 6.5) ** 1.9


def road(s):
    points = [Vector((3.15 - 6.5 * i / 32, 0, height(3.15 - 6.5 * i / 32))) for i in range(33)]
    ups = []
    for i in range(33):
        way = (points[min(i + 1, 32)] - points[max(i - 1, 0)]).normalized()
        ups.append(Vector((-way.z, 0, way.x)) * (1 if way.x > 0 else -1))
    outline = (
        (-1.05, -0.07),
        (-1.02, -0.02),
        (-0.96, 0.0),
        (0.96, 0.0),
        (1.02, -0.02),
        (1.05, -0.07),
        (1.0, -0.33),
        (-1.0, -0.33),
    )
    s.loft([[p + Vector((0, y, 0)) + u * w for y, w in outline] for p, u in zip(points, ups)], BLACK)
    for i in range(2, 30, 6):
        rings = [
            [
                points[k] + ups[k] * w + Vector((0, y, 0))
                for y, w in ((-0.07, -0.01), (0.07, -0.01), (0.07, 0.014), (-0.07, 0.014))
            ]
            for k in (i, i + 1, i + 2)
        ]
        s.loft(rings, GOLD)
    for i, r in ((18, 0.30), (24, 0.34), (30, 0.38)):
        p = points[i]
        limb(
            s,
            [(p.x + 0.5, 0, 0.5), (p.x + 0.1, 0, p.z * 0.55 + 0.2), (p.x, 0, p.z - 0.42)],
            [r * 1.25, r * 0.85, r * 0.8],
            GREEN,
            0,
            22,
            5,
        )


def place_of_bike():
    """Where the middle between the wheels stands, so that both touch the road."""

    def hub(x):
        slope = (height(x + 0.01) - height(x - 0.01)) / 0.02
        return Vector((x, 0, height(x))) + Vector((-slope, 0, 1)).normalized() * (WHEEL + 0.005)

    back, x = hub(1.05), 0.9
    while (hub(x) - back).length < 2 * AXLE:
        x -= 0.002
    front = hub(x)
    way = back - front
    return moved(*((back + front) / 2), roll=math.atan2(-way.z, way.x)) @ moved(z=-0.62)


def wheel(s, x):
    at = moved(x, 0, 0.62) @ FLAT
    ring(s, at, 0.50, 0.128, BLACK, 48, 12)
    for i in range(36):
        with s.at(moved(x, 0, 0.62) @ moved(roll=2 * math.pi * i / 36)):
            s.box((-0.022, 0.022), (-0.075, 0.075), (0.60, 0.636), BLACK, 6, 0.006)
    ring(s, at, 0.375, 0.034, CHROME, 40, 8)
    with s.at(at):
        s.turned([(0.05, -0.18), (0.10, -0.16), (0.13, -0.13), (0.13, 0.13), (0.10, 0.16), (0.05, 0.18)], CHROME, 0, 20)
        for i in range(16):
            q = 2 * math.pi * i / 16
            r = q + (0.5 if i % 2 else -0.5)
            s.tube(
                [
                    (0.11 * math.cos(r), 0.11 * math.sin(r), 0.08 * (-1) ** (i // 2)),
                    (0.36 * math.cos(q), 0.36 * math.sin(q), 0.0),
                ],
                0.013,
                CHROME,
                0,
                5,
            )
    rows = []
    for i in range(17):
        a = math.radians(18 + 146 * i / 16)
        section = (
            (-0.18, 0.67),
            (-0.15, 0.715),
            (-0.08, 0.745),
            (0.08, 0.745),
            (0.15, 0.715),
            (0.18, 0.67),
            (0.14, 0.685),
            (0.07, 0.72),
            (-0.07, 0.72),
            (-0.14, 0.685),
        )
        rows.append([(x + r * math.cos(a), y, 0.62 + r * math.sin(a)) for y, r in section])
    s.loft(rows, RED)


def bike(s):
    for x in (-AXLE, AXLE):
        wheel(s, x)
    for y in (-0.20, 0.20):
        limb(s, [(-1.32, y, 0.62), (-1.17, y, 1.02), (-0.92, y, 1.74)], [0.062, 0.068, 0.055], CHROME, 0, 14, 3)
        limb(s, [(1.32, y, 0.62), (0.55, y, 0.62)], [0.055, 0.055], BLACK, 0, 10, 1)
        limb(s, [(1.25, y, 0.72), (1.02, y, 1.32)], [0.045, 0.045], CHROME, 0, 10, 1)
        for i in range(8):
            p = Vector((1.25, y, 0.72)).lerp(Vector((1.02, y, 1.32)), 0.12 + 0.1 * i)
            ring(s, moved(*p, roll=-0.366), 0.062, 0.017, RED, 14, 5)
    limb(s, [(-0.92, 0, 1.55), (-0.68, 0, 0.92), (-0.4, 0, 0.55), (0.55, 0, 0.55)], [0.075] * 4, BLACK, 0, 12)
    limb(s, [(-0.9, 0, 1.5), (0.2, 0, 1.28), (1.45, 0, 1.38)], [0.08, 0.085, 0.065], BLACK, 0, 12)
    with s.at(moved(-0.05, 0, 0.74) @ FLAT):
        s.turned(
            [(0.18, -0.30), (0.26, -0.28), (0.32, -0.22), (0.32, 0.22), (0.26, 0.28), (0.18, 0.30)], CHROME, -6, 24
        )
    for i in range(6):
        with s.at(moved(-0.16 - 0.025 * i, 0, 0.93 + 0.055 * i, roll=-0.4)):
            s.box((-0.23, 0.23), (-0.23, 0.23), (-0.014, 0.014), CHROME, -10, 0.008)
    limb(s, [(-0.12, 0, 0.85), (-0.31, 0, 1.26)], [0.16, 0.15], CHROME, -16, 16, 1)
    limb(
        s,
        [(-0.35, -0.16, 1.10), (-0.52, -0.26, 0.85), (-0.30, -0.30, 0.50), (0.35, -0.30, 0.42), (0.9, -0.30, 0.46)],
        [0.05, 0.052, 0.055, 0.06, 0.085],
        CHROME,
        0,
        12,
    )
    limb(s, [(0.85, -0.30, 0.46), (1.70, -0.30, 0.56)], [0.10, 0.105], CHROME, 5, 16, 1)
    limb(
        s,
        [(-0.80, 0, 1.52), (-0.58, 0, 1.62), (-0.30, 0, 1.60), (0.02, 0, 1.50)],
        [0.20, 0.285, 0.27, 0.17],
        RED,
        0,
        22,
    )
    for way in (-1, 1):
        limb(
            s,
            [(-0.70, way * 0.22, 1.58), (-0.40, way * 0.285, 1.61), (-0.12, way * 0.225, 1.54)],
            [0.02, 0.05, 0.02],
            GOLD,
            0,
            10,
        )
    limb(s, [(0.10, 0, 1.51), (0.45, 0, 1.53), (0.9, 0, 1.51), (1.55, 0, 1.57)], [0.16, 0.19, 0.20, 0.15], BROWN, 0, 20)
    limb(s, [(-1.00, 0, 1.52), (-1.14, 0, 1.53), (-1.24, 0, 1.54)], [0.13, 0.21, 0.235], RED, 0, 22, 3, False)
    with s.at(moved(-1.22, 0, 1.54, roll=-math.pi / 2)):
        s.turned([(0.24, 0.0), (0.25, 0.02), (0.24, 0.05), (0.21, 0.06)], CHROME, 0, 28)
        s.turned([(0.21, 0.05), (0.17, 0.085), (0.10, 0.105), (0.01, 0.11)], GOLD, 6, 28)
    limb(
        s,
        [
            (-0.66, -0.66, 1.92),
            (-0.80, -0.40, 1.92),
            (-0.88, -0.16, 1.80),
            (-0.88, 0.16, 1.80),
            (-0.80, 0.40, 1.92),
            (-0.66, 0.66, 1.92),
        ],
        [0.038] * 6,
        CHROME,
        0,
        10,
        4,
    )
    for way in (-1, 1):
        limb(s, [(-0.80, way * 0.42, 1.93), (-0.92, way * 0.55, 2.16)], [0.014, 0.014], CHROME, 0, 7, 1)
        with s.at(moved(-0.93, way * 0.57, 2.24, roll=-math.pi / 2)):
            s.turned([(0.02, -0.03), (0.10, -0.02), (0.115, 0.01), (0.10, 0.02), (0.01, 0.02)], CHROME, 0, 18)
        with s.at(moved(-1.12, way * 0.27, 1.42, roll=-math.pi / 2)):
            s.turned([(0.03, -0.12), (0.06, -0.04), (0.065, 0.03), (0.04, 0.06), (0.01, 0.065)], ORANGE, 0, 14)


def man(s):
    limb(
        s,
        [(0.24, 0, 1.78), (0.20, 0, 2.05), (0.08, 0, 2.38), (0.0, 0, 2.62), (-0.02, 0, 2.78)],
        [0.27, 0.285, 0.31, 0.29, 0.17],
        GOLD,
        0,
        24,
    )
    limb(s, [(-0.02, 0, 2.80), (-0.07, 0, 3.0)], [0.115, 0.11], FACE, 0, 16, 2)
    limb(
        s,
        [(-0.13, 0, 2.99), (-0.12, 0, 3.10), (-0.10, 0, 3.24), (-0.08, 0, 3.34)],
        [0.15, 0.20, 0.225, 0.19],
        FACE,
        0,
        22,
    )
    limb(s, [(-0.31, 0, 3.17), (-0.355, 0, 3.10)], [0.03, 0.045], FACE, 0, 10, 2)
    limb(s, [(-0.325, -0.06, 3.02), (-0.335, 0.06, 3.02)], [0.022, 0.022], BROWN, -10, 8, 1)
    for way in (-1, 1):
        limb(s, [(-0.300, way * 0.085, 3.185), (-0.312, way * 0.085, 3.185)], [0.030, 0.026], WHITE, 0, 10, 1)
        limb(s, [(-0.326, way * 0.085, 3.185), (-0.332, way * 0.085, 3.185)], [0.014, 0.012], BLACK, 0, 8, 1)
        limb(s, [(-0.08, way * 0.215, 3.19), (-0.07, way * 0.225, 3.12)], [0.035, 0.028], FACE, -5, 8, 1)
    limb(s, [(-0.09, 0, 3.27), (-0.07, 0, 3.36), (-0.06, 0, 3.43)], [0.245, 0.215, 0.10], BLUE, 0, 24)
    s.loft(
        [
            [
                (-0.28 - 0.24 * t, 0.17 * (1 - 0.35 * t * t) * math.cos(q), 3.285 - 0.05 * t + 0.012 * math.sin(q))
                for q in (2 * math.pi * k / 12 for k in range(12))
            ]
            for t in (0.0, 0.5, 0.85, 1.0)
        ],
        BLUE,
        -6,
    )
    for way in (-1, 1):
        limb(
            s,
            [(0.24, way * 0.17, 1.80), (-0.05, way * 0.34, 1.80), (-0.36, way * 0.42, 1.71)],
            [0.19, 0.175, 0.145],
            BLUE,
            0,
            18,
        )
        limb(
            s,
            [(-0.36, way * 0.42, 1.70), (-0.22, way * 0.42, 1.38), (0.0, way * 0.40, 0.98)],
            [0.145, 0.135, 0.115],
            BLUE,
            -5,
            16,
        )
        limb(
            s,
            [(0.12, way * 0.41, 0.80), (-0.05, way * 0.42, 0.80), (-0.26, way * 0.43, 0.77)],
            [0.085, 0.10, 0.075],
            BROWN,
            0,
            14,
        )
        limb(s, [(0.02, way * 0.41, 0.98), (0.03, way * 0.41, 0.84)], [0.085, 0.085], BROWN, 0, 12, 1)
        limb(
            s,
            [(0.02, way * 0.25, 2.60), (-0.02, way * 0.40, 2.50), (-0.16, way * 0.56, 2.24)],
            [0.13, 0.145, 0.125],
            GOLD,
            0,
            16,
        )
        limb(
            s,
            [(-0.14, way * 0.55, 2.26), (-0.34, way * 0.58, 2.10), (-0.64, way * 0.57, 2.00)],
            [0.085, 0.085, 0.062],
            FACE,
            0,
            14,
        )
        limb(s, [(-0.62, way * 0.57, 2.00), (-0.72, way * 0.57, 1.96)], [0.075, 0.085], FACE, 0, 14, 2)
        for k in range(4):
            y = way * (0.50 + 0.045 * k)
            limb(s, [(-0.76, y, 1.99), (-0.79, y, 1.92), (-0.73, y, 1.87)], [0.026, 0.026, 0.022], FACE, 0, 8, 2)


def case(s, place, size, look):
    """A suitcase with round corners, a seam, two straps with buckles, metal corners and a handle."""
    x, y, z = (e / 2 for e in size)
    with s.at(place):
        s.box((-x, x), (-y, y), (-z, z), look, 0, 0.12, 5)
        s.box((-x - 0.008, x + 0.008), (-y - 0.008, y + 0.008), (0.05, 0.085), CHROME, 0, 0.03, 2)
        for q in (-0.28, 0.28):
            e = q * 2 * x
            s.box((e - 0.05, e + 0.05), (-y - 0.022, y + 0.022), (-z - 0.016, z + 0.016), BROWN, 0, 0.045, 3)
            s.box((e - 0.07, e + 0.07), (-y - 0.036, -y - 0.01), (-0.12, 0.02), CHROME, 0, 0.012)
        limb(
            s,
            [(-0.17, -y - 0.01, 0.12), (-0.14, -y - 0.09, 0.15), (0.14, -y - 0.09, 0.15), (0.17, -y - 0.01, 0.12)],
            [0.024] * 4,
            BLACK,
            0,
            9,
            3,
        )


def luggage(s):
    z = 1.72
    for x, y, high, look, out, turn in (
        (1.25, 1.45, 0.62, RED, 0.0, 0.03),
        (1.15, 1.25, 0.55, BLUE, 0.05, -0.12),
        (1.20, 1.05, 0.60, ORANGE, -0.04, 0.14),
        (0.95, 1.00, 0.50, GREEN, 0.05, -0.20),
        (0.80, 0.82, 0.46, WHITE, -0.02, 0.25),
    ):
        case(s, moved(1.18 + out, 0, z + high / 2, turn=turn), (x, y, high), look)
        z += high
    with s.at(moved(1.18, 0, z)):
        s.turned(
            [(0.34, 0.0), (0.50, 0.03), (0.56, 0.10), (0.55, 0.18), (0.48, 0.27), (0.30, 0.36), (0.02, 0.39)],
            GOLD,
            0,
            28,
        )
        s.turned([(0.05, 0.35), (0.14, 0.38), (0.19, 0.46), (0.18, 0.53), (0.12, 0.59), (0.01, 0.61)], RED, 0, 20)
        ring(s, moved(z=0.10), 0.56, 0.022, BROWN, 32, 6)
    # Ropes over everything, down to the frame.
    for y in (-0.62, 0.62):
        s.tube(
            [
                (0.72, y * 0.5, 1.52),
                (0.50, y, 1.80),
                (0.52, y, 2.3),
                (0.55, y * 0.85, 2.9),
                (0.68, y * 0.65, 3.95),
                (0.85, y * 0.45, 4.42),
                (1.18, y * 0.35, z + 0.02),
            ],
            0.018,
            SKIN_ROPE,
            0,
            6,
        )
        s.tube(
            [
                (1.62, y * 0.5, 1.52),
                (1.86, y, 1.80),
                (1.87, y, 2.3),
                (1.80, y * 0.85, 2.9),
                (1.70, y * 0.65, 3.95),
                (1.52, y * 0.45, 4.42),
                (1.18, y * 0.35, z + 0.02),
            ],
            0.018,
            SKIN_ROPE,
            0,
            6,
        )


SKIN_ROPE = (looks.PALE_CLOTH[0], "plaster")


def build(s):
    ground(s, 4.39, 3.7, 0.55, GREEN)
    road(s)
    with s.at(place_of_bike()):
        bike(s)
        man(s)
        luggage(s)
