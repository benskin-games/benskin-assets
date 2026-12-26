"""Two warehouses of sheet steel: one with a dock for lorries, and one with a high sliding door in its gable."""

import math

from . import civic, fittings, looks, roofs, signs, things, works
from .solid import moved

LONG = works.Hall((-12, 12), (-4.6, 6.8), 6.4, 1.7, 1.25, 0.45)
DOCK = (-10.2, 10.6, -7.0, 1.1)
GATES = (-7.4, -0.2, 7.4)


def dock(s):
    """The platform where lorries unload, with its yellow edge, old tyres and steps."""
    a, b, y, top = DOCK
    count = 7
    for i in range(count):
        p, q = (a + (b - a) * (i + e) / count for e in (0, 1))
        s.box(
            (p + 0.004, q - 0.004), (y, LONG.y[0] + 0.02), (0.05, top), looks.CEMENT, s.random.uniform(-6, 4), 0.02, 2
        )
        s.box(
            (p + 0.01, q - 0.01),
            (y - 0.035, y + 0.10),
            (top - 0.13, top + 0.018),
            works.YELLOW,
            s.random.uniform(-10, 4),
            0.01,
        )
    x = a + 1.2
    while x < b - 0.5:
        works.tyre(s, x, y - 0.10, 0.62)
        s.tube([(x, y - 0.03, 0.80), (x, y - 0.03, 0.98)], 0.012, looks.IRON, 0, 5)
        x += 2.3
    for i in range(4):
        high = top * (4 - i) / 5
        s.box((a - 0.32 * (i + 1), a - 0.32 * i), (y + 0.1, y + 1.5), (0.05, high), looks.CEMENT, -5 * i, 0.018, 2)
    works.rail(s, [(a - 1.2, y + 1.55, 0.14), (a + 0.02, y + 1.55, top)], every=0.7)
    works.rail(s, [(b - 0.08, y + 0.15, top), (b - 0.08, LONG.y[0] - 0.12, top)])


def canopy(s):
    """The roof over the dock, on beams that rest on posts."""
    y = LONG.y[0]
    slope = roofs.Slope((-11.2, 11.2), (y - 2.8, 4.75), (y - 0.02, 5.35))
    roofs.sheets(s, slope, 1.0, 1, 0.25, 0.022, 3, look=works.SHEETS, by_chance=True)
    for along in (0.3, 1.45, 2.55):
        ends = [slope.at(e, along, -0.06) for e in (-11.1, 11.1)]
        roofs.beam(s, *ends, slope.up.cross(ends[1] - ends[0]).normalized(), slope.up, 0.03, 0.05, works.STEEL)
    for i in range(9):
        x = -10.7 + 21.4 * i / 8
        s.loft(
            [
                [(x - 0.035, u, v), (x + 0.035, u, v), (x + 0.035, u, v + 0.15), (x - 0.035, u, v + 0.15)]
                for u, v in ((y - 2.72, 4.52), (y - 0.03, 5.10))
            ],
            works.BLUE,
        )
        s.tube([(x, y - 0.06, 4.35), (x, y - 1.35, 4.82)], 0.028, works.BLUE, -5, 6)
    s.box((-11.1, 11.1), (y - 2.55, y - 2.43), (4.43, 4.56), works.BLUE, 0, 0.006)
    for x in (-10.8, -3.8, 3.8, 10.8):
        foot = DOCK[3] if DOCK[0] < x < DOCK[1] else 0.1
        s.box((x - 0.065, x + 0.065), (y - 2.555, y - 2.425), (foot, 4.45), works.BLUE, 0, 0.012)
        s.box((x - 0.15, x + 0.15), (y - 2.64, y - 2.34), (foot, foot + 0.025), looks.IRON, 0, 0.004)
        s.box((x - 0.072, x + 0.072), (y - 2.562, y - 2.418), (foot + 0.03, foot + 0.9), works.YELLOW, 0, 0.012)
    for x in (-7.4, -0.2, 7.4):
        with s.at(moved(0, y - 1.3, 4.86)):
            fittings.tube_lamp(s, x, 0, 0)


def pallet(s, x, y, z, w=1.2, deep=1.0):
    """A pallet of old boards."""
    for i in range(3):
        d = y + (deep / 2 - 0.05) * (i - 1)
        s.box((x - w / 2, x + w / 2), (d - 0.045, d + 0.045), (z, z + 0.095), looks.OLD_WOOD, -8, 0.004)
    for i in range(7):
        e = x - w / 2 + 0.06 + (w - 0.12) * i / 6
        s.box(
            (e - 0.06, e + 0.06),
            (y - deep / 2, y + deep / 2),
            (z + 0.095, z + 0.12),
            looks.PALE_WOOD,
            s.random.uniform(-14, 8),
            0.003,
        )


