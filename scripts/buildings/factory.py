"""The old factory of bricks: four roofs like the teeth of a saw, with glass on their steep side, and a tall chimney."""

import math

from . import civic, fittings, looks, roofs, signs, things, works
from .solid import moved

X, Y, HIGH, RISE = (-11, 8), (-6.2, 7.0), 5.6, 2.5
TEETH, WIDE = 4, 4.75
CHIMNEY = (9.9, 2.9)


def walls(s):
    middle = [X[0] + WIDE * (i + 0.5) for i in range(TEETH)]
    panes = [
        works.glazing(x + e, 2.4, 1.5, 2.1, 3, 5, works.GREEN) for x in (middle[0], middle[2]) for e in (-1.05, 1.05)
    ]
    front = [
        *panes,
        works.shut_gate(middle[1], 0.14, 3.4, 3.6),
        civic.door(middle[3] - 1.0, 0.14, 1.1, 2.2, works.GREEN, works.GREEN),
        works.glazing(middle[3] + 0.9, 2.4, 1.2, 1.4, 3, 3, works.GREEN),
    ]
    found = {
        "front": front,
        "back": [works.glazing(-x, 2.4, 1.8, 1.6, 4, 4, works.GREEN) for x in middle],
        "left": [works.glazing(e, 2.4, 1.8, 1.6, 4, 4, works.GREEN) for e in (-4.4, -0.4, 3.6)],
        "right": [works.glazing(e, 2.4, 1.8, 1.6, 4, 4, works.GREEN) for e in (-4.0,)],
    }
    civic.hull(s, X, Y, (0.1, HIGH), looks.BRICK, found, looks.CEMENT, 0.85)
    fittings.band(s, X, Y, (HIGH - 0.26, HIGH), looks.CEMENT, 0.07)
    for way, y in ((-1, Y[0]), (1, Y[1])):
        for i in range(TEETH + 1):
            x = X[0] + WIDE * i
            a, b = max(x - 0.2, X[0] - 0.03), min(x + 0.2, X[1] + 0.03)
            s.box((a, b), sorted((y, y + way * 0.13)), (0.1, HIGH - 0.27), looks.BRICK, 0, 0.012)
            s.box((a - 0.03, b + 0.03), sorted((y, y + way * 0.18)), (0.1, 0.9), looks.CEMENT, 0, 0.015)
    with s.at(moved(y=Y[0])):
        for one in panes:
            a, b, _, top = one.hole()
            heads(s, (a + b) / 2, top, b - a)
        heads(s, middle[1], 3.74, 3.4)


def heads(s, x, z, w):
    """The bricks that stand upright over a window and carry the wall."""
    count = round((w + 0.3) / 0.115)
    for i in range(count):
        e = x - (w + 0.3) / 2 + (w + 0.3) * (i + 0.5) / count
        s.box(
            (e - 0.05, e + 0.05),
            (-0.03, 0.02),
            (z + 0.03, z + 0.26),
            looks.FIRED_BRICK,
            s.random.uniform(-16, 12),
            0.006,
        )


def teeth(s):
    """Each tooth: glass that looks to the left, and a roof of sheets that falls to the right."""
    for i in range(TEETH):
        a, b = X[0] + WIDE * i, X[0] + WIDE * (i + 1)
        for y in (Y[0] + 0.02, Y[1] - 0.24):
            s.plate(
                [(a + 0.02, HIGH - 0.02), (b - 0.02, HIGH - 0.02), (a + 0.02, HIGH + RISE)],
                (y, y + 0.22),
                looks.BRICK,
                -3,
            )
        s.box((a + 0.10, a + 0.14), (Y[0] + 0.2, Y[1] - 0.2), (HIGH, HIGH + RISE - 0.05), looks.DARK, 0, 0)
        steep(s, a)
        turn = moved(turn=math.pi / 2)
        with s.at(turn):
            # Seen from here, the roof falls towards -y and its sheets lie side by side along x.
            slope = roofs.Slope((Y[0] - 0.12, Y[1] + 0.12), (-b + 0.05, HIGH + 0.08), (-a + 0.14, HIGH + RISE + 0.08))
            roofs.sheets(s, slope, 1.08, 2, 0.27, 0.022, 3, look=works.SHEETS, by_chance=True)
        s.tube(
            [
                (b - 0.02 if i < 3 else b + 0.12, Y[0] - 0.1, HIGH + 0.05),
                (b - 0.02 if i < 3 else b + 0.12, Y[1] + 0.1, HIGH + 0.05),
            ],
            0.085,
            looks.ZINC,
            0,
            8,
        )
        s.box(
            (a - 0.08, a + 0.24),
            (Y[0] - 0.12, Y[1] + 0.12),
            (HIGH + RISE + 0.08, HIGH + RISE + 0.12),
            looks.ZINC,
            0,
            0.004,
        )
        for y, way in ((Y[0], -1), (Y[1], 1)):
            x = b - 0.02 if i < 3 else b - 0.3
            roofs.pipe(
                s,
                [
                    (x, y + way * 0.08, HIGH - 0.02),
                    (x, y + way * 0.23, HIGH - 0.2),
                    (x, y + way * 0.23, 0.3),
                    (x, y + way * 0.35, 0.18),
                ],
                0.05,
            )


