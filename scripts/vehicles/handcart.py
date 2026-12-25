"""The handcart for goods: a frame of steel tubes on two wheels with spokes, and a load of bales and sacks under ropes."""

import math

import bmesh
from bike.kit import SIDE, circle
from mathutils import Vector, noise

from vehicles.forms import prism, rounded, smooth
from vehicles.trim import tyre

STEEL, RUST, ROPE = ("#6E7276", 1.0), ("#7C4A33", 1.0), ("#A8885A", 1.0)
# The deck: its front, its rear, half its width, the frame under it and its upper face.
FRONT, REAR, HALF, FRAME, FLOOR, RAIL = -0.92, 0.60, 0.42, 0.415, 0.462, 0.82
AXLE, TRACK, WHEEL, WIDE = -0.242, 0.50, 0.33, 0.07
# Where the man who pushes it holds it.
BAR = Vector((0.98, 0, 0.95))
# What lies on the deck: the middle, half the size, and how square it is. The longest side of a sack
# has a seam at both ends.
BALES = {
    "bale_low": ((0.27, 0, 0.640), (0.30, 0.365, 0.180), 7.0),
    "bale_top": ((0.26, 0, 0.978), (0.28, 0.345, 0.165), 7.0),
}
LYING = {
    "sack_low": ((-0.52, 0.205, 0.572), (0.36, 0.182, 0.165), "x"),
    "sack_mid": ((-0.51, 0.200, 0.832), (0.34, 0.175, 0.150), "x"),
    "sack_top": ((0.25, 0.0, 1.222), (0.37, 0.225, 0.122), "y"),
}
# These stand, with their necks tied: the middle of the foot, half the size, and the height.
STANDING = {
    "sack_one": ((-0.72, -0.200), (0.178, 0.182), 0.54),
    "sack_two": ((-0.345, -0.205), (0.180, 0.178), 0.58),
}


def hoop(kit, points, radius, look, sides=6):
    """A closed tube through these points."""
    middle, sides, rings = sum(points, Vector()) / len(points), kit.sides(sides), []
    for i, point in enumerate(points):
        way = (points[(i + 1) % len(points)] - points[i - 1]).normalized()
        out = point - middle
        out = (out - way * out.dot(way)).normalized()
        aside = way.cross(out)
        rings.append([point + (out * x + aside * y) * radius for x, y in circle(sides, math.pi / sides)])
    kit.loft(rings, *look, loop=True)


# How far below its middle a sack lies on what is under it, as a share of half its height.
FLAT = 0.66


def signed(value, power):
    return math.copysign(abs(value) ** power, value)


def ball(rings, around, spot):
    """A closed skin: `spot(along, angle)` gives its points, with `along` from 0 at one end to 1 at the other."""
    mesh = bmesh.new()
    ends = [mesh.verts.new(spot(end, 0.0)) for end in (0.0, 1.0)]
    rows = [[mesh.verts.new(spot(i / rings, 2 * math.pi * j / around)) for j in range(around)] for i in range(1, rings)]
    for one, two in zip(rows, rows[1:]):
        for j in range(around):
            k = (j + 1) % around
            mesh.faces.new((one[j], one[k], two[k], two[j]))
    for end, row in zip(ends, (rows[0], rows[-1])):
        for j in range(around):
            mesh.faces.new((end, row[j], row[(j + 1) % around]))
    bmesh.ops.recalc_face_normals(mesh, faces=mesh.faces[:])
    return mesh


def folds(spot, seed, size, high):
    """How far the cloth lies in or out here."""
    return high * noise.noise(Vector(spot) / size + Vector((seed * 7.3, seed * 3.1, 0)))


def bale(v, group, middle, half, square, seed):
    """A block of pressed cloth, with soft edges and strings that press into it."""
    middle, half, power = Vector(middle), Vector(half), 2 / square

    def spot(along, angle, out=0.0):
        up = math.pi * along
        ring = signed(math.sin(up), power)
        p = Vector((-signed(math.cos(up), power), signed(math.cos(angle), power) * ring, signed(math.sin(angle), power) * ring))
        p = Vector((p.x * (half.x + out), p.y * (half.y + out), p.z * (half.z + out)))
        return middle + p * (1 + folds(p, seed, 0.16, 0.025))

    v.skin(ball(v.pick(5, 14, 28), v.pick(8, 20, 40), spot), group, "cloth")
    if not v.detail:
        return
    with v.kit.on("body"):
        for share in (-0.55, 0.55):
            string(v, group, middle.x + share * half.x)


def string(v, group, x):
    """A cord around one thing, close to its cloth."""
    hoop(v.kit, outline_at(v, [group], x, 0.0), 0.0055, ROPE)


