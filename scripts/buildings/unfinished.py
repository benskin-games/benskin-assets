"""A house of three floors that waits for money: posts, slabs and walls of bare blocks, open where the shop will be."""

import math

from . import goods, looks, masses, things, yard
from .solid import moved

# The posts, the walls and the slabs stand where the game expects them. People ride in between the posts.
POSTS_X, POSTS_Y = (-4.80, -1.60, 1.60, 4.80), (-3.65, 0.15, 3.95)
SLABS = (3.20, 6.40, 9.60)
FLOOR, THICK, DROP = 0.20, 0.20, 0.24
SIDE = (5.50, 4.45)
FRONT, REAR, ASIDE = -3.57, 3.90, 4.86
# How high each post of the roof stands, and how many metres of steel come out of it.
STUMPS = {(0, 0): 9.85, (1, 0): 11.40, (2, 0): 10.30, (3, 0): 10.80, (0, 1): 10.80, (1, 1): 9.85}
STUMPS |= {(2, 1): 11.40, (3, 1): 10.30, (0, 2): 10.30, (1, 2): 10.80, (2, 2): 9.85, (3, 2): 11.40}
STEEL = 0.90
WINDOW = (1.12, 1.20)


def frame(s):
    s.box((-5.0, 5.0), (-3.85, 4.15), (0.0, FLOOR), looks.FLOOR, 0, 0.02, 2)
    lows = (FLOOR - 0.01, *(z + THICK - 0.01 for z in SLABS[:-1]))
    for z, low in zip(SLABS, lows):
        slab(s, z)
        for i, x in enumerate(POSTS_X):
            for j, y in enumerate(POSTS_Y):
                masses.post(s, x, y, low, z + 0.01, lifts=2)
    for (i, j), high in STUMPS.items():
        x, y = POSTS_X[i], POSTS_Y[j]
        if high > 10:
            masses.post(s, x, y, SLABS[-1] + THICK - 0.01, high)
        masses.steel(s, x, y, high, high + STEEL, ties=3 if high < 10.5 else 2)


def slab(s, z):
    x, y = SIDE
    s.box((-x, x), (-y, y), (z, z + THICK), looks.CEMENT, 0, 0.016, 2)
    # The edge kept the marks of the boards, and the beams hang below.
    for b in (-y, y):
        s.box((-x + 0.02, x - 0.02), (b - 0.006, b + 0.006), (z + 0.09, z + 0.102), looks.CEMENT, -9, 0)
    for b in POSTS_Y:
        for a0, a1 in zip(POSTS_X, POSTS_X[1:]):
            s.box((a0 + 0.165, a1 - 0.165), (b - 0.11, b + 0.11), (z - DROP, z + 0.01), looks.CEMENT, -5, 0.010)
    for a in POSTS_X:
        for b0, b1 in zip(POSTS_Y, POSTS_Y[1:]):
            s.box((a - 0.10, a + 0.10), (b0 + 0.165, b1 - 0.165), (z - DROP, z + 0.01), looks.CEMENT, -7, 0.010)
    # The boards left their lines on the ceiling.
    for i in range(27):
        a = -5.30 + 10.6 * i / 26
        s.box((a - 0.006, a + 0.006), (-y + 0.06, y - 0.06), (z - 0.005, z + 0.004), looks.CEMENT, -12, 0)


def infill(s, across, z, holes=(), reach=None):
    """A wall of blocks between two posts: shapes in front, and a plain inside with painted joints."""
    masses.blocks(s, across, z, holes, reach)
    if reach is None:
        s.wall(across, z, (0.012, 0.17), looks.BLOCKS, holes, round_=0.004)


def lintel(s, x, z, w):
    s.box((x - w / 2 - 0.20, x + w / 2 + 0.20), (-0.014, 0.176), (z, z + 0.19), looks.CEMENT, 4, 0.010)


def front(s):
    w, h = WINDOW
    for storey, bays in ((0, (0, 2)), (1, (0, 1))):
        low = FLOOR if storey == 0 else SLABS[0] + THICK
        top = SLABS[storey] - DROP
        for bay in bays:
            a, b = POSTS_X[bay] + 0.165, POSTS_X[bay + 1] - 0.165
            x, z = (a + b) / 2, low + 0.90
            hole = (x - w / 2, x + w / 2, z, z + h)
            with s.at(moved(y=FRONT)):
                infill(s, (a, b), (low, top), [hole])
                lintel(s, x, z + h, w)
                if (storey, bay) == (0, 2):
                    closed(s, x, z, w, h)
                if (storey, bay) == (1, 0):
                    s.tube([(x, 0.05, z - 0.01), (x + 0.02, 0.05, z + h + 0.01)], 0.035, looks.OLD_WOOD, 0, 7)


def closed(s, x, z, w, h):
    """Someone nailed old sheets and boards over a window."""
    for i in range(3):
        a = x - w / 2 - 0.05 + i * (w + 0.1) / 3
        s.box(
            (a, a + 0.38), (-0.045 - 0.006 * (i % 2), -0.030), (z - 0.05, z + h - 0.02 * i), looks.RED_SHEET, 0, 0.003
        )
    for c, tilt in ((z + 0.28, 0.03), (z + 0.86, -0.05)):
        with s.at(moved(x, -0.066, c, roll=tilt)):
            s.box((-w / 2 - 0.16, w / 2 + 0.16), (-0.012, 0.012), (-0.06, 0.06), looks.OLD_WOOD, 0, 0.004)


