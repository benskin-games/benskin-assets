"""A villa of two floors: columns carry a balcony and a gable over its door. A wall closes its yard."""

import math

from . import looks, openings, roofs, things, two_storey, walls
from .solid import moved

WIDE, FRONT, BACK, FLOOR, HIGH = 5.5, -3.45, 4.55, 0.35, 6.32
MIDDLE = 0.55
UPPER = 3.45
WINDOW, SIDE = (1.50, 1.40), (1.30, 1.30)
LEVELS = (1.20, 4.30)
ROOF = roofs.Hipped(6.0, 4.5, 6.30, 8.24)
COLUMNS = (-2.20, -0.75, 0.75, 2.20)
COLUMN_Y = -4.75
TILES = {"wide": 1.05, "pitch": 0.21, "deep": 0.024, "look": looks.RED_SHEET}


def floor(s):
    s.box((-5.65, 5.65), (-3.62, 4.65), (0.0, FLOOR), looks.FLOOR, 0, 0.022, 2)
    s.box((-5.65, 5.65), (-5.05, -3.60), (0.0, FLOOR - 0.004), looks.FLOOR, 3, 0.022, 2)
    # Tiles in two colours under the balcony.
    for i in range(12):
        for j in range(3):
            x, y = -2.70 + 0.45 * i, -4.93 + 0.45 * j
            look = looks.CREAM if (i + j) % 2 else looks.RUST_WALL
            s.box((x + 0.004, x + 0.446), (y + 0.004, y + 0.446), (FLOOR - 0.02, FLOOR + 0.006), look, 0, 0.003)


def sliding(s, x, z, w, h, cloth, barred, way=1):
    """A window in a white frame. One of its two panes is pushed aside, and a curtain hangs in the open half."""
    openings.room(s, x, z, w, h)
    half = (w - 0.09) / 2
    openings.curtain(s, x + way * half / 2, z + 0.06, half - 0.04, h - 0.13, cloth, 0.12, 5, 0.86)
    openings.frame(s, x, z, w, h, looks.WHITE_IRON, 0.045, 0.012, 0.10)
    for i, slip in enumerate((0.0, 0.05)):
        y = 0.045 + 0.026 * i
        a, b = sorted((x - way * (half - slip), x + way * (0.03 + slip)))
        for c, d in ((a, a + 0.035), (b - 0.035, b)):
            s.box((c, d), (y - 0.011, y + 0.011), (z + 0.045, z + h - 0.045), looks.WHITE_IRON, 0, 0.003)
        for c in (z + 0.045, z + h - 0.08):
            s.box((a + 0.035, b - 0.035), (y - 0.011, y + 0.011), (c, c + 0.035), looks.WHITE_IRON, 0, 0.003)
        s.box((a + 0.03, b - 0.03), (y - 0.002, y + 0.002), (z + 0.07, z + h - 0.07), looks.GLASS, 0, 0)
    openings.sill(s, x, z, w)
    # Raised plaster around the hole.
    out = 0.115
    for a, b in ((x - w / 2 - out, x - w / 2 - 0.004), (x + w / 2 + 0.004, x + w / 2 + out)):
        s.box((a, b), (-0.030, 0.02), (z + 0.002, z + h), looks.WHITE_PAINT, 0, 0.008)
    s.box((x - w / 2 - out, x + w / 2 + out), (-0.034, 0.02), (z + h + 0.002, z + h + out), looks.WHITE_PAINT, 0, 0.010)
    s.box(
        (x - w / 2 - out - 0.05, x + w / 2 + out + 0.05),
        (-0.085, 0.02),
        (z + h + out, z + h + out + 0.045),
        looks.CEMENT,
        6,
        0.010,
        2,
    )
    if barred:
        openings.bars(s, x, z, w, h, round(w / 0.165))


