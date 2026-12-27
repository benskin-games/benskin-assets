"""Roofs of corrugated sheets, with the wood under them and the gutter along their edge."""

import math

from mathutils import Vector

from . import looks
from .solid import moved


class Slope:
    """A plane from its low edge to its high edge, both (y, z), between two values of x."""

    def __init__(self, x, low, high):
        self.x, self.low, self.high = x, Vector((0, *low)), Vector((0, *high))
        self.way = (self.high - self.low).normalized()
        self.up = Vector((0, -self.way.z, self.way.y))
        if self.up.z < 0:
            self.up = -self.up
        self.long = (self.high - self.low).length

    def at(self, x, along, out=0.0):
        return Vector((x, 0, 0)) + self.low + self.way * along + self.up * out


class Gable:
    """The height of a side wall, just below the sheets. `way` is the side: 1 is to the right."""

    def __init__(self, way, ridge, top, eaves):
        self.way, self.ridge, self.top, self.eaves, self.bends = way, ridge, top, eaves, (way * ridge,)

    def __call__(self, x):
        y = self.way * x
        out, low = self.eaves[0] if y < self.ridge else self.eaves[1]
        return low + (self.top - low) * abs(y - out) / abs(self.ridge - out) - 0.03


def sheets(s, slope, wide=0.84, courses=2, pitch=0.12, deep=0.017, steps=5, seed=1, look=looks.ZINC, by_chance=False):
    """Rows of corrugated sheets. The upper row lies over the lower one, and each sheet over the one before it.

    `look` may be several: in turn, or by chance for each sheet.
    """
    x0, x1 = slope.x
    looks_ = look if isinstance(look, list) else [look]
    count = max(1, round((x1 - x0) / wide))
    step, thick = (x1 - x0) / count, 0.005
    waves = max(3, round(step / pitch))
    for course in range(courses):
        a = slope.long * course / courses - (0.16 if course else 0)
        b = slope.long * (course + 1) / courses
        for i in range(count):
            left, right = x0 + step * i - 0.02, x0 + step * (i + 1) + 0.035
            slip, lift = s.random.uniform(-0.025, 0.025), 0.010 * course + 0.004 * (i % 2)
            warp = s.random.uniform(0, 0.02) if course == 0 else 0.0
            n, rows = waves * steps, []
            for t in (0.0, 0.12, 1.0):
                along = a + (b - a) * t + (slip if t < 0.5 else 0)
                line = []
                for j in range(n + 1):
                    u = j / n
                    wave = deep * math.cos(2 * math.pi * (u * waves + 0.0))
                    line.append(
                        (
                            left + (right - left) * u,
                            wave + lift + (warp * (1 - t / 0.12) * abs(2 * u - 1) if t < 0.12 else 0),
                        )
                    )
                rows.append(
                    [slope.at(x, along, h + thick) for x, h in line] + [slope.at(x, along, h) for x, h in line[::-1]]
                )
            own = s.random.choice(looks_) if by_chance and len(looks_) > 1 else looks_[(i + 7 * course) % len(looks_)]
            s.loft(rows, own, s.random.uniform(-6, 4))


def nails(s, slope, rows, every=0.42):
    """The heads of the nails, each on its washer, along the wood below."""
    x0, x1 = slope.x
    for along in rows:
        for i in range(int((x1 - x0 - 0.3) / every) + 1):
            nail(
                s,
                slope,
                x0 + 0.15 + every * i + s.random.uniform(-0.03, 0.03),
                along + s.random.uniform(-0.02, 0.02),
            )


def nail(s, slope, x, along):
    at = slope.at(x, along, 0.030)
    base = [
        at + Vector((0.017 * math.cos(q), 0, 0)) + slope.way * 0.017 * math.sin(q)
        for q in (0, 1.257, 2.513, 3.770, 5.027)
    ]
    tip = [at + (p - at) * 0.3 + slope.up * 0.010 for p in base]
    s.loft([base, tip], looks.IRON, 12)


