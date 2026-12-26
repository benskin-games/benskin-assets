"""Doors, windows and what hangs in front of them. In each function the wall stands at y = 0."""

import math

from . import looks
from .solid import moved


def frame(s, x, z, w, h, look, wide=0.07, out=0.035, back=0.11, foot=True):
    """A wooden frame inside a hole: x is its middle, z its foot."""
    a, b = x - w / 2, x + w / 2
    s.box((a, a + wide), (-out, back), (z, z + h), look, 2)
    s.box((b - wide, b), (-out, back), (z, z + h), look, -3)
    s.box((a + wide, b - wide), (-out, back), (z + h - wide, z + h), look)
    if foot:
        s.box((a + wide, b - wide), (-out, back), (z, z + wide), look, -4)


def sill(s, x, z, w):
    """A cement sill that slopes, with a lip where the rain drips."""
    a, b = x - w / 2 - 0.09, x + w / 2 + 0.09
    side = [
        (-0.13, z - 0.075),
        (-0.115, z - 0.095),
        (-0.085, z - 0.07),
        (0.03, z - 0.07),
        (0.03, z),
        (-0.10, z - 0.02),
        (-0.13, z - 0.035),
    ]
    s.loft([[(e, y, c) for y, c in side] for e in (a, b)], looks.CEMENT, 6)


def hood(s, x, z, w, deep=0.42):
    """A small cement roof over a window."""
    a, b = x - w / 2 - 0.16, x + w / 2 + 0.16
    s.box((a, b), (-deep, 0.04), (z, z + 0.075), looks.CEMENT, 4, 0.012, 2)


def louvres(s, x, z, w, h, count=9):
    """Glass blades one over the other, in clips, a little open."""
    a, b = x - w / 2, x + w / 2
    for e in (a + 0.018, b - 0.018):
        s.box((e - 0.016, e + 0.016), (0.03, 0.075), (z, z + h), looks.WHITE_IRON, -8)
    step = h / count
    for i in range(count):
        tilt = 0.42 if i % 4 else 0.62
        with s.at(moved(x, 0.05, z + step * (i + 0.5), tilt=-tilt)):
            s.box(
                (-w / 2 + 0.034, w / 2 - 0.034),
                (-0.003, 0.003),
                (-step * 0.62, step * 0.62),
                looks.GLASS,
                s.random.uniform(-6, 8),
                0,
            )


def bars(s, x, z, w, h, count=6, look=looks.WHITE_IRON, y=-0.055):
    """Bars against thieves: rods, two flat bands and a row of rings between them."""
    a, b = x - w / 2, x + w / 2
    low, high = z + h * 0.40, z + h * 0.40 + (w / count)
    for c in (z + 0.05, low, high, z + h - 0.05):
        s.box((a - 0.03, b + 0.03), (y - 0.006, y + 0.006), (c - 0.013, c + 0.013), look, 0, 0.002)
    for i in range(count + 1):
        e = a + (b - a) * i / count
        s.tube([(e, y - 0.012, z - 0.01), (e, y - 0.012, z + h + 0.01)], 0.0075, look, 3, 6)
    r = (high - low) / 2 - 0.014
    for i in range(count):
        cx, cz = a + (b - a) * (i + 0.5) / count, (low + high) / 2
        ring(s, cx, y, cz, r, 0.006, look)


def ring(s, x, y, z, r, thick, look, sides=12):
    """A closed ring that stands upright."""
    rows = []
    for i in range(sides):
        a = 2 * math.pi * i / sides
        rows.append(
            [
                s.vert((x + q * math.cos(a), y + d, z + q * math.sin(a)))
                for q, d in ((r - thick, 0), (r, -thick), (r + thick, 0), (r, thick))
            ]
        )
    new = s.mesh.faces.new
    faces = [
        new((rows[i][j], rows[i][(j + 1) % 4], rows[(i + 1) % sides][(j + 1) % 4], rows[(i + 1) % sides][j]))
        for i in range(sides)
        for j in range(4)
    ]
    s.close(faces, look)


