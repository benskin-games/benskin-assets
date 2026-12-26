"""Old trading houses of green boards, two floors high, with a balcony of sawn wood along the street."""

import math

from mathutils import Vector

from . import courses, furniture, looks, openings, roofs, things
from .solid import moved

FLOOR, UPPER, HEAD = 0.22, 3.29, 6.05
DOOR, WINDOW = (0.98, 2.27), (0.90, 1.52)
ACROSS = Vector((1, 0, 0))
# How wide a sawn board of the rail is, from its foot to its head.
FRET = ((0, 0.050), (0.12, 0.022), (0.25, 0.060), (0.37, 0.022), (0.5, 0.068))


class House:
    """The measures of one house. Its walls, its posts and its roofs stand where the game expects them."""

    def __init__(self, x, front, back, ground, deck, posts, doors, roof, wood, leaves):
        self.x, self.front, self.back, self.ground, self.deck = x, front, back, ground, deck
        self.posts, self.doors, self.wood, self.leaves = posts, doors, wood, leaves
        self.across, self.eaves, self.ridge, self.porch = roof


def boarded(s, across, holes, top=None):
    """Boards on a frame, up to the roof."""
    s.wall(across, (FLOOR - 0.02, HEAD), (0.004, 0.09), looks.OLD_WOOD, holes, top, round_=0.004)
    courses.boards(s, across, (FLOOR + 0.02, HEAD), looks.GREEN_BOARD, holes, top, 0.22)


def corner(s, x):
    s.box((x - 0.085, x + 0.085), (-0.07, 0.05), (FLOOR, HEAD + 0.05), looks.WHITE_PAINT, 0, 0.006)


def shutters(s, x, z, w, h, look, open_, tall=False):
    """Two leaves with slats, under a row of small panes. A tall one is a door, so its foot is solid."""
    rim = 0.075
    openings.frame(s, x, z, w, h, looks.WHITE_PAINT, rim, 0.055, 0.09, foot=not tall)
    for e in (x - w / 2 + 0.005, x + w / 2 - 0.005):
        s.box((e - 0.055, e + 0.055), (-0.062, -0.030), (z - 0.03, z + h + 0.03), looks.WHITE_PAINT, 2, 0.004)
    s.box((x - w / 2 - 0.10, x + w / 2 + 0.10), (-0.085, 0.0), (z + h, z + h + 0.10), looks.WHITE_PAINT, -3, 0.006)
    if not tall:
        s.box((x - w / 2 - 0.10, x + w / 2 + 0.10), (-0.10, 0.0), (z - 0.055, z - 0.005), looks.WHITE_PAINT, 3, 0.006)
    head, half = z + h - 0.36, w / 2 - rim
    s.box((x - half, x + half), (-0.045, 0.05), (head, head + 0.05), looks.WHITE_PAINT, -2, 0.004)
    s.box((x - half, x + half), (0.018, 0.026), (head + 0.05, z + h - rim), looks.GLASS, 0, 0)
    for i in range(1, 3):
        e = x - half + 2 * half * i / 3
        s.box((e - 0.011, e + 0.011), (0.004, 0.034), (head + 0.05, z + h - rim), looks.WHITE_PAINT, 0, 0)
    low = z + (0.012 if tall else rim)
    high = head - low - 0.006
    for way, angle in zip((-1, 1), open_):
        with s.at(moved(x + way * (half - 0.004), -0.040, low, turn=way * angle)):
            slatted(s, -way * (half - 0.008), high, look, high * 0.38 if tall else 0.0)
    if any(open_):
        openings.room(s, x, z, w, h, 1.1 if tall else 0.35, looks.INSIDE, 0.09, floor=looks.OLD_WOOD)
        if tall:
            openings.curtain(s, x, z + 0.04, w - 0.2, h - 0.45, looks.PALE_CLOTH, 0.14, 5, 0.6)
    else:
        s.box((x - half, x + half), (0.05, 0.08), (z, z + h), looks.DARK, 0, 0)


