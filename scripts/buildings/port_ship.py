"""The cargo ship at the quay, 77 m long: its hull, its holds with containers, two cranes and the house at the stern.

The bow is at -x. The model starts 2.4 m under the water.
"""

import math
import random

from mathutils import Vector

from . import fittings, looks, signs, works
from .port_goods import ROPE
from .port_parts import (
    BLACK,
    BOXES,
    LETTERS,
    LINES,
    RED,
    STEEL,
    WHITE,
    YELLOW,
    beam,
    container,
    floodlight,
    stairs,
    striped,
)
from .solid import mixed, moved

WATER, SIDE, HALF, BEAM = 2.4, 7.4, 37.0, 6.4
DECK = SIDE - 1.05
MIDDLE = 1.39
HULL = (mixed(cloth_blue=0.34, charcoal=0.50, sky_night=0.16), "steel")
BOTTOM = (mixed(bike_red=0.42, laterite_wet=0.48, charcoal=0.10), "steel")
FLOOR = (mixed(foliage=0.52, charcoal=0.30, sheet_metal=0.18), "steel")
SHIP_WHITE = (mixed(wall_cream=0.84, sheet_metal=0.16), "steel")
FUNNEL = (mixed(ripe_plantain=0.74, laterite=0.26), "steel")
STORE = 2.65


def section(x):
    """Half the width at the top and at the bottom, the top, the keel and how far the bow leans out."""
    u = x / HALF
    if u < 0:
        full = min(1, max(0, 1 - max(0, (-u - 0.48) / 0.52) ** 2.1) ** 0.75)
        flat = max(0.0, 1 - max(0, (-u - 0.22) / 0.70) ** 1.6)
    else:
        full = 1 - 0.22 * max(0, (u - 0.62) / 0.38) ** 2
        flat = full * (1 - 0.55 * max(0, (u - 0.62) / 0.38) ** 1.4)
    wide, low = max(0.10, BEAM * full), max(0.07, BEAM * 0.90 * flat)
    top = SIDE + 2.5 * max(0, (-u - 0.45) / 0.55) ** 1.8 + 0.5 * max(0, (u - 0.7) / 0.3) ** 2
    keel = 0 if u < 0.80 else 1.9 * ((u - 0.80) / 0.20) ** 1.5
    return wide, low, top, keel, -2.8 * max(0, (-u - 0.80) / 0.20)


def lean(x, z):
    _, _, top, _, rake = section(x)
    return x + rake * max(0, (z - WATER) / (top - WATER))


def skin(x, z):
    """How far the side of the ship is from its middle, above the water."""
    wide, low, top, _, _ = section(x)
    share = max(0.0, min(1.0, (z - WATER - 0.16) / (top - 1.15 - WATER - 0.16)))
    return low + (wide - low) * (0.72 + 0.28 * (0.25 + 0.75 * share))


def hull(s):
    """The skin of the ship with its bulwark. Each strip along it has its own paint."""
    strips = (
        BOTTOM, BOTTOM, SHIP_WHITE, HULL, HULL, SHIP_WHITE, SHIP_WHITE, SHIP_WHITE, FLOOR, SHIP_WHITE, SHIP_WHITE,
        SHIP_WHITE, HULL, HULL, SHIP_WHITE, BOTTOM, BOTTOM, BOTTOM,
    )  # fmt: skip
    ends = [-HALF, -HALF + 0.3, -HALF + 0.6, -HALF + 1.6, HALF - 0.6, HALF]
    xs = sorted({*(-HALF + 2 * HALF * i / 44 for i in range(45)), *ends})
    rows = []
    for x in xs:
        wide, low, top, keel, _ = section(x)
        bilge = low + (wide - low) * 0.72
        half = [
            (low * 0.86, keel), (low + (wide - low) * 0.35, max(keel + 0.5, 1.1)), (bilge, WATER),
            (bilge + (wide - bilge) * 0.25, WATER + 0.16),
            (bilge + (wide - bilge) * 0.625, (WATER + 0.16 + top - 1.15) / 2),
            (wide, top - 1.15), (wide, top),
        ]  # fmt: skip
        inner = max(0.03, wide - 0.16)
        ring = [(-y, z) for y, z in half] + [(-inner, top), (-inner, top - 1.05), (inner, top - 1.05), (inner, top)]
        ring += [(y, z) for y, z in half[::-1]]
        rows.append([s.vert((lean(x, z), y, z)) for y, z in ring])
    count, new, faces = len(rows[0]), s.mesh.faces.new, []
    for j in range(count):
        k = (j + 1) % count
        faces.append([new((a[j], a[k], b[k], b[j])) for a, b in zip(rows, rows[1:])])
    caps = [new(rows[0]), new(rows[-1][::-1])]
    s.close([f for strip in faces for f in strip] + caps, HULL)
    for strip, look in zip(faces, strips):
        s.paint(strip, look)