def shell(s, across, holes, inset=0.0, foot=()):
    s.wall((across[0] + inset, across[1] - inset), (0.20, HIGH), (0, 0.16), looks.CREAM, holes)
    out = 0.055 if inset else -0.028
    a, b = across[0] + out, across[1] - out
    s.wall((a, b), (0.22, 0.92), (-0.030, 0.05), looks.RUST_WALL, foot, round_=0.012)
    if not foot:
        s.box((a, b), (-0.048, 0.02), (0.922, 0.985), looks.CEMENT, 6, 0.014, 2)
    s.box(
        (a - (0 if inset else 0.03), b + (0 if inset else 0.03)),
        (-0.055, 0.05),
        (3.26, 3.49),
        looks.WHITE_PAINT,
        0,
        0.022,
        2,
    )
    s.box(
        (a - (0 if inset else 0.05), b + (0 if inset else 0.05)),
        (-0.085, 0.05),
        (3.492, 3.535),
        looks.WHITE_PAINT,
        -5,
        0.012,
        2,
    )


def front(s):
    with s.at(moved(y=FRONT)):
        low, up = (-0.70, 0.70, FLOOR - 0.02, 2.60), (-0.70, 0.70, 3.52, 5.70)
        windows = [(x, z) for x in (-4.1, 4.1) for z in LEVELS]
        shell(
            s,
            (-WIDE, WIDE),
            [low, up, *(openings.hole(x, z, *WINDOW) for x, z in windows)],
            0,
            [(-0.704, 0.704, 0.0, 3.0)],
        )
        for a, b in ((-WIDE - 0.02, -0.82), (0.82, WIDE + 0.02)):
            s.box((a, b), (-0.048, 0.02), (0.922, 0.985), looks.CEMENT, 6, 0.014, 2)
        for x, z in windows:
            cloth = looks.RED_CLOTH if z < 3 else looks.PALE_CLOTH
            sliding(s, x, z, *WINDOW, cloth, z < 3, 1 if x * (z - 3) > 0 else -1)
        for z, high, look in ((FLOOR, 2.25, looks.WOOD), (3.54, 2.16, looks.BLUE_PAINT)):
            openings.room(s, 0, z, 1.40, high)
            openings.frame(s, 0, z, 1.40, high, looks.WHITE_PAINT, 0.07, 0.035, foot=False)
            for way in (-1, 1):
                with s.at(moved(way * 0.625, 0.02, z + 0.012)):
                    openings.leaf(
                        s, -way * 0.62, high - 0.09, look, ((0.06, 0.30), (0.35, 0.60), (0.65, 0.94)), way > 0
                    )
        things.lamp(s, -1.05, 2.15)
        things.lamp(s, 1.05, 2.15)
        things.lamp(s, 1.05, 5.25)
        things.meter(s, 5.18, 1.30, lead=0.14)
        things.fallen_plaster(s, -5.12, 3.02, 0.24, 0.30, 4)
        things.fallen_plaster(s, 2.72, 1.18, 0.30, 0.24, 8)


def sides(s):
    for way in (-1, 1):
        with s.at(moved(x=way * WIDE, turn=way * math.pi / 2)):
            ends = sorted((way * FRONT, way * BACK))
            middles = (way * -1.45, way * 2.55)
            shell(s, ends, [openings.hole(x, z, *SIDE) for x in middles for z in (1.25, 4.35)], 0.15)
            for i, x in enumerate(middles):
                for z in (1.25, 4.35):
                    cloth = (looks.PALE_CLOTH, looks.RED_CLOTH, looks.WAX_PRINT)[(i + (z > 3) + (way > 0)) % 3]
                    sliding(s, x, z, *SIDE, cloth, z < 3, -1 if i else 1)
            things.fallen_plaster(s, way * 0.55, 1.50, 0.46, 0.36, 5 + way)
            things.fallen_plaster(s, way * 0.75, 5.60, 0.30, 0.26, 9 + way)
            two_storey.cooler(s, way * 0.55, 4.05)


