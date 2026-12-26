"""The grill of a bar: half a drum on legs, with skewers and fish over the coals."""

import math

from . import cooking, goods, looks
from .solid import mixed, moved

MEAT = (mixed(laterite_wet=0.62, laterite=0.24, charcoal=0.14), "plain")
ONION = (mixed(wall_cream=0.80, foliage=0.20), "plain")
PEPPER = (mixed(foliage=0.86, ripe_plantain=0.14), "plain")


def grill(s):
    """Half a drum on legs, with coals, skewers and fish over them."""
    r, long, z = 0.215, 0.475, 0.80
    turns = [math.pi + math.pi * i / 14 for i in range(15)]

    def half(q):
        return [(q * math.cos(t), z + q * math.sin(t)) for t in turns]

    skin = half(r) + half(r - 0.008)[::-1]
    s.loft([[(e, y, c) for y, c in skin] for e in (-long, long)], looks.RUSTY_DRUM)
    for way in (-1, 1):
        end = half(r + 0.004)
        s.loft([[(way * e, y, c) for y, c in end] for e in (long - 0.006, long + 0.004)], looks.RUSTY_DRUM, -8)
        s.tube(
            [
                (way * (long + 0.002), -0.06, z - 0.05),
                (way * (long + 0.022), -0.055, z - 0.05),
                (way * (long + 0.022), 0.055, z - 0.05),
                (way * (long + 0.002), 0.06, z - 0.05),
            ],
            0.007,
            looks.IRON,
            0,
            6,
        )
        s.tube([(-long, way * r, z), (long, way * r, z)], 0.009, looks.IRON, 0, 7)
        for e in (-0.40, 0.40):
            s.tube([(e * 1.08, way * 0.215, 0.003), (e, way * 0.165, z - 0.13)], 0.013, looks.IRON, 0, 8)
    for e in (-0.41, 0.41):
        s.tube([(e * 1.05, -0.195, 0.24), (e * 1.05, 0.195, 0.24)], 0.009, looks.IRON, 0, 6)
    for i in range(5):
        b = -0.15 + 0.075 * i
        s.box((-0.47, 0.47), (b - 0.033, b + 0.033), (0.249, 0.267), looks.OLD_WOOD, 0, 0.003)
    coals(s, r, long, z)
    for i in range(24):
        e = -0.45 + 0.90 * i / 23
        s.tube([(e, -r - 0.006, z + 0.012), (e, r + 0.006, z + 0.012)], 0.0032, looks.IRON, 0, 5)
    for i in range(6):
        skewer(s, -0.36 + 0.085 * i, z + 0.030, i)
    for i, e in enumerate((0.20, 0.32)):
        fish(s, e, 0.0, z + 0.036, 0.06 - 0.1 * i)
    goods.bottle(s, -0.30, 0.02, 0.268, 0.030, 0.24, looks.YELLOW, looks.RED)
    cooking.plates(s, 0.06, 0.0, 0.268, 5, 0.10)
    s.box((0.26, 0.42), (-0.09, 0.11), (0.268, 0.36), looks.CARDBOARD, 0, 0.004)


def coals(s, r, long, z):
    for i in range(70):
        a, b = s.random.uniform(-long + 0.05, long - 0.05), s.random.uniform(-0.15, 0.15)
        with s.at(moved(a, b, z - 0.105 + s.random.uniform(-0.012, 0.012), turn=2.4 * i, tilt=0.7 * i)):
            look = cooking.EMBER if i % 3 == 0 else cooking.SOOT
            s.box((-0.026, 0.026), (-0.020, 0.020), (-0.016, 0.016), look, 0, 0)
    s.box((-long + 0.02, long - 0.02), (-0.16, 0.16), (z - 0.145, z - 0.110), cooking.SOOT, 0, 0)


def skewer(s, x, z, number):
    s.tube([(x, -0.235, z + 0.002), (x + 0.004, 0.15, z + 0.002)], 0.0025, looks.PALE_WOOD, 10, 4)
    for i in range(7):
        b = -0.135 + 0.040 * i
        look = MEAT if i % 3 else (ONION, PEPPER)[(i // 3 + number) % 2]
        size = 0.018 if i % 3 else 0.014
        with s.at(moved(x + 0.002, b, z + 0.002, turn=s.random.uniform(-0.3, 0.3), roll=s.random.uniform(-0.5, 0.5))):
            s.box((-size, size), (-0.017, 0.017), (-size * 0.75, size * 0.75), look, s.random.uniform(-14, 10), 0.006)


def fish(s, x, y, z, turn):
    """A braised fish with cuts in its side."""
    with s.at(moved(x, y, z, turn=turn)):
        rings = []
        for b, w, h in (
            (-0.175, 0.006, 0.006),
            (-0.15, 0.028, 0.017),
            (-0.10, 0.045, 0.023),
            (-0.02, 0.050, 0.025),
            (0.07, 0.034, 0.018),
            (0.125, 0.013, 0.009),
            (0.15, 0.022, 0.005),
            (0.185, 0.045, 0.003),
        ):
            rings.append(
                [(w * math.cos(2 * math.pi * i / 12), b, h * math.sin(2 * math.pi * i / 12)) for i in range(12)]
            )
        s.loft(rings, MEAT, -10)
        for i in range(3):
            b = -0.07 + 0.045 * i
            with s.at(moved(0, b, 0.0225 - 0.0025 * i, turn=0.35)):
                s.box((-0.030, 0.030), (-0.0035, 0.0035), (-0.003, 0.0025), cooking.SAUCE, 0, 0)
        s.turned([(0.006, 0.016), (0.005, 0.020)], looks.WHITE, 0, 8)
