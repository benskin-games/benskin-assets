"""The hospital: four floors behind open galleries, a tower of stairs with a clock, and a roof that cars drive under."""

import math

from . import civic, fittings, grand, looks, openings, signs, things, two_storey, works
from .grand import BLUE_FOOT, BLUE_WOOD, GREEN_SIGN, WHITE_WALL
from .solid import moved

WIDE, DEEP, GALLERY = 19.0, 6.0, 2.0
FLOORS, BASE, STEP = 4, 0.6, 3.4
TOP = BASE + FLOORS * STEP
EDGE, TOWER, TOWER_TOP = -DEEP - GALLERY, -DEEP - GALLERY - 0.7, TOP + 3.6
BAY, FIRST = 3.70, 4.15
CLOTHS = (looks.PALE_CLOTH, looks.YELLOW_CLOTH, looks.WAX_PRINT, looks.RED_CLOTH, looks.GREEN_CLOTH, looks.PALE_CLOTH)
# The middle of the house in the plan above, and in the file of the game.
MIDDLE = 4.1


def bays():
    """Each bay of the galleries: its side, its number, and its two ends."""
    for way in (-1, 1):
        for i in range(4):
            a, b = sorted((way * (FIRST + BAY * i), way * (FIRST + BAY * (i + 1))))
            yield way, i, a, b


def fronts(s):
    found = []
    for _, i, a, b in bays():
        middle = (a + b) / 2
        for f in range(FLOORS):
            z = BASE + STEP * f
            leaf = BLUE_WOOD if f else looks.WHITE_PAINT
            cloth = looks.PALE_CLOTH if s.random.random() < 0.3 else None
            found.append(civic.door(middle - 0.95, z, 1.1, 2.2, leaf, looks.WHITE_PAINT, simple=f > 0 or i != 1))
            window = civic.blades if f < 2 and (i + f) % 3 else civic.panes
            found.append(window(middle + 0.75, z + 1.05, 1.5, 1.2, BLUE_WOOD, barred=f == 0, cloth=cloth))
    return found


def backs(s):
    found, ends = [], {"left": [], "right": []}
    for f in range(FLOORS):
        z = BASE + STEP * f + 1.05
        for i in range(10):
            x = -WIDE + 3.8 * (i + 0.5)
            if i in (4, 5):
                found.append(civic.pierced(x, z - 0.2, 1.8, 1.8, 4, 4))
            else:
                cloth = looks.GREEN_CLOTH if s.random.random() < 0.15 else None
                found.append(civic.panes(x, z, 1.6, 1.25, BLUE_WOOD, 2, barred=f == 0, cloth=cloth))
        for name in ends:
            ends[name] += [civic.panes(y, z, 1.25, 1.25, BLUE_WOOD, 2, barred=f == 0) for y in (-3.4, 0.0, 3.4)]
    return {"back": found, **ends}


def galleries(s):
    """The open corridors in front of the rooms, where families wait, cook and dry their washing."""
    for way in (-1, 1):
        a, b = sorted((way * 3.95, way * (WIDE + 0.15)))
        for f in range(1, FLOORS + 1):
            z = BASE + STEP * f
            for i in range(4):
                c, d = a + (b - a) * i / 4, a + (b - a) * (i + 1) / 4
                s.box((c, d - 0.006), (EDGE, -DEEP + 0.1), (z - 0.28, z), looks.CEMENT, 0, 0.025, 2)
            s.box((a + 0.05, b - 0.05), (EDGE + 0.02, EDGE + 0.12), (z - 0.36, z - 0.27), looks.CEMENT, -14, 0.01)
        for i in range(5):
            x = way * (FIRST + BAY * i)
            fittings.post(s, x, EDGE + 0.24, (BASE - 0.02, TOP - 0.02), 0.17, WHITE_WALL, BLUE_FOOT, 1.0, False)
    for way, i, a, b in bays():
        for f in range(FLOORS):
            z = BASE + STEP * f
            fittings.tube_lamp(s, (a + b) / 2, -DEEP - 1.0, z + STEP - 0.28)
            if f:
                parapet(s, a + 0.18, b - 0.18, z, BLUE_FOOT if (i + f) % 4 else WHITE_WALL)
            if f and (i * 3 + f * 5 + (way > 0)) % 7 < 3:
                washing(s, a + 0.5, z + 1.0, 2 + (i + f) % 2)
        if i in (0, 2):
            fittings.bench(s, (a + b) / 2 - 0.1, -DEEP - 0.55, BASE, 2.0)
    with s.at(moved(y=-DEEP)):
        for way, i, a, b in bays():
            for f in range(FLOORS):
                z = BASE + STEP * f
                if (i + 2 * f + (way > 0)) % 4 == 0:
                    fittings.cooler(s, (a + b) / 2 + 0.75, z + 2.42, 1.9)
                if f == 0 or (i + f) % 3 == 0:
                    number = f"{f}{i + 1 + 4 * (way > 0):02d}"
                    signs.sign_small(s, (a + b) / 2 - 0.12, z + 1.75, 0.34, 0.24, looks.WHITE, number, looks.BLUE)
            if i == 1:
                fittings.papers(s, (a + b) / 2 - 1.72, BASE + 1.3, 3)
        for x, z in ((-16.9, 7.7), (-9.7, 4.6), (7.6, 11.1)):
            things.fallen_plaster(s, x, z, 0.35, 0.5)


