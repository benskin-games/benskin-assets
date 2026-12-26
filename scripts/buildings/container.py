"""An old steel container that became a shop for cloth, with its two doors open."""

import math

from . import goods, looks, openings, roofs, signs, things
from .solid import mixed, moved

LEFT, RIGHT, FRONT, BACK = -2.64, 2.66, -0.61, 1.69
LOW, HIGH = 0.36, 2.68
A, B = -1.47, 1.49
GREEN = (mixed(foliage=0.74, charcoal=0.16, sheet_metal=0.10), "sheet")
LINING = (mixed(laterite_dust=0.50, wall_cream=0.24, charcoal=0.26), "wood")
WAX = (looks.RED, looks.BLUE, looks.YELLOW, looks.GREEN, looks.ORANGE, looks.WHITE)
CLOTHS = tuple((look[0], "cloth") for look in WAX)


def ribbed(s, across, z, look=GREEN, deep=0.034, step=0.262, thick=0.006):
    """A steel wall with the flat ribs of a container. Its outer side stands at y = 0 and looks to -y."""
    x, line = across[0], [(across[0], 0.0)]
    while x + step < across[1] - 0.02:
        line += [(x + 0.085, 0.0), (x + 0.121, deep), (x + 0.206, deep), (x + 0.242, 0.0)]
        x += step
    line.append((across[1], 0.0))
    for p, q in zip(line, line[1:]):
        s.loft([[(p[0], p[1], c), (q[0], q[1], c), (q[0], q[1] + thick, c), (p[0], p[1] + thick, c)] for c in z], look)


def shell(s):
    for x in (LEFT + 0.02, RIGHT - 0.02):
        for y in (FRONT, BACK):
            s.box((x - 0.055, x + 0.055), (y - 0.045, y + 0.045), (0.24, 2.76), GREEN, -7, 0.010)
            for z in (0.24, 2.66):
                s.box((x - 0.075, x + 0.075), (y - 0.062, y + 0.062), (z, z + 0.115), looks.IRON, 6, 0.010)
                s.box((x - 0.028, x + 0.028), (y - 0.064, y + 0.064), (z + 0.035, z + 0.085), looks.DARK, 0, 0)
    for y in (FRONT, BACK):
        s.box((LEFT, RIGHT), (y - 0.035, y + 0.035), (0.25, LOW), GREEN, -10, 0.008)
        s.box((LEFT, RIGHT), (y - 0.035, y + 0.035), (HIGH, 2.75), GREEN, -4, 0.008)
    for x in (LEFT + 0.02, RIGHT - 0.02):
        s.box((x - 0.035, x + 0.035), (FRONT, BACK), (0.25, LOW), GREEN, -10, 0.008)
        s.box((x - 0.035, x + 0.035), (FRONT, BACK), (HIGH, 2.75), GREEN, -4, 0.008)
    s.box((LEFT + 0.03, RIGHT - 0.03), (FRONT + 0.03, BACK - 0.03), (0.29, LOW), looks.WOOD, -6, 0.004)
    s.box((LEFT + 0.03, RIGHT - 0.03), (FRONT + 0.03, BACK - 0.03), (2.715, 2.735), GREEN, 0, 0.003)
    with s.at(moved(y=FRONT - 0.015)):
        ribbed(s, (LEFT + 0.07, A), (LOW, HIGH))
        ribbed(s, (B, RIGHT - 0.07), (LOW, HIGH))
    with s.at(moved(y=BACK + 0.015, turn=math.pi)):
        ribbed(s, (-RIGHT + 0.07, -LEFT - 0.07), (LOW, HIGH))
    for way, side in ((-1, LEFT), (1, RIGHT)):
        with s.at(moved(x=side, turn=way * math.pi / 2)):
            a, b = sorted((way * FRONT, way * BACK))
            ribbed(s, (a + 0.045, b - 0.045), (LOW, HIGH))
            vents(s, way * 1.1)
    for x in (-2.29, 0.01, 2.31):
        for y in (FRONT + 0.16, BACK - 0.16):
            s.box((x - 0.20, x + 0.20), (y - 0.10, y + 0.10), (0.0, 0.25), looks.GREY_BLOCK, 0, 0.010, 2)


def vents(s, x):
    s.box((x - 0.11, x + 0.11), (-0.018, 0.0), (2.36, 2.50), GREEN, 8, 0.005)
    for i in range(4):
        s.box((x - 0.085, x + 0.085), (-0.024, -0.015), (2.38 + 0.028 * i, 2.392 + 0.028 * i), looks.DARK, 0, 0)