def back(s):
    with s.at(moved(y=BACK, turn=math.pi)):
        door = (-0.45, 0.45, FLOOR - 0.02, 2.45)
        holes = [openings.hole(x, z, *SIDE) for x in (-3.4, 3.4) for z in (1.25, 4.35)]
        shell(s, (-WIDE, WIDE), [door, openings.hole(0, 4.85, 0.70, 0.60), *holes], 0, [(-0.454, 0.454, 0.0, 3.0)])
        openings.room(s, 0, FLOOR, 0.90, 2.10)
        openings.frame(s, 0, FLOOR, 0.90, 2.10, looks.WOOD, 0.055, 0.03, foot=False)
        with s.at(moved(-0.39, 0.02, FLOOR + 0.012)):
            openings.leaf(s, 0.78, 2.02, looks.WOOD)
        openings.window(s, 0, 4.85, 0.70, 0.60, looks.WOOD, None, False)
        for x in (-3.4, 3.4):
            for z in (1.25, 4.35):
                sliding(s, x, z, *SIDE, looks.PALE_CLOTH, z < 3)
        s.tube([(1.35, -0.07, 0.36), (1.35, -0.07, 5.9)], 0.05, looks.WHITE, -12, 10)
        for z in (0.8, 2.4, 4.0, 5.6):
            s.box((1.28, 1.42), (-0.125, 0.0), (z, z + 0.03), looks.IRON, 0, 0.004)
        things.fallen_plaster(s, -1.45, 1.62, 0.52, 0.44, 6)


def column(s, x, z0, z1, r):
    """A round column with a foot and a head of rings."""
    foot = [(r * 1.38, z0), (r * 1.40, z0 + 0.05), (r * 1.22, z0 + 0.09), (r * 1.24, z0 + 0.13), (r * 1.02, z0 + 0.18)]
    body = [(r, z0 + 0.9), (r * 0.90, z1 - 0.24)]
    head = [
        (r * 1.05, z1 - 0.22),
        (r * 1.05, z1 - 0.19),
        (r * 0.92, z1 - 0.17),
        (r * 1.25, z1 - 0.08),
        (r * 1.28, z1 - 0.06),
    ]
    with s.at(moved(x, COLUMN_Y)):
        s.turned(foot + body + head, looks.WHITE_PAINT, 0, 20)
        s.box((-r * 1.35, r * 1.35), (-r * 1.35, r * 1.35), (z1 - 0.062, z1 + 0.01), looks.WHITE_PAINT, 0, 0.010)


def balcony(s):
    s.box((-2.44, 2.44), (-4.98, FRONT + 0.02), (3.20, UPPER), looks.WHITE_PAINT, 0, 0.022, 2)
    s.box((-2.50, 2.50), (-5.04, FRONT + 0.01), (3.37, UPPER - 0.01), looks.WHITE_PAINT, -5, 0.018, 2)
    for x in COLUMNS:
        column(s, x, FLOOR, 3.21, 0.155)
        column(s, x, UPPER, 6.12, 0.130)
    y = COLUMN_Y
    runs = [((a + 0.17, y), (b - 0.17, y)) for a, b in zip(COLUMNS, COLUMNS[1:])]
    runs += [((x, y + 0.17), (x, FRONT - 0.03)) for x in (COLUMNS[0], COLUMNS[-1])]
    for a, b in runs:
        long = math.dist(a, b)
        with s.at(moved(a[0], a[1], UPPER, turn=math.atan2(b[1] - a[1], b[0] - a[0]))):
            s.box((-0.03, long + 0.03), (-0.075, 0.075), (0.0, 0.08), looks.WHITE_PAINT, -4, 0.010)
            s.box((-0.03, long + 0.03), (-0.095, 0.095), (0.78, 0.88), looks.WHITE_PAINT, 0, 0.022, 2)
            count = max(2, round(long / 0.20))
            for i in range(count):
                with s.at(moved(long * (i + 0.5) / count)):
                    shape = (
                        (0.050, 0.07),
                        (0.050, 0.12),
                        (0.028, 0.15),
                        (0.062, 0.30),
                        (0.054, 0.38),
                        (0.026, 0.56),
                        (0.034, 0.63),
                        (0.050, 0.68),
                        (0.050, 0.79),
                    )
                    s.turned(shape, looks.WHITE_PAINT, 0, 9)
    things.plant(s, -1.85, -3.85, UPPER, 0.95)
    things.plant(s, 1.85, -3.85, UPPER, 0.85)
    things.plant(s, -2.75, -3.85, FLOOR, 1.15)
    things.plant(s, 2.75, -3.85, FLOOR, 1.05)


