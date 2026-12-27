"""The front end of the scooter: a thin fork, a round mudguard, and a cover around the handlebar with the lamp."""

import math

from bike.front import GRIP, LAMP_WAY, controls, indicators, mirrors
from bike.kit import SIDE, curve
from bike.places import STEER_UP, both
from mathutils import Matrix, Vector
from scooter.places import FORK_SIDE, FRONT_AXLE, LAMP_AT, on_the_fork

GREEN = ("foliage", 1.0)


def front(kit):
    fork(kit)
    mudguard(kit)
    handlebar(kit)
    headlamp(kit)
    mirrors(kit)
    dial(kit)
    indicators(kit, (-0.420, 0.120, 1.005), (0.800, 0.120, 0.640))
    cables(kit)


def fork(kit):
    with kit.on("handlebar"):
        for _, side in both():
            y = side * FORK_SIDE
            kit.lathe(on_the_fork(-0.480, y), STEER_UP, [(0, 0.0150), (0.240, 0.0150)], "sheet_metal", 1.2, sides=12)
            folds = [(i * 0.012, 0.0265 if i % 2 else 0.0205) for i in range(9)]
            kit.lathe(on_the_fork(-0.480, y), STEER_UP, folds if not kit.light else folds[1::6], "charcoal", 1.35, sides=12)
        # The bridge over the wheel, and the tube that turns inside the leg shield.
        rings = [[on_the_fork(up, y, ahead) for ahead, y in ((-0.028, -wide), (0.028, -wide), (0.028, wide), (-0.028, wide))] for up, wide in ((-0.262, 0.100), (-0.232, 0.096), (-0.216, 0.046))]
        kit.loft(rings, "charcoal", 1.5)
        kit.lathe(on_the_fork(-0.230, 0, 0), STEER_UP, [(0, 0.021), (0.400, 0.021)], "charcoal", 1.4, sides=12)
    with kit.on("fork_lower"):
        for _, side in both():
            y = side * FORK_SIDE
            foot = [(-0.690, 0.013), (-0.684, 0.020), (-0.640, 0.0225), (-0.500, 0.0215), (-0.494, 0.0255), (-0.470, 0.0255), (-0.466, 0.018)]
            kit.lathe(on_the_fork(0, y), STEER_UP, foot, "sheet_metal", 0.95, sides=14)
            kit.small(kit.lathe, FRONT_AXLE + SIDE * y, SIDE * side, [(0.014, 0.015), (0.024, 0.015), (0.025, 0.010), (0.032, 0.010)], "sheet_metal", 0.7, sides=6)
            kit.bolt(on_the_fork(-0.630, y, 0.060), on_the_fork(0, 0, 1) - on_the_fork(0, 0, 0), 0.006, 0.004)


def mudguard(kit):
    """A round shell over the wheel. It turns with the fork."""
    start, end, steps = math.radians(158), math.radians(8), 5 if kit.light else 22
    rings = []
    for step in range(steps + 1):
        share = step / steps
        angle = start + (end - start) * share
        out = Vector((math.cos(angle), 0, math.sin(angle)))
        # Its nose is narrow, and its sides hang down the most over the fork.
        wide = 0.044 + 0.058 * math.sin(math.pi * min(1, 0.10 + share * 1.35) / 1.45) ** 0.8
        deep = 0.020 + 0.070 * math.sin(math.pi * (0.06 + 0.88 * share)) ** 1.2
        corners = [(-1.0, -deep), (-0.99, -deep * 0.45), (-0.88, -0.004), (-0.62, 0.014), (-0.30, 0.024), (0, 0.027), (0.30, 0.024), (0.62, 0.014), (0.88, -0.004), (0.99, -deep * 0.45), (1.0, -deep)]
        if kit.light:
            corners = [corners[i] for i in (0, 2, 4, 6, 8, 10)]
        inner = [(y * 0.95, high - 0.005) for y, high in reversed(corners)]
        rings.append([FRONT_AXLE + out * (0.272 + high) + SIDE * y * wide for y, high in corners + inner])
    half = len(rings[0]) // 2
    with kit.on("mudguard_front"):
        kit.loft(rings, *GREEN, look=lambda i, j: ("foliage", 1.0 if 0 <= j < half - 1 or j < 0 else 0.6))
        for _, side in both():
            kit.bolt(FRONT_AXLE + Vector((0.020, side * 0.094, 0.232)), SIDE * side, 0.008, 0.005)


# The cover of the handlebar, from its middle to one hand: how far aside, its middle, half its depth and height.
COVER = [(0.000, -0.412, 0.996, 0.066, 0.064), (0.040, -0.409, 0.997, 0.066, 0.063), (0.082, -0.398, 1.003, 0.060, 0.057), (0.120, -0.374, 1.018, 0.049, 0.045), (0.156, -0.342, 1.040, 0.036, 0.032), (0.184, -0.314, 1.056, 0.027, 0.025)]


