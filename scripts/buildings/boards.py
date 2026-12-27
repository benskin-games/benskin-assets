"""Painted signs that stand beside a road, and the stone that counts the kilometres. The front is at -y."""

import math

from . import looks
from .cooking import ALUMINIUM
from .painter import (
    BLACK_PAINT,
    BLUE_COAT,
    GALVANISED,
    GREEN_COAT,
    RED_COAT,
    RUST_COAT,
    WHITE_COAT,
    YELLOW_COAT,
    Painter,
    bolt,
    disc,
    foot,
    framed,
    nail,
    planks,
    slab,
    soft,
)
from .poles import pole
from .signs import words
from .site import on_the_ground
from .solid import mixed, moved

SKIN = (mixed(laterite_wet=0.62, laterite=0.22, charcoal=0.16), "coat")
SLATE = (mixed(charcoal=0.80, sheet_metal=0.12, asphalt=0.08), "plain")
CHALK = (mixed(wall_cream=0.92, sheet_metal=0.08), "plain")
YELLOW_CHALK = (mixed(ripe_plantain=0.66, wall_cream=0.34), "plain")
FACE = (
    *(
        (-0.17, -0.50),
        (-0.15, -0.28),
        (-0.30, -0.08),
        (-0.36, 0.15),
        (-0.30, 0.38),
        (-0.10, 0.50),
        (0.12, 0.48),
    ),
    *(
        (0.26, 0.36),
        (0.30, 0.18),
        (0.29, 0.10),
        (0.385, -0.05),
        (0.30, -0.09),
        (0.33, -0.145),
        (0.295, -0.18),
    ),
    *((0.32, -0.225), (0.26, -0.32), (0.10, -0.33), (0.06, -0.50)),
)
SHORT_HAIR = (
    *(
        (-0.32, -0.04),
        (-0.39, 0.15),
        (-0.38, 0.45),
        (-0.30, 0.60),
        (0.10, 0.63),
        (0.27, 0.52),
        (0.285, 0.35),
    ),
    *((0.13, 0.36), (-0.02, 0.31), (-0.05, 0.10), (-0.13, 0.09), (-0.16, -0.04)),
)
LONG_HAIR = (
    *(
        (-0.18, -0.44),
        (-0.42, -0.42),
        (-0.47, 0.0),
        (-0.42, 0.40),
        (-0.20, 0.61),
        (0.08, 0.62),
        (0.27, 0.49),
    ),
    *((0.29, 0.35), (0.10, 0.35), (-0.03, 0.17), (-0.08, -0.10), (-0.13, -0.30)),
)
SHIRT = (
    (-0.46, -0.76),
    (-0.38, -0.58),
    (-0.17, -0.47),
    (-0.05, -0.53),
    (0.06, -0.47),
    (0.24, -0.56),
    (0.32, -0.76),
)
MACHINE = (
    *(
        (0.12, 0.10),
        (0.46, 0.10),
        (0.48, 0.55),
        (0.40, 0.66),
        (-0.10, 0.63),
        (-0.34, 0.66),
        (-0.43, 0.58),
    ),
    *((-0.42, 0.36), (-0.30, 0.36), (-0.27, 0.46), (0.05, 0.44), (0.14, 0.30)),
)


def head(s, x, z, size, way, y, hair, shirt):
    """A head from the side, as a barber's painter does it."""
    brush = Painter(s, y, x, z, size, way)
    brush.coat(soft(SHIRT), shirt)
    brush.coat(soft(FACE), SKIN)
    brush.coat(soft(hair), BLACK_PAINT)
    brush.coat(disc(-0.10, 0.0, 0.055, 12, 1.5), SKIN, -16)
    brush.coat(disc(0.175, 0.115, 0.050, 12, 0.55), WHITE_COAT)
    brush.coat(disc(0.19, 0.115, 0.024, 10), BLACK_PAINT)
    brush.coat([(0.09, 0.20), (0.26, 0.21), (0.25, 0.235), (0.10, 0.23)], BLACK_PAINT)
    brush.coat(
        [(0.21, -0.185), (0.30, -0.175), (0.30, -0.19), (0.21, -0.20)],
        (looks.OXBLOOD[0], "coat"),
    )
    if hair is LONG_HAIR:
        brush.coat(disc(-0.30, 0.62, 0.17, 18), BLACK_PAINT, 6)
        brush.coat(disc(-0.10, -0.11, 0.030, 10), YELLOW_COAT)


