"""The front end: the fork, the handlebar with its levers, the dials, the lamps, the mirrors and the cables."""

import math

from bike.kit import SIDE, circle, curve
from bike.places import FORK_SIDE, FRONT_AXLE, STEER_AHEAD, STEER_UP, both, on_the_fork
from mathutils import Matrix, Vector

LAMP_AT = Vector((-0.545, 0, 0.893))
LAMP_WAY = Vector((-1, 0, -0.03)).normalized()
GRIP = (Vector((-0.296, 0.200, 1.063)), Vector((-0.226, 0.372, 1.044)))


def front(kit):
    fork(kit)
    mudguard(kit)
    handlebar(kit)
    headlamp(kit)
    mirrors(kit)
    dials(kit)
    indicators(kit)
    cables(kit)


def fork(kit):
    with kit.on("handlebar"):
        for _, side in both():
            y = side * FORK_SIDE
            kit.lathe(on_the_fork(-0.330, y), STEER_UP, [(0, 0.0155), (0.470, 0.0155)], "sheet_metal", 1.2, sides=12)
            cap = on_the_fork(0.140, y)
            kit.small(kit.lathe, cap, STEER_UP, [(0, 0.019), (0.006, 0.019), (0.007, 0.011), (0.013, 0.011)], "sheet_metal", 0.8, sides=8)
            # A rubber sleeve keeps the dust off the tube.
            folds = [(i * 0.011, 0.026 if i % 2 else 0.020) for i in range(11)]
            if kit.light:
                folds = [(0, 0.024), (0.110, 0.021)]
            kit.lathe(on_the_fork(-0.318, y), STEER_UP, folds, "charcoal", 1.35, sides=12)
        for up, wide, high in ((-0.105, 0.112, 0.024), (0.092, 0.108, 0.018)):
            yoke(kit, up, wide, high)
        kit.lathe(on_the_fork(-0.115, 0, 0.0), STEER_UP, [(0, 0.022), (0.215, 0.022), (0.217, 0.017), (0.230, 0.017)], "sheet_metal", 0.8, sides=12)
        # The key.
        if not kit.light:
            key = on_the_fork(0.104, 0, 0.030)
            kit.lathe(key, STEER_UP, [(0, 0.013), (0.012, 0.012)], "charcoal", 1.8, sides=12)
            kit.box(key + STEER_UP * 0.024, (0.004, 0.016, 0.022), "sheet_metal", 1.1)
    with kit.on("fork_lower"):
        for _, side in both():
            y = side * FORK_SIDE
            foot = [(-0.605, 0.014), (-0.600, 0.020), (-0.560, 0.022), (-0.350, 0.0235), (-0.345, 0.027), (-0.318, 0.027), (-0.314, 0.020)]
            kit.lathe(on_the_fork(0, y), STEER_UP, foot, "sheet_metal", 0.95, sides=14)
            kit.small(kit.lathe, FRONT_AXLE + SIDE * y, SIDE * side, [(0.016, 0.015), (0.026, 0.015), (0.027, 0.010), (0.034, 0.010)], "sheet_metal", 0.7, sides=6)
            if not kit.light:
                kit.bolt(on_the_fork(-0.548, y, 0.060), STEER_AHEAD, 0.006, 0.004)


def yoke(kit, up, wide, high, on_the_fork=on_the_fork):
    """A clamp that joins the two tubes of the fork to the steering tube."""
    outline = [(-0.035, -0.034), (0.024, -0.050), (0.044, -wide), (0.066, -wide), (0.066, wide), (0.044, wide), (0.024, 0.050), (-0.035, 0.034)]
    if kit.light:
        outline = [(-0.030, -0.040), (0.062, -wide), (0.062, wide), (-0.030, 0.040)]
    rings = [[on_the_fork(up + h, y, ahead) for ahead, y in outline] for h in (0, high)]
    kit.loft(rings, "charcoal", 1.6)
    for _, side in both():
        kit.bolt(on_the_fork(up + high / 2, side * wide, 0.050), SIDE * side)


def mudguard(kit):
    with kit.on("mudguard_front"):
        arc(kit, FRONT_AXLE, 0.336, math.radians(124), math.radians(14), 0.062, "sheet_metal", 1.08, 18)
        for _, side in both():
            y = side * 0.062
            plate = [on_the_fork(-0.262, y, ahead) for ahead in (0.010, 0.070)] + [on_the_fork(-0.372, y, ahead) for ahead in (0.062, 0.020)]
            kit.loft([[p + SIDE * d for p in plate] for d in (0, side * 0.004)], "sheet_metal", 0.9)
            stay = [FRONT_AXLE + Vector((0.034, side * 0.076, 0.022)), FRONT_AXLE + Vector((0.318, side * 0.064, 0.098))]
            kit.small(kit.tube, stay, 0.0045, "sheet_metal", 0.95, sides=6)
            kit.bolt(stay[1], SIDE * side)
        flap(kit, (-0.358, 0.390), (-0.352, 0.182), 0.058, 0.076)


