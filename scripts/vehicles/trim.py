"""The small things of a vehicle: wheels, mirrors, handles, wipers, number plates, racks and pipes."""

import math

from bike.kit import SIDE, circle
from mathutils import Matrix, Vector

from vehicles.model import HEADLAMP

AHEAD = Vector((-1, 0, 0))
UP = Vector((0, 0, 1))
# The share of a number plate that shows the letters of the region.
REGION = 0.31


def wheel(v, name, at, radius, wide, side, rim=0.62, holes=8, colour="sheet_metal", kind="steel", double=0.0, tyre_on=None):
    """A wheel around `at`. Its outer face is on `side`: 1 is the right of the vehicle. `double` is the gap to a second tyre.
    `tyre_on` makes the tyre a part of its own."""
    kit, out = v.kit, SIDE * side
    v.turns[name] = tuple(at)
    if not v.detail:
        # A plain round block, with a corner on the ground: its outer face shows the rim.
        half = wide / 2
        deep = double + wide if double else 0.0
        with kit.on(name):
            kit.sides = lambda _: 12
            kit.lathe(at, out, [(-half - deep, radius), (half, radius), (half * 1.01, radius * rim * 1.05)], "charcoal", 1.2, look=lambda i, j: (colour, 0.95) if j < 0 and i == 1 else ("charcoal", 1.2))
            del kit.sides
        return
    with kit.on(name):
        for deep in (0.0, double + wide) if double else (0.0,):
            with kit.on(tyre_on or name):
                tyre(v, Vector(at) - out * deep, out, radius, wide, rim)
        r, half = radius * rim, wide / 2
        dish = [(-half * 0.8, r * 0.98), (half * 0.72, r * 1.04), (half * 0.90, r * 1.02), (half * 0.90, r * 0.94), (half * 0.62, r * 0.88), (half * 0.30, r * 0.80)]
        if kind == "cap":
            face = [(half * 0.46, r * 0.78), (half * 0.66, r * 0.50), (half * 0.74, r * 0.22), (half * 0.76, 0.001)]
        elif kind == "truck":
            face = [(half * 0.05, r * 0.72), (half * 0.02, r * 0.46), (half * 0.55, r * 0.40), (half * 0.95, r * 0.34), (half * 1.02, r * 0.26), (half * 1.02, 0.001)]
        else:
            face = [(half * 0.42, r * 0.70), (half * 0.40, r * 0.42), (half * 0.56, r * 0.34), (half * 0.62, r * 0.26), (half * 0.80, r * 0.22), (half * 0.84, 0.001)]
        dish += face
        if not v.is_fine:
            # The flat lid of the last ring stands for the low cone in the middle.
            dish = [dish[0], dish[2], dish[4], *(face if v.whole else face[:-1])]
        shades = {0: 0.9, 1: 1.1, 2: 1.0, 3: 0.8, 4: 0.7} if v.is_fine else {0: 0.9, 1: 1.0, 2: 0.8, 3: 0.9}
        kit.lathe(at, out, dish, colour, sides=v.pick(10, 24, 36), look=lambda i, j: (colour, shades.get(i, 1.0) if i >= 0 else 1.0))
        # Dark holes and nuts lie on the dish.
        high, across = UP, Vector((1, 0, 0))
        for hole in range(holes):
            angle = 2 * math.pi * (hole + 0.5) / holes
            way = high * math.cos(angle) + across * math.sin(angle)
            along = way.cross(out)
            size = r * (0.085 if kind != "cap" else 0.05)
            middle = way * r * (0.60 if kind != "cap" else 0.64)
            ring = [middle + way * x * size * 1.2 + along * y * size * (1.0 if kind != "cap" else 1.9) for x, y in circle(v.pick(4, 6, 10))]
            inner, outer = ([Vector(at) + p + out * (height(dish, p.length) + d) for p in ring] for d in (-0.008, 0.0025))
            if v.is_fine or v.whole:
                kit.loft([inner, outer], "charcoal", 0.8)
            else:
                # Nobody sees an edge of 2 mm.
                kit.sheet(outer, out, "charcoal", 0.8)
        if kind != "cap" and v.is_fine:
            count = 5 if kind == "steel" else 8
            for nut in range(count):
                angle = 2 * math.pi * nut / count
                way = high * math.cos(angle) + across * math.sin(angle)
                reach, foot = (0.32, half * 0.55) if kind == "steel" else (0.36, half * 0.9)
                kit.lathe(Vector(at) + way * r * reach + out * foot, out, [(-0.004, r * 0.035), (r * 0.05, r * 0.030)], colour, 0.7, sides=6)


