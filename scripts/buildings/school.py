"""The lycée: two floors of ochre rooms behind a gallery, stairs at its end, and a long roof of old sheets."""

import math

from . import civic, fittings, grand, looks, openings, roofs, signs, things
from .solid import moved

WIDE, DEEP, OUT, BASE, STEP = 18.0, 4.3, 2.1, 0.45, 3.5
EDGE, TOP, ROOM = -DEEP - OUT, BASE + 2 * STEP, 7.2
OCHRE, BROWN, LEAF = looks.YELLOW_WALL, looks.BROWN_BASE, grand.BLUE_WOOD
SCHOOL_BOARD = (looks.GREEN_BOARD[0], "coat")
CHALK = (looks.WHITE[0], "coat")
OLD_SHEETS = [looks.ZINC, looks.ZINC, looks.ZINC, looks.RED_SHEET]
NUMBERS = (("6e", "5e", "4e", "3e", "2nde"), ("1ère", "Tle A", "Tle C", "Tle D", "Labo"))
SUMS = (("2x + 7 = 19", "x = 6"), ("La liberté", "se mérite"), ("U = R x I", "I = 4 A"))
RIDGE, RISE, FRONT, REAR = -0.80, 2.0, EDGE - 0.85, DEEP + 0.9


def desk(s, x, y, z, turn=0.0, look=looks.OLD_WOOD):
    """A table and a bench in one piece, as schools have them. Who sits at it looks towards -y."""
    with s.at(moved(x, y, z, turn=turn)):
        s.box((-0.62, 0.62), (-0.36, -0.02), (0.70, 0.73), look, 6, 0.006)
        s.box((-0.60, 0.60), (-0.33, -0.05), (0.56, 0.575), look, -8, 0)
        s.box((-0.62, 0.62), (0.20, 0.45), (0.42, 0.45), look, 0, 0.006)
        for a in (-0.52, 0.52):
            s.box((a - 0.025, a + 0.025), (-0.34, 0.44), (0.0, 0.06), look, -8, 0.004)
            for b, high in ((-0.20, 0.70), (0.33, 0.42)):
                s.box((a - 0.02, a + 0.02), (b - 0.04, b + 0.04), (0.055, high), look, -4, 0.004)


def classroom(x, z, words):
    """What an open door shows: the board with the last lesson, and rows of tables."""

    def inside(s):
        openings.room(s, x, z, 1.05, 2.2, 0.5, OCHRE, civic.THICK, floor=looks.FLOOR)
        with s.at(moved(x, 0.62, z)):
            s.box((-0.50, 0.50), (-0.02, 0.0), (0.95, 1.95), SCHOOL_BOARD, 0, 0.004)
            for i, text in enumerate(words):
                signs.words(s, text, 0, 1.70 - 0.32 * i, 0.13, CHALK, -0.02, 0.002, 0.86)
        desk(s, x, 0.42, z)

    return inside


def front(s):
    found = []
    for f in range(2):
        z = BASE + STEP * f
        for i in range(5):
            x = -WIDE + ROOM * i
            leaf = LEAF if f else looks.WOOD
            if (i + 2 * f) % 3 == 1:
                words = SUMS[(i + f) % 3]
                found.append(
                    civic.door(x + 0.95, z, 1.05, 2.2, leaf, looks.CEMENT, 1.9, inside=classroom(x + 0.95, z, words))
                )
            else:
                found.append(civic.door(x + 0.95, z, 1.05, 2.2, leaf, looks.CEMENT, simple=f > 0))
            for n, c in enumerate((2.75, 4.55, 6.15)):
                if (i * 3 + n + f) % 7:
                    found.append(civic.blades(x + c, z + 1.15, 1.35, 1.05, looks.CEMENT, step=0.15))
                else:
                    found.append(civic.pierced(x + c, z + 1.15, 1.35, 1.05, 4, 3))
            found.append(civic.pierced(x + 3.75, z + 2.55, 6.4, 0.52, 13, 1))
    return found


