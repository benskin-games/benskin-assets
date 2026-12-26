"""Flats on four floors above three shops. The walls, the balconies and the awnings stand where the game expects them."""

import math

from . import furniture, looks, masses, openings, roofs, signs, things, yard
from .solid import moved
from .two_storey import dish

WIDE, FRONT, BACK, FLOOR, BASE = 6.00, -3.99, 5.01, 0.20, 1.00
STOREYS, HIGH = (3.0, 6.0, 9.0, 12.0), 15.30
PARAPET = 15.80
SHOPS = ((-4.0, looks.BLUE_SHEET), (0.0, looks.RED_SHEET), (4.0, looks.GREEN_SHEET))
SHUTTER = (2.60, 2.30)
WINDOWS, WINDOW = (-4.60, 0.0, 4.60), (1.20, 1.20, 1.20)
BALCONIES, BALCONY = (-2.30, 2.30), (2.20, -4.97)
DOOR = (1.40, 0.38, 2.12)
ASIDE, NARROW = (-1.89, 0.51, 2.91), (1.10, 1.25, 1.10)
CLOTHS = (looks.PALE_CLOTH, looks.RED_CLOTH, looks.WAX_PRINT, looks.YELLOW_CLOTH, looks.GREEN_CLOTH, looks.PALE_CLOTH)


def pane(s, x, z, w, h, cloth, look=looks.WHITE_IRON):
    """A window of two sliding panes in a metal frame. When one of them is a little open, a curtain shows."""
    slip = s.random.choice((0.0, 0.0, 0.0, 0.14, 0.30))
    if slip:
        openings.room(s, x, z, w, h, 0.3)
        openings.curtain(s, x, z + 0.04, w - 0.04, h - 0.08, cloth, 0.13, 4, 0.92)
    else:
        s.box((x - w / 2, x + w / 2), (0.12, 0.14), (z, z + h), looks.DARK, 0, 0)
    a, b = x - w / 2, x + w / 2
    for p, q in (
        ((a, a + 0.045), (z, z + h)),
        ((b - 0.045, b), (z, z + h)),
        ((a + 0.045, b - 0.045), (z, z + 0.05)),
        ((a + 0.045, b - 0.045), (z + h - 0.05, z + h)),
    ):
        s.box(p, (0.015, 0.10), q, look, 0, 0)
    half = (w - 0.09) / 2 + 0.03
    for i, left in enumerate((a + 0.045, b - 0.045 - half - slip)):
        y = 0.040 + 0.028 * i
        right, low, high = left + half, z + 0.05, z + h - 0.05
        for p in ((left, left + 0.04), (right - 0.04, right)):
            s.box(p, (y - 0.011, y + 0.011), (low, high), look, -4, 0)
        inner = (left + 0.04, right - 0.04)
        for c in (low, high - 0.04):
            s.box(inner, (y - 0.011, y + 0.011), (c, c + 0.04), look, -4, 0)
        s.box(inner, (y - 0.003, y + 0.003), (low + 0.04, high - 0.04), looks.GLASS, s.random.uniform(-8, 8), 0)


def grille(s, x, z, w, h):
    """Bars that the family on this floor put up."""
    for c in (z + 0.06, z + h / 2, z + h - 0.06):
        s.box((x - w / 2 - 0.03, x + w / 2 + 0.03), (-0.062, -0.050), (c - 0.012, c + 0.012), looks.WHITE_IRON, 0, 0)
    for i in range(9):
        e = x - w / 2 + w * i / 8
        s.tube([(e, -0.068, z - 0.01), (e, -0.068, z + h + 0.01)], 0.008, looks.WHITE_IRON, 0, 4)


def ledge(s, x, z, w):
    s.box((x - w / 2 - 0.10, x + w / 2 + 0.10), (-0.075, 0.03), (z - 0.07, z), looks.CEMENT, 5, 0)