@on_the_ground
def hair(s):
    for x in (-0.62, 0.62):
        pole(s, (x, 0.028, -0.05), (x + 0.02, 0.028, 1.73), 0.030)
        foot(s, x)
    planks(s, (-0.80, 0.80), (0.64, 1.56), 5, looks.PALE_WOOD, (-0.61, 0.63))
    s.box((-0.73, 0.73), (-0.041, -0.031), (0.70, 1.50), looks.WHITE_PAINT, 0, 0.003)
    words(s, "COIFFURE", 0.012, 1.358, 0.165, RUST_COAT, -0.041, 0.0015, 1.24)
    words(s, "COIFFURE", 0, 1.37, 0.165, RED_COAT, -0.041, 0.003, 1.24)
    head(s, -0.43, 0.985, 0.36, 1, -0.041, SHORT_HAIR, RED_COAT)
    head(s, 0.43, 0.985, 0.36, -1, -0.041, LONG_HAIR, BLUE_COAT)
    for i, line in enumerate(("HOMMES", "DAMES", "ENFANTS")):
        words(s, line, 0, 1.13 - 0.115 * i, 0.055, BLUE_COAT, -0.041, 0.002, 0.42)
    Painter(s, -0.041).coat(slab(-0.17, 0.17, 0.775, 0.785), RED_COAT)


@on_the_ground
def tailor(s):
    for x in (-0.62, 0.62):
        pole(s, (x, 0.028, -0.05), (x - 0.015, 0.028, 1.98), 0.031)
        foot(s, x)
    planks(s, (-0.785, 0.785), (0.80, 1.80), 5, looks.BLUE_PAINT, (-0.62, 0.61))
    words(s, "COUTURE", 0.014, 1.596, 0.17, BLACK_PAINT, -0.031, 0.0025, 1.22)
    words(s, "COUTURE", 0, 1.61, 0.17, WHITE_COAT, -0.031, 0.004, 1.22)
    brush = Painter(s, -0.0315, 0.02, 0.91, 0.66)
    brush.coat(
        soft(
            [
                (-0.62, 0.0),
                (-0.30, -0.05),
                (0.0, 0.0),
                (0.04, 0.12),
                (-0.22, 0.16),
                (-0.60, 0.11),
            ]
        ),
        RED_COAT,
    )
    brush.coat(slab(-0.52, 0.56, 0.02, 0.115), (looks.WOOD[0], "coat"))
    brush.coat(soft(MACHINE), BLACK_PAINT)
    brush.coat(disc(0.55, 0.47, 0.125), ALUMINIUM)
    brush.coat(disc(0.55, 0.47, 0.085), BLACK_PAINT)
    brush.coat(disc(0.55, 0.47, 0.035, 12), ALUMINIUM)
    brush.coat(slab(-0.375, -0.345, 0.12, 0.40), ALUMINIUM)
    brush.coat(slab(-0.40, -0.32, 0.115, 0.135), ALUMINIUM)
    brush.coat(slab(0.16, 0.24, 0.66, 0.70), WHITE_COAT)
    brush.coat(slab(0.175, 0.225, 0.70, 0.80), RED_COAT)
    brush.coat(slab(0.16, 0.24, 0.80, 0.835), WHITE_COAT)
    brush.coat(
        [(-0.24, 0.535), (0.30, 0.545), (0.30, 0.560), (-0.24, 0.550)],
        YELLOW_COAT,
    )
    brush.coat(disc(0.34, 0.33, 0.045, 14), YELLOW_COAT)


@on_the_ground
def photos(s):
    pole(s, (0, 0.030, -0.05), (0.01, 0.030, 2.18), 0.034)
    foot(s, 0, 0.03)
    s.box((-0.44, 0.44), (-0.012, -0.008), (1.33, 2.06), YELLOW_COAT, 0, 0.001)
    framed(s, (-0.465, 0.465), (1.305, 2.085), -0.009, GALVANISED, 0.026, 0.016)
    for z in (1.42, 1.97):
        s.box((-0.40, 0.40), (-0.008, 0.004), (z - 0.02, z + 0.02), GALVANISED, -10, 0.003)
        bolt(s, 0.005, -0.012, z)
    words(s, "PHOTO", 0.008, 1.907, 0.155, RUST_COAT, -0.012, 0.001, 0.72)
    words(s, "PHOTO", 0, 1.915, 0.155, BLACK_PAINT, -0.012, 0.003, 0.72)
    brush = Painter(s, -0.012, 0, 1.585, 0.50)
    brush.coat(
        soft(
            [
                (-0.46, -0.28),
                (0.46, -0.28),
                (0.48, 0.0),
                (0.46, 0.24),
                (-0.46, 0.24),
                (-0.48, 0.0),
            ],
            3,
        ),
        BLACK_PAINT,
    )
    brush.coat([(-0.17, 0.23), (0.17, 0.23), (0.11, 0.35), (-0.11, 0.35)], BLACK_PAINT, 8)
    brush.coat(slab(-0.42, -0.28, 0.24, 0.285), ALUMINIUM)
    brush.coat(slab(-0.47, 0.47, 0.10, 0.125), ALUMINIUM)
    for r, look in (
        (0.225, ALUMINIUM),
        (0.185, BLACK_PAINT),
        (0.130, BLUE_COAT),
        (0.065, BLACK_PAINT),
    ):
        brush.coat(disc(0, -0.045, r, 26), look)
    brush.coat(disc(-0.055, 0.015, 0.028, 10), WHITE_COAT)
    brush.coat(slab(0.27, 0.41, 0.145, 0.215), WHITE_COAT)
    words(s, "MINUTE", 0, 1.385, 0.052, RED_COAT, -0.012, 0.002, 0.5)


