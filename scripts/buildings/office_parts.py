"""The pieces of the ministries: fins of concrete, bands of windows, folded roofs, flags, and the fence of a yard."""

import math

from . import civic, fittings, grand, looks, police_hut, roofs, things, works
from .solid import mixed, moved

SAND_WALL = (mixed(wall_cream=0.72, laterite_dust=0.28), "plaster")
UMBER = (mixed(laterite_wet=0.62, laterite_dust=0.20, wall_cream=0.18), "plaster")
OCHRE = (mixed(laterite_dust=0.70, wall_cream=0.22, ripe_plantain=0.08), "plaster")
BURNT = (mixed(laterite=0.55, laterite_dust=0.33, laterite_wet=0.12), "plaster")
SOFT_BLUE = (mixed(cloth_blue=0.46, sheet_metal=0.38, wall_cream=0.16), "plaster")
FRAME = (mixed(sheet_metal=0.62, wall_cream=0.38), "paint")
BLINDS = (looks.PALE_CLOTH, looks.PALE_CLOTH, looks.YELLOW_CLOTH, looks.GREEN_CLOTH)


def smooth(points, n):
    """More points on the way through these ones, without a sharp turn."""
    found, last = [], len(points) - 1
    for i in range(last):
        a, b, c, d = (points[max(0, min(last, i + j))] for j in (-1, 0, 1, 2))
        for k in range(n):
            t = k / n
            found.append(
                tuple(
                    0.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - e) * t * t + (3 * q - p - 3 * r + e) * t**3)
                    for p, q, r, e in zip(a, b, c, d)
                )
            )
    return [*found, tuple(points[-1])]


