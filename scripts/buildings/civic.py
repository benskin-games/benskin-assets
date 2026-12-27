"""The pieces of large buildings: walls with many openings, and openings that cost few triangles.

An opening is made by a function of this file. `hull` cuts its hole and then draws it. In what draws,
the wall stands at y = 0 and looks towards -y.
"""

import math
from dataclasses import dataclass
from typing import Callable

from . import looks, openings
from .solid import moved

THICK = 0.16


@dataclass
class Opening:
    """A hole in a wall: x is its middle, z its foot. `foot` cuts the painted foot of the wall too."""

    x: float
    z: float
    wide: float
    high: float
    draw: Callable
    foot: bool = False

    def hole(self):
        """Its edges. That of a door reaches down to the foot of the wall."""
        low = self.z - 0.3 if self.foot else self.z
        return (self.x - self.wide / 2, self.x + self.wide / 2, low, self.z + self.high)


def side(name, x, y):
    """The place of one side of a building between two values of x and two of y, and its ends."""
    if name == "front":
        return moved(y=y[0]), x
    if name == "back":
        return moved(y=y[1], turn=math.pi), (-x[1], -x[0])
    if name == "left":
        return moved(x=x[0], turn=-math.pi / 2), (-y[1], -y[0])
    return moved(x=x[1], turn=math.pi / 2), y


def pierced_wall(s, ends, z, look, found=(), depth=(0, THICK), more=(), steps=2):
    """A wall with its openings. `more` holds the edges of holes that somebody else fills."""
    holes = [*(one.hole() for one in found), *more]
    s.wall(ends, z, depth, look, holes, round_=softness(ends, z, holes, 0.018), steps=steps)
    for one in found:
        one.draw(s)


def softness(ends, z, holes, most):
    """How round the edges of a wall can be: two of its lines may lie close to each other."""
    lines = [
        sorted({round(min(max(e, a), b), 3) for e in (a, b, *(h[i] for h in holes for i in pair))})
        for (a, b), pair in ((ends, (0, 1)), (z, (2, 3)))
    ]
    return min(most, 0.45 * min(q - p for line in lines for p, q in zip(line, line[1:])))


def hull(s, x, y, z, look, sides, foot=None, base=0.9, steps=2):
    """Four walls with their openings. `sides` holds the openings of front, back, left and right.

    `foot` is the look of a painted band up to the height `base`. A wall with many openings takes one of `steps`.
    """
    for name in ("front", "back", "left", "right"):
        place, ends = side(name, x, y)
        # The walls of the ends stand between the other two.
        inset = THICK - 0.01 if name in ("left", "right") else 0.0
        found = sides.get(name, ())
        with s.at(place):
            pierced_wall(s, (ends[0] + inset, ends[1] - inset), z, look, found, steps=steps)
            if foot:
                out = 0.052 if inset else -0.02
                holes = [(o.x - o.wide / 2, o.x + o.wide / 2, z[0], base + 0.5) for o in found if o.foot]
                across, low = (ends[0] + out, ends[1] - out), (z[0] + 0.01, base)
                s.wall(
                    across, low, (-0.024, 0.05), foot, holes, round_=softness(across, low, holes, 0.011), steps=steps
                )


def dark(s, x, z, w, h, deep=0.35):
    """The dark behind a hole. Behind a shut window it is only a plate."""
    if deep > 0.35:
        openings.room(s, x, z, w, h, deep)
    else:
        a, b = w / 2 + 0.03, h + 0.03
        s.box((x - a, x + a), (THICK - 0.01, THICK + 0.02), (z - 0.03, z + b), looks.DARK, 0, 0)


def frame(s, x, z, w, h, look, wide=0.055, y=(-0.012, 0.09), bars=(), foot=True):
    """A flat frame. `bars` are upright pieces, as shares of the width."""
    a, b = x - w / 2, x + w / 2
    for p in (a, b - wide):
        s.box((p, p + wide), y, (z, z + h), look, 0, 0)
    for q in (z, z + h - wide) if foot else (z + h - wide,):
        s.box((a + wide, b - wide), (y[0] + 0.002, y[1]), (q, q + wide), look, -4, 0)
    for share in bars:
        p = a + w * share
        s.box((p - wide * 0.4, p + wide * 0.4), (y[0] + 0.006, y[1] - 0.01), (z + 0.003, z + h - 0.003), look, 3, 0)


def ledge(s, x, z, w, look=looks.CEMENT, out=0.10, high=0.07):
    """A sill that slopes."""
    a, b = x - w / 2 - 0.08, x + w / 2 + 0.08
    line = [(0.03, z), (-out, z - 0.025), (-out, z - high), (0.03, z - high)]
    s.loft([[(e, y, c) for y, c in line] for e in (a, b)], look, 4)


def rods(s, x, z, w, h, look=looks.IRON, y=-0.045, every=0.14):
    """Plain bars against thieves."""
    count = round(w / every)
    for i in range(count):
        e = x - w / 2 + w * (i + 0.5) / count
        s.tube([(e, y, z - 0.03), (e, y, z + h + 0.03)], 0.008, look, 0, 4)
    for c in (z + h * 0.12, z + h * 0.5, z + h * 0.88):
        s.box((x - w / 2 - 0.05, x + w / 2 + 0.05), (y - 0.004, y + 0.013), (c - 0.012, c + 0.012), look, 0, 0)