def arc(kit, axle, radius, start, end, wide, colour, shade, steps):
    """A curved sheet over a wheel, with sides that hang down."""
    steps = kit.steps(steps) + (2 if kit.light else 0)
    rings = []
    for step in range(steps + 1):
        angle = start + (end - start) * step / steps
        out = Vector((math.cos(angle), 0, math.sin(angle)))
        w = wide * (0.72 + 0.28 * min(1, 4 * step / steps))
        section = [(-w, -0.026), (-w, -0.006), (-w * 0.62, 0.010), (0, 0.016), (w * 0.62, 0.010), (w, -0.006), (w, -0.026)]
        inner = [(w - 0.004, -0.026), (w - 0.004, -0.008), (w * 0.60, 0.006), (0, 0.012), (-w * 0.60, 0.006), (-w + 0.004, -0.008), (-w + 0.004, -0.026)]
        if kit.light:
            section, inner = [section[i] for i in (0, 2, 4, 6)], [inner[i] for i in (0, 2, 4, 6)]
        rings.append([axle + out * (radius + high) + SIDE * y for y, high in section + inner])
    half = len(rings[0]) // 2
    kit.loft(rings, colour, shade, look=lambda i, j: (colour, shade if j < half else shade * 0.5))


def flap(kit, top, foot, wide_top, wide_foot):
    """A rubber sheet that keeps the mud off."""
    rings = []
    for share in (0, 0.5, 1):
        x, z = (a + (b - a) * share for a, b in zip(top, foot))
        x += 0.010 * math.sin(math.pi * share)
        w = wide_top + (wide_foot - wide_top) * share
        rings.append([Vector((x, -w, z)), Vector((x, w, z)), Vector((x + 0.005, w, z)), Vector((x + 0.005, -w, z))])
    kit.loft(rings, "charcoal", 1.2)
    for _, side in both():
        kit.bolt((top[0] - 0.001, side * wide_top * 0.6, top[1] - 0.012), (-1, 0, 0), 0.006, 0.004)


def handlebar(kit):
    with kit.on("handlebar"):
        half = [Vector((-0.352, 0, 0.955)), Vector((-0.352, 0.055, 0.956)), Vector((-0.350, 0.085, 0.968)), Vector((-0.318, 0.150, 1.048)), GRIP[0], GRIP[1]]
        mirrored = [p * Vector((1, -1, 1)) for p in reversed(half[1:])]
        kit.pipe([*mirrored, *half], 0.011, "sheet_metal", 1.2, sides=10, steps=4)
        kit.tube([(-0.322, -0.140, 1.040), (-0.322, 0.140, 1.040)], 0.0065, "sheet_metal", 1.2, sides=8)
        # The foam on the bar, in the colour of the tank.
        kit.box((-0.322, 0, 1.040), (0.034, 0.130, 0.034), "ripe_plantain", 0.92, cut=0.010)
        for _, side in both():
            kit.box((-0.354, side * 0.040, 0.950), (0.040, 0.026, 0.046), "charcoal", 1.7, Matrix.Rotation(math.radians(26), 3, "Y"), cut=0.008)
            controls(kit, side)