def parapet(s, a, b, z, look):
    y = EDGE + 0.10
    s.box((a, b), (y, y + 0.15), (z - 0.02, z + 0.62), look, 0, 0.018, 2)
    s.tube([(a - 0.03, y + 0.08, z + 0.98), (b + 0.03, y + 0.08, z + 0.98)], 0.03, looks.IRON, 0, 8)
    for i in range(1, 4):
        x = a + (b - a) * i / 4
        s.tube([(x, y + 0.08, z + 0.6), (x, y + 0.08, z + 0.98)], 0.018, looks.IRON, 0, 6)


def washing(s, x, z, count):
    """Cloths that hang over the rail, each a little longer in front than behind."""
    y = EDGE + 0.18
    for i in range(count):
        a, w, long = x + 0.86 * i, s.random.uniform(0.55, 0.78), s.random.uniform(0.55, 0.85)
        look, rows = s.random.choice(CLOTHS), []
        for u in range(9):
            wave = 0.018 * math.sin(2.1 * u + i)
            line = [(-0.10 + wave, z - long), (-0.055 + wave, z - 0.2), (0.0, z + 0.024), (0.055, z - 0.2)]
            line.append((0.07 + wave, z - long * 0.6))
            line += [(p + 0.008, q - 0.008) for p, q in line[::-1]]
            rows.append([(a + w * u / 8, y + p, q) for p, q in line])
        s.loft(rows, look)


def tower(s):
    front = [civic.pierced(0, BASE + STEP * f + 0.55, 4.6, 2.1, 9, 4) for f in range(1, FLOORS)]
    front.append(civic.door(0, BASE, 4.2, 2.75, looks.STEEL_BLUE, looks.WHITE_PAINT, 1.35, 2, hall))
    sides = {"front": front}
    civic.hull(s, (-3.9, 3.9), (TOWER, -DEEP + 0.6), (BASE - 0.1, TOWER_TOP), WHITE_WALL, sides, BLUE_FOOT, BASE + 3.0)
    for way in (-1, 1):
        fittings.post(s, way * 3.6, TOWER - 0.12, (BASE - 0.02, TOWER_TOP + 0.3), 0.36, WHITE_WALL, cap=False)
    s.box((-4.3, 4.3), (TOWER - 0.55, -DEEP + 1.4), (TOWER_TOP - 0.05, TOWER_TOP + 0.28), looks.CEMENT, 0, 0.04, 2)
    fittings.cross(s, 0, TOWER, TOWER_TOP - 1.35, 2.3, GREEN_SIGN, WHITE_WALL, 0.16)
    # A half circle with the clock, as on many stations and hospitals of the colony.
    z = TOWER_TOP + 0.26
    half = [(3.4 * math.cos(math.pi * i / 28), z + 2.5 * math.sin(math.pi * i / 28)) for i in range(29)]
    s.plate(half, (TOWER + 0.25, TOWER + 0.75), BLUE_FOOT)
    grand.ribbon(s, half[::-1], 0.14, (TOWER + 0.14, TOWER + 0.86), WHITE_WALL)
    grand.clock(s, 0, TOWER + 0.24, z + 1.1, 0.86)
    with s.at(moved(y=TOWER)):
        for x, c in ((-2.9, 9.4), (2.75, 13.2), (-2.8, 16.6)):
            things.fallen_plaster(s, x, c, 0.5, 0.7)
        fittings.drain(s, 3.05, BASE, TOWER_TOP - 0.1, r=0.06)


