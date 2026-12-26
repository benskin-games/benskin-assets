"""The houses of the hill. Each stands on a base of stones, with a terrace, and with stairs up to it.

The model starts at the foot of its foundation, which shows where the ground falls away.
"""

import math

from mathutils import Vector

from . import courses, furniture, looks, masonry, openings, roofs, things
from .solid import moved
from .two_storey import dish

DEEP = 0.90
ACROSS = Vector((1, 0, 0))


class House:
    """The measures of one house. Its walls, its floors and its roof stand where the game expects them."""

    def __init__(self, floor, base, walls, eaves, ridge, half, sheets):
        self.floor, self.base, self.walls = floor, base, walls
        self.eaves, self.ridge, self.half, self.sheets = eaves, ridge, half, sheets

    def under(self, y):
        """The height just below the sheets."""
        return roofs.Gable(1, *self.ridge, self.eaves)(y)


def base(s, it, front_holes=(), front=True, stones=(0.25, 0.40)):
    """The stones that hold the terrace, down to the foot of the foundation."""
    half, y0, y1 = it.base
    high = it.floor - 0.09
    s.box((-half, half), (y0, y1), (-DEEP, high), looks.FLOOR, 0, 0.01)
    faces = [((-half, half), 0.0, math.pi, y1, ()), ((y0, y1), half, math.pi / 2, 0.0, ())]
    faces.append(((-y1, -y0), -half, -math.pi / 2, 0.0, ()))
    if front:
        faces.append(((-half, half), 0.0, 0.0, y0, front_holes))
    for across, x, turn, y, holes in faces:
        with s.at(moved(x, y, turn=turn)):
            masonry.rubble(s, (across[0] - 0.02, across[1] + 0.02), (-DEEP + 0.01, high), holes, *stones)


def slab(s, x, y, floor):
    s.box(x, y, (floor - 0.09, floor), looks.CEMENT, 2, 0.018, 2)


def side_walls(s, it, wall, foot, windows):
    """Two gables, each with a window under the ridge. `wall` draws one from its ends, its holes and its top."""
    half, y0, y1 = it.walls
    for way in (-1, 1):
        with s.at(moved(x=way * half, turn=way * math.pi / 2)):
            ends = sorted((way * y0, way * y1))
            window = (way * it.ridge[0], it.floor + 1.08, 0.90, 0.86)
            wall(s, it, ends, [openings.hole(*window)], roofs.Gable(way, *it.ridge, it.eaves), 0.15)
            if foot:
                skirt(s, ends, it.floor, foot, 0.045)
            openings.window(s, *window, **windows[way > 0])
            openings.vent(s, way * it.ridge[0], it.floor + 2.42, 0.60, 0.22)


def skirt(s, ends, floor, look, inset=-0.022, holes=(), high=0.52):
    """The darker foot of a wall, where the rain splashes."""
    s.wall((ends[0] + inset, ends[1] - inset), (floor - 0.01, floor + high), (-0.022, 0.05), look, holes, round_=0.010)


def plastered(look):
    def wall(s, it, ends, holes, top, inset=0.0):
        head = it.floor + 2.3 if top.bends else top(0)
        s.wall((ends[0] + inset, ends[1] - inset), (it.floor - 0.02, head), (0, 0.16), look, holes, top)

    return wall


def blocks(s, it, ends, holes, top, inset=0.0):
    """Blocks of concrete that nobody has plastered yet."""
    bent = top if top.bends else None
    head = it.floor + 2.3 if bent else top(0)
    s.wall(
        (ends[0] + inset, ends[1] - inset), (it.floor - 0.02, head), (0, 0.16), looks.CEMENT, holes, bent, round_=0.008
    )
    courses.bricks(s, (ends[0] - 0.01, ends[1] + 0.01), (it.floor, head), looks.GREY_BLOCK, holes, bent, 0.205, 0.41)


class Flat:
    """The straight top of a front or a back wall."""

    bends = ()

    def __init__(self, high):
        self.high = high

    def __call__(self, _):
        return self.high


