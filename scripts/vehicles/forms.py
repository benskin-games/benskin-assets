"""Round closed bodies for the vehicles: lofts of smooth sections, and prisms that cut windows into them.

A vehicle looks towards -x, its left is -y, and z is up. All places are in metres.
"""

import math
from bisect import bisect_right

import bmesh
from mathutils import Vector


def smooth(keys):
    """A line through (place, value) keys that never overshoots them. Returns a function of the place."""
    xs, ys = [key[0] for key in keys], [key[1] for key in keys]
    if len(keys) == 1:
        return lambda _: ys[0]
    slopes = [(ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]) for i in range(len(xs) - 1)]
    ends = [slopes[0]]
    for i in range(1, len(slopes)):
        one, two = slopes[i - 1], slopes[i]
        if one * two <= 0:
            ends.append(0.0)
        else:
            a, b = xs[i + 1] - xs[i], xs[i] - xs[i - 1]
            w1, w2 = 2 * a + b, a + 2 * b
            ends.append((w1 + w2) / (w1 / one + w2 / two))
    ends.append(slopes[-1])

    def at(x):
        x = min(max(x, xs[0]), xs[-1])
        i = min(max(bisect_right(xs, x) - 1, 0), len(slopes) - 1)
        wide = xs[i + 1] - xs[i]
        t = (x - xs[i]) / wide
        return (
            ys[i] * (1 + 2 * t) * (1 - t) ** 2
            + ends[i] * wide * t * (1 - t) ** 2
            + ys[i + 1] * t * t * (3 - 2 * t)
            + ends[i + 1] * wide * t * t * (t - 1)
        )

    return at


def turn(start, corner, end, steps):
    """Points on a round corner, both ends included."""
    points = []
    for i in range(steps + 1):
        t = i / steps
        points.append(tuple((1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c for a, b, c in zip(start, corner, end)))
    return points


def rounded(corners, radius, steps=4):
    """A closed outline with round corners. `radius` may be a list, one for each corner."""
    radii = radius if isinstance(radius, (list, tuple)) else [radius] * len(corners)
    line = []
    for i, corner in enumerate(corners):
        here = Vector(corner)
        before, after = Vector(corners[i - 1]) - here, Vector(corners[(i + 1) % len(corners)]) - here
        r = min(radii[i], before.length * 0.49, after.length * 0.49)
        if r < 1e-4:
            line.append(tuple(here))
        else:
            line += turn(here + before.normalized() * r, here, here + after.normalized() * r, steps)
    return line


def grown(outline, by):
    """The outline moved outwards by this much, or inwards when it is negative."""
    count = len(outline)
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(outline, outline[1:] + outline[:1]))
    side = 1 if area > 0 else -1
    line = []
    for i in range(count):
        a, b, c = Vector(outline[i - 1]), Vector(outline[i]), Vector(outline[(i + 1) % count])
        one, two = (b - a).normalized(), (c - b).normalized()
        out = (Vector((one.y, -one.x)) + Vector((two.y, -two.x))) * side
        out = out.normalized() / max(0.5, math.cos(one.angle(two, 0) / 2)) if out.length > 1e-6 else Vector((0, 0))
        line.append(tuple(b + out * by))
    return line


def spread(start, end, count):
    return [start + (end - start) * i / (count - 1) for i in range(count)]


