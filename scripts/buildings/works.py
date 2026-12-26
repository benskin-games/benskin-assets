"""The pieces of factories and stores: walls and halls of sheet steel, pipes, ladders, vents, drums and tyres.

In the functions for walls, the wall stands at y = 0 and looks towards -y.
"""

import math

from mathutils import Vector

from . import civic, fittings, looks, openings, roofs
from .solid import mixed, moved

SHEETS = [looks.ZINC, looks.ZINC, looks.ZINC, looks.RED_SHEET]
RED_SHEETS = [looks.RED_SHEET]
STEEL = (mixed(sheet_metal=0.80, wall_cream=0.20), "steel")
SHEET_WALL = (mixed(sheet_metal=0.80, sky_day=0.12, asphalt=0.08), "sheet")
BLUE_SHEET = (mixed(cloth_blue=0.46, sheet_metal=0.34, charcoal=0.20), "sheet")
OXIDE = (mixed(bike_red=0.50, laterite_wet=0.36, sheet_metal=0.14), "steel")
BURNT = (mixed(laterite_wet=0.46, charcoal=0.26, bike_red=0.28), "steel")
GRAVEL = (mixed(asphalt=0.46, laterite_dust=0.34, sheet_metal=0.20), "concrete")
BLUE, YELLOW, RED, GREEN, WHITE = (
    (look[0], "steel")
    for look in (looks.STEEL_BLUE, looks.YELLOW_PAINT, looks.RED_PAINT, looks.STEEL_GREEN, looks.WHITE_PAINT)
)
BRIGHT_BLUE, SILVER = (looks.BLUE_PAINT[0], "steel"), (looks.TIN[0], "steel")
# Where a rib of a wall sheet rises and falls, as shares of its width.
RIB = ((0.0, 0.0), (0.50, 0.0), (0.60, 1.0), (0.90, 1.0), (1.0, 0.0))


def siding(s, ends, z, look, holes=(), top=None, panel=1.04, rib=0.26, deep=0.034):
    """Tall sheets with ribs, side by side. `top` gives the height at x, for a gable."""
    count = max(1, round((ends[1] - ends[0]) / panel))
    step = (ends[1] - ends[0]) / count
    ribs = step / max(1, round(step / rib))
    for i in range(count):
        a, b = ends[0] + step * i, ends[0] + step * (i + 1)
        cuts = sorted({a, b, *(e for h in holes for e in h[:2] if a + 0.02 < e < b - 0.02)})
        lift, tone = 0.004 * (i % 2), s.random.uniform(-9, 5)
        own = s.random.choice(look) if isinstance(look, list) else look
        for c, d in zip(cuts, cuts[1:]):
            low = z[0]
            for hole in sorted((h for h in holes if h[0] < (c + d) / 2 < h[1]), key=lambda h: h[2]):
                strip(s, (c, d), a, (low, hole[2]), None, own, tone, ribs, deep, lift)
                low = hole[3]
            strip(s, (c, d), a, (low, z[1]), top, own, tone, ribs, deep, lift)


def strip(s, x, start, z, top, look, tone, rib, deep, lift):
    """A piece of one sheet between two heights."""
    if (max(top(e) for e in x) if top else z[1]) - z[0] < 0.03:
        return
    line, k = [], 0
    while start + rib * k < x[1]:
        line += [(start + rib * (k + u), deep * d) for u, d in RIB[:-1]]
        k += 1

    def out(e):
        u = ((e - start) / rib) % 1.0
        for (p, q), (r, t) in zip(RIB, RIB[1:]):
            if u <= r:
                return deep * (q + (t - q) * (u - p) / (r - p))
        return 0.0

    points = [(x[0], out(x[0])), *(p for p in line if x[0] + 0.004 < p[0] < x[1] - 0.004), (x[1], out(x[1] - 1e-6))]
    skin = [(e, -d - lift) for e, d in points] + [(e, -d - lift + 0.006) for e, d in points[::-1]]
    rings = [[(e, y, low) for e, y in skin] for low in (z[0],)]
    rings.append([(e, y, top(e) if top else z[1]) for e, y in skin])
    s.loft(rings, look, tone)