def tyre(s, r=0.345, thick=0.085, wide=0.15):
    """A worn tyre around the y axis: its side walls, its beads and the blocks of its tread."""
    inner, w = r - thick, wide / 2
    section = [
        *(
            (inner, -w * 0.62),
            (inner + 0.012, -w * 0.80),
            (inner + 0.034, -w * 0.98),
            (r - 0.024, -w),
        ),
        *(
            (r - 0.006, -w * 0.84),
            (r, -w * 0.35),
            (r, w * 0.35),
            (r - 0.006, w * 0.84),
            (r - 0.024, w),
        ),
        *(
            (inner + 0.034, w * 0.98),
            (inner + 0.012, w * 0.80),
            (inner, w * 0.62),
            (inner + 0.014, w * 0.45),
        ),
        *((r - 0.018, w * 0.70), (r - 0.018, -w * 0.70), (inner + 0.014, -w * 0.45)),
    ]
    count = 48
    turns = [math.tau * (i / count - 0.25) for i in range(count + 1)]
    s.loft(
        [[(q * math.cos(a), y, q * math.sin(a)) for q, y in section] for a in turns],
        looks.RUBBER,
    )
    for i in range(count):
        a = math.tau * i / count
        for y, shift in ((-w * 0.60, 0.0), (0.0, 0.5), (w * 0.60, 0.0)):
            b = -(a + shift * math.tau / count)
            with s.at(moved(0, y, 0) @ moved(roll=b)):
                s.box(
                    (r - 0.008, r + 0.007),
                    (-w * 0.24, w * 0.24),
                    (-0.0165, 0.0165),
                    looks.RUBBER,
                    4,
                    0.002,
                )
    for side in (-1, 1):
        for q in (inner + 0.040, r - 0.030):
            ring = [(q * math.cos(a), side * w * 0.985, q * math.sin(a)) for a in turns]
            s.tube(ring, 0.0028, looks.RUBBER, 6, 5)


@on_the_ground
def tyres(s):
    pole(s, (0, 0.045, -0.05), (0.012, 0.045, 1.73), 0.043)
    foot(s, 0, 0.045, 0.15)
    with s.at(moved(0.005, -0.082, 1.135)):
        tyre(s)
    rope = [
        (0.03, -0.165, 1.40),
        (0.028, -0.155, 1.44),
        (0.02, -0.05, 1.475),
        (0.03, 0.09, 1.52),
        (0.0, 0.10, 1.53),
    ]
    for x in (0.0, 0.022):
        s.tube(
            [(a - x, b, c + x * 0.4) for a, b, c in rope],
            0.006,
            looks.PALE_CLOTH,
            -14,
            6,
        )
    s.tube(
        [
            (-0.05, 0.0, 1.53),
            (-0.045, 0.09, 1.535),
            (0.045, 0.09, 1.53),
            (0.05, 0.0, 1.535),
        ],
        0.006,
        looks.PALE_CLOTH,
        -14,
        6,
    )
    planks(
        s,
        (-0.385, 0.385),
        (0.40, 0.68),
        2,
        looks.WHITE_PAINT,
        (0.0,),
        y=-0.021,
        ragged=0.012,
    )
    words(s, "PNEUS", 0.007, 0.533, 0.155, RUST_COAT, -0.022, 0.0025, 0.64)
    words(s, "PNEUS", 0, 0.54, 0.155, RED_COAT, -0.022, 0.004, 0.64)


