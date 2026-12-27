"""The low houses of the hospital: the emergencies, the maternity ward, and the covered way between them."""

import math

from mathutils import Vector

from . import civic, fittings, looks, openings, roofs, signs, things, works
from .grand import BLUE_FOOT, BLUE_WOOD, GREEN_SIGN, WHITE_WALL
from .solid import moved

RED_LINE = (looks.RED_PAINT[0], "steel")
BLANKETS = (looks.RED_CLOTH, looks.WAX_PRINT, looks.GREEN_CLOTH, looks.YELLOW_CLOTH)


def bed(s, x, y, z, turn=0.0, blanket=looks.WAX_PRINT, wheels=False):
    """A bed of white pipes with a mattress. Its head is at +y."""
    with s.at(moved(x, y, z, turn=turn)):
        for a in (-0.42, 0.42):
            for b, high in ((-0.95, 0.80), (0.95, 1.05)):
                s.tube([(a, b, 0.07 if wheels else 0.0), (a, b, high)], 0.018, looks.WHITE_IRON, 0, 6)
                if wheels:
                    s.tube([(a - 0.015, b, 0.06), (a + 0.015, b, 0.06)], 0.06, looks.RUBBER, 0, 10)
            s.tube([(a, -0.95, 0.48), (a, 0.95, 0.48)], 0.018, looks.WHITE_IRON, -5, 6)
        for b, high in ((-0.95, 0.80), (0.95, 1.05)):
            for c in (high, high - 0.18):
                s.tube([(-0.42, b, c), (0.42, b, c)], 0.014, looks.WHITE_IRON, 0, 6)
        s.box((-0.42, 0.42), (-0.93, 0.93), (0.50, 0.62), (looks.BLUE[0], "canvas"), 0, 0.04, 2)
        s.box((-0.44, 0.44), (-0.95, 0.32), (0.56, 0.645), blanket, 0, 0.03, 2)
        s.box((-0.30, 0.30), (0.56, 0.90), (0.615, 0.71), (looks.WHITE[0], "canvas"), 0, 0.045, 2)


def balusters(s, a, b, y, z, high, count, look):
    """A low rail of turned posts of cement under a flat one."""
    s.box((a, b), (y - 0.07, y + 0.07), (z, z + 0.08), look, 0, 0.012)
    s.box((a, b), (y - 0.09, y + 0.09), (z + high - 0.09, z + high), look, 0, 0.016, 2)
    for i in range(count):
        with s.at(moved(a + (b - a) * (i + 0.5) / count, y, z + 0.075)):
            h = high - 0.16
            line = [(0.055, 0.0), (0.055, h * 0.10), (0.032, h * 0.18), (0.062, h * 0.42)]
            s.turned([*line, (0.034, h * 0.78), (0.055, h * 0.88), (0.055, h)], look, 0, 8)