def trim(s, x, z, w, h, look=STEEL, out=0.06):
    """Bent steel around a hole in a wall of sheets, with a small roof over it."""
    civic.frame(s, x, z, w, h, look, 0.06, (-out, 0.06))
    s.loft(
        [
            [(e, y, c) for y, c in ((0.0, z + h + 0.05), (-0.14, z + h), (-0.14, z + h - 0.012), (0.0, z + h + 0.03))]
            for e in (x - w / 2 - 0.06, x + w / 2 + 0.06)
        ],
        look,
        -6,
    )


def louvre(x, z, w, h, look=STEEL):
    """Slats that let the hot air out."""

    def draw(s):
        s.box((x - w / 2 - 0.02, x + w / 2 + 0.02), (0.08, 0.10), (z - 0.02, z + h + 0.02), looks.DARK, 0, 0)
        count = max(2, round(h / 0.13))
        for i in range(count):
            with s.at(moved(x, 0.02, z + h * (i + 0.5) / count, tilt=-0.7)):
                s.box((-w / 2 + 0.04, w / 2 - 0.04), (-0.003, 0.003), (-0.075, 0.075), look, s.random.uniform(-9, 5), 0)
        trim(s, x, z, w, h, look)

    return civic.Opening(x, z, w, h, draw)


def glazing(x, z, w, h, cols, rows, look=WHITE, sill=True):
    """A window of small panes in bars of steel. Some panes are broken, and some are boards."""

    def draw(s):
        civic.dark(s, x, z, w, h)
        across, up = w / cols, h / rows
        for i in range(cols):
            for j in range(rows):
                a, c, luck = x - w / 2 + across * i, z + up * j, s.random.random()
                if luck < 0.05:
                    continue
                pane = looks.OLD_WOOD if luck < 0.08 else looks.TIN if luck < 0.11 else looks.GLASS
                y = 0.05 + s.random.uniform(-0.006, 0.006)
                s.box(
                    (a + 0.01, a + across - 0.01),
                    (y, y + 0.006),
                    (c + 0.01, c + up - 0.01),
                    pane,
                    s.random.uniform(-14, 12),
                    0,
                )
        for i in range(cols + 1):
            e, half = x - w / 2 + across * i, 0.03 if i in (0, cols) else 0.016
            s.box((e - half, e + half), (0.0, 0.08), (z, z + h), look, 0, 0)
        for j in range(rows + 1):
            c, half = z + up * j, 0.03 if j in (0, rows) else 0.016
            s.box((x - w / 2, x + w / 2), (0.004, 0.076), (c - half, c + half), look, -3, 0)
        if sill:
            civic.ledge(s, x, z - 0.03, w)

    return civic.Opening(x, z, w, h, draw)


def shut_gate(x, z, w, h, look=None):
    """A large shutter of steel slats."""

    def draw(s):
        openings.roller(s, x, z, w - 0.06, h - 0.27, 0.12)

    return civic.Opening(x, z, w, h, draw, True)


class Hall:
    """The measures of a hall of sheets with its ridge along x."""

    def __init__(self, x, y, high, rise, foot=1.1, over=0.5):
        self.x, self.y, self.high, self.rise, self.foot, self.over = x, y, high, rise, foot, over
        self.ridge = (y[0] + y[1]) / 2
        self.top = high + rise
        self.pitch = rise / (y[1] - self.ridge)
        self.eaves = high - over * self.pitch

    def gable(self, way):
        ends = ((self.y[0] - self.over, self.eaves), (self.y[1] + self.over, self.eaves))
        return roofs.Gable(way, self.ridge, self.top, ends)


