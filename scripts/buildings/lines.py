"""Tall things and lines: the power pole, the billboard and the washing.

Wires hang from the insulators of the pole: their places are those of the game.
"""

import math
from itertools import pairwise

from mathutils import Vector

from . import looks
from .cooking import ALUMINIUM
from .painter import BLACK_PAINT, BLUE_COAT, GALVANISED, RED_COAT, WHITE_COAT, YELLOW_COAT, bolt, foot, nail
from .poles import pole
from .signs import words
from .site import heap, on_the_ground
from .solid import mixed, moved

TARRED = (mixed(laterite_wet=0.44, asphalt=0.34, charcoal=0.22), "wood")
CERAMIC = (mixed(wall_cream=0.62, sheet_metal=0.38), "glass")
CONCRETE = (mixed(asphalt=0.34, wall_cream=0.50, laterite_dust=0.16), "concrete")
DENIM = (mixed(cloth_blue=0.62, charcoal=0.26, sheet_metal=0.12), "canvas")
WHITE_COTTON = (mixed(wall_cream=0.90, sheet_metal=0.10), "canvas")
RED_COTTON = (mixed(bike_red=0.82, charcoal=0.18), "canvas")
YELLOW_COTTON = (mixed(ripe_plantain=0.80, wall_cream=0.20), "canvas")
PEGS = (looks.PALE_WOOD, looks.RED, looks.BLUE)


def ring(s, z, r, high, look, thick=0.006, sides=20):
    """A band of steel around a pole."""
    s.turned(
        [(r, z), (r + thick, z + 0.002), (r + thick, z + high - 0.002), (r, z + high)],
        look,
        0,
        sides,
    )


