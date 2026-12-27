"""Two places to eat and drink by the water: the container of the dockers and the terrace on the beach."""

import math

from . import bar, looks, roofs, signs, terrace, things
from .port_parts import BOXES, FLOOR_WOOD, HIGH, WIDE, beam, frame, waves
from .solid import mixed, moved

GOLD = BOXES["gold"]
LONG = 6.06
BOARDS = tuple(
    (mixed(**shares), "wood")
    for shares in (
        {"ripe_plantain": 0.70, "laterite_dust": 0.30},
        {"foliage": 0.66, "wall_cream": 0.16, "charcoal": 0.18},
        {"bike_red": 0.62, "laterite_wet": 0.28, "wall_cream": 0.10},
        {"wall_cream": 0.80, "laterite_dust": 0.20},
    )
)


def tall_stool(s, x, y, high, look, r=0.17):
    with s.at(moved(x, y)):
        for i in range(4):
            q = math.pi * (0.25 + 0.5 * i)
            a, b = (
                (r * math.cos(q), r * math.sin(q), 0.003),
                (r * 0.7 * math.cos(q), r * 0.7 * math.sin(q), high - 0.03),
            )
            s.tube([a, b], 0.016, looks.IRON, 0, 6)
        turns = [2 * math.pi * i / 12 for i in range(13)]
        z = high * 0.4
        s.tube([(r * 0.88 * math.cos(q), r * 0.88 * math.sin(q), z) for q in turns], 0.010, looks.IRON, 0, 5)
        s.turned([(r * 0.95, high - 0.04), (r + 0.01, high - 0.02), (r, high), (0.02, high + 0.004)], look, 0, 18)


def bottles(s, xs, y, z):
    for i, x in enumerate(xs):
        terrace.beer(s, x + s.random.uniform(-0.02, 0.02), y, z, (looks.BEER, looks.BEER_GREEN, looks.BEER)[i % 3])


def on_floor(s, x, y, turn=0.0):
    """A place for the things of the bar in the town, which stand on a floor of their own."""
    return s.at(moved(x, y, -bar.FLOOR, turn=turn))


def kitchen(s):
    """The yellow container, open to the front, with its counter, its shelves and its fridge."""
    frame(s, LONG, GOLD)
    z = (0.13, HIGH - 0.09)
    with s.at(moved(LONG, WIDE - 0.03, turn=math.pi)):
        waves(s, (0.13, LONG - 0.13), z, GOLD)
    for place in (moved(0.03, WIDE, turn=-math.pi / 2), moved(LONG - 0.03, 0, turn=math.pi / 2)):
        with s.at(place):
            waves(s, (0.13, WIDE - 0.13), z, GOLD)
    with s.at(moved(y=0.03)):
        waves(s, (0.13, 1.0), z, GOLD)
        waves(s, (4.55, LONG - 0.13), z, GOLD)
        waves(s, (1.0, 3.45), (0.13, 1.02), GOLD)
    s.box((0.05, LONG - 0.05), (0.05, WIDE - 0.05), (HIGH - 0.06, HIGH - 0.02), GOLD, 5, 0)
    for i in range(8):
        y = 0.08 + 0.285 * i
        s.box((0.08, LONG - 0.08), (y, y + 0.277), (0.10, 0.17), FLOOR_WOOD, s.random.uniform(-9, 7), 0.004)
    inside = (mixed(sky_day=0.46, wall_cream=0.30, charcoal=0.24), "wood")
    s.box((0.10, LONG - 0.10), (WIDE - 0.13, WIDE - 0.09), (0.17, HIGH - 0.09), inside, 0, 0)
    for a in ((0.09, 0.12), (LONG - 0.12, LONG - 0.09)):
        s.box(a, (0.10, WIDE - 0.13), (0.17, HIGH - 0.09), inside, 0, 0)
    for x in (1.0, 3.485, 4.515):
        s.box((x - 0.035, x + 0.035), (0.0, 0.12), (0.15, HIGH - 0.10), looks.RED_PAINT, 0, 0.008)
    for i in range(2):
        s.box((0.93, 3.52), (-0.28 + 0.25 * i, -0.035 + 0.25 * i), (1.03, 1.08), looks.WOOD, 3 * i, 0.008)
    for x in (1.2, 2.2, 3.2):
        beam(s, (x, 0.02, 0.75), (x, -0.24, 1.02), 0.04, 0.05, looks.OLD_WOOD, soft=0.006)
    for z in (1.25, 1.68, 2.08):
        s.box((1.05, 3.4), (WIDE - 0.36, WIDE - 0.13), (z, z + 0.03), looks.WOOD, 0, 0.005)
        bottles(s, [1.18 + 0.205 * i for i in range(11)], WIDE - 0.25, z + 0.03)
    with on_floor(s, 4.0, WIDE - 0.50), s.at(moved(z=0.17)):
        bar.fridge(s, 0, 0, 0.72, 0.60, 1.80, 1)
    bottles(s, (1.3, 1.42, 2.95), -0.05, 1.08)
    things.bowl(s, 2.2, -0.05, 1.08, 0.16, looks.TIN)
    things.bulb(s, 2.3, 1.1, 2.12)