def shutter(s, w, h, look, slats=13):
    """One leaf with slats. It stands on its hinge at x = 0 and reaches to w."""
    rim, deep = 0.065, 0.016
    a, b = sorted((0, w))
    s.box((a, a + rim), (-deep, deep), (0, h), look, 3, 0.005)
    s.box((b - rim, b), (-deep, deep), (0, h), look, -2, 0.005)
    for c in (0, h / 2 - rim / 2, h - rim):
        s.box((a + rim, b - rim), (-deep * 0.9, deep * 0.9), (c, c + rim), look, 1, 0.005)
    for low, high in ((rim, h / 2 - rim / 2), (h / 2 + rim / 2, h - rim)):
        count = slats // 2
        step = (high - low) / count
        for i in range(count):
            with s.at(moved(z=low + step * (i + 0.5), tilt=0.62)):
                s.box(
                    (a + rim, b - rim), (-0.004, 0.004), (-step * 0.66, step * 0.66), look, s.random.uniform(-9, 5), 0
                )
    for c in (h * 0.14, h * 0.84):
        s.tube([(0, -deep - 0.006, c - 0.04), (0, -deep - 0.006, c + 0.04)], 0.009, looks.IRON, 0, 6)
        s.box(
            (min(0, w * 0.35), max(0, w * 0.35)),
            (-deep - 0.006, -deep + 0.001),
            (c - 0.014, c + 0.014),
            looks.IRON,
            0,
            0.002,
        )


def leaf(s, w, h, look, panels=((0.07, 0.40), (0.47, 0.93)), handle=True):
    """One leaf of a door with raised panels. Its hinge is at x = 0 and it reaches to w."""
    a, b = sorted((0, w))
    s.box((a, b), (-0.02, 0.02), (0, h), look, 0, 0.005)
    rim = min(0.12, abs(w) * 0.2)
    for low, high in panels:
        x, z = (a + rim, b - rim), (h * low, h * high)
        for grow, out in ((0.0, 0.034), (0.045, 0.026)):
            for way in (-1, 1):
                s.box(
                    (x[0] + grow, x[1] - grow),
                    sorted((way * out, way * 0.015)),
                    (z[0] + grow, z[1] - grow),
                    look,
                    4 if grow else -9,
                    0.007,
                )
    if handle:
        e = w - math.copysign(0.065, w)
        s.box((e - 0.02, e + 0.02), (-0.028, -0.015), (h * 0.46, h * 0.46 + 0.17), looks.IRON, 6, 0.004)
        s.tube(
            [(e, -0.02, h * 0.52), (e, -0.07, h * 0.52), (e - math.copysign(0.10, w), -0.072, h * 0.515)],
            0.009,
            looks.IRON,
            10,
            7,
        )
    for c in (0.12, 0.5, 0.88):
        s.tube([(0, -0.026, h * c - 0.05), (0, -0.026, h * c + 0.05)], 0.011, looks.IRON, 0, 6)


