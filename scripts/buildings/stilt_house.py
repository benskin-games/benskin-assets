"""A house of planks on stilts, with a porch, a ladder and nets. What the water brings lies under its floor."""

import math

from mathutils import Vector

from . import courses, furniture, looks, openings, roofs, things
from .solid import moved

X, FRONT, BACK, PORCH = (-3.0, 3.0), -1.03, 2.97, -2.53
FLOOR, TOP, RIDGE = 1.49, 3.95, 0.97
ACROSS = Vector((1, 0, 0))


class Edition:
    """What differs between the two houses: the pitch of the roof, and the colours of the planks."""

    def __init__(self, high, planks, sheets, leaf):
        self.high, self.planks, self.sheets, self.leaf = high, planks, sheets, leaf
        drop = (high - TOP) / (RIDGE - FRONT)
        self.eaves = ((FRONT - 0.12, TOP - 0.12 * drop + 0.03), (BACK + 0.5, TOP - 0.5 * drop + 0.03))


def stilts(s):
    """Round trunks, a little crooked, on stones, with crossed poles between them."""
    for x in (-2.85, 0.0, 2.85):
        for y in (PORCH + 0.22, FRONT + 0.32, BACK - 0.22):
            a, b = s.random.uniform(-0.03, 0.03), s.random.uniform(-0.03, 0.03)
            s.tube([(x + a, y + b, 0.05), (x - a, y, 0.8), (x, y, FLOOR - 0.24)], 0.115, looks.OLD_WOOD, 0, 9, 0.095)
            s.box((x - 0.22, x + 0.22), (y - 0.22, y + 0.22), (0.0, 0.10), looks.CEMENT, -8, 0.03)
            s.tube([(x, y, 0.10), (x, y, 0.34)], 0.128, looks.DARK, 10, 9, 0.120)
    for y in (PORCH + 0.22, FRONT + 0.32, BACK - 0.22):
        roofs.beam(
            s,
            Vector((-3.08, y, FLOOR - 0.10)),
            Vector((3.08, y, FLOOR - 0.10)),
            Vector((0, 1, 0)),
            Vector((0, 0, 1)),
            0.05,
            0.14,
        )
    for i in range(11):
        x = -2.95 + 0.59 * i
        roofs.beam(
            s,
            Vector((x, PORCH + 0.03, FLOOR - 0.035)),
            Vector((x, BACK + 0.06, FLOOR - 0.035)),
            ACROSS,
            Vector((0, 0, 1)),
            0.03,
            0.07,
        )
    for x in (-2.85, 2.85):
        s.tube([(x + 0.12, FRONT + 0.3, 0.25), (x + 0.12, BACK - 0.2, 1.2)], 0.035, looks.OLD_WOOD, 5, 6)
    s.tube([(-2.8, BACK - 0.07, 0.3), (0.0, BACK - 0.07, 1.22)], 0.035, looks.OLD_WOOD, 5, 6)


def deck(s):
    count = 27
    for i in range(count):
        y = PORCH + 0.02 + (BACK + 0.08 - PORCH) * i / count
        end = s.random.uniform(-0.03, 0.03)
        if y < FRONT + 0.15:
            s.box(
                (-3.10 + end, 3.10 + end),
                (y + 0.004, y + 0.196),
                (FLOOR - 0.034, FLOOR + s.random.uniform(-0.003, 0.003)),
                looks.OLD_WOOD,
                s.random.uniform(-10, 8),
                0.005,
            )
    s.box((-3.05, 3.05), (FRONT + 0.16, BACK + 0.06), (FLOOR - 0.032, FLOOR - 0.004), looks.OLD_WOOD, 0, 0.006)