def sack(v, group, middle, half, way, seed):
    """A full sack that lies down. Both ends are sewn flat."""
    middle, (long, wide, high) = Vector(middle), half

    def spot(along, angle):
        t = -math.cos(math.pi * along)
        full = (1 - abs(t) ** 3.2) ** 0.62
        seam = 0.80 + 0.20 * full
        a = signed(math.cos(angle), 0.78) * wide * seam * (1 if 0 < along < 1 else 0)
        # The seam stays wide and flat. What lies below presses the sack flat too.
        b = signed(math.sin(angle), 0.86) * max(high * full, 0.006) * (1 if 0 < along < 1 else 0)
        b = max(b, -high * FLAT)
        t = signed(t, 0.85) * long
        t += (0.012 * math.cos(angle * 2) if 0 < along < 1 else 0) * abs(t) / long
        p = Vector((t, a, b)) if way == "x" else Vector((a, t, b))
        out = folds(p, seed, 0.13, 0.075) + folds(p, seed + 5, 0.050, 0.030)
        return middle + Vector((p.x * (1 + out * 0.5), p.y * (1 + out), p.z * (1 + out * (1.6 if p.z > 0 else 0))))

    v.skin(ball(v.pick(6, 16, 36), v.pick(7, 18, 34), spot), group, "cloth")


def tied(v, group, foot, half, tall, seed):
    """A sack that stands. A cord closes its neck, and the cloth above opens like a flower."""
    shape = smooth([(0.0, 0.84), (0.05, 0.96), (0.32, 1.02), (0.58, 0.97), (0.74, 0.70), (0.84, 0.27), (0.875, 0.17), (0.91, 0.26), (1.0, 0.46)])

    def spot(along, angle):
        if along in (0.0, 1.0):
            return Vector((*foot, FLOOR + (0.001 if along == 0 else tall * 0.93)))
        # More rings at the neck, where the shape changes most.
        t = (along - 0.03) / 0.94 if v.detail else (0.0, 0.20, 0.55, 0.76, 0.875, 1.0)[round(along * 7) - 1]
        r = shape(t)
        pleats = 0.13 * math.exp(-(((t - 0.90) / 0.10) ** 2)) * math.cos(9 * angle + seed)
        flat = 2 / (3.2 - 1.2 * min(1, max(0, (t - 0.5) / 0.3)))
        p = Vector((signed(math.cos(angle), flat) * half[0] * r, signed(math.sin(angle), flat) * half[1] * r, tall * t))
        out = pleats + (folds(p, seed, 0.14, 0.09) + folds(p, seed + 5, 0.055, 0.035)) * min(1, t * 5)
        return Vector((*foot, FLOOR + 0.001)) + Vector((p.x * (1 + out), p.y * (1 + out), p.z))

    v.skin(ball(v.pick(7, 20, 44), v.pick(7, 18, 40), spot), group, "cloth")
    if v.detail:
        with v.kit.on("body"):
            neck = Vector((*foot, FLOOR + 0.875 * tall))
            thick = 0.195 * half[0]
            for lift in (-0.006, 0.006) if v.is_fine else (0.0,):
                hoop(v.kit, [neck + Vector((x * thick, y * thick, lift)) for x, y in circle(v.pick(6, 8, 18))], 0.0065, ROPE)


def outline_at(v, groups, x, out, more=(), near=0.035):
    """The line around these things at a place along x, as a tight cord takes it."""
    spots = [(vert.co.y, vert.co.z) for skin in v.skins if skin.group in groups for vert in skin.whole.verts if abs(vert.co.x - x) < near]
    spots = sorted({(round(y, 4), round(z, 4)) for y, z in [*spots, *more]})

    def half(points):
        line = []
        for p in points:
            while len(line) > 1 and (line[-1][0] - line[-2][0]) * (p[1] - line[-2][1]) - (line[-1][1] - line[-2][1]) * (p[0] - line[-2][0]) <= 0:
                line.pop()
            line.append(p)
        return line[:-1]

    corners = half(spots) + half(spots[::-1])
    middle = Vector((sum(y for y, _ in corners), sum(z for _, z in corners))) / len(corners)
    line = []
    for corner in corners:
        way = (Vector(corner) - middle).normalized()
        place = Vector(corner) + way * (0.004 + out)
        if not line or (place - line[-1]).length > 0.012:
            line.append(place)
    return [Vector((x, y, z)) for y, z in line]


