"""The bank of the main road: a porch on four posts, a door of glass, a cash machine and offices upstairs."""

import math

from . import civic, fittings, looks, openings, signs, things, two_storey
from .solid import moved

X, Y, FLOOR, HIGH = (-4.5, 4.5), (-2.6, 4.36), 0.30, 7.0
PORCH = (-3.95, -2.55, 3.60, 4.35)
SIDE = [(y, z) for y in (-0.9, 2.7) for z in (1.25, 4.95)]


def ground(s):
    s.box((-4.7, 4.7), (-4.1, 4.5), (0.0, FLOOR), looks.FLOOR, 0, 0.025, 2)
    s.box((-1.8, 1.8), (-4.5, -4.05), (0.0, 0.15), looks.FLOOR, -5, 0.02, 2)
    for i in range(8):
        for j in range(3):
            a, b = -4.6 + 1.15 * i, -4.02 + 0.47 * j
            tone = -7 if (i + j) % 2 else 5
            s.box(
                (a + 0.006, a + 1.144), (b + 0.006, b + 0.464), (FLOOR - 0.01, FLOOR + 0.008), looks.CEMENT, tone, 0.003
            )


def hall(s):
    """The hall behind the door: a counter with a pane, and two chairs that wait."""
    openings.room(s, 0, FLOOR, 2.70, 2.60, 2.3, looks.INSIDE, floor=looks.FLOOR)
    s.box((-1.30, 1.30), (1.55, 1.95), (FLOOR, 1.35), looks.WOOD, 0, 0.012)
    s.box((-1.34, 1.34), (1.48, 1.99), (1.35, 1.41), looks.WHITE, -4, 0.01)
    s.box((-1.30, 1.30), (1.72, 1.735), (1.55, 2.25), looks.GLASS, 6, 0)
    for x in (-1.28, -0.43, 0.43, 1.28):
        s.box((x - 0.025, x + 0.025), (1.70, 1.76), (1.40, 2.32), looks.WHITE_PAINT, 0, 0)
    fittings.tube_lamp(s, 0, 1.0, 2.86)


def glass_leaf(s, w):
    """One leaf of the door, all of glass in a frame of steel. Its hinge is at x = 0."""
    a, b = sorted((0, w))
    s.box((a + 0.04, b - 0.04), (-0.005, 0.005), (0.10, 2.38), looks.GLASS, 4, 0)
    for c, d in ((a, a + 0.055), (b - 0.055, b)):
        s.box((c, d), (-0.022, 0.022), (0, 2.42), looks.WHITE_PAINT, 0, 0.005)
    for c, d in ((0.0, 0.14), (1.02, 1.08), (2.34, 2.42)):
        s.box((a + 0.05, b - 0.05), (-0.020, 0.020), (c, d), looks.WHITE_PAINT, -5, 0.005)
    e = w - math.copysign(0.11, w)
    s.tube([(e, -0.01, 0.92), (e, -0.07, 0.94), (e, -0.07, 1.46), (e, -0.01, 1.48)], 0.013, looks.WHITE_IRON, 0, 7)


def entrance(s):
    hall(s)
    civic.frame(s, 0, FLOOR, 2.70, 2.60, looks.BLUE_PAINT, 0.07, (-0.04, 0.11), foot=False)
    for x, w, turn in ((-1.27, 0.63, 0), (-0.63, 0.63, 0), (1.27, -0.63, 1.05), (0.64, -0.63, 0)):
        with s.at(moved(x, 0.03 if not turn else 0.0, FLOOR + 0.015, turn=turn)):
            glass_leaf(s, w)
    s.box((-0.62, 0.62), (-0.75, -0.12), (FLOOR, FLOOR + 0.025), looks.RUBBER, 4, 0.008)