def shade(s):
    """The roof of old sheets over the tables, on posts of iron, with the painted name."""
    slope = roofs.Slope((0.02, 6.04), (-2.95, 2.44), (0.35, 2.87))
    sheets = [looks.ZINC, looks.RED_SHEET, looks.ZINC, looks.ZINC, looks.RED_SHEET, looks.ZINC, looks.ZINC]
    roofs.sheets(s, slope, 0.86, 1, 0.144, 0.018, 5, look=sheets)
    roofs.nails(s, slope, (0.14, 1.6, slope.long - 0.2), 0.43)
    roofs.timber(s, slope, 1.4, 3)
    for x in (0.15, 3.05, 5.95):
        s.tube([(x, -2.75, 0), (x, -2.75, 2.34)], 0.042, looks.RED_PAINT, 0, 12)
        s.box((x - 0.11, x + 0.11), (-2.86, -2.64), (0.0, 0.015), looks.IRON, 0, 0)
    s.box((0.0, LONG), (-2.785, -2.715), (2.30, 2.37), looks.OLD_WOOD, 0, 0.008)
    with s.at(moved(y=-3.0)):
        for x in (1.6, 4.5):
            s.box((x - 0.025, x + 0.025), (0.0, 0.05), (2.3, 3.03), looks.OLD_WOOD, 0, 0.005)
        signs.sign(
            s, 3.05, 2.41, 4.0, 0.66, looks.WHITE_BOARD, "CHEZ DOCKER", looks.RED, looks.BLUE_PAINT, looks.YELLOW
        )


def small_table(s, x, y, look, turn=0.0):
    """A table of boards that somebody painted, with bottles and glasses."""
    with s.at(moved(x, y, turn=turn)):
        for i in range(5):
            b = -0.38 + 0.153 * i
            s.box((-0.55, 0.55), (b, b + 0.147), (0.705, 0.74), look, s.random.uniform(-7, 5), 0.005)
        for a in (-0.46, 0.46):
            for b in (-0.29, 0.29):
                s.box((a - 0.03, a + 0.03), (b - 0.03, b + 0.03), (0.0, 0.705), look, -6, 0.005)
            s.box((a - 0.02, a + 0.02), (-0.27, 0.27), (0.60, 0.68), look, -8, 0.004)
        bottles(s, (-0.22, 0.15), 0.08, 0.74)
        for a, b in ((-0.1, -0.12), (0.3, -0.04)):
            bar.glass(s, a, b, 0.74)


