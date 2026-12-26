"""Six rooms to rent in a row, each with its own door, under one long roof. There are two of these houses."""

import math
from types import SimpleNamespace as Kind

from mathutils import Vector

from . import cooking, looks, openings, roofs, signs, things, yard
from .solid import moved

# The walls, the floor and the doors stand where the game expects them.
FRONT, BACK, FLOOR, BASE = -1.23, 2.97, 0.22, 0.85
PORCH, REAR = -2.53, 3.07
EAVES, RIDGE = -2.15, 3.28
STEP, COUNT = 2.70, 6
DOOR = (0.90, 2.03)
WINDOW = (0.84, 1.20, 0.90)
ASIDE = 1.15
ACROSS = Vector((1, 0, 0))

FIRST = Kind(
    wide=(-8.10, 8.10),
    floor=(-8.30, 8.30),
    roof=(-8.45, 8.45),
    low=2.745,
    high=3.655,
    door=-7.35,
    base=looks.OXBLOOD,
    sheets=looks.ZINC,
    doors=(
        looks.BLUE_PAINT,
        looks.GREEN_PAINT,
        looks.YELLOW_PAINT,
        looks.RUST_PAINT,
        looks.SKY_PAINT,
        looks.RED_PAINT,
    ),
    # How far each door stands open, and the cloth in it.
    open=(
        (None, None),
        (1.35, looks.WAX_PRINT),
        (None, None),
        (1.2, looks.PALE_CLOTH),
        (None, None),
        (1.4, looks.RED_CLOTH),
    ),
    tap=(7.40, -2.93),
)
SECOND = Kind(
    wide=(-7.65, 8.55),
    floor=(-7.85, 8.75),
    roof=(-8.00, 8.90),
    low=2.805,
    high=3.275,
    door=-6.90,
    base=looks.BROWN_BASE,
    sheets=[*[looks.ZINC] * 5, looks.RED_SHEET, *[looks.ZINC] * 3, looks.RED_SHEET, looks.ZINC],
    doors=(
        looks.YELLOW_PAINT,
        looks.BLUE_PAINT,
        looks.RED_PAINT,
        looks.GREEN_PAINT,
        looks.SKY_PAINT,
        looks.RUST_PAINT,
    ),
    open=(
        (1.3, looks.YELLOW_CLOTH),
        (None, None),
        (None, None),
        (1.4, looks.PALE_CLOTH),
        (1.1, looks.WAX_PRINT),
        (None, None),
    ),
    tap=(-7.25, -2.93),
)
CLOTHS = (looks.PALE_CLOTH, looks.RED_CLOTH, looks.WAX_PRINT, looks.YELLOW_CLOTH, looks.PALE_CLOTH, looks.GREEN_CLOTH)


class Lean:
    """The top of a side wall, below a roof that falls towards the front. `way` is the side."""

    bends = ()

    def __init__(self, kind, way):
        self.kind, self.way = kind, way

    def __call__(self, x):
        kind = self.kind
        return kind.low + (self.way * x - EAVES) * (kind.high - kind.low) / (RIDGE - EAVES) - 0.10


def middles(kind):
    return [kind.door + STEP * i for i in range(COUNT)]


def floor(s, kind):
    a, b = kind.floor
    # The floor was poured in three parts, with a crack between them.
    for i in range(3):
        x0, x1 = a + (b - a) * i / 3, a + (b - a) * (i + 1) / 3 - (0.008 if i < 2 else 0)
        s.box((x0, x1), (PORCH, REAR), (0.0, FLOOR - 0.002 * (i % 2)), looks.FLOOR, 3 * i - 3, 0.022, 2)


def front(s, kind):
    top = Lean(kind, 1)(FRONT) + 0.05
    w, z, h = WINDOW
    with s.at(moved(y=FRONT)):
        doors = [openings.hole(x, FLOOR, *DOOR) for x in middles(kind)]
        windows = [openings.hole(x + ASIDE, z, w, h) for x in middles(kind)]
        s.wall(kind.wide, (0.10, top), (0, 0.16), looks.CREAM, [*doors, *windows])
        s.wall(
            (kind.wide[0] - 0.02, kind.wide[1] + 0.02),
            (0.12, BASE),
            (-0.025, 0.05),
            kind.base,
            [(a - 0.004, b + 0.004, 0.0, 3.0) for a, b, *_ in doors],
            round_=0.011,
        )
        for i, x in enumerate(middles(kind)):
            inward, cloth = kind.open[i]
            yard.entrance(s, x, FLOOR, *DOOR, kind.doors[i], cloth, inward)
            yard.small_window(s, x + ASIDE, z, w, h, CLOTHS[(i + (kind is SECOND) * 2) % 6])
            signs.words(s, str(i + 1), x - 0.62, 1.86, 0.16, looks.RED if i % 2 else looks.BLUE, -0.003, 0.003)
        for i, x in enumerate(kind.wide[0] + 0.45 + 5.4 * n for n in range(3)):
            things.lamp(s, x + 1.45, 2.40)
            things.fallen_plaster(
                s, x + (0.95, 2.62, 0.10)[i], (1.15, 2.42, 1.35)[i], 0.24, (0.34, 0.16, 0.26)[i], 3 + i
            )
        wiring(s, kind)