def on_the_side(s, way, draw):
    """Bends what `draw` makes onto the hull: it draws at y = 0, x along the ship as one reads it."""
    before = set(s.mesh.verts)
    draw()
    for vert in s.mesh.verts:
        if vert not in before:
            p = s.matrix.inverted() @ vert.co
            x = p.x if way < 0 else -p.x
            y = skin(x, p.z) - p.y
            vert.co = s.matrix @ Vector((lean(x, p.z), way * y, p.z))


def side_things(s, way):
    """The name, the anchor, the marks for the depth, the seams of the plates and the bars that take the knocks."""

    def words(text, x, z, high, look=LETTERS, most=None):
        on_the_side(s, way, lambda: signs.words(s, text, x * -way, z, high, look, 0.0, 0.03, most))

    words("BON VOYAGE", -26.6, 6.15, 0.98, most=7.6)
    for i in range(5):
        words(str(3 + i), -34.0, WATER + 0.55 + 0.62 * i, 0.26)
        words(str(3 + i), 34.2, WATER + 0.55 + 0.62 * i, 0.26)
    for z, x0, x1, r in ((5.35, -20.0, 33.0, 0.09), (4.1, -14.0, 31.0, 0.06)):
        count = round((x1 - x0) / 2.6)
        line = [x0 + (x1 - x0) * i / count for i in range(count + 1)]
        s.tube([(x, way * (skin(x, z) + 0.02), z) for x in line], r, HULL, -14, 6)
    for i in range(15):
        x = -24.0 + 3.9 * i
        line = [(x, way * (skin(x, z) + 0.004), z) for z in (2.7, 3.6, 4.5, 5.4, 6.2)]
        s.tube(line, 0.022, HULL, 8, 4)
    # The anchor under its pipe, with the rust that runs down.
    x, z = -31.4, 6.7
    y = way * (skin(x, z) + 0.05)
    s.tube([(lean(x, z), y - way * 0.3, z + 0.1), (lean(x, z), y + way * 0.05, z)], 0.32, looks.RUSTY, 0, 14)
    a = lean(x, z)
    s.tube([(a, y + way * 0.10, z), (a, y + way * 0.02, z - 1.25)], 0.10, BLACK, 0, 8)
    for e in (-0.55, 0.55):
        s.tube(
            [(a, y + way * 0.05, z - 1.30), (a + e, y + way * 0.10, z - 1.12), (a + e * 1.1, y + way * 0.10, z - 0.72)],
            0.09,
            BLACK,
            0,
            7,
            0.04,
        )
    # Ports along the crew's deck, and holes for the water of the deck.
    for i in range(7):
        x = 10.0 + 1.9 * i
        c = way * skin(x, 5.95)
        s.tube([(x, c - way * 0.05, 5.95), (x, c + way * 0.045, 5.95)], 0.20, SHIP_WHITE, -8, 12)
        s.tube([(x, c - way * 0.05, 5.95), (x, c + way * 0.052, 5.95)], 0.145, looks.GLASS, 0, 12)
    for i in range(9):
        x = -20.5 + 5.6 * i
        s.box(
            (x - 0.35, x + 0.35),
            sorted((way * (section(x)[0] - 0.02), way * (section(x)[0] + 0.012))),
            (DECK + 0.06, DECK + 0.22),
            looks.DARK,
            0,
            0,
        )
    # Rail on the bulwark at the stern, and the ropes that hold the ship.
    line = [(x, way * (section(x)[0] - 0.08), section(x)[2] - 0.01) for x in (20, 24, 28, 32, 36.4)]
    fittings.handrail(s, line, SHIP_WHITE, 0.92, 2.0, (0.5, 1.0), 0.022)