@on_the_ground
def power_pole(s):
    # The pole: a stem with a slow taper, long cracks and a cap of zinc.
    sides, rows = 24, []
    for i in range(20):
        z = -0.05 + 7.60 * i / 19
        r = 0.135 - 0.050 * (z / 7.55)
        bend = 0.012 * math.sin(z * 0.7)
        row = []
        for j in range(sides):
            a = math.tau * j / sides
            grain = 0.0022 * math.sin(5 * a + z * 0.9) + 0.0016 * math.sin(11 * a - z * 1.7)
            row.append((bend + (r + grain) * math.cos(a), (r + grain) * math.sin(a), z))
        rows.append(row)
    s.loft(rows, TARRED)
    top = 0.012 * math.sin(7.55 * 0.7)
    with s.at(moved(top, 0, 0)):
        s.turned(
            [
                (0.092, 7.50),
                (0.098, 7.505),
                (0.098, 7.555),
                (0.060, 7.585),
                (0.006, 7.598),
            ],
            GALVANISED,
            0,
            24,
        )
    for a, z in (
        (-1.2, 0.4),
        (-1.9, 1.6),
        (0.7, 0.9),
        (2.6, 2.2),
        (-1.5, 3.4),
        (1.9, 4.1),
    ):
        r = 0.135 - 0.050 * ((z + 0.5) / 7.55) - 0.003
        crack = [
            (
                (r + 0.012 * math.sin(z)) * math.cos(a + 0.03 * k),
                r * math.sin(a + 0.03 * k),
                z + 0.24 * k,
            )
            for k in range(5)
        ]
        s.tube(crack, 0.0045, looks.DARK, 0, 5, 0.002)
    # The crossbar runs along y, and the wires hang from its insulators.
    s.box((-0.125, -0.045), (-0.76, 0.76), (6.89, 7.0), looks.OLD_WOOD, 0, 0.008)
    s.box((0.045, 0.125), (-0.76, 0.76), (6.89, 7.0), looks.OLD_WOOD, 6, 0.008)
    for y in (-0.62, -0.25, 0.25, 0.62):
        s.box((-0.130, 0.130), (y - 0.03, y + 0.03), (7.0, 7.008), GALVANISED, 0, 0.002)
        with s.at(moved(0, y, 0)):
            s.turned([(0.012, 6.86), (0.012, 7.03)], looks.IRON, 0, 8)
            s.turned([(0.022, 6.866), (0.022, 6.882)], looks.IRON, 0, 6)
            shape = [
                (0.020, 7.012),
                (0.044, 7.020),
                (0.046, 7.030),
                (0.026, 7.052),
                (0.040, 7.064),
                (0.041, 7.074),
            ]
            shape += [
                (0.024, 7.096),
                (0.022, 7.112),
                (0.031, 7.124),
                (0.031, 7.140),
                (0.020, 7.158),
                (0.006, 7.164),
            ]
            s.turned(shape, CERAMIC, 0, 16)
            s.turned([(0.024, 7.100), (0.027, 7.104), (0.024, 7.108)], ALUMINIUM, 0, 12)
    for x in (-0.128, 0.128):
        for way in (-1, 1):
            s.tube(
                [(x, way * 0.50, 6.91), (x * 0.9, way * 0.075, 6.56)],
                0.012,
                GALVANISED,
                way * 4,
                7,
            )
            with s.at(moved(x * 1.02, way * 0.50, 6.92, turn=math.pi / 2)):
                bolt(s, 0, 0, 0, 0.010)
    for z in (6.50, 6.60, 6.94):
        with s.at(moved(0.012 * math.sin(z * 0.7), 0, 0)):
            ring(s, z, 0.090, 0.035, GALVANISED)
            s.box(
                (-0.03, 0.03),
                (-0.116, -0.088),
                (z + 0.004, z + 0.031),
                GALVANISED,
                5,
                0.003,
            )
    # The clamps of the lower line, a plate of danger, a number, and an earth wire down the stem.
    for way in (-1, 1):
        s.tube(
            [(0, way * 0.09, 6.70), (0, way * 0.13, 6.71), (0, way * 0.14, 6.74)],
            0.009,
            looks.IRON,
            0,
            7,
        )
        with s.at(moved(0, way * 0.14, 6.68)):
            s.turned(
                [
                    (0.008, 0),
                    (0.021, 0.010),
                    (0.021, 0.026),
                    (0.013, 0.033),
                    (0.021, 0.040),
                    (0.018, 0.055),
                ],
                CERAMIC,
                0,
                12,
            )
    with s.at(moved(0.0, -0.131, 0)):
        s.box((-0.075, 0.075), (-0.004, 0.0), (2.30, 2.50), YELLOW_COAT, 0, 0.001)
        s.plate(
            [(-0.030, 2.335), (0.012, 2.335), (0.030, 2.47), (-0.012, 2.47)],
            (-0.0052, -0.003),
            YELLOW_COAT,
        )
        bright = [
            (0.010, 2.475),
            (-0.034, 2.395),
            (-0.004, 2.395),
            (-0.014, 2.325),
            (0.034, 2.412),
            (0.004, 2.412),
        ]
        s.plate(bright, (-0.0062, -0.003), BLACK_PAINT)
        for x in (-0.06, 0.06):
            nail(s, x, -0.004, 2.485)
            nail(s, x, -0.004, 2.315)
    wire = [(0.099 + 0.036 * (1 - z / 7.0), 0.03, z) for z in (0.0, 0.8, 1.7, 2.6, 3.5, 4.4, 5.3, 6.2, 6.5)]
    s.tube(wire, 0.0045, looks.IRON, 0, 5)
    heap(s, 0, 0, 0.27, 0.25, 0.07, looks.MORTAR, seed=2.0, rough=0.004, sides=30, rows=8)


def angle(s, a, b, wide=0.05, look=GALVANISED):
    """A bar of angle steel between two points."""
    a, b = Vector(a), Vector(b)
    way = (b - a).normalized()
    side = way.cross(Vector((0, 1, 0))).normalized() * wide
    back = Vector((0, 0.006, 0))
    s.loft([[p, p + side, p + side + back, p + back] for p in (a, b)], look)
    lip = Vector((0, wide, 0))
    s.loft(
        [
            [
                p,
                p + side.normalized() * 0.006,
                p + side.normalized() * 0.006 + lip,
                p + lip,
            ]
            for p in (a, b)
        ],
        look,
        -6,
    )


