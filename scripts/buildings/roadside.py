"""What stands on a road: a warning sign, a cone, a wall of concrete, a barrier, a drum, a stone."""

import math

from . import looks
from .hearth import HEARTHSTONE
from .lines import ring
from .painter import BLACK_PAINT, EARTH, GALVANISED, RED_COAT, WHITE_COAT, bolt, nail
from .site import heap, on_the_ground, stone
from .solid import mixed, moved

WHITEWASH = (mixed(wall_cream=0.90, laterite_dust=0.10), "coat")
RED_WASH = (mixed(bike_red=0.80, laterite_wet=0.20), "coat")
ORANGE_RUBBER = (mixed(bike_red=0.84, ripe_plantain=0.16), "plain")
BAND = (mixed(wall_cream=0.88, sheet_metal=0.12), "plain")
CONCRETE = (mixed(asphalt=0.34, wall_cream=0.50, laterite_dust=0.16), "concrete")


@on_the_ground
def road_sign(s):
    s.tube([(0, 0.028, -0.05), (0, 0.028, 2.80)], 0.030, GALVANISED, 0, 18)
    s.tube([(0, 0.028, 2.80), (0, 0.028, 2.812)], 0.032, looks.RUBBER, 0, 18)
    heap(
        s,
        0,
        0.028,
        0.17,
        0.165,
        0.05,
        CONCRETE,
        seed=2.2,
        rough=0.003,
        sides=26,
        rows=7,
    )

    def triangle(half, round_, middle=2.37):
        """Its corners are round: `half` runs from the middle to a corner."""
        found = []
        for k in range(3):
            a = math.tau * k / 3 + math.pi / 2
            x, z = (half - 2 * round_) * math.cos(a), (half - 2 * round_) * math.sin(a)
            found += [
                (x + round_ * math.cos(a + t), middle + z + round_ * math.sin(a + t))
                for t in (-1.05, -0.7, -0.35, 0, 0.35, 0.7, 1.05)
            ]
        return found

    s.plate(triangle(0.535, 0.045), (-0.010, -0.006), GALVANISED)
    s.plate(triangle(0.530, 0.043), (-0.0115, -0.008), RED_COAT)
    s.plate(triangle(0.365, 0.020), (-0.0128, -0.009), WHITE_COAT)
    edge = triangle(0.537, 0.046)
    s.loft(
        [
            [
                (x * k, y, 2.37 + (z - 2.37) * k)
                for k, y in (
                    (1.0, -0.016),
                    (1.0, 0.006),
                    (0.975, 0.006),
                    (0.975, -0.016),
                )
            ]
            for x, z in [*edge, edge[0]]
        ],
        GALVANISED,
        -4,
    )
    bend = [
        (-0.035, 2.235),
        (-0.035, 2.30),
        (-0.030, 2.335),
        (0.0, 2.365),
        (0.028, 2.395),
        (0.035, 2.43),
        (0.035, 2.475),
    ]
    left = [(x - 0.021, z + 0.006) for x, z in bend]
    right = [(x + 0.021, z - 0.006) for x, z in bend]
    s.plate(
        [*left, (0.0, 2.485), (0.035, 2.545), (0.070, 2.473), *right[::-1]],
        (-0.0142, -0.010),
        BLACK_PAINT,
    )
    for z in (2.24, 2.50):
        s.box(
            (-0.10, 0.10),
            (-0.007, -0.002),
            (z - 0.018, z + 0.018),
            GALVANISED,
            0,
            0.002,
        )
        with s.at(moved(0, 0.028, 0)):
            ring(s, z - 0.017, 0.030, 0.034, GALVANISED, 0.004)
        for x in (-0.045, 0.045):
            s.box(
                (x - 0.012, x + 0.012),
                (-0.003, 0.030),
                (z - 0.012, z + 0.012),
                GALVANISED,
                -6,
                0.002,
            )


def cone_width(z):
    return 0.142 - 0.110 * (z - 0.04) / 0.67


@on_the_ground
def traffic_cone(s):
    flat, cut = 0.205, 0.045
    base = [
        (-flat + cut, -flat),
        (flat - cut, -flat),
        (flat, -flat + cut),
        (flat, flat - cut),
        (flat - cut, flat),
        (-flat + cut, flat),
        (-flat, flat - cut),
        (-flat, -flat + cut),
    ]
    s.loft(
        [[(x * k, y * k, z) for x, y in base] for k, z in ((0.985, 0.0), (1.0, 0.006), (1.0, 0.024), (0.975, 0.032))],
        looks.RUBBER,
    )
    profile = [(0.172, 0.030), (0.168, 0.040), (0.150, 0.048)]
    profile += [(cone_width(z), z) for z in (0.075, 0.16, 0.25, 0.34, 0.43, 0.52, 0.61, 0.69)]
    profile += [(0.032, 0.705), (0.026, 0.712), (0.018, 0.712), (0.016, 0.690)]
    s.turned(profile, ORANGE_RUBBER, 0, 40)
    for low, high in ((0.245, 0.375), (0.475, 0.565)):
        s.turned(
            [
                (cone_width(low), low - 0.001),
                (cone_width(low) + 0.0025, low),
                (cone_width((low + high) / 2) + 0.0025, (low + high) / 2),
                (cone_width(high) + 0.0025, high),
                (cone_width(high), high + 0.001),
            ],
            BAND,
            0,
            40,
        )
    for z in (0.10, 0.655):
        s.turned(
            [
                (cone_width(z) - 0.001, z),
                (cone_width(z) + 0.003, z + 0.005),
                (cone_width(z) - 0.002, z + 0.010),
            ],
            ORANGE_RUBBER,
            -6,
            40,
        )