def slatted(s, w, h, look, foot):
    """A leaf with slats above a solid foot. It hangs at x = 0 and reaches to w."""
    rim, deep = 0.055, 0.017
    a, b = sorted((0, w))
    for x in ((a, a + rim), (b - rim, b)):
        s.box(x, (-deep, deep), (0, h), look, s.random.uniform(-4, 4), 0)
    for z in {0.0, foot, h - rim}:
        s.box((a + rim, b - rim), (-deep * 0.9, deep * 0.9), (z, z + rim), look, 1, 0)
    if foot:
        s.box((a + rim, b - rim), (-0.006, 0.006), (rim, foot), look, -4, 0)
        s.box((a + rim + 0.03, b - rim - 0.03), (-0.013, 0.0), (rim + 0.05, foot - 0.05), look, 4, 0.005)
    low, high = foot + rim, h - rim
    count = round((high - low) / 0.088)
    step = (high - low) / count
    for i in range(count):
        with s.at(moved(z=low + step * (i + 0.5), tilt=0.62)):
            s.box((a + rim, b - rim), (-0.004, 0.004), (-step * 0.66, step * 0.66), look, s.random.uniform(-9, 5), 0)
    for z in (h * 0.14, h * 0.84):
        ends = sorted((0, w * 0.35))
        s.box(ends, (-deep - 0.006, -deep + 0.001), (z - 0.014, z + 0.014), looks.IRON, 0, 0)


def front(s, it):
    shut, ajar = (0.0, 0.0), (2.85, 2.7)
    with s.at(moved(y=it.front)):
        w, h = DOOR
        holes = [openings.hole(x, z, w, h) for z in (FLOOR, UPPER + 0.01) for x in it.doors]
        boarded(s, it.x, holes)
        for i, x in enumerate(it.doors):
            shutters(s, x, FLOOR, w, h, it.leaves, ajar if i == 1 else shut, True)
            shutters(s, x, UPPER + 0.01, w, h, it.leaves, ajar if i == 2 else (0.0, 0.5) if i == 0 else shut, True)
        for x in it.x:
            corner(s, x)
        band(s, *it.x, -0.052)
        middle = (it.doors[1] + it.doors[2]) / 2
        things.lamp(s, middle, FLOOR + 2.2)
        things.lamp(s, middle, UPPER + 2.2)
        things.meter(s, (it.doors[2] + it.doors[3]) / 2, FLOOR + 1.35, 0.4)
        furniture_on_the_ground(s, it)


def furniture_on_the_ground(s, it):
    a, b = it.doors[0], it.doors[3]
    things.bench(s, (it.doors[2] + b) / 2, -0.32, FLOOR, 0.74)
    things.broom(s, (a + it.doors[1]) / 2 - 0.12, -0.14, FLOOR, 0.10)
    things.bucket(s, (a + it.doors[1]) / 2 + 0.16, -0.24, FLOOR, looks.BLUE)
    things.sandals(s, it.doors[1] + 0.05, -0.32, FLOOR, 0.3, looks.RED)


def band(s, a, b, y):
    """The board between the floors, over the joint of the wall."""
    s.box((a - 0.06, b + 0.06), (y, 0.02), (UPPER - 0.21, UPPER - 0.02), looks.WHITE_PAINT, 3, 0.006)