@on_the_ground
def billboard(s):
    low, high, half = 2.66, 5.13, 2.18
    for x in (-1.45, 1.45):
        # A steel beam with two flanges, on a foot of concrete.
        for y in (0.045, 0.165):
            s.box(
                (x - 0.055, x + 0.055),
                (y - 0.005, y + 0.005),
                (-0.05, high - 0.06),
                GALVANISED,
                0,
                0.002,
            )
        s.box(
            (x - 0.004, x + 0.004),
            (0.049, 0.161),
            (-0.05, high - 0.065),
            GALVANISED,
            -8,
            0.001,
        )
        s.box((x - 0.21, x + 0.21), (-0.10, 0.31), (-0.05, 0.11), CONCRETE, 0, 0.018, 2)
        s.box((x - 0.12, x + 0.12), (0.0, 0.21), (0.11, 0.124), GALVANISED, 4, 0.003)
        for a in (-0.095, 0.095):
            for b in (0.02, 0.19):
                with s.at(moved(x + a, b, 0.124)):
                    s.turned(
                        [(0.013, 0), (0.013, 0.012), (0.007, 0.013), (0.007, 0.034)],
                        looks.IRON,
                        0,
                        6,
                    )
    # Rails behind the sheets, then the sheets with their joints and rivets.
    for z in (low + 0.12, (low + high) / 2, high - 0.12):
        s.box(
            (-half + 0.05, half - 0.05),
            (0.0, 0.040),
            (z - 0.03, z + 0.03),
            GALVANISED,
            0,
            0.004,
        )
    columns, rows = 4, 2
    w, h = 2 * (half - 0.04) / columns, (high - low - 0.08) / rows
    for i in range(columns):
        for j in range(rows):
            a, b = -half + 0.04 + i * w, low + 0.04 + j * h
            s.box(
                (a + 0.001, a + w - 0.001),
                (-0.006, -0.001),
                (b + 0.001, b + h - 0.001),
                WHITE_COAT,
                s.random.uniform(-4, 4),
                0.0015,
            )
            for p in (0.03, 0.5, 0.97):
                for q in (0.04, 0.35, 0.65, 0.96):
                    with s.at(moved(a + w * p, -0.006, b + h * q, tilt=math.pi / 2)):
                        s.turned(
                            [(0.008, -0.001), (0.007, 0.002), (0.003, 0.0035)],
                            GALVANISED,
                            0,
                            7,
                        )
    wide = 0.055
    for x, z in (
        ((-half, half), (low, low + wide)),
        ((-half, half), (high - wide, high)),
        ((-half, -half + wide), (low + wide, high - wide)),
        ((half - wide, half), (low + wide, high - wide)),
    ):
        s.box(x, (-0.022, 0.045), z, GALVANISED, 0, 0.005)
    words(s, "ESPACE À LOUER", 0, 4.10, 0.40, RED_COAT, -0.006, 0.0025, 3.5)
    words(s, "VOTRE PUBLICITÉ ICI", 0, 3.50, 0.215, BLUE_COAT, -0.006, 0.0025, 3.0)
    # Braces and a ladder of rungs at the back.
    for way in (-1, 1):
        angle(s, (way * 1.45, 0.172, low - 0.55), (way * 0.35, 0.172, low + 0.75))
        angle(s, (way * 1.45, 0.172, 1.2), (-way * 1.45, 0.180 + 0.008 * way, low - 0.25))
    for i in range(12):
        z = 0.75 + 0.36 * i
        s.tube([(1.45 - 0.16, 0.155, z), (1.45 + 0.16, 0.155, z)], 0.009, looks.IRON, 0, 6)


def garment(s, along, rows, look, t0=0.0, tone=0.0):
    """Cloth that hangs: rows of (depth below the line, left, right) with folds that grow downwards."""
    rings, n = [], 14
    for depth, left, right in rows:
        front, back = [], []
        for i in range(n + 1):
            x = left + (right - left) * i / n
            line = along(x)
            fold = 0.017 * min(1.0, depth / 0.18) * math.sin(27 * x + t0) + 0.008 * math.sin(
                61 * x + 3 * t0 + 5 * depth
            )
            y = 0.35 * fold + fold * min(1.0, depth * 1.6)
            z = line - depth * (1 + 0.012 * math.sin(19 * x + t0))
            front.append((x, y - 0.003, z))
            back.append((x, y + 0.003, z))
        rings.append(front + back[::-1])
    s.loft(rings, look, tone)


def fan(rows, steps=4):
    """More rows between the given ones."""
    found = []
    for a, b in pairwise(rows):
        found += [tuple(p + (q - p) * k / steps for p, q in zip(a, b)) for k in range(steps)]
    return [*found, rows[-1]]


