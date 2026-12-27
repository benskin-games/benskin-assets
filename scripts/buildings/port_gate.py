"""The gate of the port: a wide roof over two lanes, a booth, two barriers and two sliding gates."""

import math

from . import civic, fittings, looks, roofs, signs, things, works
from .port_parts import BLACK, LETTERS, RED, WHITE, YELLOW, beam, floodlight, striped
from .solid import mixed, moved

HIGH, HALF = 5.4, 8.5
BLUE = works.BRIGHT_BLUE
WALL = (mixed(wall_cream=0.74, ripe_plantain=0.10, laterite_dust=0.16), "plaster")
FOOT = (mixed(cloth_blue=0.66, sky_day=0.12, charcoal=0.22), "plaster")


def islands(s):
    for x in (-7.9, 0, 7.9):
        w = 1.35 if x == 0 else 1.0
        s.box((x - w, x + w), (-5.2, 5.2), (0.0, 0.215), looks.CEMENT, 0, 0.02, 2)
        for way in (-1, 1):
            count = 9
            for i in range(count):
                y = -4.75 + 9.5 * i / count
                s.box(
                    sorted((x + way * (w - 0.10), x + way * (w + 0.02))),
                    (y + 0.01, y + 9.5 / count - 0.01),
                    (0.0, 0.235),
                    (YELLOW, BLACK)[i % 2],
                    0,
                    0.012,
                )
            s.box((x - w - 0.02, x + w + 0.02), sorted((way * 4.76, way * 5.24)), (0.0, 0.24), YELLOW, 0, 0.02)
            works.bollard(s, x, way * 4.45, 0.21)
            y = way * 3.4
            s.box((x - 0.21, x + 0.21), (y - 0.21, y + 0.21), (0.2, HIGH + 0.05), BLUE, 0, 0.03)
            striped(s, (x - 0.30, x + 0.30), (y - 0.30, y + 0.30), (0.215, 1.10), 5, flat=True)
            for e in (-1, 1):
                beam(s, (x + e * 0.2, y, HIGH - 1.0), (x + e * 1.3, y, HIGH - 0.02), 0.14, 0.16, BLUE)
            for e in (-0.24, 0.24):
                s.box((x + e - 0.03, x + e + 0.03), (y - 0.26, y + 0.26), (HIGH - 0.2, HIGH + 0.02), BLUE, -9, 0)


def roof(s):
    long = HALF + 0.9
    for y in (-3.4, 3.4):
        beam(s, (-long, y, HIGH + 0.04), (long, y, HIGH + 0.04), 0.30, 0.07, BLUE)
        beam(s, (-long, y, HIGH + 0.22), (long, y, HIGH + 0.22), 0.08, 0.30, BLUE)
        beam(s, (-long, y, HIGH + 0.40), (long, y, HIGH + 0.40), 0.30, 0.07, BLUE)
        for i in range(8):
            a, q = -HALF - 0.6 + (2 * HALF + 1.2) * i / 8, (2 * HALF + 1.2) / 8
            s.tube(
                [(a + 0.08, y, HIGH + 0.62), (a + q / 2, y, HIGH + 0.93), (a + q - 0.08, y, HIGH + 0.62)],
                0.035,
                WHITE,
                0,
                7,
            )
    for i in range(9):
        x = -HALF - 0.6 + (2 * HALF + 1.2) * i / 8
        beam(s, (x, -5.5, HIGH + 0.62), (x, 5.5, HIGH + 0.55), 0.14, 0.24, WHITE)
    for i in range(6):
        y = -5.0 + 2.0 * i
        z = HIGH + 0.94 - 0.0255 * (y + 5.6)
        beam(s, (-HALF - 0.95, y, z), (HALF + 0.95, y, z), 0.07, 0.10, WHITE)
    slope = roofs.Slope((-HALF - 1.0, HALF + 1.0), (5.6, HIGH + 0.80), (-5.6, HIGH + 1.09))
    roofs.sheets(
        s, slope, 1.0, 2, 0.25, 0.022, 4, look=[looks.ZINC, looks.ZINC, looks.ZINC, looks.RED_SHEET], by_chance=True
    )
    roofs.nails(s, slope, (0.4, slope.long - 0.5), 0.7)
    for y, z in ((-5.66, HIGH + 0.98), (5.66, HIGH + 0.76)):
        s.box((-HALF - 1.04, HALF + 1.04), (y - 0.05, y + 0.05), (z - 0.62, z + 0.28), WHITE, 0, 0.012)
        s.box((-HALF - 1.05, HALF + 1.05), (y - 0.065, y + 0.065), (z - 0.62, z - 0.50), BLUE, 0, 0.01)
    for x in (-HALF - 1.05, HALF + 1.05):
        s.box((x - 0.04, x + 0.04), (-5.6, 5.6), (HIGH + 0.38, HIGH + 1.05), WHITE, -4, 0.012)
    for x in (-5.6, -2.3, 2.3, 5.6):
        fittings.tube_lamp(s, x, 0.0, HIGH + 0.42, 1.2)