def blades(x, z, w, h, look=looks.WHITE_PAINT, barred=False, cloth=None, sill=looks.CEMENT, step=0.125):
    """A window of glass blades. Some stand open and some are gone."""

    def draw(s):
        dark(s, x, z, w, h)
        count = max(2, round((h - 0.1) / step))
        high = (h - 0.1) / count
        parts = 2 if w > 1.05 else 1
        wide = (w - 0.11) / parts
        if cloth:
            openings.curtain(s, x, z + 0.04, w - 0.06, h - 0.07, cloth, 0.13, 5, s.random.uniform(0.45, 0.95))
        for part in range(parts):
            open_ = s.random.choice((0.25, 0.45, 0.45, 0.85))
            middle = x - w / 2 + 0.055 + wide * (part + 0.5)
            for i in range(count):
                if s.random.random() < 0.03:
                    continue
                with s.at(moved(middle, 0.045, z + 0.05 + high * (i + 0.5), tilt=-open_ - s.random.uniform(0, 0.06))):
                    e = wide / 2 - 0.022
                    s.box(
                        (-e, e), (-0.003, 0.003), (-high * 0.60, high * 0.60), looks.GLASS, s.random.uniform(-7, 9), 0
                    )
        frame(s, x, z, w, h, look, 0.05, bars=(0.5,) if parts == 2 else ())
        ledge(s, x, z, w, sill)
        if barred:
            rods(s, x, z, w, h)

    return Opening(x, z, w, h, draw)


def panes(x, z, w, h, look=looks.WHITE_PAINT, count=2, barred=False, cloth=None, sill=looks.CEMENT, across=0):
    """A window of whole panes, each a little out of line. `across` divides their height."""

    def draw(s):
        dark(s, x, z, w, h)
        if cloth:
            openings.curtain(s, x, z + 0.04, w - 0.06, h - 0.07, cloth, 0.13, 5, s.random.uniform(0.4, 0.95))
        a, step = x - w / 2 + 0.045, (w - 0.09) / count
        for i in range(count):
            y = 0.045 + 0.016 * (i % 2)
            s.box((a + step * i, a + step * (i + 1)), (y, y + 0.006), (z + 0.04, z + h - 0.04), looks.GLASS, 0, 0)
        frame(s, x, z, w, h, look, 0.055, bars=[i / count for i in range(1, count)])
        for i in range(across):
            c = z + h * (i + 1) / (across + 1)
            s.box((x - w / 2 + 0.05, x + w / 2 - 0.05), (0.0, 0.075), (c - 0.02, c + 0.02), look, 2, 0)
        if sill:
            ledge(s, x, z, w, sill)
        if barred:
            rods(s, x, z, w, h)

    return Opening(x, z, w, h, draw)


def door(x, z, w, h, look, rim=looks.WHITE_PAINT, open_=0.0, leaves=1, inside=None, simple=False):
    """A door in its frame. `open_` turns its leaves outwards, and `inside` draws what one sees then.

    A `simple` leaf costs a fifth of the triangles: it is for doors high above the street.
    """

    def draw(s):
        if inside:
            inside(s)
        else:
            dark(s, x, z, w, h, 0.9 if open_ else 0.3)
        frame(s, x, z, w, h, rim, 0.06, (-0.03, 0.10), foot=False)
        wide = (w - 0.13) / leaves
        for way in (1, -1)[:leaves]:
            with s.at(moved(x - way * (w / 2 - 0.065), 0.0 if open_ else 0.025, z + 0.012, turn=-way * open_)):
                (flat_leaf if simple else openings.leaf)(s, way * (wide - 0.004), h - 0.085, look)

    return Opening(x, z, w, h, draw, True)


def flat_leaf(s, w, h, look):
    """A door of two sunk panels and a handle."""
    a, b = sorted((0, w))
    s.box((a, b), (-0.008, 0.015), (0, h), look, -6, 0)
    for c, d in ((a, a + 0.11), (b - 0.11, b)):
        s.box((c, d), (-0.024, 0.0), (0, h), look, 0, 0)
    for c, d in ((0, 0.16), (h * 0.42, h * 0.42 + 0.12), (h - 0.12, h)):
        s.box((a + 0.11, b - 0.11), (-0.022, 0.0), (c, d), look, 2, 0)
    e = w - math.copysign(0.06, w)
    s.box((e - 0.02, e + 0.02), (-0.05, -0.02), (h * 0.46, h * 0.46 + 0.14), looks.IRON, 0, 0)


def pierced(x, z, w, h, cols, rows, look=looks.CEMENT, foot=False):
    """A field of hollow blocks that let the air through, each with a cross in it."""

    def draw(s):
        s.box((x - w / 2 - 0.02, x + w / 2 + 0.02), (0.17, 0.19), (z - 0.02, z + h + 0.02), looks.DARK, 0, 0)
        across, up = w / cols, h / rows
        for i in range(cols + 1):
            e = x - w / 2 + across * i
            s.box((e - 0.02, e + 0.02), (0.012, 0.15), (z, z + h), look, s.random.uniform(-4, 4), 0)
        for j in range(rows + 1):
            c = z + up * j
            s.box((x - w / 2, x + w / 2), (0.016, 0.146), (c - 0.02, c + 0.02), look, s.random.uniform(-4, 4), 0)
        long = math.hypot(across, up) / 2 - 0.01
        for i in range(cols):
            for j in range(rows):
                tone = s.random.uniform(-10, 6)
                for way in (-1, 1):
                    at = moved(
                        x - w / 2 + across * (i + 0.5), 0.05, z + up * (j + 0.5), roll=way * math.atan2(across, up)
                    )
                    with s.at(at):
                        s.box((-0.014, 0.014), (-0.026, 0.06 + way * 0.004), (-long, long), look, tone, 0)

    return Opening(x, z, w, h, draw, foot)