@on_the_ground
def road_divider(s):
    half = [
        (0.285, 0.0),
        (0.295, 0.012),
        (0.295, 0.070),
        (0.285, 0.082),
        (0.165, 0.320),
        (0.155, 0.345),
        (0.098, 0.780),
        (0.080, 0.800),
    ]
    outline = half + [(-y, z) for y, z in half[::-1]]
    q, rings = s.random, []
    for x, less in (
        (-1.245, 0.985),
        (-1.232, 1.0),
        (-0.8, 1),
        (-0.4, 1),
        (0, 1),
        (0.4, 1),
        (0.8, 1),
        (1.232, 1.0),
        (1.245, 0.985),
    ):
        rings.append([(x, y * less + q.uniform(-0.0015, 0.0015), 0.4 + (z - 0.4) * less) for y, z in outline])
    s.loft(rings, CONCRETE)
    # Water runs out through two mouths in its foot, and two loops of iron lift it.
    for x in (-0.68, 0.68):
        for way in (-1, 1):
            s.box(
                (x - 0.13, x + 0.13),
                tuple(sorted((way * 0.24, way * 0.2965))),
                (0.0, 0.055),
                looks.DARK,
                0,
                0.004,
            )
        loop = [
            (x - 0.055, 0, 0.785),
            (x - 0.050, 0, 0.840),
            (x, 0, 0.862),
            (x + 0.050, 0, 0.840),
            (x + 0.055, 0, 0.785),
        ]
        s.tube(loop, 0.009, looks.RUSTY, 0, 8)

    # Red and white fields, painted by hand on both sides.
    def field(y0, x0, x1, way, look):
        low, high = (0.158, 0.40), (0.1125, 0.70)
        slope = [(way * (y + 0.0025 + y0), z) for y, z in (low, high)]
        inner = [(way * (y - 0.02), z) for y, z in (high, low)]
        lean = 0.05
        rings = [[(x + (lean if z > 0.5 else 0), y, z) for y, z in slope + inner] for x in (x0, x1)]
        s.loft(rings, look)

    for way in (-1, 1):
        for i in range(8):
            a = -1.16 + 0.285 * i + q.uniform(-0.006, 0.006)
            field(0, a, a + 0.272, way, looks.WHITE_PAINT if i % 2 else looks.RED_PAINT)
    for x, y, z, r in (
        (-1.235, -0.09, 0.785, 0.024),
        (1.235, 0.088, 0.78, 0.028),
        (1.235, -0.285, 0.06, 0.03),
        (-0.31, -0.082, 0.797, 0.018),
    ):
        stone(s, x, y, z, r, HEARTHSTONE, 0.7)


@on_the_ground
def barrier(s):
    for x in (-0.74, 0.74):
        for way in (-1, 1):
            with s.at(moved(x, way * 0.262, 0, tilt=way * 0.232)):
                s.box(
                    (-0.032, 0.032),
                    (-0.020, 0.020),
                    (-0.05, 1.035),
                    looks.WOOD,
                    7 * way,
                    0.005,
                )
        s.box(
            (x - 0.050, x - 0.030),
            (-0.185, 0.185),
            (0.29, 0.345),
            looks.WOOD,
            -9,
            0.004,
        )
        with s.at(moved(x, 0, 0.965, turn=math.pi / 2)):
            s.tube([(-0.055, 0, 0), (0.055, 0, 0)], 0.008, looks.IRON, 0, 8)
        for y in (-0.170, 0.170):
            with s.at(moved(x - 0.050, y, 0.318, turn=-math.pi / 2)):
                nail(s, 0, 0, 0)
    for low, lean in ((0.80, 0.0), (0.475, 0.014)):
        front = -0.262 + (low + 0.095) * math.tan(0.232) - 0.022
        with s.at(moved(0, front, low + 0.095, tilt=-0.232, roll=lean)):
            s.box(
                (-0.985, 0.985),
                (-0.024, -0.002),
                (-0.093, 0.093),
                WHITE_COAT,
                0,
                0.004,
            )
            for i in range(6):
                a = -0.94 + 0.325 * i
                stripe = [
                    (a, -0.091),
                    (a + 0.165, -0.091),
                    (a + 0.265, 0.091),
                    (a + 0.10, 0.091),
                ]
                s.plate(
                    [(min(0.983, x), z) for x, z in stripe],
                    (-0.0255, -0.020),
                    RED_COAT,
                )
            for x in (-0.74, 0.74):
                for z in (-0.045, 0.045):
                    bolt(s, x, -0.0245, z, 0.008)
            for x in (-0.93, 0.93):
                with s.at(moved(x, -0.025, 0.0, tilt=math.pi / 2)):
                    s.turned(
                        [(0.036, -0.001), (0.036, 0.008), (0.030, 0.010)],
                        looks.IRON,
                        0,
                        18,
                    )
                    s.turned(
                        [(0.029, 0.008), (0.026, 0.013), (0.010, 0.016)],
                        looks.RED,
                        14,
                        18,
                    )