def controls(kit, side):
    """The grip, the lever and the switches of one hand."""
    one, two = (place * Vector((1, side, 1)) for place in GRIP)
    way = (two - one).normalized()
    long = (two - one).length
    folds = [(0.034 + i * (long - 0.040) / 24, 0.0175 if i % 2 else 0.0160) for i in range(25)]
    if kit.light:
        folds = [(0.034, 0.017), (long, 0.017)]
    if not kit.light:
        folds = [(0.028, 0.024), (0.033, 0.024), *folds, (long + 0.001, 0.020), (long + 0.008, 0.020)]
    kit.lathe(one, way, folds, "charcoal", 1.3, sides=12)
    kit.small(kit.lathe, one, way, [(long + 0.008, 0.013), (long + 0.020, 0.012)], "sheet_metal", 1.1, sides=10)
    # The housing of the switches, with its buttons.
    turn = Matrix.Rotation(-side * 0.38, 3, "Z")
    kit.box(one + way * 0.008, (0.040, 0.036, 0.042), "charcoal", 1.7, turn, cut=0.010)
    if not kit.light:
        for up, colour in ((0.010, "bike_red" if side > 0 else "street_lamp"), (-0.008, "sheet_metal")):
            kit.box(one + way * 0.008 + turn @ Vector((0.021, 0, up)), (0.006, 0.014, 0.009), colour, 1.0, turn)
    ahead = Vector((-1, -side * 0.38, -0.06)).normalized()
    root = one + way * 0.012 + ahead * 0.030
    kit.small(kit.box, root, (0.028, 0.030, 0.018), "sheet_metal", 0.75, turn, cut=0.005)
    lever = [root + ahead * 0.006, root + way * 0.045 + ahead * 0.022, root + way * 0.105 + ahead * 0.014, root + way * 0.150 + ahead * 0.022]
    kit.tube(curve(lever, kit.steps(4)), 0.0062, "sheet_metal", 1.15, sides=6, flat=0.7)
    kit.small(kit.lathe, lever[-1], way, [(-0.007, 0.004), (-0.003, 0.0085), (0.004, 0.0085), (0.008, 0.004)], "sheet_metal", 1.15, sides=8)
    if side > 0:
        # The oil of the front brake.
        tank = one - way * 0.034 + Vector((-0.022, 0, 0.022))
        kit.box(tank, (0.036, 0.046, 0.026), "charcoal", 1.5, turn, cut=0.006)
        kit.small(kit.box, tank + Vector((0, 0, 0.016)), (0.038, 0.048, 0.006), "sheet_metal", 0.8, turn, cut=0.002)


def headlamp(kit):
    with kit.on("headlamp"):
        shell = [(-0.086, 0.022), (-0.078, 0.050), (-0.052, 0.078), (-0.016, 0.092), (0.022, 0.096)]
        kit.lathe(LAMP_AT, LAMP_WAY, shell if not kit.light else shell[1::2] + shell[-1:], "charcoal", 1.6, sides=24)
        ring = [(0.018, 0.094), (0.018, 0.101), (0.036, 0.102), (0.044, 0.096), (0.040, 0.088), (0.030, 0.088)]
        kit.ring(LAMP_AT, LAMP_WAY, ring if not kit.light else [ring[i] for i in (1, 2, 4)], "sheet_metal", 1.25, sides=24)
        for _, side in both():
            ear = [Vector((-0.545, side * 0.100, 0.893)), Vector((-0.480, side * 0.106, 0.888)), on_the_fork(0.050, side * 0.100, 0.034)]
            kit.tube(ear, [0.014, 0.012, 0.012], "sheet_metal", 0.9, sides=6)
            kit.bolt((-0.545, side * 0.112, 0.893), SIDE * side, 0.010, 0.005)
    glass(kit, LAMP_AT)


def glass(kit, at, size=1.0):
    with kit.on("headlamp_glass"):
        dome = [(0.026, 0.086), (0.038, 0.090), (0.047, 0.070), (0.053, 0.040), (0.055, 0.012)]
        if kit.light:
            dome = [(0.030, 0.090), (0.046, 0.062)]
        dome = [(along, radius * size) for along, radius in dome]

        def ribbed(i, j):
            return ("wall_cream", 1.0 if j % 2 or i == 0 else 0.955)

        kit.lathe(at, LAMP_WAY, dome, "wall_cream", sides=24, look=ribbed)


def mirrors(kit):
    for name, side in both():
        with kit.on(f"mirror_{name}"):
            root = Vector((-0.300, side * 0.208, 1.062))
            kit.small(kit.lathe, root, (0, 0, 1), [(0.012, 0.013), (0.030, 0.012), (0.034, 0.007)], "charcoal", 1.6, sides=8)
            head = Vector((-0.262, side * 0.333, 1.212))
            kit.pipe([root + Vector((0, 0, 0.030)), (-0.306, side * 0.216, 1.120), (-0.300, side * 0.262, 1.176), head + Vector((-0.020, -side * 0.012, 0))], 0.0055, "charcoal", 1.5, sides=6, steps=4)
            back = Vector((-1, side * 0.12, 0.10)).normalized()
            wide = across_ellipse(head, back, 1.12)
            shell = [(0.026, 0.020), (0.020, 0.042), (0.008, 0.056), (-0.004, 0.058)]
            ellipse(kit, wide, shell if not kit.light else shell[::3], "charcoal", 1.5)
            ellipse(kit, wide, [(-0.002, 0.052), (-0.006, 0.050)], "sky_day", 0.95)


def across_ellipse(at, way, stretch):
    wide = way.cross(Vector((0, 0, 1))).normalized()
    return at, way, wide * stretch, wide.cross(way).normalized()


def ellipse(kit, place, profile, colour, shade):
    at, way, wide, high = place
    corners = circle(kit.sides(20))
    kit.loft([[at + way * along + (wide * x + high * y) * r for x, y in corners] for along, r in profile], colour, shade)


