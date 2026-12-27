"""The pieces of ministries, schools and mosques: rounded slabs, arches, clocks, tables of plants and flags.

In the functions for walls, the wall stands at y = 0 and looks towards -y.
"""

import math

from . import civic, looks, openings
from .solid import mixed, moved

WHITE_WALL = (mixed(wall_cream=0.88, sheet_metal=0.12), "plaster")
BLUE_FOOT = (mixed(cloth_blue=0.52, sky_day=0.34, asphalt=0.14), "plaster")
BLUE_WOOD = (mixed(cloth_blue=0.58, sky_day=0.28, charcoal=0.14), "paint")
GREEN_SIGN = (mixed(foliage=0.84, ripe_plantain=0.16), "coat")
GOLD = (mixed(ripe_plantain=0.80, laterite=0.20), "steel")
EARTH_FLOOR = (mixed(laterite=0.34, asphalt=0.40, wall_cream=0.26), "concrete")


def rounded(half_x, half_y, r, steps=5, x=0.0, y=0.0):
    """The outline of a slab with round corners, as (x, y) points."""
    found = []
    for quarter, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for i in range(steps + 1):
            a = math.pi / 2 * (quarter + i / steps)
            found.append((x + sx * (half_x - r) + r * math.cos(a), y + sy * (half_y - r) + r * math.sin(a)))
    return found


def slab(s, half_x, half_y, r, z, look, x=0.0, y=0.0, tone=0.0, soft=0.05, steps=5):
    """A thick plate with round corners and soft edges."""
    low, high = z
    rings = []
    for c, cut in ((low, soft), (low + soft, 0.0), (high - soft, 0.0), (high, soft)):
        rings.append([(a, b, c) for a, b in rounded(half_x - cut, half_y - cut, r, steps, x, y)])
    return s.loft(rings, look, tone)


