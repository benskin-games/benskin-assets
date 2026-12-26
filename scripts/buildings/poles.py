"""Things of round wood and rope: poles, lashings, fences, straw and troughs. And limbs, for statues."""

import math

from mathutils import Matrix, Vector

from . import looks
from .solid import mixed, moved

POLE = (mixed(laterite_wet=0.36, laterite_dust=0.36, asphalt=0.28), "wood")
ROPE = (mixed(laterite_dust=0.62, wall_cream=0.28, asphalt=0.10), "cloth")
STRAW = (mixed(ripe_plantain=0.42, laterite_dust=0.44, wall_cream=0.14), "plain")
WATER = (mixed(sky_night=0.40, sky_day=0.30, asphalt=0.30), "glass")


def curved(points, steps=4):
    """A soft curve through all the points."""
    points = [Vector(p) for p in points]
    last, found = len(points) - 1, []
    for i in range(last):
        a, b, c, d = (points[min(max(i + j, 0), last)] for j in (-1, 0, 1, 2))
        for k in range(steps):
            t = k / steps
            found.append(
                ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3) / 2
            )
    return [*found, points[-1]]


def limb(s, points, radii, look, tone=0.0, sides=14, steps=4, blunt=True):
    """A round body through some points, as thick as `radii` says at each. Its ends are round, if `blunt`."""
    points = curved(points, steps)
    thick = [p.x for p in curved([(r, 0, 0) for r in radii], steps)]
    line = list(zip(points, thick))
    if blunt:
        a, b = (points[1] - points[0]).normalized(), (points[-1] - points[-2]).normalized()
        q, r = thick[0], thick[-1]
        line = [(points[0] - a * q * u, q * v) for u, v in ((0.8, 0.35), (0.5, 0.78))] + line
        line += [(points[-1] + b * r * u, r * v) for u, v in ((0.5, 0.78), (0.8, 0.35))]
    rings, side, last = [], None, len(line) - 1
    for i, (p, r) in enumerate(line):
        way = (line[min(i + 1, last)][0] - line[max(i - 1, 0)][0]).normalized()
        side = (way.orthogonal() if side is None else side - way * side.dot(way)).normalized()
        across = way.cross(side)
        turns = [2 * math.pi * j / sides for j in range(sides)]
        rings.append([p + (side * math.cos(a) + across * math.sin(a)) * r for a in turns])
    s.loft(rings, look, tone)


def pole(s, a, b, r=0.06, look=POLE, sides=9):
    """A stem with its bark off: it is a little bent, and thinner at its end."""
    a, b = Vector(a), Vector(b)
    way = (b - a).normalized()
    side = way.orthogonal().normalized()
    across = way.cross(side)
    count = max(2, min(6, round((b - a).length / 0.7)))
    bend = [s.random.uniform(-1, 1) * r * 0.22 for _ in range(2)]
    rings = []
    for i in range(count + 1):
        t = i / count
        middle = a.lerp(b, t) + (side * bend[0] + across * bend[1]) * math.sin(math.pi * t)
        own = r * (1.05 - 0.13 * t) * s.random.uniform(0.96, 1.04)
        turns = [2 * math.pi * j / sides for j in range(sides)]
        rings.append([middle + (side * math.cos(q) + across * math.sin(q)) * own for q in turns])
    end = rings[-1]
    heart = sum(end, Vector()) / sides
    rings.append([heart + (p - heart) * 0.82 + way * r * 0.10 for p in end])
    s.loft(rings, look, s.random.uniform(-12, 8))


def lashing(s, at, axis, r, turns=3, thick=0.011):
    """Rope wound around two poles where they cross."""
    way = Vector(axis).normalized()
    side = way.orthogonal().normalized()
    across = way.cross(side)
    for i in range(turns):
        middle = Vector(at) + way * (i - (turns - 1) / 2) * thick * 2.1
        lean = s.random.uniform(-0.25, 0.25) * thick * 3
        ring = [
            middle + (side * math.cos(q) + across * math.sin(q)) * r + way * lean * math.cos(q)
            for q in (2 * math.pi * j / 12 for j in range(13))
        ]
        s.tube(ring, thick, ROPE, s.random.uniform(-12, 6), 5)