def curtain(s, x, z, w, h, look, y=0.03, folds=7, drawn=1.0):
    """A cloth on a rod. It hangs in folds that get wider towards the floor. `drawn` is how much it covers."""
    a, count = x - w / 2, folds * 4
    s.tube([(a - 0.02, y, z + h), (a + w + 0.02, y, z + h)], 0.009, looks.IRON, 0, 6)
    rows = []
    phase = [s.random.uniform(0.7, 1.3) for _ in range(folds + 1)]
    for t in (1.0, 0.93, 0.72, 0.45, 0.2, 0.0):
        deep = 0.016 + 0.030 * (1 - t)
        wide = w * drawn * (1 + 0.03 * (1 - t))
        line = [
            (
                a + wide * i / count,
                y + deep * phase[i // 4] * math.sin(math.pi * i / 2 + 0.6 * (1 - t)),
                z + 0.02 + (h - 0.02) * t,
            )
            for i in range(count + 1)
        ]
        rows.append(line + [(p[0], p[1] + 0.006, p[2]) for p in line[::-1]])
    s.loft(rows, look)


def vent(s, x, z, w=0.60, h=0.22, count=4):
    """Pierced blocks high in the wall, that let the air through."""
    s.box((x - w / 2, x + w / 2), (0.06, 0.10), (z, z + h), looks.DARK, 0, 0)
    step = w / count
    for i in range(count + 1):
        e = x - w / 2 + step * i
        s.box((e - 0.016, e + 0.016), (-0.012, 0.09), (z - 0.016, z + h + 0.016), looks.CEMENT, 6, 0.005)
    for c in (z, z + h):
        s.box((x - w / 2, x + w / 2), (-0.010, 0.09), (c - 0.016, c + 0.016), looks.CEMENT, 3, 0.005)
    for i in range(count):
        e = x - w / 2 + step * (i + 0.5)
        for way in (-1, 1):
            with s.at(moved(e, 0.03, z + h / 2, roll=way * math.atan2(step, h))):
                s.box(
                    (-0.012, 0.012),
                    (-0.03, 0.05 + way * 0.004),
                    (-math.hypot(step, h) / 2, math.hypot(step, h) / 2),
                    looks.CEMENT,
                    1,
                    0.003,
                )


def roller(s, x, z, w, h, pitch=0.085):
    """A rolled shutter of steel slats, with its rails, its box and two padlocks."""
    a, b, count = x - w / 2, x + w / 2, round(h / pitch)
    outline = []
    for i in range(count):
        low = z + 0.05 + (h - 0.05) * i / count
        step = (h - 0.05) / count
        outline += [
            (0.0, low),
            (-0.020, low + step * 0.22),
            (-0.026, low + step * 0.5),
            (-0.020, low + step * 0.80),
            (0.0, low + step * 0.96),
        ]
    back = [(0.012, z + h), (0.012, z + 0.05)]
    s.loft([[(e, y, c) for y, c in outline + back] for e in (a, b)], looks.SHUTTER)
    s.box((a, b), (-0.035, 0.02), (z, z + 0.055), looks.SHUTTER, -14, 0.006)
    for e in (a, b):
        s.box((e - 0.04, e + 0.04), (-0.06, 0.03), (z, z + h), looks.SHUTTER, -18, 0.006)
    s.box((a - 0.06, b + 0.06), (-0.24, 0.02), (z + h - 0.01, z + h + 0.27), looks.SHUTTER, -8, 0.02, 2)
    for e in (a + 0.22, b - 0.22):
        s.box((e - 0.028, e + 0.028), (-0.075, -0.035), (z + 0.005, z + 0.055), looks.YELLOW, -10, 0.006)
        ring(s, e, -0.055, z + 0.065, 0.020, 0.005, looks.IRON, 10)


def room(s, x, z, w, h, deep=0.35, look=looks.DARK, thick=0.16, floor=None):
    """What stands behind a hole: a small room with its walls, or only the dark."""
    a, b, y0, y1 = x - w / 2 - 0.02, x + w / 2 + 0.02, thick - 0.01, thick + deep
    s.box((a - 0.02, b + 0.02), (y1, y1 + 0.02), (z - 0.04, z + h + 0.04), look, 0, 0)
    for c, d in ((a - 0.02, a), (b, b + 0.02)):
        s.box((c, d), (y0, y1), (z - 0.04, z + h + 0.04), look, -8, 0)
    s.box((a, b), (y0, y1), (z - 0.04, z - 0.002), floor or look, 0, 0)
    s.box((a, b), (y0, y1), (z + h, z + h + 0.04), look, -14, 0)


def hole(x, z, w, h):
    return (x - w / 2, x + w / 2, z, z + h)


def window(s, x, z, w, h, look=looks.WOOD, leaves=None, barred=True, cloth=None, roofed=False, open_=(3.0, 3.0)):
    """A whole window: the dark behind it, glass blades, a frame, a sill, bars, and leaves that stand open."""
    room(s, x, z, w, h)
    if cloth:
        curtain(s, x, z + 0.04, w - 0.04, h - 0.08, cloth, 0.13, 8, 0.62)
    louvres(s, x, z + 0.06, w - 0.12, h - 0.12, round((h - 0.12) / 0.105))
    frame(s, x, z, w, h, look, 0.06, 0.012)
    sill(s, x, z, w)
    if barred:
        bars(s, x, z, w, h, round(w / 0.15))
    if roofed:
        hood(s, x, z + h + 0.13, w)
    for way, angle in zip((-1, 1), open_):
        if leaves and angle:
            with s.at(moved(x + way * (w / 2 + 0.012), -0.035, z + 0.01, turn=way * angle)):
                shutter(s, -way * w / 2, h - 0.02, leaves)