def dials(kit):
    """Two clocks in front of the driver: the speed on the left, the engine on the right."""
    way = Vector((0.62, 0, 0.78)).normalized()
    with kit.on("dials"):
        kit.box((-0.436, 0, 0.955), (0.030, 0.150, 0.014), "charcoal", 1.5, Matrix.Rotation(math.radians(38), 3, "Y"))
        for side, needle in ((-1, 2.6), (1, 3.6)):
            at = Vector((-0.440, side * 0.056, 0.975))
            kit.lathe(at, way, [(-0.034, 0.028), (-0.026, 0.044), (0.016, 0.050)], "charcoal", 1.6, sides=20)
            kit.small(kit.ring, at, way, [(0.010, 0.050), (0.022, 0.050), (0.024, 0.046), (0.017, 0.043), (0.010, 0.043)], "sheet_metal", 1.25, sides=20)
            kit.lathe(at, way, [(0.014, 0.045), (0.0165, 0.045)], "wall_cream", 1.05, sides=20)
            face, high = at + way * 0.0165, way.cross(SIDE).normalized()
            spin = [Matrix.Rotation(-angle, 3, way) @ -high for angle in (needle, *(0.8 + 4.7 * i / 10 for i in range(11)))]
            kit.tube([face - spin[0] * 0.010 + way * 0.003, face + spin[0] * 0.034 + way * 0.003], [0.0030, 0.0012], "bike_red", 1.0, sides=4)
            if not kit.light:
                for i, out in enumerate(spin[1:]):
                    kit.tube([face + out * (0.030 if i % 2 else 0.026), face + out * 0.040], 0.0011 if i % 2 else 0.0017, "bike_red" if i > 8 and side > 0 else "charcoal", 1.0, sides=4)
                kit.lathe(face, way, [(0, 0.006), (0.005, 0.005)], "charcoal", 1.2, sides=8)
        if not kit.light:
            for i, colour in enumerate(("foliage", "street_lamp", "cloth_blue")):
                kit.lathe(Vector((-0.440, 0, 0.980)) + way.cross(SIDE) * (0.018 * (i - 1)), way, [(-0.02, 0.0062), (0.008, 0.0055)], colour, 1.1, sides=8)


def indicator(kit, root, way):
    """An orange lamp on a short rubber arm."""
    root, way = Vector(root), Vector(way).normalized()
    kit.tube([root, root + way * 0.052], [0.009, 0.007], "charcoal", 1.5, sides=6)
    head = root + way * 0.074
    for ahead, colour, shade in ((-1, "street_lamp", 1.0), (1, "charcoal", 1.6)):
        size = [(0, 0.026), (0.014, 0.024), (0.022, 0.012)] if not kit.light else [(0, 0.026), (0.018, 0.016)]
        kit.lathe(head, (ahead * (1 if root.x < 0 else -1), 0, 0), size, colour, shade, sides=12)


def indicators(kit, front=(-0.470, 0.100, 0.865), rear=(0.835, 0.075, 0.655)):
    """Four of them. `front` and `rear` are the places on the right."""
    for name, side in both():
        for end, (x, y, z) in (("front", front), ("rear", rear)):
            with kit.on(f"indicator_{end}_{name}"):
                indicator(kit, (x, side * y, z), (0, side, 0))


def cables(kit):
    """They bend from the hands to the frame, and to the front brake."""
    lines = {
        "clutch": [(-0.342, -0.198, 1.056), (-0.420, -0.130, 1.075), (-0.500, -0.050, 1.010), (-0.480, -0.030, 0.900), (-0.440, -0.034, 0.800), (-0.392, -0.034, 0.720)],
        "throttle": [(-0.320, 0.170, 1.052), (-0.410, 0.120, 1.085), (-0.505, 0.046, 1.020), (-0.488, 0.030, 0.900), (-0.442, 0.032, 0.800), (-0.392, 0.034, 0.730)],
        "brake": [(-0.350, 0.168, 1.070), (-0.450, 0.110, 1.070), (-0.520, 0.000, 0.990), (-0.500, -0.060, 0.860), (-0.560, -0.110, 0.700), (-0.590, -0.108, 0.560), (-0.610, -0.100, 0.440), (-0.600, -0.078, 0.392)],
        "speed": [(-0.450, -0.056, 0.940), (-0.505, -0.020, 0.840), (-0.560, 0.060, 0.720), (-0.600, 0.112, 0.560), (-0.640, 0.112, 0.420), (-0.680, 0.090, 0.330)],
    }
    with kit.on("cables"):
        for name, line in lines.items():
            if not kit.light or name in ("clutch", "brake"):
                kit.pipe(line, 0.0045 if name != "brake" else 0.0052, "charcoal", 1.25, sides=6, steps=6)