def hall(s):
    """What the open doors show: a counter with a lamp, chairs that wait and a board of names."""
    openings.room(s, 0, BASE, 4.2, 2.75, 3.2, looks.INSIDE, civic.THICK, floor=looks.CEMENT)
    s.box((-1.5, 1.0), (2.3, 2.9), (BASE, BASE + 1.05), BLUE_WOOD, 0, 0.015)
    s.box((-1.58, 1.08), (2.22, 2.95), (BASE + 1.05, BASE + 1.11), looks.WOOD, 0, 0.012)
    signs.sign_small(s, -0.25, BASE + 1.75, 1.5, 0.5, looks.WHITE, "ACCUEIL", looks.BLUE)
    for i in range(4):
        with s.at(moved(1.75, 0.7 + 0.55 * i, BASE, turn=-math.pi / 2)):
            s.box((-0.22, 0.22), (-0.2, 0.2), (0.40, 0.44), looks.ORANGE, 0, 0.012)
            s.box((-0.22, 0.22), (0.17, 0.21), (0.46, 0.85), looks.ORANGE, 0, 0.012)
            for a in (-0.18, 0.18):
                s.box((a - 0.012, a + 0.012), (-0.18, 0.2), (0.0, 0.41), looks.IRON, 0, 0)
    fittings.tube_lamp(s, 0, 1.5, BASE + 2.7)


def canopy(s):
    """A thin roof on round posts. Its edge is blue, and the name of the house stands on it."""
    y0, y1 = TOWER - 6.2, TOWER + 0.1
    middle, half = (y0 + y1) / 2, (y1 - y0) / 2
    grand.slab(s, 5.4, half, 0.9, (BASE + 3.18, BASE + 3.74), BLUE_FOOT, y=middle, soft=0.09, steps=7)
    grand.slab(s, 5.1, half - 0.3, 0.7, (BASE + 3.72, BASE + 3.755), looks.CEMENT, y=middle, soft=0.01)
    with s.at(moved(y=y0 + 0.14)):
        # White on a blue board, because the dark openings of the tower stand behind the name.
        signs.words(s, "HÔPITAL", 0, BASE + 4.28, 0.80, looks.WHITE, 0.0, 0.10)
        s.box((-2.55, 2.55), (0.02, 0.07), (BASE + 3.80, BASE + 4.84), looks.BLUE, 0, 0.01)
        s.box((-2.7, 2.7), (-0.06, 0.06), (BASE + 3.72, BASE + 3.82), looks.IRON, 0, 0.008)
        for x in (-2.2, -0.75, 0.75, 2.2):
            s.tube([(x, 0.06, BASE + 4.2), (x, 0.75, BASE + 3.75)], 0.018, looks.IRON, 0, 5)
    for x in (-4.4, 4.4):
        for y in (y0 + 0.9, y0 + 4.3):
            with s.at(moved(x, y)):
                line = [(0.34, 0.0), (0.34, 0.5), (0.22, 0.56), (0.2, BASE + 3.0), (0.35, BASE + 3.22)]
                s.turned(line, WHITE_WALL, 0, 22)
                s.turned([(0.345, 0.12), (0.36, 0.15), (0.36, 0.33), (0.345, 0.36)], BLUE_FOOT, 0, 22)
    for x in (-2.4, 0.0, 2.4):
        for y in (y0 + 1.6, y0 + 3.9):
            fittings.tube_lamp(s, x, y, BASE + 3.18)
    front = -DEEP - GALLERY - 0.5
    fittings.step(s, 0, front, 7.2, BASE, 3)
    for way in (-1, 1):
        x = sorted((way * 3.75, way * 5.3))
        ramp = [(front + 0.02, 0.0), (front + 0.02, BASE - 0.015), (front - 4.7, 0.025), (front - 4.7, 0.0)]
        s.loft([[(e, y, z) for y, z in ramp] for e in x], looks.FLOOR)
        fittings.handrail(s, [(way * 5.42, front - 4.6, 0.02), (way * 5.42, front, BASE)], looks.IRON, 0.95, 1.5)
        grand.planter(s, sorted((way * 6.2, way * 16.0)), (front - 1.2, front - 0.25), leaves=11)