def fence(s, a, b, high=1.45, rails=(0.35, 0.80, 1.25), every=2.1, first=True, last=True):
    """Posts in the ground, and rails tied to them on the side of the right hand."""
    a, b = Vector((*a, 0)), Vector((*b, 0))
    long, way = (b - a).length, (b - a).normalized()
    out = Vector((way.y, -way.x, 0))
    count = max(1, round(long / every))
    for i in range(0 if first else 1, count + (1 if last else 0)):
        p = a.lerp(b, i / count)
        pole(s, p + Vector((0, 0, 0.004)), p + Vector((0, 0, high * s.random.uniform(0.97, 1.03))), 0.062)
        for z in rails:
            lashing(s, p + out * 0.045 + Vector((0, 0, z)), (0, 0, 1), 0.112, 2)
    for z in rails:
        p, q = a - way * 0.12 + out * 0.10, b + way * 0.12 + out * 0.10
        cut = 0.5 + s.random.uniform(-0.1, 0.1) if long > 4 else 1.0
        heights = [z + s.random.uniform(-0.035, 0.035) for _ in range(2)]
        lift = Vector((0, 0, 1))
        pole(s, p + lift * heights[0], p.lerp(q, cut) + lift * heights[1], 0.045)
        if cut < 1:
            pole(s, p.lerp(q, cut - 0.04) + lift * (heights[1] + 0.05) + out * 0.03, q + lift * heights[0], 0.045)


def straw(s, x, y, z, wide, deep, high, loose=40):
    """A heap of straw: a rough body, and loose stalks that lie on it and around it."""
    rows, sides = 6, 22
    rings = []
    for i in range(rows + 1):
        t = i / rows
        out = math.cos(t * math.pi / 2) ** 0.75
        ring = []
        for j in range(sides):
            q, rough = 2 * math.pi * j / sides, s.random.uniform(0.90, 1.07)
            r = max(out, 0.05) * rough
            ring.append(
                (x + wide * r * math.cos(q), y + deep * r * math.sin(q), z + high * t * s.random.uniform(0.95, 1.0))
            )
        rings.append(ring)
    s.loft(rings, STRAW)
    for _ in range(loose):
        q, r = s.random.uniform(0, 2 * math.pi), s.random.uniform(0.2, 1.25)
        up = high * max(0.0, 1 - r**1.7) + 0.012
        base = Vector((x + wide * r * math.cos(q), y + deep * r * math.sin(q), z + up))
        turn, long, lift = s.random.uniform(0, 6.28), s.random.uniform(0.12, 0.30), s.random.uniform(-0.02, 0.09)
        tip = base + Vector((long * math.cos(turn), long * math.sin(turn), lift if up > 0.03 else 0.006))
        s.tube([base, tip], 0.0045, STRAW, s.random.uniform(-16, 14), 3)


def trough(s, x, y, long, fill=WATER, z=0.18, turn=0.0):
    """Half a trunk that somebody hollowed out, on two blocks."""
    with s.at(moved(x, y, z, turn=turn)):
        rows = []
        for t in (-1.0, -0.97, -0.88, -0.87, 0.87, 0.88, 0.97, 1.0):
            inner = 0.20 if abs(t) < 0.875 else 0.012
            arc = [math.pi + math.pi * j / 10 for j in range(11)]
            outside = [(t * long / 2, 0.30 * math.cos(q), 0.33 + 0.28 * math.sin(q)) for q in arc]
            inside = [(t * long / 2, 0.24 * math.cos(q), 0.33 + inner * math.sin(q)) for q in arc[::-1]]
            rows.append(outside + inside)
        s.loft(rows, POLE)
        s.box((-long / 2 * 0.86, long / 2 * 0.86), (-0.21, 0.21), (0.20, 0.255), fill, 0, 0)
        for e in (-0.32, 0.32):
            s.box(
                (e * long - 0.09, e * long + 0.09),
                (-0.24, 0.24),
                (-z + 0.004 if z < 0.2 else -0.12, 0.09),
                looks.GREY_BLOCK,
                0,
                0.01,
            )


def aimed(a, b):
    """The place at a from which the z axis looks at b."""
    a, b = Vector(a), Vector(b)
    turn = (b - a).to_track_quat("Z", "Y").to_matrix().to_4x4()
    return Matrix.Translation(a) @ turn