def height(dish, away):
    """How far out a dish lies at this distance from its middle."""
    for (a, one), (b, two) in zip(dish, dish[1:]):
        if min(one, two) <= away <= max(one, two) and one > two:
            return a + (b - a) * (one - away) / (one - two)
    return dish[-1][0]


def tyre(v, at, out, radius, wide, rim):
    half, r = wide / 2, radius
    foot = r * rim
    if v.is_fine:
        side = [(half * 0.80, foot), (half * 0.97, foot + (r - foot) * 0.30), (half, foot + (r - foot) * 0.55), (half * 0.95, foot + (r - foot) * 0.80), (half * 0.80, r * 0.982), (half * 0.62, r)]
        tread = [(half * 0.44, r), (half * 0.42, r * 0.978), (half * 0.34, r * 0.978), (half * 0.32, r), (0.05 * half, r), (0.03 * half, r * 0.978)]
        profile = side + tread
        profile += [(-a, b) for a, b in reversed(profile)]

        def look(_, j):
            j = min(j, 22 - j)
            return "charcoal", 1.35 if j == 2 else 1.15 if j < 5 else 0.75 if j in (6, 7, 8, 10, 11) else 1.25

        v.kit.ring(at, out, profile, "charcoal", sides=44, look=look)
        return
    sides = 28
    profile = [(half * 0.85, foot), (half, foot + (r - foot) * 0.6), (half * 0.7, r)]
    profile += [(-a, b) for a, b in reversed(profile)]
    turned = Matrix.Rotation(math.pi / sides, 3, out)
    high = Vector((0, 0, 1))
    # The lowest points of a tyre with few sides still touch the ground.
    big = 1 / math.cos(math.pi / sides)
    rings = []
    for x, y in circle(sides):
        way = turned @ (high * x + out.cross(high) * y)
        rings.append([at + out * a + way * (b * (big if b >= r else 1)) for a, b in profile])
    v.kit.loft(rings, "charcoal", 1.2, loop=True)


def mirror(v, at, side, size=(0.05, 0.10, 0.062), colour="charcoal", shade=1.3, arm=0.10):
    """A door mirror: `at` is the middle of its shell."""
    if not v.detail:
        return
    kit, at = v.kit, Vector(at)
    deep, half, high = size
    with kit.on("body"):
        shell = [(-deep, 0.35), (-deep * 0.7, 0.75), (-deep * 0.1, 0.98), (deep * 0.6, 1.0), (deep * 0.75, 0.96)]
        if not v.is_fine:
            shell = [(-deep, 0.6), (deep * 0.7, 1.0)]
        count = 20 if v.is_fine else 6
        rings = []
        for x, share in shell:
            ring = []
            for a, b in circle(count, math.pi / count):
                y = math.copysign(abs(a) ** 0.55, a) * half * share
                z = math.copysign(abs(b) ** 0.55, b) * high * share
                ring.append(at + Vector((x, y, z)))
            rings.append(ring)
        kit.loft(rings, colour, shade)
        if v.is_fine:
            glass = [at + Vector((deep * 0.77, (p - at).y * 0.90, (p - at).z * 0.88)) for p in rings[-1]]
            kit.loft([[p - Vector((0.006, 0, 0)) for p in glass], glass], "sky_day", 0.85)
        foot = at + Vector((0, -side * (half + arm), -high * 0.7))
        kit.tube([at + Vector((0, -side * half * 0.6, -high * 0.45)), foot], [high * 0.34, high * 0.42], colour, shade, sides=10)


def tall_mirror(v, at, door, side, size=(0.03, 0.09, 0.19)):
    """The mirror of a truck or a bus, on a bent bar that starts at the door."""
    mirror(v, at, side, size, arm=0.0)
    if v.detail:
        at = Vector(at)
        with v.kit.on("body"):
            for up in (0.8, -0.8) if v.is_fine else (0.8,):
                top = at + Vector((0, 0, size[2] * up))
                v.kit.pipe([Vector(door) + UP * size[2] * up * 1.5, top + UP * 0.05 * up - SIDE * side * 0.02, top], 0.011, "charcoal", 1.2, sides=6, steps=4)


