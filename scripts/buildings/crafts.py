"""What craftsmen sell or make beside the road: doors, beds, sofas, a gate, clothes and pots.

The street is at -y. Each function builds all that stands together, because it wears one picture.
"""

import math

from . import looks
from .site import on_the_ground
from .solid import mixed, moved
from .things import bowl

MAHOGANY = (mixed(laterite_wet=0.70, laterite=0.16, charcoal=0.14), "wood")
IROKO = (mixed(laterite_dust=0.44, laterite_wet=0.30, ripe_plantain=0.16, laterite=0.10), "wood")
VELVET = (mixed(bike_red=0.70, laterite_wet=0.22, charcoal=0.08), "canvas")
GATE_BLUE = (mixed(cloth_blue=0.78, sky_day=0.14, charcoal=0.08), "plain")
ALUMINIUM = (mixed(sheet_metal=0.90, wall_cream=0.10), "sheet")
SHAVINGS = (mixed(laterite_dust=0.56, wall_cream=0.28, ripe_plantain=0.16), "wood")
PRIMER = (mixed(laterite=0.50, laterite_wet=0.40, charcoal=0.10), "paint")


def door(s, look, wide=0.86, high=1.98):
    """A door of four panels, new and without its frame. It stands at y = 0 and looks towards -y."""
    half, deep = wide / 2, 0.042
    stile, bottom, middle, top = 0.115, 0.20, 0.94, high - 0.13
    s.box((-half, -half + stile), (0, deep), (0, high), look, -2, 0.004)
    s.box((half - stile, half), (0, deep), (0, high), look, 3, 0.004)
    for a, b in ((0.0, bottom), (middle, middle + 0.15), (top, high)):
        s.box((-half + stile, half - stile), (0.0005, deep - 0.0005), (a, b), look, 1, 0.003)
    s.box((-0.05, 0.05), (0.001, deep - 0.001), (bottom, middle), look, -3, 0.003)
    s.box((-0.05, 0.05), (0.001, deep - 0.001), (middle + 0.15, top), look, 2, 0.003)
    for c, d in ((bottom, middle), (middle + 0.15, top)):
        for a, b in ((-half + stile, -0.05), (0.05, half - stile)):
            rings = []
            for less, y in ((0.0, 0.016), (0.018, 0.016), (0.045, 0.004), (0.050, 0.004)):
                rings.append(
                    [
                        (p, y, q)
                        for p, q in (
                            (a + less, c + less),
                            (b - less, c + less),
                            (b - less, d - less),
                            (a + less, d - less),
                        )
                    ]
                )
            back = [(p, deep - 0.014, q) for p, q in ((a, c), (b, c), (b, d), (a, d))]
            s.loft([back, *rings], look, s.random.uniform(-5, 4))


def handle(s, x, z):
    s.box((x - 0.018, x + 0.018), (-0.006, 0.001), (z - 0.09, z + 0.09), looks.TIN, 0, 0.002)
    s.tube([(x, -0.004, z + 0.03), (x, -0.045, z + 0.03), (x - 0.10, -0.050, z + 0.028)], 0.0075, looks.TIN, 6, 8)


def doors(s):
    """Three doors that lean against a rack."""
    for x in (-0.90, 0.90):
        s.tube([(x, 0.40, 0.0), (x, 0.28, 1.70)], 0.034, looks.OLD_WOOD, 0, 9)
        s.tube([(x, -0.10, 0.02), (x, 0.33, 0.95)], 0.026, looks.OLD_WOOD, -6, 8)
    s.tube([(-1.0, 0.262, 1.62), (1.0, 0.262, 1.62)], 0.032, looks.OLD_WOOD, 5, 9)
    s.box((-1.02, 1.02), (-0.34, -0.10), (0.0, 0.045), looks.OLD_WOOD, 0, 0.004)
    for i, (x, y, look) in enumerate(((-0.50, -0.20, MAHOGANY), (0.06, -0.265, IROKO), (0.56, -0.20, MAHOGANY))):
        with s.at(moved(x, y, 0.046, tilt=-0.245 - 0.012 * (i == 1), roll=0.0)):
            door(s, look)
            if i != 1:
                handle(s, 0.36, 0.98)


