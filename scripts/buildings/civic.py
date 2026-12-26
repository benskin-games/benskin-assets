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


def hull(s, x, y, z, look, sides, foot=None, base=0.9):
    """Four walls with their openings. `sides` holds the openings of front, back, left and right.

    `foot` is the look of a painted band up to the height `base`.
    """
    for name in ("front", "back", "left", "right"):
        place, ends = side(name, x, y)
        # The walls of the ends stand between the other two.
        inset = THICK - 0.01 if name in ("left", "right") else 0.0
        found = sides.get(name, ())
        with s.at(place):
            pierced_wall(s, (ends[0] + inset, ends[1] - inset), z, look, found)
            if foot:
                out = 0.052 if inset else -0.02
                holes = [(o.x - o.wide / 2, o.x + o.wide / 2, z[0], base + 0.5) for o in found if o.foot]
                across, low = (ends[0] + out, ends[1] - out), (z[0] + 0.01, base)
                s.wall(across, low, (-0.024, 0.05), foot, holes, round_=softness(across, low, holes, 0.011))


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
                    s.box((-e, e), (-0.003, 0.003), (-high * 0.60, high * 0.60), looks.GLASS, s.random.uniform(-7, 9), 0)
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
                    at = moved(x - w / 2 + across * (i + 0.5), 0.05, z + up * (j + 0.5), roll=way * math.atan2(across, up))
                    with s.at(at):
                        s.box((-0.014, 0.014), (-0.026, 0.06 + way * 0.004), (-long, long), look, tone, 0)

    return Opening(x, z, w, h, draw, foot)


def cooler(s, x, z, fall=1.1):
    """The outer half of an air cooler on its brackets, with the water that runs down below it."""
    for e in (x - 0.27, x + 0.27):
        s.box((e - 0.015, e + 0.015), (-0.31, 0.0), (z - 0.035, z - 0.002), looks.IRON, 0, 0)
        s.tube([(e, -0.28, z - 0.03), (e, -0.01, z - 0.28)], 0.010, looks.IRON, 0, 4)
    s.box((x - 0.40, x + 0.40), (-0.29, -0.05), (z, z + 0.54), looks.WHITE, -4, 0.018)
    with s.at(moved(x - 0.10, -0.292, z + 0.27, tilt=math.pi / 2)):
        s.turned([(0.215, -0.004), (0.215, 0.004)], looks.DARK, 0, 12)
        s.turned([(0.05, 0.0), (0.045, 0.012)], looks.WHITE, -8, 6)
    for r in (0.13, 0.215):
        openings.ring(s, x - 0.10, -0.303, z + 0.27, r, 0.006, looks.WHITE, 12)
    for i in range(5):
        s.box((x + 0.20, x + 0.36), (-0.296, -0.286), (z + 0.09 + 0.08 * i, z + 0.11 + 0.08 * i), looks.DARK, 0, 0)
    s.tube([(x + 0.40, -0.15, z + 0.12), (x + 0.49, -0.12, z + 0.10), (x + 0.49, -0.03, z - fall)], 0.013, looks.WHITE, -14, 5)


def drain(s, x, low, high, look=looks.WHITE, r=0.055, y=-0.09):
    """A pipe for the rain down a wall, with its clamps and a foot that throws the water out."""
    s.tube([(x, y, high), (x, y, low + 0.22), (x, y - 0.12, low + 0.09)], r, look, -10, 8)
    count = max(2, round((high - low) / 1.6))
    for i in range(count):
        c = low + 0.5 + (high - low - 0.7) * i / (count - 1)
        s.box((x - r - 0.03, x + r + 0.03), (y - r - 0.008, 0.0), (c, c + 0.03), looks.IRON, 0, 0)