def boxes(s):
    """The two holds: their white walls, their green covers, and what stands on them."""
    chance = random.Random(4)
    for hold, x in enumerate((-19.5, -3.5)):
        s.box((x - 6.9, x + 6.9), (-4.9, 4.9), (DECK, DECK + 1.15), SHIP_WHITE, -4, 0.03)
        for i in range(4):
            a = x - 6.75 + 3.4 * i
            s.box((a, a + 3.32), (-4.8, 4.8), (DECK + 1.15, DECK + 1.42), FLOOR, 3 - 2 * i, 0.03)
        for i in range(8):
            a = x - 6.6 + 1.88 * i
            for way in (-1, 1):
                s.box(
                    (a - 0.05, a + 0.05),
                    sorted((way * 4.89, way * 5.12)),
                    (DECK + 0.02, DECK + 1.1),
                    SHIP_WHITE,
                    -10,
                    0,
                )
        plan = ((3, 2, 3, 2), (2, 3, 1, 2))[hold]
        for row, y in enumerate((-4.92, -2.46, 0.0, 2.46)):
            for level in range(plan[row]):
                colour = chance.choice(list(BOXES))
                line = LINES.get(colour) if chance.random() < 0.8 else None
                seen = "lr"
                seen += "f" if row == 0 or plan[row - 1] <= level else ""
                seen += "b" if row == 3 or plan[row + 1] <= level else ""
                with s.at(moved(x - 6.09, y + 0.01, DECK + 1.44 + 2.6 * level)):
                    container(s, 12.19, colour, seen, line, roof=False, fine=False)
        for way in (-1, 1):
            for e in (-6.4, 6.4):
                beam(
                    s,
                    (x + e, way * 5.05, DECK + 1.3),
                    (x + e - e * 0.05, way * 4.95, DECK + 4.0),
                    0.03,
                    0.03,
                    looks.IRON,
                    soft=0.005,
                )


def deck_crane(s, x):
    """The yellow crane of the ship, with its cabin and its long arm at rest."""
    with s.at(moved(x)):
        z = DECK
        s.turned([(1.05, z), (0.95, z + 0.3), (0.85, z + 8.6), (1.25, z + 8.9), (1.25, z + 9.3)], YELLOW, 0, 20)
        for c in (z + 3.0, z + 6.0):
            s.turned([(0.94, c), (0.96, c + 0.02), (0.95, c + 0.12), (0.90, c + 0.14)], YELLOW, -12, 20)
        works.ladder(s, 0, -1.02, (z, z + 8.4), True, SHIP_WHITE)
        s.box((-1.0, 1.2), (-1.1, 1.1), (z + 9.3, z + 11.6), YELLOW, 0, 0.12, 3)
        s.box((-0.45, 0.45), (-0.7, 0.7), (z + 11.6, z + 13.3), YELLOW, -5, 0.10, 2)
        s.box((1.19, 1.23), (-0.8, 0.8), (z + 10.0, z + 11.2), looks.GLASS, 0, 0)
        for y in (-0.8, 0.0, 0.8):
            s.box((1.18, 1.26), (y - 0.04, y + 0.04), (z + 9.95, z + 11.25), YELLOW, -8, 0)
        a, b = Vector((0.9, 0, z + 9.8)), Vector((13.2, 0, z + 12.6))
        for way in (-1, 1):
            beam(s, a + Vector((0, way * 0.75, 0)), b + Vector((0, way * 0.22, 0)), 0.26, 0.40, YELLOW)
            s.tube([(0, way * 0.5, z + 13.2), b + Vector((0, way * 0.2, 0.15))], 0.03, looks.IRON, 0, 5)
        for i in range(8):
            t = (i + 0.5) / 8
            p, half = a.lerp(b, t), 0.75 - 0.53 * t
            beam(s, p - Vector((0, half, 0)), p + Vector((0, half, 0)), 0.12, 0.14, YELLOW)
        with s.at(moved(b.x, 0, b.z, tilt=math.pi / 2)):
            s.turned([(0.30, -0.12), (0.34, -0.1), (0.28, 0.0), (0.34, 0.1), (0.30, 0.12)], BLACK, 0, 14)
        s.tube([b, b - Vector((0, 0, 3.0))], 0.025, looks.IRON, 0, 5)
        with s.at(moved(b.x, 0, b.z - 3.2)):
            s.turned([(0.12, -0.4), (0.22, -0.2), (0.22, 0.2), (0.10, 0.35)], YELLOW, 0, 12)
            hook = [(0.16 * math.sin(q), 0, -0.62 - 0.16 * math.cos(q)) for q in (3.1, 2.2, 1.3, 0.4, -0.5, -1.4)]
            s.tube([(0, 0, -0.38), *hook], 0.045, looks.IRON, 0, 7, 0.02)
        floodlight(s, 0.2, -1.1, z + 9.0, 0, 1.4)