def docker_bar(s):
    with s.at(moved(-2.51, 0.32)):
        kitchen(s)
        shade(s)
        reds = (looks.WHITE, looks.RED, looks.BLUE)
        for n, (x, y, look) in enumerate(((1.2, -1.75, BOARDS[2]), (4.4, -1.65, BOARDS[1]))):
            small_table(s, x, y, look, 0.04 - 0.09 * n)
            for i, (a, b) in enumerate(((-0.35, -0.70), (0.40, -0.72), (-0.40, 0.70), (0.35, 0.72))):
                tall_stool(s, x + a, y + b, 0.44, reds[(i + n) % 3])
        for x in (1.4, 2.2, 3.0):
            tall_stool(s, x, -0.60, 0.68, looks.WOOD, 0.16)
        for i, (x, z) in enumerate(((-0.42, 0), (-0.42, 0.262), (-0.42, 0.524), (-0.84, 0), (-0.84, 0.262))):
            top = i in (2, 4)
            things.crate(s, x, 0.56, z, (looks.RED, looks.YELLOW, looks.GREEN)[i % 3], top, 0.40, 0.32)
        for i in range(2):
            things.crate(s, 5.55, -0.35, 0.262 * i, (looks.GREEN, looks.RED)[i], False, 0.42, 0.34)
        speaker(s, 5.55, -0.35, 0.525, 0.62)


def speaker(s, x, y, z, high, wide=0.44, deep=0.34):
    """A loudspeaker with two cones."""
    with s.at(moved(x, y, z)):
        s.box((-wide / 2, wide / 2), (-deep / 2, deep / 2), (0.0, high), looks.RUBBER, 8, 0.015)
        for up, r in ((0.36, wide * 0.36), (0.80, wide * 0.17)):
            with s.at(moved(0, -deep / 2, high * up, tilt=math.pi / 2)):
                s.turned(
                    [(r * 1.1, 0.0), (r * 1.1, 0.012), (r * 0.95, 0.014), (r * 0.4, 0.002), (r * 0.36, 0.010)],
                    looks.TIN,
                    -26,
                    18,
                )


POSTS = (-4.6, -1.55, 1.55, 4.6)
RIDGE = (0.6, 3.55)


def under(y):
    """The height of the wood under the sheets of the terrace."""
    low, out = (2.45, -3.1) if y < RIDGE[0] else (2.75, 3.0)
    return low + (RIDGE[1] - low) * (y - out) / (RIDGE[0] - out) - 0.10


def wide_roof(s):
    sheets = [looks.ZINC, looks.RED_SHEET, looks.ZINC, looks.RED_SHEET]
    for run, z, turn in ((RIDGE[0] + 3.1, 2.45, 0.0), (3.0 - RIDGE[0], 2.75, math.pi)):
        with s.at(moved(y=RIDGE[0], turn=turn)):
            slope = roofs.Slope((-5.0, 5.0), (-run, z), (0.0, RIDGE[1]))
            roofs.sheets(s, slope, 1.0, 2 if run > 3 else 1, 0.166, 0.018, 4, look=sheets, by_chance=True)
            roofs.nails(s, slope, (0.14, slope.long * 0.55), 0.5)
            roofs.timber(s, slope, 1.4, 3)
    pitches = [(RIDGE[1] - 2.45) / 3.7, (RIDGE[1] - 2.75) / 2.4]
    roofs.ridge(s, (-5.03, 5.03), RIDGE[0], RIDGE[1] + 0.03, pitches, 0.24, 2.0)
    for x in POSTS:
        for y in (-2.75, 2.55):
            top = under(y) - 0.12
            e = s.random.uniform(-0.03, 0.03)
            s.tube(
                [(x, y, 0.003), (x + e, y, top * 0.5), (x, y, top)],
                0.065,
                BOARDS[0] if y < 0 else looks.OLD_WOOD,
                0,
                10,
                0.055,
            )
    for y in (-2.75, 2.55):
        s.tube([(x, y, under(y) - 0.13) for x in (-4.95, -1.55, 1.55, 4.95)], 0.05, looks.OLD_WOOD, 0, 9)