def cross(s, x, y, z, size, look, rim=None, deep=0.12):
    """A cross with four equal arms, of which a rim can stand around."""
    arm = size / 6

    def shape(grow):
        a, b = size / 2 + grow, arm + grow
        points = ((-b, -a), (b, -a), (b, -b), (a, -b), (a, b), (b, b), (b, a), (-b, a), (-b, b), (-a, b), (-a, -b), (-b, -b))
        return [(x + p, z + q) for p, q in points]

    if rim:
        s.plate(shape(0.07 * size), (y - deep * 0.6, y + 0.01), rim)
    s.plate(shape(0.0), (y - deep, y + 0.008), look)


def tank(s, x, y, z, r=0.92, h=1.7, look=looks.RUBBER, sides=24):
    """A tank for water of black plastic, with ribs, a lid and its pipe."""
    with s.at(moved(x, y, z)):
        line = [(r * 0.97, 0.0), (r, 0.05)]
        for i in range(1, 5):
            c = h * i / 5
            line += [(r, c - 0.07), (r * 0.965, c - 0.03), (r * 0.965, c + 0.03), (r, c + 0.07)]
        line += [(r, h * 0.93), (r * 0.86, h), (r * 0.36, h * 1.08), (r * 0.34, h * 1.09)]
        s.turned(line, look, 6, sides)
        s.turned([(r * 0.31, h * 1.08), (r * 0.33, h * 1.09), (r * 0.33, h * 1.14), (r * 0.27, h * 1.16)], look, 14, 16)
        s.tube([(r * 0.98, 0, 0.16), (r + 0.16, 0, 0.16), (r + 0.18, 0, 0.0)], 0.025, looks.WHITE, -10, 6)


def step(s, x, y, w, h, count=2, deep=0.32, look=looks.CEMENT):
    """Steps in front of a floor that is h high. Their back touches y."""
    for i in range(count):
        high = h * (i + 1) / (count + 1)
        s.box((x - w / 2, x + w / 2), (y - deep * (count - i), y - deep * (count - i - 1) + 0.02), (0.0, high), look, 3 * i, 0.018)


def post(s, x, y, z, half, look, foot=None, base=1.0, cap=True):
    """A square post of concrete, with a painted foot and a head."""
    low, high = z
    s.box((x - half, x + half), (y - half, y + half), (low, high), look, 0, 0.022)
    if foot:
        e = half + 0.022
        s.box((x - e, x + e), (y - e, y + e), (low + 0.004, low + base), foot, 0, 0.014)
    if cap:
        e = half + 0.045
        s.box((x - e, x + e), (y - e, y + e), (high - 0.12, high - 0.003), look, 4, 0.014)


def handrail(s, points, look=looks.IRON, high=0.95, every=1.6, rows=(0.5, 1.0), r=0.022):
    """A rail of pipes along the points of its foot."""
    for a, b in zip(points, points[1:]):
        long = math.dist(a, b)
        count = max(1, round(long / every))
        for i in range(count + (b == points[-1])):
            p = [m + (n - m) * i / count for m, n in zip(a, b)]
            s.tube([(p[0], p[1], p[2] - 0.01), (p[0], p[1], p[2] + high)], r * 0.8, look, 0, 6)
        for row in rows:
            s.tube([(*a[:2], a[2] + high * row), (*b[:2], b[2] + high * row)], r, look, 3, 6)


def bench(s, x, y, z, w=2.0, look=looks.CEMENT):
    """A bench of concrete."""
    s.box((x - w / 2, x + w / 2), (y - 0.20, y + 0.20), (z + 0.36, z + 0.45), look, 5, 0.018, 2)
    for e in (x - w / 2 + 0.25, x + w / 2 - 0.25):
        s.box((e - 0.09, e + 0.09), (y - 0.15, y + 0.15), (z, z + 0.365), look, -5, 0.012)


