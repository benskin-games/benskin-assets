"""The pharmacy across from the hospital: a front of glass, a green cross on an arm, and medicine to the ceiling."""

import math

from . import civic, fittings, looks, openings, signs, things
from .bank import glass_leaf
from .grand import GREEN_SIGN, WHITE_WALL
from .solid import moved

WIDE, DEEP, BASE, HIGH = 4.6, 3.9, 0.3, 3.5
GREEN_FOOT = (GREEN_SIGN[0], "plaster")
PACKS = (looks.WHITE, looks.WHITE, looks.GREEN, looks.BLUE, looks.YELLOW, looks.RED, looks.CARDBOARD, looks.ORANGE)


def packs(s, x, y, z, high):
    """Small boxes in rows along a shelf, each with a band of colour."""
    at = x[0]
    while at < x[1] - 0.12:
        wide, tall = s.random.uniform(0.10, 0.24), s.random.uniform(0.45, 0.95) * high
        look = s.random.choice(PACKS)
        for _ in range(s.random.choice((1, 2, 2, 3))):
            if at + wide > x[1]:
                break
            s.box((at, at + wide - 0.008), (y - 0.10, y + 0.10), (z, z + tall), look, 0, 0)
            band = s.random.choice(PACKS)
            low = z + tall * 0.5
            s.box((at + 0.004, at + wide - 0.012), (y - 0.103, y), (low, low + tall * 0.22), band, 0, 0)
            at += wide
        at += 0.02


def inside(s):
    """One room behind the glass and the door: a counter, a scale, and shelves up to the ceiling."""
    a, b, y0, y1, high = -4.05, 4.05, 0.14, 3.4, 3.1
    s.box((a, b), (y0, y1), (BASE - 0.02, BASE + 0.012), looks.CEMENT, 0, 0)
    s.box((a, b), (y1, y1 + 0.04), (BASE, high), WHITE_WALL, 0, 0)
    for x in (a, b - 0.04):
        s.box((x, x + 0.04), (y0, y1), (BASE, high), WHITE_WALL, 0, 0)
    s.box((a, b), (y0, y1), (high, high + 0.04), WHITE_WALL, -8, 0)
    for i in range(6):
        z = BASE + 0.12 + 0.43 * i
        s.box((a + 0.1, b - 0.1), (y1 - 0.34, y1), (z - 0.025, z), looks.WHITE_BOARD, 0, 0)
        packs(s, (a + 0.12, b - 0.12), y1 - 0.2, z, 0.38)
    s.box((-2.9, 1.5), (1.75, 2.25), (BASE, BASE + 0.95), looks.WHITE_BOARD, 0, 0.012)
    s.box((-2.95, 1.55), (1.70, 2.30), (BASE + 0.95, BASE + 1.0), looks.GREEN_PAINT, 0, 0.012)
    s.box((0.4, 0.85), (1.85, 2.1), (BASE + 1.0, BASE + 1.24), looks.GREY, 0, 0.02)
    s.box((0.42, 0.83), (1.80, 1.84), (BASE + 1.12, BASE + 1.40), looks.DARK, 0, 0.008)
    for x in (-2.4, 0.0, 2.6):
        fittings.tube_lamp(s, x, 1.3, high, 1.3)


def window(s):
    """The pane: three glasses in white frames, with a row of goods at its foot."""
    s.box((-3.95, 1.22), (0.02, 0.45), (BASE + 0.5, 0.94), looks.WHITE_BOARD, 0, 0.01)
    packs(s, (-3.8, 1.1), 0.27, 0.94, 0.34)
    for x in (-3.95, -2.22, -0.5, 1.22):
        s.box((x - 0.05, x + 0.05), (-0.06, 0.06), (0.90, 2.92), looks.WHITE_PAINT, 0, 0.008)
    for z in (0.92, 2.88):
        s.box((-3.9, 1.17), (-0.055, 0.055), (z - 0.05, z + 0.05), looks.WHITE_PAINT, 0, 0.008)
    for i, x in enumerate((-3.08, -1.36, 0.36)):
        s.box((x - 0.81, x + 0.81), (-0.004, 0.0), (2.42, 2.82), GREEN_SIGN, 0, 0)
        with s.at(moved(y=-0.004)):
            signs.words(s, ("CONSEILS", "TENSION", "VACCINS")[i], x, 2.62, 0.17, looks.WHITE, 0.0, 0.004)


def entrance(s):
    for x, w in ((1.80, 0.90), (3.62, -0.90)):
        with s.at(moved(x, 0.05, BASE + 0.015, turn=-0.9 if w > 0 else 0.0)):
            glass_leaf(s, w)
    for x in (1.70, 3.72):
        s.box((x - 0.05, x + 0.05), (-0.09, 0.06), (BASE, 3.05), looks.WHITE_PAINT, 0, 0.008)
    openings.roller(s, 2.71, 2.68, 1.9, 0.36)