@on_the_ground
def washing_line(s):
    pole(s, (-2.06, 0, -0.06), (-2.03, 0, 2.03), 0.038)
    pole(s, (2.05, 0, -0.06), (2.04, 0, 2.03), 0.040)
    for x in (-2.05, 2.05):
        foot(s, x, 0, 0.12)
    for way in (-1, 1):
        s.tube(
            [(way * 2.045 - 0.075, -0.004, 1.90), (way * 2.045 + 0.075, 0.004, 1.905)],
            0.011,
            looks.OLD_WOOD,
            0,
            7,
        )
        for k in range(3):
            with s.at(moved(way * 2.045, 0, 1.915 + 0.013 * k)):
                s.turned([(0.040, 0.0), (0.045, 0.005), (0.040, 0.010)], looks.WHITE, -14, 10)

    def along(x):
        return 1.93 - 0.115 * (1 - (x / 2.04) ** 2)

    s.tube(
        [(x, 0, along(x)) for x in (-2.04 + 4.08 * i / 32 for i in range(33))],
        0.0042,
        looks.WHITE,
        -14,
        6,
    )
    # A wrap in two prints, a shirt, trousers, a second shirt and a towel.
    garment(
        s,
        along,
        fan([(-0.012, -1.88, -1.12), (0.45, -1.87, -1.13), (0.80, -1.88, -1.12)]),
        looks.GREEN_CLOTH,
        0.4,
    )
    garment(
        s,
        along,
        fan([(0.805, -1.88, -1.12), (0.96, -1.89, -1.11)], 3),
        looks.YELLOW_CLOTH,
        0.4,
    )
    for middle, look, t0 in ((-0.62, WHITE_COTTON, 1.3), (0.72, RED_COTTON, 2.1)):
        body = [
            (-0.010, -0.19, 0.19),
            (0.07, -0.235, 0.235),
            (0.22, -0.215, 0.215),
            (0.62, -0.225, 0.225),
        ]
        garment(s, along, fan([(d, middle + a, middle + b) for d, a, b in body]), look, t0)
        for way in (-1, 1):
            a, b = sorted((middle + way * 0.18, middle + way * 0.265))
            c, d = sorted((middle + way * 0.225, middle + way * 0.385))
            e, f = sorted((middle + way * 0.275, middle + way * 0.375))
            garment(
                s,
                along,
                fan([(0.004, a, b), (0.16, c, d), (0.25, e, f)]),
                look,
                t0 + way,
                -5,
            )
        neck = [
            (
                middle + 0.085 * math.cos(k * 0.45),
                -0.0065,
                along(middle) - 0.003 - 0.060 * math.sin(k * 0.45),
            )
            for k in range(8)
        ]
        s.tube(neck, 0.006, look, -12, 6)
    garment(
        s,
        along,
        fan([(-0.010, -0.17, 0.21), (0.05, -0.17, 0.21), (0.27, -0.18, 0.22)]),
        DENIM,
        0.9,
    )
    garment(
        s,
        along,
        fan([(0.262, -0.18, 0.012), (0.60, -0.165, -0.010), (0.98, -0.155, -0.015)]),
        DENIM,
        0.9,
        3,
    )
    garment(
        s,
        along,
        fan([(0.262, 0.028, 0.22), (0.60, 0.050, 0.205), (0.98, 0.055, 0.195)]),
        DENIM,
        0.9,
        -3,
    )
    s.box(
        (-0.172, 0.212),
        (-0.012, -0.004),
        (along(0) - 0.050, along(0) - 0.012),
        DENIM,
        -14,
        0.002,
    )
    garment(
        s,
        along,
        fan([(-0.010, 1.20, 1.76), (0.30, 1.21, 1.75), (0.66, 1.20, 1.76)]),
        YELLOW_COTTON,
        2.7,
    )
    for d in (0.52, 0.57):
        garment(
            s,
            lambda x, d=d: along(x) - d,
            [(0.0, 1.205, 1.755), (0.02, 1.205, 1.755)],
            WHITE_COTTON,
            2.7,
        )
    for i, x in enumerate((-1.84, -1.50, -1.16, -0.79, -0.45, -0.13, 0.17, 0.55, 0.89, 1.24, 1.72)):
        z = along(x)
        for y in (-0.0085, 0.0085):
            s.box(
                (x - 0.0055, x + 0.0055),
                (y - 0.0035, y + 0.0035),
                (z - 0.045, z + 0.022),
                PEGS[i % 3],
                0,
                0.0015,
            )
