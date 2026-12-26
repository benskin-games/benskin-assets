"""What shops sell: tins, boxes, jars, bottles, sacks and fruit. Each thing stands on z."""

import math

from . import looks, signs
from .solid import moved

PRINTS = (looks.RED, looks.BLUE, looks.YELLOW, looks.GREEN, looks.WHITE, looks.ORANGE)


def tin(s, x, y, z, r=0.037, h=0.11, print_=looks.RED):
    """A tin with its two rims and a printed paper around it."""
    with s.at(moved(x, y, z)):
        s.turned(
            [(r, 0.0), (r, 0.006), (r * 0.965, 0.010), (r * 0.965, h - 0.010), (r, h - 0.006), (r, h)], looks.TIN, 0, 14
        )
        s.turned([(r * 0.98, 0.014), (r * 0.98, h - 0.014)], print_, 0, 11)
        s.turned(
            [(r * 0.988, h * 0.34), (r * 0.988, h * 0.62)], looks.WHITE if print_ != looks.WHITE else looks.RED, 0, 14
        )


def pack(s, x, y, z, w, deep, h, look, band=looks.WHITE):
    """A printed box with a pale field on its front."""
    s.box((x - w / 2, x + w / 2), (y - deep / 2, y + deep / 2), (z, z + h), look, 0, 0.003)
    front = y - deep / 2
    s.box((x - w * 0.38, x + w * 0.38), (front - 0.0015, front + 0.004), (z + h * 0.42, z + h * 0.80), band, 0, 0)
    s.box((x - w * 0.30, x + w * 0.30), (front - 0.0015, front + 0.004), (z + h * 0.16, z + h * 0.24), band, 0, 0)


def bottle(s, x, y, z, r=0.034, h=0.27, look=looks.YELLOW, cap=looks.RED, sides=14):
    with s.at(moved(x, y, z)):
        s.turned(
            [(r * 0.9, 0), (r, 0.008), (r, h * 0.60), (r * 0.9, h * 0.68), (r * 0.40, h * 0.86), (r * 0.38, h * 0.93)],
            look,
            0,
            sides,
        )
        s.turned([(r * 0.47, h * 0.91), (r * 0.47, h * 0.995), (r * 0.40, h)], cap, 0, min(sides, 10))
        s.turned([(r * 1.02, h * 0.18), (r * 1.02, h * 0.50)], looks.WHITE if look != looks.WHITE else cap, 0, sides)


def jar(s, x, y, z, look, r=0.10, h=0.25, lid=looks.RED):
    """A large jar with a screwed lid, for sweets."""
    with s.at(moved(x, y, z)):
        s.turned(
            [
                (r * 0.88, 0),
                (r * 0.97, 0.012),
                (r, h * 0.12),
                (r, h * 0.66),
                (r * 0.93, h * 0.78),
                (r * 0.76, h * 0.84),
                (r * 0.76, h * 0.87),
            ],
            look,
            0,
            20,
        )
        lids = [(r * 0.83, h * 0.86), (r * 0.85, h * 0.88), (r * 0.85, h * 0.98), (r * 0.80, h)]
        s.turned(lids, lid, 0, 20)
        for i in range(10):
            a = 2 * math.pi * i / 10
            with s.at(moved(r * 0.85 * math.cos(a), r * 0.85 * math.sin(a), h * 0.93, turn=a)):
                s.box((-0.002, 0.003), (-0.006, 0.006), (-h * 0.04, h * 0.04), lid, -10, 0)


