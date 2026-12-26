"""The tower of glass: eight floors between two bands of concrete, a hall on posts, and coolers all over its back."""

import math

from . import civic, fittings, looks, openings, signs, things, two_storey
from .bank import glass_leaf
from .solid import moved

X, Y, BASE, FIRST, HIGH, FLOORS = (-6.5, 6.5), (-4.3, 5.7), 0.25, 4.35, 27.3, 7
STEP = (HIGH - FIRST) / FLOORS
EDGE = 1.7
PANES = (looks.GLASS, looks.GLASS, looks.GLASS, looks.GLASS, looks.GLASS, looks.PALE_CLOTH)


def curtain_wall(s, across, bays, z=(FIRST, HIGH), floors=FLOORS):
    """Glass in frames of aluminium from floor to floor. Each pane hangs a little out of line, and some stand open."""
    a, step, up = across[0], (across[1] - across[0]) / bays, (z[1] - z[0]) / floors
    s.box((a - 0.02, across[1] + 0.02), (0.22, 0.26), z, looks.DARK, 0, 0)
    for i in range(bays + 1):
        e = a + step * i
        s.box((e - 0.045, e + 0.045), (-0.07, 0.20), (z[0], z[1] - 0.05), looks.WHITE_PAINT, 0, 0.008)
    for f in range(floors):
        low = z[0] + up * f
        s.box((a, across[1]), (-0.02, 0.21), (low - 0.02, low + 0.10), looks.CEMENT, 0, 0)
        for c in (0.92, 2.42):
            s.box((a, across[1]), (-0.045, 0.10), (low + c - 0.03, low + c + 0.03), looks.WHITE_PAINT, -5, 0)
        for i in range(bays):
            b, c = a + step * i + 0.04, a + step * (i + 1) - 0.04
            pane(s, (b, c), low, up)


def pane(s, x, low, up):
    r = s.random
    y = r.uniform(0.0, 0.02)
    s.box(x, (y + 0.01, y + 0.05), (low + 0.09, low + 0.90), looks.STEEL_BLUE, r.uniform(-10, 10), 0.006)
    if r.random() < 0.03:
        # The pane is gone, and boards close the hole.
        for i in range(3):
            c = low + 0.98 + 0.47 * i
            s.box((x[0], x[1]), (-0.01, 0.02), (c, c + 0.45), looks.OLD_WOOD, r.uniform(-9, 9), 0.004)
    else:
        s.box(x, (y + 0.02, y + 0.03), (low + 0.95, low + 2.39), r.choice(PANES), r.uniform(-16, 16), 0)
    middle, open_ = (x[0] + x[1]) / 2, r.choice((0, 0, 0, 0.35, 0.5))
    with s.at(moved(middle, 0.02 - 0.05 * bool(open_), low + up - 0.05, tilt=-open_)):
        half, high = (x[1] - x[0]) / 2, up - 2.42 - 0.10
        s.box((-half, half), (-0.004, 0.006), (-high, 0), looks.GLASS, r.uniform(-14, 14), 0)
        if open_:
            for e in (-half, half - 0.035):
                s.box((e, e + 0.035), (-0.012, 0.014), (-high, 0), looks.WHITE_PAINT, 0, 0)
            s.box((-half, half), (-0.013, 0.015), (-high - 0.03, -high + 0.01), looks.WHITE_PAINT, 0, 0)


def ground(s):
    s.box((-6.9, 6.9), (-5.9, 5.9), (0.0, BASE), looks.FLOOR, 0, 0.025, 2)
    s.box((-3.2, 3.2), (-5.85, -4.25), (BASE - 0.01, BASE + 0.012), looks.GREY_WALL, 0, 0.004)
    for x in (-6.2, -2.2, 2.2, 6.2):
        for y in (-3.98, 5.38):
            fittings.post(s, x, y, (BASE - 0.01, 4.0), 0.27, looks.CREAM, looks.GREY_WALL, 0.6, False)
    # The hall stands back behind the posts.
    x, y = (-6.1, 6.1), (-3.60, 5.0)
    for name in ("front", "left", "right"):
        place, ends = civic.side(name, x, y)
        inset = 0.27 if name != "front" else 0
        with s.at(place):
            if name == "front":
                for part in ((ends[0], -1.45), (1.45, ends[1])):
                    shop_glass(s, part, 3)
            else:
                shop_glass(s, (ends[0] + inset, ends[1] - inset), 5)
    s.box((-6.1, 6.1), (4.86, 5.0), (BASE - 0.01, 4.0), looks.GREY_WALL, 0, 0)
    s.box((-6.45, 6.45), (-4.25, 5.65), (3.90, 4.30), looks.CEMENT, 0, 0)