def walls(s):
    back, ends = [], []
    for f in range(2):
        z = BASE + STEP * f
        for i in range(5):
            x = -WIDE + ROOM * i
            for n, c in enumerate((1.5, 3.6, 5.7)):
                window = civic.blades if (i + f + n) % 3 else civic.panes
                back.append(window(x + c, z + 1.2, 1.4, 1.15, looks.CEMENT))
            back.append(civic.pierced(x + 3.6, z + 2.65, 6.4, 0.42, 12, 1))
        ends += [civic.panes(y, z + 1.2, 1.3, 1.15, looks.CEMENT, 2) for y in (-1.7, 1.7)]
    found = front(s)
    sides = {"front": found, "back": back, "left": ends, "right": ends}
    civic.hull(s, (-WIDE, WIDE), (-DEEP, DEEP), (BASE - 0.1, TOP + 0.05), OCHRE, sides, BROWN, BASE + 1.05, 1)
    # The same brown band runs around the upper floor.
    low = (BASE + STEP + 0.005, BASE + STEP + 1.0)
    for name in ("front", "back", "left", "right"):
        place, across = civic.side(name, (-WIDE, WIDE), (-DEEP, DEEP))
        out = 0.052 if name in ("left", "right") else -0.02
        doors = [o for o in found if o.foot and o.z > STEP] if name == "front" else []
        holes = [(o.x - o.wide / 2, o.x + o.wide / 2, low[0] - 1, low[1] + 1) for o in doors]
        with s.at(place):
            s.wall((across[0] + out, across[1] - out), low, (-0.024, 0.05), BROWN, holes, round_=0.011, steps=1)


def gallery(s):
    bay = 2 * WIDE / 10
    for i in range(10):
        a, b = -WIDE - 0.12 + 3.62 * i, -WIDE - 0.12 + 3.62 * (i + 1) - 0.006
        s.box((a, b), (EDGE, -DEEP + 0.05), (BASE + STEP - 0.26, BASE + STEP), looks.CEMENT, 0, 0.022, 2)
        fittings.tube_lamp(s, (a + b) / 2, -DEEP - 1.1, BASE + STEP - 0.26)
    s.box((WIDE + 0.09, WIDE + 3.5), (EDGE, -DEEP + 0.05), (BASE + STEP - 0.26, BASE + STEP), looks.CEMENT, 0, 0.022, 2)
    s.box((-WIDE - 0.2, WIDE + 3.6), (EDGE - 0.12, EDGE + 0.24), (TOP - 0.22, TOP + 0.10), looks.CEMENT, 0, 0.022, 2)
    for i in range(11):
        x = max(min(-WIDE + bay * i, WIDE - 0.14), -WIDE + 0.14)
        fittings.post(s, x, EDGE + 0.18, (BASE - 0.02, TOP - 0.2), 0.16, looks.CEMENT, BROWN, 1.05, False)
    for i in range(10):
        a, b, z = -WIDE + bay * i + 0.17, -WIDE + bay * (i + 1) - 0.17, BASE + STEP
        s.box((a, b), (EDGE + 0.10, EDGE + 0.28), (z + 0.80, z + 0.91), looks.CEMENT, 0, 0.018, 2)
        for j in range(8):
            x = a + (b - a) * (j + 0.5) / 8
            s.box((x - 0.06, x + 0.06), (EDGE + 0.13, EDGE + 0.25), (z - 0.01, z + 0.81), OCHRE, 0, 0.012)
    with s.at(moved(y=-DEEP)):
        for f, row in enumerate(NUMBERS):
            for i, text in enumerate(row):
                x, z = -WIDE + ROOM * i + 1.78, BASE + STEP * f + 1.78
                s.box((x - 0.2, x + 0.2), (-0.02, 0.0), (z, z + 0.24), looks.WHITE_BOARD, 0, 0.004)
                signs.words(s, text, x, z + 0.12, 0.13, looks.DARK, -0.02, 0.003, 0.33)
        for x, z in ((-16.4, 1.9), (2.0, 5.5), (11.55, 2.2), (-3.5, 6.0)):
            things.fallen_plaster(s, x, z, 0.4, 0.5)
        fittings.papers(s, -8.7, 1.7, 4)
    # What the school asks of its pupils.
    y = EDGE - 0.12
    s.box((-5.28, 5.28), (y - 0.06, y), (TOP - 1.05, TOP - 0.27), LEAF, 0, 0.01)
    s.box((-5.2, 5.2), (y - 0.075, y), (TOP - 0.98, TOP - 0.34), looks.WHITE_BOARD, 0, 0.004)
    with s.at(moved(y=y - 0.075)):
        signs.words(
            s, "DISCIPLINE  –  TRAVAIL  –  SUCCÈS", 0, TOP - 0.66, 0.36, (looks.BLUE[0], "coat"), 0.0, 0.012, 9.7
        )
    for x in (-9.0, 4.5):
        things.bench(s, x, -DEEP - 0.55, BASE, 2.2, 0.36, looks.OLD_WOOD)
    things.bucket(s, -13.4, -DEEP - 0.3, BASE, looks.BLUE)
    things.broom(s, -13.0, -DEEP - 0.25, BASE)