def wiring(s, kind):
    """The meter of the landlord, and the cable that goes from room to room."""
    x = kind.door + 2 * STEP + ASIDE + 0.75
    things.meter(s, x, 1.32, 0.16)
    line = [(kind.wide[0] + 0.3, -0.012, 2.56)]
    for i in range(COUNT * 2):
        line.append((kind.wide[0] + 0.3 + (15.6 * (i + 1)) / (COUNT * 2), -0.012, 2.56 + (0.015 if i % 2 else -0.012)))
    s.tube(line, 0.007, looks.RUBBER, 6, 5)


def sides(s, kind):
    for way in (-1, 1):
        end = kind.wide[way > 0]
        with s.at(moved(x=end, turn=way * math.pi / 2)):
            ends = sorted((way * FRONT, way * BACK))
            x = way * 0.87
            s.wall(
                (ends[0] + 0.15, ends[1] - 0.15),
                (0.10, 3.0),
                (0, 0.16),
                looks.CREAM,
                [openings.hole(x, 1.30, 0.90, 0.75)],
                Lean(kind, way),
            )
            s.wall((ends[0] + 0.045, ends[1] - 0.045), (0.12, BASE), (-0.025, 0.05), kind.base, round_=0.011)
            yard.small_window(s, x, 1.30, 0.90, 0.75, looks.PALE_CLOTH if way > 0 else looks.RED_CLOTH)
            openings.hood(s, x, 2.17, 0.90, 0.36)
            things.fallen_plaster(s, way * 2.15, 1.60, 0.36, 0.42, 5 + way)
            things.fallen_plaster(s, way * -0.55, 1.05, 0.26, 0.20, 9 + way)


def back(s, kind):
    top = Lean(kind, 1)(BACK) + 0.03
    with s.at(moved(y=BACK, turn=math.pi)):
        a, b = -kind.wide[1], -kind.wide[0]
        vents = [-x - 0.4 for x in middles(kind)]
        s.wall((a, b), (0.10, top), (0, 0.16), looks.CREAM, [openings.hole(x, 2.30, 0.45, 0.22) for x in vents])
        s.wall((a - 0.02, b + 0.02), (0.12, BASE), (-0.025, 0.05), kind.base, round_=0.011)
        for x in vents:
            openings.vent(s, x, 2.30, 0.45, 0.22, 3)
        for x, z, w, h, seed in (
            (a + 1.3, 1.2, 0.5, 0.44, 3),
            (a + 6.4, 1.7, 0.36, 0.5, 6),
            (b - 3.1, 1.1, 0.6, 0.36, 8),
        ):
            things.fallen_plaster(s, x, z, w, h, seed)
        for x in (a + 4.0, b - 5.6):
            s.tube([(x, -0.05, 0.02), (x, -0.05, 1.25), (x, 0.03, 1.30)], 0.04, looks.WHITE, -12, 9)


def roof(s, kind):
    slope = roofs.Slope(kind.roof, (EAVES, kind.low), (RIDGE, kind.high))
    roofs.sheets(s, slope, steps=4, look=kind.sheets, in_turn=True)
    roofs.timber(s, slope, every=1.35, purlins=4)
    roofs.nails(s, slope, (0.14, slope.long * 0.5, slope.long - 0.16), 0.56)
    x0, x1 = kind.roof
    roofs.fascia(s, (x0 + 0.03, x1 - 0.03), EAVES + 0.025, kind.low - 0.035, 0.12)
    for x in (x0 + 0.035, x1 - 0.035):
        roofs.beam(s, slope.at(x, 0.05, -0.02), slope.at(x, slope.long, -0.02), ACROSS, slope.up, 0.012, 0.13)
    with s.at(moved(y=FRONT)):
        for i in range(7):
            x = kind.wide[0] + 0.12 + (kind.wide[1] - kind.wide[0] - 0.24) * i / 6
            yard.bracket(s, x, 0.72, 2.12, kind.low + 0.02)
    for share, along, what in (
        (0.07, 1.4, "stone"),
        (0.24, 3.9, "tyre"),
        (0.41, 0.8, "stone"),
        (0.63, 2.9, "stone"),
        (0.82, 1.6, "tyre"),
        (0.93, 4.3, "stone"),
    ):
        roofs.weight(s, slope, x0 + (x1 - x0) * share, along, what)


