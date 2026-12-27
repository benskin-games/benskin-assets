"""The front end of the trail bike: a long fork, a high mudguard, a mask around the lamp, guards for the hands."""

import math

from bike.front import GRIP, LAMP_WAY, controls, dials, glass, indicators, mirrors, yoke
from bike.kit import SIDE, curve
from bike.places import STEER_UP, both
from mathutils import Matrix, Vector
from trail.places import FORK_SIDE, FRONT_AXLE, LAMP_AT, on_the_fork


def front(kit):
    fork(kit)
    mudguard(kit)
    handlebar(kit)
    headlamp(kit)
    mirrors(kit)
    dials(kit)
    indicators(kit, (-0.475, 0.110, 0.880), (0.880, 0.050, 0.752))
    cables(kit)


def fork(kit):
    with kit.on("handlebar"):
        for _, side in both():
            y = side * FORK_SIDE
            kit.lathe(on_the_fork(-0.520, y), STEER_UP, [(0, 0.0165), (0.680, 0.0165)], "sheet_metal", 1.2, sides=12)
            cap = on_the_fork(0.160, y)
            kit.small(kit.lathe, cap, STEER_UP, [(0, 0.020), (0.006, 0.020), (0.007, 0.011), (0.013, 0.011)], "sheet_metal", 0.8, sides=8)
            # A long rubber sleeve. The lower half of the fork slides into it.
            folds = [(i * 0.0214, 0.0345 if i % 2 else 0.0285) for i in range(15)]
            folds = [(-0.012, 0.030), (-0.002, 0.030), *folds, (0.310, 0.026), (0.322, 0.026)]
            if kit.light:
                folds = [(-0.012, 0.031), (0.322, 0.029)]
            kit.lathe(on_the_fork(-0.380, y), STEER_UP, folds, "charcoal", 1.35, sides=10)
        for up, high in ((-0.045, 0.026), (0.108, 0.020)):
            yoke(kit, up, FORK_SIDE + 0.026, high, on_the_fork)
        kit.lathe(on_the_fork(-0.052, 0, 0.0), STEER_UP, [(0, 0.022), (0.178, 0.022), (0.180, 0.017), (0.192, 0.017)], "sheet_metal", 0.8, sides=12)
    with kit.on("fork_lower"):
        for _, side in both():
            y = side * FORK_SIDE
            foot = [(-0.680, 0.014), (-0.674, 0.021), (-0.630, 0.024), (-0.600, 0.0225), (-0.376, 0.0225), (-0.370, 0.0265), (-0.340, 0.0265), (-0.336, 0.020)]
            kit.lathe(on_the_fork(0, y), STEER_UP, foot if not kit.light else [foot[i] for i in (0, 2, 4, 7)], "sheet_metal", 1.0, sides=14)
            kit.small(kit.lathe, FRONT_AXLE + SIDE * y, SIDE * side, [(0.016, 0.016), (0.027, 0.016), (0.028, 0.010), (0.035, 0.010)], "sheet_metal", 0.7, sides=6)
            # A shell of the colour of the mask, against stones.
            if not kit.light:
                rings = []
                for up, wide in ((-0.590, 0.016), (-0.570, 0.024), (-0.430, 0.024), (-0.400, 0.014)):
                    arc = [Vector((math.sin(a) * 1.0, math.cos(a))) for a in (-1.3, -0.65, 0, 0.65, 1.3)]
                    rings.append([on_the_fork(up, y + a.x * (wide + 0.003), a.y * (wide + 0.005) + 0.036) for a in arc] + [on_the_fork(up, y + a.x * wide, a.y * (wide + 0.001) + 0.036) for a in reversed(arc)])
                kit.loft(rings, "wall_cream", 1.0)


# The middle line of the mudguard: x, z and half its width.
GUARD = [(-0.352, 0.632, 0.040), (-0.382, 0.698, 0.050), (-0.424, 0.742, 0.055), (-0.490, 0.768, 0.057), (-0.580, 0.783, 0.066), (-0.690, 0.782, 0.076), (-0.800, 0.764, 0.080), (-0.900, 0.732, 0.076), (-0.965, 0.704, 0.068), (-0.998, 0.687, 0.054), (-1.012, 0.679, 0.038)]


