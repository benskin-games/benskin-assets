"""What stands in the shop of a barber."""

import math

from . import looks, openings
from .solid import mixed, moved

SKIN = (mixed(laterite_wet=0.66, laterite=0.24, charcoal=0.10), "plain")
LEATHER = (mixed(bike_red=0.52, laterite_wet=0.36, charcoal=0.12), "plain")
DEEP = 1.36


def inside(s, door):
    a, b, z, high = door
    x, w = (a + b) / 2, b - a
    openings.room(s, x, z, w, high - z, DEEP - 0.16, looks.INSIDE, floor=looks.FLOOR)
    mirror(s, x - 0.08, z + 0.98)
    styles(s, x + 0.56, z + 1.20)
    s.box((a + 0.04, b - 0.04), (DEEP - 0.33, DEEP), (z + 0.78, z + 0.815), looks.WOOD, 6, 0.006)
    for e in (a + 0.12, b - 0.12):
        s.box((e - 0.02, e + 0.02), (DEEP - 0.30, DEEP - 0.26), (z, z + 0.78), looks.WOOD, -8, 0.005)
    bottles(s, a + 0.12, z + 0.815)
    chair(s, x, 0.56, z)
    s.box((x - 0.52, x + 0.52), (0.62, 0.70), (high - 0.075, high - 0.025), looks.WHITE, 0, 0.008)
    s.tube([(x - 0.48, 0.66, high - 0.095), (x + 0.48, 0.66, high - 0.095)], 0.016, looks.BULB, 30, 10)


def mirror(s, x, z):
    y = DEEP - 0.012
    s.box((x - 0.38, x + 0.38), (y - 0.006, y), (z, z + 0.78), looks.GLASS, 34, 0)
    for a, b, c, d in (
        (-0.42, 0.42, -0.04, 0.0),
        (-0.42, 0.42, 0.78, 0.82),
        (-0.42, -0.38, 0.0, 0.78),
        (0.38, 0.42, 0.0, 0.78),
    ):
        s.box((x + a, x + b), (y - 0.028, y), (z + c, z + d), looks.WOOD, 4, 0.007)


def styles(s, x, z):
    """A painted board with six haircuts."""
    y = DEEP - 0.012
    s.box((x - 0.21, x + 0.21), (y - 0.012, y), (z, z + 0.66), looks.YELLOW_PAINT, 8, 0.003)
    for i in range(6):
        cx, cz = x - 0.10 + 0.20 * (i % 2), z + 0.115 + 0.21 * (i // 2)

        def oval(r, h, up, low=0.0):
            return [
                (cx + r * math.cos(t), cz + up + h * math.sin(t))
                for t in (low + (2 * math.pi - 2 * low) * j / 16 for j in range(16))
            ]

        s.plate(oval(0.054, 0.072, 0.0), (y - 0.015, y - 0.010), SKIN, 6)
        half = [
            (cx + (0.058 + 0.004 * (i % 3)) * math.cos(t), cz + 0.018 + (0.050 + 0.012 * (i % 4)) * math.sin(t))
            for t in (math.pi * j / 10 for j in range(11))
        ]
        s.plate(half, (y - 0.018, y - 0.010), looks.RUBBER)
        s.plate(
            [(cx - 0.062, cz - 0.10), (cx + 0.062, cz - 0.10), (cx + 0.036, cz - 0.066), (cx - 0.036, cz - 0.066)],
            (y - 0.015, y - 0.010),
            (looks.BLUE, looks.WHITE, looks.RED)[i % 3],
        )


def bottles(s, x, z):
    kinds = [looks.BLUE, looks.WHITE, looks.YELLOW, looks.GREEN, looks.RED, looks.WHITE, looks.BLUE]
    for i, look in enumerate(kinds):
        r, h = (0.030, 0.17) if i % 3 else (0.038, 0.11)
        with s.at(moved(x + 0.10 * i, DEEP - 0.10 - 0.05 * (i % 2), z)):
            s.turned(
                [(r * 0.92, 0.0), (r, 0.006), (r, h * 0.72), (r * 0.45, h * 0.86), (r * 0.45, h * 0.88)], look, 0, 14
            )
            s.turned(
                [(r * 0.5, h * 0.87), (r * 0.5, h * 1.02), (r * 0.42, h * 1.03)],
                looks.WHITE if look != looks.WHITE else looks.RED,
                0,
                12,
            )
    with s.at(moved(x + 0.95, DEEP - 0.16, z, turn=0.5)):
        s.box((-0.03, 0.03), (-0.085, 0.085), (0.0, 0.045), looks.RUBBER, 12, 0.012, 2)
        s.box((-0.026, 0.026), (-0.115, -0.083), (0.008, 0.034), looks.WHITE_IRON, 8, 0.003)
    s.tube(
        [
            (x + 0.99, DEEP - 0.09, z + 0.02),
            (x + 1.08, DEEP - 0.05, z + 0.01),
            (x + 1.16, DEEP - 0.03, z + 0.20),
            (x + 1.17, DEEP - 0.012, z + 0.42),
        ],
        0.0045,
        looks.RUBBER,
        0,
        5,
    )


def chair(s, x, y, z):
    """The chair that turns: a round foot, a pump, a cushion, arms and a rest for the feet."""
    with s.at(moved(x, y, z, turn=0.35)):
        s.turned(
            [(0.255, 0.0), (0.26, 0.012), (0.24, 0.035), (0.10, 0.060), (0.055, 0.075), (0.050, 0.34)],
            looks.WHITE_IRON,
            -8,
            28,
        )
        s.box((-0.20, 0.20), (-0.19, 0.19), (0.33, 0.37), looks.IRON, 0, 0.012, 2)
        s.box((-0.235, 0.235), (-0.23, 0.22), (0.37, 0.485), LEATHER, 0, 0.034, 4)
        with s.at(moved(0, 0.215, 0.50, tilt=-0.16)):
            s.box((-0.225, 0.225), (-0.035, 0.055), (0.0, 0.52), LEATHER, -4, 0.030, 4)
            s.box((-0.12, 0.12), (-0.035, 0.045), (0.56, 0.70), LEATHER, 4, 0.028, 4)
            s.tube([(0, 0.02, 0.50), (0, 0.02, 0.60)], 0.014, looks.WHITE_IRON, 0, 8)
        for e in (-0.275, 0.275):
            s.tube(
                [
                    (e, 0.20, 0.42),
                    (e, 0.19, 0.66),
                    (e, 0.12, 0.695),
                    (e, -0.16, 0.695),
                    (e, -0.20, 0.64),
                    (e, -0.20, 0.42),
                ],
                0.013,
                looks.WHITE_IRON,
                0,
                8,
            )
            s.box((e - 0.032, e + 0.032), (-0.15, 0.13), (0.705, 0.740), LEATHER, -6, 0.014, 3)
        for e in (-0.12, 0.12):
            s.tube([(e, -0.17, 0.36), (e, -0.34, 0.24), (e, -0.42, 0.13)], 0.012, looks.WHITE_IRON, 0, 7)
        s.box((-0.17, 0.17), (-0.50, -0.38), (0.110, 0.130), looks.IRON, 14, 0.006)