def steep(s, x):
    """The glass of one tooth: small panes, some of them broken or replaced by tin."""
    low, high, ends = HIGH + 0.18, HIGH + RISE - 0.06, (Y[0] + 0.25, Y[1] - 0.25)
    cols, rows = 18, 3
    s.box((x - 0.10, x + 0.10), ends, (HIGH, low), looks.CEMENT, 0, 0.012)
    for j in range(rows + 1):
        z = low + (high - low) * j / rows
        s.box((x - 0.03, x + 0.05), ends, (z - 0.03, z + 0.03), works.WHITE, 0, 0)
    for i in range(cols + 1):
        y = ends[0] + (ends[1] - ends[0]) * i / cols
        thick = 0.045 if i % 6 == 0 else 0.018
        s.box((x - 0.045, x + 0.05), (y - thick, y + thick), (low, high), works.WHITE, -3, 0)
        if i == cols:
            break
        for j in range(rows):
            luck = s.random.random()
            if luck < 0.06:
                continue
            c, up, across = low + (high - low) * j / rows, (high - low) / rows, (ends[1] - ends[0]) / cols
            look = looks.TIN if luck < 0.12 else looks.GLASS
            s.box(
                (x, x + 0.008),
                (y + 0.01, y + across - 0.01),
                (c + 0.02, c + up - 0.02),
                look,
                s.random.uniform(-14, 12),
                0,
            )


def chimney(s):
    x, y = CHIMNEY
    s.box((x - 1.3, x + 1.3), (y - 1.3, y + 1.3), (0.1, 1.42), looks.BRICK, 0, 0.02)
    s.box((x - 1.36, x + 1.36), (y - 1.36, y + 1.36), (1.40, 1.55), looks.CEMENT, 0, 0.025, 2)
    s.box((x - 1.36, x + 1.36), (y - 1.36, y + 1.36), (0.1, 0.35), looks.CEMENT, 0, 0.02)

    def r(z):
        return 1.06 - 0.36 * (z - 1.5) / 15.9

    with s.at(moved(x, y)):
        line = [(r(z), z) for z in (1.5, 4.7, 7.9, 11.1, 14.3, 17.3)]
        s.turned(
            [
                *line,
                (r(17.3) + 0.09, 17.36),
                (r(17.3) + 0.09, 17.56),
                (0.90, 17.62),
                (0.95, 17.86),
                (0.95, 18.05),
                (0.88, 18.22),
                (0.84, 18.48),
                (0.60, 18.5),
                (0.58, 17.9),
                (0.02, 17.9),
            ],
            looks.BRICK,
            0,
            28,
        )
        for i in range(9):
            z = 2.6 + 1.75 * i
            s.turned(
                [(r(z) - 0.02, z), (r(z) + 0.022, z + 0.005), (r(z) + 0.022, z + 0.095), (r(z) - 0.02, z + 0.10)],
                looks.IRON,
                0,
                28,
            )
            q = 0.9 + 0.4 * (i % 2)
            c = (math.cos(q) * (r(z) + 0.05), math.sin(q) * (r(z) + 0.05))
            s.box((c[0] - 0.05, c[0] + 0.05), (c[1] - 0.05, c[1] + 0.05), (z + 0.01, z + 0.09), looks.IRON, 6, 0.008)
        s.turned([(0.845, 18.40), (0.875, 18.41), (0.875, 18.49), (0.80, 18.50)], looks.DARK, 0, 28)
        works.ladder(s, 0, -1.33, (1.55, 16.6), True, looks.IRON)
        for z in (2.2, 5.2, 8.2, 11.2, 14.2, 16.4):
            for e in (-0.23, 0.23):
                s.tube([(e, -1.33, z), (e, -r(z) + 0.05, z)], 0.018, looks.IRON, 0, 5)
        s.tube([(-0.5, -0.80, 18.0), (-0.5, -0.80, 18.49)], 0.012, looks.IRON, 0, 5)
    # The wide pipe that brings the smoke from the hall.
    works.pipe(s, [(X[1] - 0.1, y, 3.5), (x - 0.7, y, 3.5)], 0.42, works.OXIDE, sides=18, flanges=(0.45,))


def small_things(s):
    middle = X[0] + WIDE * 1.5
    with s.at(moved(y=Y[0])):
        signs.sign(s, middle, 4.32, 4.0, 0.72, looks.WHITE_BOARD, "SAVONNERIE", works.GREEN, works.GREEN)
        things.lamp(s, middle - 2.05, 3.3)
        things.lamp(s, 5.95 - 0.95, 2.5)
        things.meter(s, 4.0, 0.9)
        fittings.papers(s, 6.75, 1.5, 2)
    for a, b, look in (
        (9.0, -3.2, works.BRIGHT_BLUE),
        (9.72, -3.3, works.OXIDE),
        (9.35, -2.5, works.BRIGHT_BLUE),
        (10.5, -2.9, works.YELLOW),
    ):
        works.drum(s, a, b, look=look)
    # A cart with sacks, and boards that lean against the wall.
    for i in range(4):
        with s.at(moved(8.35 + 0.30 * i, -5.5 + 0.12 * i, 0.12, turn=1.2, tilt=-0.0)):
            s.box((-0.6, 0.6), (-0.012, 0.012), (0.0, 0.2 + 0.02 * i), looks.OLD_WOOD, -6 * i, 0.003)
    for x in (middle - 2.2, middle + 2.2):
        works.bollard(s, x, Y[0] - 1.0)


def build(s):
    works.slab(s, (-11.6, 11.6), (-7.6, 7.58), high=0.12)
    walls(s)
    teeth(s)
    chimney(s)
    small_things(s)