def sacks(s, x, y, z, rows):
    """Full sacks that lie crosswise on a pallet."""
    pallet(s, x, y, z)
    for j in range(rows):
        for i in range(5):
            if j == rows - 1 and i > 2:
                continue
            a, b = ((x - 0.38 + 0.38 * i, y - 0.24) if i < 3 else (x - 0.29 + 0.58 * (i - 3), y + 0.28))[0:2]
            turn = (0.0 if i < 3 else math.pi / 2) + s.random.uniform(-0.08, 0.08)
            lying(s, a, b, z + 0.12 + 0.17 * j, 0.60 if i < 3 else 0.56, turn)


def lying(s, x, y, z, long, turn):
    """A sack that lies down: flat below, full above, thin at its two sewn ends."""
    with s.at(moved(x, y, z, turn=turn)):
        rows = []
        for t in (-1.0, -0.93, -0.72, -0.3, 0.3, 0.72, 0.93, 1.0):
            full = (1 - abs(t) ** 5) ** 0.5
            w, h = 0.13 + 0.06 * full, 0.02 + 0.165 * full
            rows.append(
                [
                    (
                        w * math.cos(q) * (0.94 if math.sin(q) < 0 else 1),
                        long / 2 * t,
                        0.085 + h / 2 * math.sin(q) * (1.0 if math.sin(q) > 0 else 0.98),
                    )
                    for q in (2 * math.pi * k / 12 for k in range(12))
                ]
            )
        s.loft(rows, looks.SACK, s.random.uniform(-14, 6))


def build(s):
    works.slab(s, (-12.4, 12.4), (-7.6, 7.2), high=0.12)
    y = LONG.y[0]
    found = {
        "front": [
            *(works.shut_gate(x, 1.13, 3.2, 3.2) for x in GATES),
            civic.door(3.8, 1.13, 1.0, 2.1, works.BRIGHT_BLUE, works.STEEL),
            *(works.louvre(x, 5.55, 1.9, 0.5) for x in (-9.6, -4.4, 4.4, 9.6)),
        ],
        "back": [works.louvre(x, 4.9, 1.8, 0.7) for x in (-9, -3, 3, 9)],
        "left": [works.louvre(-e, 4.9, 1.6, 0.7) for e in (-1.5, 3.5)],
        "right": [works.louvre(e, 4.9, 1.6, 0.7) for e in (-1.5, 3.5)],
    }
    works.hall(s, LONG, works.SHEET_WALL, found, 4)
    dock(s)
    canopy(s)
    with s.at(moved(y=y - 0.05)):
        for i, x in enumerate(GATES):
            signs.sign_small(s, x - 2.05, 2.6, 0.5, 0.6, looks.WHITE_BOARD, str(i + 1), looks.BLUE)
        for x in (-9.65, 1.75, 9.65):
            things.lamp(s, x, 4.0)
        signs.sign_small(s, 5.05, 2.35, 0.75, 0.5, looks.YELLOW, "INTERDIT\nDE FUMER", looks.DARK)
    sacks(s, -4.6, y - 0.95, 1.12, 4)
    sacks(s, 5.4, y - 0.95, 1.12, 3)
    pallet(s, 10.0, y - 0.8, 1.12)
    for i in range(5):
        pallet(s, 11.4 + 0.02 * (i % 2), y - 1.0, 0.13 + 0.122 * i)
    with s.at(moved(2.3, y - 0.8, 1.12, turn=0.3)):
        trolley(s)
    for x in (-11.4 - 0.35, 10.95, 11.75):
        works.bollard(s, x, -7.2)
    for x, d in ((-6, 0.5), (0, 0.9), (6, 0.5)):
        works.turbine(s, x, LONG.ridge - d - 0.6, LONG.top - (d + 0.6) * LONG.pitch + 0.08, 0.27)


def trolley(s):
    """A hand truck with two wheels."""
    for e in (-0.2, 0.2):
        s.tube([(e, 0.02, 0.12), (e, 0.22, 1.05), (e * 0.8, 0.34, 1.22)], 0.018, works.BRIGHT_BLUE, 0, 7)
        s.tube([(e * 1.35 - 0.03, 0.1, 0.13), (e * 1.35 + 0.03, 0.1, 0.13)], 0.125, looks.RUBBER, 0, 14, 0.01)
    for t in (0.2, 0.5, 0.8):
        s.tube(
            [(-0.2, 0.02 + 0.2 * t, 0.12 + 0.93 * t), (0.2, 0.02 + 0.2 * t, 0.12 + 0.93 * t)],
            0.013,
            works.BRIGHT_BLUE,
            0,
            6,
        )
    s.box((-0.22, 0.22), (-0.22, 0.03), (0.02, 0.035), looks.IRON, 0, 0.003)