def over_the_load(v, x, groups, slack=0.0):
    """A rope from one rail over the load to the other one, with a knot on each."""
    ends = [(-HALF, RAIL), (HALF, RAIL)]
    line = outline_at(v, groups, x, 0.004 + slack, ends)
    # Only what lies above the rails.
    top = sorted((p for p in line if p.z > RAIL - 0.02), key=lambda p: math.atan2(p.y, p.z - RAIL + 0.05))
    kit = v.kit
    with kit.on("body"):
        kit.tube([Vector((x, -HALF, RAIL)), *top, Vector((x, HALF, RAIL))], 0.0085, *ROPE, sides=8)
        for side in (1, -1) if v.detail else ():
            for shift in (-0.009, 0.009):
                hoop(kit, [Vector((x + shift, side * HALF + a * 0.024, RAIL + b * 0.024)) for a, b in circle(v.pick(4, 7, 12))], 0.0085, ROPE)
            if v.is_fine:
                kit.tube([(x, side * (HALF + 0.024), RAIL), (x + 0.012, side * (HALF + 0.032), RAIL - 0.05), (x + 0.004, side * (HALF + 0.030), RAIL - 0.11)], 0.007, *ROPE, sides=6)


def frame(v):
    """Tubes of steel, welded: under the deck, around the load, and back to the bar that he pushes."""
    kit, thick = v.kit, 0.0165
    with kit.on("body"):
        corners = [(FRONT, -HALF), (REAR, -HALF), (REAR, HALF), (FRONT, HALF)]
        for z in (FRAME, RAIL):
            line = [Vector((x, y, z)) for x, y in rounded(corners, 0.05, v.pick(1, 3, 5))]
            hoop(kit, line, thick, STEEL, sides=12)
        middles = (-0.42, 0.10) if v.detail else (-0.16,)
        for side in (1, -1):
            for x in (FRONT + 0.05, *middles, REAR - 0.05):
                kit.tube([(x, side * HALF, FRAME), (x, side * HALF, RAIL)], thick * 0.85, *STEEL, sides=10)
                for z in (FRAME, RAIL) if v.is_fine else ():
                    kit.lathe((x, side * HALF, z), (0, 0, 1 if z == FRAME else -1), [(0.012, 0.0215), (0.024, 0.0185), (0.030, 0.0140)], *RUST, sides=12)
            # Around the wheel, so that nothing gets caught in it.
            y, z = 0.583, 0.400
            kit.pipe([(AXLE - 0.45, side * HALF, FRAME), (AXLE - 0.42, side * (y - 0.045), z), (AXLE - 0.36, side * y, z), (AXLE, side * y, z), (AXLE + 0.36, side * y, z), (AXLE + 0.42, side * (y - 0.045), z), (AXLE + 0.45, side * HALF, FRAME)], thick * 0.9, *STEEL, sides=10, steps=4)
            kit.tube([(AXLE, side * y, z), (AXLE, side * y, WHEEL - 0.016)], thick * 0.9, *RUST, sides=8)
            kit.tube([(AXLE, side * 0.36, FRAME + 0.01), (AXLE, side * 0.36, WHEEL)], 0.020, *STEEL, sides=8)
            # The handles.
            kit.pipe([(REAR - 0.05, side * HALF, RAIL), (0.72, side * 0.412, 0.862), (0.86, side * 0.385, 0.928), (0.945, side * 0.350, BAR.z), (BAR.x, side * 0.300, BAR.z)], thick, *STEEL, sides=12, steps=4)
            kit.tube([(REAR - 0.02, side * HALF, FRAME), (0.80, side * 0.398, 0.898)], thick * 0.8, *STEEL, sides=8)
            # It rests on these when nobody holds it.
            if v.detail:
                kit.pipe([(REAR - 0.10, side * 0.30, FRAME), (REAR - 0.09, side * 0.30, 0.20), (REAR - 0.07, side * 0.30, 0.075)], thick * 0.9, *STEEL, sides=8, steps=2)
                kit.box((REAR - 0.07, side * 0.30, 0.070), (0.07, 0.055, 0.012), *RUST, cut=0.004)
        kit.tube([(BAR.x, -0.302, BAR.z), (BAR.x, 0.302, BAR.z)], thick, *STEEL, sides=12)
        for side in (1, -1) if v.detail else ():
            grip = [(0.10, 0.0205), (0.105, 0.0235), (0.235, 0.0235), (0.240, 0.0205)]
            kit.lathe(BAR, (0, side, 0), grip, "charcoal", 1.2, sides=16)
        kit.tube([(AXLE, -0.440, WHEEL), (AXLE, 0.440, WHEEL)], 0.016, *STEEL, sides=10)
        for x in (-0.62, 0.20) if v.detail else ():
            kit.tube([(x, -HALF, FRAME), (x, HALF, FRAME)], thick, *STEEL, sides=8)


def deck(v):
    """Planks across the frame. No two of them are alike."""
    low, count = FRAME + 0.017, v.pick(1, 9, 9)
    wide = (REAR - FRONT - 0.02) / count
    for i in range(count):
        start = FRONT + 0.01 + i * wide
        gap = 0.0 if count == 1 else 0.004 + 0.004 * ((i * 5) % 3)
        out = 0.0 if count == 1 else 0.006 * ((i * 7) % 4) - 0.010
        lower = 0.0 if count == 1 else 0.0015 * ((i * 4) % 3)
        outline = rounded([(start + gap, low), (start + wide - gap, low), (start + wide - gap, FLOOR - lower), (start + gap, FLOOR - lower)], 0.006, v.pick(1, 1, 3))
        v.skin(prism(outline, "y", -HALF + 0.024 - out, HALF - 0.024 + out), "deck", "wood")