def round_corners(s, x, y, z, w, h):
    """A window of the ship in its rim, on a wall at y = 0."""
    s.box((x - w / 2 - 0.06, x + w / 2 + 0.06), (-0.035, 0.0), (z - 0.06, z + h + 0.06), SHIP_WHITE, -10, 0.02, 2)
    s.box((x - w / 2, x + w / 2), (-0.042, -0.02), (z, z + h), looks.GLASS, 0, 0)


def house(s):
    """Four floors for the crew, the bridge with its wings and the funnel."""
    x0, x1, z = 8.0, 19.5, DECK
    floors = ((x0, x1, 5.9), (x0 + 0.6, x1 - 0.4, 5.7), (x0 + 1.2, x1 - 1.2, 5.4), (x0 + 1.8, x1 - 2.4, 5.1))
    for level, (a, b, wide) in enumerate(floors):
        s.box((a, b), (-wide, wide), (z, z + STORE - 0.14), SHIP_WHITE, 0, 0.03)
        s.box((a - 0.35, b + 0.9), (-wide - 0.65, wide + 0.65), (z + STORE - 0.14, z + STORE), SHIP_WHITE, -6, 0.02)
        s.box((a - 0.30, b + 0.85), (-wide - 0.60, wide + 0.60), (z + STORE, z + STORE + 0.006), FLOOR, 0, 0)
        for way in (-1, 1):
            with s.at(moved((a + b) / 2, way * wide, turn=0 if way < 0 else math.pi)):
                for i in range(5):
                    x = -(b - a) / 2 + 1.2 + (b - a - 2.4) * i / 4
                    if i == 3:
                        s.box(
                            (x - 0.42, x + 0.42),
                            (-0.03, 0.0),
                            (z + 0.15, z + 2.1),
                            RED if level == 0 else SHIP_WHITE,
                            -12,
                            0.03,
                            2,
                        )
                        s.box((x + 0.24, x + 0.30), (-0.08, -0.03), (z + 0.95, z + 1.2), looks.IRON, 0, 0)
                    else:
                        round_corners(s, x, 0, z + 1.05, 0.68, 0.70)
                s.tube(
                    [(-(b - a) / 2 + 0.4, -0.05, z), (-(b - a) / 2 + 0.4, -0.05, z + STORE - 0.14)],
                    0.035,
                    SHIP_WHITE,
                    -12,
                    6,
                )
        up = z + STORE
        e = wide + 0.6
        points = [(b + 0.85, -e, up), (a - 0.3, -e, up), (a - 0.3, e, up), (b + 0.85, e, up), (b + 0.85, -e, up)]
        fittings.handrail(s, points, SHIP_WHITE, 1.0, 2.3, (0.5, 1.0), 0.022)
        with s.at(moved(a, turn=-math.pi / 2)):
            for i in range(5):
                round_corners(s, -wide + 1.0 + (2 * wide - 2.0) * i / 4, 0, z + 1.05, 0.68, 0.70)
        if level:
            stairs(s, (b - 1.6, wide + 0.60, z - STORE), (b - 3.4, wide + 0.60, z), 0.55, SHIP_WHITE)
        z += STORE
    bridge(s, x0, z)
    funnel(s, x1 - 1.9, z)
    s.box((x1 - 2.2, x1 + 0.6), (-5.2, -4.9), (z - 2 * STORE + 0.4, z - 2 * STORE + 0.42), STEEL, 0, 0)


