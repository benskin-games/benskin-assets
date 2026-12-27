"""The pieces of the mosques: pointed arches, screens of green wood, minarets, crescents and shoe racks."""

import math

from . import civic, grand, looks, openings, roofs
from .grand import GOLD, WHITE_WALL
from .solid import mixed, moved

OCHRE = (mixed(laterite_dust=0.70, street_lamp=0.20, laterite=0.10), "plaster")
ROOF_GREEN = (mixed(foliage=0.66, sheet_metal=0.22, cloth_blue=0.12), "sheet")
DOME_GREEN = (mixed(foliage=0.52, sky_day=0.30, cloth_blue=0.18), "coat")
GREEN = (mixed(foliage=0.80, sky_night=0.20), "paint")
RED = (mixed(laterite=0.74, laterite_dust=0.18, bike_red=0.08), "plaster")
OLD_WALL = (mixed(wall_cream=0.80, laterite_dust=0.20), "plaster")
GREEN_FOOT = (GREEN[0], "plaster")
TILE = (mixed(wall_cream=0.88, sky_day=0.12), "coat")
CARPET = (mixed(bike_red=0.55, laterite_wet=0.45), "cloth")
RISE = math.sqrt(2)
SHOES = (looks.DARK, looks.WOOD, looks.BLUE, looks.DARK, looks.RED, looks.LEAF, looks.WHITE)


def pointed(x, r, spring, steps=8):
    """The edge of a pointed arch over a hole of half width r."""
    return grand.arch(x, r, spring, r * RISE, 0.5, steps)


def frame(s, x, r, spring, look=WHITE_WALL, wide=0.13, y=(-0.07, 0.03), foot=None, steps=8):
    """The moulding around an arch, down to its foot when one is given."""
    line = pointed(x, r, spring, steps)
    if foot is not None:
        line = [(x - r, foot), *line, (x + r, foot)]
    grand.ribbon(s, line, wide, y, look)


def arcade(s, ends, z, count, pier, spring, depth, look, rim=WHITE_WALL, foot=True, steps=8):
    """A wall of pointed arches with caps on its piers. Gives the middle of each arch, and half its width."""
    step = (ends[1] - ends[0] - pier) / count
    r = (step - pier) / 2
    middles = [ends[0] + pier / 2 + step * (i + 0.5) for i in range(count)]
    found = [(x, r, spring, r * RISE) for x in middles]
    grand.arcade(s, ends, z, depth, look, found, rim, 0.5, 0.13, steps)
    for i in range(count + 1):
        a = ends[0] + step * i - 0.05
        s.box((a, a + pier + 0.1), (depth[0] - 0.09, depth[1] + 0.05), (spring - 0.12, spring + 0.03), rim, 0, 0.018)
        if foot:
            s.box((a, a + pier + 0.1), (depth[0] - 0.08, depth[1] + 0.05), (z[0], z[0] + 0.28), rim, -10, 0.018)
    return middles, r


def lattice(x, z, w, h, cols=3, rows=4, look=GREEN):
    """A window behind a screen of green wood."""

    def draw(s):
        civic.dark(s, x, z, w, h)
        for i in range(cols + 1):
            e = x - w / 2 + w * i / cols
            s.box((e - 0.03, e + 0.03), (-0.05, 0.03), (z - 0.03, z + h + 0.03), look, s.random.uniform(-5, 5), 0)
        for i in range(rows + 1):
            c = z + h * i / rows
            s.box((x - w / 2 - 0.03, x + w / 2 + 0.03), (-0.04, 0.025), (c - 0.03, c + 0.03), look, 0, 0)
        civic.ledge(s, x, z - 0.02, w)

    return civic.Opening(x, z, w, h, draw)


def lancet(x, z, r, spring, wall, look=looks.WHITE_PAINT):
    """A window of glass under a pointed top. `spring` is a height over the foot."""
    return grand.arched(x, z, 2 * r, spring, r * RISE, look, WHITE_WALL, 0.5, wall)