def sides(s):
    for way in (-1, 1):
        with s.at(moved(x=way * ASIDE, turn=way * math.pi / 2)):
            for storey in (0, 1):
                low = FLOOR if storey == 0 else SLABS[0] + THICK
                top = SLABS[storey] - DROP
                for bay in (0, 1):
                    ends = sorted((way * (POSTS_Y[bay] + 0.165), way * (POSTS_Y[bay + 1] - 0.165)))
                    if storey and bay == 0:
                        # The last wall that they began.
                        edge = -way

                        def reach(row, ends=ends, edge=edge, way=way):
                            steps = (
                                (3.47, 3.47, 3.2, 2.8, 2.8, 2.2, 1.6, 1.0) if way > 0 else (3.47, 3.47, 3.47, 2.4, 1.2)
                            )
                            if row >= len(steps):
                                return None
                            a, b = ends
                            return (a, a + steps[row]) if edge > 0 else (b - steps[row], b)

                        masses.blocks(s, ends, (low, top), (), reach, 0.17)
                    else:
                        infill(s, ends, (low, top))


def back(s):
    with s.at(moved(y=REAR, turn=math.pi)):
        for storey in (0, 1):
            low = FLOOR if storey == 0 else SLABS[0] + THICK
            for a, b in zip(POSTS_X, POSTS_X[1:]):
                x = (a + b) / 2
                hole = [(x - 0.4, x + 0.4, low + 1.60, low + 2.20)] if storey and a > 0 else []
                infill(s, (a + 0.165, b - 0.165), (low, SLABS[storey] - DROP), hole)
                if hole:
                    lintel(s, x, low + 2.20, 0.8)


def hut(s):
    """The head of the stairs on the roof, with a hole for its door."""
    x0, x1, y0, y1, low, high = -2.38, 0.98, 1.17, 3.53, SLABS[-1] + THICK, 12.02
    door = (-1.10, -0.20, low - 0.005, low + 2.0)
    for place, across, holes in (
        (moved(y=y0), (x0, x1), [door]),
        (moved(y=y1, turn=math.pi), (-x1, -x0), []),
        (moved(x=x1, turn=math.pi / 2), (y0 + 0.17, y1 - 0.17), []),
        (moved(x=x0, turn=-math.pi / 2), (-y1 + 0.17, -y0 - 0.17), []),
    ):
        with s.at(place):
            s.wall(across, (low - 0.005, high), (0.0, 0.16), looks.BLOCKS, holes, round_=0.004)
    s.box((x0 - 0.02, x1 + 0.02), (y0 - 0.12, y1 + 0.02), (high - 0.01, high + 0.17), looks.CEMENT, 0, 0.015, 2)


def site(s):
    """What the builders left when the money ended."""
    first, second, roof = SLABS[0] + THICK, SLABS[1] + THICK, SLABS[2] + THICK
    for x in (-3.9, -2.5, -0.7, 0.7, 2.5, 3.9):
        for y in (-3.05, -1.75, 1.35):
            masses.prop(s, x + s.random.uniform(-0.1, 0.1), y + s.random.uniform(-0.1, 0.1), second, SLABS[2] - 0.03)
    for y in (-3.05, -1.75, 1.35):
        s.box((-4.4, 4.4), (y - 0.05, y + 0.05), (SLABS[2] - 0.045, SLABS[2] - 0.004), looks.OLD_WOOD, 0, 0.004)
    masses.boards(s, 2.9, -2.6, first, 2.4, 8, 0.12)
    masses.stack(s, 2.2, -0.9, first, 5, 4, 0.1)
    masses.stack(s, 3.6, -1.0, first, 4, 3, -0.15)
    masses.stack(s, -3.9, -3.9, second, 4, 3, 0.05)
    masses.stack(s, 3.0, 3.35, FLOOR, 6, 5, 0.0)
    masses.heap(s, -3.7, 2.7, FLOOR, 0.85, 0.42, looks.SAND)
    masses.heap(s, 2.6, 2.3, roof, 0.9, 0.36, looks.GRAVEL, 4)
    goods.sack(s, -2.35, 3.45, FLOOR, 0.21, 0.56, 0.2, text="CIMENT")
    goods.sack(s, 3.2, -3.55, second, 0.21, 0.56, -0.3, text="CIMENT")
    things.barrel(s, 4.25, 0.75 + 0.1, looks.BLUE)
    yard.can(s, -2.0, 3.0, FLOOR, looks.YELLOW, 0.7)
    things.bucket(s, -2.9, 1.95, FLOOR, looks.GREY)
    masses.ladder(s, (-5.32, 1.9, 0.03), (-5.36 + 0.02, 0.9, 3.17))
    line = [
        (0.28, 0.62, 0.80, looks.WAX_PRINT),
        (0.55, 0.50, 0.62, looks.RED_CLOTH),
        (0.76, 0.46, 0.66, looks.PALE_CLOTH),
    ]
    things.washing(s, (1.78, -3.62, first + 1.85), (4.62, -3.62, first + 1.80), line, 0.10)


def build(s):
    frame(s)
    front(s)
    sides(s)
    back(s)
    hut(s)
    site(s)