def flight(s, x, ends, z, rise, look=looks.CEMENT, count=10):
    """Steps cast in one piece, wide along x, that climb from ends[0] to ends[1] along y."""
    (a, b), deep, up = ends, (ends[1] - ends[0]) / count, rise / count
    outline = []
    for i in range(count):
        outline += [(a + deep * i, z + up * i), (a + deep * i, z + up * (i + 1))]
    outline += [(b, z + rise), (b, z + rise - 0.20), (a + deep * 1.2, z)]
    s.loft([[(e, y, c) for y, c in outline] for e in x], look)
    for i in range(count):
        y, c = a + deep * i, z + up * (i + 1)
        near = sorted((y - math.copysign(0.02, deep), y + math.copysign(0.05, deep)))
        s.box((x[0] + 0.01, x[1] - 0.01), near, (c - 0.04, c + 0.008), look, 6, 0.01)


def stairs(s):
    a, b, turn, half = WIDE + 0.35, WIDE + 3.4, -DEEP + 3.6, STEP / 2
    flight(s, (a + 0.05, a + 1.45), (-DEEP - 0.6, turn), BASE, half)
    flight(s, (a + 1.60, a + 3.0), (turn, -DEEP - 0.6), BASE + half, half)
    s.box((a, b), (turn + 0.02, turn + 1.5), (BASE + half - 0.2, BASE + half), looks.CEMENT, 0, 0.02, 2)
    for x in (a + 0.12, b - 0.12):
        s.box((x - 0.12, x + 0.12), (turn + 1.2, turn + 1.44), (BASE - 0.02, BASE + half - 0.18), looks.CEMENT, 0, 0.02)
        fittings.post(s, x, EDGE + 0.17, (BASE - 0.02, TOP - 0.2), 0.15, looks.CEMENT, BROWN, 1.05, False)
    low, high, y0 = BASE + half, BASE + STEP, -DEEP - 0.6
    rails = [
        [(a + 0.02, y0, BASE), (a + 0.02, turn, low)],
        [(a + 0.03, turn + 1.42, low), (b - 0.03, turn + 1.42, low)],
        [(b - 0.03, turn, low), (b - 0.03, y0, high)],
        [(WIDE + 0.1, EDGE + 0.18, high), (b - 0.05, EDGE + 0.18, high)],
        [(b - 0.05, EDGE + 0.18, high), (b - 0.05, y0, high)],
    ]
    for points in rails:
        fittings.handrail(s, points, (LEAF[0], "steel"), 0.95, 1.1)


def gable_roof(s, x, front_, rear, ridge, z, rise, sheets, wide=1.36, pitch=0.34, courses=2, wood=1.8):
    """Two slopes of old sheets on their timber, with the bent sheets over the ridge."""
    top = z + rise
    halves = ((ridge - front_, 0.0), (rear - ridge, math.pi))
    for run, turn in halves:
        with s.at(moved(y=ridge)), s.at(moved(x=(x[0] + x[1]) * (turn > 0), turn=turn)):
            slope = roofs.Slope(x, (-run, z), (0.0, top))
            roofs.sheets(s, slope, wide, courses, pitch, 0.024, 3, look=sheets, by_chance=True)
            roofs.timber(s, slope, wood, 4)
            roofs.nails(s, slope, (0.16, slope.long * 0.55), 0.68)
            roofs.fascia(s, (x[0] + 0.03, x[1] - 0.03), -run + 0.10, z - 0.03, 0.2)
    pitches = [rise / run for run, _ in halves]
    roofs.ridge(s, x, ridge, top + 0.035, pitches, 0.28, 2.6)


def roof(s):
    x, z = (-WIDE - 0.9, WIDE + 3.9), TOP + 0.12
    gable_roof(s, x, FRONT, REAR, RIDGE, z, RISE, OLD_SHEETS)
    # The two ends of the loft are shut with plaster, with a hole for the air.
    for e in (-WIDE, WIDE):
        outline = [
            (-DEEP, TOP - 0.02),
            (DEEP, TOP - 0.02),
            (DEEP, z + 0.22),
            (RIDGE, z + RISE - 0.16),
            (-DEEP, z + 0.80),
        ]
        s.loft([[(e + d, y, c) for y, c in outline] for d in (-0.08, 0.08)], OCHRE)
    roofs.gutter(s, x, FRONT - 0.06, z - 0.02, 0.075)
    a = -WIDE - 0.25
    roofs.pipe(
        s,
        [(a, FRONT - 0.05, z - 0.1), (a, FRONT + 0.05, z - 0.4), (a, EDGE - 0.02, TOP - 0.6), (a, EDGE - 0.02, 0.5)],
        0.05,
    )