def door(s, it, x, w, look, planks=True):
    """The door of the house, half open on a dark room behind a curtain."""
    floor, h = it.floor, 2.06
    openings.room(s, x, floor, w, h, 1.2, looks.INSIDE, floor=looks.FLOOR)
    openings.frame(s, x, floor, w, h, look, 0.055, 0.03, foot=False)
    openings.curtain(s, x, floor + 0.05, w - 0.12, h - 0.12, looks.PALE_CLOTH, 0.12, 8, 0.7)
    with s.at(moved(x - w / 2 + 0.04, -0.045, floor + 0.015, turn=-2.75)):
        if planks:
            courses.plank_leaf(s, w - 0.09, h - 0.07, look, (0.2, 0.8))
        else:
            openings.leaf(s, w - 0.09, h - 0.07, look)
    s.box((x - w / 2, x + w / 2), (-0.10, 0.0), (floor - 0.02, floor + 0.022), looks.CEMENT, -6, 0.008)


def roof(s, it, weights):
    ridge, top = it.ridge
    x = (-it.half, it.half)
    slopes = [roofs.Slope(x, low, it.ridge) for low in it.eaves]
    for slope in slopes:
        roofs.sheets(s, slope, courses=2, look=it.sheets, by_chance=True)
        roofs.timber(s, slope, purlins=3)
        roofs.nails(s, slope, (0.14, slope.long * 0.5, slope.long - 0.16))
        for way in (-1, 1):
            edge = [slope.at(way * (it.half - 0.05), along, -0.035) for along in (0.0, slope.long)]
            roofs.beam(s, *edge, ACROSS, slope.up, 0.012, 0.15)
    roofs.ridge(s, (x[0] - 0.01, x[1] + 0.01), ridge, top + 0.022, (0.33, 0.33))
    for (y, z), way in zip(it.eaves, (1, -1)):
        roofs.fascia(s, (x[0] + 0.07, x[1] - 0.07), y + way * 0.035, z - 0.035, 0.13)
    for index, across, along, kind in weights:
        roofs.weight(s, slopes[index], across * it.half, along * slopes[index].long, kind)


def posts(s, it, xs, y, look, r, steel=False):
    """The posts at the edge of the terrace, and the beam on them. A wooden one is not quite straight."""
    top = it.under(y) - 0.12
    for x in xs:
        if steel:
            s.tube([(x, y, it.floor), (x, y, top - 0.08)], r, look, 0, 14)
            s.box((x - 0.09, x + 0.09), (y - 0.09, y + 0.09), (it.floor - 0.001, it.floor + 0.014), look, -5, 0.003)
        else:
            bend = s.random.uniform(-0.022, 0.022)
            points = [(x, y, it.floor), (x + bend, y, it.floor + 0.9), (x + bend * 0.4, y, top - 0.08)]
            s.tube(points, r * 1.12, look, 0, 10, ends=r * 0.9)
            s.box(
                (x - 0.12, x + 0.12), (y - 0.12, y + 0.12), (it.floor - 0.001, it.floor + 0.05), looks.CEMENT, 0, 0.015
            )
    s.box((-it.half + 0.18, it.half - 0.18), (y - 0.05, y + 0.05), (top - 0.09, top), looks.OLD_WOOD, -4, 0.006)


def back(s, it, wall, foot, cloths):
    half, _, y = it.walls
    with s.at(moved(y=y, turn=math.pi)):
        windows = [(x, it.floor + 1.08, 0.90, 0.86) for x in (-1.75, 1.75)]
        wall(s, it, (-half, half), [openings.hole(*w) for w in windows], Flat(it.under(y) + 0.02))
        if foot:
            skirt(s, (-half, half), it.floor, foot)
        for window, cloth in zip(windows, cloths):
            openings.window(s, *window, looks.WOOD, None, cloth=cloth)
        things.meter(s, 0.0, it.floor + 1.2)