def niche(s, x, z, r, spring, look=looks.DARK, rim=WHITE_WALL, wide=0.1, steps=6):
    """The same shape on a wall without a hole. The wall is y = 0."""
    s.plate([(x - r, z), *pointed(x, r, z + spring, steps), (x + r, z)], (-0.012, 0.02), look)
    if rim:
        frame(s, x, r, z + spring, rim, wide, (-0.06, 0.02), z, steps)


def doors(x, z, r, spring, wall, open_=0.0, wood=looks.WOOD):
    """Two leaves under a pointed top. Behind them lies a red carpet."""

    def draw(s):
        high = spring + r * RISE
        if open_:
            openings.room(s, x, z, 2 * r, high, 1.6, looks.CREAM, civic.THICK, floor=CARPET)
            for i in range(3):
                s.box((x - r, x + r), (0.5 + 0.4 * i, 0.54 + 0.4 * i), (z + 0.013, z + 0.02), looks.YELLOW_CLOTH, 0, 0)
        else:
            civic.dark(s, x, z, 2 * r, high)
        line = pointed(x, r, z + spring)
        grand.spandrels(s, line, z + high, (0.004, civic.THICK), wall)
        frame(s, x, r, z + spring, WHITE_WALL, 0.16, (-0.08, 0.02), z)
        half = pointed(0, r - 0.02, spring - 0.02)
        for way in (-1, 1):
            part = [p for p in half if p[0] * way >= -1e-6]
            part = part if way > 0 else part[::-1]
            with s.at(moved(x + way * (r - 0.01), 0.05, z + 0.01, turn=way * open_)):
                outline = [(a - way * (r - 0.02), b) for a, b in [(0, 0), *part, (way * (r - 0.02), 0)]]
                s.plate(outline, (-0.02, 0.02), wood, 0)
                for low, up in ((0.12, 0.9), (1.02, spring - 0.05)):
                    a, b = sorted((-way * 0.09, -way * (r - 0.10)))
                    s.box((a, b), (-0.04, 0.0), (low, up), wood, 8, 0.012)
                    s.box((a + 0.07, b - 0.07), (-0.052, 0.0), (low + 0.07, up - 0.07), wood, -6, 0.008)
                with s.at(moved(-way * (r - 0.06), -0.02, 1.0, tilt=math.pi / 2)):
                    s.turned([(0.02, 0), (0.035, 0.05), (0.015, 0.08)], GOLD, 0, 8)

    return civic.Opening(x, z, 2 * r, spring + r * RISE, draw, True)


def crescent(s, x, y, z, r, look=GOLD, lean=0.0, thick=0.12):
    """A thin moon that stands on edge and opens upwards."""
    n, a0 = 14, 0.62
    outer = [
        (
            r * math.cos(math.pi / 2 + a0 + (math.tau - 2 * a0) * i / n),
            r * math.sin(math.pi / 2 + a0 + (math.tau - 2 * a0) * i / n),
        )
        for i in range(n + 1)
    ]
    up, q = 0.34 * r, 0.80 * r
    a = math.atan2(outer[-1][1] - up, outer[-1][0])
    b = -math.pi - a
    inner = [(q * math.cos(a + (b - a) * i / n), up + q * math.sin(a + (b - a) * i / n)) for i in range(1, n)]
    with s.at(moved(x, y, z, roll=lean)):
        s.plate(outer + inner, (-r * thick, r * thick), look)


def finial(s, x, y, z, k=1.0):
    """Balls of gilded tin on a rod, and the moon above them."""
    line = [
        (0.05, -0.1),
        (0.16, 0.05),
        (0.20, 0.18),
        (0.13, 0.32),
        (0.04, 0.40),
        (0.04, 0.55),
        (0.12, 0.64),
        (0.13, 0.74),
        (0.05, 0.84),
        (0.025, 1.2),
    ]
    with s.at(moved(x, y, z)):
        s.turned([(r * k, h * k) for r, h in line], GOLD, 0, 14)
        crescent(s, 0, 0, 1.42 * k, 0.26 * k)