def build(s):
    with s.at(moved(x=-1.5, y=1.10)):
        s.box((-WIDE - 0.5, WIDE + 3.9), (EDGE - 0.5, DEEP + 0.7), (0.0, BASE), grand.EARTH_FLOOR, 0, 0.03, 2)
        walls(s)
        gallery(s)
        stairs(s)
        roof(s)
        with s.at(moved(y=DEEP, turn=math.pi)):
            for x, z in ((-13.0, 2.4), (6.9, 5.6), (0.3, 1.9)):
                things.fallen_plaster(s, x, z, 0.5, 0.5)
            fittings.drain(s, 14.35, BASE, TOP)


def old_rooms(s):
    """Three old classrooms in a row: hollow blocks for windows, and a gallery on posts of wood."""
    wide, deep, out, base, high = 12.6, 3.6, 1.7, 0.3, 3.0
    edge = -deep - out
    with s.at(moved(y=0.85)):
        s.box((-wide - 0.35, wide + 0.35), (edge - 0.35, deep + 0.4), (0.0, base), looks.FLOOR, 0, 0.03, 2)
        found, back = [], []
        for i in range(3):
            x = -wide + 8.4 * i
            if i == 1:
                inside = classroom(x + 1.1, base, SUMS[1])
                found.append(
                    civic.door(x + 1.1, base, 1.05, 2.15, looks.BLUE_PAINT, looks.OLD_WOOD, 2.0, inside=inside)
                )
            else:
                found.append(civic.door(x + 1.1, base, 1.05, 2.15, looks.BLUE_PAINT, looks.OLD_WOOD))
            found += [civic.pierced(x + 3.3, 1.3, 2.0, 1.25, 5, 3), civic.pierced(x + 6.2, 1.3, 2.6, 1.25, 6, 3)]
            back += [civic.pierced(x + c, 1.35, 1.7, 1.1, 4, 2) for c in (2.0, 4.3, 6.6)]
        ends = [civic.pierced(0, 1.4, 1.8, 1.1, 5, 3)]
        sides = {"front": found, "back": back, "left": ends, "right": ends}
        civic.hull(s, (-wide, wide), (-deep, deep), (base - 0.1, high), OCHRE, sides, BROWN, 1.15)
        for i in range(8):
            x = -wide - 0.1 + 25.4 * i / 7
            s.box((x - 0.17, x + 0.17), (edge - 0.17, edge + 0.17), (base - 0.02, base + 0.30), looks.CEMENT, 0, 0.02)
            s.tube(
                [(x, edge, base + 0.25), (x + 0.015, edge, 1.5), (x, edge, 2.72)], 0.075, looks.OLD_WOOD, 0, 9, 0.065
            )
            s.tube([(x, edge + 0.03, 2.15), (x, edge + 0.55, 2.80)], 0.035, looks.OLD_WOOD, -6, 7)
        s.box((-wide - 0.5, wide + 0.5), (edge - 0.06, edge + 0.06), (2.68, 2.82), looks.OLD_WOOD, 0, 0.01)
        x = (-wide - 0.7, wide + 0.7)
        sheets = [looks.ZINC, looks.RED_SHEET, looks.RED_SHEET]
        gable_roof(s, x, edge - 0.6, deep + 0.65, -0.75, 2.90, 1.60, sheets)
        for e in (-wide, wide):
            outline = [(-deep, high - 0.02), (deep, high - 0.02), (deep, 2.98), (-0.75, 4.34), (-deep, 3.42)]
            s.loft([[(e + d, y, c) for y, c in outline] for d in (-0.08, 0.08)], OCHRE)
        for c in (1.1, 9.5, 17.9):
            fittings.step(s, -wide + c, edge - 0.35, 1.6, base, 1)
        for c in (-5.0, 3.4):
            desk(s, c, -deep - 0.62, base, math.pi)
        with s.at(moved(y=-deep)):
            for i, text in enumerate(("CP", "CE 1", "CM 2")):
                c = -wide + 8.4 * i + 8.05
                s.box((c - 0.2, c + 0.2), (-0.02, 0.0), (1.6, 2.05), looks.WHITE_BOARD, 0, 0.004)
                signs.words(s, text, c, 1.83, 0.15, looks.BLUE, -0.02, 0.003, 0.33)
            things.fallen_plaster(s, -10.2, 2.0, 0.35, 0.7)
            things.fallen_plaster(s, 7.95, 0.95, 0.5, 0.35)
        with s.at(moved(y=deep, turn=math.pi)):
            things.fallen_plaster(s, 1.6, 0.9, 0.7, 0.5)
            things.fallen_plaster(s, -9.4, 2.0, 0.5, 0.7)
