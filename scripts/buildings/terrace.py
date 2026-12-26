"""What stands on the terrace of a bar: a plastic table and chairs, a parasol, crates of bottles and a grill.

Each is a model of its own, because a bike that hits the terrace sends them flying one by one.
"""

import math

from mathutils import Vector

from . import looks
from .grill import grill
from .solid import mixed, moved

PLASTIC = {
    "red": (mixed(bike_red=0.88, laterite_wet=0.12), "plain"),
    "blue": (mixed(cloth_blue=0.86, sky_day=0.14), "plain"),
    "white": (mixed(wall_cream=0.92, sheet_metal=0.08), "plain"),
}
CANVAS = {
    "red": (
        (mixed(bike_red=0.86, laterite_wet=0.14), "canvas"),
        (mixed(wall_cream=0.94, laterite_dust=0.06), "canvas"),
    ),
    "green": ((mixed(foliage=0.86, charcoal=0.14), "canvas"), (mixed(wall_cream=0.94, laterite_dust=0.06), "canvas")),
}


def soft_square(x, y, z, round_, steps=4):
    """The corners of a rectangle with round corners, from its half sizes."""
    points = []
    for i, (a, b) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for j in range(steps + 1):
            t = math.pi / 2 * (i + j / steps)
            points.append((a * (x - round_) + round_ * math.cos(t), b * (y - round_) + round_ * math.sin(t), z))
    return points


def table(s):
    """A square plastic table, with the lip and the ribs that the mould gave it."""
    look, top = PLASTIC["white"], 0.72
    half = 0.43
    s.loft(
        [
            soft_square(half - 0.012, half - 0.012, top - 0.050, 0.05),
            soft_square(half, half, top - 0.046, 0.06),
            soft_square(half, half, top - 0.010, 0.06),
            soft_square(half - 0.008, half - 0.008, top - 0.002, 0.055),
            soft_square(half - 0.022, half - 0.022, top, 0.05),
            soft_square(half - 0.030, half - 0.030, top - 0.004, 0.045),
        ],
        look,
    )
    # A field of fine grooves, and the hole for a parasol under its lid.
    for i in range(11):
        a = -0.33 + 0.066 * i
        s.box((a - 0.026, a + 0.026), (-0.35, 0.35), (top - 0.008, top - 0.0015), look, 2 * (i % 2), 0.002)
    s.turned([(0.036, top - 0.010), (0.036, top + 0.001), (0.026, top + 0.003), (0.004, top + 0.003)], look, -10, 20)
    for i in range(5):
        a = -0.32 + 0.16 * i
        s.box((a - 0.004, a + 0.004), (-0.38, 0.38), (top - 0.040, top - 0.012), look, -12, 0)
        s.box((-0.38, 0.38), (a - 0.004, a + 0.004), (top - 0.038, top - 0.012), look, -12, 0)
    for a in (-1, 1):
        for b in (-1, 1):
            leg(s, a, b, 0.385, top - 0.03, look)


def leg(s, a, b, out, high, look):
    """A leg like a corner of folded plastic: it is open towards the middle of the table."""
    rings = []
    for t in (0.0, 0.03, 0.97, 1.0):
        w = 0.036 + 0.022 * t
        x = out + 0.018 * (1 - t)
        side = [(0, 0), (-w, 0), (-w, -0.006), (-0.012, -0.010), (-0.010, -0.012), (-0.006, -w), (0, -w)]
        rings.append([(a * (x + p), b * (x + q), high * t) for p, q in side])
    s.loft(rings, look, -3)


def chair(s, colour):
    """The plastic armchair of every bar. It looks towards -y."""
    look = PLASTIC[colour]
    seat(s, look)
    for way in (-1, 1):
        arm(s, way, look)
    back(s, look)


def seat(s, look):
    def ring(y, wide, z, thick):
        """One line across the seat, which is hollow in the middle."""
        count = 12
        line = [(-wide + 2 * wide * i / count, y) for i in range(count + 1)]

        def dip(x):
            return z - 0.016 * (1 - (x / wide) ** 2)

        return [(x, b, dip(x)) for x, b in line] + [(x, b, dip(x) - thick) for x, b in line[::-1]]

    s.loft(
        [
            ring(-0.262, 0.200, 0.400, 0.020),
            ring(-0.250, 0.212, 0.424, 0.016),
            ring(-0.215, 0.218, 0.432, 0.010),
            ring(0.00, 0.212, 0.418, 0.010),
            ring(0.135, 0.196, 0.414, 0.010),
            ring(0.175, 0.190, 0.420, 0.012),
        ],
        look,
    )
    for i in range(7):
        a = -0.12 + 0.04 * i
        s.box((a - 0.006, a + 0.006), (-0.12, 0.09), (0.4005 + 0.0002 * i, 0.4075), looks.DARK, 0, 0)