def doors(s):
    """The two doors, wide open: their bolts are on the side that now looks at the wall."""
    for way, x in ((-1, A), (1, B)):
        with s.at(moved(x, FRONT - 0.035, LOW + 0.03, turn=-way * 0.28)):
            wide = way * 0.735
            a, b = sorted((0.0, wide))
            s.box((a, b), (0.0, 0.03), (0.0, 2.25), GREEN, 2, 0.006)
            for c, d, e, f in (
                (a, b, 0.0, 0.09),
                (a, b, 2.16, 2.25),
                (a, a + 0.07, 0.09, 2.16),
                (b - 0.07, b, 0.09, 2.16),
            ):
                s.box((c, d), (-0.022, 0.002), (e, f), GREEN, -5, 0.005)
            for c in (0.42, 0.78):
                r = way * 0.735 * c
                s.tube([(r, 0.055, 0.03), (r, 0.055, 2.22)], 0.014, looks.WHITE_IRON, -10, 9)
                for z in (0.12, 0.72, 1.55, 2.12):
                    s.box((r - 0.035, r + 0.035), (0.028, 0.065), (z - 0.022, z + 0.022), looks.IRON, 0, 0.004)
                s.box(sorted((r, r + way * 0.13)), (0.066, 0.076), (0.98, 1.012), looks.IRON, 8, 0.003)
        for z in (0.62, 1.50, 2.36):
            s.tube([(x, FRONT - 0.045, z - 0.06), (x, FRONT - 0.045, z + 0.06)], 0.018, looks.IRON, 0, 9)
    s.box((A - 0.03, A + 0.03), (FRONT - 0.03, FRONT + 0.05), (LOW, HIGH), GREEN, -6, 0.006)
    s.box((B - 0.03, B + 0.03), (FRONT - 0.03, FRONT + 0.05), (LOW, HIGH), GREEN, -6, 0.006)


def folded(s, x, y, z, w, deep, count):
    """Folded cloths in a pile, each with its round front edge."""
    for i in range(count):
        look = CLOTHS[s.random.randrange(6)]
        h, e = 0.036, s.random.uniform(-0.008, 0.008)
        low = z + h * i
        rows = []
        for a in (x - w / 2 + e, x + w / 2 + e):
            front = [
                (a, y - deep / 2 - 0.012 * math.sin(t), low + h / 2 - (h / 2 - 0.001) * math.cos(t))
                for t in (0.0, 0.8, 1.57, 2.34, 3.14)
            ]
            rows.append([*front, (a, y + deep / 2, low + h - 0.001), (a, y + deep / 2, low + 0.001)])
        s.loft(rows, look)


def hanging(s, x, y, top, w, h, looks_, turn=0.0):
    """A long cloth over the rod, with bands of other colours, in soft folds."""
    count = 14

    def line(z):
        t = (top - z) / h
        waves = [0.012 * (0.3 + t) * math.sin(1.35 * i + 3 * x) for i in range(count + 1)]
        spread = 1 + 0.05 * t
        front = [(x + (i / count - 0.5) * w * spread, y + v, z) for i, v in enumerate(waves)]
        return front + [(p[0], p[1] + 0.005, p[2]) for p in front[::-1]]

    cuts = [0.0, 0.16, 0.24, 0.56, 0.64, 0.86, 0.93, 1.0]
    for i, (c, d) in enumerate(zip(cuts, cuts[1:])):
        s.loft([line(top - h * (c + (d - c) * q)) for q in (0.0, 0.5, 1.0)], looks_[i % len(looks_)])
    # A printed diamond in every second fold, with a smaller one in it.
    for row in range(int(h / 0.115)):
        z = top - 0.07 - 0.115 * row
        for i in range(1 + 2 * (row % 2), count, 4):
            p = line(z)[i]
            for size, look, out in ((0.034, looks_[1], 0.0045), (0.017, looks_[3], 0.0065)):
                corners = [(p[0], z - size * 1.3), (p[0] + size, z), (p[0], z + size * 1.3), (p[0] - size, z)]
                s.plate(corners, (p[1] - out, p[1] + 0.001), look)
    back = [(x + (i / count - 0.5) * w, y + 0.03) for i in (0, count)]
    s.box((back[0][0], back[1][0]), (y + 0.024, y + 0.029), (top - h * 0.55, top), looks_[0], -8, 0)
    s.box((back[0][0], back[1][0]), (y - 0.006, y + 0.029), (top - 0.004, top + 0.004), looks_[0], 0, 0.002)