def sides(s, it):
    w, h = WINDOW
    for way, wall in zip((-1, 1), it.x):
        with s.at(moved(x=wall, turn=way * math.pi / 2)):
            ends = sorted((way * it.front, way * it.back))
            top = roofs.Gable(way, *it.ridge, it.eaves)
            at = [(way * y, z) for z in (1.04, 4.15) for y in (-0.83, 2.17)]
            boarded(s, (ends[0] + 0.03, ends[1] - 0.03), [openings.hole(x, z, w, h) for x, z in at], top)
            for i, (x, z) in enumerate(at):
                shutters(s, x, z, w, h, it.leaves, (2.9, 2.75) if i == 1 + (way > 0) else (0.0, 0.0))
            for e in ends:
                corner(s, e)
            band(s, ends[0] + 0.03, ends[1] - 0.03, -0.047)
            x = way * it.ridge[0]
            s.box((x - 0.36, x + 0.36), (-0.052, 0.0), (6.72, 7.42), looks.WHITE_PAINT, 0, 0.005)
            s.box((x - 0.29, x + 0.29), (-0.056, -0.045), (6.79, 7.35), looks.DARK, 0, 0)
            for i in range(8):
                with s.at(moved(x, -0.066, 6.83 + 0.068 * i, tilt=0.6)):
                    s.box((-0.29, 0.29), (-0.004, 0.004), (-0.036, 0.036), looks.WHITE_PAINT, -6, 0)


def back(s, it):
    w, h = WINDOW
    a, b = it.x
    middle = (a + b) / 2
    with s.at(moved(middle, it.back, turn=math.pi)):
        half = (b - a) / 2
        door = (0.0, FLOOR, *DOOR)
        at = [(x, z) for z in (1.04, 4.15) for x in (-2.1, 2.1)]
        boarded(s, (-half, half), [openings.hole(*door), *(openings.hole(x, z, w, h) for x, z in at)])
        shutters(s, *door, it.leaves, (0.0, 0.0), True)
        for x, z in at:
            shutters(s, x, z, w, h, it.leaves, (0.0, 0.0))
        for e in (-half, half):
            corner(s, e)
        band(s, -half, half, -0.052)


def ground(s, it):
    x0, x1, y0, y1 = it.ground
    s.box((x0, x1), (y0, y1), (0.0, FLOOR), looks.FLOOR, 0, 0.025, 2)


def planks(s, x, y, z):
    """The deck of the balcony, on beams that show from below."""
    count = round((x[1] - x[0]) / 0.17)
    step = (x[1] - x[0]) / count
    for i in range(count):
        a, lift = x[0] + step * i, s.random.uniform(0.0, 0.006)
        s.box(
            (a + 0.003, a + step - 0.003), y, (z - 0.035, z - 0.006 + lift), looks.OLD_WOOD, s.random.uniform(-9, 9), 0
        )
    for e in (y[0] + 0.12, (y[0] + y[1]) / 2, y[1] - 0.10):
        s.box((x[0] + 0.03, x[1] - 0.03), (e - 0.035, e + 0.035), (z - 0.16, z - 0.036), looks.OLD_WOOD, -6, 0)


def fretwork(s, a, b, look):
    """A rail of sawn boards between two posts. a and b are its feet."""
    long, high = math.dist(a, b), 0.92
    with s.at(moved(a[0], a[1], UPPER, turn=math.atan2(b[1] - a[1], b[0] - a[0]))):
        s.box((0, long), (-0.045, 0.045), (high - 0.055, high), look, 3, 0.010, 2)
        s.box((0, long), (-0.028, 0.028), (high - 0.135, high - 0.075), look, -4, 0.004)
        s.box((0, long), (-0.028, 0.028), (0.07, 0.125), look, -4, 0.004)
        count = max(1, round((long - 0.1) / 0.165))
        rows = [*FRET, *((1 - t, w) for t, w in FRET[-2::-1])]
        for i in range(count):
            x = long * (i + 0.5) / count
            sides = [(x + w, 0.115 + 0.68 * t) for t, w in rows] + [(x - w, 0.115 + 0.68 * t) for t, w in rows[::-1]]
            s.plate(sides, (-0.011, 0.011), look, s.random.uniform(-7, 7))