def shop_glass(s, across, bays):
    step = (across[1] - across[0]) / bays
    s.box(across, (0.0, 0.16), (BASE - 0.01, 0.62), looks.GREY_WALL, 0, 0.01)
    s.box(across, (0.10, 0.14), (0.60, 3.95), looks.DARK, 0, 0)
    for i in range(bays):
        a = across[0] + step * i
        s.box((a + 0.04, a + step - 0.04), (0.03, 0.04), (0.62, 3.92), looks.GLASS, s.random.uniform(-12, 12), 0)
    for i in range(bays + 1):
        e = across[0] + step * i + 0.03 * ((i == 0) - (i == bays))
        s.box((e - 0.03, e + 0.03), (-0.01, 0.09), (0.60, 3.95), looks.WHITE_PAINT, 0, 0.006)
    for z in (0.64, 2.75, 3.88):
        s.box(across, (0.0, 0.08), (z - 0.025, z + 0.025), looks.WHITE_PAINT, -4, 0)


def entrance(s):
    with s.at(moved(y=-3.60)):
        openings.room(s, 0, BASE, 2.80, 3.0, 2.6, looks.INSIDE, 0.10, floor=looks.CEMENT)
        s.box((-1.45, 1.45), (0.0, 0.14), (3.2, 3.95), looks.STEEL_BLUE, 0, 0.01)
        s.box((-0.9, 0.9), (1.9, 2.4), (BASE, 1.32), looks.WOOD, 0, 0.012)
        s.box((-0.95, 0.95), (1.82, 2.45), (1.32, 1.38), looks.WHITE, -4, 0.01)
        fittings.tube_lamp(s, 0, 1.2, 3.2)
        civic.frame(s, 0, BASE, 2.88, 2.96, looks.WHITE_PAINT, 0.08, (-0.03, 0.13), foot=False)
        for x, w, turn in ((-1.36, 0.67, 0.0), (-0.68, 0.67, 0.0), (1.36, -0.67, 1.15), (0.68, -0.67, 0.0)):
            with s.at(moved(x, 0.04 * (not turn), BASE + 0.015, turn=turn)):
                glass_leaf(s, w)
        s.box((-1.36, 1.36), (0.03, 0.04), (2.72, 3.13), looks.GLASS, 5, 0)
        signs.sign_small(
            s, 1.75, 1.5, 0.42, 0.55, looks.WHITE, "2 AVOCAT\n3 ASSUREUR\n5 NOTAIRE\n7 A LOUER", looks.BLUE
        )
    # A roof of steel over the steps, with its two rods.
    s.box((-2.4, 2.4), (-5.80, -3.75), (3.12, 3.34), looks.BLUE_BASE, 0, 0.025, 2)
    s.box((-2.36, 2.36), (-5.76, -3.8), (3.335, 3.36), looks.CEMENT, 0, 0)
    with s.at(moved(y=-5.80)):
        signs.words(s, "IMMEUBLE LE VIRAGE", 0, 3.235, 0.145, looks.WHITE, 0.0, 0.012, 4.2)
    for x in (-2.1, 2.1):
        s.tube([(x, -5.6, 3.34), (x, -4.30, 4.25)], 0.018, looks.IRON, 0, 6)
    fittings.tube_lamp(s, 0, -4.9, 3.12)


def edges(s):
    """The two bands of concrete at the corners of the front, with a sign that stands upright on one of them."""
    for way in (-1, 1):
        x = sorted((way * 6.63, way * (6.5 - EDGE)))
        for i in range(8):
            low, high = (BASE - 0.01 if i == 0 else FIRST + STEP * (i - 1)), min(FIRST + STEP * i, HIGH + 0.9)
            if i == 7:
                high = HIGH + 0.9
            s.box(x, (-4.45, -2.70), (low, high - 0.012), looks.CREAM, s.random.uniform(-3, 3), 0.02)
        s.box((x[0] - 0.04, x[1] + 0.04), (-4.49, -2.66), (HIGH + 0.88, HIGH + 0.96), looks.CEMENT, 0, 0.014)
        with s.at(moved(y=-4.45)):
            things.fallen_plaster(s, way * 5.4, 6.4, 0.7, 0.5)
            things.fallen_plaster(s, way * 6.1, 1.1, 0.55, 0.6)
            things.fallen_plaster(s, way * 5.9, 17.5 - 3 * way, 0.5, 0.7)
    with s.at(moved(y=-4.45)):
        s.box((-6.25, -5.20), (-0.14, 0.0), (15.6, 25.4), looks.BLUE_BASE, 0, 0.02, 2)
        for i, letter in enumerate("VIRAGE"):
            signs.words(s, letter, -5.725, 24.5 - 1.6 * i, 0.95, looks.WHITE, -0.14, 0.05)