def hall(s, it, look, found, posts=4, paint=BLUE, sheets=SHEETS, room=0.12):
    """The walls of a hall over a foot of blocks. `found` holds the openings of its four sides.

    The dark inside begins `room` behind the left wall.
    """
    x, y = it.x, it.y
    s.box((x[0] + room, x[1] - 0.12), (y[0] + 0.12, y[1] - 0.12), (0.12, it.high - 0.15), looks.DARK, 0, 0)
    for name in ("front", "back", "left", "right"):
        place, ends = civic.side(name, x, y)
        holes = [o.hole() for o in found.get(name, ())]
        side = name in ("left", "right")
        with s.at(place):
            low = [h for h in holes if h[2] < it.foot]
            inset = 0.02 if side else -0.05
            across, z = (ends[0] + inset, ends[1] - inset), (0.1, it.foot)
            s.wall(across, z, (-0.05, 0.11), looks.CEMENT, low, round_=civic.softness(across, z, low, 0.02))
            top = it.gable(1 if name == "right" else -1) if side else None
            siding(s, ends, (it.foot - 0.02, it.high), look, holes, top)
            for one in found.get(name, ()):
                one.draw(s)
            for e in (ends[0], ends[1]):
                s.box((e - 0.055, e + 0.055), (-0.055 + 0.006 * side, 0.05), (it.foot, it.high - 0.02), paint, 0, 0.006)
            if not side:
                for i in range(1, posts):
                    e = ends[0] + (ends[1] - ends[0]) * i / posts
                    if not any(h[0] - 0.15 < e < h[1] + 0.15 for h in holes):
                        beam(s, e, (it.foot, it.high - 0.1), paint)
                s.box(ends, (-0.05, 0.0), (it.high - 0.12, it.high + 0.02), paint, 0, 0)
    ridged(s, it, sheets)


def beam(s, x, z, look=BLUE, wide=0.11, deep=0.13):
    """An upright beam of steel in front of a wall: two flat sides and what joins them."""
    for a, b in ((-deep, -deep + 0.018), (-0.045, -0.02)):
        s.box((x - wide, x + wide), (a, b), z, look, 0, 0)
    s.box((x - 0.012, x + 0.012), (-deep + 0.015, -0.03), z, look, -8, 0)


def ridged(s, it, sheets, wide=1.06, pitch=0.265):
    """The roof of a hall, its timber, the bent sheets over its ridge, gutters and pipes."""
    x = (it.x[0] - 0.45, it.x[1] + 0.45)
    slopes = [
        roofs.Slope(x, (it.y[0] - it.over, it.eaves), (it.ridge, it.top)),
        roofs.Slope(x, (it.y[1] + it.over, it.eaves), (it.ridge, it.top)),
    ]
    for slope in slopes:
        roofs.sheets(s, slope, wide, max(2, round(slope.long / 2.9)), pitch, 0.022, 3, look=sheets, by_chance=True)
        roofs.timber(s, slope, 2.4, 4)
        for way in (-1, 1):
            edge = [
                slope.at(way * (x[1] - x[0]) / 2 + (x[0] + x[1]) / 2 - way * 0.03, along, -0.03)
                for along in (0.0, slope.long)
            ]
            roofs.beam(s, *edge, Vector((1, 0, 0)), slope.up, 0.012, 0.16, STEEL)
    roofs.ridge(s, x, it.ridge, it.top + 0.025, (it.pitch, it.pitch), 0.3, 2.6)
    for side, way in ((it.y[0], -1), (it.y[1], 1)):
        y = side + way * (it.over + 0.06)
        roofs.gutter(s, x, y, it.eaves - 0.01, 0.075)
        for e in (it.x[0] + 0.3, it.x[1] - 0.3):
            wall = side + way * 0.13
            roofs.pipe(
                s,
                [
                    (e, y, it.eaves - 0.08),
                    (e, y, it.eaves - 0.3),
                    (e, wall, it.eaves - 0.62),
                    (e, wall, 0.32),
                    (e, wall + way * 0.12, 0.2),
                ],
                0.05,
            )
    return slopes