def bed(s):
    """A bed frame with turned posts and a carved head. Its head is at +y."""
    x, look = 0.72, MAHOGANY
    for y, high in ((-0.97, 0.62), (0.97, 0.98)):
        for way in (-1, 1):
            with s.at(moved(way * x, y)):
                post = [(0.030, 0.0), (0.034, 0.02), (0.044, 0.10), (0.044, high - 0.16), (0.032, high - 0.14)]
                post += [
                    (0.046, high - 0.11),
                    (0.030, high - 0.08),
                    (0.042, high - 0.045),
                    (0.036, high - 0.01),
                    (0.006, high),
                ]
                s.turned(post, look, 0, 18)
    s.box((-x, x), (-0.99, -0.955), (0.20, 0.47), look, 2, 0.006)
    s.box((-x, x), (-1.0, -0.945), (0.462, 0.50), IROKO, 0, 0.008)
    for way in (-1, 1):
        s.box(sorted((way * (x - 0.018), way * (x + 0.018))), (-0.97, 0.97), (0.20, 0.38), look, -3 * way, 0.005)
        s.box(sorted((way * (x - 0.018), way * (x - 0.05))), (-0.93, 0.93), (0.24, 0.275), IROKO, 0, 0.003)
    # The head: a board with a rounded top and four diamonds.
    top = [(x * (1 - 2 * i / 16), 0.80 + 0.20 * math.cos(math.pi * (0.5 - i / 16)) ** 0.8) for i in range(17)]
    s.plate([(-x, 0.36), (x, 0.36), *top], (0.955, 0.985), look, 3)
    s.box((-x + 0.05, x - 0.05), (0.945, 0.957), (0.50, 0.54), IROKO, 0, 0.003)
    for i in range(4):
        with s.at(moved(-0.42 + 0.28 * i, 0.950, 0.70, roll=math.pi / 4)):
            s.box((-0.058, 0.058), (-0.010, 0.006), (-0.058, 0.058), IROKO, 0, 0.004)
            s.box((-0.030, 0.030), (-0.018, 0.0), (-0.030, 0.030), look, 6, 0.004)
    for i in range(9):
        y, e = -0.84 + 0.21 * i, s.random.uniform(-0.01, 0.01)
        s.box(
            (-x + 0.02, x - 0.02),
            (y + e - 0.045, y + e + 0.045),
            (0.276, 0.296),
            looks.PALE_WOOD,
            s.random.uniform(-9, 7),
            0.003,
        )


