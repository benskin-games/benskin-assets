"""The covered market: a half circle of raw concrete with four floors of small shops behind open galleries."""

import math

from . import civic, container, fittings, furniture, goods, looks, openings, roofs, signs, things
from .solid import moved

BAYS, FLOORS, STEP, RADIUS, BASE, MIDDLE = 12, 4, 3.7, 13.0, 0.2, 6.9
TOP = BASE + FLOORS * STEP
HALF = math.pi / BAYS / 2
AWNINGS = (looks.RED_SHEET, looks.BLUE_PAINT, looks.YELLOW_PAINT, looks.GREEN_PAINT, looks.ZINC)
TRADES = (
    "TISSUS",
    "CHAUSSURES",
    "COUTURE",
    "PAGNES",
    "MARMITES",
    "TELEPHONES",
    "BOISSONS",
    "QUINCAILLERIE",
    "COIFFURE",
    "CAHIERS",
    "BIJOUX",
    "SACS",
)
WASHING = ((0.12, 0.7, 0.6, looks.RED_CLOTH), (0.40, 0.8, 0.75, looks.PALE_CLOTH), (0.70, 0.6, 0.7, looks.WAX_PRINT))
PAINTS = (looks.CREAM, looks.CEMENT, looks.CEMENT, looks.YELLOW_WALL, looks.BLUE_WALL, looks.CEMENT, looks.RUST_WALL)


def bay(i, half=0.0):
    """The place of a bay. In it the building's middle is the origin, and the bay looks towards -y."""
    return moved(y=MIDDLE, turn=-math.pi / 2 + 2 * HALF * (i + 0.5 + half))


def chord(r):
    """Half the width of a bay at this radius, and how far from the middle its flat side stands."""
    return r * math.sin(HALF), r * math.cos(HALF)


def deck(s, r, z, look, tone=0.0):
    """A floor in the shape of the building."""
    ring = [(r * math.cos(q), r * math.sin(q) + MIDDLE) for q in (math.pi + 2 * HALF * i for i in range(BAYS + 1))]
    s.loft([[(x, y, c) for x, y in ring] for c in z], look, tone)


def curved(s, i, r, z, look, thick=0.16, tone=0.0, round_=0.02, inset=0.0):
    """A straight piece of a ring in one bay."""
    half, out = chord(r)
    s.box((-half + inset, half - inset), (-out, -out + thick), z, look, tone, round_)


