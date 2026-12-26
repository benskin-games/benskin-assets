"""The cattle market: a pen, a shed with four boxes, and a ramp for loading a lorry."""

from . import looks, poles, roofs, things, works
from .poles import lashing, pole
from .solid import moved


def pen(s):
    x, y, gap = 3.8, 3.1, 0.95
    poles.fence(s, (x, y), (-x, y))
    poles.fence(s, (-x, y), (-x, -y), first=False)
    poles.fence(s, (x, -y), (x, y), last=False)
    poles.fence(s, (-x, -y), (-gap, -y), first=False)
    poles.fence(s, (gap, -y), (x, -y), last=False)
    for i, z in enumerate((0.42, 0.85, 1.22)):
        # The bars of the gate slide between two posts; the upper one is half drawn out.
        shift = 0.55 if i == 2 else 0.0
        pole(s, (-gap - 0.42 + shift, -y + 0.13, z + 0.02), (gap + 0.45 + shift * 0.4, -y + 0.13, z - 0.02), 0.05)
    poles.trough(s, 1.9, 2.2, 2.2)
    poles.straw(s, -2.2, 1.75, 0.004, 1.0, 0.8, 0.72, 120)
    for a, b in ((-0.95, 2.2), (0.2, -0.6), (2.4, -1.5)):
        poles.straw(s, a, b, 0.004, 0.40, 0.30, 0.07, 26)
    for a, b, h in ((-0.4, 0.9, 0.05), (1.4, 0.2, 0.06), (-2.3, -1.6, 0.05)):
        with s.at(moved(a, b, 0.004, turn=a)):
            s.turned(
                [(0.17, 0.0), (0.18, 0.02), (0.13, h), (0.10, h * 0.8), (0.05, h * 1.2), (0.01, h * 1.25)],
                looks.WOOD,
                -20,
                14,
            )
    lashing(s, (x, y - 0.06, 1.0), (0, 0, 1), 0.10, 4)
    s.tube(
        [(x - 0.06, y - 0.1, 1.0), (x - 0.3, y - 0.3, 0.45), (x - 0.5, y - 0.25, 0.02), (x - 0.9, y - 0.5, 0.014)],
        0.010,
        poles.ROPE,
        0,
        6,
    )
    things.bucket(s, 0.45, 2.35, 0.004, looks.BLUE)


SHED = works.Hall((-6.0, 6.0), (-3.2, 3.2), 3.0, 1.15, over=0.75)


def shed(s):
    x, y = SHED.x, SHED.y
    works.slab(s, (x[0] - 0.3, x[1] + 0.3), (y[0] - 0.3, y[1] + 0.3), looks.CEMENT, 0.18, 3.2)
    posts = [x[0] + 0.2 + 11.6 * i / 4 for i in range(5)]
    for e in posts:
        for d in (y[0] + 0.15, y[1] - 0.15):
            pole(s, (e, d, 0.17), (e, d, 3.02), 0.10, sides=11)
            with s.at(moved(e, d, 0.17)):
                s.turned([(0.20, 0.0), (0.19, 0.12), (0.14, 0.19), (0.09, 0.20)], looks.CEMENT, 0, 14)
        pole(s, (e, y[0] - 0.1, 2.90), (e, y[1] + 0.1, 2.90), 0.075)
        pole(s, (e, 0, 2.94), (e, 0, 4.02), 0.07)
        for way in (-1, 1):
            pole(s, (e + 0.09, way * 0.95, 2.90), (e + 0.09, way * 0.12, 3.55), 0.045)
            lashing(s, (e, way * (y[1] - 0.15), 2.9), (0, 0, 1), 0.14, 3)
    slopes = [
        roofs.Slope((x[0] - 0.6, x[1] + 0.6), (way * (y[1] + 0.75), SHED.eaves), (0, SHED.top)) for way in (-1, 1)
    ]
    for slope in slopes:
        roofs.sheets(s, slope, 0.98, 2, 0.14, 0.018, 4, look=works.SHEETS, by_chance=True)
        for along in (0.25, 1.6, 2.9):
            pole(s, slope.at(-6.45, along, -0.08), slope.at(0.1, along, -0.08), 0.045)
            pole(s, slope.at(-0.1, along, -0.075), slope.at(6.45, along, -0.08), 0.045)
        roofs.nails(s, slope, (0.25, 1.6, 2.9), 0.9)
    roofs.ridge(s, (x[0] - 0.62, x[1] + 0.62), 0, SHED.top + 0.03, (SHED.pitch, SHED.pitch))
    roofs.weight(s, slopes[0], -3.6, 1.0, "stone")
    roofs.weight(s, slopes[0], 2.2, 2.1, "tyre")
    s.box((x[0] + 0.06, x[1] - 0.06), (2.80, 2.93), (0.17, 1.27), looks.CREAM, 0, 0.012)
    s.box((x[0] + 0.02, x[1] - 0.02), (2.76, 2.97), (1.26, 1.34), looks.CEMENT, 0, 0.02, 2)
    for e in posts:
        s.box((e - 0.09, e + 0.09), (-2.88, 2.79), (0.17, 1.24), looks.CREAM, s.random.uniform(-9, 2), 0.012)
        s.box((e - 0.12, e + 0.12), (-2.91, 2.755), (1.225, 1.30), looks.CEMENT, 0, 0.02, 2)
    for i in range(4):
        a, b = posts[i], posts[i + 1]
        if i != 2:
            for z in (0.45, 0.80, 1.15):
                pole(s, (a - 0.16, -3.20, z), (b + 0.16, -3.20, z + s.random.uniform(-0.03, 0.03)), 0.046)
        poles.straw(s, (a + b) / 2, (1.4, 1.1, 1.5, 1.2)[i], 0.18, 1.05, 0.95, 0.13, 60)
        for e in (a, b):
            lashing(s, (e, -3.10, 0.80), (0, 0, 1), 0.16, 2)
    for i, fill in ((0, poles.WATER), (3, poles.STRAW)):
        poles.trough(s, (posts[i] + posts[i + 1]) / 2, -1.6, 1.9, fill, 0.36)
    s.tube(
        [(posts[2], -2.95, 1.55), (posts[2] + 0.05, -3.02, 1.1), (posts[2] + 0.02, -3.05, 0.7)], 0.011, poles.ROPE, 0, 6
    )
    lashing(s, (posts[2], -3.05, 1.6), (0, 0, 1), 0.115, 4)
    things.broom(s, 1.0, 2.68, 0.18)