def handlebar(kit):
    with kit.on("handlebar"):
        places = [tuple(p) for p in curve(COVER, 2)] if not kit.light else COVER[::2] + COVER[-1:]
        whole = [(-y, *rest) for y, *rest in reversed(places[1:])] + places
        count = 8 if kit.light else 20
        rings = []
        for y, x, z, deep, high in whole:
            ring = []
            for i in range(count):
                angle = 2 * math.pi * (i + 0.5) / count
                c, s = math.cos(angle), math.sin(angle)
                ring.append(Vector((x + math.copysign(abs(c) ** 0.85, c) * deep, y, z + math.copysign(abs(s) ** 0.85, s) * high)))
            rings.append(ring)
        kit.loft(rings, *GREEN)
        # The neck below it, down to the leg shield.
        neck = [(-0.030, 0.060, 0.070), (0.050, 0.058, 0.066), (0.130, 0.050, 0.060)]
        rings = []
        for up, deep, wide in neck:
            rings.append([on_the_fork(up, math.sin(a) * wide, math.cos(a) * deep * 0.8 + 0.004) for a in (2 * math.pi * (i + 0.5) / (8 if kit.light else 18) for i in range(8 if kit.light else 18))])
        kit.loft(rings, "charcoal", 1.6)
        for _, side in both():
            one, two = (place * Vector((1, side, 1)) for place in GRIP)
            kit.tube([(-0.330, side * 0.150, 1.048), one, two], 0.011, "charcoal", 1.5, sides=8)
            controls(kit, side)


def headlamp(kit):
    with kit.on("headlamp"):
        ring = [(-0.034, 0.066), (0.004, 0.077), (0.016, 0.078), (0.023, 0.073), (0.020, 0.066), (0.010, 0.066)]
        kit.ring(LAMP_AT, LAMP_WAY, ring if not kit.light else [ring[i] for i in (0, 2, 4)], "sheet_metal", 1.25, sides=28)
        kit.lathe(LAMP_AT, LAMP_WAY, [(-0.040, 0.040), (-0.020, 0.060), (0.010, 0.068)], "charcoal", 1.4, sides=20)
    with kit.on("headlamp_glass"):
        dome = [(0.008, 0.067), (0.018, 0.068), (0.026, 0.054), (0.031, 0.030), (0.033, 0.010)]
        kit.lathe(LAMP_AT, LAMP_WAY, dome if not kit.light else dome[1::2], "wall_cream", sides=24, look=lambda i, j: ("wall_cream", 1.0 if j % 2 or i == 0 else 0.955))


def dial(kit):
    """One clock on top of the cover: the speed."""
    way = Vector((0.55, 0, 0.83)).normalized()
    at = Vector((-0.372, 0, 1.047))
    with kit.on("dials"):
        kit.lathe(at, way, [(-0.034, 0.050), (0.000, 0.056), (0.010, 0.054)], "charcoal", 1.6, sides=22)
        kit.lathe(at, way, [(0.008, 0.047), (0.0115, 0.047)], "wall_cream", 1.05, sides=22)
        face, high = at + way * 0.0115, way.cross(SIDE).normalized()
        spin = [Matrix.Rotation(-angle, 3, way) @ -high for angle in (2.4, *(0.8 + 4.7 * i / 12 for i in range(13)))]
        kit.tube([face - spin[0] * 0.010 + way * 0.003, face + spin[0] * 0.035 + way * 0.003], [0.0030, 0.0012], "bike_red", 1.0, sides=4)
        if not kit.light:
            for i, out in enumerate(spin[1:]):
                kit.tube([face + out * (0.031 if i % 2 else 0.027), face + out * 0.042], 0.0011 if i % 2 else 0.0017, "charcoal", 1.0, sides=4)
            kit.lathe(face, way, [(0, 0.006), (0.005, 0.005)], "charcoal", 1.2, sides=8)


def cables(kit):
    """The hoses of the brakes go from the hands into the cover, and one comes out over the wheel."""
    lines = [[(-0.342, side * 0.190, 1.052), (-0.390, side * 0.176, 1.050), (-0.410, side * 0.140, 1.030), (-0.396, side * 0.105, 1.012)] for side in (-1, 1)]
    lines.append([on_the_fork(-0.250, -0.050, 0.034), on_the_fork(-0.330, -0.094, 0.046), on_the_fork(-0.450, -0.106, 0.036), on_the_fork(-0.560, -0.100, 0.010)])
    with kit.on("cables"):
        for line in lines:
            kit.pipe(line, 0.0050, "charcoal", 1.25, sides=6, steps=6)