def handle(v, at, side, long=0.15, colour="charcoal", shade=1.2):
    """A door handle on its dark hollow."""
    if v.detail:
        at, y = Vector(at), SIDE * side
        with v.kit.on("body"):
            v.kit.pipe([at + Vector((-long / 2, 0, 0)), at + Vector((-long / 2 + 0.02, side * 0.024, 0)), at + Vector((long / 2 - 0.02, side * 0.024, 0)), at + Vector((long / 2, 0, 0))], 0.010, colour, shade, sides=v.pick(3, 4, 8), steps=v.pick(1, 1, 3))
            v.kit.small(v.kit.lathe, at + Vector((long / 2 + 0.035, 0, 0)), y, [(-0.01, 0.009), (0.004, 0.008)], "sheet_metal", 0.9, sides=10)


def wiper(v, foot, tip, lift, long=0.42):
    """An arm from its foot to the middle of its blade. `lift` is the way out of the glass."""
    if v.detail:
        foot, tip, lift = Vector(foot), Vector(tip), Vector(lift).normalized()
        with v.kit.on("body"):
            v.kit.tube([foot, foot.lerp(tip, 0.5) + lift * 0.018, tip + lift * 0.010], [0.008, 0.006, 0.005], "charcoal", 0.9, sides=v.pick(3, 3, 6))
            v.kit.small(v.kit.lathe, foot - lift * 0.01, lift, [(0, 0.014), (0.02, 0.012)], "charcoal", 1.1, sides=10)
            way = (tip - foot).normalized()
            v.kit.tube([tip - way * long / 2, tip + way * long / 2], 0.006, "charcoal", 0.8, sides=v.pick(3, 3, 6))


def plate(v, at, way, words, size=(0.46, 0.11)):
    """A number plate on its holder: the two letters of the region on dark blue, then the number on cream."""
    if not v.detail:
        return
    from vehicles.letters import letters

    at, way = Vector(at), Vector(way).normalized()
    across = UP.cross(way).normalized()
    up = way.cross(across)
    left, right, half = -size[0] / 2, size[0] / 2, size[1] / 2
    split = left + size[0] * REGION
    region, number = words.split(" ")

    def field(start, end, grown, deep, *look):
        corners = [(start, -half - grown), (end, -half - grown), (end, half + grown), (start, half + grown)]
        v.kit.loft([[at + across * x + up * z + way * (deep + d) for x, z in corners] for d in (-0.012, 0.006)], *look)

    with v.kit.on("body"):
        if v.is_fine:
            field(left - 0.012, right + 0.012, 0.012, 0.0, "charcoal", 1.2)
        field(left, split, 0.0, 0.004, "sky_night")
        field(split, right, 0.0, 0.004, "wall_cream")
        for some, start, end, colour in ((region, left, split, "ripe_plantain"), (number, split, right, "charcoal")):
            letters(v, some, at + way * 0.0102 + across * (start + end) / 2, across, up, size[1] * 0.58, colour, round=2)


def rack(v, box, legs, bars=6, colour="charcoal", shade=1.1, high=0.15, thick=0.012):
    """A roof rack: `box` is (front, rear, half its width, its floor), and `legs` are places along x with the height of the roof below."""
    front, rear, half, floor = box
    r = 0.12
    line = [(front + r, half), (rear - r, half), (rear, half - r), (rear, -half + r), (rear - r, -half), (front + r, -half), (front, -half + r), (front, half - r)]
    with v.kit.on("body"):
        sides = 8 if v.is_fine else 3
        for z in (floor, floor + high) if v.detail else (floor + high,):
            ring = [Vector((x, y, z)) for x, y in line]
            for one, two in zip(ring, ring[1:] + ring[:1]):
                v.kit.tube([one, two], thick, colour, shade, sides=sides)
            if v.is_fine:
                for spot in ring:
                    v.kit.lathe(spot - UP * thick, UP, [(0, thick * 0.4), (thick * 0.4, thick * 1.05), (thick * 1.6, thick * 1.05), (thick * 2, thick * 0.4)], colour, shade, sides=8)
        if not v.detail:
            for x, roof in (legs[0], legs[-1]):
                for y in (-half, half):
                    v.kit.tube([(x, y, floor + high), (x, y * 0.985, roof)], thick * 1.3, colour, shade * 0.9, sides=sides)
            return
        for i in range(bars if v.is_fine else 3):
            x = front + r + (rear - front - 2 * r) * i / ((bars if v.is_fine else 3) - 1)
            v.kit.tube([(x, -half, floor), (x, half, floor)], thick * 0.85, colour, shade * 0.9, sides=sides)
            if v.is_fine:
                for y in (-half, half):
                    v.kit.tube([(x, y, floor), (x, y, floor + high)], thick * 0.8, colour, shade, sides=6)
        for x, roof in legs:
            for y in (-half, half):
                v.kit.tube([(x, y, floor), (x, y * 0.985, roof)], thick * 1.1, colour, shade * 0.9, sides=sides)
                v.kit.small(v.kit.box, (x, y * 0.985, roof + 0.005), (0.07, 0.05, 0.02), colour, shade * 0.8)