def names(s):
    with s.at(moved(y=-5.76)):
        s.box((-4.7, 4.7), (-0.05, 0.05), (HIGH + 1.36, HIGH + 2.68), FOOT, 0, 0.015)
        for z in (HIGH + 1.36, HIGH + 2.61):
            s.box((-4.72, 4.72), (-0.07, 0.07), (z, z + 0.07), WHITE, 0, 0.008)
        signs.words(s, "PORT AUTONOME", 0, HIGH + 2.02, 0.82, LETTERS, -0.05, 0.03, 8.4)
        for x in (-3.6, 0, 3.6):
            s.box((x - 0.04, x + 0.04), (0.05, 0.13), (HIGH + 0.9, HIGH + 2.6), looks.IRON, 0, 0)
            beam(s, (x, 0.12, HIGH + 2.4), (x, 1.5, HIGH + 1.05), 0.05, 0.05, looks.IRON, soft=0.008)
        for x, text, look in ((-3.95, "ENTRÉE", (looks.GREEN[0], "steel")), (3.95, "SORTIE", RED)):
            s.box((x - 1.3, x + 1.3), (-0.02, 0.06), (HIGH + 0.50, HIGH + 1.12), look, 0, 0.012)
            signs.words(s, text, x, HIGH + 0.81, 0.36, LETTERS, -0.02, 0.012, 2.2)
    for x in (-6.8, 6.8):
        floodlight(s, x, -5.5, HIGH + 0.2, 0, 1.4)


def booth(s, y):
    """The booth of the guards, glazed on all sides, with a counter to each lane."""
    a, d, low, top = 0.95, 1.35, 0.2, 2.75
    sides = {
        "front": [civic.panes(0, 1.25, 1.35, 1.05, BLUE, 2)],
        "back": [civic.door(0, low + 0.02, 0.85, 2.05, BLUE, looks.WHITE_PAINT, 0.5, simple=True)],
        "left": [civic.panes(0, 1.25, 1.7, 1.05, BLUE, 3)],
        "right": [civic.panes(0, 1.25, 1.7, 1.05, BLUE, 3)],
    }
    civic.hull(s, (-a, a), (y - d, y + d), (low, top), WALL, sides, FOOT, 1.05)
    for way in (-1, 1):
        s.box(sorted((way * a, way * (a + 0.28))), (y - 0.8, y + 0.8), (1.14, 1.20), looks.CEMENT, 0, 0.01)
    s.box((-a - 0.30, a + 0.30), (y - d - 0.35, y + d + 0.30), (top, top + 0.14), looks.CEMENT, 0, 0.03, 2)
    with s.at(moved(y=y - d)):
        s.box((-0.5, 0.5), (-0.02, 0.0), (2.42, 2.68), RED, 0, 0.005)
        signs.words(s, "GUÉRITE", 0, 2.55, 0.14, LETTERS, -0.02, 0.004, 0.8)
        things.lamp(s, 0.75, 2.45)


