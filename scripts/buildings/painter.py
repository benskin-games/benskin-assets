"""What a sign painter needs: outlines, coats of paint, boards, posts, nails and bolts. The front is at -y."""

import math

from . import looks
from .site import heap
from .solid import mixed, moved

WHITE_COAT = (looks.WHITE_PAINT[0], "coat")
RED_COAT = (looks.RED_PAINT[0], "coat")
BLUE_COAT = (looks.BLUE_PAINT[0], "coat")
YELLOW_COAT = (looks.YELLOW_PAINT[0], "coat")
GREEN_COAT = (looks.GREEN_PAINT[0], "coat")
RUST_COAT = (looks.RUST_PAINT[0], "coat")
BLACK_PAINT = (mixed(charcoal=0.88, asphalt=0.12), "coat")
EARTH = (mixed(laterite=0.62, laterite_dust=0.38), "earth")
GALVANISED = (mixed(sheet_metal=0.86, asphalt=0.14), "steel")


def soft(outline, steps=4):
    """A closed outline with its corners rounded, as a brush does it."""
    found, n = [], len(outline)
    for i in range(n):
        a, b, c, d = (outline[(i + j) % n] for j in (-1, 0, 1, 2))
        for k in range(steps):
            t = k / steps
            found.append(
                tuple(
                    (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - e) * t**2 + (3 * q - p - 3 * r + e) * t**3) / 2
                    for p, q, r, e in zip(a, b, c, d)
                )
            )
    return found


def disc(x, z, r, sides=20, tall=1.0):
    turns = [math.tau * i / sides for i in range(sides)]
    return [(x + r * math.cos(a), z + r * tall * math.sin(a)) for a in turns]


def slab(x0, x1, z0, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


class Painter:
    """Lays paint on a board: each coat lies a hair before the one under it."""

    def __init__(self, s, y, x=0.0, z=0.0, size=1.0, way=1):
        self.s, self.y, self.x, self.z, self.size, self.way = s, y, x, z, size, way
        self.coats = 0

    def coat(self, outline, look, tone=0.0):
        self.coats += 1
        placed = [(self.x + self.way * self.size * a, self.z + self.size * b) for a, b in outline]
        self.s.plate(placed, (self.y - 0.0011 * self.coats, self.y + 0.002), look, tone)


def foot(s, x, y=0.0, r=0.13):
    """The earth that was trodden down around a post."""
    heap(
        s,
        x,
        y,
        r,
        r * 0.9,
        r * 0.36,
        EARTH,
        seed=1 + 7 * abs(x),
        rough=0.003,
        sides=20,
        rows=6,
    )


def nail(s, x, y, z):
    with s.at(moved(x, y, z, tilt=math.pi / 2)):
        s.turned([(0.0065, -0.002), (0.0065, 0.002), (0.003, 0.0035)], looks.RUSTY, 0, 7)


def bolt(s, x, y, z, r=0.011):
    with s.at(moved(x, y, z, tilt=math.pi / 2)):
        s.turned([(r * 1.5, -0.001), (r * 1.5, 0.002)], looks.IRON, 6, 12)
        s.turned([(r, 0.0), (r, 0.007), (r * 0.85, 0.008)], looks.IRON, 0, 6)


def planks(s, x, z, count, look, posts, y=-0.030, ragged=0.03, thick=0.022):
    """Boards nailed one above the other to some posts. No two end at the same place."""
    high = (z[1] - z[0]) / count
    for i in range(count):
        a, b = (e + s.random.uniform(-ragged, ragged) for e in x)
        low = z[0] + high * i
        lift = s.random.uniform(-0.002, 0.002)
        s.box(
            (a, b),
            (y + lift, y + lift + thick),
            (low + 0.002, low + high - 0.002),
            look,
            9 * (-1) ** i,
            0.004,
        )
        for post in posts:
            for up in (0.25, 0.75):
                nail(s, post + s.random.uniform(-0.012, 0.012), y + lift, low + high * up)


def framed(s, x, z, y, look, wide=0.05, deep=0.035):
    """Four laths around a board."""
    for a, b in (
        ((x[0], x[1]), (z[0], z[0] + wide)),
        ((x[0], x[1]), (z[1] - wide, z[1])),
    ):
        s.box(a, (y - deep, y + 0.004), b, look, s.random.uniform(-8, 8), 0.005)
    for a in ((x[0], x[0] + wide), (x[1] - wide, x[1])):
        s.box(
            a,
            (y - deep + 0.001, y + 0.003),
            (z[0] + wide + 0.001, z[1] - wide - 0.001),
            look,
            0,
            0.005,
        )