def cross_on_an_arm(s):
    """It hangs across the pavement, so that riders see it from both ways."""
    x, y, z = WIDE - 0.55, -DEEP - 1.30, HIGH + 1.0
    s.box((x - 0.04, x + 0.04), (y - 0.45, -DEEP - 0.3), (HIGH + 0.06, HIGH + 0.14), looks.IRON, 0, 0.008)
    s.tube([(x, y, HIGH + 0.1), (x, y, HIGH + 0.42)], 0.03, looks.IRON, 0, 8)
    s.tube([(x, -DEEP - 0.35, HIGH + 0.55), (x, y, HIGH + 0.14)], 0.014, looks.IRON, 0, 6)
    with s.at(moved(x, y, z, turn=math.pi / 2)):
        fittings.cross(s, 0, 0.12, 0, 1.45, looks.WHITE_PAINT, None, 0.24)
        for turn in (0.0, math.pi):
            with s.at(moved(turn=turn)):
                fittings.cross(s, 0, -0.12, 0, 1.24, (GREEN_SIGN[0], "plain"), None, 0.02)
                for r in (0.17, 0.34, 0.51):
                    for a, b in ((-r, 0), (r, 0), (0, -r), (0, r)):
                        s.box((a - 0.05, a + 0.05), (-0.150, -0.138), (b - 0.05, b + 0.05), looks.BULB, 0, 0.004)


def build(s):
    with s.at(moved(y=0.90)):
        s.box((-WIDE - 0.3, WIDE + 0.3), (-DEEP - 1.6, DEEP + 0.2), (0.0, BASE), looks.FLOOR, 0, 0.025, 2)
        side = [civic.panes(y, 1.5, 1.2, 1.1, looks.WHITE_PAINT, 2, True) for y in (-1.5, 1.5)]
        back = [
            civic.door(2.0, BASE, 0.95, 2.1, looks.WOOD),
            civic.panes(-1.6, 1.5, 1.4, 1.1, looks.WHITE_PAINT, 2, True),
        ]
        front = [
            civic.Opening(-1.365, 0.92, 5.17, 1.98, window),
            civic.Opening(2.71, BASE, 2.02, 2.72, entrance, True),
        ]
        sides = {"front": front, "left": side, "right": side, "back": back}
        civic.hull(s, (-WIDE, WIDE), (-DEEP, DEEP), (BASE - 0.1, HIGH), WHITE_WALL, sides, GREEN_FOOT, 0.92)
        fittings.terrace(s, (-WIDE - 0.12, WIDE + 0.12), (-DEEP + 0.05, DEEP + 0.12), HIGH + 0.08, 0.20, WHITE_WALL)
        with s.at(moved(y=-DEEP)):
            inside(s)
            s.box((-WIDE - 0.1, WIDE + 0.1), (-0.38, 0.0), (HIGH - 0.45, HIGH + 0.62), GREEN_FOOT, 0, 0.02, 2)
            for z in (HIGH - 0.53, HIGH + 0.60):
                s.box((-WIDE - 0.16, WIDE + 0.16), (-0.44, 0.02), (z, z + 0.10), looks.WHITE_PAINT, 0, 0.015)
            signs.words(s, "PHARMACIE", -0.35, HIGH + 0.10, 0.60, (looks.WHITE[0], "coat"), -0.38, 0.05, 6.4)
            fittings.cross(s, -4.1, -0.38, HIGH + 0.10, 0.62, (looks.WHITE[0], "coat"), None, 0.05)
            signs.sign_small(s, 1.46, 1.5, 0.36, 0.55, looks.WHITE_BOARD, "GARDE\n24H", looks.RED)
            things.fallen_plaster(s, 4.2, 1.5, 0.4, 0.6)
        cross_on_an_arm(s)
        fittings.step(s, 2.7, -DEEP - 1.6, 2.6, BASE, 1)
        things.bench(s, -2.5, -DEEP - 0.84, BASE, 2.2, 0.40, looks.OLD_WOOD)
        things.plant(s, -4.3, -DEEP - 0.9, BASE, 1.1)
        with s.at(moved(x=WIDE, turn=math.pi / 2)):
            fittings.cooler(s, 0.0, 2.55, 1.6)
        with s.at(moved(y=DEEP, turn=math.pi)):
            fittings.cooler(s, -3.4, 2.4, 1.4)
            fittings.drain(s, WIDE - 0.2, BASE, HIGH)
            things.meter(s, 3.3, 1.4, 0.4)