def cooler(s, x, z):
    """The outer half of an air cooler, on its brackets, and the hose that drips down the wall."""
    for e in (x - 0.26, x + 0.26):
        s.box((e - 0.015, e + 0.015), (-0.10, 0.0), (z - 0.03, z), looks.IRON, 0, 0)
    s.box((x - 0.38, x + 0.38), (-0.10, -0.012), (z, z + 0.52), looks.WHITE, -4, 0.014)
    with s.at(moved(x - 0.09, -0.103, z + 0.26, tilt=math.pi / 2)):
        s.turned([(0.205, -0.004), (0.205, 0.004)], looks.DARK, 0, 20)
    for r in (0.09, 0.15, 0.205):
        openings.ring(s, x - 0.09, -0.110, z + 0.26, r, 0.004, looks.WHITE, 16)
    s.tube(
        [(x + 0.34, -0.03, z + 0.05), (x + 0.44, -0.022, z - 0.10), (x + 0.44, -0.022, z - 0.95)],
        0.010,
        looks.WHITE,
        -14,
        6,
    )


def ground(s):
    s.box((-6.15, 6.15), (-4.69, 5.11), (0.0, FLOOR), looks.FLOOR, 0, 0.022, 2)
    w, h = SHUTTER
    with s.at(moved(y=FRONT)):
        for x, look in SHOPS:
            s.box((x - w / 2, x + w / 2), (0.10, 0.14), (FLOOR, FLOOR + h), looks.DARK, 0, 0)
            with s.at(moved(y=0.05)):
                openings.roller(s, x, FLOOR, w - 0.08, h - 0.25)
            awning(s, x, look)
        for x, text, look, letters in (
            (-2.0, "PHOTO\nCOPIE", looks.YELLOW_PAINT, looks.RED),
            (2.0, "A\nLOUER", looks.WHITE_BOARD, looks.RED),
        ):
            signs.sign_small(s, x, 1.45, 0.62, 0.46, look, text, letters)
        things.meter(s, -5.66, 1.30, 0.12)
        things.fallen_plaster(s, 5.66, 1.55, 0.22, 0.40, 5)
        things.lamp(s, 2.0, 2.35)
        things.lamp(s, -2.0, 2.35)


def awning(s, x, look):
    """Painted sheets on a frame of iron, over one shop."""
    low, high = (-1.105, 2.60), (-0.01, 2.985)
    slope = roofs.Slope((x - 1.58, x + 1.58), low, high)
    roofs.sheets(s, slope, courses=1, steps=4, look=look)
    for e in (x - 1.50, x, x + 1.50):
        s.tube([(e, -0.02, 2.93), (e, -1.05, 2.585)], 0.016, looks.IRON, 0, 6)
        s.tube([(e, -0.005, 2.10), (e, -0.50, 2.36), (e, -0.92, 2.61)], 0.014, looks.IRON, 0, 6)
    for y, z in ((-1.04, 2.58), (-0.50, 2.77)):
        s.tube([(x - 1.52, y, z), (x + 1.52, y, z)], 0.015, looks.IRON, 0, 6)


def front(s):
    w, up, h = WINDOW
    wide, foot, tall = DOOR
    holes = [openings.hole(x, FLOOR, SHUTTER[0], SHUTTER[1]) for x, _ in SHOPS]
    for z in STOREYS:
        holes += [openings.hole(x, z + up, w, h) for x in WINDOWS]
        holes += [openings.hole(x, z + foot, wide, tall) for x in BALCONIES]
    with s.at(moved(y=FRONT)):
        s.wall((-WIDE, WIDE), (0.10, HIGH), (0, 0.16), looks.CREAM, holes)
        s.wall(
            (-WIDE - 0.02, WIDE + 0.02),
            (0.12, BASE),
            (-0.02, 0.05),
            looks.GREY_BASE,
            [(a - 0.004, b + 0.004, 0, 3) for a, b, *_ in holes[:3]],
            round_=0.009,
        )
        for n, z in enumerate(STOREYS):
            band(s, (-WIDE - 0.03, WIDE + 0.03), z)
            for i, x in enumerate(WINDOWS):
                k = i + 2 * n
                pane(s, x, z + up, w, h, CLOTHS[k % 6])
                ledge(s, x, z + up, w)
                if (n, i) in ((0, 0), (0, 2), (1, 2), (0, 1)):
                    grille(s, x, z + up, w, h)
                if (n, i) in ((1, 1), (2, 0), (3, 2), (2, 2)):
                    cooler(s, x, z + 0.46)
            for i, x in enumerate(BALCONIES):
                way_out(s, x, z + foot, wide, tall, CLOTHS[(n + 3 * i + 1) % 6], (n + i) % 2)
        things.fallen_plaster(s, 5.62, 4.6, 0.26, 0.42, 4)
        things.fallen_plaster(s, -5.60, 8.7, 0.28, 0.34, 9)
        things.fallen_plaster(s, 0.90, 11.75, 0.34, 0.26, 7)
    for i, x in enumerate(BALCONIES):
        for n, z in enumerate(STOREYS):
            balcony(s, x, z, 2 * n + i)