def bridge(s, x0, z):
    a, b = x0 + 2.2, x0 + 6.4
    s.box((a, b), (-6.9, 6.9), (z, z + 2.5), SHIP_WHITE, 0, 0.03)
    with s.at(moved(a, turn=-math.pi / 2)):
        s.box((-6.65, 6.65), (-0.03, 0.0), (z + 1.10, z + 2.10), BLACK, 0, 0)
        for i in range(12):
            c = -6.6 + 1.1 * i
            s.box((c + 0.05, c + 1.05), (-0.045, -0.02), (z + 1.15, z + 2.05), looks.GLASS, 0, 0)
        s.box((-6.9, 6.9), (-0.30, 0.0), (z + 2.16, z + 2.26), SHIP_WHITE, -8, 0.01)
    for way in (-1, 1):
        with s.at(moved((a + b) / 2, way * 6.9, turn=0 if way < 0 else math.pi)):
            s.box((-1.75, 1.75), (-0.03, 0.0), (z + 1.10, z + 2.10), BLACK, 0, 0)
            for i in range(3):
                s.box((-1.7 + 1.15 * i, -0.6 + 1.15 * i), (-0.045, -0.02), (z + 1.15, z + 2.05), looks.GLASS, 0, 0)
            s.box((-0.6, 0.6), (-0.06, 0.0), (z + 0.30, z + 0.88), (looks.ORANGE[0], "steel"), 0, 0.01)
    s.box((x0 + 1.9, x0 + 6.7), (-7.1, 7.1), (z + 2.5, z + 2.66), SHIP_WHITE, 0, 0.03)
    top = z + 2.66
    c, d = x0 + 2.0, x0 + 6.6
    fittings.handrail(
        s, [(c, -7, top), (c, 7, top), (d, 7, top), (d, -7, top), (c, -7, top)], SHIP_WHITE, 1.0, 2.4, (0.5, 1.0), 0.022
    )
    m = x0 + 5.0
    beam(s, (m, 0, top), (m, 0, z + 7.4), 0.5, 0.5, SHIP_WHITE, (1, 0, 0))
    beam(s, (m, -1.6, z + 5.6), (m, 1.6, z + 5.6), 0.14, 0.14, SHIP_WHITE)
    s.box((m - 0.41, m - 0.19), (-1.1, 1.1), (z + 6.32, z + 6.48), WHITE, -10, 0.03)
    s.box((m - 0.32, m - 0.28), (-0.06, 0.06), (z + 6.1, z + 6.32), looks.IRON, 0, 0)
    works.ladder(s, m, -0.30, (top, z + 5.4), False, SHIP_WHITE, 0.4)
    for y, high in ((1.4, 7.6), (-1.4, 6.9)):
        s.tube([(m, y, z + 5.6), (m, y, z + high)], 0.028, SHIP_WHITE, 0, 6, 0.01)
    for y in (-4.6, 4.6):
        with s.at(moved(x0 + 4.2, y, top)):
            s.turned([(0.10, 0), (0.10, 0.5), (0.42, 0.55), (0.46, 0.85), (0.34, 1.15), (0.10, 1.28)], WHITE, 4, 16)


def funnel(s, x, z):
    """The chimney of the engine, with a black top and the wheel of the line."""
    rings = []
    for up, size in ((z - STORE, 1.0), (z + 2.2, 0.97), (z + 3.1, 0.96), (z + 3.9, 0.94)):
        turns = [2 * math.pi * j / 20 for j in range(20)]
        rings.append([(x + 1.55 * size * math.cos(q) + 0.10 * (up - z), 1.15 * size * math.sin(q), up) for q in turns])
    for low, high, look in zip(rings, rings[1:], (HULL, FUNNEL, HULL)):
        s.loft([low, high], look)
    for e in (-0.3, 0.45):
        s.tube([(x + e, 0, z + 3.8), (x + e + 0.15, 0, z + 4.6)], 0.2, BLACK, 0, 12)
    for way in (-1, 1):
        for r, look, out in ((0.62, FUNNEL, 0.03), (0.44, HULL, 0.05), (0.16, FUNNEL, 0.07)):
            y = way * (1.13 + out)
            s.tube([(x - 0.02, y - way * 0.2, z + 0.6), (x - 0.02, y, z + 0.6)], r, look, 0, 18)