def sheet(kit, line, colour, shade=1.0, deep=0.020, smooth=True):
    """A long bent plate of plastic with a ridge and edges that hang down. `line` runs along its middle."""
    widest = max(place[2] for place in line)
    if kit.light:
        line = [line[i] for i in (0, 2, 4, 6, len(line) - 1)]
    elif smooth:
        line = [tuple(p) for p in curve(line, 2)]
    rings = []
    for i, (x, z, wide) in enumerate(line):
        before, after = line[max(i - 1, 0)], line[min(i + 1, len(line) - 1)]
        way = Vector((after[0] - before[0], 0, after[1] - before[1])).normalized()
        out = Vector((-way.z, 0, way.x))
        out = out if out.z > 0 or abs(out.z) < 0.2 and out.x * way.z < 0 else -out
        # Its narrow ends are flat.
        full = min(1.0, max(0.0, 2.2 * wide / widest - 1.2))
        hangs, ridge = 0.006 + (deep - 0.006) * full, 0.012 * full
        section = [(-1.0, -hangs), (-0.97, -0.004), (-0.52, ridge / 4), (-0.34, ridge), (0.34, ridge), (0.52, ridge / 4), (0.97, -0.004), (1.0, -hangs)]
        if kit.light:
            section = [section[i] for i in (0, 1, 3, 4, 6, 7)]
        lower = [(y * 0.96, high - 0.0035) for y, high in reversed(section)]
        middle = Vector((x, 0, z))
        rings.append([middle + out * high + SIDE * y * wide for y, high in section + lower])
    half = len(rings[0]) // 2
    kit.loft(rings, colour, shade, look=lambda i, j: (colour, shade if j < half else shade * 0.6))


def mudguard(kit):
    with kit.on("mudguard_front"):
        sheet(kit, GUARD, "wall_cream")
        for _, side in both():
            kit.bolt((-0.455, side * 0.034, 0.764), (0, 0, 1), 0.007, 0.004)
            kit.bolt((-0.500, side * 0.034, 0.776), (0, 0, 1), 0.007, 0.004)


def handlebar(kit):
    with kit.on("handlebar"):
        half = [Vector((-0.348, 0, 0.978)), Vector((-0.348, 0.060, 0.978)), Vector((-0.345, 0.092, 0.988)), Vector((-0.318, 0.158, 1.050)), GRIP[0], GRIP[1]]
        mirrored = [p * Vector((1, -1, 1)) for p in reversed(half[1:])]
        kit.pipe([*mirrored, *half], 0.011, "charcoal", 1.5, sides=10, steps=4)
        kit.tube([(-0.320, -0.146, 1.043), (-0.320, 0.146, 1.043)], 0.0065, "charcoal", 1.5, sides=8)
        kit.box((-0.320, 0, 1.043), (0.040, 0.150, 0.040), "bike_red", 1.0, cut=0.012)
        for _, side in both():
            kit.box((-0.350, side * 0.042, 0.966), (0.040, 0.026, 0.046), "charcoal", 1.7, Matrix.Rotation(math.radians(26), 3, "Y"), cut=0.008)
            controls(kit, side)
            hand_guard(kit, side)


def hand_guard(kit, side):
    """A shield in front of the hand, against branches and stones."""
    top, foot = [], []
    # It stands ahead of the lever, and bends back around the end of the grip.
    for x, y, high, low in ((-0.392, 0.196, 0.030, 0.026), (-0.404, 0.236, 0.046, 0.040), (-0.396, 0.300, 0.050, 0.046), (-0.366, 0.362, 0.044, 0.042), (-0.314, 0.402, 0.028, 0.026)):
        top.append(Vector((x + 0.014, side * y, 1.054 + high)))
        foot.append(Vector((x, side * y, 1.054 - low)))
    top, foot = (line[::2] if kit.light else curve(line, 2) for line in (top, foot))
    rings = []
    for up, down in zip(top, foot):
        bulge = (up + down) / 2 + Vector((-0.014, side * 0.004, 0))
        back = Vector((0.004, -side * 0.002, 0))
        rings.append([up, bulge, down, down + back, bulge + back, up + back])
    kit.loft(rings, "wall_cream", 1.0)
    kit.small(kit.tube, [(-0.336, side * 0.172, 1.050), (-0.380, side * 0.196, 1.052)], 0.006, "charcoal", 1.5, sides=6)
    kit.small(kit.tube, [(-0.222, side * 0.384, 1.044), (-0.262, side * 0.406, 1.046), (-0.312, side * 0.401, 1.052)], 0.006, "charcoal", 1.5, sides=6)