def post(s, x, y, look, ways):
    """A post over both floors, with braces under the deck and under the roof. `ways` says where they reach."""
    s.box((x - 0.11, x + 0.11), (y - 0.11, y + 0.11), (FLOOR - 0.01, FLOOR + 0.16), looks.CEMENT, -4, 0.014)
    s.box((x - 0.062, x + 0.062), (y - 0.062, y + 0.062), (FLOOR + 0.15, 5.72), look, 0, 0.012)
    for low, high in ((2.64, UPPER - 0.17), (5.10, 5.60)):
        for dx, dy in ways:
            reach = high - low
            points = [Vector((x + dx * d, y + dy * d, z)) for d, z in ((0.055, low), (reach, high + 0.02))]
            roofs.beam(s, *points, Vector((dy, dx, 0)), Vector((-dx, -dy, 1)).normalized(), 0.022, 0.055, look)


def balcony(s, it):
    x0, x1, y0, y1 = it.deck
    planks(s, (x0, x1), (y0, y1), UPPER)
    line = it.posts[0][1]
    s.box((x0 - 0.01, x1 + 0.01), (y0 - 0.02, y0 + 0.03), (UPPER - 0.19, UPPER - 0.03), looks.WHITE_PAINT, -3, 0.006)
    row = [x for x, y in it.posts if y == line]
    for x in row:
        ways = [(way, 0) for way in (-1, 1) if row[0] <= x + way <= row[-1]]
        post(s, x, line, it.wood, ways)
    for a, b in zip(row, row[1:]):
        fretwork(s, (a + 0.06, line), (b - 0.06, line), it.wood)
    fretwork(s, (row[0], it.front - 0.06), (row[0], line + 0.06), it.wood)
    s.box((row[0] - 0.1, row[-1] + 0.1), (line - 0.05, line + 0.05), (5.62, 5.74), looks.OLD_WOOD, 0, 0.008)
    if len(row) == len(it.posts):
        fretwork(s, (row[-1], line + 0.06), (row[-1], it.front - 0.06), it.wood)


def porch(s, x, low, high, look):
    """The flat roof over the balcony."""
    slope = roofs.Slope(x, low, high)
    roofs.sheets(s, slope, courses=1, steps=4, pitch=0.16, look=look, by_chance=True)
    roofs.timber(s, slope, purlins=2, every=1.0)
    roofs.nails(s, slope, (0.13,))
    roofs.fascia(s, (x[0] + 0.05, x[1] - 0.05), low[0] + 0.03, low[1] - 0.03, 0.12, looks.WHITE_PAINT)


def roof(s, it, look, weights):
    slopes = [roofs.Slope(it.across, low, it.ridge) for low in it.eaves]
    for slope in slopes:
        roofs.sheets(s, slope, courses=2, steps=4, pitch=0.16, look=look, by_chance=True)
        roofs.timber(s, slope, purlins=3, every=1.3)
        roofs.nails(s, slope, (0.14, slope.long * 0.5))
        for x in (it.across[0] + 0.05, it.across[1] - 0.05):
            edge = [slope.at(x, along, -0.035) for along in (0.0, slope.long)]
            roofs.beam(s, *edge, ACROSS, slope.up, 0.012, 0.16, looks.WHITE_PAINT)
    y, z = it.ridge
    fall = [(z - low[1]) / abs(y - low[0]) for low in it.eaves]
    roofs.ridge(s, (it.across[0] - 0.01, it.across[1] + 0.01), y, z + 0.022, fall)
    y, z = it.eaves[1]
    roofs.fascia(s, (it.across[0] + 0.06, it.across[1] - 0.06), y - 0.03, z - 0.03, 0.13, looks.WHITE_PAINT)
    porch(s, *it.porch, look)
    for index, x, along, kind in weights:
        roofs.weight(s, slopes[index], x, along, kind)


def shell(s, it):
    ground(s, it)
    front(s, it)
    sides(s, it)
    back(s, it)
    balcony(s, it)


