"""What people keep in front of their rooms: a tap, cans for water, stools and a line for washing."""

import math

from . import looks, openings, things
from .solid import moved


def tap(s, x, y, slab=(0.45, 0.35), high=1.0):
    """The tap of the yard: a pipe in a small pillar, on a slab with a rim that holds the water."""
    a, b = slab
    s.box((x - a, x + a), (y - b, y + b), (0.0, 0.09), looks.CEMENT, -6, 0.015, 2)
    for p, q in (((-a, a), (-b, -b + 0.07)), ((-a, a), (b - 0.07, b))):
        s.box((x + p[0], x + p[1]), (y + q[0], y + q[1]), (0.08, 0.14), looks.CEMENT, 0, 0.012)
    for p in ((-a, -a + 0.07), (a - 0.07, a)):
        s.box((x + p[0], x + p[1]), (y - b + 0.071, y + b - 0.071), (0.08, 0.14), looks.CEMENT, 4, 0.012)
    s.box((x - 0.075, x + 0.075), (y - 0.02, y + 0.13), (0.08, high - 0.16), looks.CEMENT, 6, 0.018, 2)
    s.tube([(x, y - 0.045, 0.09), (x, y - 0.045, high - 0.05)], 0.017, looks.IRON, 0, 9)
    for c in (0.32, high - 0.26):
        s.box((x - 0.03, x + 0.03), (y - 0.068, y - 0.015), (c, c + 0.02), looks.IRON, 10, 0.003)
    spout = [(x, y - 0.045, high - 0.07), (x, y - 0.13, high - 0.07), (x, y - 0.165, high - 0.09)]
    s.tube([*spout, (x, y - 0.17, high - 0.14)], 0.014, looks.YELLOW, -12, 9)
    s.tube([(x, y - 0.105, high - 0.07), (x, y - 0.105, high - 0.012)], 0.008, looks.IRON, 0, 7)
    s.box((x - 0.04, x + 0.04), (y - 0.112, y - 0.098), (high - 0.018, high), looks.RED, 0, 0.004)
    things.bucket(s, x, y - 0.18, 0.09, looks.BLUE, 0.13, 0.25)


def can(s, x, y, z, look=looks.YELLOW, turn=0.0, size=1.0):
    """A can of 20 litres, which held oil before it held water."""
    q = size
    with s.at(moved(x, y, z, turn=turn)):
        w, d, h = 0.145 * q, 0.095 * q, 0.34 * q

        def ring(a, b, c, shift=0.0):
            e = 0.3 * min(a, b)
            corners = ((-a, -b + e), (-a + e, -b), (a - e, -b), (a, -b + e), (a, b - e), (a - e, b), (-a + e, b))
            return [(p + shift, r, c) for p, r in (*corners, (-a, b - e))]

        s.loft(
            [
                ring(w * 0.93, d * 0.9, 0.0),
                ring(w, d, 0.02 * q),
                ring(w, d, h * 0.46),
                ring(w * 0.97, d * 0.95, h * 0.50),
                ring(w, d, h * 0.54),
                ring(w, d, h - 0.03 * q),
                ring(w * 0.86, d * 0.82, h),
            ],
            look,
        )
        grip = [(-w * 0.55, 0, h - 0.01), (-w * 0.45, 0, h + 0.055 * q), (w * 0.30, 0, h + 0.055 * q)]
        s.tube([*grip, (w * 0.42, 0, h - 0.01)], 0.013 * q, look, -6, 7)
        with s.at(moved(w * 0.70, 0, h - 0.004)):
            s.turned([(0.024 * q, 0), (0.024 * q, 0.028 * q), (0.018 * q, 0.034 * q)], looks.RED, 0, 12)


def stool(s, x, y, z, turn=0.0, look=looks.WOOD, high=0.30):
    """A low stool, on which one cooks and washes."""
    with s.at(moved(x, y, z, turn=turn)):
        s.box((-0.17, 0.17), (-0.12, 0.12), (high - 0.035, high), look, 0, 0.008)
        for way in (-1, 1):
            side = [(-0.10, 0.0), (-0.06, 0.0), (-0.04, 0.06), (0.04, 0.06), (0.06, 0.0), (0.10, 0.0)]
            side += [(0.09, high - 0.034), (-0.09, high - 0.034)]
            s.loft([[(way * 0.13 + e, b, c) for b, c in side] for e in (-0.012, 0.012)], look, -8)
        s.box((-0.117, 0.117), (-0.01, 0.01), (high * 0.45, high * 0.45 + 0.05), look, -10, 0.004)


def line(s, a, b, cloths, high=1.85, sag=0.10):
    """A line with washing between two crooked poles that stand in the ground."""
    for i, (x, y) in enumerate((a, b)):
        lean = 0.03 if i else -0.02
        s.tube([(x, y, 0.003), (x + lean, y + 0.01, high * 0.6), (x, y, high)], 0.042, looks.OLD_WOOD, 0, 9, 0.032)
        s.tube([(x, y, high - 0.10), (x, y, high - 0.075)], 0.044, looks.WHITE, -14, 9)
    things.washing(s, (*a, high - 0.085), (*b, high - 0.085), cloths, sag)


def small_window(s, x, z, w, h, cloth, look=looks.WOOD, rods=5):
    """A window with bars and louvres, plainer than `openings.window`, for a long row of them."""
    openings.room(s, x, z, w, h)
    openings.curtain(s, x, z + 0.04, w - 0.04, h - 0.08, cloth, 0.13, 6, 0.70)
    openings.louvres(s, x, z + 0.06, w - 0.12, h - 0.12, round((h - 0.12) / 0.11))
    openings.frame(s, x, z, w, h, look, 0.055, 0.012)
    openings.sill(s, x, z, w)
    for c in (z + 0.05, z + h / 2, z + h - 0.05):
        s.box(
            (x - w / 2 - 0.03, x + w / 2 + 0.03), (-0.061, -0.049), (c - 0.013, c + 0.013), looks.WHITE_IRON, 0, 0.002
        )
    for i in range(rods):
        e = x - w / 2 + 0.06 + (w - 0.12) * i / (rods - 1)
        s.tube([(e, -0.068, z - 0.01), (e, -0.068, z + h + 0.01)], 0.008, looks.WHITE_IRON, 3, 6)


def entrance(s, x, z, w, h, look, cloth=None, inward=None):
    """The door of a room to rent. `inward` is how far its leaf stands open: without it, the door is shut."""
    deep = 1.3 if inward else 0.3
    openings.room(s, x, z, w, h, deep, looks.INSIDE, floor=looks.FLOOR)
    openings.frame(s, x, z, w, h, looks.WOOD, 0.05, 0.022, foot=False)
    with s.at(moved(x - w / 2 + 0.055, 0.075 if inward else 0.03, z + 0.012, turn=inward or 0.0)):
        openings.leaf(s, w - 0.11, h - 0.065, look)
    if cloth:
        openings.curtain(s, x, z + 0.06, w - 0.12, h - 0.15, cloth, 0.03, 6, 0.72)
    s.box((x - w / 2, x + w / 2), (-0.10, 0.02), (z - 0.02, z + 0.02), looks.CEMENT, -6, 0.006)


def bracket(s, x, out, low, high):
    """A strut from the wall to the edge of a roof."""
    way = math.atan2(high - low, out)
    long = math.hypot(high - low, out)
    with s.at(moved(x, 0.0, low, tilt=-way)):
        s.box((-0.03, 0.03), (-long, 0.0), (-0.03, 0.03), looks.OLD_WOOD, 0, 0.005)
