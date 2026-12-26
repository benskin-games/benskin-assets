"""Walls made row by row, from boards or from earth bricks. In each function the wall stands at y = 0."""

from . import looks


def span(across, z, top):
    """Where a wall is at least as high as z: from its left to its right."""
    if top is None:
        return across
    line = [across[0] + (across[1] - across[0]) * i / 1500 for i in range(1501)]
    inside = [x for x in line if top(x) >= z]
    return (inside[0], inside[-1]) if inside else None


def runs(across, low, high, holes, top=None):
    """The free stretches of one row, each as its two ends, each end as x at its foot and at its head."""
    foot, head = span(across, low, top), span(across, high, top)
    if not head:
        return []
    ends, open_ = [], (foot[0], head[0])
    for a, b, c, d in sorted(holes):
        if c < high - 0.02 and d > low + 0.02:
            ends.append((open_, (a, a)))
            open_ = (b, b)
    ends.append((open_, (foot[1], head[1])))
    return [(a, b) for a, b in ends if b[1] - a[1] > 0.05]


def between(a, b, t):
    return tuple(p + (q - p) * t for p, q in zip(a, b))


def boards(s, across, z, look, holes=(), top=None, high=0.17, most=2.9):
    """Boards that lie one over the other, so that the rain runs off. Each ends where the next begins."""
    low, count = z[0], 0
    while low < (z[1] if top is None else max(top(x) for x in (*across, *top.bends))) - 0.05:
        head = low + high if top else min(low + high, z[1])
        for left, right in runs(across, low, head, holes, top):
            long = right[0] - left[0]
            first = most * s.random.uniform(0.45, 1.0)
            cuts = [0.0]
            while cuts[-1] * long + first < long - 0.3:
                cuts.append(cuts[-1] + first / long)
                first = most * s.random.uniform(0.8, 1.0)
            cuts.append(1.0)
            for t0, t1 in zip(cuts, cuts[1:]):
                board(s, between(left, right, t0), between(left, right, t1), low, head, look)
        low, count = low + high, count + 1


def board(s, a, b, low, high, look):
    gap, sag, out = 0.0025, s.random.uniform(-0.004, 0.004), s.random.uniform(0.0, 0.007)
    rings = []
    for t in (0.0, 0.35, 0.7, 1.0):
        foot, head = between(a, b, t)
        foot, head = foot + gap * (1 - 2 * t), head + gap * (1 - 2 * t)
        bow = sag * 4 * t * (1 - t)
        warp = out + s.random.uniform(-0.002, 0.002)
        under, over = low - 0.018 + bow, high + bow * 0.4
        rings.append(
            [
                (foot, -0.038 - warp, under + 0.004),
                (foot, -0.034 - warp, under),
                (foot, -0.016 - warp, under),
                (head, 0.002, over),
                (head, -0.014, over),
            ]
        )
    s.loft(rings, look, s.random.uniform(-9, 7))


def bricks(s, across, z, look, holes=(), top=None, high=0.165, long=0.33):
    """Earth bricks, each a little out of line, in mortar that lies deeper."""
    low, row = z[0], 0
    end = z[1] if top is None else max(top(x) for x in (*across, *top.bends))
    while low < end - 0.06:
        head = low + high if top else min(low + high, z[1])
        for left, right in runs(across, low, head, holes, top):
            at = min(left) - (long / 2 if row % 2 else 0)
            while at < max(right) - 0.03:
                ends = (max(at, left[0]), max(at, left[1])), (min(at + long, right[0]), min(at + long, right[1]))
                if ends[1][1] - ends[0][1] > 0.05:
                    brick(s, *ends, low, head, look)
                at += long
        low, row = low + high, row + 1


def brick(s, a, b, low, high, look):
    """One brick: its face is worn, so its edges are soft and its corners uneven."""
    out, joint = s.random.uniform(0.010, 0.026), 0.008
    soft = 0.012

    def ring(y, less):
        def off():
            return s.random.uniform(-0.004, 0.004)

        side = joint + less
        return [
            (a[0] + side + off(), y, low + side + off()),
            (b[0] - side + off(), y, low + side + off()),
            (b[1] - side + off(), y, high - side + off()),
            (a[1] + side + off(), y, high - side + off()),
        ]

    s.loft([ring(-out, soft), ring(-out + soft * 0.7, 0.0), ring(0.02, 0.0)], look, s.random.uniform(-13, 10))


def plank_leaf(s, w, h, look, ledges=(0.16, 0.84), planks=0.155):
    """A door or a shutter of upright planks. It hangs at x = 0 and reaches to x = w."""
    count, way = max(2, round(abs(w) / planks)), 1 if w > 0 else -1
    step = abs(w) / count
    for i in range(count):
        a, b = sorted((way * (step * i + 0.003), way * (step * (i + 1) - 0.002)))
        s.box((a, b), (-0.014, 0.012), (s.random.uniform(0, 0.012), h - s.random.uniform(0, 0.010)), look, 0, 0.003)
    for t in ledges:
        a, b = sorted((way * 0.02, way * (abs(w) - 0.02)))
        s.box((a, b), (-0.036, -0.014), (h * t - 0.05, h * t + 0.05), look, -8, 0.004)
        c, d = sorted((way * -0.01, way * min(0.30, abs(w) * 0.75)))
        s.box((c, d), (-0.041, -0.035), (h * t - 0.017, h * t + 0.017), looks.IRON, 0, 0.001)
        for e in (0.06, 0.15, 0.24):
            if e < abs(w) * 0.7:
                s.box(
                    (way * e - 0.007, way * e + 0.007), (-0.046, -0.040), (h * t - 0.007, h * t + 0.007), looks.IRON, 9
                )


def upright(s, across, z, look, holes=(), top=None, wide=0.17, thick=0.024):
    """Upright planks with thin gaps, side by side from across[0] to across[1]. `look` may be several, in turn."""
    ends = sorted({*across, *(e for h in holes for e in h[:2] if across[0] < e < across[1])})
    looks_ = look if isinstance(look, list) else [look]
    number = 0
    for a, b in zip(ends, ends[1:]):
        count = max(1, round((b - a) / wide))
        step = (b - a) / count
        for i in range(count):
            c, d = a + step * i + 0.0022, a + step * (i + 1) - 0.0022
            mid, high = (c + d) / 2, z[1] if top is None else min(top(a + step * i), top(a + step * (i + 1)))
            parts, low = [], z[0]
            for hole in sorted((h for h in holes if h[0] < mid < h[1]), key=lambda h: h[2]):
                parts.append((low, hole[2]))
                low = hole[3]
            parts.append((low, high))
            out = s.random.uniform(-0.004, 0.004)
            for e, f in parts:
                if f - e > 0.03:
                    s.box((c, d), (out, out + thick), (e, f), looks_[number % len(looks_)], 0, 0.004)
                    for g in (e + 0.05, f - 0.05):
                        s.box(
                            (mid - 0.006, mid + 0.006),
                            (out - 0.0025, out + 0.004),
                            (g - 0.006, g + 0.006),
                            looks.IRON,
                            0,
                            0,
                        )
            number += 1