def machine(s, x):
    """The cash machine in its blue case, with a small roof of glass over the screen."""
    s.box((x - 0.5, x + 0.5), (-0.30, 0.0), (FLOOR, 2.40), looks.BLUE_PAINT, 0, 0.03, 2)
    s.box((x - 0.42, x + 0.42), (-0.315, -0.29), (2.04, 2.32), looks.YELLOW_PAINT, 0, 0.008)
    signs.words(s, "24H / 24", x, 2.18, 0.13, looks.BLUE, -0.316, most=0.7)
    s.box((x - 0.40, x + 0.40), (-0.312, -0.29), (1.42, 1.98), looks.WHITE_IRON, -14, 0.01)
    s.box((x - 0.31, x + 0.06), (-0.322, -0.30), (1.50, 1.88), looks.GLASS, 6, 0.006)
    for i in range(4):
        s.box((x + 0.09, x + 0.13), (-0.324, -0.30), (1.53 + 0.09 * i, 1.57 + 0.09 * i), looks.DARK, 0, 0.003)
    s.box((x + 0.17, x + 0.36), (-0.330, -0.30), (1.72, 1.80), looks.DARK, 0, 0.004)
    s.box((x + 0.17, x + 0.36), (-0.330, -0.30), (1.54, 1.62), looks.GREEN, 0, 0.004)
    line = [(-0.29, 1.12), (-0.46, 1.12), (-0.47, 1.18), (-0.29, 1.32)]
    s.loft([[(e, y, z) for y, z in line] for e in (x - 0.40, x + 0.40)], looks.WHITE_IRON, -10)
    for i in range(12):
        with s.at(moved(x - 0.12 + 0.08 * (i % 3), -0.435 + 0.045 * (i // 3), 1.192 + 0.034 * (i // 3), tilt=0.62)):
            s.box((-0.030, 0.030), (-0.017, 0.017), (0.0, 0.016), looks.WHITE, -12, 0.003)
    s.box((x - 0.28, x + 0.28), (-0.322, -0.28), (0.86, 1.00), looks.DARK, 0, 0.004)
    for way in (-1, 1):
        s.box((x + way * 0.47 - 0.02, x + way * 0.47 + 0.02), (-0.56, -0.28), (1.10, 2.36), looks.BLUE_PAINT, -10, 0.01)
    things.crate(s, x - 0.86, -0.32, FLOOR + 0.008, looks.RED)


def front(s):
    windows = [
        civic.panes(x, 4.88, 1.54, 1.54, looks.BLUE_PAINT, 3, cloth=c, across=1)
        for x, c in zip((-3.3, -1.1, 1.1, 3.3), (looks.PALE_CLOTH, None, looks.PALE_CLOTH, looks.PALE_CLOTH))
    ]
    door = civic.Opening(0, FLOOR, 2.70, 2.60, entrance, True)
    return [door, civic.panes(-3.1, 1.17, 1.40, 1.56, looks.BLUE_PAINT, 2, True, looks.PALE_CLOTH), *windows]


def sides(turned):
    return [
        civic.blades(y * turned, z, 1.24, 1.34, barred=z < 2, cloth=looks.PALE_CLOTH if y > 0 else None)
        for y, z in SIDE
    ]


def back():
    small = [civic.blades(x, 5.2, 0.8, 0.8, sill=looks.CEMENT) for x in (-3.2, 0.4)]
    return [
        civic.door(2.9, FLOOR, 0.95, 2.1, looks.STEEL_BLUE, looks.STEEL_BLUE),
        civic.blades(-2.9, 1.3, 1.1, 1.0, barred=True),
        civic.blades(0.2, 1.3, 1.1, 1.0, barred=True),
        civic.panes(2.9, 4.8, 1.2, 1.3, looks.BLUE_PAINT, cloth=looks.PALE_CLOTH),
        *small,
    ]


def porch(s):
    y0, y1, z0, z1 = PORCH
    s.box((-4.55, 4.55), (y0 + 0.06, y1), (z0, z1 - 0.10), looks.CEMENT, 0, 0.012)
    s.box((-4.55, 4.55), (y0, y0 + 0.09), (z0 - 0.04, z1), looks.BLUE_BASE, 0, 0.02, 2)
    for way in (-1, 1):
        s.box(
            sorted((way * 4.47, way * 4.56)),
            (y0 + 0.07, y1 + 0.02),
            (z0 - 0.036, z1 - 0.004),
            looks.BLUE_BASE,
            -4,
            0.02,
            2,
        )
    for x in (-4.2, -2.0, 2.0, 4.2):
        fittings.post(s, x, -3.53, (FLOOR - 0.01, z0 + 0.02), 0.20, looks.CREAM, looks.BLUE_BASE, 0.75)
    with s.at(moved(y=y0)):
        signs.sign(s, 0, z0 + 0.09, 6.0, 0.52, looks.WHITE_BOARD, "BANQUE DU VIRAGE", looks.BLUE, looks.BLUE_PAINT)
        with s.at(moved(-2.72, -0.03, z0 + 0.35, tilt=math.pi / 2)):
            s.turned([(0.17, -0.005), (0.17, 0.012)], looks.YELLOW, 0, 20)
            s.turned([(0.09, 0.0), (0.09, 0.020)], looks.BLUE, 0, 16)
    for x in (-3.1, 0, 3.1):
        fittings.tube_lamp(s, x, -3.2, z0)
    for x in (-3.95, 3.95):
        s.tube([(x, y0 + 0.05, z0 + 0.16), (x, y0 - 0.20, z0 + 0.12)], 0.03, looks.WHITE, -14, 7)


def roof(s):
    fittings.terrace(s, X, Y, 7.06, 0.44, looks.BLUE_BASE)
    # The hut over the stairs, with its door, and the tank on its stand.
    hut_x, hut_y = (1.6, 3.4), (1.5, 3.3)
    hut = civic.door(2.5, 7.08, 0.8, 1.2, looks.STEEL_BLUE, looks.STEEL_BLUE)
    civic.hull(s, hut_x, hut_y, (7.03, 8.50), looks.CREAM, {"front": [hut]})
    s.box((1.45, 3.55), (1.35, 3.45), (8.48, 8.60), looks.CEMENT, 0, 0.015)
    for x in (-3.5, -2.5):
        s.box((x - 0.09, x + 0.09), (1.7, 2.9), (7.05, 7.25), looks.GREY_BLOCK, 0, 0.012)
    fittings.tank(s, -3.0, 2.3, 7.25, 0.60, 0.80)
    two_storey.dish(s, 0.2, 3.0, 7.75, 0.42)
    s.tube([(0.2, 3.02, 7.03), (0.2, 3.02, 7.60)], 0.022, looks.IRON, 0, 7)
    for x, y in ((-0.8, -1.4), (0.5, -1.2)):
        two = moved(x, y, 6.98)
        with s.at(two):
            fittings.cooler(s, 0, 0.12, 0.05)


def build(s):
    ground(s)
    walls = {"front": front(s), "back": back(), "left": sides(-1), "right": sides(1)}
    civic.hull(s, X, Y, (0.28, HIGH), looks.CREAM, walls, looks.GREY_WALL, 0.95)
    fittings.band(s, X, Y, (4.42, 4.56), looks.CREAM)
    with s.at(moved(y=Y[0])):
        machine(s, 3.1)
        things.lamp(s, 1.62, 2.75)
        fittings.papers(s, -1.86, 1.7, 5)
        things.fallen_plaster(s, -2.2, 6.55, 0.42, 0.26)
        for x in (-2.2, 2.2):
            fittings.drain(s, x, 4.36, 7.05)
    porch(s)
    for name, spots in (
        ("left", ((0.0, 3.6), (0.2, 6.2))),
        ("right", ((-0.3, 3.4), (0.35, 6.1))),
        ("back", ((-1.4, 3.3), (1.4, 5.6), (-1.6, 5.9))),
    ):
        place, ends = civic.side(name, X, Y)
        with s.at(place):
            for x, z in spots:
                fittings.cooler(s, x + (ends[0] + ends[1]) / 2, z)
            fittings.drain(s, ends[0] + 0.35, 0.3, 7.1)
            things.fallen_plaster(s, ends[1] - 0.75, 3.7, 0.7, 0.45)
            things.fallen_plaster(s, ends[0] + 1.0, 1.25, 0.5, 0.35)
    with s.at(civic.side("back", X, Y)[0]):
        things.lamp(s, 2.2, 2.35)
        things.meter(s, 1.5, 1.35)
    roof(s)
    things.plant(s, -1.75, -3.0, FLOOR + 0.008, 1.0)
    things.plant(s, 1.72, -3.0, FLOOR + 0.008, 1.05)
    s.tube([(-1.15, 0.0 + 4.0, 7.05), (-1.15, 4.0, 7.95)], 0.02, looks.IRON, 0, 6)