def sack(s, x, y, z, r=0.21, h=0.60, turn=0.0, look=looks.SACK, text=None, print_=looks.BLUE):
    """A full sack that sags, tied or sewn at its top."""
    with s.at(moved(x, y, z, turn=turn)):
        rows = []
        shape = ((0.72, 0.62, 0.0), (0.97, 0.86, 0.05), (1.04, 0.95, 0.22), (1.0, 0.88, 0.50), (0.96, 0.74, 0.76))
        for wide, deep, up in (*shape, (0.90, 0.40, 0.91), (0.86, 0.06, 0.985), (0.84, 0.03, 1.0)):
            ring = []
            for i in range(20):
                a = 2 * math.pi * i / 20
                fold = 1 + 0.018 * math.sin(5 * a + 9 * up) + 0.012 * math.sin(3 * a - 14 * up)
                b, c = math.cos(a), math.sin(a)
                # Rather square than round.
                push = 1 / max(abs(b), abs(c)) ** 0.45
                ring.append((r * wide * fold * push * b, r * deep * fold * push * c, h * up))
            rows.append(ring)
        s.loft(rows, look)
        if text:
            deep = r * 0.885
            with s.at(moved(0, 0, 0)):
                signs.words(s, text, 0, h * 0.42, 0.085, print_, -deep, 0.008, r * 1.35)


def sachets(s, x, y, top, count=7, look=looks.RED):
    """A strip of small bags, cut off one by one, on its hook."""
    w, h = 0.062, 0.078
    for i in range(count):
        z, swing = top - h * (i + 1), 0.004 * math.sin(1.7 * i + 40 * x)
        outline = [
            (x - w / 2, z + 0.004),
            (x + w / 2, z + 0.004),
            (x + w / 2, z + h - 0.004),
            (x - w / 2, z + h - 0.004),
        ]
        rows = []
        for y_, grow in ((-0.009, 0.72), (-0.002, 0.98), (0.002, 0.98), (0.009, 0.72)):
            mid = z + h / 2
            rows.append([(x + (a - x) * grow, y + y_ + swing, mid + (c - mid) * grow) for a, c in outline])
        s.loft(rows, look)
        s.box(
            (x - 0.018, x + 0.018), (y - 0.0105 + swing, y - 0.004 + swing), (z + 0.026, z + 0.052), looks.WHITE, 0, 0
        )


def fruit(s, x, y, z, r, look, sides=10):
    """One round fruit. A stall with hundreds of them gives each fewer sides."""
    with s.at(moved(x, y, z + r)):
        rows = round(sides * 0.6)
        turns = [math.pi * i / rows for i in range(rows + 1)]
        s.turned(
            [(max(r * math.sin(a), r * 0.06), -r * math.cos(a)) for a in turns], look, s.random.uniform(-9, 9), sides
        )