def timber(s, slope, every=1.15, purlins=3, over=0.0):
    """Rafters down the slope and purlins across them, under the sheets."""
    x0, x1 = slope.x
    count = max(2, round((x1 - x0 - 0.4) / every))
    for i in range(purlins):
        along = 0.12 + (slope.long - 0.24) * i / (purlins - 1)
        beam(
            s, slope.at(x0 + 0.05, along, -0.020), slope.at(x1 - 0.05, along, -0.020), slope.way, slope.up, 0.03, 0.045
        )
    for i in range(count + 1):
        x = x0 + 0.2 + (x1 - x0 - 0.4) * i / count
        beam(
            s,
            slope.at(x, 0.03, -0.067),
            slope.at(x, slope.long - over, -0.067),
            Vector((1, 0, 0)),
            slope.up,
            0.025,
            0.085,
        )


def beam(s, a, b, across, up, half, deep, look=looks.OLD_WOOD):
    def ring(p):
        return [p + across * e + up * h for e, h in ((-half, -deep), (half, -deep), (half, 0), (-half, 0))]

    s.loft([ring(a), ring(b)], look, s.random.uniform(-8, 6))


def ridge(s, x, y, z, slopes, reach=0.24, piece=1.9):
    """The bent sheets over the top edge, in pieces that lie over each other."""
    count = max(1, round((x[1] - x[0]) / piece))
    for i in range(count):
        a, b = x[0] + (x[1] - x[0]) * i / count - 0.02, x[0] + (x[1] - x[0]) * (i + 1) / count + 0.05
        h = z + 0.012 * (i % 2)
        line = [
            (y - reach, h - reach * slopes[0]),
            (y - 0.06, h - 0.004),
            (y - 0.035, h + 0.022),
            (y, h + 0.032),
            (y + 0.035, h + 0.022),
            (y + 0.06, h - 0.004),
            (y + reach, h - reach * slopes[1]),
        ]
        under = [(p, q - 0.006) for p, q in line[::-1]]
        s.loft([[(e, p, q) for p, q in line + under] for e in (a, b)], looks.ZINC, -7 + 6 * (i % 2))


def fascia(s, x, y, z, high=0.17, look=looks.OLD_WOOD, piece=3.4):
    """Boards along the edge, one after the other, each a little out of line."""
    count = max(1, round((x[1] - x[0]) / piece))
    for i in range(count):
        a, b = x[0] + (x[1] - x[0]) * i / count, x[0] + (x[1] - x[0]) * (i + 1) / count - 0.006
        d = s.random.uniform(-0.008, 0.008)
        s.box((a, b), (y - 0.012, y + 0.012), (z - high + d, z + d), look, s.random.uniform(-6, 6), 0.004)


def gutter(s, x, y, z, r=0.055, drop=0.05):
    """A half pipe on brackets. It falls towards the larger x."""
    turns = [math.pi + math.pi * i / 8 for i in range(9)]

    def ring(q, a, fall):
        return [(a, y + q * math.cos(t), z + q * math.sin(t) - fall) for t in turns]

    s.loft(
        [ring(r, x[0], 0) + ring(r - 0.005, x[0], 0)[::-1], ring(r, x[1], drop) + ring(r - 0.005, x[1], drop)[::-1]],
        looks.ZINC,
        -10,
    )
    count = round((x[1] - x[0]) / 1.1)
    for i in range(count + 1):
        a = x[0] + 0.06 + (x[1] - x[0] - 0.12) * i / count
        fall = drop * i / count
        hook = [(a, y + (r + 0.004) * math.cos(t), z + (r + 0.004) * math.sin(t) - fall) for t in turns]
        s.tube([(a, y + r + 0.03, z + 0.035 - fall), *hook[::-1]], 0.005, looks.IRON, 0, 5)