def shared(s, kind):
    floor(s, kind)
    front(s, kind)
    sides(s, kind)
    back(s, kind)
    roof(s, kind)
    yard.tap(s, *kind.tap)


def build(s):
    shared(s, FIRST)
    cloths = [
        (0.03, 0.56, 0.58, looks.WAX_PRINT),
        (0.23, 0.50, 0.70, looks.PALE_CLOTH),
        (0.42, 0.50, 0.58, looks.RED_CLOTH),
        (0.61, 0.52, 0.80, looks.YELLOW_CLOTH),
        (0.81, 0.46, 0.82, looks.GREEN_CLOTH),
    ]
    yard.line(s, (3.00, -3.225), (6.20, -3.225), cloths)
    y = FRONT - 0.32
    cooking.stove(s, -3.05, y, FLOOR)
    cooking.pot(s, -3.05, y, FLOOR + 0.285, 0.17, 0.20)
    yard.stool(s, -3.62, y - 0.10, FLOOR, 0.5)
    things.bowl(s, -2.62, y - 0.02, FLOOR, 0.19, looks.WHITE)
    yard.can(s, -5.72, y + 0.05, FLOOR, looks.YELLOW, 0.15)
    yard.can(s, -5.36, y + 0.03, FLOOR, looks.WHITE, -0.3)
    things.sandals(s, -4.42, y - 0.05, FLOOR, 0.3, looks.BLUE)
    things.sandals(s, 0.98, y - 0.02, FLOOR, -0.3, looks.RED)
    things.broom(s, 2.60, y + 0.14, FLOOR, 0.10)
    things.bench(s, 1.95, y + 0.02, FLOOR, 1.05)
    things.bucket(s, 4.35, y + 0.05, FLOOR, looks.GREEN)
    things.plant(s, -7.98, y + 0.06, FLOOR, 0.8)
    things.plant(s, 7.60, y + 0.05, FLOOR, 0.9)


def second(s):
    shared(s, SECOND)
    cloths = [
        (0.04, 0.60, 0.62, looks.WAX_PRINT),
        (0.27, 0.48, 0.74, looks.RED_CLOTH),
        (0.45, 0.56, 0.80, looks.PALE_CLOTH),
        (0.65, 0.46, 0.64, looks.GREEN_CLOTH),
        (0.82, 0.48, 0.78, looks.YELLOW_CLOTH),
    ]
    yard.line(s, (-8.85, -1.33), (-8.85, 1.87), cloths)
    y = FRONT - 0.32
    cooking.stove(s, 2.45, y, FLOOR)
    cooking.pot(s, 2.45, y, FLOOR + 0.285, 0.18, 0.21, cooking.SOOT)
    yard.stool(s, 3.02, y - 0.05, FLOOR, -0.4)
    cooking.plates(s, 2.02, y + 0.05, FLOOR, 6)
    things.barrel(s, 8.10, y + 0.02, looks.BLUE)
    yard.can(s, 5.05, y + 0.06, FLOOR, looks.YELLOW, 0.2)
    yard.can(s, -3.15, y + 0.06, FLOOR, looks.YELLOW, -0.1)
    yard.can(s, -2.80, y + 0.02, FLOOR, looks.BLUE, 0.4, 0.8)
    things.sandals(s, 1.42, y + 0.02, FLOOR, 0.2, looks.GREEN)
    things.sandals(s, -6.65, y, FLOOR, -0.2, looks.YELLOW)
    things.bench(s, -5.72, y + 0.03, FLOOR, 1.1)
    things.broom(s, -0.05, y + 0.14, FLOOR, 0.10)
    things.bowl(s, 5.55, y, FLOOR, 0.20, looks.RED)
    things.plant(s, -0.55, y + 0.05, FLOOR, 0.85)