def spoked(v, name, side):
    """A wheel of an old motorbike, with a tyre, a rim, a hub and crossed spokes."""
    kit, at, out = v.kit, Vector((AXLE, side * TRACK, WHEEL)), SIDE * side
    v.turns[name] = tuple(at)
    with kit.on(name):
        rim, half = WHEEL * 0.80, WIDE / 2
        if not v.detail:
            kit.sides = lambda _: 14
            kit.ring(at, out, [(-half, rim), (-half * 0.8, WHEEL), (half * 0.8, WHEEL), (half, rim)], "charcoal", 1.2)
            del kit.sides
            for i in range(4):
                way = Vector((math.cos(math.pi * i / 4), 0, math.sin(math.pi * i / 4)))
                kit.tube([at - way * rim, at + way * rim], 0.007, "sheet_metal", 0.9, sides=3)
            kit.lathe(at, out, [(-half, 0.034), (half, 0.034)], "sheet_metal", 0.8, sides=14)
            return
        tyre(v, at, out, WHEEL, WIDE, 0.80)
        kit.ring(at, out, [(-half * 0.70, rim + 0.006), (-half * 0.72, rim - 0.008), (-half * 0.30, rim - 0.017), (half * 0.30, rim - 0.017), (half * 0.72, rim - 0.008), (half * 0.70, rim + 0.006)], "sheet_metal", 0.95, sides=44)
        hub = [(-0.052, 0.012), (-0.050, 0.030), (-0.036, 0.044), (-0.030, 0.044), (-0.024, 0.028), (0.024, 0.028), (0.030, 0.044), (0.036, 0.044), (0.050, 0.030), (0.052, 0.012)]
        kit.lathe(at, out, hub if v.is_fine else [hub[i] for i in (1, 2, 4, 5, 7, 8)], "sheet_metal", 0.75, sides=20)
        count = v.pick(0, 20, 36)
        for i in range(count):
            # Each spoke starts beside the hub, so that two of them cross.
            angle, lean = 2 * math.pi * i / count, 0.9 if i // 2 % 2 else -0.9
            end = Vector((math.cos(angle), 0, math.sin(angle)))
            start = Vector((math.cos(angle + lean), 0, math.sin(angle + lean)))
            face = 0.033 if i % 2 else -0.033
            kit.tube([at + start * 0.038 + out * face, at + end * (rim - 0.014) + out * face * 0.12], 0.0023 if v.is_fine else 0.0034, "sheet_metal", 1.1, sides=5 if v.is_fine else 6)


def spare(v):
    """A tyre for the next hole in one, tied to the left handle."""
    kit, at = v.kit, Vector((0.765, -0.480, 0.640))
    with kit.on("body"):
        if v.detail:
            tyre(v, at, -SIDE, 0.205, 0.062, 0.62)
            top = at + Vector((0, 0, 0.166))
            over = Vector((0.765, -0.402, 0.884))
            hoop(kit, [top + Vector((0, y * 0.040, z * 0.050)) for y, z in circle(v.pick(5, 7, 16))], 0.007, ROPE)
            kit.pipe([top + Vector((0, 0.010, 0.050)), over + Vector((0, -0.024, -0.010)), over + Vector((0, -0.008, 0.026)), over + Vector((0, 0.020, 0.004)), over + Vector((0, 0.006, -0.026)), top + Vector((0, 0.026, 0.044))], 0.007, *ROPE, sides=6, steps=3)
        else:
            kit.sides = lambda _: 10
            kit.ring(at, SIDE, [(-0.028, 0.130), (-0.028, 0.205), (0.028, 0.205), (0.028, 0.130)], "charcoal", 1.2)
            del kit.sides


def handcart(v):
    """2 m long. A man pushes it through the market."""
    frame(v)
    deck(v)
    for seed, (group, shape) in enumerate(BALES.items()):
        bale(v, group, *shape, seed)
    for seed, (group, shape) in enumerate(LYING.items(), 10):
        sack(v, group, *shape, seed)
    for seed, (group, shape) in enumerate(STANDING.items(), 20):
        tied(v, group, *shape, seed)
    stack = [*BALES, "sack_top"]
    for x in (0.16, 0.36):
        over_the_load(v, x, stack)
    over_the_load(v, -0.565, ["sack_low", "sack_mid", "sack_one", "sack_two"])
    spare(v)
    for name, side in (("left", -1), ("right", 1)):
        spoked(v, f"wheel_{name}", side)