def roof(s):
    y = (EDGE - 0.1, DEEP + 0.15)
    fittings.terrace(s, (-WIDE - 0.2, WIDE + 0.2), y, TOP + 0.10, 0.40, WHITE_WALL, thick=0.2)
    for x, d in ((-14.0, 2.4), (-11.6, 2.4), (12.4, 2.0)):
        s.box((x - 1.05, x + 1.05), (d - 1.05, d + 1.05), (TOP + 0.08, TOP + 0.68), looks.CEMENT, 0, 0.02)
        fittings.tank(s, x, d, TOP + 0.68, 0.92, 1.6)
        s.tube(
            [(x + 1.1, d, TOP + 0.65), (x + 1.1, d, TOP + 0.14), (x + 1.1, 5.7, TOP + 0.14)], 0.025, looks.IRON, 0, 6
        )
    hut = [civic.door(-6.3, TOP + 0.1, 0.9, 1.95, BLUE_WOOD, simple=True)]
    civic.hull(s, (-8.0, -4.6), (1.0, 4.4), (TOP + 0.06, TOP + 2.3), WHITE_WALL, {"front": hut})
    s.box((-8.25, -4.35), (0.75, 4.65), (TOP + 2.28, TOP + 2.46), looks.CEMENT, 0, 0.02)
    two_storey.dish(s, 7.5, 1.5, TOP + 1.0, 0.8)
    s.tube([(7.5, 1.52, TOP + 0.05), (7.5, 1.52, TOP + 0.9)], 0.03, looks.IRON, 0, 7)
    y = TOWER + 2.6
    for i in range(7):
        z, r = TOWER_TOP + 0.27 + 0.62 * i, 0.055 - 0.005 * i
        s.tube([(0, y, z), (0, y, z + 0.618)], r, works.RED if i % 2 else works.WHITE, 0, 8)
    for i in range(3):
        q = 2 * math.pi * i / 3 + 0.3
        s.tube(
            [(1.3 * math.cos(q), y + 1.3 * math.sin(q), TOWER_TOP + 0.27), (0, y, TOWER_TOP + 3.0)],
            0.008,
            looks.IRON,
            0,
            4,
        )


def back(s):
    with s.at(moved(y=DEEP, turn=math.pi)):
        for f in range(1, FLOORS):
            for i in range(4):
                a, b = -WIDE + 9.5 * i, -WIDE + 9.5 * (i + 1)
                s.box(
                    (a + 0.01, b - 0.01),
                    (-0.045, 0.02),
                    (BASE + STEP * f - 0.18, BASE + STEP * f),
                    looks.CEMENT,
                    0,
                    0.012,
                )
        for x in (-11.4, -3.8, 3.8, 11.4):
            fittings.drain(s, x, 0.2, TOP, r=0.065)
        for x, f in ((-13.2, 1), (-9.4, 2), (9.6, 1), (5.8, 3), (13.2, 0), (16.9, 2), (-5.8, 3), (-16.8, 0)):
            fittings.cooler(s, x, BASE + STEP * f + 0.35, 0.3)
        for x, z in ((-15.2, 2.2), (-7.4, 7.6)):
            things.fallen_plaster(s, x, z, 0.6, 0.6)
        for i in range(4):
            things.meter(s, 1.2 + 0.42 * i, BASE + 0.9, 0.35)


def build(s):
    with s.at(moved(y=MIDDLE)):
        s.box((-WIDE - 0.6, WIDE + 0.6), (EDGE - 0.5, DEEP + 0.8), (0.0, BASE), grand.EARTH_FLOOR, 0, 0.03, 2)
        sides = {"front": fronts(s), **backs(s)}
        civic.hull(s, (-WIDE, WIDE), (-DEEP, DEEP), (BASE - 0.1, TOP), WHITE_WALL, sides, BLUE_FOOT, BASE + 1.05, 1)
        galleries(s)
        tower(s)
        canopy(s)
        back(s)
        roof(s)