def band(s, across, z):
    """The edge of each floor shows on the wall."""
    s.box(across, (-0.022, 0.03), (z + 0.02, z + 0.20), looks.CEMENT, 8, 0.008)


def way_out(s, x, z, w, h, cloth, is_open):
    openings.room(s, x, z, w, h, 0.9 if is_open else 0.3, looks.INSIDE if is_open else looks.DARK, floor=looks.FLOOR)
    openings.frame(s, x, z, w, h, looks.WHITE_PAINT, 0.055, 0.02, foot=False)
    if is_open:
        openings.curtain(s, x, z + 0.05, w - 0.12, h - 0.14, cloth, 0.12, 6, 0.70)
    for way in (-1, 1):
        turn = 1.45 if is_open and way > 0 else 0.0
        with s.at(moved(x + way * (w / 2 - 0.055), 0.02, z + 0.012, turn=way * turn)):
            glazed(s, -way * (w / 2 - 0.058), h - 0.075)


def glazed(s, w, h):
    """One leaf of a balcony door: glass above a panel."""
    a, b = sorted((0, w))
    for p, q in (
        ((a, a + 0.07), (0, h)),
        ((b - 0.07, b), (0, h)),
        ((a + 0.07, b - 0.07), (0, 0.62)),
        ((a + 0.07, b - 0.07), (h - 0.08, h)),
    ):
        s.box(p, (-0.018, 0.018), q, looks.WHITE_PAINT, 0, 0)
    s.box((a + 0.07, b - 0.07), (-0.012, 0.012), (1.30, 1.35), looks.WHITE_PAINT, 0, 0)
    for c, d in ((0.62, 1.30), (1.35, h - 0.08)):
        s.box((a + 0.07, b - 0.07), (-0.004, 0.004), (c, d), looks.GLASS, 0, 0)


def balcony(s, x, z, number):
    """A slab with a wall around it. On the right the walls are pierced, on the left they carry a rail."""
    w, edge = BALCONY
    a, b, low, top = x - w / 2, x + w / 2, z + 0.38, z + 1.25
    s.box((a, b), (edge, FRONT + 0.03), (z + 0.22, low), looks.CEMENT, 0, 0.014, 2)
    s.box((a + 0.03, b - 0.03), (edge + 0.03, edge + 0.05), (z + 0.205, z + 0.225), looks.CEMENT, -14, 0)
    ends = (
        (moved(y=edge), (a, b)),
        (moved(x=a, turn=-math.pi / 2), (-FRONT - 0.01, -edge - 0.105)),
        (moved(x=b, turn=math.pi / 2), (edge + 0.105, FRONT + 0.01)),
    )
    for place, across in ends:
        across = tuple(sorted(across))
        with s.at(place):
            if x > 0:
                pierced(s, across, low, top)
            else:
                s.box(across, (0.0, 0.10), (low - 0.01, top - 0.32), looks.YELLOW_WALL, -3, 0.012, 2)
                long = across[1] - across[0]
                for j in range(round(long / 0.42) + 1):
                    e = across[0] + 0.05 + (long - 0.10) * j / round(long / 0.42)
                    s.tube([(e, 0.05, top - 0.34), (e, 0.05, top - 0.01)], 0.012, looks.IRON, 0, 5)
                for c, r in ((top - 0.02, 0.020), (top - 0.17, 0.011)):
                    s.tube([(across[0], 0.05, c), (across[1], 0.05, c)], r, looks.IRON, 0, 6)
    s.tube([(a + 0.15, edge - 0.015, low + 0.035), (a + 0.15, edge + 0.12, low + 0.045)], 0.02, looks.WHITE, -14, 7)
    belongings(s, x, low, edge, number)


