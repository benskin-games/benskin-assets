"""A house that its owners finish floor by floor: two rooms where they live, and the walls of the next floor above.

There are two of them. They differ in the height of the upper walls, in colours and in what stands around.
"""

import math
from types import SimpleNamespace as Kind

from . import cooking, furniture, goods, looks, masses, openings, signs, things, yard
from .solid import moved

# The walls, the slab, the stairs and the door stand where the game expects them.
LEFT, RIGHT, FLOOR, BASE = -4.60, 3.80, 0.30, 0.95
NICHE = (-1.00, 0.60, 1.00)
SLAB = (2.98, 3.22)
POSTS_X, POSTS_Y = (-4.40, -1.80, 1.00, 3.60), (-3.14, 0.16, 3.46)
TREADS = 9
WINDOW = (1.30, 1.15, 1.10)

FIRST = Kind(
    y=0.0,
    wall=looks.YELLOW_WALL,
    base=looks.GREY_BASE,
    door=looks.WOOD,
    # The top of each post of the first floor, from the left, and row by row from the front.
    posts=(5.72, 5.12, 5.92, 5.52, 5.12, None, None, 5.72, 5.92, 5.52, 5.72, 5.12),
    # How long each row of blocks is, for each stretch of wall: the front, the sides and the back.
    front=((2.28,) * 8 + (2.0, 1.4), (2.48, 2.3, 2.48, 0.9), (2.28, 2.28, 1.9, 1.9, 0.8)),
    left=((2.96,) * 6 + (2.3, 1.9), (2.96,) * 7 + (2.2, 1.6)),
    right=((2.96, 2.9, 2.4, 1.2), (2.96,) * 5 + (2.6, 1.8, 1.0)),
    back=((2.28,) * 8 + (1.9, 1.3), (2.48,) * 9 + (2.1, 1.6), (2.28,) * 4 + (1.9, 1.5, 0.8)),
)
SECOND = Kind(
    y=0.045,
    wall=looks.CREAM,
    base=looks.GREY_BASE,
    door=looks.GREEN_PAINT,
    posts=(5.12, 5.92, 5.52, 5.72, 5.92, None, None, 5.12, 5.52, 5.72, 5.12, 5.92),
    front=((2.28, 2.28, 2.1, 1.7, 0.7), (2.48,) * 8 + (1.9, 1.5), (2.28, 2.1, 1.8, 0.8)),
    left=((2.96,) * 6 + (2.7, 2.3), (2.96,) * 7 + (2.6, 1.9)),
    right=((2.96, 2.8, 2.5, 1.0), (2.96,) * 4 + (2.6, 2.2, 1.6)),
    back=((2.28,) * 7 + (2.0, 1.4), (2.48,) * 9 + (2.2, 1.6), (2.28,) * 4 + (2.2, 1.7, 0.9)),
)


def floors(s):
    s.box((-4.70, 3.90), (-3.44, 3.76), (0.0, FLOOR), looks.FLOOR, 0, 0.022, 2)
    a, b = SLAB
    s.box((-5.0, 4.15), (-3.89, 4.01), (a, b), looks.CEMENT, 0, 0.018, 2)
    s.box((3.78, 5.0), (3.43, 3.99), (a + 0.012, b - 0.012), looks.CEMENT, -4, 0.014, 2)
    for y in (-3.897, 4.017):
        s.box((-4.98, 4.13), (y - 0.004, y + 0.004), (3.095, 3.107), looks.CEMENT, -14, 0)


def front(s, kind):
    w, z, h = WINDOW
    with s.at(moved(y=-3.34)):
        for across, x in (((LEFT, NICHE[0]), -2.90), ((NICHE[1], RIGHT), 2.20)):
            s.wall(across, (0.18, 2.99), (0, 0.16), kind.wall, [openings.hole(x, z, w, h)])
            s.wall((across[0] - 0.02, across[1] + 0.02), (0.20, BASE), (-0.024, 0.05), kind.base, round_=0.011)
        # The first owner finished one window, and the other has its bars and a cloth.
        openings.window(s, -2.90, z, w, h, looks.WOOD, None, cloth=looks.RED_CLOTH, roofed=True)
        openings.window(s, 2.20, z, w, h, looks.WOOD, looks.BLUE_PAINT, cloth=looks.WAX_PRINT, open_=(2.95, 2.8))
        things.meter(s, -1.36, 1.36, 0.20)
        things.fallen_plaster(s, -4.10, 1.50, 0.34, 0.44, 4)
        things.fallen_plaster(s, 3.35, 2.55, 0.28, 0.24, 8)
        things.fallen_plaster(s, 0.92, 1.22, 0.20, 0.26, 11)
    niche(s, kind)