def arm(s, way, look):
    """One side: the front leg runs up into the arm, which runs back into the shell."""
    line = [
        (0.245, -0.255, 0.0, 0.021),
        (0.232, -0.238, 0.22, 0.023),
        (0.222, -0.226, 0.42, 0.026),
        (0.230, -0.218, 0.560, 0.025),
        (0.236, -0.190, 0.612, 0.026),
        (0.238, -0.120, 0.630, 0.027),
        (0.236, 0.020, 0.632, 0.026),
        (0.226, 0.130, 0.640, 0.024),
        (0.206, 0.200, 0.664, 0.018),
    ]
    band(s, [(way * x, y, z) for x, y, z, _ in line], [w for *_, w in line], 0.007, look)
    rear = [
        (0.205, 0.262, 0.0, 0.022),
        (0.196, 0.228, 0.20, 0.024),
        (0.188, 0.190, 0.40, 0.026),
        (0.186, 0.182, 0.47, 0.024),
    ]
    band(s, [(way * x, y, z) for x, y, z, _ in rear], [w for *_, w in rear], 0.008, look)
    # A rib under the seat holds the legs together.
    s.box(sorted((way * 0.186, way * 0.200)), (-0.215, 0.18), (0.375, 0.412), look, -8, 0.003)


def band(s, points, wide, thick, look):
    """A strip of plastic with a raised middle that follows points in a plane beside the seat."""
    points, rings = [Vector(p) for p in points], []
    for i, p in enumerate(points):
        way = (points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]).normalized()
        out = Vector((math.copysign(1, points[0].x), 0, 0))
        out = (out - way * out.dot(way)).normalized()
        side = way.cross(out).normalized()
        w = wide[i]
        shape = (
            (-w, -0.4),
            (-w * 0.8, 0.7),
            (0, 1.25),
            (w * 0.8, 0.7),
            (w, -0.4),
            (w * 0.72, -0.7),
            (0, 0.1),
            (-w * 0.72, -0.7),
        )
        rings.append([p + side * a + out * thick * b for a, b in shape])
    # The foot stands flat on the ground.
    rings[0] = [Vector((p.x, p.y, 0.0)) for p in rings[0]]
    s.loft(rings, look, -2)


def back(s, look):
    """The shell of the back: slats fan out between its rim and the seat."""

    def curve(x, z):
        """How far back the shell lies: it leans, and its sides come forward."""
        return 0.172 + (z - 0.42) * 0.19 - 0.55 * x * x

    def strip(line, w, thick=0.008):
        rings = []
        for (x, z), (dx, dz) in line:
            y = curve(x, z)
            rings.append(
                [
                    (x + dx * a * w, y + b, z + dz * a * w)
                    for a, b in (
                        (-1, 0),
                        (-0.8, -thick),
                        (0.8, -thick),
                        (1, 0),
                        (0.8, thick * 0.6),
                        (-0.8, thick * 0.6),
                    )
                ]
            )
        s.loft(rings, look, 1)

    rim = []
    outline = [(-0.186, 0.40), (-0.206, 0.52), (-0.216, 0.66), (-0.206, 0.77), (-0.168, 0.825), (-0.09, 0.842)]
    outline += [(0.0, 0.845), *((-x, z) for x, z in outline[::-1])]
    for i, (x, z) in enumerate(outline):
        a, b = outline[max(i - 1, 0)], outline[min(i + 1, len(outline) - 1)]
        long = math.hypot(b[0] - a[0], b[1] - a[1])
        rim.append(((x, z), (-(b[1] - a[1]) / long, (b[0] - a[0]) / long)))
    strip(rim, 0.019, 0.011)
    for i in range(6):
        t = (i - 2.5) / 2.5
        foot, head = 0.135 * t, 0.166 * t
        high = 0.835 - 0.022 * t * t
        strip(
            [((foot + (head - foot) * q, 0.405 + (high - 0.405) * q), (1, 0)) for q in (0, 0.35, 0.7, 1.0)],
            0.0185,
            0.004,
        )
    strip([((x, 0.60), (0, 1)) for x in (-0.205, -0.10, 0.0, 0.10, 0.205)], 0.013, 0.006)