# The mask, from its foot to its top: height, how far ahead its middle is, half its width.
MASK = [(0.812, -0.548, 0.052), (0.826, -0.566, 0.078), (0.870, -0.584, 0.104), (0.915, -0.590, 0.112), (0.965, -0.578, 0.106), (1.010, -0.548, 0.086), (1.046, -0.514, 0.064), (1.056, -0.502, 0.040)]


def headlamp(kit):
    with kit.on("headlamp"):
        rows = [tuple(p) for p in curve(MASK, 2)] if not kit.light else [MASK[i] for i in (0, 2, 4, 7)]
        around = [(-1.0, 0.076), (-0.975, 0.050), (-0.92, 0.028), (-0.80, 0.012), (-0.58, 0.004), (0, 0.0), (0.58, 0.004), (0.80, 0.012), (0.92, 0.028), (0.975, 0.050), (1.0, 0.076)]
        if kit.light:
            around = [around[i] for i in (0, 3, 7, 10)]
        rings = []
        for z, x, wide in rows:
            outer = [Vector((x + back, y * wide, z)) for y, back in around]
            rings.append(outer + [p + Vector((0.006, -math.copysign(0.004, p.y) if p.y else 0, 0)) for p in reversed(outer)])
        half = len(around)
        kit.loft(rings, "wall_cream", 1.0, look=lambda i, j: ("wall_cream", 1.0) if j < half else ("charcoal", 1.5))
        # The round frame of the lamp stands out of the mask.
        ring = [(0.000, 0.078), (0.004, 0.090), (0.036, 0.089), (0.043, 0.084), (0.040, 0.076), (0.030, 0.076)]
        kit.ring(LAMP_AT, LAMP_WAY, ring if not kit.light else [ring[i] for i in (1, 2, 4)], "charcoal", 1.5, sides=24)
        kit.lathe(LAMP_AT, LAMP_WAY, [(-0.050, 0.040), (-0.030, 0.070), (0.028, 0.082)], "charcoal", 1.4, sides=20)
        if not kit.light:
            # Slots for the air, and the rubber straps that hold the mask on the fork.
            for i in range(3):
                kit.box((-0.556, (i - 1) * 0.036, 1.0), (0.004, 0.024, 0.007), "charcoal", 1.1, Matrix.Rotation(math.radians(34), 3, "Y"))
            for _, side in both():
                for z in (0.868, 0.968):
                    x = -0.400 - (z - 0.82) * -0.487 - 0.033
                    kit.tube([(-0.510, side * 0.105, z), (x - 0.012, side * 0.114, z - 0.008)], 0.007, "charcoal", 1.4, sides=6, flat=1.6)
    glass(kit, LAMP_AT, 0.86)


def cables(kit):
    """They bend from the hands to the frame, and to the front brake."""
    lines = {
        "clutch": [(-0.342, -0.198, 1.056), (-0.420, -0.130, 1.090), (-0.480, -0.060, 1.040), (-0.462, -0.036, 0.940), (-0.430, -0.034, 0.830), (-0.370, -0.034, 0.730)],
        "throttle": [(-0.320, 0.170, 1.052), (-0.410, 0.120, 1.095), (-0.482, 0.056, 1.045), (-0.464, 0.036, 0.940), (-0.432, 0.034, 0.830), (-0.370, 0.034, 0.740)],
        "brake": [(-0.350, 0.168, 1.070), (-0.440, 0.110, 1.085), (-0.492, 0.000, 1.020), (-0.470, -0.080, 0.900), (-0.440, -0.134, 0.780), (-0.500, -0.136, 0.600), (-0.590, -0.130, 0.440), (-0.632, -0.092, 0.340)],
    }
    with kit.on("cables"):
        for name, line in lines.items():
            if not kit.light or name in ("clutch", "brake"):
                kit.pipe(line, 0.0045 if name != "brake" else 0.0052, "charcoal", 1.25, sides=6, steps=3)
        kit.small(kit.box, on_the_fork(-0.386, -FORK_SIDE - 0.030, 0.036), (0.014, 0.022, 0.014), "charcoal", 1.4)