def turbine(s, x, y, z, r=0.30):
    """A round vent of tin that the wind turns. z is where it leaves the roof."""
    with s.at(moved(x, y, z)):
        s.turned([(r * 0.95, -0.35), (r * 0.66, 0.05), (r * 0.66, 0.30)], looks.ZINC, 0, 16)
        for i in range(14):
            q = 2 * math.pi * i / 14
            rows = []
            for t in range(5):
                u = t / 4
                a, out, up = (
                    q + 0.55 * u,
                    r * (0.62 + 0.42 * math.sin(math.pi * (0.12 + 0.82 * u))),
                    0.28 + 1.05 * r * u * 1.4,
                )
                b = a + 0.32
                rows.append(
                    [
                        (out * math.cos(a), out * math.sin(a), up),
                        (out * 0.93 * math.cos(b), out * 0.93 * math.sin(b), up),
                        (out * 0.90 * math.cos(b), out * 0.90 * math.sin(b), up),
                        (out * 0.97 * math.cos(a), out * 0.97 * math.sin(a), up),
                    ]
                )
            s.loft(rows, looks.ZINC, s.random.uniform(-9, 6))
        s.turned(
            [(r * 0.72, 0.27 + 1.47 * r), (r * 0.60, 0.31 + 1.55 * r), (r * 0.1, 0.33 + 1.62 * r)], looks.ZINC, 0, 16
        )


def ladder(s, x, y, z, cage=False, look=YELLOW, wide=0.46):
    """A ladder of pipes that looks towards -y, with rings around who climbs a tall one."""
    low, high = z
    for e in (-wide / 2, wide / 2):
        s.tube([(x + e, y, low), (x + e, y, high + 0.95)], 0.024, look, 0, 7)
    for i in range(int((high - low) / 0.3)):
        c = low + 0.28 + 0.3 * i
        s.tube([(x - wide / 2, y, c), (x + wide / 2, y, c)], 0.012, look, -6, 5)
    if cage:
        turns = [math.pi + math.pi * j / 8 for j in range(9)]
        at = [low + 2.3 + 1.1 * i for i in range(int((high + 0.8 - low - 2.3) / 1.1) + 1)]
        for c in at:
            s.tube([(x + 0.35 * math.cos(q), y + 0.70 * math.sin(q), c) for q in turns], 0.014, look, 0, 4)
        for q in turns[1::2]:
            foot = (x + 0.35 * math.cos(q), y + 0.70 * math.sin(q))
            s.tube([(*foot, at[0]), (*foot, at[-1])], 0.012, look, -5, 4)


def rail(s, points, look=YELLOW, high=1.05, every=1.5):
    fittings.handrail(s, points, look, high, every, (0.52, 1.0), 0.021)


def drum(s, x, y, z=0.12, look=BRIGHT_BLUE, r=0.29):
    """A drum of oil that is shut, with its two caps."""
    with s.at(moved(x, y, z, turn=s.random.uniform(0, 6))):
        line = [(r - 0.01, 0.0), (r, 0.015)]
        for c in (0.30, 0.59):
            line += [(r, c - 0.025), (r + 0.014, c), (r, c + 0.025)]
        s.turned([*line, (r, 0.865), (r - 0.012, 0.88), (r - 0.02, 0.862), (0.02, 0.86)], look, 0, 18)
        for a, b in ((0.17, 0.035), (-0.17, 0.02)):
            s.tube([(a, 0.05, 0.855), (a, 0.05, 0.878)], b, looks.IRON, 0, 8)


def bollard(s, x, y, z=0.1):
    """A post that keeps the lorries off, with worn stripes."""
    with s.at(moved(x, y, z)):
        s.turned([(0.11, 0.0), (0.11, 0.92), (0.085, 0.99), (0.02, 1.02)], YELLOW, 0, 14)
        for c in (0.30, 0.64):
            s.turned([(0.108, c), (0.114, c + 0.005), (0.114, c + 0.15), (0.108, c + 0.155)], looks.DARK, 0, 14)