def shopfront(s, i, r, z, number):
    """The wall behind a gallery with a shop in it: open, shut, or with a window."""
    half, out = chord(r)
    kind = (i * 5 + number * 3 + i // 4) % 7
    look = PAINTS[(i + 2 * number) % 7]
    with s.at(moved(y=-out)):
        found, holes = [], []
        open_ = kind in (0, 3, 5) or (number == 0 and kind != 1)
        if open_:
            holes = [(-1.05, 1.05, z - 1, z + 2.35)]
        elif kind not in (1, 4):
            leaf = looks.WOOD if i % 2 else looks.STEEL_BLUE
            found = [
                civic.door(-0.72, z, 0.85, 2.1, leaf, looks.WOOD, simple=True),
                civic.blades(0.62, z + 1.0, 1.0, 1.1, barred=True, step=0.16),
            ]
        civic.pierced_wall(
            s, (-half + 0.02, half - 0.02), (z - 0.02, z + STEP - 0.28), look, found, more=holes, steps=1
        )
        if open_:
            open_shop(s, z, 2.1, i + number)
        elif not found:
            shut(s, z, 2.1)
        if number and s.random.random() < 0.12:
            fittings.cooler(s, 0.2, z + 2.55, 0.8)


def shut(s, z, w):
    """A rolled shutter that is down."""
    count, h = 14, 2.35
    outline = []
    for i in range(count):
        c = z + 0.06 + (h - 0.06) * i / count
        outline += [(-0.004, c), (-0.03, c + 0.05), (-0.03, c + 0.10)]
    s.loft(
        [[(e, y, c) for y, c in [*outline, (0.02, z + h), (0.02, z + 0.06)]] for e in (-w / 2, w / 2)], looks.SHUTTER
    )
    s.box((-w / 2 - 0.06, w / 2 + 0.06), (-0.20, 0.02), (z + h - 0.02, z + h + 0.24), looks.SHUTTER, -8, 0.02)
    for e in (-w / 2, w / 2):
        s.box((e - 0.04, e + 0.04), (-0.05, 0.03), (z, z + h), looks.SHUTTER, -18, 0)
    s.box((-0.03, 0.03), (-0.07, -0.02), (z + 0.01, z + 0.07), looks.YELLOW, 0, 0.005)


def open_shop(s, z, w, seed):
    """A shop with its shutter up. Shelves and cloths stand close to its door, as the shop is full."""
    openings.room(s, 0, z, w, 2.35, 0.85, looks.INSIDE, floor=looks.CEMENT)
    s.box((-w / 2, w / 2), (-0.20, 0.02), (z + 2.33, z + 2.59), looks.SHUTTER, -6, 0.02)
    for c in (0.35, 0.95, 1.55):
        s.box((-w / 2, w / 2), (0.62, 0.98), (z + c, z + c + 0.03), looks.PALE_WOOD, 0, 0)
        fittings.stock(s, (-w / 2 + 0.04, w / 2 - 0.02), 0.82, z + c + 0.03)
    if seed % 2:
        s.box((-w / 2 + 0.05, 0.25), (0.20, 0.55), (z, z + 0.85), looks.WOOD, 0, 0.01)
        container.folded(s, -0.35, 0.37, z + 0.85, 0.4, 0.26, 3)


def parapet(s, i, r, z, number):
    """What keeps people from falling: concrete, pierced blocks or a rail. Cloths hang over some of it."""
    half, out = chord(r)
    kind = (i * 3 + number * 5) % 4
    with s.at(moved(y=-out)):
        if kind == 1:
            s.box((-half + 0.16, half - 0.16), (0.02, 0.16), (z, z + 0.12), looks.CEMENT, 0, 0.01)
            civic.pierced(0, z + 0.12, 2 * half - 0.34, 0.55, 6, 1).draw(s)
        elif kind == 3:
            for j in range(12):
                e = (half - 0.22) * (2 * j / 11 - 1)
                s.tube([(e, 0.08, z - 0.01), (e, 0.08, z + 0.74)], 0.011, looks.IRON, 0, 4)
        else:
            look = PAINTS[(i * 2 + number) % 7]
            s.box((-half + 0.14, half - 0.14), (0.0, 0.14), (z, z + 0.72), look, 0, 0.02)
        s.box((-half + 0.12, half - 0.12), (-0.04, 0.18), (z + 0.72, z + 0.82), looks.CEMENT, 0, 0.02)
        if s.random.random() < 0.5:
            for e in (-0.8, 0.05, 0.75)[: s.random.choice((1, 2, 3))]:
                drape(s, e + s.random.uniform(-0.15, 0.15), z + 0.83)


def drape(s, x, z):
    """A cloth over the parapet."""
    w, low = s.random.uniform(0.35, 0.6), s.random.uniform(0.45, 0.85)
    line = [(0.21, -0.35), (0.20, 0.005), (0.07, 0.022), (-0.06, 0.005), (-0.075, -low * 0.5), (-0.07, -low)]
    rows = []
    for j in range(6):
        e = x - w / 2 + w * j / 5
        wave = 0.014 * math.sin(j * 2.1)
        skin = [(e, y - (0.012 + abs(wave)) * (n > 2) + wave * (n > 3), z + c) for n, (y, c) in enumerate(line)]
        rows.append(
            skin
            + [(a, b + 0.012, c - 0.012) if n < 4 else (a, b + 0.01, c) for n, (a, b, c) in list(enumerate(skin))[::-1]]
        )
    s.loft(rows, s.random.choice((looks.WAX_PRINT, looks.RED_CLOTH, looks.PALE_CLOTH, *container.CLOTHS[:3])))


def gallery(s, number):
    """One floor: its deck, the shops, the fins between the bays and the beam over them."""
    r, z = RADIUS - 0.35 * number, BASE + STEP * number
    if number:
        deck(s, r - 0.05, (z - 0.24, z), looks.FLOOR)
    for i in range(BAYS):
        with s.at(bay(i)):
            shopfront(s, i, r - 1.5, z, number)
            curved(
                s,
                i,
                r + 0.02,
                (z + STEP - 0.55, z + STEP + 0.012 * (number == 3)),
                looks.CEMENT,
                0.22,
                s.random.uniform(-4, 4),
                0.025,
                -0.012,
            )
            if number:
                parapet(s, i, r, z, number)
            if s.random.random() < 0.4:
                fittings.tube_lamp(s, 0, -r + 0.9, z + STEP - 0.27)
            if number:
                clutter(s, i, r, z)
    for i in range(BAYS + 1):
        # The outermost fins stand a little further in, in front of the wall at the back.
        with s.at(bay(i, -0.5 + (0.06 if i == 0 else -0.06 if i == BAYS else 0))):
            s.box(
                (-0.15, 0.15),
                (-r - 0.08, -r + 0.98),
                (z - 0.01, z + STEP - 0.02 + 0.03 * (number == 3)),
                looks.CEMENT,
                s.random.uniform(-5, 5),
                0.03,
            )


def clutter(s, i, r, z):
    kind = s.random.randrange(9)
    x = s.random.uniform(-0.9, 0.9)
    with s.at(moved(x, -r + 0.72, z)):
        if kind == 0:
            tray(s, 0, 0, 0, looks.BLUE, looks.ORANGE)
            tray(s, 0.02, 0.01, 0.24, looks.RED, looks.GREEN)
        elif kind == 1:
            things.bench(s, 0, 0.2, 0, 1.2)
        elif kind == 2:
            for j in range(3):
                s.box((-0.3, 0.25), (-0.2, 0.2), (0.32 * j, 0.32 * j + 0.31), looks.CARDBOARD, 6 * j - 6, 0.012)
        elif kind == 3:
            s.turned([(0.26, 0), (0.27, 0.3), (0.255, 0.32), (0.27, 0.6), (0.26, 0.86), (0.2, 0.87)], looks.BLUE, 0, 12)
        elif kind == 4:
            things.plant(s, 0, 0, 0, 1.0, 7)


def street_shops(s):
    """The shops of the ground floor under sheets of many colours, with their goods in front."""
    for i in range(BAYS):
        half, out = chord(RADIUS)
        with s.at(bay(i)):
            slope = roofs.Slope((-1.26, 1.26), (-out - 1.22, 2.50), (-out + 0.10, 2.93))
            roofs.sheets(s, slope, 0.84, 1, 0.17, 0.02, 3, look=AWNINGS[i % 5])
            for e in (-1.16, 1.16):
                s.tube([(e, -out - 1.10, 0.21), (e, -out - 1.10, 2.52)], 0.024, looks.IRON, 0, 6)
                s.tube([(e, -out - 1.16, 2.505), (e, -out + 0.08, 2.905)], 0.018, looks.IRON, 0, 5)
            s.tube([(-1.24, -out - 1.10, 2.50), (1.24, -out - 1.10, 2.50)], 0.018, looks.IRON, 0, 5)
            with s.at(moved(y=-out - 0.02)):
                board = (looks.WHITE_BOARD, looks.YELLOW_PAINT, looks.WHITE_BOARD, looks.BLUE_PAINT)[i % 4]
                s.box((-1.15, 1.15), (-0.05, 0.03), (3.02, 3.32), board, 0, 0.012)
                letters = (looks.RED, looks.DARK, looks.BLUE, looks.WHITE)[i % 4]
                signs.words(s, TRADES[i], 0, 3.17, 0.148, letters, -0.05, 0.004, 2.0)
            table(s, i, -out + 0.55)


def tray(s, x, y, z, look, fruit, w=0.5, deep=0.36):
    """An open box with a heap of fruit."""
    for way in (-1, 1):
        s.box(
            (x - w / 2, x + w / 2), sorted((y + way * deep / 2, y + way * (deep / 2 - 0.02))), (z, z + 0.22), look, 0, 0
        )
        ends = (y - deep / 2 + 0.02, y + deep / 2 - 0.02)
        s.box(sorted((x + way * w / 2, x + way * (w / 2 - 0.02))), ends, (z, z + 0.22), look, -6, 0)
    s.box(
        (x - w / 2 + 0.02, x + w / 2 - 0.02),
        (y - deep / 2 + 0.02, y + deep / 2 - 0.02),
        (z, z + 0.15),
        looks.DARK,
        0,
        0,
    )
    for i in range(4):
        for j in range(2):
            goods.fruit(
                s, x + 0.105 * (i - 1.5), y + 0.13 * (j - 0.5), z + 0.13 + 0.03 * ((i + j) % 2), 0.066, fruit, 5
            )


def table(s, i, y):
    """Goods in the gallery in front of a shop."""
    z = BASE + 0.02
    side = -0.72 if i % 2 else 0.72
    s.box((side - 0.62, side + 0.62), (y - 0.32, y + 0.32), (z + 0.66, z + 0.71), looks.PALE_WOOD, 0, 0.006)
    for a in (-0.55, 0.55):
        for b in (-0.26, 0.26):
            s.box(
                (side + a - 0.025, side + a + 0.025), (y + b - 0.025, y + b + 0.025), (z, z + 0.665), looks.WOOD, 0, 0
            )
    top = z + 0.71
    kind = i % 4
    if kind == 0:
        for a in (-0.42, -0.02, 0.38):
            container.folded(s, side + a, y, top, 0.32, 0.36, 3)
    elif kind == 1:
        for a, look in ((-0.38, looks.BLUE), (0.02, looks.RED), (0.42, looks.WHITE)):
            with s.at(moved(side + a, y, top)):
                s.turned([(0.10, 0), (0.19, 0.10), (0.20, 0.10), (0.17, 0.07), (0.05, 0.08)], look, 0, 12)
                s.turned([(0.16, 0.06), (0.09, 0.15), (0.02, 0.18)], looks.ORANGE, 0, 9)
    elif kind == 2:
        for a in range(6):
            for b in range(2):
                s.box(
                    (side - 0.56 + 0.19 * a, side - 0.40 + 0.19 * a),
                    (y - 0.26 + 0.27 * b, y - 0.02 + 0.27 * b),
                    (top, top + 0.09),
                    s.random.choice((looks.DARK, looks.RED, looks.WHITE, looks.CARDBOARD)),
                    0,
                    0.012,
                )
    else:
        for a in (-0.32, 0.28):
            tray(s, side + a, y, top, looks.PALE_WOOD, looks.ORANGE if a < 0 else looks.GREEN)
    if i % 3 == 0:
        goods.sack(s, -side, y - 0.1, z, turn=0.3)
        goods.sack(s, -side + 0.42, y, z, turn=-0.2)
    elif i % 3 == 1:
        tray(s, -side, y, z, looks.GREEN, looks.YELLOW)


def back(s):
    """The flat side: windows in each floor, a stair tower with pierced blocks, and two gates for the lorries."""
    with s.at(moved(y=MIDDLE, turn=math.pi)):
        for f in range(FLOORS):
            r, z = RADIUS - 0.35 * f - 0.6, BASE + STEP * f
            for way in (-1, 1):
                ends = sorted((way * 2.45, way * r))
                found = []
                if f == 0:
                    gate = (way * 7.5 - 1.4, way * 7.5 + 1.4, 0, z + 2.7)
                    found = [civic.blades(way * e, z + 1.5, 1.1, 0.9, barred=True) for e in (4.4, 10.6)]
                else:
                    gate = None
                    found = [civic.blades(way * e, z + 1.0, 1.4, 1.25, step=0.16) for e in (3.9, 6.2, 8.5, 10.6)]
                across = (z - 0.005, z + STEP - 0.01)
                look = looks.RUST_WALL if f == 0 else looks.CREAM
                civic.pierced_wall(s, ends, across, look, found, more=[gate] if gate else [], steps=1)
                if gate:
                    openings.room(s, way * 7.5, z, 2.8, 2.7)
                    openings.roller(s, way * 7.5, z, 2.74, 2.66)
                s.box(ends, (-0.06, 0.03), (z + STEP - 0.42, z + STEP - 0.03), looks.CEMENT, 0, 0.02)
                if f:
                    if f < 3:
                        fittings.cooler(s, way * 5.05, z + 1.5, 1.2)
                    if (f + way) % 2 and f > 1:
                        fittings.cooler(s, way * 9.5, z + 1.2, 1.0)
                if (f + (way > 0)) % 3 == 0:
                    things.fallen_plaster(s, way * 9.2, z + 0.55, 0.7, 0.4)
        for way in (-1, 1):
            fittings.drain(s, way * 11.3, BASE, TOP, r=0.07)
            fittings.drain(s, way * 2.75, BASE, TOP, r=0.07)
        tower = [civic.pierced(0, BASE + STEP * f + 1.75, 2.4, 1.7, 5, 4) for f in range(1, FLOORS)]
        tower.append(civic.door(0, BASE, 1.7, 2.3, looks.STEEL_GREEN, looks.STEEL_GREEN, leaves=2, simple=True))
        with s.at(moved(y=-0.48)):
            civic.pierced_wall(s, (-2.5, 2.5), (BASE - 0.01, TOP + 0.3), looks.CEMENT, tower)
            signs.sign_small(s, 1.55, 1.7, 0.6, 0.5, looks.WHITE, "ESCALIER\nFERME\nA 19 H", looks.RED)
        for x in (-2.44, 2.44):
            s.box((x - 0.05, x + 0.05), (-0.33, 0.2), (BASE - 0.005, TOP + 0.29), looks.CEMENT, -4, 0)
        s.box((-2.6, 2.6), (-0.52, 0.3), (TOP + 0.29, TOP + 0.40), looks.CEMENT, 0, 0.02)
        things.meter(s, 3.0, 1.5, 0.5)


def roof(s):
    deck(s, RADIUS - 1.05, (TOP - 0.24, TOP + 0.005), looks.FLOOR)
    # The name of the market stands on the edge.
    r = RADIUS - 0.35 * 3
    text = "MARCHÉ CENTRAL"
    for i, letter in enumerate(text):
        if letter != " ":
            angle = 0.105 * (i - (len(text) - 1) / 2)
            with s.at(moved(y=MIDDLE, turn=angle)):
                s.box((-0.03, 0.03), (-r + 0.10, -r + 0.16), (TOP - 0.02, TOP + 0.9), looks.IRON, 0, 0)
                signs.words(s, letter, 0, TOP + 0.72, 0.95, looks.RED, -r + 0.10, 0.07)
    # The round hut of the stairs and its tanks.
    wall, top = 5.2, TOP + 2.3
    for i in range(8):
        half = math.pi / 16
        with s.at(moved(y=MIDDLE - 0.4, turn=-math.pi / 2 + 2 * half * (i + 0.5))):
            w, out = wall * math.sin(half), wall * math.cos(half)
            with s.at(moved(y=-out)):
                one = (
                    civic.door(0, TOP + 0.01, 0.9, 1.95, looks.STEEL_BLUE, looks.STEEL_BLUE, simple=True)
                    if i == 5
                    else civic.pierced(0, TOP + 1.1, 1.3, 0.75, 4, 2)
                )
                civic.pierced_wall(s, (-w, w), (TOP, top), looks.CREAM if i % 3 else looks.CEMENT, [one])
    s.box((-5.15, 5.15), (MIDDLE - 0.45, MIDDLE - 0.3), (TOP, top), looks.CREAM, 0, 0.01)
    ring = [math.pi + math.pi * i / 8 for i in range(9)]
    for r, low, high, look in ((5.7, top - 0.01, top + 0.30, looks.CEMENT), (5.5, top + 0.29, top + 0.35, looks.FLOOR)):
        s.loft([[(r * math.cos(q), r * math.sin(q) + MIDDLE - 0.35, z) for q in ring] for z in (low, high)], look)
    for x, y in ((-6.9, -1.9), (6.9, -1.9), (-8.6, -1.6)):
        s.box(
            (x - 0.75, x + 0.75), (MIDDLE + y - 0.75, MIDDLE + y + 0.75), (TOP, TOP + 0.12), looks.GREY_BLOCK, 0, 0.02
        )
        fittings.tank(s, x, MIDDLE + y, TOP + 0.12, 0.72, 1.35, looks.BLUE if x > 0 else looks.RUBBER, 16)
    things.washing(s, (6.0, MIDDLE - 6.5, TOP + 1.6), (8.6, MIDDLE - 4.0, TOP + 1.6), WASHING)
    for x, y in ((6.0, 6.5), (8.6, 4.0)):
        s.tube([(x, MIDDLE - y, TOP), (x, MIDDLE - y, TOP + 1.65)], 0.03, looks.IRON, 0, 7)
    for x, y in ((-3.0, -8.0), (-1.4, -8.2)):
        with s.at(moved(x, MIDDLE + y, TOP)):
            fittings.cooler(s, 0, 0.1, 0.05)
    furniture.block(s, 7.6, MIDDLE - 3.2, TOP + 0.004, 0.4)


def build(s):
    deck(s, RADIUS + 1.0, (0.0, BASE + 0.02), looks.FLOOR)
    for number in range(FLOORS):
        gallery(s, number)
    street_shops(s)
    back(s)
    roof(s)