def close(mesh, rows, starts_in_the_middle, columns, crown=0.0):
    """Joins rows of half sections, mirrors them, and shuts both ends with a grid. A half section ends at y = 0.

    `crown` lifts the middle of the last end along z, by this much.
    """
    count = len(rows[0])
    right = [[mesh.verts.new(p) for p in row] for row in rows]
    middle = {0, count - 1} if starts_in_the_middle else {count - 1}
    left = [[one if j in middle else mesh.verts.new((p[0], -p[1], p[2])) for j, (one, p) in enumerate(zip(line, row))] for line, row in zip(right, rows)]
    around = [[*r, *reversed([v for j, v in enumerate(l) if j not in middle])] for r, l in zip(right, left)]
    for one, two in zip(around, around[1:]):
        for j in range(len(one)):
            k = (j + 1) % len(one)
            mesh.faces.new((one[j], one[k], two[k], two[j]))
    for end, lift in ((0, 0.0), (len(rows) - 1, crown)):
        lines = []
        ahead, behind = rows[end][0][0], rows[end][-1][0]
        for j in range(count):
            a, b = left[end][j], right[end][j]
            if a is b:
                lines.append([a])
                continue
            line = [a]
            # The first row of an open section lies on the lower edge, which has no more points.
            if j or starts_in_the_middle:
                for i in range(1, columns):
                    spot = a.co.lerp(b.co, i / columns)
                    if lift:
                        along = abs(2 * (spot.x - ahead) / (behind - ahead) - 1)
                        spot.z += lift * (1 - (spot.y / b.co.y) ** 2) * (1 - min(1, along) ** 3)
                    line.append(mesh.verts.new(spot))
            lines.append([*line, b])
        for one, two in zip(lines, lines[1:]):
            strip(mesh, one, two)
    bmesh.ops.recalc_face_normals(mesh, faces=mesh.faces[:])
    return mesh


def strip(mesh, one, two):
    """Fills between two lines of points, of which one may have fewer."""
    if len(one) == len(two):
        for i in range(len(one) - 1):
            mesh.faces.new((one[i], one[i + 1], two[i + 1], two[i]))
        return
    few, many = (one, two) if len(one) < len(two) else (two, one)
    if len(few) == 1:
        for i in range(len(many) - 1):
            mesh.faces.new((few[0], many[i], many[i + 1]))
        return
    half = (len(many) - 1) // 2
    for i in range(len(many) - 1):
        mesh.faces.new((few[0 if i < half else 1], many[i], many[i + 1]))
    mesh.faces.new((few[0], few[1], many[half]))


def around_the_end(radius, steps):
    """How far from the end each ring lies, and how much smaller it is there."""
    angles = [math.pi / 2 * i / steps for i in range(steps + 1)]
    return [(radius * (1 - math.cos(a)), radius * (1 - math.sin(a))) for a in angles]