def papers(s, x, z, count=4):
    """Notes that somebody pasted on a wall."""
    for _ in range(count):
        with s.at(moved(x + s.random.uniform(-0.35, 0.35), -0.002, z + s.random.uniform(-0.25, 0.25), roll=s.random.uniform(-0.12, 0.12))):
            w, h = s.random.choice(((0.21, 0.30), (0.15, 0.21), (0.30, 0.42)))
            s.box((-w / 2, w / 2), (-0.003 - s.random.uniform(0, 0.004), 0.01), (0, h), s.random.choice((looks.WHITE, looks.YELLOW, looks.WHITE)), 0, 0)
            for i in range(4):
                e = w / 2 - 0.02
                s.box((-e, e * s.random.uniform(0.2, 1.0)), (-0.009, 0.005), (h * (0.2 + 0.17 * i), h * (0.2 + 0.17 * i) + 0.012), looks.DARK, 0, 0)


def tube_lamp(s, x, y, z, w=1.2):
    """A lamp of one glass tube below a ceiling at z."""
    s.box((x - w / 2, x + w / 2), (y - 0.04, y + 0.04), (z - 0.05, z), looks.WHITE, 0, 0)
    s.tube([(x - w / 2 + 0.03, y, z - 0.075), (x + w / 2 - 0.03, y, z - 0.075)], 0.018, looks.BULB, 0, 6)


def terrace(s, x, y, z, high, look, inside=looks.CEMENT, thick=0.16, out=0.05):
    """A flat roof between low walls. The floor lies at z, and the walls reach to z + high under a cap of cement."""
    s.box((x[0] + 0.05, x[1] - 0.05), (y[0] + 0.05, y[1] - 0.05), (z - 0.14, z), looks.FLOOR, 0, 0)
    for name in ("front", "back", "left", "right"):
        place, ends = side(name, x, y)
        inset = thick if name in ("left", "right") else -out
        a, b = ends[0] + inset, ends[1] - inset
        with s.at(place):
            s.box((a, b), (-out, thick - 0.04), (z - 0.06, z + high), look, 0, 0.02)
            s.box((a + 0.01, b - 0.01), (thick - 0.05, thick), (z - 0.05, z + high - 0.01), inside, 0, 0)
            pieces = max(1, round((b - a) / 2.4))
            for i in range(pieces):
                c, d = a + (b - a) * i / pieces, a + (b - a) * (i + 1) / pieces
                tall = s.random.uniform(-0.004, 0.004)
                s.box((c, d - 0.005), (-out - 0.035, thick + 0.03), (z + high - 0.005, z + high + 0.055 + tall), looks.CEMENT, 0, 0.014)


def rebar(s, x, y, z, high=0.7):
    """Rods of steel that wait for a next floor."""
    for i in range(4):
        a, b = x + 0.09 * (-1) ** i, y + 0.09 * (-1) ** (i // 2)
        lean = s.random.uniform(-0.05, 0.05)
        s.tube([(a, b, z - 0.05), (a + lean * 0.3, b, z + high * 0.6), (a + lean, b + lean, z + high)], 0.009, looks.IRON, 8, 5)


def band(s, x, y, z, look, out=0.06, round_=0.016):
    """A band around four walls between two heights."""
    for name in ("front", "back", "left", "right"):
        place, ends = side(name, x, y)
        inset = 0.02 if name in ("left", "right") else -out
        with s.at(place):
            s.box((ends[0] + inset, ends[1] - inset), (-out, 0.03), z, look, 0, round_)


GOODS = (looks.RED, looks.BLUE, looks.YELLOW, looks.GREEN, looks.WHITE, looks.CARDBOARD, looks.ORANGE)


def stock(s, x, y, z, high=0.5):
    """Boxes of all colours along a shelf. They cost little, so they are for shops that one sees from the road."""
    at = x[0]
    while at < x[1] - 0.14:
        wide, tall = s.random.uniform(0.30, 0.60) * high * 2, s.random.uniform(0.4, 1.0) * high
        front = y - 0.16 + s.random.uniform(0, 0.08)
        s.box((at, min(at + wide, x[1])), (front, y + 0.14), (z, z + tall), s.random.choice(GOODS), 0, 0)
        at += wide + 0.012