def shutter_window(s, x, z, w, h, look, open_):
    openings.room(s, x, z, w, h, thick=0.05)
    openings.frame(s, x, z, w, h, looks.OLD_WOOD, 0.05, 0.04, 0.06)
    # One leaf of planks, held open from below by a stick.
    with s.at(moved(x, -0.045, z + h - 0.02, tilt=-open_)):
        for i in range(5):
            a = -w / 2 + 0.02 + (w - 0.04) * i / 5
            s.box(
                (a, a + (w - 0.04) / 5 - 0.005),
                (-0.02, 0.0),
                (-h + 0.04 + s.random.uniform(0, 0.012), 0.0),
                look,
                s.random.uniform(-8, 6),
                0.004,
            )
        for c in (-0.16, -h + 0.16):
            s.box((-w / 2 + 0.04, w / 2 - 0.04), (-0.038, -0.018), (c - 0.035, c + 0.035), looks.OLD_WOOD, 0, 0.004)
    if open_ > 0.2:
        reach = (h - 0.1) * math.sin(open_)
        s.tube(
            [(x + w * 0.3, -0.04, z + 0.05), (x + w * 0.3, -reach - 0.03, z + h - (h - 0.1) * math.cos(open_) - 0.02)],
            0.012,
            looks.PALE_WOOD,
            0,
            5,
        )


def walls(s, it):
    z = (FLOOR, TOP)
    front = [(-1.7, FLOOR + 0.92, 0.95, 0.85), (1.95, FLOOR + 0.92, 0.85, 0.85)]
    door = (-0.30, 0.70, FLOOR, FLOOR + 2.0)
    with s.at(moved(y=FRONT)):
        s.random.shuffle(it.planks)
        courses.upright(s, X, z, it.planks, [door, *(openings.hole(*w) for w in front)], wide=0.20)
        shutter_window(s, *front[0], it.leaf, 0.75)
        shutter_window(s, *front[1], it.leaf, 0.0)
        openings.room(s, 0.2, FLOOR + 0.005, 1.0, 2.0, 1.4, looks.OLD_WOOD, 0.04)
        openings.frame(s, 0.2, FLOOR, 1.0, 2.0, looks.WOOD, 0.06, 0.05, 0.06, foot=False)
        with s.at(moved(0.63, -0.02, FLOOR + 0.012, turn=1.9)):
            courses.plank_leaf(s, -0.86, 1.88, it.leaf)
        openings.curtain(s, 0.2, FLOOR + 0.03, 0.86, 1.88, looks.WAX_PRINT, 0.05, 6, 0.55)
        things.lamp(s, 1.0, FLOOR + 1.85)
        things.sandals(s, 0.05, -0.30, FLOOR + 0.003, 0.2, looks.BLUE)
    for way in (-1, 1):
        with s.at(moved(x=way * X[1], turn=way * math.pi / 2)):
            ends = sorted((way * (FRONT + 0.03), way * (BACK - 0.03)))
            window = (way * 1.02, FLOOR + 0.92, 0.95, 0.85)
            gable = roofs.Gable(way, RIDGE, it.high, it.eaves)
            courses.upright(s, ends, z, it.planks, [openings.hole(*window)], gable, wide=0.20)
            shutter_window(s, *window, it.leaf, 0.62 if way > 0 else 0.4)
            for e in ends:
                s.box((e - 0.05, e + 0.05), (-0.03, 0.06), (FLOOR, TOP - 0.05), looks.OLD_WOOD, 0, 0.008)
            s.box((ends[0], ends[1]), (-0.026, 0.0), (TOP - 0.10, TOP - 0.02), looks.OLD_WOOD, 5, 0.006)
    with s.at(moved(y=BACK, turn=math.pi)):
        window = (0.9, FLOOR + 0.92, 0.95, 0.85)
        courses.upright(s, X, (FLOOR, it.eaves[1][1] + 0.08), it.planks, [openings.hole(*window)], wide=0.20)
        shutter_window(s, *window, it.leaf, 0.0)
        for i in range(4):
            things.bowl(
                s, -1.9 + 0.35 * i, -0.02 - 0.12, FLOOR + 1.0 + 0.0 * i, 0.12, looks.TIN, 0.07
            ) if i < 2 else None
        s.box((-2.2, -1.3), (-0.28, 0.0), (FLOOR + 0.97, FLOOR + 1.0), looks.OLD_WOOD, 0, 0.004)