def niche(s, kind):
    """The way in between the two rooms: its side walls, and the door at its end."""
    a, b, deep = NICHE
    for way, x in ((1, a), (-1, b)):
        with s.at(moved(x=x, turn=way * math.pi / 2)):
            ends = sorted((way * -3.18, way * (-3.34 + deep + 0.08)))
            s.wall(ends, (0.18, 2.99), (0, 0.16), kind.wall, tone=-3)
            s.wall((ends[0] + 0.004, ends[1] - 0.004), (0.20, BASE), (-0.022, 0.05), kind.base, round_=0.010)
    with s.at(moved(y=-3.34 + deep)):
        door = (-0.65, 0.25, FLOOR, 2.38)
        s.wall((a - 0.08, b + 0.08), (0.18, 2.985), (0, 0.16), kind.wall, [door], tone=-2)
        x, w, h = -0.20, 0.90, 2.08
        openings.room(s, x, FLOOR, w, h, 1.2, looks.INSIDE, floor=looks.FLOOR)
        openings.frame(s, x, FLOOR, w, h, looks.WOOD, 0.055, 0.03, foot=False)
        with s.at(moved(x - w / 2 + 0.06, 0.04, FLOOR + 0.012, turn=0.55)):
            openings.leaf(s, w - 0.12, h - 0.07, kind.door)
        s.box((x - w / 2, x + w / 2), (-0.09, 0.17), (FLOOR - 0.02, FLOOR + 0.02), looks.CEMENT, -6, 0.006)
        things.lamp(s, 0.42, 2.12)
        things.sandals(s, 0.10, -0.26, FLOOR, 0.2, looks.BLUE)
        things.sandals(s, -0.62, -0.22, FLOOR, -0.3, looks.RED)


def sides(s, kind):
    for way, end in ((-1, LEFT), (1, RIGHT)):
        with s.at(moved(x=end, turn=way * math.pi / 2)):
            ends = sorted((way * -3.34, way * 3.66))
            x = way * 1.76
            s.wall(
                (ends[0] + 0.165, ends[1] - 0.165),
                (0.18, 2.98),
                (0, 0.16),
                kind.wall,
                [openings.hole(x, 1.15, 1.2, 1.1)],
            )
            s.wall((ends[0] + 0.045, ends[1] - 0.045), (0.20, BASE), (-0.024, 0.05), kind.base, round_=0.011)
            if way < 0:
                openings.window(s, x, 1.15, 1.2, 1.1, looks.WOOD, None, cloth=looks.PALE_CLOTH)
                things.fallen_plaster(s, 1.7, 1.35, 0.50, 0.44, 5)
                things.fallen_plaster(s, -2.7, 2.35, 0.26, 0.30, 7)
            else:
                yard.small_window(s, x, 1.15, 1.2, 1.1, looks.PALE_CLOTH, rods=8)


def back(s, kind):
    with s.at(moved(y=3.66, turn=math.pi)):
        a, b = -RIGHT, -LEFT
        small = [openings.hole(x, 1.75, 0.6, 0.5) for x in (-2.0, 2.6)]
        # The owners plastered this side only up to here.
        s.wall((a, b), (0.18, 2.985), (0, 0.16), kind.wall, small, tone=-3)
        s.wall((a - 0.02, b + 0.02), (0.20, BASE), (-0.024, 0.05), kind.base, round_=0.011)
        for x in (-2.0, 2.6):
            yard.small_window(s, x, 1.75, 0.6, 0.5, looks.PALE_CLOTH, rods=4)
        things.fallen_plaster(s, 0.4, 1.6, 0.9, 0.62, 6)
        things.fallen_plaster(s, -3.1, 1.2, 0.42, 0.36, 3)
        s.tube([(1.3, -0.055, 0.02), (1.3, -0.055, 2.1), (1.3, 0.03, 2.16)], 0.045, looks.WHITE, -12, 10)


def stairs(s):
    """The stairs along the right side: nobody has built their rail."""
    y0, step = -1.22, 0.52
    for i in range(TREADS):
        a, top = y0 + step * i, 0.355 * (i + 1)
        if i == TREADS - 1:
            break
        low = max(0.0, top - 0.42)
        s.box((3.84, 4.985), (a, a + step + 0.03), (low, top), looks.CEMENT, 4 - 6 * (i % 2), 0.018, 2)
        s.box((3.86, 4.97), (a + step * 0.5, a + step + 0.02), (top - 0.02, top + 0.165), looks.CEMENT, 0, 0.014, 2)
    s.box((4.70, 4.90), (2.55, 2.75), (0.0, 2.20), looks.CEMENT, -6, 0.014)