def tyre(s, x, y, z, r=0.27, thick=0.09, sides=18):
    """An old tyre that hangs on a wall."""
    rows = []
    for i in range(sides):
        a = 2 * math.pi * i / sides
        rows.append(
            [
                s.vert((x + q * math.cos(a), y + d, z + q * math.sin(a)))
                for q, d in (
                    (r - thick, -0.055),
                    (r + thick * 0.5, -0.09),
                    (r + thick, -0.06),
                    (r + thick, 0.06),
                    (r + thick * 0.5, 0.09),
                    (r - thick, 0.055),
                )
            ]
        )
    new = s.mesh.faces.new
    s.close(
        [
            new((rows[i][j], rows[i][(j + 1) % 6], rows[(i + 1) % sides][(j + 1) % 6], rows[(i + 1) % sides][j]))
            for i in range(sides)
            for j in range(6)
        ],
        looks.RUBBER,
    )


def rounded(points, r, steps=5):
    """The same way with round corners."""
    points = [Vector(p) for p in points]
    line = [points[0]]
    for a, b, c in zip(points, points[1:], points[2:]):
        p, q = b + (a - b).normalized() * r, b + (c - b).normalized() * r
        line += [p.lerp(b, t).lerp(b.lerp(q, t), t) for t in (i / steps for i in range(steps + 1))]
    return [*line, points[-1]]


def pipe(s, points, r, look, bend=0.35, sides=12, flanges=()):
    """A pipe with round corners. `flanges` are shares of its first and last straight piece, 0 to 1 and 1 to 2."""
    points = [Vector(p) for p in points]
    s.tube(rounded(points, bend) if len(points) > 2 else points, r, look, 0, sides)
    for t in flanges:
        a, b = (points[0], points[1]) if t < 1 else (points[-2], points[-1])
        p, way = a.lerp(b, t % 1 if t < 2 else 1), (b - a).normalized()
        flange(s, p, way, r)


def flange(s, p, way, r):
    """Two plates with bolts, where two pipes meet."""
    p = Vector(p)
    for d in (-0.028, 0.004):
        s.tube([p + way * d, p + way * (d + 0.024)], r * 1.25 + 0.045, looks.IRON, 4, 14)
    side = way.orthogonal().normalized()
    other = way.cross(side)
    for i in range(6):
        q = math.pi * i / 3
        c = p + (side * math.cos(q) + other * math.sin(q)) * (r * 1.1 + 0.03)
        s.tube([c - way * 0.045, c + way * 0.045], 0.012, looks.IRON, 0, 5)


def handwheel(s, x, y, z, r=0.2):
    """The wheel of a valve on its upright stem."""
    s.tube([(x, y, z - 0.45), (x, y, z + 0.04)], 0.022, looks.IRON, 0, 7)
    ring = [(x + r * math.cos(math.pi * i / 8), y + r * math.sin(math.pi * i / 8), z) for i in range(17)]
    for a, b in zip(ring, ring[1:]):
        s.tube([a, b], 0.018, RED, 0, 6)
    for i in range(4):
        q = math.pi * i / 2 + 0.3
        s.tube([(x, y, z), (x + r * math.cos(q), y + r * math.sin(q), z)], 0.012, RED, -5, 5)


def slab(s, x, y, look=looks.GREY_BLOCK, high=0.14, piece=3.4):
    """A floor of concrete, cast field by field."""
    count = [max(1, round((b - a) / piece)) for a, b in (x, y)]
    for i in range(count[0]):
        for j in range(count[1]):
            a, b = (x[1] - x[0]) / count[0], (y[1] - y[0]) / count[1]
            up = high + s.random.uniform(-0.008, 0.0)
            s.box(
                (x[0] + a * i, x[0] + a * (i + 1) - 0.012),
                (y[0] + b * j, y[0] + b * (j + 1) - 0.012),
                (0.0, up),
                look,
                s.random.uniform(-7, 6),
                0.015,
            )