def rail(s, a, b):
    """A rail of sticks, with a flat board on top."""
    a, b = Vector(a), Vector(b)
    count = round((b - a).length / 0.21)
    way = (b - a).normalized()
    out = Vector((-way.y, way.x, 0))
    up = Vector((0, 0, 1))
    for z, half, deep in ((0.95, 0.055, 0.03), (0.86, 0.022, 0.06), (0.16, 0.022, 0.06)):
        roofs.beam(s, a + up * z, b + up * z, out, up, half, deep)
    for i in range(1, count):
        p = a.lerp(b, i / count)
        lean = way * s.random.uniform(-0.02, 0.02)
        s.tube([p + up * 0.02, p + lean + up * 0.88], 0.021, looks.PALE_WOOD, s.random.uniform(-14, 6), 6)


def porch(s, it):
    y = PORCH + 0.13
    for x in (-2.95, -0.95, 0.95, 2.95):
        s.tube([(x, y, FLOOR - 0.03), (x + 0.015, y, 2.7), (x, y, TOP - 0.36)], 0.062, looks.OLD_WOOD, 0, 9)
    s.box((-3.15, 3.15), (y - 0.045, y + 0.045), (TOP - 0.38, TOP - 0.28), looks.OLD_WOOD, 0, 0.008)
    for a, b in (
        ((-2.90, y), (-1.0, y)),
        ((1.0, y), (2.90, y)),
        ((-2.95, FRONT - 0.03), (-2.95, y + 0.05)),
        ((2.95, y + 0.05), (2.95, FRONT - 0.03)),
    ):
        rail(s, (*a, FLOOR), (*b, FLOOR))
    ladder(s)
    furniture.armchair(s, -2.1, -1.75, FLOOR + 0.003, 0.2)
    things.bucket(s, 1.35, -1.45, FLOOR + 0.003, looks.YELLOW)
    basket(s, 2.35, -1.6, FLOOR + 0.003)
    net(s, 1.2, 2.75, y - 0.03, FLOOR + 0.98)
    things.washing(
        s,
        (-2.9, y + 0.12, 3.15),
        (-1.0, y + 0.12, 3.15),
        ((0.12, 0.5, 0.55, looks.RED_CLOTH), (0.52, 0.55, 0.6, looks.PALE_CLOTH)),
    )


def ladder(s):
    foot, head = Vector((0, -3.36, 0.085)), Vector((0, PORCH + 0.02, FLOOR + 0.03))
    along = (head - foot).normalized()
    up = ACROSS.cross(along)
    for way in (-1, 1):
        x = ACROSS * way * 0.38
        roofs.beam(s, foot + x, head + x, ACROSS, up, 0.028, 0.12)
    for i in range(5):
        p = foot.lerp(head, (i + 0.7) / 5.4)
        s.box(
            (-0.46, 0.46),
            (p.y - 0.10, p.y + 0.12),
            (p.z - 0.02, p.z + 0.02),
            looks.WOOD,
            s.random.uniform(-8, 8),
            0.006,
        )


def basket(s, x, y, z):
    """A trap for fish, woven from palm."""
    with s.at(moved(x, y, z)):
        s.turned(
            [(0.16, 0.0), (0.23, 0.12), (0.22, 0.34), (0.13, 0.50), (0.10, 0.50), (0.18, 0.33), (0.12, 0.05)],
            looks.PALE_WOOD,
            0,
            14,
        )
        for c, r in ((0.10, 0.228), (0.22, 0.236), (0.36, 0.215)):
            s.turned([(r - 0.012, c - 0.012), (r + 0.008, c), (r - 0.012, c + 0.012)], looks.OLD_WOOD, 0, 14)


def net(s, x0, x1, y, top):
    """A net that dries on the rail, with its floats."""
    count, rows = 9, 5
    for i in range(count + 1):
        x = x0 + (x1 - x0) * i / count
        sag = 0.05 * math.sin(i * 1.3)
        s.tube(
            [(x, y + 0.02, top), (x + 0.03, y - 0.05, top - 0.35), (x + sag, y - 0.06, top - 0.72 - sag)],
            0.006,
            looks.BLUE,
            6,
            4,
        )
    for j in range(rows):
        z = top - 0.12 - 0.14 * j
        s.tube(
            [(x0 + (x1 - x0) * i / 6, y - 0.045, z + 0.02 * math.sin(2.1 * i + j)) for i in range(7)],
            0.006,
            looks.BLUE,
            0,
            4,
        )
    for i in range(5):
        x = x0 + 0.1 + (x1 - x0 - 0.2) * i / 4
        with s.at(moved(x, y - 0.055, top - 0.74)):
            s.turned(
                [(0.015, -0.05), (0.035, -0.02), (0.035, 0.02), (0.015, 0.05)],
                looks.RED if i % 2 else looks.WHITE,
                0,
                7,
            )


