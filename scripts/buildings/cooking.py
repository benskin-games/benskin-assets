"""Pots, bowls and food of the people who cook beside the road. Each thing stands on z."""

import math

from . import looks
from .solid import mixed, moved

ALUMINIUM = (mixed(sheet_metal=0.90, wall_cream=0.10), "plain")
SOOT = (mixed(charcoal=0.94, laterite_wet=0.06), "plain")
DOUGH = (mixed(laterite=0.52, ripe_plantain=0.42, charcoal=0.06), "plain")
SAUCE = (mixed(bike_red=0.46, laterite=0.40, ripe_plantain=0.14), "plain")
RICE = (mixed(wall_cream=0.95, ripe_plantain=0.05), "plain")
EMBER = (mixed(charcoal=0.72, bike_red=0.28), "plain")


def pot(s, x, y, z, r=0.21, h=0.24, look=ALUMINIUM, lid=True):
    """A cast pot with a round belly, two ears and a lid that lies a little askew."""
    with s.at(moved(x, y, z)):
        s.turned(
            [
                (r * 0.62, 0.0),
                (r * 0.80, 0.012),
                (r * 0.97, h * 0.28),
                (r, h * 0.52),
                (r * 0.93, h * 0.82),
                (r * 0.90, h * 0.92),
                (r * 0.99, h * 0.97),
                (r * 0.99, h),
                (r * 0.88, h),
                (r * 0.86, h * 0.86),
            ],
            look,
            0,
            26,
        )
        for way in (-1, 1):
            e = way * r * 0.95
            ear = [(e, -0.045, h * 0.74), (e + way * 0.05, -0.03, h * 0.77), (e + way * 0.05, 0.03, h * 0.77)]
            s.tube([*ear, (e, 0.045, h * 0.74)], 0.009, look, -4, 7)
        if lid:
            with s.at(moved(0.006, 0, h, tilt=0.03, roll=-0.04)):
                s.turned(
                    [(r, 0.0), (r * 1.01, 0.006), (r * 0.90, 0.014), (r * 0.50, 0.040), (0.03, 0.050), (0.012, 0.052)],
                    look,
                    5,
                    26,
                )
                s.turned([(0.012, 0.048), (0.012, 0.066), (0.024, 0.074), (0.022, 0.086), (0.006, 0.090)], SOOT, 0, 12)
        else:
            s.turned([(r * 0.86, h * 0.80), (r * 0.86, h * 0.86), (r * 0.3, h * 0.875)], SAUCE, 0, 20)
            s.tube([(0.03, 0, h * 0.8), (0.10, -0.03, h * 1.2), (r * 1.15, -0.06, h * 1.75)], 0.008, looks.WOOD, 0, 6)


def dough_balls(s, x, y, z, w=0.50, deep=0.32):
    """Fried balls of dough, heaped on an enamel tray."""
    s.box((x - w / 2, x + w / 2), (y - deep / 2, y + deep / 2), (z, z + 0.012), looks.WHITE, 0, 0.004)
    for e, f in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        a, b = x + e * (w / 2 - 0.006), y + f * (deep / 2 - 0.006)
        p, q = (0.006, deep / 2) if e else (w / 2, 0.006)
        s.box((a - p, a + p), (b - q, b + q), (z + 0.004, z + 0.034), looks.WHITE if e else looks.BLUE, 0, 0.003)
    r = 0.036
    for level, (m, n) in enumerate(((6, 4), (5, 3), (3, 2))):
        for i in range(m * n):
            a = x + (i % m - (m - 1) / 2) * 2.03 * r + s.random.uniform(-0.005, 0.005)
            b = y + (i // m - (n - 1) / 2) * 2.03 * r + s.random.uniform(-0.005, 0.005)
            size = r * s.random.uniform(0.90, 1.06)
            with s.at(moved(a, b, z + 0.012 + size + level * 1.45 * r)):
                turns = [math.pi * j / 6 for j in range(7)]
                ball = [(max(size * math.sin(t), size * 0.06), -size * 0.92 * math.cos(t)) for t in turns]
                s.turned(ball, DOUGH, s.random.uniform(-16, 12), 10)


def plates(s, x, y, z, count=9, r=0.115):
    """A stack of enamel plates, blue at the rim."""
    for i in range(count):
        dx, dy = s.random.uniform(-0.004, 0.004), s.random.uniform(-0.004, 0.004)
        with s.at(moved(x + dx, y + dy, z + 0.0105 * i)):
            s.turned(
                [(r * 0.62, 0.0), (r * 0.66, 0.002), (r * 0.96, 0.016), (r * 0.94, 0.018), (r * 0.6, 0.006)],
                looks.WHITE,
                0,
                20,
            )
            s.turned([(r * 0.95, 0.0155), (r, 0.018), (r, 0.021), (r * 0.95, 0.020)], looks.BLUE, 0, 20)


def stove(s, x, y, z):
    """A stove made of an old wheel, with its three stones and the coals."""
    with s.at(moved(x, y, z)):
        s.turned(
            [
                (0.20, 0.0),
                (0.21, 0.01),
                (0.17, 0.06),
                (0.17, 0.15),
                (0.22, 0.22),
                (0.225, 0.235),
                (0.20, 0.235),
                (0.15, 0.15),
            ],
            looks.IRON,
            0,
            24,
        )
        for i in range(14):
            a, e = 2.4 * i, 0.03 * (i % 6)
            with s.at(moved(e * math.cos(a), e * math.sin(a), 0.155, turn=a, tilt=0.4 * a)):
                s.box((-0.022, 0.022), (-0.018, 0.018), (-0.014, 0.014), EMBER if i % 3 else SOOT, 0, 0.005)
        for i in range(3):
            a = 2 * math.pi * i / 3 + 0.4
            s.tube(
                [(0.20 * math.cos(a), 0.20 * math.sin(a), 0.22), (0.13 * math.cos(a), 0.13 * math.sin(a), 0.285)],
                0.013,
                looks.IRON,
                0,
                7,
            )


def flask(s, x, y, z, look):
    """A large flask that keeps water hot."""
    with s.at(moved(x, y, z)):
        s.turned([(0.066, 0), (0.070, 0.008), (0.070, 0.24), (0.050, 0.285), (0.044, 0.29)], look, 0, 20)
        s.turned([(0.046, 0.285), (0.048, 0.345), (0.040, 0.352)], looks.WHITE, 0, 18)
        s.turned([(0.0715, 0.05), (0.0715, 0.065)], looks.WHITE, 0, 20)
        s.turned([(0.0715, 0.20), (0.0715, 0.215)], looks.WHITE, 0, 20)
        s.tube([(0, -0.068, 0.24), (0, -0.115, 0.215), (0, -0.115, 0.10), (0, -0.068, 0.075)], 0.010, looks.WHITE, 0, 7)


def ladles(s, x, y, z, count=4):
    """Ladles on their hooks."""
    for i in range(count):
        a, long = x + 0.085 * i, 0.27 + 0.03 * (i % 3)
        s.tube([(a, y, z), (a, y - 0.008, z - 0.03), (a, y - 0.004, z - long)], 0.0055, ALUMINIUM, 0, 6)
        with s.at(moved(a, y - 0.018, z - long - 0.02, tilt=1.15)):
            s.turned(
                [(0.006, -0.02), (0.028, -0.012), (0.040, 0.008), (0.037, 0.008), (0.022, -0.008)], ALUMINIUM, 0, 14
            )