def emergency(s):
    wide, deep, base, high = 9.0, 4.2, 0.25, 3.7
    with s.at(moved(y=3.57)):
        works.slab(s, (-wide - 0.5, wide + 0.5), (-deep - 2.0, deep + 0.5), looks.FLOOR, base, 4.8)
        front = [civic.panes(x, 1.45, 1.7, 1.25, looks.WHITE_PAINT, 3, True) for x in (-6.6, 5.0, 7.4)]
        front.append(civic.Opening(0, base, 3.8, 2.5, treatment, True))
        side = [civic.blades(y, 1.5, 1.35, 1.15, looks.WHITE_PAINT, True) for y in (-1.9, 1.9)]
        back = [civic.panes(x, 1.5, 1.5, 1.15, looks.WHITE_PAINT, 2, True) for x in (-6.0, -2.0, 1.7, 6.6)]
        back.append(civic.door(-4.0, base, 1.05, 2.15, BLUE_WOOD))
        sides = {"front": front, "left": side, "right": side, "back": back}
        civic.hull(s, (-wide, wide), (-deep, deep), (base - 0.05, high), WHITE_WALL, sides, BLUE_FOOT, 1.35)
        fittings.terrace(s, (-wide - 0.3, wide + 0.3), (-deep - 0.3, deep + 0.3), high + 0.22, 0.34, looks.CEMENT)
        way_in(s, -deep, base)
        shelter(s, -deep - 7.6, -deep - 0.36)
        with s.at(moved(y=-deep)):
            fittings.cross(s, -4.1, 0, 2.45, 1.1, GREEN_SIGN, WHITE_WALL)
            fittings.papers(s, 2.95, 1.55, 5)
            for x in (-6.6, 5.0, 7.4):
                openings.hood(s, x, 2.88, 1.7)
            for x, z in ((-8.3, 2.7), (3.75, 0.9), (8.6, 1.7)):
                things.fallen_plaster(s, x, z, 0.4, 0.45)
        for x in (-6.6, 6.6):
            fittings.bench(s, x, -deep - 0.70, base, 3.0)
        things.bucket(s, -7.7, -deep - 0.78, base + 0.45, looks.GREEN, 0.13, 0.24)
        for x in (-7.6, -6.9, 7.3, 8.0):
            works.bollard(s, x, -deep - 3.0, 0.0)
        with s.at(moved(y=deep, turn=math.pi)):
            for x in (3.8, -0.2, -5.0):
                fittings.cooler(s, x, 2.55, 1.6)
            for x in (-wide + 0.3, wide - 0.3):
                fittings.drain(s, x, base, high + 0.1)
        s.box((2.2, 4.6), (0.4, 2.8), (high + 0.2, high + 1.05), looks.CEMENT, 0, 0.03, 2)
        fittings.tank(s, 3.4, 1.6, high + 1.05, 1.0, 1.6, looks.BLUE)


def treatment(s):
    """The room behind the sliding doors: a bed on wheels, a drip and a cupboard."""
    openings.room(s, 0, 0.25, 3.8, 2.5, 3.0, WHITE_WALL, civic.THICK, floor=looks.CEMENT)
    bed(s, -0.35, 1.55, 0.25, 0.12, (looks.WHITE[0], "canvas"), True)
    s.tube([(0.35, 2.2, 0.25), (0.35, 2.2, 2.2), (0.12, 2.2, 2.2)], 0.014, looks.WHITE_IRON, 0, 6)
    s.box((0.06, 0.18), (2.16, 2.22), (1.85, 2.15), (looks.WHITE[0], "plain"), 0, 0.02)
    s.box((1.0, 1.8), (2.5, 3.0), (0.25, 2.05), looks.WHITE_PAINT, 0, 0.02)
    for x in (1.2, 1.6):
        s.box((x - 0.17, x + 0.17), (2.48, 2.52), (0.95, 1.95), looks.GLASS, 0, 0.004)
    fittings.tube_lamp(s, 0, 1.4, 2.7, 1.5)


def way_in(s, y, base):
    """Two sliding doors of glass, one half open, on a rail over the way in, with a ramp for beds."""
    with s.at(moved(y=y)):
        civic.frame(s, 0, base, 3.9, 2.55, looks.WHITE_PAINT, 0.09, (-0.05, 0.12), foot=False)
        s.box((-2.95, 2.95), (-0.17, -0.09), (2.86, 2.99), looks.IRON, 0, 0.01)
        for a, b in ((-2.75, -1.35), (0.45, 1.85)):
            for p in (a, b - 0.08):
                s.box((p, p + 0.08), (-0.16, -0.10), (base + 0.02, 2.86), looks.WHITE_PAINT, 0, 0.008)
            for z in (base + 0.02, 1.25, 2.72):
                s.box(
                    (a + 0.08, b - 0.08),
                    (-0.157, -0.103),
                    (z, z + 0.12),
                    RED_LINE if z == 1.25 else looks.WHITE_PAINT,
                    0,
                    0.006,
                )
            s.box((a + 0.08, b - 0.08), (-0.135, -0.125), (base + 0.14, 2.72), looks.GLASS, 0, 0)
    ramp = [(y - 1.98, 0.0), (y - 1.98, base), (y - 3.6, 0.02), (y - 3.6, 0.0)]
    s.loft([[(e, a, b) for a, b in ramp] for e in (-2.4, 2.4)], looks.CEMENT)