def box_of_fruit(s, x, y, z, look, w=0.52, deep=0.36, turn=0.0, sides=10):
    """A wooden box of slats, heaped with fruit."""
    with s.at(moved(x, y, z, turn=turn)):
        for c in (0.0, 0.085, 0.17):
            for e in (-1, 1):
                b = e * (deep / 2 - 0.006)
                s.box((-w / 2, w / 2), (b - 0.006, b + 0.006), (c, c + 0.070), looks.PALE_WOOD, 0, 0.003)
                a = e * (w / 2 - 0.006)
                s.box(
                    (a - 0.006, a + 0.006),
                    (-deep / 2 + 0.013, deep / 2 - 0.013),
                    (c, c + 0.070),
                    looks.PALE_WOOD,
                    5,
                    0.003,
                )
        for a in (-1, 1):
            for b in (-1, 1):
                p, q = a * (w / 2 - 0.025), b * (deep / 2 - 0.025)
                s.box((p - 0.012, p + 0.012), (q - 0.012, q + 0.012), (0.0, 0.245), looks.PALE_WOOD, -6, 0.003)
        s.box(
            (-w / 2 + 0.012, w / 2 - 0.012), (-deep / 2 + 0.012, deep / 2 - 0.012), (0.0, 0.13), looks.PALE_WOOD, -30, 0
        )
        r = 0.040
        for level, (m, n) in enumerate(((6, 4), (5, 3), (3, 2))):
            for i in range(m * n):
                a = (i % m - (m - 1) / 2) * 2.02 * r + s.random.uniform(-0.004, 0.004)
                b = (i // m - (n - 1) / 2) * 2.02 * r + s.random.uniform(-0.004, 0.004)
                fruit(s, a, b, 0.13 + level * 1.45 * r, r * s.random.uniform(0.93, 1.05), look, sides)


def scale(s, x, y, z):
    """The scale of a shop: a round dial on a foot and a dish on top."""
    with s.at(moved(x, y, z)):
        s.box((-0.12, 0.12), (-0.10, 0.10), (0.0, 0.03), looks.RED_PAINT, 0, 0.010, 2)
        s.loft(
            [
                [(-a, -b, c), (a, -b, c), (a, b, c), (-a, b, c)]
                for a, b, c in ((0.105, 0.085, 0.03), (0.095, 0.045, 0.16), (0.055, 0.035, 0.25), (0.03, 0.03, 0.27))
            ],
            looks.RED_PAINT,
        )
        with s.at(moved(0, -0.052, 0.145, tilt=math.pi / 2 - 0.12)):
            s.turned([(0.082, -0.012), (0.086, 0.0), (0.082, 0.012), (0.074, 0.013)], looks.TIN, 0, 24)
            s.turned([(0.073, 0.0), (0.073, 0.0145)], looks.WHITE, 8, 24)
            s.box((-0.003, 0.003), (-0.01, 0.062), (0.014, 0.018), looks.RED, 0, 0)
        s.turned(
            [(0.05, 0.268), (0.06, 0.275), (0.14, 0.295), (0.155, 0.315), (0.150, 0.317), (0.05, 0.282)],
            looks.TIN,
            6,
            24,
        )


def shelf_of_goods(s, x, y, z, room, seed=0):
    """Goods in groups along a shelf from x[0] to x[1], none higher than `room`."""
    at, count = x[0] + 0.03, seed
    while at < x[1] - 0.12:
        kind, look = (count * 5 + seed) % 6, PRINTS[(count * 7 + 2 * seed) % 6]
        band = looks.YELLOW if look == looks.WHITE else looks.WHITE
        left = x[1] - at
        if kind == 0:
            many = min(4, int(left / 0.08))
            for i in range(many):
                for up in range(min(3, int(room / 0.112))):
                    if up < 2 or i % 2 == 0:
                        tin(s, at + 0.04 + 0.08 * i, y + s.random.uniform(-0.01, 0.01), z + 0.1105 * up, print_=look)
            at += 0.08 * many
        elif kind == 1:
            many = min(3, int(left / 0.12))
            for i in range(many):
                h = min(0.24, room - 0.02)
                pack(s, at + 0.06 + 0.118 * i, y + s.random.uniform(-0.02, 0.01), z, 0.105, 0.13, h, look, band)
            at += 0.12 * many
        elif kind == 2:
            many = min(4, int(left / 0.078))
            for i in range(many):
                cap = looks.RED if look != looks.RED else looks.YELLOW
                bottle(
                    s,
                    at + 0.04 + 0.077 * i,
                    y + s.random.uniform(-0.02, 0.02),
                    z,
                    h=min(0.28, room),
                    look=look,
                    cap=cap,
                )
            at += 0.08 * many
        elif kind == 3:
            many = min(2, int(left / 0.16))
            for i in range(many):
                for up in range(int(min(room, 0.30) / 0.062)):
                    pack(
                        s,
                        at + 0.08 + 0.155 * i,
                        y + s.random.uniform(-0.01, 0.01),
                        z + 0.061 * up,
                        0.145,
                        0.15,
                        0.06,
                        look,
                        band,
                    )
            at += 0.16 * many
        elif kind == 4 and left > 0.2:
            jar(s, at + 0.095, y, z, look, 0.085, min(0.22, room - 0.02), PRINTS[(count + 1) % 6])
            at += 0.19
        else:
            for i in range(min(2, int(left / 0.14))):
                pack(s, at + 0.07, y, z, 0.13, 0.18, min(0.19, room - 0.02), looks.CARDBOARD, look)
                at += 0.14
        at += 0.012 + s.random.uniform(0, 0.03)
        count += 1