def pipe(s, points, r=0.036):
    """A pipe for the rain, with a clamp at each second bend."""
    s.tube(points, r, looks.ZINC, -4, 10)
    for a, b in zip(points[1:], points[2:]):
        for t in (0.12, 0.88):
            p = Vector(a).lerp(Vector(b), t)
            s.tube([p - Vector((0, 0, 0.012)), p + Vector((0, 0, 0.012))], r + 0.006, looks.IRON, 4, 10)


def weight(s, slope, x, along, kind):
    """What keeps a sheet down in the wind."""
    at = slope.at(x, along, 0.026)
    if kind == "stone":
        r = s.random.uniform(0.10, 0.14)
        rings, n = [], 11
        bumps = [s.random.uniform(0.84, 1.12) for _ in range(n)]
        for q, h in ((0.55, 0.0), (0.92, 0.18), (1.0, 0.45), (0.82, 0.80), (0.42, 1.0)):
            rings.append(
                [
                    at
                    + Vector(
                        (
                            r * 1.25 * q * bumps[j] * math.cos(2 * math.pi * j / n),
                            r * q * bumps[(j + 3) % n] * math.sin(2 * math.pi * j / n),
                            0.13 * h,
                        )
                    )
                    for j in range(n)
                ]
            )
        s.loft(rings, looks.GREY_BLOCK, -10)
    else:
        n, deep = 18, 0.085
        profile = [(0.17, 0.02), (0.25, 0.0), (0.285, 0.03), (0.285, 0.10), (0.25, 0.13), (0.17, 0.11)]
        rows = []
        for i in range(n):
            t = 2 * math.pi * i / n
            rows.append(
                [
                    s.vert(
                        at + Vector((r * math.cos(t), 0, 0)) + slope.way * r * math.sin(t) + slope.up * h * deep / 0.085
                    )
                    for r, h in profile
                ]
            )
        new, m = s.mesh.faces.new, len(profile)
        s.close(
            [
                new((rows[i][j], rows[i][(j + 1) % m], rows[(i + 1) % n][(j + 1) % m], rows[(i + 1) % n][j]))
                for i in range(n)
                for j in range(m)
            ],
            looks.RUBBER,
        )


class Hipped:
    """A roof of four slopes of the same pitch, over x and y from its middle. Its ridge lies along x."""

    def __init__(self, half_x, half_y, low, high):
        self.half, self.low, self.high = (half_x, half_y), low, high
        self.run, self.pitch = half_y, (high - low) / half_y

    def sides(self):
        """Each slope, the turn that brings it to the front, and how far up its sheets reach at x."""
        for quarter in range(4):
            wide, deep = self.half if quarter % 2 == 0 else self.half[::-1]
            slope = Slope((-wide, wide), (-deep, self.low), (self.run - deep, self.high))

            def reach(x, wide=wide, long=slope.long):
                return max(0.03, long * min(1.0, (wide - abs(x)) / self.run))

            yield quarter * math.pi / 2, slope, reach


def hipped(s, roof, wide=0.84, pitch=0.12, deep=0.017, steps=4, overlap=2.6, look=looks.ZINC):
    """The sheets of a hipped roof, cut along the hips, with their nails and the bent sheets over the edges."""
    laid(s, roof, wide, pitch, deep, steps, overlap, look)
    end, apex = roof.half[0] - roof.run, Vector((0, 0, roof.high + 0.020))
    for way in (-1, 1):
        for side in (-1, 1):
            foot = Vector((way * roof.half[0], side * roof.half[1], roof.low + 0.020))
            cap(s, foot, apex + Vector((way * end, 0, 0)), roof.pitch / math.sqrt(2), look=look)
    if end > 0.1:
        cap(s, apex - Vector((end + 0.1, 0, -0.012)), apex + Vector((end + 0.1, 0, 0.012)), roof.pitch, look=look)