def ramp(s):
    """Its middle is the middle between the foot of the slope and the end of the trunks."""
    with s.at(moved(0.24)):
        slope(s)


def slope(s):
    """Trodden earth between trunks, with bars across it so that no hoof slips."""
    low, bend, end, wide, high = -2.8, 0.9, 2.55, 1.9, 1.15

    def top(x):
        return high * min(1.0, max(0.0, (x - low) / (bend - low)))

    rings = []
    line = [low - 0.35 + (bend - low + 0.35) * i / 16 for i in range(17)] + [1.3, 1.8, 2.2, end]
    for x in line:
        ring = [(x, -wide / 2 + 0.1, 0.0)]
        for j in range(9):
            y = (-wide / 2 + 0.1) + (wide - 0.2) * j / 8
            ring.append((x, y, max(0.010, top(x) + 0.05 * abs(j - 4) / 4 - 0.03 + s.random.uniform(-0.016, 0.016))))
        rings.append([*ring, (x, wide / 2 - 0.1, 0.0)])
    s.loft(rings, looks.CLAY)
    for way in (-1, 1):
        for i in range(5):
            z = 0.121 + 0.212 * i
            pole(
                s,
                (low + (bend - low) * (z + 0.11) / high, way * (wide / 2 + 0.01), z),
                (end + 0.12, way * (wide / 2 + 0.01), z),
                0.100,
                sides=11,
            )
        for x in (low + 0.15, -1.35, 0.05, 1.35, end - 0.05):
            y = way * (wide / 2 + 0.20)
            pole(s, (x, y, 0.004), (x, y, top(x) + 1.40), 0.078, sides=11)
            for z in (0.45, 0.85, 1.22):
                lashing(s, (x, y - way * 0.055, top(x) + z + (0.10 if x > bend else 0)), (0, 0, 1), 0.135, 3)
        for z in (0.45, 0.85, 1.22):
            y = way * (wide / 2 + 0.06)
            pole(s, (low - 0.05, y, z), (bend + 0.08, y, high + z + 0.02), 0.05)
            pole(s, (bend - 0.08, y - way * 0.01, high + z + 0.10), (end + 0.12, y - way * 0.01, high + z + 0.10), 0.05)
    for i in range(5):
        pole(
            s,
            (end + 0.02, -wide / 2 + 0.11, 0.121 + 0.212 * i),
            (end + 0.02, wide / 2 - 0.11, 0.121 + 0.212 * i),
            0.100,
            sides=11,
        )
    for i in range(9):
        x = low + (bend - low) * (i + 0.7) / 9.3
        pole(s, (x, -wide / 2 + 0.14, top(x) + 0.03), (x, wide / 2 - 0.14, top(x) + 0.03), 0.033)