def fin(s, outer, inner, wide, look, tone=0.0, n=2, soft=0.05):
    """A curved fin of concrete. `outer` holds (out, z) up its outer edge, and `inner` comes back down.

    `wide` is how thick it is at its foot and at its top. It stands at x = 0 and looks towards -y.
    """
    up, down = smooth(outer, n), smooth(inner, max(1, n // 2))
    line = up + down
    low, high = min(p[1] for p in line), max(p[1] for p in line)

    def ring(way, narrow, cut=False):
        found, step = [], soft * cut
        for i, (out, z) in enumerate(line):
            half = (wide[0] + (wide[1] - wide[0]) * (z - low) / (high - low)) / 2
            at_edge = i < len(up)
            found.append((way * (half - narrow), -(out - step * at_edge), z - step * (i == len(up) - 1)))
        return found

    s.loft([ring(-1, 0.0, True), ring(-1, soft), ring(1, soft), ring(1, 0.0, True)], look, tone)


def window(s, x, z, w, h, count=3, look=FRAME, over=0.68, sides=True, out=0.09):
    """A window that stands in front of a dark wall at y = 0. `over` is where its upper panes begin."""
    a, step = x - w / 2, w / count
    if s.random.random() < 0.4:
        low = s.random.choice((0.1, 0.35, 0.5, 0.62)) * h
        half = 0 if count < 2 or s.random.random() < 0.5 else step * (count // 2)
        s.box(
            (a + 0.03 + half, x + w / 2 - 0.03),
            (-0.022, -0.012),
            (z + low, z + h - 0.02),
            s.random.choice(BLINDS),
            0,
            0,
        )
    split = z + h * over if over else z + h
    for i in range(count):
        c, d = a + step * i, a + step * (i + 1)
        y = -0.045 - 0.014 * (i % 2)
        s.box((c, d), (y, y + 0.006), (z, split), looks.GLASS, s.random.uniform(-9, 9), 0)
        if over:
            tilt = s.random.choice((0, 0, 0, 0, 0.35))
            with s.at(moved((c + d) / 2, -0.05, z + h, tilt=-tilt)):
                s.box(
                    (-step / 2, step / 2), (-0.003, 0.003), (split - z - h, 0), looks.GLASS, s.random.uniform(-6, 12), 0
                )
    for i in range(0 if sides else 1, count + (1 if sides else 0)):
        e, half = a + step * i, 0.032 if 0 < i < count else 0.04
        s.box((e - half, e + half), (-out, 0.02), (z, z + h), look, -4, 0)
    for c in (z, z + h, split) if over else (z, z + h):
        s.box((a, a + w), (-out + 0.004, 0.02), (c - 0.03, c + 0.03), look, 0, 0)


def glass_front(s, x, z, w, h, count, doors=0, look=FRAME):
    """A wall of glass at y = 0 with posts, and `doors` leaves with long handles in its middle."""
    step = w / count
    for i in range(count):
        c = x - w / 2 + step * i
        s.box((c, c + step), (-0.02, -0.012), (z, z + h), looks.GLASS, s.random.uniform(-7, 7), 0)
    for i in range(count + 1):
        c = x - w / 2 + step * i
        s.box((c - 0.045, c + 0.045), (-0.10, 0.02), (z, z + h), look, -4, 0)
    for c in (z + 0.045, z + h * 0.74, z + h - 0.045):
        s.box((x - w / 2, x + w / 2), (-0.095, 0.02), (c - 0.045, c + 0.045), look, 0, 0)
    for i in range(doors // 2):
        c = x + (i * 2 - doors // 2 + 1) * step
        for e in (c - 0.13, c + 0.13):
            s.tube(
                [(e, -0.06, z + 0.75), (e, -0.18, z + 0.8), (e, -0.18, z + 1.4), (e, -0.06, z + 1.45)],
                0.018,
                look,
                14,
                6,
            )
        for e in (c - step, c):
            s.box((e + 0.05, e + step - 0.05), (-0.085, 0.0), (z + 0.09, z + 0.32), look, -9, 0)


def folded(s, x, n, y, z, high, thick, look, tone=0.0, lip=True):
    """A roof of folded concrete, with a lip at its two ends."""
    w, line, q = (x[1] - x[0]) / n, [], 0.16
    for i in range(n):
        a = x[0] + w * i
        line.append((a + q * w * 0.5, z + q * high) if i else (a, z))
        line += [(a + w * (0.5 - q * 0.5), z + high * (1 - q)), (a + w * 0.5, z + high * (1 - q * 0.45))]
        line.append((a + w * (0.5 + q * 0.5), z + high * (1 - q)))
        line += [(a + w * (1 - q * 0.5), z + q * high), (a + w, z + q * high * 0.5)] if i < n - 1 else [(a + w, z)]

    def body(ends, t, up, tone):
        outline = [(a, b + up) for a, b in line] + [(a, b + up - t) for a, b in line[::-1]]
        s.plate(outline, ends, look, tone)

    # The concrete was poured in lengths, and each has a joint after it.
    count = max(1, round((y[1] - y[0]) / 3.2))
    for i in range(count):
        a, b = (y[0] + (y[1] - y[0]) * (i + k) / count for k in (0, 1))
        body((a, b - (0.012 if i < count - 1 else 0)), thick, 0, tone + s.random.uniform(-4, 4))
    if lip:
        body((y[0] - 0.09, y[0] + 0.14), thick + 0.14, 0.07, tone + 5)
        body((y[1] - 0.14, y[1] + 0.09), thick + 0.14, 0.07, tone + 5)


def flags(s, xs, y, high):
    """Three masts: the colour of the night, the flag of the country, and gold."""
    for i, x in enumerate(xs):
        with s.at(moved(x, y)):
            s.turned([(0.44, 0), (0.44, 0.2), (0.4, 0.26), (0.2, 0.36), (0.1, 0.42)], looks.CEMENT, 0, 16)
            s.tube([(0, 0, 0.35), (0, 0, high)], 0.07, works.WHITE, 0, 10, 0.04)
            s.turned(
                [(0.03, high - 0.04), (0.12, high + 0.05), (0.09, high + 0.18), (0.02, high + 0.21)], grand.GOLD, 0, 10
            )
            s.tube([(0.09, 0, 1.2), (0.075, 0, high - 0.1)], 0.008, looks.WHITE, -8, 4)
        if i == 1:
            police_hut.flag(s, x + 0.05, y, high - 0.12, 2.3, 1.4)
        else:
            look = police_hut.GOLD if i else police_hut.NAVY
            grand.flag(s, x + 0.05, y, high - 1.52, 2.3, 1.4, [look, look], waves=2.1 + 0.2 * i)


def fence(s, x, y):
    """A low wall with iron spears on it, between two posts."""
    s.box(x, (y - 0.14, y + 0.14), (0.0, 0.72), SAND_WALL, 0, 0.02)
    s.box(x, (y - 0.19, y + 0.19), (0.70, 0.83), grand.WHITE_WALL, -6, 0.025)
    for z in (1.0, 1.95):
        s.box(x, (y - 0.026, y + 0.026), (z, z + 0.05), looks.IRON, 0, 0)
    count = round((x[1] - x[0]) / 0.31)
    for i in range(count):
        with s.at(moved(x[0] + (x[1] - x[0]) * (i + 0.5) / count, y)):
            s.box((-0.014, 0.014), (-0.014, 0.014), (0.8, 2.12), looks.IRON, 0, 0)
            s.turned([(0.015, 2.10), (0.045, 2.19), (0.004, 2.40)], looks.IRON, 6, 4)


def fence_post(s, x, y, high, half=0.24):
    s.box((x - half, x + half), (y - half, y + half), (0, high), SAND_WALL, 0, 0.03, 2)
    e = half + 0.07
    s.box((x - e, x + e), (y - e, y + e), (high - 0.02, high + 0.12), grand.WHITE_WALL, -6, 0.03, 2)
    with s.at(moved(x, y, high)):
        ball = [(0.1, 0.10), (0.09, 0.16), (0.19, 0.27), (0.2, 0.36), (0.14, 0.5), (0.02, 0.56)]
        s.turned(ball, grand.WHITE_WALL, -4, 14)


def booth(s, x, y):
    """The booth of the guard, with a stool and a small roof of sheets."""
    s.box((x - 0.95, x + 0.95), (y - 0.85, y + 0.85), (0, 0.16), grand.EARTH_FLOOR, 0, 0.03)
    sides = {
        "front": [civic.panes(x, 1.05, 1.1, 0.95, FRAME, 2)],
        "left": [civic.panes(-y, 1.05, 0.9, 0.95, FRAME, 2)],
        "right": [civic.door(y, 0.16, 0.74, 1.95, looks.WOOD, open_=0.6)],
    }
    civic.hull(s, (x - 0.8, x + 0.8), (y - 0.7, y + 0.7), (0.1, 2.42), SAND_WALL, sides, UMBER, 0.8)
    with s.at(moved(x, y)):
        slope = roofs.Slope((-1.15, 1.15), (-1.1, 2.46), (1.05, 2.76))
        roofs.sheets(s, slope, 0.8, 1, 0.16, 0.02, 4, look=looks.ZINC)
        s.box((-0.8, 0.8), (-0.7, 0.68), (2.38, 2.50), looks.OLD_WOOD, 0, 0)
    with s.at(moved(y=y - 0.7)):
        things.lamp(s, x - 0.66, 2.2)


def yard(s, y, back):
    """The fence along the road, an open gate and the booth of the guard. The path ends at `back`."""
    for way in (-1, 1):
        fence(s, sorted((way * 2.55, way * 7.55)), y)
        fence(s, sorted((way * 8.05, way * 12.85)), y)
        fence_post(s, way * 2.3, y, 2.75)
        for x in (7.8, 13.1):
            fence_post(s, way * x, y, 2.3)
        with s.at(moved(way * 2.05, y + 0.1, turn=math.pi / 2 - way * 0.12)):
            for z in (0.12, 1.0, 2.05):
                s.box((0, 1.95), (-0.028, 0.028), (z, z + 0.055), looks.IRON, 0, 0)
            for i in range(11):
                x, top = 0.03 + 0.189 * i, 2.14 + 0.12 * math.sin(math.pi * i / 10)
                s.box((x - 0.013, x + 0.013), (-0.013, 0.013), (0.1, top), looks.IRON, 0, 0)
            s.box((0.02, 1.93), (-0.006, 0.006), (0.15, 1.0), looks.IRON, 5, 0)
        for i in range(5):
            x = way * (4.6 + i * 1.75)
            grand.bush(s, x, y + 0.95, 0.0, 0.62, 1.05, 22)
    s.box((-2.0, 2.0), (y - 0.2, back + 0.3), (0, 0.06), grand.EARTH_FLOOR, 0, 0.015)
    booth(s, 4.1, y + 1.75)
    with s.at(moved(y=y - 0.23)):
        light(s, -2.3, 2.35)


def seat(s, x, y, z):
    """A bench with a back, on two feet of concrete."""
    for i in range(3):
        s.box(
            (x - 0.95, x + 0.95),
            (y - 0.24 + 0.17 * i, y - 0.10 + 0.17 * i),
            (z + 0.42, z + 0.47),
            looks.OLD_WOOD,
            0,
            0.006,
        )
    for i in range(2):
        s.box(
            (x - 0.95, x + 0.95),
            (y + 0.27, y + 0.31),
            (z + 0.60 + 0.18 * i, z + 0.73 + 0.18 * i),
            looks.OLD_WOOD,
            0,
            0.006,
        )
    for e in (x - 0.72, x + 0.72):
        s.box((e - 0.045, e + 0.045), (y - 0.22, y + 0.24), (z, z + 0.42), looks.CEMENT, 0, 0.012)
        s.box((e - 0.035, e + 0.035), (y + 0.2, y + 0.27), (z + 0.3, z + 0.95), looks.CEMENT, 0, 0.01)


def pot(s, x, y, z, size=1.0):
    with s.at(moved(x, y, z)):
        k = size
        line = [
            (0.24 * k, 0),
            (0.36 * k, 0.45 * k),
            (0.40 * k, 0.46 * k),
            (0.40 * k, 0.53 * k),
            (0.32 * k, 0.53 * k),
            (0.31 * k, 0.45 * k),
        ]
        s.turned(line, looks.CLAY, 0, 16)
        grand.bush(s, 0, 0, 0.42 * k, 0.62 * k, 0.95 * k, 22)


def column(s, x, y, line, look, sides=16):
    with s.at(moved(x, y)):
        s.turned(line, look, 0, sides)


def dish(s, x, y, z, r=0.7):
    """A large dish on a flat roof."""
    s.tube([(x, y, z), (x, y, z + 0.95)], 0.04, looks.IRON, 0, 6)
    with s.at(moved(x, y - 0.1, z + 1.0, tilt=1.0)):
        s.turned(
            [(0.04, 0), (r * 0.6, 0.09), (r, 0.26), (r * 0.98, 0.28), (r * 0.58, 0.12), (0.04, 0.04)],
            looks.WHITE,
            -8,
            20,
        )
        s.tube([(0, -r * 0.9, 0.25), (0, 0, 0.75)], 0.015, looks.IRON, 0, 4)
        s.tube([(0, -0.03, 0.70), (0, 0.03, 0.82)], 0.04, looks.WHITE, -14, 8)


def coolers(s, places):
    for x, z in places:
        fittings.cooler(s, x, z, 1.4)


def light(s, x, z):
    """A lamp on an arm. The wall is y = 0."""
    s.tube([(x, 0.01, z), (x, -0.25, z + 0.08), (x, -0.3, z - 0.02)], 0.02, looks.IRON, 0, 6)
    with s.at(moved(x, -0.3, z)):
        s.turned([(0.05, 0.0), (0.13, -0.14), (0.12, -0.3), (0.03, -0.33)][::-1], looks.BULB, 0, 10)
