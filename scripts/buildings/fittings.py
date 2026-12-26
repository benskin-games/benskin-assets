"""What stands on and beside a large building: tanks, coolers, rails, posts, steps, lamps and stock."""

import math

from . import civic, looks, openings
from .solid import moved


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
    s.tube(
        [(x + 0.40, -0.15, z + 0.12), (x + 0.49, -0.12, z + 0.10), (x + 0.49, -0.03, z - fall)],
        0.013,
        looks.WHITE,
        -14,
        5,
    )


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
        points = (
            (-b, -a),
            (b, -a),
            (b, -b),
            (a, -b),
            (a, b),
            (b, b),
            (b, a),
            (-b, a),
            (-b, b),
            (-a, b),
            (-a, -b),
            (-b, -b),
        )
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
        s.box(
            (x - w / 2, x + w / 2),
            (y - deep * (count - i), y - deep * (count - i - 1) + 0.02),
            (0.0, high),
            look,
            3 * i,
            0.018,
        )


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
        with s.at(
            moved(
                x + s.random.uniform(-0.35, 0.35),
                -0.002,
                z + s.random.uniform(-0.25, 0.25),
                roll=s.random.uniform(-0.12, 0.12),
            )
        ):
            w, h = s.random.choice(((0.21, 0.30), (0.15, 0.21), (0.30, 0.42)))
            s.box(
                (-w / 2, w / 2),
                (-0.003 - s.random.uniform(0, 0.004), 0.01),
                (0, h),
                s.random.choice((looks.WHITE, looks.YELLOW, looks.WHITE)),
                0,
                0,
            )
            for i in range(4):
                e = w / 2 - 0.02
                s.box(
                    (-e, e * s.random.uniform(0.2, 1.0)),
                    (-0.009, 0.005),
                    (h * (0.2 + 0.17 * i), h * (0.2 + 0.17 * i) + 0.012),
                    looks.DARK,
                    0,
                    0,
                )


def tube_lamp(s, x, y, z, w=1.2):
    """A lamp of one glass tube below a ceiling at z."""
    s.box((x - w / 2, x + w / 2), (y - 0.04, y + 0.04), (z - 0.05, z), looks.WHITE, 0, 0)
    s.tube([(x - w / 2 + 0.03, y, z - 0.075), (x + w / 2 - 0.03, y, z - 0.075)], 0.018, looks.BULB, 0, 6)


def terrace(s, x, y, z, high, look, inside=looks.CEMENT, thick=0.16, out=0.05):
    """A flat roof between low walls. The floor lies at z, and the walls reach to z + high under a cap of cement."""
    s.box((x[0] + 0.05, x[1] - 0.05), (y[0] + 0.05, y[1] - 0.05), (z - 0.14, z), looks.FLOOR, 0, 0)
    for name in ("front", "back", "left", "right"):
        place, ends = civic.side(name, x, y)
        inset = thick if name in ("left", "right") else -out
        a, b = ends[0] + inset, ends[1] - inset
        with s.at(place):
            s.box((a, b), (-out, thick - 0.04), (z - 0.06, z + high), look, 0, 0.02)
            s.box((a + 0.01, b - 0.01), (thick - 0.05, thick), (z - 0.05, z + high - 0.01), inside, 0, 0)
            pieces = max(1, round((b - a) / 2.4))
            for i in range(pieces):
                c, d = a + (b - a) * i / pieces, a + (b - a) * (i + 1) / pieces
                tall = s.random.uniform(-0.004, 0.004)
                s.box(
                    (c, d - 0.005),
                    (-out - 0.035, thick + 0.03),
                    (z + high - 0.005, z + high + 0.055 + tall),
                    looks.CEMENT,
                    0,
                    0.014,
                )


def band(s, x, y, z, look, out=0.06, round_=0.016):
    """A band around four walls between two heights."""
    for name in ("front", "back", "left", "right"):
        place, ends = civic.side(name, x, y)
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