def back_wall(s):
    """The painted boards behind the counter, with shelves of bottles."""
    x, row = -4.75, 0
    while x < 4.70:
        wide = min(4.75 - x, s.random.uniform(0.20, 0.30))
        look = BOARDS[0] if s.random.random() < 0.72 else BOARDS[3]
        s.box(
            (x, x + wide - 0.008),
            (2.66 + 0.012 * (row % 2), 2.69 + 0.012 * (row % 2)),
            (0.03, 2.35 + s.random.uniform(-0.03, 0.02)),
            look,
            s.random.uniform(-9, 6),
            0.004,
        )
        x, row = x + wide, row + 1
    for z in (0.45, 1.9):
        s.box((-4.7, 4.7), (2.61, 2.66), (z, z + 0.08), looks.OLD_WOOD, 0, 0.005)
    for z in (1.15, 1.58, 2.01):
        s.box((-3.0, 2.0), (2.40, 2.63), (z, z + 0.03), looks.WOOD, 0, 0.005)
        for x in (-2.7, -0.5, 1.7):
            beam(s, (x, 2.63, z - 0.18), (x, 2.44, z), 0.03, 0.03, looks.OLD_WOOD, soft=0.004)
        bottles(s, [-2.85 + 0.58 * i for i in range(9)], 2.51, z + 0.03)


def beach_counter(s):
    count, a, b = 22, -3.2, 2.2
    for i in range(count):
        x = a + (b - a) * i / count
        s.box(
            (x + 0.004, x + (b - a) / count - 0.004),
            (1.035, 1.065),
            (0.02, 1.02),
            BOARDS[i % 4],
            s.random.uniform(-8, 5),
            0.004,
        )
    for x in (a, b - 0.03):
        s.box((x, x + 0.03), (1.065, 1.60), (0.02, 1.02), BOARDS[1], 0, 0.005)
    for i in range(3):
        s.box((a - 0.12, b + 0.12), (0.91 + 0.24 * i, 1.144 + 0.24 * i), (1.02, 1.065), looks.WOOD, 4 - 4 * i, 0.007)
    bottles(s, (-1.9, -1.75, 0.5), 1.15, 1.065)
    things.bowl(s, -0.6, 1.25, 1.065, 0.18, looks.TIN)
    things.bucket(s, 1.6, 1.25, 1.065, looks.BLUE)
    for x in (-2.4, -1.5, -0.6, 0.3, 1.2):
        tall_stool(s, x, 0.55, 0.70, looks.WOOD)


def beach_table(s, x, y, colour, turn, chairs):
    with s.at(moved(x, y, turn=turn)):
        terrace.table(s)
        bottles(s, (-0.2, 0.02, 0.21)[: 2 + len(chairs) % 2], 0.1, 0.72)
        bar.glass(s, 0.12, -0.16, 0.72)
        for q in chairs:
            with s.at(moved(turn=q)), s.at(moved(y=0.80, turn=s.random.uniform(-0.15, 0.15))):
                terrace.chair(s, colour)


def beach_terrace(s):
    with s.at(moved(y=2.43)):
        wide_roof(s)
        back_wall(s)
        beach_counter(s)
        with on_floor(s, 3.05, 2.05):
            bar.fridge(s, 0, 0, 0.78, 0.62, 1.75, 1)
        speaker(s, -4.2, 1.75, 0.0, 0.76, 0.62, 0.5)
        speaker(s, -4.2, 1.75, 0.76, 0.70, 0.54, 0.44)
        with s.at(moved(y=-3.24)):
            for x in (-1.2, 1.2):
                s.box((x - 0.03, x + 0.03), (0.0, 0.05), (2.36, 3.05), looks.OLD_WOOD, 0, 0.005)
            signs.sign(
                s, 0, 2.60, 3.2, 0.50, looks.WHITE_BOARD, "POISSON BRAISÉ", looks.BLUE, looks.RED_PAINT, looks.YELLOW
            )
        for x in (-2.6, 2.6):
            things.bulb(s, x, -1.0, 2.55)
        half = math.pi / 2
        for x, y, colour, turn, chairs in (
            (-3.0, -1.3, "red", 0.07, (0, 2 * half)),
            (0.1, -1.4, "white", -0.05, (half, 2 * half, 3 * half)),
            (3.2, -1.2, "red", 0.14, (half, 2 * half)),
            (-3.6, -5.3, "white", 0.2, (half, 3 * half)),
            (2.6, -5.6, "red", -0.14, (0, half, 3.4)),
        ):
            beach_table(s, x, y, colour, turn, chairs)
        for x, y, colour in ((-3.6, -6.45, "red"), (2.6, -6.55, "green")):
            with s.at(moved(x, y)):
                terrace.parasol(s, colour)