def shelter(s, y0, y1):
    """The wide roof under which the ambulance stops, with its name in red."""
    s.box((-6.4, 6.4), (y0, y1), (3.72, 4.12), looks.CEMENT, 0, 0.05, 2)
    s.box((-6.43, 6.43), (y0 - 0.035, y0 + 0.05), (3.78, 4.05), RED_LINE, 0, 0.012)
    for way in (-1, 1):
        s.box(sorted((way * 6.36, way * 6.435)), (y0 + 0.06, y1 - 0.05), (3.78, 4.05), RED_LINE, 0, 0.012)
        with s.at(moved(way * 5.9, y0 + 0.4, 4.10)):
            s.turned([(0.14, 0.0), (0.14, 0.09), (0.11, 0.10)], looks.IRON, 0, 14)
            look = (looks.RED if way < 0 else looks.BLUE)[0], "plain"
            s.turned([(0.11, 0.09), (0.11, 0.27), (0.075, 0.35), (0.01, 0.37)], look, 14, 14)
    with s.at(moved(y=y0 + 0.12)):
        s.box((-4.0, 4.0), (-0.02, 0.16), (4.11, 5.18), looks.WHITE_BOARD, 0, 0.015)
        for z in (4.10, 5.13):
            s.box((-4.08, 4.08), (-0.05, 0.18), (z, z + 0.08), RED_LINE, 0, 0.012)
        signs.words(s, "URGENCES", 0, 4.655, 0.62, (looks.RED[0], "coat"), -0.02, 0.05, 7.0)
        for x in (-3.2, 0.0, 3.2):
            s.tube([(x, 0.16, 4.9), (x, 1.1, 4.12)], 0.025, looks.IRON, 0, 6)
    for x in (-5.3, 5.3):
        for y in (y0 + 1.0, y0 + 6.0):
            with s.at(moved(x, y)):
                line = [(0.40, 0.0), (0.40, 0.34), (0.36, 0.42), (0.19, 0.48), (0.19, 3.45), (0.34, 3.74)]
                s.turned(line, WHITE_WALL, 0, 20)
                for z in (0.70, 1.26):
                    s.turned([(0.188, z), (0.205, z + 0.015), (0.205, z + 0.27), (0.188, z + 0.285)], RED_LINE, 0, 20)
    for x in (-3.2, 0.0, 3.2):
        for y in (y0 + 2.0, y0 + 5.0):
            fittings.tube_lamp(s, x, y, 3.73)


class Skirt(roofs.Hipped):
    """The lower of two roofs: its sheets end where the band of small windows begins."""

    def sides(self):
        for turn, slope, reach in super().sides():
            yield turn, slope, lambda x, reach=reach, most=slope.long * 0.70: min(most, reach(x))