def front(s, it, wall, foot, at_door, windows, painted):
    """`painted` gives each window its frame, its leaves and its cloth."""
    half, y, _ = it.walls
    x, w = at_door
    hole = (x - w / 2, x + w / 2, it.floor - 0.02, it.floor + 2.06)
    with s.at(moved(y=y)):
        wall(s, it, (-half, half), [hole, *(openings.hole(*at) for at in windows)], Flat(it.under(y) + 0.02))
        if foot:
            skirt(s, (-half, half), it.floor, foot, holes=[(hole[0] - 0.004, hole[1] + 0.004, 0.0, 9.0)])
        for at, own in zip(windows, painted):
            openings.window(s, *at, **own)


def build(s):
    """Pink, with a rail and stairs from the left."""
    it = House(
        1.15,
        (3.68, -2.62, 3.27),
        (3.40, -1.47, 3.13),
        ((-2.72, 3.56), (3.60, 3.77)),
        (0.78, 4.66),
        3.95,
        [looks.RED_SHEET, looks.RED_SHEET, looks.RED_SHEET, looks.ZINC],
    )
    wall = plastered(looks.PINK_WALL)
    with s.at(moved(z=DEEP)):
        base(s, it)
        slab(s, (-3.80, 3.80), (-2.73, 3.39), it.floor)
        rise = [(-3.60 + 0.325 * i, -3.275 + 0.325 * i, 0.164 * (i + 1)) for i in range(6)]
        steps = [*rise, (rise[-1][1], -0.55, it.floor)]
        masonry.stairs(s, steps, [(-0.55, -DEEP), (-3.60, -DEEP)], (-3.61, -2.735))
        look = {"look": looks.WOOD, "cloth": looks.RED_CLOTH}
        windows = [(-2.78, it.floor + 1.08, 0.80, 0.86), (1.35, it.floor + 1.08, 1.20, 0.86)]
        front(s, it, wall, looks.OXBLOOD, (-0.93, 0.94), windows, [look, {**look, "leaves": looks.OLD_WOOD}])
        side_walls(s, it, wall, looks.OXBLOOD, [look, {"look": looks.WOOD, "leaves": looks.WOOD, "roofed": True}])
        back(s, it, wall, looks.OXBLOOD, (looks.PALE_CLOTH, looks.WAX_PRINT))
        with s.at(moved(y=it.walls[1])):
            door(s, it, -0.93, 0.94, looks.OLD_WOOD)
            things.lamp(s, -0.16, it.floor + 2.02)
            things.fallen_plaster(s, 2.72, it.floor + 1.62, 0.34, 0.44, 4)
            things.fallen_plaster(s, -1.70, it.floor + 0.66, 0.22, 0.30, 9)
            things.sandals(s, -1.62, -0.22, it.floor, 0.3, looks.BLUE)
            things.broom(s, 0.36, -0.13, it.floor, 0.10)
        posts(s, it, (-3.25, 3.25), -2.45, looks.OLD_WOOD, 0.052)
        masonry.rail(s, (-0.42, -2.62, it.floor), (3.72, -2.62, it.floor))
        furniture.armchair(s, 2.45, -1.95, it.floor, 0.25)
        things.plant(s, 3.45, -2.05, it.floor, 0.8)
        things.plant(s, -3.45, -2.05, it.floor, 0.95)
        things.bowl(s, 1.35, -1.95, it.floor, 0.24, looks.BLUE)
        weights = [(0, -0.6, 0.55, "stone"), (0, 0.32, 0.72, "tyre"), (0, 0.75, 0.25, "stone")]
        roof(s, it, [*weights, (1, 0.5, 0.5, "stone"), (1, -0.3, 0.7, "tyre"), (1, -0.8, 0.3, "stone")])
        things.bulb(s, 0.0, -2.0, it.floor + 2.10, 0.40)


