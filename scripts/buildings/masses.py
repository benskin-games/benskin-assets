"""What a concrete frame is made of: blocks, posts with their steel, slabs, and what builders leave behind."""

import math

from . import courses, looks
from .solid import moved

ROW, LONG = 0.20, 0.40


def blocks(s, across, z, holes=(), reach=None, through=0.0, look=looks.GREY_BLOCK):
    """Rows of concrete blocks with mortar between them, on a wall at y = 0.

    `reach` gives the ends of each row, for a wall that nobody finished. With `through`, the blocks are as deep
    as the wall and show on both sides. Without it, only their fronts are shapes, and a plain wall must stand
    behind them.
    """
    r = s.random
    for row in range(round((z[1] - z[0]) / ROW)):
        low, high = z[0] + ROW * row, z[0] + ROW * (row + 1)
        ends = reach(row) if reach else across
        if not ends:
            continue
        for left, right in courses.runs(ends, low, high, holes):
            a, b = left[0], right[0]
            if through:
                s.box((a + 0.004, b - 0.004), (0.012, through - 0.012), (low, high), looks.MORTAR_GREY, 0, 0)
            at = a - (LONG / 2 if row % 2 else 0) - 0.001
            while at < b - 0.03:
                c, d = max(at, a), min(at + LONG, b)
                if d - c > 0.05:
                    block(s, c, d, low, high, through, r, look)
                at += LONG


def block(s, a, b, low, high, through, r, look):
    out, joint, soft = r.uniform(0.0, 0.007), 0.005, 0.007

    def ring(y, less):
        side = joint + less
        corners = ((a + side, low + side), (b - side, low + side), (b - side, high - side), (a + side, high - side))
        return [(p + r.uniform(-0.002, 0.002), y, q + r.uniform(-0.002, 0.002)) for p, q in corners]

    front = [ring(-out - 0.004, soft), ring(-out + soft - 0.004, 0.0)]
    if through:
        s.loft([*front, ring(through - soft, 0.0), ring(through, soft)], look, r.uniform(-11, 9))
    else:
        s.loft([*front, ring(0.03, 0.0)], look, r.uniform(-11, 9))


def post(s, x, y, low, high, half=0.17, lifts=1):
    """A post, poured in one or more lifts that never meet quite in line."""
    for i in range(lifts):
        a, b = low + (high - low) * i / lifts, low + (high - low) * (i + 1) / lifts
        dx, dy, less = s.random.uniform(-0.006, 0.006), s.random.uniform(-0.006, 0.006), 0.004 * (i % 2)
        size = half - less
        s.box(
            (x + dx - size, x + dx + size), (y + dy - size, y + dy + size), (a, b), looks.CEMENT, 5 - 9 * (i % 2), 0.014
        )


def steel(s, x, y, low, high, half=0.12, ties=2, look=looks.RUSTY):
    """The four bars that wait for the next floor, held by ties. Rust has eaten into them."""
    r = s.random
    lean = r.uniform(-0.05, 0.05), r.uniform(-0.05, 0.05)
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        e, f = x + a * half, y + b * half
        bend = r.uniform(-0.05, 0.05), r.uniform(-0.05, 0.05)
        top = high - r.uniform(0.0, 0.16)
        middle = (e + lean[0] * 0.35, f + lean[1] * 0.35, low + (top - low) * 0.6)
        s.tube([(e, f, low - 0.02), middle, (e + lean[0] + bend[0], f + lean[1] + bend[1], top)], 0.0095, look, 0, 5)
    for i in range(ties):
        c = low + 0.14 + 0.20 * i
        q = half + 0.012
        for p0, p1 in (((-q, -q), (q, -q)), ((q, -q), (q, q)), ((q, q), (-q, q)), ((-q, q), (-q, -q))):
            s.tube([(x + p0[0], y + p0[1], c), (x + p1[0], y + p1[1], c)], 0.005, look, 0, 4)


def prop(s, x, y, low, high):
    """A trunk that holds the boards while the concrete dries, on a wedge."""
    lean = s.random.uniform(-0.04, 0.04)
    s.box((x - 0.09, x + 0.09), (y - 0.06, y + 0.06), (low, low + 0.035), looks.OLD_WOOD, 0, 0.004)
    s.tube(
        [(x, y, low + 0.03), (x + lean, y + lean * 0.6, (low + high) / 2), (x + 0.01, y, high)],
        0.042,
        looks.OLD_WOOD,
        0,
        8,
        0.034,
    )


def boards(s, x, y, z, long=2.6, count=7, turn=0.0):
    """Boards of the last formwork, in a loose stack."""
    for i in range(count):
        with s.at(moved(x, y, z + 0.032 * (i // 2), turn=turn + s.random.uniform(-0.05, 0.05))):
            b = (i % 2 - 0.5) * 0.23
            half = long / 2 * s.random.uniform(0.75, 1.0)
            s.box((-half, half), (b - 0.10, b + 0.10), (0.0, 0.028), looks.OLD_WOOD, 0, 0.003)


def heap(s, x, y, z, r, high, look, seed=1):
    """Sand or gravel that a truck or a bucket poured out."""
    n = 26
    rings = []
    for t, up in ((1.0, 0.0), (0.86, 0.10), (0.62, 0.42), (0.36, 0.76), (0.12, 0.97), (0.02, 1.0)):
        ring = []
        for i in range(n):
            a = 2 * math.pi * i / n
            q = r * t * (1 + 0.10 * math.sin(3 * a + seed) + 0.05 * math.sin(7 * a + 2 * seed))
            ring.append((x + q * math.cos(a), y + q * 0.85 * math.sin(a), z + high * up))
        rings.append(ring)
    s.loft(rings, look)


def ladder(s, a, b, rungs=11, wide=0.42):
    """A ladder that the builders nailed together. It leans from a to b and is wide along x or y."""
    level = math.hypot(b[0] - a[0], b[1] - a[1])
    turn = math.atan2(b[1] - a[1], b[0] - a[0]) - math.pi / 2
    with s.at(moved(*a, turn=turn, tilt=math.atan2(b[2] - a[2], level))):
        long = math.dist(a, b)
        for way in (-1, 1):
            s.tube([(way * wide / 2, 0, 0), (way * (wide / 2 - 0.02), long, 0)], 0.030, looks.OLD_WOOD, 0, 8)
        for i in range(rungs):
            c = long * (i + 0.6) / rungs
            tilt = s.random.uniform(-0.02, 0.02)
            s.box(
                (-wide / 2 - 0.06, wide / 2 + 0.06),
                (c + tilt - 0.028, c + tilt + 0.028),
                (0.026, 0.050),
                looks.WOOD,
                0,
                0.004,
            )


def stack(s, x, y, z, columns=4, rows=4, turn=0.0):
    """New blocks, piled up and ready. The top row is not full."""
    with s.at(moved(x, y, z, turn=turn)):
        for row in range(rows):
            for i in range(columns if row < rows - 1 else max(1, columns // 2)):
                a = (i - (columns - 1) / 2) * 0.215
                b, c = s.random.uniform(-0.012, 0.012), row * 0.202
                s.box((a - 0.10, a + 0.10), (b - 0.20, b + 0.20), (c, c + 0.198), looks.GREY_BLOCK, 0, 0.007)
                for e in (-0.095, 0.095):
                    top = c + 0.1985
                    s.box((a - 0.06, a + 0.06), (b + e - 0.065, b + e + 0.065), (top - 0.03, top), looks.DARK, 0, 0)