def laid(s, roof, wide, pitch, deep, steps, overlap, look, every=0.42):
    """The sheets on each slope of a roof, with a nail at `every` step."""
    for turn, slope, reach in roof.sides():
        with s.at(moved(turn=turn)):
            count = round((slope.x[1] - slope.x[0]) / wide)
            step = (slope.x[1] - slope.x[0]) / count
            waves = max(3, round(step / pitch))
            for i in range(count):
                left, right = slope.x[0] + step * i - 0.02, slope.x[0] + step * (i + 1) + 0.035
                xs = [
                    min(max(left + (right - left) * j / (waves * steps), slope.x[0]), slope.x[1])
                    for j in range(waves * steps + 1)
                ]
                top = max(reach(x) for x in xs)
                rows = max(1, math.ceil(top / overlap))
                cuts = [(max(0.0, overlap * n - 0.16), min(top, overlap * (n + 1))) for n in range(rows)]
                for course, (a, b) in enumerate(cuts):
                    line = [j for j, x in enumerate(xs) if reach(x) > a + 0.02]
                    if len(line) > 2 * steps:
                        cut_sheet(
                            s, slope, [(xs[j], j, reach(xs[j])) for j in line], a, b, course, i, steps, deep, look
                        )
            for along in (0.14, slope.long * 0.52):
                for i in range(int((slope.x[1] - slope.x[0]) / every)):
                    x = slope.x[0] + every / 2 + every * i
                    if reach(x) > along + 0.1:
                        nail(s, slope, x, along)


def cut_sheet(s, slope, line, a, b, course, number, steps, deep, look, thick=0.005):
    """One sheet between two lengths of its slope. `line` holds x, the number of the point and where the hip is."""
    lift = 0.010 * course + 0.004 * (number % 2)
    slip = s.random.uniform(-0.025, 0.025) if course == 0 else 0.0
    rows = []
    for t in (0.0, 1.0):
        points = []
        for x, j, most in line:
            along = a + slip * (1 - t) + (max(min(b, most), a + 0.02) - a) * t
            points.append((x, along, deep * math.cos(2 * math.pi * j / steps) + lift))
        rows.append([slope.at(x, c, h + thick) for x, c, h in points] + [slope.at(x, c, h) for x, c, h in points[::-1]])
    s.loft(rows, look, s.random.uniform(-6, 4))


def cap(s, a, b, fall, reach=0.17, piece=1.9, look=looks.ZINC):
    """Bent sheets over a hip or a ridge from a to b, in pieces that lie over each other."""
    way = (b - a).normalized()
    across = Vector((way.y, -way.x, 0)).normalized()
    count = max(1, round((b - a).length / piece))
    for i in range(count):
        ends = a.lerp(b, i / count) - way * 0.03, a.lerp(b, (i + 1) / count) + way * 0.03
        lift = 0.012 * (i % 2)
        line = [
            (-reach, -reach * fall),
            (-0.05, 0.0),
            (-0.025, 0.024),
            (0.025, 0.024),
            (0.05, 0.0),
            (reach, -reach * fall),
        ]
        skin = line + [(e, h - 0.006) for e, h in line[::-1]]
        s.loft([[p + across * e + Vector((0, 0, h + lift)) for e, h in skin] for p in ends], look, -7 + 6 * (i % 2))


def soffit(s, half_x, half_y, inner, z, board=0.15):
    """Boards that close a hipped roof from below, between its edge and the wall. `inner` holds x0, x1, y0, y1."""
    for y0, y1 in ((-half_y, inner[2]), (inner[3], half_y)):
        rows(s, (-half_x, half_x), (y0, y1), z, board, False)
    for x0, x1 in ((-half_x, inner[0]), (inner[1], half_x)):
        rows(s, (inner[2], inner[3]), (x0, x1), z, board, True)


def rows(s, long, wide, z, board, turned):
    count = max(1, round((wide[1] - wide[0]) / board))
    step = (wide[1] - wide[0]) / count
    for i in range(count):
        across = (wide[0] + step * i + 0.003, wide[0] + step * (i + 1) - 0.003)
        x, y = (across, long) if turned else (long, across)
        d = s.random.uniform(-0.003, 0.003)
        s.box(x, y, (z + d, z + d + 0.018), looks.OLD_WOOD, s.random.uniform(-7, 7), 0.003)