def pierced(s, across, low, top):
    """A wall of a balcony with a row of openings, and a flat stone on top."""
    long = across[1] - across[0]
    count = max(2, round(long / 0.30))
    step = long / count
    holes = [
        (across[0] + step * i + 0.075, across[0] + step * (i + 1) - 0.075, low + 0.26, top - 0.20) for i in range(count)
    ]
    s.wall(across, (low - 0.01, top - 0.05), (0.0, 0.09), looks.YELLOW_WALL, holes, tone=-3, round_=0.008)
    s.box((across[0] - 0.005, across[1] + 0.005), (-0.012, 0.115), (top - 0.055, top), looks.CEMENT, 3, 0.010)


def belongings(s, x, z, edge, number):
    """What each family keeps on its balcony."""
    y = edge + 0.42
    if number in (0, 3, 5, 6):
        a, b = (x - 0.98, edge + 0.24, z + 1.62), (x + 0.98, edge + 0.24, z + 1.60)
        for p in (a, b):
            s.tube([(p[0], p[1], z - 0.01), p], 0.012, looks.IRON, 0, 6)
        cloths = [
            (0.06 + 0.30 * i, 0.44 + 0.06 * i, 0.50 + 0.12 * ((i + number) % 3), CLOTHS[(number + i) % 6])
            for i in range(3)
        ]
        things.washing(s, a, b, cloths, 0.06)
    if number in (1, 2, 4):
        things.plant(s, x - 0.86, y, z, 0.95, 13)
        things.plant(s, x + 0.80, y - 0.05, z, 0.7, 11)
    if number in (1, 6):
        furniture.armchair(s, x + 0.18, y + 0.12, z, 0.3)
    if number in (3, 4):
        yard.can(s, x + 0.55, y, z, looks.YELLOW, 0.4)
        things.bucket(s, x + 0.15, y + 0.02, z, looks.BLUE)
    if number in (2, 7):
        dish(s, x + 0.85, edge + 0.32, z + 1.10, 0.28)


def sides(s):
    w, up, h = NARROW
    for way in (-1, 1):
        with s.at(moved(x=way * WIDE, turn=way * math.pi / 2)):
            ends = sorted((way * FRONT, way * BACK))
            middles = [way * y for y in ASIDE]
            s.wall(
                (ends[0] + 0.15, ends[1] - 0.15),
                (0.10, HIGH),
                (0, 0.16),
                looks.CREAM,
                [openings.hole(x, z + up, w, h) for x in middles for z in STOREYS],
            )
            s.wall((ends[0] + 0.045, ends[1] - 0.045), (0.12, BASE), (-0.02, 0.05), looks.GREY_BASE, round_=0.009)
            for n, z in enumerate(STOREYS):
                band(s, (ends[0] + 0.035, ends[1] - 0.035), z)
                for i, x in enumerate(middles):
                    k = i + n + (way > 0)
                    pane(s, x, z + up, w, h, CLOTHS[(2 * k + n) % 6])
                    ledge(s, x, z + up, w)
                    if n == 0:
                        grille(s, x, z + up, w, h)
                    if (k + 2 * n) % 5 == 0:
                        cooler(s, x, z + 0.50)
            things.fallen_plaster(s, way * 2.0, 1.75, 0.5, 0.42, 6 + way)
            things.fallen_plaster(s, way * -0.7, 7.35, 0.40, 0.30, 3 + way)
            pipe(s, way * 4.35, 0.05)


def pipe(s, x, low):
    """A pipe for the rain of the roof, down all floors."""
    s.tube([(x, -0.06, low), (x, -0.06, HIGH - 0.10), (x, 0.03, HIGH + 0.02)], 0.048, looks.WHITE, -12, 9)
    for z in range(1, 15, 2):
        s.box((x - 0.065, x + 0.065), (-0.115, 0.0), (z, z + 0.03), looks.IRON, 0, 0)