def parasol(s, colour):
    """The parasol of a brewery: eight panels in turn, a valance, ribs of wood and a foot of cement in a tyre."""
    sides, wide, low, high = 8, 1.215, 2.12, 2.485

    def corner(i, r, z):
        t = 2 * math.pi * i / sides + math.pi / sides
        return Vector((r * math.cos(t), r * math.sin(t) * 1.0, z))

    for i in range(sides):
        look = CANVAS[colour][i % 2]
        rows = []
        for t in (0.03, 0.25, 0.5, 0.75, 1.0):
            z = high - (high - low) * t**1.12
            a, b = corner(i, wide * t, z), corner(i + 1, wide * t, z)
            # The cloth hangs a little between two ribs, and between the rows of its frame.
            line = [a.lerp(b, q) - Vector((0, 0, 0.09 * t * q * (1 - q))) for q in (0, 0.25, 0.5, 0.75, 1)]
            rows.append(line + [p - Vector((0, 0, 0.004)) for p in line[::-1]])
        s.loft(rows, look)
        valance(s, corner(i, wide, low), corner(i + 1, wide, low), CANVAS[colour][(i + 1) % 2])
        tip = corner(i, wide * 0.995, low - 0.010)
        s.tube([(0, 0, high - 0.030), corner(i, wide * 0.5, (high + low) / 2 + 0.026), tip], 0.010, looks.WOOD, 0, 5)
        s.tube([(0, 0, 1.86), corner(i, wide * 0.5, (high + low) / 2 + 0.020)], 0.008, looks.WOOD, -6, 5)
        s.tube([tip, tip + Vector((0, 0, -0.03))], 0.013, looks.WHITE, 0, 6)
    s.turned(
        [(0.05, high - 0.012), (0.045, high + 0.004), (0.014, high + 0.012), (0.004, high + 0.015)], looks.WHITE, -6, 12
    )
    s.turned([(0.045, 1.82), (0.045, 1.90), (0.030, 1.92)], looks.WHITE, -10, 14)
    s.tube([(0, 0, 0.10), (0.004, 0.003, 1.2), (0, 0, high - 0.02)], 0.021, looks.PALE_WOOD, 0, 12)
    s.tube([(0, 0, 0.12), (0, 0, 0.42)], 0.028, looks.IRON, 0, 12)
    s.box((0.026, 0.060), (-0.008, 0.008), (0.34, 0.356), looks.IRON, 8, 0.002)
    s.turned([(0.225, 0.05), (0.215, 0.135), (0.10, 0.155), (0.028, 0.16)], looks.CEMENT, 0, 22)
    tyre = [
        (0.20, 0.03),
        (0.225, 0.0),
        (0.275, 0.003),
        (0.298, 0.03),
        (0.298, 0.105),
        (0.275, 0.135),
        (0.225, 0.138),
        (0.20, 0.11),
    ]
    s.turned([(0.19, 0.02), *tyre[1:], (0.19, 0.12)], looks.RUBBER, 0, 26)
    for i in range(26):
        with s.at(moved(turn=2 * math.pi * i / 26)):
            s.box((0.290, 0.303), (-0.018, 0.018), (0.035, 0.102), looks.RUBBER, 6, 0)


def valance(s, a, b, look):
    """The strip that hangs from the edge, cut in three waves."""
    out = Vector((a.y - b.y, b.x - a.x, 0)).normalized() * -1
    count, line = 18, []
    for i in range(count + 1):
        q = i / count
        p = a.lerp(b, q) - Vector((0, 0, 0.09 * q * (1 - q)))
        fall = 0.115 + 0.045 * abs(math.sin(math.pi * 3 * q))
        line.append((p, p - Vector((0, 0, fall)) + out * 0.012 * math.sin(9 * q + 5 * a.x)))
    rings = [[p - out * 0.002, p + out * 0.002, f + out * 0.002, f - out * 0.002] for p, f in line]
    s.loft(rings, look)


def beer(s, x, y, z, look):
    """A brown or green bottle with its label and its crown."""
    with s.at(moved(x, y, z)):
        shape = [(0.0335, 0), (0.0335, 0.150), (0.028, 0.178), (0.0145, 0.215), (0.0135, 0.262)]
        s.turned([*shape, (0.0135, 0.274)], look, 0, 9)
        s.turned([(0.0170, 0.268), (0.0150, 0.281)], looks.YELLOW, 0, 8)
        s.turned([(0.0342, 0.050), (0.0342, 0.118)], looks.WHITE_BOARD, 0, 9)