def star(s, x, y, z, r):
    points = []
    for i in range(10):
        q = r if i % 2 == 0 else r * 0.42
        points.append((x + q * math.sin(math.pi * i / 5), z + q * math.cos(math.pi * i / 5)))
    s.plate(points, (y - 0.03, y + 0.02), GOLD)


def shield(s, z, r=0.52):
    """The round sign with the moon and its star. The wall is y = 0."""
    with s.at(moved(z=z, tilt=math.pi / 2)):
        s.turned([(r * 1.27, -0.02), (r * 1.27, 0.08), (r * 1.06, 0.12), (r, 0.05), (r, 0)], WHITE_WALL, 0, 30)
        s.turned([(r * 1.02, -0.02), (r * 1.02, 0.06)], (GREEN[0], "coat"), 0, 30)
    crescent(s, -0.05, -0.08, z - 0.02, r * 0.65, GOLD, -1.2)
    star(s, r * 0.27, -0.08, z + 0.01, r * 0.29)


def rail(s, x, r, z, look=GREEN):
    """A rail of green bars between two piers."""
    for c, half in ((0.95, 0.04), (0.18, 0.025)):
        s.box((x - r, x + r), (-half, half), (z + c - half, z + c + half), look, 0, 0.01 if half > 0.03 else 0)
    for i in range(1, 8):
        e = x - r + 2 * r * i / 8
        s.box((e - 0.014, e + 0.014), (-0.014, 0.014), (z + 0.18, z + 0.95), look, s.random.uniform(-5, 5), 0)


def rack(s, x, y, z, w, rows=3):
    """The shoes of who is inside, in pairs on their boards."""
    for e in (x - w / 2, x + w / 2):
        s.box((e - 0.03, e + 0.03), (y - 0.18, y + 0.18), (z, z + 0.14 + 0.32 * rows), looks.OLD_WOOD, 0, 0.006)
    count = int(w / 0.30)
    for i in range(rows):
        c = z + 0.12 + 0.32 * i
        s.box((x - w / 2, x + w / 2), (y - 0.18, y + 0.18), (c - 0.03, c), looks.OLD_WOOD, 5, 0)
        for j in range(count):
            if s.random.random() < 0.28:
                continue
            look = s.random.choice(SHOES)
            for e in (-0.055, 0.055):
                a = x - w / 2 + 0.17 + j * (w - 0.34) / max(1, count - 1) + e
                s.box((a - 0.042, a + 0.042), (y - 0.16, y + 0.10), (c, c + 0.025), look, 0, 0)
                s.box((a - 0.04, a + 0.04), (y - 0.13, y - 0.02), (c + 0.02, c + 0.075), look, 8, 0.012)


def kettle(s, x, y, z, turn, look, band=looks.WHITE):
    """The plastic kettle for washing before prayer."""
    with s.at(moved(x, y, z, turn=turn)):
        s.turned([(0.075, 0), (0.10, 0.02), (0.115, 0.09), (0.11, 0.17), (0.07, 0.24), (0.05, 0.27)], look, 0, 14)
        s.turned([(0.113, 0.10), (0.119, 0.105), (0.115, 0.15), (0.109, 0.155)], band, 0, 14)
        s.turned([(0.05, 0.265), (0.06, 0.30), (0.02, 0.325)], band, 0, 12)
        s.tube([(0.10, 0, 0.08), (0.17, 0, 0.13), (0.20, 0, 0.22), (0.235, 0, 0.245)], 0.018, look, 6, 7)
        s.tube([(-0.05, 0, 0.27), (-0.13, 0, 0.27), (-0.155, 0, 0.19), (-0.11, 0, 0.10)], 0.014, look, -8, 7)