def barrier(s, way, up):
    """A post with a weight, and an arm in red and white that is down or up."""
    x, y = way * 1.05, -2.55
    s.box((x - 0.17, x + 0.17), (y - 0.22, y + 0.22), (0.21, 1.12), RED, 0, 0.02)
    s.box((x - 0.19, x + 0.19), (y - 0.24, y + 0.24), (1.12, 1.17), WHITE, 0, 0.01)
    s.box((x - 0.10, x + 0.10), (y - 0.235, y - 0.215), (0.75, 0.95), YELLOW, 0, 0)
    s.tube([(x, y - 0.35, 1.02), (x, y, 1.02)], 0.05, looks.IRON, 0, 10)
    with s.at(moved(x, y - 0.27, 1.02, turn=0 if way > 0 else math.pi)), s.at(moved(roll=-up)):
        for i in range(8):
            a = 0.05 + 0.706 * i
            s.box((a, a + 0.706), (-0.03, 0.03), (-0.065, 0.065), WHITE if i % 2 else RED, 0, 0)
        s.box((-0.95, 0.05), (-0.03, 0.03), (-0.05, 0.05), looks.IRON, 0, 0)
        s.box((-0.95, -0.50), (-0.10, 0.10), (-0.16, 0.16), BLACK, 0, 0.015)
        side = -1 if way > 0 else 1
        with s.at(moved(3.5, side * 0.03, 0, turn=0 if way > 0 else math.pi)), s.at(moved(tilt=math.pi / 2)):
            s.turned([(0.20, 0.0), (0.20, 0.012)], WHITE, 0, 18)
            s.turned([(0.17, 0.010), (0.17, 0.018)], RED, 0, 18)
            s.box((-0.12, 0.12), (-0.03, 0.03), (0.016, 0.022), WHITE, 0, 0)


def sliding_gate(s, way):
    """One of the two gates of bars, half open on its rail."""
    a, b = sorted((way * 8.6, way * 13.2))
    y = 4.9
    for z in (0.22, 1.2, 2.2):
        beam(s, (a, y, z), (b, y, z), 0.07, 0.09, BLUE, soft=0.01)
    for x in (a + 0.04, b - 0.04, (a + b) / 2):
        beam(s, (x, y, 0.18), (x, y, 2.25), 0.08, 0.08, BLUE, (1, 0, 0), 0.01)
    beam(s, (a, y, 0.3), (b, y, 1.15), 0.05, 0.05, BLUE, soft=0.008)
    count = 34
    for i in range(count + 1):
        x = a + 0.12 + (b - a - 0.24) * i / count
        s.tube([(x, y, 0.24), (x, y, 2.30), (x, y, 2.42)], 0.015, BLUE, 0, 5, 0.004)
    for x in (a + 0.6, b - 0.6):
        with s.at(moved(x, y, 0.10, tilt=math.pi / 2)):
            s.turned([(0.10, -0.03), (0.08, 0.0), (0.10, 0.03)], looks.IRON, 0, 14)
    s.box((a, b), (y - 0.03, y + 0.03), (0.0, 0.022), looks.RUSTY, 0, 0)
    x = (a + b) / 2
    s.box((x - 0.55, x + 0.55), (y - 0.06, y - 0.045), (1.35, 1.85), looks.WHITE_BOARD, 0, 0.004)
    with s.at(moved(y=y - 0.06)):
        signs.words(s, "ACCÈS\nINTERDIT", x, 1.52, 0.14, (looks.RED[0], "coat"), 0.0, 0.004, 0.9)


def build(s):
    with s.at(moved(y=0.11)):
        islands(s)
        roof(s)
        names(s)
        booth(s, -0.4)
        barrier(s, 1, 0.0)
        barrier(s, -1, 1.18)
        for way in (-1, 1):
            sliding_gate(s, way)