def arch(x, half, spring, rise, pointed=0.0, steps=10):
    """The edge of an arch from its left foot to its right one, as (x, z) points.

    `pointed` is how far each of the two circles is from the middle, as a share of the half width.
    """
    r = half * (1 + pointed)
    top = math.acos(pointed / (1 + pointed)) if pointed else math.pi / 2
    left = []
    for i in range(steps // 2 + 1):
        a = top * i / (steps // 2)
        left.append((-r * math.cos(a) + half * pointed, r * math.sin(a)))
    tall = rise / left[-1][1]
    left = [(a, b * tall) for a, b in left]
    return [(x + a, spring + b) for a, b in left] + [(x - a, spring + b) for a, b in left[-2::-1]]


def spandrels(s, line, top, depth, look, tone=0.0):
    """Fills the two corners between a square hole and the arch in it."""
    middle = len(line) // 2
    for part in (line[: middle + 1], line[middle:][::-1]):
        outline = [*part, (part[-1][0], top), (part[0][0], top)]
        s.plate(outline, depth, look, tone)


def ribbon(s, line, wide, depth, look, tone=0.0):
    """A band that follows a line of (x, z) points on its outer side, such as the frame of an arch."""
    outer = []
    for i, (x, z) in enumerate(line):
        a, b = line[max(i - 1, 0)], line[min(i + 1, len(line) - 1)]
        dx, dz = b[0] - a[0], b[1] - a[1]
        long = math.hypot(dx, dz) or 1.0
        outer.append((x - dz / long * wide, z + dx / long * wide))
    s.plate([*line, *outer[::-1]], depth, look, tone)


def arcade(s, ends, z, depth, look, arches, rim=None, pointed=0.0, wide=0.10, steps=10):
    """A wall that stands on its arches. `arches` holds (x, half, spring, rise) of each, from left to right."""
    outline = [(ends[0], z[0])]
    lines = [arch(x, half, spring, rise, pointed, steps) for x, half, spring, rise in arches]
    for line in lines:
        outline += [(line[0][0], z[0]), *line, (line[-1][0], z[0])]
    outline += [(ends[1], z[0]), (ends[1], z[1]), (ends[0], z[1])]
    s.plate([p for i, p in enumerate(outline) if i == 0 or math.dist(p, outline[i - 1]) > 1e-4], depth, look)
    if rim:
        for line in lines:
            ribbon(s, line, wide, (depth[0] - 0.03, depth[0] + 0.02), rim)


def arched(x, z, w, spring, rise, look, rim=looks.CEMENT, pointed=0.0, wall=looks.CREAM, bars=2, cloth=None, out=0.03):
    """A window or a dark hole under an arch. `spring` is how high the arch begins over its foot."""

    def draw(s):
        line = arch(x, w / 2, z + spring, rise, pointed, 10)
        spandrels(s, line, z + spring + rise, (0.004, civic.THICK), wall)
        civic.dark(s, x, z, w, spring + rise)
        inner = [(x - w / 2 + 0.02, z + 0.02), *arch(x, w / 2 - 0.02, z + spring, rise - 0.02, pointed, 10)]
        if cloth:
            openings.curtain(s, x, z + 0.04, w - 0.06, spring, cloth, 0.13, 5, 0.6)
        if look:
            s.plate([*inner, (x + w / 2 - 0.02, z + 0.02)], (0.06, 0.066), looks.GLASS, s.random.uniform(-9, 9))
            for i in range(bars + 1):
                e = x - w / 2 + 0.02 + (w - 0.04) * i / bars
                top = min((b for a, b in line if abs(a - e) < w / bars), default=z + spring)
                s.box((e - 0.02, e + 0.02), (0.02, 0.09), (z, max(z + spring, top)), look, 0, 0)
            for c in (z + 0.02, z + spring * 0.5, z + spring):
                s.box((x - w / 2, x + w / 2), (0.024, 0.085), (c - 0.02, c + 0.02), look, -4, 0)
        ribbon(s, [(x - w / 2, z), *line, (x + w / 2, z)], 0.09, (-out, 0.02), rim)
        civic.ledge(s, x, z, w)

    return civic.Opening(x, z, w, spring + rise, draw)


def clock(s, x, y, z, r, hour=9.9, rim=WHITE_WALL):
    """A clock on a wall whose glass is gone. Its face stands at y."""
    with s.at(moved(x, y, z, tilt=math.pi / 2)):
        s.turned([(r * 1.14, -0.02), (r * 1.14, 0.05), (r * 1.05, 0.09), (r, 0.05), (r, -0.02)], rim, -6, 32)
        s.turned([(r * 0.99, -0.02), (r * 0.99, 0.03)], (looks.WHITE[0], "coat"), 0, 32)
    for i in range(12):
        with s.at(moved(x, y - 0.03, z, roll=math.pi * i / 6)):
            half = 0.035 if i % 3 == 0 else 0.018
            s.box((-half, half), (-0.012, 0.004), (r * 0.74, r * 0.93), looks.DARK, 0, 0)
    for turn, long, half, up in ((hour / 12, 0.52, 0.04, 0.0), (hour % 1, 0.80, 0.026, 0.012)):
        with s.at(moved(x, y - 0.045 - up, z, roll=2 * math.pi * turn)):
            s.box((-half, half), (-0.008, 0.004), (-r * 0.12, r * long), looks.DARK, 0, 0)


def bush(s, x, y, z, r, high, leaves=26, look=looks.LEAF):
    """A low plant with broad leaves that grow out of its middle."""
    for i in range(leaves):
        a, up = 2.4 * i, s.random.uniform(0.25, 1.0)
        out = r * (1.15 - 0.75 * up)
        c, d = math.cos(a), math.sin(a)
        tip = (x + out * c, y + out * d, z + high * up)
        middle = (x + out * 0.6 * c, y + out * 0.6 * d, z + high * (up * 0.72 + 0.12))
        half = r * s.random.uniform(0.16, 0.26)
        foot = (x + 0.05 * c, y + 0.05 * d, z)
        rings = []
        for p, w in ((foot, 0.2), (middle, 1.0), (tip, 0.12)):
            e = (-d * half * w, c * half * w)
            rings.append(
                [(p[0] - e[0], p[1] - e[1], p[2]), (p[0] + e[0], p[1] + e[1], p[2]), (p[0], p[1], p[2] + 0.02)]
            )
        s.loft(rings, look, s.random.uniform(-26, 14))


def planter(s, x, y, high=0.5, every=0.62, plants=0.62, look=looks.CEMENT, leaves=16):
    """A box of concrete with a hedge in it."""
    s.box(x, y, (0.0, high), look, 0, 0.025, 2)
    s.box((x[0] + 0.1, x[1] - 0.1), (y[0] + 0.09, y[1] - 0.09), (high - 0.05, high + 0.012), looks.CLAY, -14, 0)
    count, middle = max(1, round((x[1] - x[0] - 0.3) / every)), (y[0] + y[1]) / 2
    for i in range(count):
        e = x[0] + 0.15 + (x[1] - x[0] - 0.3) * (i + 0.5) / count
        size = s.random.uniform(0.75, 1.1)
        bush(s, e, middle, high, min(0.42, (y[1] - y[0]) / 2) * size, plants * size, leaves)


def flag(s, x, y, z, w, h, looks_, way=1, waves=2.2):
    """A flag of one or more upright bands, in the wind. Its pole is at x."""
    count = len(looks_)
    for i, look in enumerate(looks_):
        rows = []
        for j in range(6):
            u = (i + j / 5) / count
            out = 0.10 * w * math.sin(waves * math.pi * u) * u**0.5
            low = 0.06 * h * u
            rows.append(
                [(x + way * w * u, y + out + d, z + c - low) for c, d in ((0, 0), (h, 0), (h, 0.008), (0, 0.008))]
            )
        s.loft(rows, look)


def loudspeaker(s, x, y, z, turn, size=1.0, look=looks.TIN):
    """A horn of tin that looks towards -y, turned by `turn`."""
    with s.at(moved(x, y, z, turn=turn, tilt=math.pi / 2)):
        q = size
        s.turned(
            [
                (0.05 * q, -0.16 * q),
                (0.07 * q, -0.14 * q),
                (0.07 * q, -0.02 * q),
                (0.05 * q, 0.02 * q),
                (0.09 * q, 0.16 * q),
                (0.17 * q, 0.27 * q),
                (0.22 * q, 0.31 * q),
                (0.215 * q, 0.32 * q),
                (0.15 * q, 0.26 * q),
                (0.03 * q, 0.14 * q),
            ],
            look,
            0,
            14,
        )


def lines(s, points, pull=0.25, r=0.012, look=looks.RUBBER):
    """A cable that hangs a little between its points."""
    for a, b in zip(points, points[1:]):
        path = []
        for i in range(7):
            t = i / 6
            path.append(
                tuple(p + (q - p) * t - pull * 4 * t * (1 - t) * (n == 2) for n, (p, q) in enumerate(zip(a, b)))
            )
        s.tube(path, r, look, 0, 4)