class CutRoof:
    """Four slopes that end at a flat top, on which a dome or a spire stands."""

    def __init__(self, half, flat, low, high):
        self.half, self.flat, self.low, self.high = half, flat, low, high

    def sides(self):
        for quarter in range(4):
            (wide, deep), (end, top) = (e if quarter % 2 == 0 else e[::-1] for e in (self.half, self.flat))
            slope = roofs.Slope((-wide, wide), (-deep, self.low), (-top, self.high))

            def reach(x, wide=wide, run=wide - end, long=slope.long):
                return max(0.03, long * min(1.0, (wide - abs(x)) / run))

            yield quarter * math.pi / 2, slope, reach

    def draw(self, s, wide, pitch, deep, overlap, look=ROOF_GREEN, edge=WHITE_WALL):
        """Its sheets, a board under their edge, and the caps on its four corners."""
        under = []
        for (a, b), z in ((self.half, self.low - 0.13), (self.half, self.low - 0.05), (self.flat, self.high - 0.07)):
            a, b = a - 0.12, b - 0.12
            under.append([(-a, -b, z), (a, -b, z), (a, b, z), (-a, b, z)])
        s.loft(under, looks.OLD_WOOD)
        roofs.laid(s, self, wide, pitch, deep, 4, overlap, look, 0.9)
        corners = [roofs.Vector((*e, z)) for e, z in ((self.half, self.low + 0.03), (self.flat, self.high + 0.03))]
        for a in (-1, 1):
            for b in (-1, 1):
                ends = [roofs.Vector((a * p.x, b * p.y, p.z)) for p in corners]
                fall = (self.high - self.low) / (self.half[1] - self.flat[1]) / RISE
                roofs.cap(s, *ends, fall, 0.2, 2.2, look)
        for y in (-1, 1):
            a, b = self.half
            for turn, long, away in ((0.0, a, b), (math.pi / 2, b, a)):
                with s.at(moved(turn=turn)):
                    s.box(
                        (-long - 0.05, long + 0.05),
                        (y * away - 0.06, y * away + 0.06),
                        (self.low - 0.24, self.low - 0.02),
                        edge,
                        0,
                        0.02,
                    )