def second(s):
    """A blue front before blocks without plaster, with stairs in the middle and clothes on a line."""
    it = House(
        0.95,
        (3.66, -1.90, 2.88),
        (3.30, -1.66, 2.74),
        ((-2.58, 3.22), (3.06, 3.50)),
        (0.69, 4.33),
        3.85,
        [looks.ZINC, looks.ZINC, looks.RED_SHEET, looks.RED_SHEET, looks.RED_SHEET],
    )
    high = it.floor - 0.09
    with s.at(moved(z=DEEP)):
        base(s, it, front=False)
        for way in (-1, 1):
            a, b = sorted((way * 0.62, way * 3.66))
            s.box((a, b), (-3.14, -1.88), (-DEEP, high), looks.FLOOR, 0, 0.01)
            with s.at(moved(y=-3.14)):
                masonry.rubble(s, (a - 0.01, b + 0.01), (-DEEP + 0.01, high))
            with s.at(moved(x=way * 3.66, turn=way * math.pi / 2)):
                ends = sorted((way * -3.14, way * -1.92))
                masonry.rubble(s, (ends[0] - 0.01, ends[1]), (-DEEP + 0.01, high))
            a, b = sorted((way * 0.58, way * 3.74))
            slab(s, (a, b), (-3.20, -1.93), it.floor)
        slab(s, (-3.755, 3.755), (-1.925, 2.95), it.floor)
        steps = [(-3.15 + 0.255 * i, -2.895 + 0.255 * i if i < 3 else -1.905, 0.19 * (i + 1)) for i in range(4)]
        with s.at(moved(turn=math.pi / 2)):
            masonry.stairs(s, steps, [(-1.905, -DEEP), (-3.15, -DEEP)], (-0.612, 0.612))
        blue = {"look": looks.STEEL_BLUE, "leaves": looks.BLUE_PAINT, "cloth": looks.PALE_CLOTH}
        plain = {"look": looks.WOOD, "cloth": looks.WAX_PRINT}
        windows = [(x, it.floor + 1.02, 1.00, 0.88) for x in (-2.32, 2.05)]
        front(s, it, plastered(looks.BLUE_WALL), looks.BLUE_BASE, (0.0, 0.98), windows, [plain, blue])
        side_walls(s, it, blocks, None, [plain, {**plain, "cloth": looks.RED_CLOTH}])
        back(s, it, blocks, None, (looks.RED_CLOTH, looks.PALE_CLOTH))
        with s.at(moved(y=it.walls[1])):
            door(s, it, 0.0, 0.98, looks.BLUE_PAINT, planks=False)
            things.lamp(s, 0.76, it.floor + 2.0)
            things.fallen_plaster(s, -1.14, it.floor + 0.85, 0.36, 0.42, 3)
            things.fallen_plaster(s, 2.95, it.floor + 1.95, 0.22, 0.26, 8)
            things.broom(s, -2.95, -0.13, it.floor, 0.10)
        posts(s, it, (-3.2, 3.2), -2.45, looks.OLD_WOOD, 0.05)
        line = it.floor + 1.72
        for x in (0.86, 2.96):
            s.tube([(x, -2.78, it.floor), (x + 0.015, -2.78, line + 0.05)], 0.030, looks.OLD_WOOD, 0, 9, ends=0.024)
        cloths = [(0.06, 0.52, 0.74, looks.WAX_PRINT), (0.36, 0.48, 0.60, looks.PALE_CLOTH)]
        things.washing(
            s, (0.875, -2.78, line), (2.975, -2.78, line - 0.02), [*cloths, (0.68, 0.46, 0.66, looks.RED_CLOTH)], 0.08
        )
        things.barrel(s, -3.18, -2.86)
        things.bucket(s, -2.68, -2.80, it.floor, looks.BLUE)
        things.plant(s, -1.20, -2.75, it.floor, 0.8)
        things.sandals(s, -0.95, -1.95, it.floor, 0.2, looks.RED)
        weights = [(0, -0.7, 0.35, "stone"), (0, 0.45, 0.62, "stone"), (0, -0.15, 0.7, "tyre")]
        roof(s, it, [*weights, (1, -0.3, 0.5, "stone"), (1, 0.6, 0.6, "tyre"), (1, 0.1, 0.3, "stone")])
        things.bulb(s, 0.0, -2.1, it.floor + 1.95, 0.32)