@on_the_ground
def menu(s):
    lean, high = 0.165, 1.0
    for way in (-1, 1):
        turn = 0.0 if way < 0 else math.pi
        with s.at(moved(turn=turn) @ moved(0, -0.185, 0, tilt=-lean)):
            for x in (-0.255, 0.255):
                s.box(
                    (x - 0.022, x + 0.022),
                    (-0.014, 0.014),
                    (0.0, high),
                    looks.WOOD,
                    6 * way,
                    0.005,
                )
            for z in (0.20, high - 0.050):
                s.box(
                    (-0.234, 0.234),
                    (-0.011, 0.011),
                    (z, z + 0.045),
                    looks.WOOD,
                    -6,
                    0.005,
                )
            s.box((-0.236, 0.236), (-0.004, 0.005), (0.24, high - 0.045), SLATE, 0, 0.001)
            for x in (-0.255, 0.255):
                nail(s, x, -0.014, 0.222)
                nail(s, x, -0.014, high - 0.028)
            if way < 0:
                words(s, "MENU", 0, 0.855, 0.092, CHALK, -0.004, 0.0015, 0.40)
                Painter(s, -0.004).coat(
                    [(-0.17, 0.782), (0.18, 0.786), (0.18, 0.791), (-0.17, 0.788)],
                    CHALK,
                )
                dishes = (
                    "RIZ SAUCE",
                    "HARICOTS",
                    "BEIGNETS",
                    "POISSON BRAISÉ",
                    "BOUILLIE",
                )
                for i, dish in enumerate(dishes):
                    look = YELLOW_CHALK if i == 3 else CHALK
                    words(
                        s,
                        dish,
                        0.022,
                        0.715 - 0.092 * i,
                        0.040,
                        look,
                        -0.004,
                        0.0012,
                        0.34,
                    )
    for x in (-0.255, 0.255):
        s.box(
            (x - 0.016, x + 0.016),
            (-0.026, 0.026),
            (0.982, 0.992),
            looks.IRON,
            0,
            0.002,
        )
    s.tube(
        [(0.262, -0.11, 0.42), (0.262, 0.0, 0.375), (0.262, 0.11, 0.42)],
        0.004,
        looks.IRON,
        0,
        5,
    )
    s.box((-0.12, -0.075), (-0.158, -0.146), (0.247, 0.256), CHALK, 0, 0.002)


@on_the_ground
def for_sale(s):
    with s.at(moved(-0.06, 0, 0, roll=0.055)):
        pole(s, (0, 0.034, -0.06), (0, 0.034, 1.42), 0.036)
        with s.at(moved(0, 0, 0, roll=0.03)):
            planks(
                s,
                (-0.53, 0.55),
                (0.72, 1.16),
                2,
                RED_COAT,
                (0.0,),
                y=-0.027,
                ragged=0.022,
            )
            words(
                s,
                "À VENDRE",
                0.02,
                1.055,
                0.135,
                WHITE_COAT,
                -0.028,
                0.004,
                0.94,
            )
            words(
                s,
                "SANS INTERMÉDIAIRE",
                0.02,
                0.83,
                0.058,
                WHITE_COAT,
                -0.028,
                0.003,
                0.88,
            )
    foot(s, -0.06, 0.034, 0.14)


@on_the_ground
def market(s):
    for x in (-0.62, 0.62):
        s.tube([(x, 0.028, -0.05), (x, 0.028, 2.13)], 0.024, GALVANISED, 0, 14)
        foot(s, x, 0.028)
        for z in (1.13, 1.95):
            s.box(
                (x - 0.045, x + 0.045),
                (0.0, 0.006),
                (z - 0.018, z + 0.018),
                GALVANISED,
                -8,
                0.002,
            )
            bolt(s, x - 0.034, -0.013, z)
            bolt(s, x + 0.034, -0.013, z)
    s.box((-0.74, 0.74), (-0.013, -0.009), (1.05, 2.03), WHITE_COAT, 0, 0.001)
    framed(s, (-0.755, 0.755), (1.035, 2.045), -0.010, looks.GREEN_PAINT, 0.030, 0.012)
    brush = Painter(s, -0.013, 0, 1.76)
    arrow = [
        (-0.46, -0.045),
        (0.20, -0.045),
        (0.16, -0.145),
        (0.47, 0.0),
        (0.16, 0.145),
        (0.20, 0.045),
        (-0.46, 0.045),
    ]
    brush.coat([(a + 0.014, b - 0.014) for a, b in arrow], YELLOW_COAT)
    brush.coat(arrow, GREEN_COAT)
    words(s, "MARCHÉ", 0.012, 1.338, 0.225, YELLOW_COAT, -0.013, 0.0015, 1.24)
    words(s, "MARCHÉ", 0, 1.35, 0.225, GREEN_COAT, -0.013, 0.003, 1.24)
