"""Walls of stones from the hill, as they hold up a terrace, and stairs of concrete."""

import math

from . import looks

STONES = (looks.GREY_STONE, looks.GREY_STONE, looks.PALE_STONE, looks.RED_STONE)


def rubble(s, across, z, holes=(), high=0.25, long=0.40):
    """Stones of all sizes in rough rows, in front of a wall at y = 0. No two joints are the same."""
    rows = max(1, round((z[1] - z[0]) / high))
    high = (z[1] - z[0]) / rows
    waves = [[s.random.uniform(0, 6.3) for _ in range(2)] for _ in range(rows + 1)]

    def line(row, x):
        """The height of the joint below this row."""
        if row in (0, rows):
            return z[0] + row * high
        a, b = waves[row]
        return z[0] + row * high + high * (0.13 * math.sin(2.1 * x + a) + 0.10 * math.sin(5.3 * x + b))

    for row in range(rows):
        middle = z[0] + (row + 0.5) * high
        for left, right in free(across, [h for h in holes if h[2] < middle < h[3]]):
            at, lean = left, 0.0
            while right - at > 0.03:
                end = at + long * s.random.uniform(0.62, 1.4)
                next_lean = s.random.uniform(-0.2, 0.2) * high
                if right - end < long * 0.45:
                    end, next_lean = right, 0.0
                stone(s, (at, lean), (end, next_lean), lambda x, r=row: (line(r, x), line(r + 1, x)))
                at, lean = end, next_lean


def free(across, holes):
    """The stretches of one row that no hole takes."""
    at, found = across[0], []
    for a, b, *_ in sorted(holes):
        found.append((at, a))
        at = b
    return [(a, b) for a, b in (*found, (at, across[1])) if b - a > 0.05]


def stone(s, left, right, rows):
    """One stone between two leaning joints. Its corners are cut, and its face is uneven."""
    joint, r = 0.012, s.random
    foot = [left[0] - left[1], right[0] - right[1]]
    head = [left[0] + left[1], right[0] + right[1]]
    corners = [(foot[0], rows(foot[0])[0]), (foot[1], rows(foot[1])[0])]
    corners += [(head[1], rows(head[1])[1]), (head[0], rows(head[0])[1])]
    outline = []
    for i, (x, z) in enumerate(corners):
        for other, share in ((corners[i - 1], r.uniform(0.12, 0.3)), (corners[(i + 1) % 4], r.uniform(0.12, 0.3))):
            outline.append((x + (other[0] - x) * share, z + (other[1] - z) * share))
    cx, cz = (sum(p[i] for p in outline) / 8 for i in (0, 1))
    out, tilt = r.uniform(0.030, 0.062), r.uniform(-0.05, 0.05)

    def ring(y, less):
        points = []
        for x, z in outline:
            far = math.hypot(x - cx, z - cz)
            q = max(0.2, 1 - (joint + less) / far)
            points.append((cx + (x - cx) * q, y + tilt * (x - cx) * (y < 0), cz + (z - cz) * q))
        return points

    s.loft([ring(-out, 0.045), ring(-out * 0.72, 0.012), ring(0.03, 0.0)], r.choice(STONES), r.uniform(-16, 14))


def stairs(s, steps, foot, depth, look=looks.CEMENT):
    """Steps that go up from left to right, `(x0, x1, top)` each, cast in one piece between two values of y.

    `foot` gives the underside, from right to left.
    """
    soft, outline = 0.016, []
    for i, (x0, x1, top) in enumerate(steps):
        if i == 0:
            outline.append((x0, foot[-1][1]))
        outline += [(x0, top - soft), (x0 + soft * 0.3, top - soft * 0.3), (x0 + soft, top), (x1, top)]
    s.plate([*outline, *foot[:-1]], depth, look)


def rail(s, a, b, high=0.90, every=1.0, look=looks.STEEL_GREEN):
    """A rail of welded pipes: posts on plates, with three pipes between them. a and b are its feet."""
    count = max(1, round(math.dist(a, b) / every))

    def at(t, up):
        return tuple(p + (q - p) * t + up * (i == 2) for i, (p, q) in enumerate(zip(a, b)))

    for up, r in ((high, 0.023), (high * 0.66, 0.012), (high * 0.33, 0.012)):
        s.tube([at(-0.01, up), at(1.01, up)], r, look, 0, 10)
    for i in range(count + 1):
        x, y, z = at(i / count, 0)
        s.tube([(x, y, z), (x, y, z + high)], 0.019, look, -3, 8)
        s.box((x - 0.05, x + 0.05), (y - 0.05, y + 0.05), (z - 0.002, z + 0.010), look, -6, 0.002)
        for dx, dy in ((-0.035, -0.035), (0.035, 0.035)):
            s.tube([(x + dx, y + dy, z + 0.008), (x + dx, y + dy, z + 0.022)], 0.007, looks.IRON, 0, 6)