def beer_crate(s, x, z, look, seed, bottles, turn=0.0):
    """A crate for twelve bottles, with holes for the hands and a band with the name of nobody."""
    w, d, h = 0.205, 0.150, 0.275
    with s.at(moved(x, 0.0, z, turn=turn)):
        s.box((-w, w), (-d, d), (0.0, 0.016), look, -8, 0.004)
        for place, half in (
            (moved(y=-d), w),
            (moved(y=d, turn=math.pi), w),
            (moved(x=w, turn=math.pi / 2), d),
            (moved(x=-w, turn=-math.pi / 2), d),
        ):
            with s.at(place):
                grow = 0.0 if half == w else -0.0145
                grip = (-0.055, 0.055, h - 0.085, h - 0.045)
                slots = [(a, a + 0.05, 0.055, 0.085) for a in (-0.155, -0.075, 0.025, 0.105)]
                holes = [grip, *slots] if half == w else [(-0.05, 0.05, h - 0.085, h - 0.045)]
                s.wall((-half - grow, half + grow), (0.008, h), (0.0, 0.014), look, holes, round_=0)
                s.box((-half - grow, half + grow), (-0.006, 0.004), (h - 0.020, h), look, 5, 0)
                s.box((-half - grow, half + grow), (-0.005, 0.004), (0.012, 0.030), look, -5, 0)
                s.box((-half * 0.62, half * 0.62), (-0.0035, 0.004), (0.108, 0.168), looks.WHITE_BOARD, 0, 0)
                s.box((-half * 0.40, half * 0.40), (-0.0055, 0.004), (0.128, 0.148), look, -10, 0)
        for i in range(3):
            a = -w + 0.0145 + (2 * w - 0.029) * (i + 1) / 4
            s.box((a - 0.003, a + 0.003), (-d + 0.015, d - 0.015), (0.016, 0.20), look, -12, 0)
        for i in range(2):
            b = -d + 0.0145 + (2 * d - 0.029) * (i + 1) / 3
            s.box((-w + 0.015, w - 0.015), (b - 0.003, b + 0.003), (0.016, 0.195), look, -14, 0)
        for i in range(12 if bottles else 0):
            if (i * 7 + seed) % 11:
                p = -w + 0.0145 + (2 * w - 0.029) * (i % 4 + 0.5) / 4
                q = -d + 0.0145 + (2 * d - 0.029) * (i // 4 + 0.5) / 3
                beer(s, p, q, 0.017, looks.BEER_GREEN if (i + seed) % 3 == 0 else looks.BEER)


def crates(s):
    """Three stacks: three crates, two crates and one."""
    red, blue, yellow = PLASTIC["red"], PLASTIC["blue"], (mixed(ripe_plantain=0.90, laterite=0.10), "plain")
    stacks = ((-0.425, (yellow, blue, red)), (0.0, (red, yellow)), (0.425, (yellow,)))
    for x, looks_ in stacks:
        for i, look in enumerate(looks_):
            slip = s.random.uniform(-0.007, 0.007)
            last = i == len(looks_) - 1
            beer_crate(s, x + slip, 0.279 * i, look, i + round(x * 10), last, s.random.uniform(-0.025, 0.025))


def chair_red(s):
    chair(s, "red")


def chair_blue(s):
    chair(s, "blue")


def chair_white(s):
    chair(s, "white")


def parasol_red(s):
    parasol(s, "red")


def parasol_green(s):
    parasol(s, "green")


def together(s, thing, x, y=0.0, turn=0.0, *more):
    with s.at(moved(x, y, turn=turn)):
        thing(s, *more)


def laid(s, x, colour):
    """A table with a chair at two of its sides, and what the guests left on it."""
    together(s, table, x)
    together(s, chair, x - 0.68, -0.10, math.pi / 2, colour)
    together(s, chair, x + 0.68, 0.10, -math.pi / 2, colour)
    top = 0.72
    beer(s, x - 0.16, 0.08, top, looks.BEER)
    beer(s, x + 0.13, -0.10, top, looks.BEER_GREEN)
    for a, b in ((-0.24, -0.06), (0.22, 0.05)):
        with s.at(moved(x + a, b, top)):
            s.turned([(0.026, 0.0), (0.033, 0.11), (0.030, 0.11), (0.024, 0.008)], looks.GLASS, 10, 14)
    for a, b in ((0.04, 0.16), (0.07, 0.19), (-0.05, -0.20)):
        with s.at(moved(x + a, b, top + 0.001)):
            s.turned([(0.0155, 0.0), (0.0135, 0.005)], looks.YELLOW, 0, 9)


def terrace(s):
    """Two tables with red chairs, one of them under a parasol, and crates."""
    together(s, parasol, -1.95, 0, 0, "red")
    together(s, crates, 2.10, 0.30)
    laid(s, -1.95, "red")
    laid(s, 0.25, "red")


def second_terrace(s):
    """Two tables with chairs of two colours, one of them under a parasol, and the grill."""
    together(s, parasol, 1.95, 0, 0, "green")
    together(s, grill, -2.20, -0.10)
    laid(s, 1.95, "blue")
    laid(s, -0.25, "white")