def back(s):
    with s.at(moved(y=BACK, turn=math.pi)):
        small, high = (-3.6, 3.6), (0.60, 0.55)
        holes = [openings.hole(x, z + 1.75, *high) for x in small for z in STOREYS]
        s.wall((-WIDE, WIDE), (0.10, HIGH), (0, 0.16), looks.CREAM, holes, tone=-3)
        s.wall((-WIDE - 0.02, WIDE + 0.02), (0.12, BASE), (-0.02, 0.05), looks.GREY_BASE, round_=0.009)
        for z in STOREYS:
            band(s, (-WIDE - 0.03, WIDE + 0.03), z)
            for x in small:
                openings.room(s, x, z + 1.75, *high, 0.2)
                openings.louvres(s, x, z + 1.79, high[0] - 0.08, high[1] - 0.08, 4)
                ledge(s, x, z + 1.75, high[0])
                s.tube([(x + 0.55, -0.05, z + 0.4), (x + 0.95, -0.05, z + 0.25)], 0.035, looks.WHITE, -12, 8)
        for x in (-2.60, 4.60):
            pipe(s, x, 0.05)
        things.fallen_plaster(s, 0.6, 1.9, 0.9, 0.6, 5)
        things.fallen_plaster(s, -0.8, 7.6, 0.6, 0.7, 8)


def roof(s):
    a, b = (-WIDE - 0.05, WIDE + 0.05), (FRONT - 0.05, BACK + 0.05)
    s.box((a[0] + 0.1, a[1] - 0.1), (b[0] + 0.1, b[1] - 0.1), (HIGH - 0.02, HIGH + 0.12), looks.CEMENT, -5, 0)
    for y in ((b[0], b[0] + 0.16), (b[1] - 0.16, b[1])):
        s.box(a, y, (HIGH - 0.01, PARAPET), looks.CREAM, 0, 0.018, 2)
    for x in ((a[0], a[0] + 0.16), (a[1] - 0.16, a[1])):
        s.box(x, (b[0] + 0.161, b[1] - 0.161), (HIGH - 0.01, PARAPET), looks.CREAM, 0, 0.018, 2)
    top = HIGH + 0.12
    door = (2.4, 3.3, top - 0.01, top + 1.95)
    for place, across, holes in (
        (moved(y=0.55), (1.54, 4.46), [door]),
        (moved(y=3.67, turn=math.pi), (-4.46, -1.54), []),
        (moved(x=4.46, turn=math.pi / 2), (0.71, 3.51), []),
        (moved(x=1.54, turn=-math.pi / 2), (-3.51, -0.71), []),
    ):
        with s.at(place):
            s.wall(across, (top - 0.01, 17.56), (0.0, 0.16), looks.CREAM, holes, round_=0.008)
    s.box((1.50, 4.50), (0.51, 3.71), (17.55, 17.70), looks.CEMENT, 0, 0.014, 2)
    with s.at(moved(2.42, 0.62, top)):
        openings.leaf(s, 0.86, 1.92, looks.STEEL_BLUE)
    for x, y in ((-3.6, 2.4), (-2.1, 2.5)):
        tank(s, x, y, top)
    dish(s, 0.4, -2.9, top + 0.55, 0.42)
    dish(s, -4.9, -2.6, top + 0.50, 0.38)
    s.tube([(4.0, 2.9, 17.69), (4.0, 2.9, 17.84)], 0.02, looks.IRON, 0, 6)
    masses.stack(s, 4.9, -2.4, top, 4, 2, 0.2)
    things.washing(
        s,
        (-4.6, 0.2, top + 1.55),
        (1.52, 0.75, top + 1.55),
        [(0.1 + 0.17 * i, 0.6, 0.55 + 0.1 * (i % 3), CLOTHS[i]) for i in range(5)],
        0.14,
    )
    s.tube([(-4.6, 0.2, top - 0.01), (-4.6, 0.2, top + 1.60)], 0.02, looks.IRON, 0, 6)


def tank(s, x, y, z):
    """A black tank with ribs that keeps water for the hours without pressure."""
    for e in (-0.35, 0.35):
        s.box((x + e - 0.1, x + e + 0.1), (y - 0.5, y + 0.5), (z, z + 0.25), looks.GREY_BLOCK, 0, 0.008)
    with s.at(moved(x, y, z + 0.25)):
        ribs = [(0.55, 0.0)]
        for i in range(5):
            ribs += [(0.55, 0.05 + 0.2 * i), (0.58, 0.09 + 0.2 * i), (0.58, 0.15 + 0.2 * i), (0.55, 0.19 + 0.2 * i)]
        s.turned([*ribs, (0.50, 1.10), (0.24, 1.22), (0.24, 1.28), (0.05, 1.30)], looks.RUBBER, 4, 22)


def build(s):
    ground(s)
    front(s)
    sides(s)
    back(s)
    roof(s)