def lifeboats(s):
    """An orange boat with a roof on each side of the stern, on its arms."""
    orange = (looks.ORANGE[0], "steel")
    for way in (-1, 1):
        with s.at(moved(21.1, way * 4.6, DECK + 2.6)):
            rings = []
            for x, wide in ((-2.3, 0.12), (-2.0, 0.50), (-1.5, 0.78), (0, 0.95), (1.5, 0.80), (2.0, 0.55), (2.3, 0.15)):
                turns = [2 * math.pi * j / 14 for j in range(14)]
                rings.append(
                    [(x, wide * math.cos(q), 0.62 * math.sin(q) * (1 if q > math.pi else 0.85)) for q in turns]
                )
            s.loft(rings, orange)
            s.box((-0.7, 0.5), (-0.45, 0.45), (0.40, 0.82), orange, -6, 0.08, 2)
            for y in (-0.455, 0.455):
                s.box((-0.5, 0.3), sorted((y, y * 1.03)), (0.58, 0.74), looks.GLASS, 0, 0)
            s.tube(
                [(-1.9, -way * 0.0 + way * 0.72, 0.0), (0, way * 0.96, 0.0), (1.9, way * 0.70, 0.0)], 0.03, ROPE, 0, 5
            )
            for x in (-1.2, 1.2):
                line = [(x, -way * 1.1, -2.6), (x, -way * 1.1, 0.5), (x, -way * 0.6, 1.15), (x, 0, 1.25)]
                for a, b in zip(line, line[1:]):
                    beam(s, a, b, 0.16, 0.16, SHIP_WHITE, (1, 0, 0))
                s.tube([(x, 0, 1.2), (x, 0, 0.5)], 0.02, looks.IRON, 0, 5)
                s.box((x - 0.1, x + 0.1), (-0.6, 0.6), (-0.72, -0.52), SHIP_WHITE, -8, 0.02)


def bow(s):
    """The winches for the anchors, the mast with its lamp, and bollards with rope."""
    for x in (-32.0, -29.8):
        floor = section(x)[2] - 1.05
        s.box((x - 0.6, x + 0.6), (-1.5, 1.5), (floor, floor + 0.18), BLACK, 0, 0.02)
        with s.at(moved(x, 0, floor + 0.75, tilt=math.pi / 2)):
            line = [(0.55, -1.1), (0.55, -1.0), (0.32, -0.98), (0.32, 0.98), (0.55, 1.0), (0.55, 1.1)]
            s.turned(line, works.OXIDE, 0, 18)
            for i in range(9):
                a = -0.9 + 0.2 * i
                s.turned([(0.31, a), (0.37, a + 0.04), (0.37, a + 0.14), (0.31, a + 0.18)], ROPE, 0, 14)
        s.box((x - 0.35, x + 0.35), (1.15, 1.45), (floor + 0.18, floor + 1.1), FLOOR, 0, 0.03)
    z = section(-33.8)[2] - 1.1
    s.tube([(-33.8, 0, z), (-33.8, 0, z + 5.9)], 0.13, SHIP_WHITE, 0, 12, 0.08)
    s.tube([(-33.8, -0.5, z + 5.0), (-33.8, 0.5, z + 5.0)], 0.05, SHIP_WHITE, -6, 8)
    floodlight(s, -33.8, -0.2, z + 5.3, math.pi / 2, 1.2)
    for x in (-27.8, 27.0, 33.0):
        for way in (-1, 1):
            floor = section(x)[2] - 1.05
            for e in (-0.28, 0.28):
                with s.at(moved(x + e, way * (section(x)[0] - 0.75), floor)):
                    s.turned([(0.13, 0), (0.13, 0.5), (0.17, 0.54), (0.17, 0.6), (0.05, 0.63)], BLACK, 0, 12)
            s.box(
                (x - 0.5, x + 0.5),
                sorted((way * (section(x)[0] - 0.95), way * (section(x)[0] - 0.55))),
                (floor, floor + 0.05),
                BLACK,
                0,
                0,
            )
    works.ladder(s, -26.2, 0.6, (DECK, DECK + 0.9), False, SHIP_WHITE, 0.4)


def stern(s):
    s.box((HALF - 0.02, HALF + 0.03), (-1.0, 1.0), (5.0, 5.8), SHIP_WHITE, 0, 0)
    with s.at(moved(HALF, turn=math.pi / 2)):
        signs.words(s, "BON VOYAGE", 0, 6.95, 0.62, LETTERS, 0.0, 0.03, 5.2)
        signs.words(s, "BIG WATA", 0, 6.2, 0.42, LETTERS, 0.0, 0.03, 3.4)
    striped(s, (HALF - 6.0, HALF - 4.2), (-0.8, 0.8), (DECK, DECK + 0.55), 6)


def build(s):
    with s.at(moved(x=MIDDLE)):
        hull(s)
        for way in (-1, 1):
            side_things(s, way)
        boxes(s)
        deck_crane(s, -27.6)
        deck_crane(s, -11.5)
        house(s)
        lifeboats(s)
        bow(s)
        stern(s)