def build(s):
    """Cream wood, brown leaves."""
    it = House(
        (-3.50, 3.50),
        -2.32,
        3.67,
        (-3.71, 3.71, -4.03, 3.88),
        (-3.56, 3.56, -3.83, -2.33),
        [(x, -3.75) for x in (-3.445, -1.72, 0.0, 1.72, 3.445)],
        (-2.625, -0.875, 0.875, 2.625),
        ((-3.83, 3.83), ((-2.48, 6.27), (4.13, 6.07)), (0.67, 8.35), ((-3.83, 3.83), (-4.13, 5.79), (-2.28, 6.32))),
        looks.WHITE_PAINT,
        looks.WOOD,
    )
    shell(s, it)
    roof(s, it, looks.ZINC, [(0, -1.9, 1.1, "stone"), (0, 1.6, 0.8, "stone"), (1, 0.6, 1.0, "stone")])
    furniture.armchair(s, -1.70, -3.05, UPPER, -0.2)
    things.plant(s, 1.72, -3.40, UPPER, 0.8)
    things.plant(s, -3.15, -3.42, UPPER, 0.7)
    cloths = [(0.15, 0.5, 0.62, looks.RED_CLOTH), (0.55, 0.62, 0.75, looks.WAX_PRINT)]
    things.washing(s, (1.76, -3.60, 5.02), (3.40, -3.60, 5.0), cloths, 0.07)


def second(s):
    """Bare posts, cream leaves, and a balcony that turns around the corner."""
    row = [(x, -3.96) for x in (-4.39, -2.19, 0.02, 2.22, 4.42)]
    it = House(
        (-4.44, 2.97),
        -2.53,
        3.88,
        (-4.65, 4.68, -4.24, 4.08),
        (-4.50, 4.53, -4.04, -2.54),
        [*row, (4.42, -0.23), (4.42, 3.78)],
        (-3.52, -1.665, 0.19, 2.045),
        ((-4.79, 3.31), ((-2.68, 6.27), (4.34, 6.0)), (0.67, 9.06), ((-4.79, 4.79), (-4.34, 5.79), (-2.48, 6.34))),
        looks.OLD_WOOD,
        looks.WHITE_PAINT,
    )
    shell(s, it)
    look = [looks.ZINC, looks.ZINC, looks.ZINC, looks.ZINC, looks.RED_SHEET]
    roof(s, it, look, [(0, -2.4, 1.2, "stone"), (0, 1.3, 0.9, "stone")])
    with s.at(moved(turn=math.pi / 2)):
        planks(s, (-2.53, 3.88), (-4.48, -2.98), UPPER)
        porch(s, (-2.50, 3.88), (-4.78, 5.79), (-2.90, 6.24), look)
    s.box((4.46, 4.50), (-2.53, 3.90), (UPPER - 0.19, UPPER - 0.03), looks.WHITE_PAINT, -3, 0.006)
    for y, ways in ((-0.23, ((0, -1), (0, 1))), (3.78, ((0, -1),))):
        post(s, 4.42, y, it.wood, ways)
    for a, b in ((-3.90, -0.29), (-0.17, 3.72)):
        fretwork(s, (4.42, a), (4.42, b), it.wood)
    fretwork(s, (4.36, 3.78), (3.05, 3.78), it.wood)
    s.box((4.37, 4.47), (-4.0, 3.86), (5.62, 5.74), looks.OLD_WOOD, 0, 0.008)
    furniture.armchair(s, 3.75, 0.9, UPPER, -math.pi / 2)
    things.plant(s, 4.12, -3.65, UPPER, 0.9)
    things.plant(s, 4.12, 3.45, UPPER, 0.8)
    things.barrel(s, 3.45, 3.45)
    cloths = [
        (0.1, 0.55, 0.7, looks.PALE_CLOTH),
        (0.42, 0.62, 0.8, looks.WAX_PRINT),
        (0.75, 0.42, 0.55, looks.RED_CLOTH),
    ]
    things.washing(s, (-4.33, -3.80, 5.02), (-2.25, -3.80, 5.0), cloths, 0.08)