def ward(s):
    wide, deep, out, base, count = 11.0, 4.2, 2.0, 0.45, 7
    bay, edge = 2 * wide / count, -deep - out
    with s.at(moved(y=1.10)):
        s.box((-wide - 0.4, wide + 0.4), (edge - 0.35, deep + 0.5), (0.0, base), looks.FLOOR, 0, 0.03, 2)
        front, back = [], []
        for i in range(count):
            x = -wide + bay * (i + 0.5)
            if i in (1, 3, 5):
                leaves = {"open_": 1.75, "inside": beds(x)} if i != 1 else {}
                front.append(civic.door(x, base, 1.5, 2.3, BLUE_WOOD, looks.WHITE_PAINT, leaves=2, **leaves))
            else:
                front.append(civic.blades(x, 1.62, 1.75, 1.15, BLUE_WOOD, True, looks.GREEN_CLOTH if i % 4 else None))
            back.append(civic.panes(-x, 1.62, 1.6, 1.15, BLUE_WOOD, 3, True))
        side = [civic.blades(y, 1.62, 1.35, 1.15, BLUE_WOOD, True) for y in (-1.9, 1.9)]
        sides = {"front": front, "back": back, "left": side, "right": side}
        civic.hull(s, (-wide, wide), (-deep, deep), (base - 0.1, 3.16), WHITE_WALL, sides, BLUE_FOOT, 1.5)
        gallery(s, wide, edge, bay, count, base)
        high_roof(s, wide)
        for x, w in ((0, 3.2), (-wide + bay * 1.5, 1.7), (-wide + bay * 5.5, 1.7)):
            fittings.step(s, x, edge - 0.35, w, base, 2)
        with s.at(moved(y=-deep)):
            fittings.papers(s, -9.9 + bay, 1.5, 3)
            things.fallen_plaster(s, 9.9, 2.6, 0.5, 0.4)
            things.lamp(s, 1.25, 2.3)
        with s.at(moved(y=deep, turn=math.pi)):
            things.fallen_plaster(s, 4.8, 2.5, 0.6, 0.4)
            fittings.cooler(s, -1.6, 0.9, 0.3)


def beds(x):
    def inside(s):
        openings.room(s, x, 0.45, 1.5, 2.3, 3.2, WHITE_WALL, civic.THICK, floor=looks.CEMENT)
        bed(s, x + 0.28, 2.1, 0.45, 0.0, looks.RED_CLOTH if x else looks.WAX_PRINT)
        fittings.tube_lamp(s, x, 1.6, 2.72)

    return inside


def gallery(s, wide, edge, bay, count, base):
    for i in range(count + 1):
        x = max(min(-wide + bay * i, wide - 0.12), -wide + 0.12)
        fittings.post(s, x, edge, (base - 0.02, 3.0), 0.13, WHITE_WALL, BLUE_FOOT, 0.85, False)
    s.box((-wide - 0.1, wide + 0.1), (edge - 0.10, edge + 0.10), (2.95, 3.17), looks.CEMENT, 0, 0.02, 2)
    for i in range(count):
        a, b = -wide + bay * i + 0.17, -wide + bay * (i + 1) - 0.17
        if i not in (1, 3, 5):
            balusters(s, a, b, edge, base, 0.85, 9, looks.CEMENT)
        if i in (0, 2, 6):
            things.bench(s, (a + b) / 2, -4.51, base, 2.0, 0.36, looks.OLD_WOOD)
        fittings.tube_lamp(s, (a + b) / 2, -5.2, 3.12)
    s.box((-1.3, 1.3), (edge - 0.17, edge - 0.10), (2.42, 2.94), looks.WHITE_BOARD, 0, 0.01)
    with s.at(moved(y=edge - 0.17)):
        signs.words(s, "MATERNITÉ", 0, 2.68, 0.27, looks.BLUE, 0.0, 0.012, 2.3)
    # The small cloths of the newborn, on a line between two posts.
    a = -wide + bay * 4 + 0.13
    cloths = [
        (0.06 + 0.115 * i, 0.26, s.random.uniform(0.28, 0.42), look)
        for i, look in enumerate((*BLANKETS, looks.PALE_CLOTH, looks.RED_CLOTH, looks.PALE_CLOTH, looks.WAX_PRINT))
    ]
    things.washing(s, (a, edge, 2.2), (a + bay - 0.26, edge, 2.2), cloths, 0.10)