def inside(s):
    with s.at(moved(y=FRONT)):
        openings.room(
            s, (A + B) / 2, LOW + 0.005, B - A - 0.02, HIGH - LOW - 0.03, 1.60, LINING, 0.05, floor=looks.WOOD
        )
    deep, back = 0.40, FRONT + 1.62
    for i, z in enumerate((0.72, 1.10, 1.48, 1.86)):
        s.box((A + 0.02, B - 0.02), (back - deep, back), (z - 0.025, z), looks.PALE_WOOD, 0, 0.004)
        x, n = A + 0.20, 0
        while x < B - 0.14:
            folded(s, x, back - deep / 2 - 0.01, z, 0.29, 0.32, 5 + (3 * n + i) % 4)
            x, n = x + 0.315, n + 1
    for x in (A + 0.025, (A + B) / 2, B - 0.025):
        s.box(
            (x - 0.018, x + 0.018), (back - deep + 0.004, back - deep + 0.036), (LOW, 2.30), looks.PALE_WOOD, -8, 0.004
        )
    rod = 2.40
    s.tube([(A + 0.02, FRONT + 0.10, rod), (B - 0.02, FRONT + 0.10, rod)], 0.013, looks.WHITE_IRON, 0, 9)
    c = CLOTHS
    for x, long, bands in (
        (-1.15, 1.20, (c[0], c[2], c[0], c[5])),
        (-0.72, 1.32, (c[1], c[5], c[1], c[2])),
        (0.72, 1.28, (c[4], c[5], c[4], c[1])),
        (1.14, 1.36, (c[3], c[2], c[3], c[0])),
    ):
        hanging(s, x, FRONT + 0.085, rod + 0.016, 0.34, long, bands)
    things.bulb(s, 0.06, FRONT + 0.55, 2.24, 0.34)


def table(s):
    top = 0.67
    for i in range(3):
        a = -1.39 + 0.147 * i
        s.box((-0.99, 1.01), (a, a + 0.143), (top - 0.032, top), looks.WOOD, 5 - 4 * i, 0.006)
    for x in (-0.87, 0.89):
        s.box((x - 0.02, x + 0.02), (-1.36, -0.98), (top - 0.10, top - 0.032), looks.WOOD, -8, 0.004)
        for y in (-1.34, -1.00):
            s.box((x - 0.026, x + 0.026), (y - 0.026, y + 0.026), (0.0, top - 0.032), looks.WOOD, -6, 0.005)
    s.box((-0.87, 0.89), (-1.185, -1.155), (0.20, 0.25), looks.WOOD, -9, 0.004)
    for i in range(6):
        folded(s, -0.80 + 0.32 * i, -1.17, top, 0.27, 0.30, (2, 4, 5, 3, 4, 6)[i])


def awning(s):
    slope = roofs.Slope((-2.77, 2.77), (-1.71, 2.635), (-0.56, 2.90))
    roofs.sheets(s, slope, courses=1, wide=0.80)
    roofs.timber(s, slope, every=0.9, purlins=2)
    roofs.nails(s, slope, (0.13, slope.long - 0.12))
    for x in (-2.42, 2.45):
        s.tube(
            [(x + 0.012, -1.50, 0.001), (x - 0.008, -1.50, 1.3), (x, -1.50, 2.60)], 0.043, looks.OLD_WOOD, 0, 11, 0.037
        )
    s.tube([(-2.70, -1.50, 2.60), (0, -1.50, 2.588), (2.70, -1.50, 2.60)], 0.038, looks.OLD_WOOD, -6, 10)
    with s.at(moved(y=-0.67)):
        signs.sign(s, 0.01, 2.86, 3.50, 0.59, looks.WHITE_BOARD, "TISSUS", looks.BLUE, looks.RED_PAINT, looks.YELLOW)
    for x in (-1.45, -0.45, 0.47, 1.47):
        s.box((x - 0.02, x + 0.02), (-0.667, -0.63), (2.70, 3.43), looks.OLD_WOOD, 0, 0.004)


def build(s):
    shell(s)
    doors(s)
    inside(s)
    table(s)
    awning(s)
    goods.sack(s, 1.78, -1.05, 0.0, 0.20, 0.52, 0.4)