def hull(ends, low, belt, top, wide, foot=0.92, waist=(0.97, 0.45), square=4.0, radius=(0.12, 0.12), edge=0.06, along=40, up=9, corner=4, lift=(0.6, 0.6), warp=None):
    """The lower body of a car: sections across, from its nose to its tail.

    `low`, `belt`, `top` and `wide` are keys along x: the lowest edge, where the side turns into the
    bonnet, the middle of the bonnet, and half the width at the belt. `foot` and `waist` are shares of
    that width, the second with its height between the edges. `square` tells how flat the bonnet is.
    """
    low, belt, top, wide = map(smooth, (low, belt, top, wide))
    flat = smooth(square) if isinstance(square, list) else lambda _: square
    (front, rear), mesh = ends, bmesh.new()
    turns = max(2, corner)
    places = [(front + d, s) for d, s in around_the_end(radius[0], turns)]
    places += [(x, 0.0) for x in spread(front + radius[0], rear - radius[1], along)[1:-1]]
    places += [(rear - d, s) for d, s in reversed(around_the_end(radius[1], turns))]
    rows = []
    for x, small in places:
        half, down, high, crown = wide(x) - small, low(x) + small * lift[0], belt(x), top(x) - small * lift[1]
        high = min(high, crown - 0.01)
        first, second = (half * foot, down), (half * waist[0], down + (high - down) * waist[1])
        r = min(edge, half * 0.3)
        way = (Vector(second) - Vector(first)).normalized()
        line = turn((first[0] - r, down), first, tuple(Vector(first) + way * r), corner)
        line += turn(tuple(Vector(second) - way * 0.1), second, tuple(Vector(second) + (Vector((half, high)) - Vector(second)).normalized() * 0.1), max(1, corner // 2))
        for i in range(up + 1):
            # Closer to each other where the side turns into the bonnet.
            y = math.cos(math.pi / 2 * i / up)
            line.append((half * y, high + (crown - high) * (1 - y ** flat(x)) ** (1 / 1.6)))
        line[-1] = (0.0, crown)
        rows.append([(x, y, z) for y, z in line])
    if warp:
        rows = [[warp(*p) for p in row] for row in rows]
    return close(mesh, rows, False, 8 if corner > 2 else 2)


def tower(heights, front, rear, wide, corner=(0.12, 0.12), bow=(0.05, 0.04), barrel=0.03, edge=0.10, crown=0.03, up=12, along=16, turns=4, across=5, warp=None):
    """The cabin of a car or the body of a van: level outlines, from its foot to its roof.

    `front`, `rear` and `wide` are keys along z. `corner` rounds the outline, `bow` lets the
    windscreen and the rear window curve out, and `edge` rounds the roof.
    """
    front, rear, wide = map(smooth, (front, rear, wide))
    (foot, roof), mesh, rows = heights, bmesh.new(), []
    levels = [(z, 0.0) for z in spread(foot, roof - edge, up)]
    levels += [(roof - d * 0.8, s) for d, s in reversed(around_the_end(edge, max(2, turns)))][1:]
    for z, small in levels:
        half = wide(z) - small
        ahead, behind = front(z) + small * 1.4, rear(z) - small * 1.4
        middle, long = (ahead + behind) / 2, behind - ahead

        def side(x):
            return half - barrel * (2 * (x - middle) / long) ** 2

        line = []
        for end, way, r, out in ((ahead, 1, corner[0], bow[0]), (behind, -1, corner[1], bow[1])):
            part = [(end + way * out * (y / half) ** 2, y) for y in spread(0, half - r, across)]
            start = part.pop()
            part += turn(start, (end + way * out, side(end)), (end + way * (out + r), side(end + way * r)), turns)
            line.append(part)
        sides = [(x, side(x)) for x in spread(line[0][-1][0], line[1][-1][0], along)[1:-1]]
        rows.append([(x, y, z) for x, y in [*line[0], *sides, *reversed(line[1])]])
    if warp:
        rows = [[warp(*p) for p in row] for row in rows]
    return close(mesh, rows, True, 10 if turns > 2 else 2, crown)


def prism(outline, axis, start, end):
    """A solid with this outline, from start to end along an axis: `x` takes (y, z), `y` takes (x, z), `z` takes (x, y)."""
    mesh = bmesh.new()
    place = {"x": lambda a, b, at: (at, a, b), "y": lambda a, b, at: (a, at, b), "z": lambda a, b, at: (a, b, at)}[axis]
    one, two = ([mesh.verts.new(place(a, b, at)) for a, b in outline] for at in (start, end))
    for i in range(len(one)):
        k = (i + 1) % len(one)
        mesh.faces.new((one[i], one[k], two[k], two[i]))
    mesh.faces.new(one)
    mesh.faces.new(two)
    bmesh.ops.recalc_face_normals(mesh, faces=mesh.faces[:])
    return mesh


def moved(mesh, by):
    """A copy whose skin lies this much further out, or in."""
    copy = mesh.copy()
    copy.normal_update()
    for vert, normal in [(vert, vert.normal.copy()) for vert in copy.verts]:
        vert.co += normal * by
    return copy


def barrel(ends, middle, half, tall, dome=0.12, square=2.4, count=20, along=20, steps=5):
    """A lying tank: a soft section from one end to the other, with round ends."""
    (front, rear), mesh, rows = ends, bmesh.new(), []
    rings = around_the_end(1.0, steps)
    # The flat middle of each end is small, so the ends look round.
    places = [(front + d * dome, 1 - s * 0.62) for d, s in rings] + [(x, 1.0) for x in spread(front + dome, rear - dome, along)[1:-1]]
    places += [(rear - d * dome, 1 - s * 0.62) for d, s in reversed(rings)]
    for x, share in places:
        row = []
        for i in range(count + 1):
            angle = math.pi * i / count - math.pi / 2
            c, s = max(0.0, math.cos(angle)), math.sin(angle)
            row.append((x, c ** (2 / square) * half * share, middle + math.copysign(abs(s) ** (2 / square), s) * tall * share))
        rows.append(row)
    return close(mesh, rows, True, 8 if count > 10 else 2)