def back(s):
    """Concrete with a row of windows on each floor, coolers, and the stairs behind pierced blocks."""
    found = [
        civic.door(-5.0, BASE, 1.0, 2.2, looks.STEEL_BLUE, looks.STEEL_BLUE),
        civic.blades(1.2, 1.9, 2.4, 1.0, barred=True),
    ]
    for f in range(FLOORS):
        low = FIRST + STEP * f
        for x in (-0.6, 2.0, 4.6):
            found.append(
                civic.panes(
                    x,
                    low + 0.95,
                    1.7,
                    1.45,
                    looks.WHITE_PAINT,
                    2,
                    cloth=looks.PALE_CLOTH if s.random.random() < 0.6 else None,
                )
            )
        found.append(civic.pierced(-4.4, low + 0.5, 1.8, 2.25, 5, 6))
    return found


def coolers(s):
    for f in range(FLOORS):
        low = FIRST + STEP * f
        for x in (0.7, 3.3):
            if s.random.random() < 0.8:
                fittings.cooler(s, x, low + s.random.choice((0.35, 0.45)), 0.35)
        s.box((-6.45, 6.45), (-0.05, 0.02), (low - 0.16, low + 0.10), looks.CEMENT, 0, 0.015)
    for x in (-3.0, 5.95):
        fittings.drain(s, x, BASE, HIGH, r=0.07, y=-0.11)
    s.box((-2.7, -2.45), (-0.06, 0.0), (1.0, HIGH - 1), looks.TIN, 0, 0.008)
    for i in range(5):
        things.meter(s, -1.8 + 0.42 * i, 1.6, 0.4)
    things.fallen_plaster(s, 5.4, 7.6, 0.6, 0.5)
    things.fallen_plaster(s, -2.0, 11.0, 0.7, 0.5)


def roof(s):
    fittings.terrace(s, X, (-2.75, 5.7), HIGH + 0.06, 0.55, looks.CEMENT)
    s.box((-4.8, 4.8), (-4.28, -2.70), (HIGH - 0.08, HIGH + 0.10), looks.CEMENT, 0, 0.02)
    hut = [
        civic.door(-1.6, HIGH + 0.08, 0.9, 1.95, looks.STEEL_BLUE, looks.STEEL_BLUE),
        civic.blades(0.7, HIGH + 1.2, 1.0, 0.6),
    ]
    civic.hull(s, (-2.6, 2.0), (-0.3, 3.7), (HIGH + 0.02, HIGH + 2.3), looks.CREAM, {"front": hut})
    s.box((-2.75, 2.15), (-0.45, 3.85), (HIGH + 2.28, HIGH + 2.4), looks.CEMENT, 0, 0.015)
    for x in (-5.0, -3.7):
        fittings.tank(s, x, 3.6, HIGH + 0.06, 0.58, 1.5)
    for x in (3.0, 4.2, 5.4):
        with s.at(moved(x, 4.6, HIGH + 0.05)):
            fittings.cooler(s, 0, 0.15, 0.05)
    two_storey.dish(s, -4.8, -1.0, HIGH + 0.95, 0.5)
    s.tube([(-4.8, -0.98, HIGH), (-4.8, -0.98, HIGH + 0.8)], 0.025, looks.IRON, 0, 7)
    mast(s, 3.6, 1.7, HIGH, 31.8)


def mast(s, x, y, low, high):
    count = 6
    for i in range(count):
        a, b = low + (high - low) * i / count, low + (high - low) * (i + 1) / count
        r = 0.075 - 0.009 * i
        s.tube([(x, y, a), (x, y, b - 0.002)], r, looks.WHITE_PAINT if i % 2 else looks.RED_PAINT, 0, 10)
    for i in range(3):
        q = 2 * math.pi * i / 3
        foot = (x + 1.5 * math.cos(q), y + 1.5 * math.sin(q), low + 0.05)
        s.tube([foot, (x, y, low + 2.9)], 0.008, looks.IRON, 0, 4)
    for z, w in ((high - 0.9, 0.5), (high - 0.5, 0.36)):
        s.tube([(x - w, y, z), (x + w, y, z)], 0.012, looks.WHITE_IRON, 0, 5)


def build(s):
    ground(s)
    entrance(s)
    edges(s)
    with s.at(moved(y=Y[0])):
        curtain_wall(s, (-4.8, 4.8), 6)
    for name in ("left", "right"):
        place, ends = civic.side(name, X, (-2.72, 5.5))
        with s.at(place):
            curtain_wall(s, ends, 5)
    place, ends = civic.side("back", X, Y)
    with s.at(place):
        civic.pierced_wall(s, ends, (BASE - 0.01, HIGH), looks.CREAM, back(s))
        coolers(s)
    roof(s)
    things.plant(s, -3.4, -5.2, BASE, 1.3)
    things.plant(s, 3.4, -5.2, BASE, 1.2)