@on_the_ground
def drum(s):
    r, high, sides, wall = 0.283, 0.885, 48, []
    for low, top in ((0.0, 0.29), (0.29, 0.585), (0.585, high)):
        wall += [(r, low + (top - low) * t) for t in (0.10, 0.28, 0.50, 0.72, 0.90)]
        if top < high:
            wall += [
                (r + 0.006, top - 0.016),
                (r + 0.012, top - 0.007),
                (r + 0.012, top + 0.007),
                (r + 0.006, top + 0.016),
            ]
    foot_ = [
        (r - 0.020, 0.012),
        (r - 0.012, 0.0),
        (r + 0.008, 0.0),
        (r + 0.009, 0.013),
        (r, 0.018),
    ]
    rim = [
        (r, high - 0.018),
        (r + 0.009, high - 0.013),
        (r + 0.009, high),
        (r - 0.006, high + 0.002),
        (r - 0.010, high - 0.020),
    ]
    lid = [(r - 0.030, high - 0.024), (r * 0.5, high - 0.021), (0.01, high - 0.020)]
    dents = (
        (-1.3, 0.44, 0.024, 0.34, 0.085),
        (0.5, 0.17, 0.020, 0.30, 0.070),
        (2.6, 0.70, 0.026, 0.36, 0.080),
        (-0.4, 0.74, 0.012, 0.22, 0.06),
    )
    rings = []
    for own, z in foot_ + wall + rim + lid:
        ring_ = []
        for j in range(sides):
            a = math.tau * j / sides
            deep = 0.0
            if own > r - 0.001:
                for turn, up, depth, wide, tall in dents:
                    off = math.remainder(a - turn, math.tau)
                    deep += depth * math.exp(-((off / wide) ** 2) - ((z - up) / tall) ** 2)
            ring_.append(((own - deep) * math.cos(a), (own - deep) * math.sin(a), z))
        rings.append(ring_)
    s.loft(rings, looks.BLUE_PAINT)
    for x, y, wide in ((0.165, -0.10, 0.034), (-0.19, 0.06, 0.020)):
        with s.at(moved(x, y, high - 0.023)):
            s.turned(
                [
                    (wide + 0.010, 0.0),
                    (wide + 0.008, 0.008),
                    (wide, 0.010),
                    (wide, 0.018),
                    (wide * 0.7, 0.020),
                ],
                looks.IRON,
                0,
                12,
            )
            s.box(
                (-wide * 0.6, wide * 0.6),
                (-0.004, 0.004),
                (0.017, 0.026),
                looks.IRON,
                6,
                0.002,
            )


def corners(half, cut, z, deep=None):
    """A square with cut corners at the height z."""
    a, b, d = half, half - cut, deep or half
    e = d - cut
    points = ((-b, -d), (b, -d), (a, -e), (a, e), (b, d), (-b, d), (-a, e), (-a, -e))
    return [(x, y, z) for x, y in points]


@on_the_ground
def milestone(s):
    s.loft([corners(0.215, 0.022, z) for z in (-0.05, 0.12, 0.25, 0.345)], WHITEWASH)
    top = (
        (0.216, 0.346),
        (0.216, 0.445),
        (0.207, 0.485),
        (0.178, 0.535),
        (0.135, 0.567),
        (0.08, 0.580),
    )
    s.loft([corners(half, min(0.022, half * 0.2), z) for half, z in top], RED_WASH)
    q = s.random
    heap(s, 0, 0, 0.345, 0.335, 0.13, EARTH, seed=4.2, rough=0.007, sides=44, rows=12)
    for _ in range(9):
        a = q.uniform(0, math.tau)
        r = q.uniform(0.25, 0.31)
        with s.at(moved(r * math.cos(a), r * math.sin(a), 0.035, turn=a)):
            s.turned(
                [(0.008, -0.02), (0.018, 0.0), (0.014, 0.012), (0.004, 0.016)],
                looks.PALE_STONE,
                q.uniform(-16, 8),
                6,
                1.3,
            )