def minaret(s, x, y, one, two, three, k=1.0):
    """A square foot, a round shaft with two galleries, a lantern and a green cap. The heights are of its floors."""
    b, foot = 1.7 * k, one * 0.46
    with s.at(moved(x, y)):
        s.box((-b - 0.18, b + 0.18), (-b - 0.18, b + 0.18), (0, 0.45), looks.CEMENT, 0, 0.04, 2)
        s.box((-b, b), (-b, b), (0.44, foot), OCHRE, 0, 0.05, 2)
        s.box((-b - 0.12, b + 0.12), (-b - 0.12, b + 0.12), (foot - 0.04, foot + 0.22), WHITE_WALL, 0, 0.04, 2)
        for a in range(4):
            with s.at(moved(turn=a * math.pi / 2)), s.at(moved(y=-b)):
                niche(s, 0, 1.0, b * 0.5, foot - 3.0, OCHRE if a else looks.WOOD, WHITE_WALL, 0.12, 8)
                if a == 0:
                    for e in (-1, 1):
                        for low in (1.15, 2.1):
                            c, d = sorted((e * 0.06, e * (b * 0.5 - 0.08)))
                            s.box((c, d), (-0.035, 0), (low, low + 0.8), looks.WOOD, 8, 0.012)
        r0, r1, r2, n = 1.28 * k, 1.08 * k, 0.74 * k, 22
        s.turned([(b * 1.05, foot + 0.2), (r0 + 0.10, foot + 0.95), (r0, foot + 1.2), (r0 * 0.95, one)], OCHRE, 0, n)
        rings = ((foot + 1.9, r0), (one - 1.3, r0), (one + 3.2, r1), (two - 1.3, r1))
        for z, r in rings:
            s.turned(
                [(r - 0.06, z), (r + 0.04, z + 0.03), (r + 0.04, z + 0.36), (r - 0.06, z + 0.39)], GREEN_FOOT, 0, n
            )
        gallery(s, one + 0.4, r0 * 0.95, 1.95 * k, n)
        s.turned([(r1, one + 0.3), (r1 * 0.94, two)], OCHRE, 0, n)
        for a in range(4):
            with s.at(moved(turn=a * math.pi / 2 + 0.4)), s.at(moved(y=-r1 * 0.985)):
                niche(s, 0, one + 0.5, 0.32 * k, 1.4, looks.DARK, WHITE_WALL, 0.09)
        gallery(s, two + 0.4, r1 * 0.94, 1.62 * k, n)
        s.turned([(r2, two + 0.3), (r2, three)], OCHRE, 0, n)
        s.turned(
            [(r2 - 0.02, three - 0.1), (r2 + 0.26, three + 0.05), (r2 + 0.28, three + 0.18), (r2, three + 0.24)],
            WHITE_WALL,
            0,
            n,
        )
        cap = [(1.02, 0.22), (1.08, 0.55), (0.98, 0.95), (0.66, 1.45), (0.30, 1.85), (0.08, 2.1)]
        s.turned([(r2 * r, three + z) for r, z in cap], DOME_GREEN, 0, n)
        for a in range(5):
            with s.at(moved(turn=a * math.pi * 0.4)), s.at(moved(y=-r2 * 0.985)):
                niche(s, 0, two + 0.55, 0.19 * k, three - two - 1.5, looks.DARK, None)
        finial(s, 0, 0, three + 2.1, 0.9 * k)
        for i in range(0, 4, 1 if k > 1 else 2):
            a = i * math.pi / 2 + 0.5
            u, v = math.sin(a), -math.cos(a)
            s.tube(
                [(u * 1.55 * k, v * 1.55 * k, two + 1.4), (u * 1.55 * k, v * 1.55 * k, two + 1.72)],
                0.03,
                looks.IRON,
                0,
                6,
            )
            grand.loudspeaker(s, u * 1.62 * k, v * 1.62 * k, two + 1.78, a, 1.15)


def gallery(s, z, r, out, n):
    """A round balcony on a cornice, with a wall that has slots."""
    foot = [(r - 0.05, -0.75), (r + 0.16, -0.52), (out - 0.20, -0.14), (out, -0.08), (out, 0.06), (r - 0.05, 0.10)]
    s.turned([(a, z + b) for a, b in foot], WHITE_WALL, 0, n)
    count = 11
    for i in range(count):
        turns = [math.tau * (i + 0.17 + 0.83 * j / 3) / count for j in range(4)]
        rings = []
        for a in turns:
            c, d = math.cos(a), math.sin(a)
            rings.append(
                [
                    (c * q, d * q, z + h)
                    for q, h in ((out - 0.13, 0.05), (out - 0.02, 0.05), (out - 0.02, 0.95), (out - 0.13, 0.95))
                ]
            )
        s.loft(rings, OCHRE, s.random.uniform(-3, 3))
    for low, high in ((0.04, 0.24), (0.78, 0.96)):
        rings = []
        for j in range(n + 1):
            a = math.tau * j / n
            c, d = math.cos(a), math.sin(a)
            rings.append(
                [
                    (c * q, d * q, z + h)
                    for q, h in ((out - 0.12, low), (out - 0.03, low), (out - 0.03, high), (out - 0.12, high))
                ]
            )
        s.loft(rings, OCHRE, -4)
    rings = []
    for j in range(n + 1):
        a = math.tau * j / n
        c, d = math.cos(a), math.sin(a)
        rings.append(
            [
                (c * q, d * q, z + h)
                for q, h in ((out - 0.17, 0.95), (out + 0.04, 0.95), (out + 0.04, 1.05), (out - 0.17, 1.05))
            ]
        )
    s.loft(rings, WHITE_WALL)