def roof(s, it):
    x = (-3.42, 3.42)
    drop = FRONT - 1.65
    slopes = [
        roofs.Slope(x, it.eaves[0], (RIDGE, it.high)),
        roofs.Slope(x, it.eaves[1], (RIDGE, it.high)),
        roofs.Slope(x, (drop, TOP - 0.32), (FRONT + 0.08, TOP - 0.01)),
    ]
    for i, slope in enumerate(slopes):
        roofs.sheets(s, slope, courses=2 if i < 2 else 1, look=it.sheets, by_chance=True)
        roofs.timber(s, slope, purlins=3 if i < 2 else 2)
        roofs.nails(s, slope, (0.14, slope.long * 0.5, slope.long - 0.16) if i < 2 else (0.13, slope.long - 0.24))
        for way in (-1, 1):
            edge = [slope.at(way * 3.37, along, -0.035) for along in (0.0, slope.long)]
            roofs.beam(s, *edge, ACROSS, slope.up, 0.012, 0.13)
    pitch = (it.high - TOP) / (RIDGE - FRONT)
    roofs.ridge(s, (-3.43, 3.43), RIDGE, it.high + 0.022, (pitch, pitch))
    for index, x_, along in (
        (0, 1.6, 0.7),
        (0, -2.0, 1.4),
        (1, -1.0, 1.0),
        (1, 2.3, 1.7),
        (2, -0.8, 0.7),
        (2, 2.4, 0.6),
    ):
        roofs.weight(s, slopes[index], x_, along, "stone")


def below(s):
    """Between the stilts: firewood, a drum, a canoe that needs repair, and its paddles."""
    furniture.firewood(s, 1.6, 1.4, 0.0, 1.3, 0.5, 0.4)
    things.barrel(s, 2.2, -0.1, looks.BLUE)
    rows = []
    for i in range(9):
        t = i / 8 * 2 - 1
        x, half = 1.55 * t - 1.2, 0.30 * (1 - abs(t) ** 3) + 0.02
        up = 0.10 * t * t
        rows.append(
            [
                (x, 0.9 + half * a, up + b)
                for a, b in (
                    (-0.45, 0.02),
                    (0.45, 0.02),
                    (1.0, 0.24),
                    (0.98, 0.36),
                    (0.86, 0.36),
                    (0.80, 0.24),
                    (0.35, 0.08),
                    (-0.35, 0.08),
                    (-0.80, 0.24),
                    (-0.86, 0.36),
                    (-0.98, 0.36),
                    (-1.0, 0.24),
                )
            ]
        )
    s.loft(rows, looks.STEEL_BLUE)
    for x in (-1.9, -0.6):
        s.box((x - 0.09, x + 0.09), (0.64, 1.16), (0.30, 0.335), looks.OLD_WOOD, 0, 0.006)
    s.tube([(-2.4, 0.75, 0.42), (-0.2, 1.05, 0.40)], 0.018, looks.PALE_WOOD, 0, 6)


def build_from(s, it):
    stilts(s)
    deck(s)
    walls(s, it)
    porch(s, it)
    roof(s, it)
    below(s)


def build(s):
    planks = [
        looks.BLUE_PAINT,
        looks.WOOD,
        looks.BLUE_PAINT,
        looks.OLD_WOOD,
        looks.BLUE_PAINT,
        looks.WOOD,
        looks.OLD_WOOD,
    ]
    build_from(s, Edition(5.18, planks, [looks.ZINC, looks.ZINC, looks.ZINC, looks.RED_SHEET], looks.WOOD))


def second(s):
    planks = [looks.WOOD, looks.OLD_WOOD, looks.OLD_WOOD, looks.PALE_WOOD, looks.OLD_WOOD, looks.BLUE_PAINT, looks.WOOD]
    build_from(s, Edition(5.83, planks, [looks.ZINC, looks.ZINC, looks.RED_SHEET], looks.GREEN_PAINT))