def high_roof(s, wide):
    """Two roofs, one over the other. The small windows between them let the hot air out."""
    low = Skirt(wide + 0.7, 5.9, 3.22, 3.22 + 0.30 * 5.9)
    with s.at(moved(y=-1.0)):
        roofs.hipped(s, low, 0.98, 0.196, 0.024, 3, look=looks.RED_SHEET)
        roofs.soffit(s, wide + 0.55, 5.75, (-wide, wide, -3.2, 5.2), 3.13, 0.30)
        half, deep, z = 7.55, 1.9, 4.2
        lights = [civic.panes(-half + 2 * half * (i + 0.5) / 7, z + 0.42, 1.25, 0.46, BLUE_WOOD, 2) for i in range(7)]
        ends = [civic.panes(0, z + 0.42, 1.25, 0.46, BLUE_WOOD, 2)]
        sides = {"front": lights, "back": lights, "left": ends, "right": ends}
        civic.hull(s, (-half, half), (-deep, deep), (z, 5.38), WHITE_WALL, sides)
        top = roofs.Hipped(half + 0.6, deep + 0.6, 5.42, 6.24)
        roofs.hipped(s, top, 0.98, 0.196, 0.024, 3, look=looks.RED_SHEET)
        for turn in (0.0, math.pi):
            with s.at(moved(turn=turn)):
                roofs.gutter(s, (-wide - 0.7, wide + 0.7), -5.97, 3.19, 0.07)
        x = -wide - 0.3
        roofs.pipe(s, [(x, -5.95, 3.1), (x, -5.90, 2.9), (x, -5.48, 2.6), (x, -5.48, 0.5)], 0.05)


def walkway(s):
    """Six metres of the covered way. Several stand in a row, so its ends are plain."""
    long = 3.0
    for i in range(2):
        a = -long + long * i
        s.box((a + 0.004, a + long - 0.004), (-1.15, 1.15), (0.0, 0.22 - 0.004 * i), looks.FLOOR, 0, 0.015)
    for x in (-2.2, 2.2):
        for y in (-0.95, 0.95):
            fittings.post(s, x, y, (0.2, 2.55), 0.09, WHITE_WALL, BLUE_FOOT, 0.80, False)
            s.tube([(x, y, 2.05), (x, y * 1.32, 2.52)], 0.02, looks.IRON, 0, 6)
        s.box((x - 0.05, x + 0.05), (-1.36, 1.36), (2.50, 2.62), looks.OLD_WOOD, 0, 0.008)
        s.box((x - 0.04, x + 0.04), (-0.05, 0.05), (2.60, 3.02), looks.OLD_WOOD, 0, 0.006)
        for way in (-1, 1):
            slope = roofs.Slope((x - 0.05, x + 0.05), (-1.36, 2.62), (0.0, 3.02))
            with s.at(moved(2 * x if way > 0 else 0, 0, 0, turn=0.0 if way < 0 else math.pi)):
                roofs.beam(
                    s, slope.at(x, 0.0, 0.03), slope.at(x, slope.long, 0.03), Vector((1, 0, 0)), slope.up, 0.04, 0.09
                )
    for way in (-1, 1):
        with s.at(moved(turn=0.0 if way < 0 else math.pi)):
            slope = roofs.Slope((-long, long), (-1.5, 2.66), (0.0, 3.11))
            roofs.sheets(s, slope, 1.0, 1, 0.125, 0.018, 4, look=[looks.RED_SHEET, looks.RED_SHEET, looks.ZINC])
            roofs.nails(s, slope, (0.18, 1.35), 0.5)
            for y, z in ((-1.25, 2.645), (-0.62, 2.83)):
                s.box(
                    (-long + 0.02, long - 0.02), (y - 0.03, y + 0.03), (z - 0.04, z + 0.025), looks.OLD_WOOD, 0, 0.005
                )
    roofs.ridge(s, (-long + 0.02, long - 0.05), 0, 3.135, (0.30, 0.30), 0.24, 2.0)
    things.bench(s, 0, 0.62, 0.22, 3.2, 0.36, looks.OLD_WOOD)
    fittings.tube_lamp(s, 0, 0, 2.60)
    s.box((-2.2, 2.2), (-0.03, 0.03), (2.60, 2.64), looks.IRON, 0, 0)
    things.sandals(s, 0.7, 0.2, 0.22, 0.3, looks.BLUE)