def steps(lengths):
    """The ends of each row of a wall that grew from its left end."""
    return lambda a: lambda row: (a, a + lengths[row]) if row < len(lengths) else None


def upper(s, kind):
    low = SLAB[1] - 0.004
    tops = iter(kind.posts)
    for y in POSTS_Y:
        for x in POSTS_X:
            top = next(tops)
            if top:
                masses.post(s, x, y, low, top, 0.16, 2)
                masses.steel(s, x, y, top, top + 0.95, 0.11)
    for lengths, place in rows(kind):
        with s.at(place):
            masses.blocks(s, (0, 3), (low, low + 0.2 * len(lengths)), (), steps(lengths)(0.0), 0.18)


def rows(kind):
    """Each stretch of wall above, with the place where its first block lies. It grows away from there."""
    for lengths, x in zip(kind.front, POSTS_X):
        yield lengths, moved(x + 0.16, POSTS_Y[0] - 0.09)
    for lengths, x in zip(kind.back, POSTS_X):
        yield lengths, moved(x + 0.16, POSTS_Y[2] - 0.09)
    for side, x in ((kind.left, POSTS_X[0]), (kind.right, POSTS_X[3])):
        for lengths, y in zip(side, POSTS_Y):
            yield lengths, moved(x + 0.09, y + 0.16, turn=math.pi / 2)


def terrace(s, kind):
    """The flat roof, where they dry clothes, keep water and store blocks."""
    z = SLAB[1]
    lines = [-1.04] if kind is FIRST else [-1.04, 1.46]
    clothes = (
        looks.WAX_PRINT,
        looks.PALE_CLOTH,
        looks.RED_CLOTH,
        looks.YELLOW_CLOTH,
        looks.GREEN_CLOTH,
        looks.WAX_PRINT,
    )
    for n, y in enumerate(lines):
        for x in (-4.0, 3.25):
            s.tube([(x, y, z - 0.01), (x + 0.02, y, z + 1.85)], 0.03, looks.OLD_WOOD, 0, 8)
        cloths = [
            (
                0.04 + 0.155 * i,
                0.44 + 0.13 * ((i * 3 + n) % 3) / 2,
                0.55 + 0.14 * ((i * 2 + n) % 3),
                clothes[(i + 2 * n) % 6],
            )
            for i in range(6)
        ]
        things.washing(s, (-4.0, y, z + 1.80), (3.27, y, z + 1.80), cloths, 0.16)
    things.barrel(s, 2.95, 2.80, looks.BLUE)
    masses.stack(s, -3.2, 2.75, z, 5, 3, 0.05)
    masses.heap(s, 0.1, 2.6, z, 0.75, 0.30, looks.SAND)
    masses.boards(s, -2.9, -2.45, z, 2.0, 6, 0.05)


def shared(s, kind):
    floors(s)
    front(s, kind)
    sides(s, kind)
    back(s, kind)
    stairs(s)
    upper(s, kind)
    terrace(s, kind)


def build(s):
    shared(s, FIRST)
    # Fired bricks, two of them left over from the kitchen.
    for x, y, z, turn in ((-0.72, -3.70, 0.0, 0.1), (-0.42, -3.66, 0.0, 0.5), (-0.60, -3.68, 0.115, -0.3)):
        with s.at(moved(x, y, z, turn=turn)):
            s.box((-0.12, 0.12), (-0.06, 0.06), (0.0, 0.112), looks.FIRED_BRICK, 0, 0.008)
    signs.words(s, "A 14", 3.22, 1.98, 0.13, looks.BLUE, -3.343, 0.003)
    things.plant(s, -4.35, -3.60, 0.0, 0.8)
    yard.can(s, 0.86, -3.60, 0.0, looks.YELLOW, 0.2)


def second(s):
    with s.at(moved(y=SECOND.y)):
        shared(s, SECOND)
        signs.words(s, "A 21", 3.22, 1.98, 0.13, looks.RED, -3.343, 0.003)
    for x, y, z, turn in ((0.96, -3.76, 0.0, 0.15), (1.56, -3.78, 0.0, -0.2), (1.05, -3.75, 0.197, 0.45)):
        furniture.block(s, x, y, z, turn)
    cooking.stove(s, -4.05, -3.68, 0.0)
    cooking.pot(s, -4.05, -3.68, 0.285, 0.17, 0.20, cooking.SOOT)
    yard.stool(s, -3.45, -3.72, 0.0, 0.3)
    goods.sack(s, 3.45, -3.68, 0.0, 0.20, 0.52, 0.1, text="CIMENT")
