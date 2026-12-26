"""The blue warehouse: its gable looks at the street, with a high door that slides and stands half open."""

import math

from . import civic, looks, signs, things, works
from .solid import moved
from .warehouse import pallet, sacks

WIDE, Y = 7.8, (-9.2, 9.8)
# The hall is drawn with its ridge along x, and then turned by a quarter.
HALL = works.Hall(Y, (-WIDE, WIDE), 6.0, 2.42, 1.3, 0.5)
DOOR = 5.0


def opening(s):
    """What one sees between the wings: a dark hall with piles of sacks and pallets."""
    s.box((-DOOR / 2, DOOR / 2), (1.9, 1.95), (0.12, 4.75), looks.DARK, 0, 0)
    s.box((-DOOR / 2, DOOR / 2), (0.0, 1.95), (0.11, 0.135), looks.FLOOR, 0, 0)
    for x in (-DOOR / 2, DOOR / 2):
        s.box((x - 0.03, x + 0.03), (0.0, 1.95), (0.12, 4.75), looks.DARK, 0, 0)
    s.box((-DOOR / 2, DOOR / 2), (0.0, 1.95), (4.72, 4.77), looks.DARK, 0, 0)
    works.trim(s, 0, 0.14, DOOR, 4.6, works.BLUE, 0.07)
    sacks(s, -0.55, 1.15, 0.135, 6)
    sacks(s, 0.80, 1.20, 0.135, 4)


def wing(s, x):
    """One wing: ribbed steel in a frame with crossed bars, on wheels that run on a rail."""
    with s.at(moved(x, -0.20)):
        works.siding(s, (0.04, 2.71), (0.24, 4.76), works.STEEL, rib=0.223, deep=0.02)
        for e in (0.05, 2.70):
            s.box((e - 0.05, e + 0.05), (-0.055, 0.02), (0.2, 4.8), works.BLUE, 0, 0.006)
        for z in (0.25, 2.45, 4.74):
            s.box((0.0, 2.75), (-0.058, 0.02), (z - 0.055, z + 0.055), works.BLUE, -4, 0.006)
        for a, b in ((0.35, 2.35), (4.65, 2.55)):
            s.tube([(0.12, -0.04, a), (2.63, -0.04, b)], 0.028, works.BLUE, 0, 6)
        for e in (0.55, 2.2):
            s.box((e - 0.03, e + 0.03), (-0.03, 0.0), (4.7, 4.98), looks.IRON, 0, 0.004)
            s.tube([(e, -0.055, 4.99), (e, 0.02, 4.99)], 0.07, looks.IRON, 0, 14)
        s.tube(
            [(0.16, -0.06, 1.05), (0.16, -0.11, 1.10), (0.16, -0.11, 1.42), (0.16, -0.06, 1.47)],
            0.014,
            looks.IRON,
            0,
            6,
        )


def inside_door():
    return civic.Opening(0, 0.14, DOOR, 4.6, opening, True)


def build(s):
    works.slab(s, (-8.4, 8.4), (-10.6, 10.2), high=0.12)
    found = {
        # Of the hall before it is turned: its right side becomes the back, its front the right side.
        "left": [
            inside_door(),
            works.louvre(0, 6.6, 2.6, 0.75),
            civic.door(5.4, 0.14, 1.0, 2.1, works.RED, works.STEEL),
            civic.blades(-5.5, 2.45, 1.5, 1.0, barred=True),
        ],
        "right": [works.louvre(e, 4.4, 1.8, 0.8) for e in (-4, 4)],
        "front": [works.louvre(e, 4.4, 1.8, 0.8) for e in (-6, -2.2, 4.4)],
        "back": [works.louvre(e, 4.4, 1.8, 0.8) for e in (-4.4, 2.2, 6)],
    }
    with s.at(moved(turn=math.pi / 2)):
        works.hall(s, HALL, works.BLUE_SHEET, found, 6, works.STEEL, room=2.0)
        for x, way in ((-4, 1), (0.5, -1), (5, 1)):
            works.turbine(s, x, way * 2.4, HALL.top - 2.4 * HALL.pitch + 0.08, 0.32)
    with s.at(moved(y=Y[0])):
        for x in (-3.2, 3.2):
            works.beam(s, x, (0.14, 5.95), works.STEEL)
        wing(s, -3.45)
        wing(s, 1.05)
        s.box((-4.4, 4.6), (-0.30, -0.10), (5.06, 5.12), works.BLUE, 0, 0.006)
        s.box((-4.4, 4.6), (-0.31, -0.28), (4.92, 5.12), works.BLUE, -6, 0.004)
        for x in (-4.2, -2.1, 0, 2.1, 4.4):
            s.box((x - 0.04, x + 0.04), (-0.30, 0.0), (5.12, 5.2), looks.IRON, 0, 0.004)
        things.lamp(s, 4.55, 2.45)
        signs.sign_small(s, 6.45, 1.5, 0.5, 0.42, looks.YELLOW, "SORTIE\nLIBRE", looks.DARK)
    with s.at(moved(y=Y[0] - 0.06)):
        signs.sign(s, 0, 5.38, 4.2, 0.72, looks.WHITE_BOARD, "ENTREPOT N° 2", looks.BLUE, works.STEEL)
    for i, (x, look) in enumerate(((6.9, works.OXIDE), (7.56, works.BRIGHT_BLUE))):
        works.drum(s, x, Y[0] - 0.75 + 0.15 * i, look=look)
    for i in range(6):
        pallet(s, -6.6 + 0.03 * (i % 2), Y[0] - 0.75, 0.13 + 0.122 * i)
    for x in (-3.3, 3.3):
        works.bollard(s, x, Y[0] - 1.0)