def portico(s):
    """The gable over the balcony. Its two slopes run into the roof of the house."""
    s.box((-2.56, 2.56), (-4.93, -3.20), (6.11, 6.36), looks.WHITE_PAINT, 0, 0.018, 2)
    s.plate([(-2.45, 6.35), (2.45, 6.35), (0, 7.50)], (-4.86, -4.70), looks.CREAM)
    with s.at(moved(y=-4.862)):
        openings.ring(s, 0, -0.01, 6.82, 0.21, 0.035, looks.WHITE_PAINT, 24)
        s.box((-0.19, 0.19), (-0.004, 0.02), (6.63, 7.01), looks.DARK, 0, 0)
        for i in range(5):
            s.box((-0.19, 0.19), (-0.020, 0.012), (6.655 + 0.075 * i, 6.690 + 0.075 * i), looks.WHITE_PAINT, 0, 0.004)
    for way in (-1, 1):
        with s.at(moved(turn=way * math.pi / 2)):
            x = sorted((way * -5.10, way * -0.75))
            slope = roofs.Slope(x, (-2.86, 6.335), (0.0, 7.68))
            roofs.sheets(s, slope, 1.05, 2, 0.21, 0.024, 4, look=looks.RED_SHEET)
            roofs.nails(s, slope, (0.14, slope.long * 0.52), 0.42)
            edge = way * -5.08
            roofs.beam(
                s,
                slope.at(edge, 0.02, -0.02),
                slope.at(edge, slope.long, -0.02),
                roofs.Vector((1, 0, 0)),
                slope.up,
                0.014,
                0.17,
                looks.WHITE_PAINT,
            )
            s.box(tuple(x), (-2.80, -2.45), (6.27, 6.29), looks.WHITE_PAINT, 0, 0)
    roofs.cap(s, roofs.Vector((0, -5.12, 7.70)), roofs.Vector((0, -0.9, 7.70)), 0.47, look=looks.RED_SHEET)


def roof(s):
    with s.at(moved(y=MIDDLE)):
        roofs.hipped(s, ROOF, steps=4, overlap=2.45, **TILES)
        x, y = ROOF.half
        inner = (-WIDE + 0.02, WIDE - 0.02, FRONT - MIDDLE + 0.02, BACK - MIDDLE - 0.02)
        roofs.soffit(s, x - 0.03, y - 0.03, inner, 6.235, 0.25)
        for quarter in range(4):
            half, out = (x, y) if quarter % 2 == 0 else (y, x)
            with s.at(moved(turn=quarter * math.pi / 2)):
                roofs.fascia(s, (-half + 0.012, half - 0.012), -out + 0.014, 6.30, 0.16, looks.WHITE_PAINT)
        for turn, slope, _ in list(ROOF.sides())[1:3]:
            with s.at(moved(turn=turn)):
                roofs.weight(s, slope, 0.7, 1.9, "stone")
    two_storey.dish(s, 4.9, FRONT, 5.98)


def house(s):
    floor(s)
    front(s)
    sides(s)
    back(s)
    balcony(s)
    portico(s)
    roof(s)


def build(s):
    walls.around(s, house, 1.1)


def guarded(s):
    """The same house behind a higher wall with razor wire, and a guard at the gate."""
    walls.around(
        s,
        house,
        1.1,
        walls.barbed,
        True,
        look=looks.STEEL_BLUE,
        pillars=looks.GREY_WALL,
        foot=looks.OXBLOOD,
        number="27",
    )