def fender(v, at, radius, wide, start, end, colour="paint", shade=1.0, thick=0.05, drop=0.10):
    """A round mudguard over a wheel. The angles start at the front end and count from the rear, in degrees."""
    count = v.pick(4, 14, 24)
    half, rings = wide / 2, []
    # The middle of each flat piece stays above the tyre.
    radius /= 1 if v.detail else math.cos(math.radians(end - start) / count / 2)
    for i in range(count + 1):
        angle = math.radians(start + (end - start) * i / count)
        way = Vector((math.cos(angle), 0, math.sin(angle)))
        section = [(-half, -drop), (-half, -0.02), (-half * 0.86, thick * 0.6), (-half * 0.5, thick), (half * 0.5, thick), (half * 0.86, thick * 0.6), (half, -0.02), (half, -drop)]
        inner = [(half - 0.02, -drop), (half - 0.02, -0.03), (half * 0.5, 0.0), (-half * 0.5, 0.0), (-half + 0.02, -0.03), (-half + 0.02, -drop)]
        if not v.is_fine:
            section, inner = [section[k] for k in (0, 2, 5, 7)], [inner[k] for k in (0, 2, 3, 5)]
        rings.append([Vector(at) + way * (radius + out) + SIDE * y for y, out in section + inner])
    last = len(section) - 1
    with v.kit.on("body"):
        v.kit.loft(rings, colour, shade, look=lambda i, j: (colour, shade) if j < last else ("charcoal", 0.9))


def exhaust(v, at, way=(1, 0, -0.1), radius=0.024, long=0.16):
    if v.is_fine:
        at, way = Vector(at), Vector(way).normalized()
        with v.kit.on("body"):
            v.kit.ring(at + way * long / 2, way, [(-long / 2, radius), (long / 2, radius), (long / 2, radius * 0.8), (-long / 2, radius * 0.8)], "sheet_metal", 0.6, sides=14)
            v.kit.lathe(at + way * long * 0.3, way, [(0, radius * 0.82), (0.004, radius * 0.82)], "charcoal", 0.5, sides=14)


def lip(v, at, radius, side, y, colour="paint", start=-0.12, end=math.pi + 0.12, thick=0.018, out=0.012):
    """The round edge of the body over a wheel. `y(x, z)` tells how far out the skin lies there."""
    if not v.is_fine:
        return
    line = []
    for i in range(25):
        angle = start + (end - start) * i / 24
        x, z = at[0] + math.cos(angle) * radius, at[2] + math.sin(angle) * radius
        line.append(Vector((x, side * (y(x, z) + out * 0.2), z)))
    with v.kit.on("body"):
        v.kit.tube(line, [thick * (0.5 if i in (0, 24) else 1) for i in range(25)], colour, 1.0, sides=8)


def round_lamp(v, at, radius, way=(-1, 0, 0), colour="wall_cream", ring="sheet_metal", part=HEADLAMP):
    """A round lamp in its ring. Its glass is a part of its own."""
    if v.is_fine:
        with v.kit.on("body"):
            v.kit.lathe(at, way, [(-0.04, radius * 1.02), (0.012, radius * 1.16), (0.022, radius * 1.12), (0.020, radius)], ring, 1.0, sides=28)
    profile = [(-0.02, radius), (0.018, radius), (0.030, radius * 0.75), (0.036, radius * 0.35)] if v.is_fine else [(-0.02, radius), (0.02, radius)]
    with v.kit.on(part):
        v.kit.lathe(at, way, profile, colour, 1.1, sides=v.pick(10, 20, 28))