def workbench(s):
    """The bench of a carpenter: thick boards, a saw, a plane, a hammer, nails and shavings."""
    r = s.random
    for i in range(3):
        y = -0.265 + 0.265 * i
        s.box((-0.85, 0.85), (y - 0.130, y + 0.130), (0.79, 0.85), looks.PALE_WOOD, r.uniform(-9, 6), 0.007)
    for x in (-0.70, 0.70):
        for y in (-0.30, 0.30):
            s.box((x - 0.045, x + 0.045), (y - 0.045, y + 0.045), (0.0, 0.79), looks.WOOD, r.uniform(-6, 6), 0.006)
        s.box((x - 0.03, x + 0.03), (-0.26, 0.26), (0.20, 0.27), looks.WOOD, 0, 0.004)
    for y in (-0.18, -0.02, 0.14):
        s.box((-0.78, 0.78), (y - 0.07, y + 0.07), (0.272, 0.296), looks.OLD_WOOD, r.uniform(-8, 8), 0.003)
    s.box((-0.68, 0.68), (-0.322, -0.292), (0.70, 0.79), looks.WOOD, 3, 0.004)
    for i in range(5):
        z, x = 0.31 + 0.031 * (i // 2), -0.12 + r.uniform(-0.1, 0.1)
        s.box(
            (x - 0.55, x + 0.52),
            (-0.13 + 0.13 * (i % 2), -0.02 + 0.13 * (i % 2)),
            (z, z + 0.028),
            IROKO,
            r.uniform(-9, 9),
            0.002,
        )
    # A board that he planes, with the plane on it.
    s.box((-0.72, 0.30), (0.12, 0.30), (0.851, 0.876), IROKO, 5, 0.002)
    with s.at(moved(-0.30, 0.21, 0.877)):
        s.box((-0.14, 0.14), (-0.030, 0.030), (0.0, 0.055), looks.WOOD, 0, 0.004)
        s.plate([(-0.03, 0.05), (0.0, 0.05), (-0.045, 0.13), (-0.065, 0.125)], (-0.022, 0.022), looks.TIN, 0)
        s.tube([(0.09, 0, 0.05), (0.095, 0, 0.09), (0.085, 0, 0.115)], 0.014, looks.WOOD, 5, 8)
    with s.at(moved(0.25, -0.20, 0.852, turn=0.35)):
        blade = [(-0.26, 0.0), (0.26, 0.0), (0.26, 0.045), (-0.26, 0.13)]
        s.loft([[(a, b, z) for a, b in blade] for z in (0.0, 0.0018)], looks.TIN)
        for i in range(26):
            a = -0.25 + 0.02 * i
            s.loft(
                [[(a - 0.009, 0.001, z), (a, -0.010, z), (a + 0.009, 0.001, z)] for z in (0.0, 0.0017)], looks.TIN, -4
            )
        grip = [(-0.24, -0.005), (-0.36, 0.0), (-0.385, 0.05), (-0.36, 0.11), (-0.30, 0.145), (-0.24, 0.135)]
        s.loft([[(a, b, z) for a, b in grip] for z in (-0.0005, 0.024)], looks.WOOD)
    with s.at(moved(0.62, 0.12, 0.852, turn=1.2)):
        s.tube([(-0.16, 0, 0.016), (0.12, 0, 0.018)], 0.0125, looks.PALE_WOOD, 0, 9, 0.010)
        s.box((0.11, 0.142), (-0.055, 0.045), (0.004, 0.036), looks.IRON, 0, 0.004)
    with s.at(moved(-0.55, -0.22, 0.851)):
        s.turned([(0.040, 0), (0.043, 0.055), (0.040, 0.055), (0.037, 0.006)], looks.TIN, 0, 16)
        for i in range(12):
            a = r.uniform(0, math.tau)
            s.tube(
                [(0.02 * math.cos(a), 0.02 * math.sin(a), 0.010), (0.034 * math.cos(a), 0.034 * math.sin(a), 0.072)],
                0.0018,
                looks.IRON,
                0,
                4,
            )
    for i in range(46):
        on = i % 3 == 0
        x, y = (r.uniform(-0.7, 0.1), r.uniform(0.0, 0.34)) if on else (r.uniform(-0.8, 0.8), r.uniform(-0.55, 0.30))
        shaving(s, x, y, 0.853 if on else 0.004)


def shaving(s, x, y, z):
    """A curl of wood from the plane."""
    r, rows = s.random.uniform(0.008, 0.018), []
    with s.at(moved(x, y, z + 0.8 * r, turn=s.random.uniform(0, math.tau))):
        for k in range(8):
            a, b = 0.75 * k, r * (1 - 0.05 * k)
            p, q = b * math.cos(a), b * math.sin(a)
            rows.append([(p, -0.010, q), (p, 0.010, q), (p * 0.93, 0.010, q * 0.93), (p * 0.93, -0.010, q * 0.93)])
        s.loft(rows, SHAVINGS, s.random.uniform(-9, 9))


@on_the_ground
def carpentry(s):
    with s.at(moved(0, 1.65)):
        doors(s)
    bed(s)
    with s.at(moved(0.1, -1.7)):
        workbench(s)


def cushion(s, x, y, z, look, tone=0.0, puff=0.045, lean=0.0):
    """A full cushion with a seam around its edge, between two values on each axis."""
    half = [(b - a) / 2 for a, b in (x, y, z)]
    middle = [(a + b) / 2 for a, b in (x, y, z)]
    with s.at(moved(*middle, tilt=lean)):
        rows, flat = [], 28
        for t in (-1.0, -0.93, -0.70, -0.30, 0.0, 0.30, 0.70, 0.93, 1.0):
            # The largest outline lies in the middle of the height.
            wide = (1 - abs(t) ** 5) ** 0.35 if abs(t) < 1 else 0.45
            ring = []
            for k in range(flat):
                a = math.tau * k / flat
                b, c = math.cos(a), math.sin(a)
                push = 1 / (abs(b) ** 7 + abs(c) ** 7) ** (1 / 7)
                ring.append((half[0] * wide * b * push, half[1] * wide * c * push, half[2] * t))
            rows.append(ring)
        crown = [
            [(p * 0.55, q * 0.55, half[2] + puff * 0.7) for p, q, _ in rows[-2]],
            [(p * 0.12, q * 0.12, half[2] + puff) for p, q, _ in rows[-2]],
        ]
        s.loft([*rows[:-1], *crown], look, tone)
        for up in (-0.70, 0.70):
            ring = [(p * 1.004, q * 1.004, half[2] * up) for p, q, _ in rows[2]]
            s.tube([*ring, ring[0], ring[1]], 0.0045, look, -10, 5)


def sofa(s):
    """A sofa of red velvet with lace on its back, wrapped arms and feet of wood."""
    for x in (-0.86, 0.86):
        for y in (-0.36, 0.36):
            with s.at(moved(x, y)):
                s.turned([(0.022, 0), (0.030, 0.012), (0.036, 0.075), (0.036, 0.10)], MAHOGANY, 0, 12)
    s.box((-0.96, 0.96), (-0.44, 0.44), (0.09, 0.30), VELVET, -4, 0.030, 3)
    s.box((-0.90, 0.90), (-0.452, -0.43), (0.115, 0.150), MAHOGANY, 0, 0.006)
    for x in ((-0.72, -0.006), (0.006, 0.72)):
        cushion(s, x, (-0.45, 0.22), (0.30, 0.46), VELVET, 3)
        cushion(s, x, (0.14, 0.32), (0.46, 0.90), VELVET, 1, 0.02, -0.14)
    s.box((-0.84, 0.84), (0.28, 0.45), (0.28, 0.90), VELVET, -2, 0.055, 3)
    for way in (-1, 1):
        rows = []
        for y, less in ((-0.475, 0.022), (-0.465, 0.0), (0.40, 0.0), (0.43, 0.02)):
            profile = [(-0.115, 0.20), (0.115, 0.20), (0.115, 0.46)]
            for k in range(9):
                a = math.pi * k / 8
                profile.append((0.145 * math.cos(a), 0.54 + 0.115 * math.sin(a)))
            profile.append((-0.115, 0.46))
            rows.append([(way * 0.87 + p * (1 - less * 4), y, 0.42 + (q - 0.42) * (1 - less * 4)) for p, q in profile])
        s.loft(rows, VELVET, 2 * way)
        with s.at(moved(way * 0.87, -0.478, 0.54, tilt=math.pi / 2)):
            s.turned([(0.085, -0.006), (0.085, 0.004), (0.02, 0.010), (0.002, 0.010)], MAHOGANY, 0, 18, 1.1)
        lace(s, way * 0.87, (-0.36, 0.02), lambda a: (0.150 * math.cos(a), 0.54 + 0.121 * math.sin(a)))
    lace_on_the_back(s)


def lace(s, x, y, over):
    """A strip of white lace over an arm, with a cut edge."""
    rows = []
    for k in range(13):
        a = -0.25 + (math.pi + 0.5) * k / 12
        p, q = over(min(max(a, 0.0), math.pi))
        q -= 0.05 * max(0.0, -a, a - math.pi) / 0.25
        wave = 0.010 * (k % 2)
        rows.append(
            [
                (x + p, y[0] - wave, q),
                (x + p, y[1] + wave, q),
                (x + p * 0.96, y[1] + wave, q - 0.004),
                (x + p * 0.96, y[0] - wave, q - 0.004),
            ]
        )
    s.loft(rows, looks.PALE_CLOTH, 4)


def lace_on_the_back(s):
    line = [
        (0.105, 0.62),
        (0.125, 0.74),
        (0.150, 0.86),
        (0.185, 0.925),
        (0.27, 0.945),
        (0.38, 0.935),
        (0.455, 0.88),
        (0.462, 0.74),
    ]
    count, rows = 26, []
    for i in range(count + 1):
        x = -0.46 + 0.92 * i / count
        ring = [(x, y, z - (0.022 * (i % 2) if j in (0, len(line) - 1) else 0)) for j, (y, z) in enumerate(line)]
        # The inner side lies towards the middle of the back.
        rows.append(ring + [(a, b + (0.30 - b) * 0.05, c + (0.62 - c) * 0.03) for a, b, c in ring[::-1]])
    s.loft(rows, looks.PALE_CLOTH, 2)


def stool(s, high=0.42, look=IROKO):
    s.box((-0.185, 0.185), (-0.155, 0.155), (high - 0.032, high), look, 4, 0.010, 2)
    for a in (-1, 1):
        for b in (-1, 1):
            s.tube([(a * 0.175, b * 0.145, 0.0), (a * 0.135, b * 0.105, high - 0.03)], 0.018, look, -4, 8, 0.021)
    for b in (-1, 1):
        s.tube([(-0.158, b * 0.128, 0.15), (0.158, b * 0.128, 0.15)], 0.011, look, -6, 7)
    for a in (-1, 1):
        s.tube([(a * 0.155, -0.126, 0.21), (a * 0.155, 0.126, 0.21)], 0.011, look, -6, 7)


def stools(s):
    """Stools for sale: two on top of each other, legs up, and one beside them."""
    with s.at(moved(-0.22, 0.02, turn=0.1)):
        stool(s, look=MAHOGANY)
        with s.at(moved(0.0, 0.0, 0.845, roll=math.pi)):
            stool(s)
    with s.at(moved(0.24, -0.02, turn=-0.3)):
        stool(s, 0.40)


@on_the_ground
def sofas(s):
    with s.at(moved(0, 0.45)):
        sofa(s)
    with s.at(moved(0.3, -0.65)):
        stools(s)


def leaf(s, way):
    """One leaf of the gate: a frame of square pipe, a sheet below and bars with curls above."""
    a, b, look = 0.025, 1.09, GATE_BLUE
    low, middle = 0.10, 0.88

    def top(x):
        return 1.88 + 0.26 * (1 - x / b) ** 1.6

    def bar(x, z0, z1, half=0.018, tone=0.0):
        s.box(sorted((way * (x - half), way * (x + half))), (-half, half), (z0, z1), look, tone, 0.003)

    bar(a + 0.02, low - 0.05, top(a), 0.024)
    bar(b - 0.02, low - 0.05, top(b), 0.024)
    for z in (low, middle, 1.02):
        s.box(sorted((way * a, way * b)), (-0.020, 0.020), (z - 0.020, z + 0.020), look, 3, 0.003)
    line = [(way * (a + (b - a) * k / 14), 0, top(a + (b - a) * k / 14)) for k in range(15)]
    s.tube(line, 0.024, look, 2, 8)
    s.box(sorted((way * (a + 0.03), way * (b - 0.03))), (-0.004, 0.004), (low, middle), look, -6, 0)
    for i in range(5):
        x = 0.16 + 0.19 * i
        s.box(
            sorted((way * (x - 0.05), way * (x + 0.05))), (-0.012, -0.003), (low + 0.08, middle - 0.08), look, -2, 0.004
        )
    for i in range(8):
        x = 0.14 + 0.118 * i
        s.box(sorted((way * (x - 0.007), way * (x + 0.007))), (-0.007, 0.007), (1.02, top(x)), look, 0, 0)
        with s.at(moved(way * x, 0, 1.42)):
            s.turned(
                [(0.004, -0.045), (0.017, -0.02), (0.020, 0.0), (0.017, 0.02), (0.004, 0.045)],
                looks.YELLOW_PAINT,
                0,
                10,
            )
    for i in range(4):
        curl(s, way * (0.20 + 0.236 * i), top(0.20 + 0.236 * i) - 0.135, way, look)
        curl(s, way * (0.20 + 0.236 * i), 0.95, -way, look, 0.030)


def curl(s, x, z, way, look, r=0.075):
    """A flat iron bent into a spiral."""
    line = []
    for k in range(22):
        a, q = 0.42 * k, r * (1 - 0.036 * k)
        line.append((x + way * q * math.cos(a), 0, z + q * math.sin(a)))
    s.tube(line, 0.0065, look, 4, 5)


@on_the_ground
def gate(s):
    """A new gate that a welder shows, held up by struts. The last primer still shows on some parts."""
    for way in (-1, 1):
        leaf(s, way)
        for y in (-0.55, 0.55):
            s.tube([(way * 1.06, y, 0.0), (way * 1.06, 0.03 * math.copysign(1, y), 1.45)], 0.016, looks.RUSTY, 0, 8)
        s.tube([(way * 1.06, -0.52, 0.06), (way * 1.06, 0.52, 0.06)], 0.013, looks.RUSTY, -8, 8)
        for z in (0.45, 1.55):
            s.tube([(way * 1.108, 0, z - 0.06), (way * 1.108, 0, z + 0.06)], 0.017, PRIMER, 0, 10)
    s.box((-0.10, 0.13), (-0.046, -0.018), (1.02, 1.15), PRIMER, 0, 0.006)
    s.tube([(0.02, -0.075, 1.08), (0.10, -0.080, 1.078)], 0.009, looks.TIN, 0, 8)
    s.tube([(0.02, -0.04, 1.08), (0.02, -0.078, 1.08)], 0.009, looks.TIN, 0, 8)


@on_the_ground
def sewing(s):
    """A sewing machine with a treadle, a bolt of wax print and a dress that is half done."""
    s.box((-0.47, 0.47), (-0.21, 0.21), (0.74, 0.765), MAHOGANY, 0, 0.007, 2)
    s.box((-0.44, 0.44), (-0.185, 0.185), (0.70, 0.74), MAHOGANY, -6, 0.004)
    for x in (-0.36, 0.36):
        for way in (-1, 1):
            leg = [
                (x, way * 0.20, 0.0),
                (x, way * 0.17, 0.10),
                (x, way * 0.07, 0.36),
                (x, way * 0.10, 0.55),
                (x, way * 0.17, 0.70),
            ]
            s.tube(leg, 0.014, looks.IRON, 0, 8)
        s.tube([(x, -0.20, 0.035), (x, 0.20, 0.035)], 0.013, looks.IRON, 0, 8)
        s.tube([(x, -0.075, 0.38), (x, 0.075, 0.38)], 0.011, looks.IRON, 0, 8)
    s.tube([(-0.36, 0.10, 0.52), (0.0, 0.10, 0.36), (0.36, 0.10, 0.52)], 0.011, looks.IRON, 0, 8)
    s.tube([(-0.36, 0.0, 0.10), (0.36, 0.0, 0.10)], 0.010, looks.IRON, 0, 8)
    with s.at(moved(0, -0.02, 0.10, tilt=0.16)):
        for i in range(7):
            y = -0.12 + 0.04 * i
            s.box((-0.20, 0.20), (y - 0.011, y + 0.011), (0.0, 0.014), looks.IRON, 0, 0.002)
        for x in (-0.20, 0.0, 0.20):
            s.box((x - 0.012, x + 0.012), (-0.135, 0.135), (-0.004, 0.012), looks.IRON, -6, 0.002)
    with s.at(moved(0.30, 0, 0.40, tilt=math.pi / 2, turn=math.pi / 2)):
        ring = [(0.155 * math.cos(a), 0.155 * math.sin(a), 0) for a in (math.tau * k / 30 for k in range(31))]
        s.tube(ring, 0.013, looks.IRON, 0, 8)
        s.turned([(0.022, -0.03), (0.022, 0.03)], looks.IRON, 0, 12)
        for i in range(5):
            a = math.tau * i / 5
            s.tube([(0, 0, 0), (0.15 * math.cos(a), 0.15 * math.sin(a), 0)], 0.007, looks.IRON, 0, 6)
    # The machine itself: a foot, a pillar, an arm and its head.
    y = 0.06
    s.box((-0.20, 0.22), (y - 0.085, y + 0.085), (0.766, 0.800), looks.DARK, 0, 0.012, 2)
    s.box((0.10, 0.185), (y - 0.040, y + 0.040), (0.79, 1.02), looks.DARK, 0, 0.020, 3)
    s.box((-0.165, 0.185), (y - 0.036, y + 0.036), (0.965, 1.055), looks.DARK, 2, 0.030, 4)
    s.box((-0.180, -0.110), (y - 0.032, y + 0.032), (0.880, 1.045), looks.DARK, 0, 0.018, 3)
    s.box((-0.02, 0.09), (y - 0.0385, y - 0.035), (0.995, 1.025), looks.YELLOW_PAINT, 0, 0)
    s.tube([(-0.145, y, 0.89), (-0.145, y, 0.805)], 0.004, looks.TIN, 0, 6)
    s.tube([(-0.135, y + 0.01, 1.04), (-0.135, y + 0.01, 1.085)], 0.005, looks.TIN, 0, 6)
    with s.at(moved(0.205, y, 1.0, roll=math.pi / 2)):
        s.turned([(0.03, -0.012), (0.074, -0.010), (0.080, 0.0), (0.074, 0.010), (0.03, 0.012)], looks.TIN, 0, 26)
    with s.at(moved(0.08, y, 1.053)):
        s.turned(
            [(0.018, 0), (0.018, 0.004), (0.007, 0.006), (0.014, 0.010), (0.013, 0.050), (0.004, 0.054)],
            looks.RED,
            0,
            14,
        )
    # Cloth: a dress under the needle, and folded wax print beside the machine.
    rows = []
    for i in range(15):
        x = -0.40 + 0.032 * i
        ring = [
            (x, -0.245 - 0.012 * math.sin(1.3 * i), 0.46 + 0.02 * math.sin(2.1 * i)),
            (x, -0.222 - 0.008 * math.sin(i), 0.70),
            (x, -0.200, 0.774 + 0.006 * math.sin(1.7 * i)),
            (x, 0.03, 0.806 + 0.008 * math.sin(1.1 * i)),
        ]
        rows.append(ring + [(a, b + 0.006, c - 0.005) for a, b, c in ring[::-1]])
    s.loft(rows, looks.WAX_PRINT)
    for i, look in enumerate((looks.YELLOW_CLOTH, looks.RED_CLOTH, looks.GREEN_CLOTH)):
        z = 0.767 + 0.038 * i
        s.box((0.262, 0.452), (-0.185 + 0.004 * i, 0.02), (z, z + 0.036), look, 0, 0.014, 2)


def pot(s, x, y, z, r, lid=False):
    """A cast aluminium pot with two ears. They stand in each other when they are sold."""
    with s.at(moved(x, y, z)):
        h = r * 0.98
        shape = [
            (r * 0.62, 0.0),
            (r * 0.80, h * 0.10),
            (r * 0.98, h * 0.42),
            (r, h * 0.62),
            (r * 0.94, h * 0.86),
            (r * 0.98, h * 0.95),
        ]
        shape += [
            (r * 1.04, h * 0.985),
            (r * 1.03, h),
            (r * 0.93, h * 0.97),
            (r * 0.89, h * 0.86),
            (r * 0.93, h * 0.55),
            (r * 0.70, h * 0.08),
        ]
        s.turned(shape, ALUMINIUM, 0, 26)
        for way in (-1, 1):
            ear = [
                (way * r * 0.96, -0.045, h * 0.74),
                (way * (r + 0.034), -0.034, h * 0.78),
                (way * (r + 0.034), 0.034, h * 0.78),
                (way * r * 0.96, 0.045, h * 0.74),
            ]
            s.tube(ear, 0.0075, ALUMINIUM, -5, 7)
        for i in range(3):
            a = math.tau * i / 3 + 0.5
            s.tube(
                [
                    (r * 0.62 * math.cos(a), r * 0.62 * math.sin(a), 0.01),
                    (r * 0.78 * math.cos(a), r * 0.78 * math.sin(a), -0.03),
                ],
                0.012,
                ALUMINIUM,
                -6,
                7,
            )
        if lid:
            cover = [(r * 1.03, h), (r * 1.03, h + 0.008), (r * 0.70, h + r * 0.16), (r * 0.12, h + r * 0.24)]
            s.turned(
                [*cover, (r * 0.05, h + r * 0.26), (r * 0.10, h + r * 0.34), (r * 0.04, h + r * 0.37)], ALUMINIUM, 3, 26
            )


@on_the_ground
def pots(s):
    """Three towers of pots, spoons beside them, and plastic basins and buckets in all colours."""
    with s.at(moved(-0.4, 0)):
        for x, y, sizes in (
            (-0.36, 0.06, (0.180, 0.155, 0.128)),
            (0.02, 0.14, (0.190, 0.160)),
            (0.35, 0.0, (0.170, 0.142)),
        ):
            z = 0.03
            for i, r in enumerate(sizes):
                pot(s, x, y, z, r, i == len(sizes) - 1)
                z += r * 0.98 * 0.62
        for i in range(4):
            spoon(s, -0.14 + 0.10 * i, -0.22, 0.25 * i - 0.3)
    with s.at(moved(0.6, 0)):
        z = 0.0
        colours = (looks.BLUE, looks.YELLOW, looks.GREEN, looks.RED, looks.WHITE, looks.GREEN, looks.RED, looks.BLUE)
        for i, look in enumerate(colours):
            r = 0.315 - 0.026 * i
            bowl(s, 0.008 * math.sin(2 * i), 0.008 * math.cos(3 * i), z, r, look, 0.42 * r + 0.045)
            z += 0.094 + 0.003 * i


def spoon(s, x, y, turn):
    with s.at(moved(x, y, 0.012, turn=turn)):
        s.tube([(0, 0, 0.004), (0, -0.20, 0.010)], 0.006, ALUMINIUM, 0, 7)
        with s.at(moved(0, 0.045, 0.004)):
            s.turned(
                [(0.012, -0.012), (0.042, 0.004), (0.046, 0.014), (0.040, 0.012), (0.010, -0.006)],
                ALUMINIUM,
                0,
                16,
                0.85,
            )