def third(s):
    """Cream over green, above a garage, with stairs along the front."""
    it = House(
        2.35,
        (3.66, -2.60, 3.24),
        (3.20, -0.83, 3.12),
        ((-1.86, 4.55), (3.44, 4.82)),
        (1.17, 5.63),
        3.71,
        [looks.RED_SHEET, looks.RED_SHEET, looks.ZINC],
    )
    wall = plastered(looks.CREAM)
    garage = (-1.45, 2.10, 1.76)
    with s.at(moved(z=DEEP)):
        x, w, h = garage
        base(s, it, [(x - w / 2 - 0.16, x + w / 2 + 0.16, -0.02, h + 0.44)], stones=(0.29, 0.47))
        slab(s, (-3.78, 3.78), (-2.73, 3.35), it.floor)
        with s.at(moved(y=-2.60)):
            s.box((x - w / 2 - 0.16, x + w / 2 + 0.16), (-0.035, 0.05), (-0.01, h + 0.30), looks.CEMENT, -4, 0.01)
            with s.at(moved(y=-0.036)):
                openings.roller(s, x, 0.0, w, h)
            s.box((x - w / 2 - 0.17, x + w / 2 + 0.17), (-0.11, 0.05), (h + 0.265, h + 0.44), looks.CEMENT, 3, 0.015, 2)
        rise = [(0.42 * i, 0.42 * (i + 1), 0.2355 * (i + 1)) for i in range(9)]
        rise[-1] = (3.36, 3.77, 2.12)
        masonry.stairs(s, rise, [(3.77, 1.62), (1.20, 0.20), (1.20, -DEEP), (0.0, -DEEP)], (-3.60, -2.735))
        for i in (4, 8):
            a, b, top = rise[i]
            s.box((a + 0.04, b - 0.06), (-3.50, -2.80), (-DEEP, top - 0.40), looks.GREY_BLOCK, -4, 0.012)
        plain = {"look": looks.WOOD, "cloth": looks.WAX_PRINT}
        green = {"look": looks.WOOD, "leaves": looks.GREEN_PAINT, "cloth": looks.PALE_CLOTH}
        windows = [(-1.90, it.floor + 0.98, 1.20, 0.88)]
        front(s, it, wall, looks.GREEN_WALL, (1.475, 0.93), windows, [green])
        side_walls(s, it, wall, looks.GREEN_WALL, [plain, {**green, "roofed": True}])
        back(s, it, wall, looks.GREEN_WALL, (looks.RED_CLOTH, looks.WAX_PRINT))
        with s.at(moved(y=it.walls[1])):
            door(s, it, 1.475, 0.93, looks.OLD_WOOD)
            things.lamp(s, 2.24, it.floor + 1.90)
            things.fallen_plaster(s, 0.25, it.floor + 1.30, 0.42, 0.36, 6)
            things.fallen_plaster(s, 2.75, it.floor + 0.80, 0.24, 0.34, 2)
            things.sandals(s, 0.72, -0.24, it.floor, -0.2, looks.YELLOW)
        posts(s, it, (-3.35, 3.35), -1.62, looks.WHITE_IRON, 0.036, steel=True)
        masonry.rail(s, (-3.68, -2.64, it.floor), (3.20, -2.64, it.floor))
        masonry.rail(s, (0.20, -3.54, 0.2355), (3.60, -3.54, 2.12), 0.88, 1.2)
        things.plant(s, -3.42, -2.25, it.floor, 0.9)
        things.plant(s, 0.05, -2.32, it.floor, 0.75)
        furniture.armchair(s, -0.62, -1.35, it.floor, -0.3)
        things.bucket(s, 2.85, -1.10, it.floor, looks.RED)
        weights = [(0, -0.55, 0.5, "stone"), (0, 0.62, 0.7, "tyre"), (1, 0.4, 0.5, "stone"), (1, -0.5, 0.65, "stone")]
        roof(s, it, weights)
        dish(s, 2.92, it.walls[1], it.floor + 1.95)
        things.bulb(s, 0.4, -1.4, it.floor + 1.92, 0.34)
