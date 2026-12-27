"""The frame and what it carries: the tank, the seat, the covers, the rack, the guards and the stand."""

import math

from bike.front import arc, flap
from bike.kit import SIDE, curve
from bike.places import REAR_AXLE, SHOCK_TOP, both, on_the_fork
from mathutils import Matrix, Vector

# Places along the tank: x, its lowest and highest z, its half width, and how square it is.
TANK = [
    (-0.366, 0.752, 0.800, 0.034, 2.0),
    (-0.352, 0.708, 0.846, 0.086, 2.2),
    (-0.318, 0.674, 0.882, 0.128, 2.4),
    (-0.268, 0.656, 0.902, 0.152, 2.5),
    (-0.205, 0.650, 0.908, 0.162, 2.5),
    (-0.140, 0.648, 0.902, 0.156, 2.5),
    (-0.075, 0.646, 0.886, 0.138, 2.5),
    (-0.010, 0.644, 0.860, 0.120, 2.6),
    (0.055, 0.644, 0.826, 0.106, 2.6),
    (0.108, 0.652, 0.788, 0.094, 2.4),
    (0.136, 0.676, 0.742, 0.070, 2.2),
]
SEAT = [
    (0.082, 0.742, 0.792, 0.048, 2.4),
    (0.100, 0.706, 0.803, 0.082, 2.8),
    (0.160, 0.678, 0.798, 0.112, 3.0),
    (0.240, 0.678, 0.794, 0.132, 3.2),
    (0.320, 0.682, 0.797, 0.143, 3.4),
    (0.375, 0.684, 0.808, 0.147, 3.4),
    (0.425, 0.688, 0.830, 0.147, 3.4),
    (0.520, 0.692, 0.836, 0.144, 3.4),
    (0.620, 0.692, 0.838, 0.140, 3.4),
    (0.700, 0.692, 0.842, 0.130, 3.2),
    (0.752, 0.696, 0.836, 0.112, 3.0),
    (0.778, 0.716, 0.806, 0.080, 2.6),
]


def body(kit):
    frame(kit)
    tank(kit)
    seat(kit)
    covers(kit)
    battery(kit)
    rear(kit)
    rack(kit)
    guards(kit)
    stand(kit)


def slices(kit, places, count):
    """Rings of a soft body, from its places along x."""
    rings = []
    for x, low, high, wide, square in places:
        ring = []
        for i in range(count):
            angle = 2 * math.pi * (i + 0.5) / count - math.pi / 2
            c, s = math.cos(angle), math.sin(angle)
            y = math.copysign(abs(c) ** (2 / square), c) * wide
            z = math.copysign(abs(s) ** (2 / square), s) * (high - low) / 2
            ring.append(Vector((x, y, (low + high) / 2 + z)))
        rings.append(ring)
    return rings


def few(kit, places, chosen):
    return [places[i] for i in chosen] if kit.light else places


def tank(kit):
    count = 10 if kit.light else 28
    plain = ("ripe_plantain", 1.0)
    with kit.on("tank"):

        def striped(_, j):
            # A cream band with a red line under it. The corners go around from the bottom.
            from_the_bottom = min(j, count - 1 - j)
            band = {count // 4 + 1: ("wall_cream", 1.0), count // 4: ("bike_red", 1.0)}
            return band.get(from_the_bottom, plain) if j >= 0 and not kit.light else plain

        kit.loft(slices(kit, few(kit, TANK, (0, 1, 3, 5, 8, 10)), count), "ripe_plantain", look=striped)
        cap = Vector((-0.180, 0, 0.900))
        kit.lathe(cap, (0.05, 0, 1), [(-0.004, 0.046), (0.006, 0.046), (0.008, 0.038), (0.016, 0.037), (0.019, 0.030)], "sheet_metal", 1.2, sides=20)
        if not kit.light:
            kit.box(cap + Vector((0, 0, 0.021)), (0.044, 0.012, 0.008), "sheet_metal", 0.85, cut=0.002)
            # The seam where the two halves of the tank meet.
            kit.tube([(x, 0, high + 0.001) for x, _, high, _, _ in TANK[2:4]], 0.003, "ripe_plantain", 0.85, sides=5)


def seams(places):
    """The same seat with seams across it."""
    padded = []
    for one, two in zip(places, places[1:]):
        padded.append(one)
        if 0.2 < one[0] < 0.7:
            x, low, high, wide, square = ((a + b) / 2 for a, b in zip(one, two))
            for shift, deep in ((-0.007, 0), (0, 0.006), (0.007, 0)):
                padded.append((x + shift, low, high - deep, wide - deep * 0.6, square))
    return [*padded, places[-1]]


def seat(kit):
    count = 10 if kit.light else 24
    places = few(kit, SEAT, (0, 2, 5, 6, 9, 11))
    if not kit.light:
        places = seams(SEAT)
    with kit.on("seat"):
        kit.loft(slices(kit, places, count), "charcoal", 1.35)
        if not kit.light:
            for _, side in both():
                edge = [(x, side * (wide + 0.001), low + 0.022) for x, low, _, wide, _ in SEAT[2:-1]]
                kit.tube(edge, 0.0035, "bike_red", 0.95, sides=5)
            # The strap that the client holds.
            strap = [(0.395, y, z) for y, z in ((-0.152, 0.716), (-0.150, 0.780), (-0.110, 0.820), (0, 0.826), (0.110, 0.820), (0.150, 0.780), (0.152, 0.716))]
            rings = [[Vector(p) + Vector((x, 0, 0)) + (Vector(p) - Vector((0.395, 0, 0.74))).normalized() * o for x, o in ((-0.013, 0), (0.013, 0), (0.013, 0.005), (-0.013, 0.005))] for p in strap]
            kit.loft(rings, "charcoal", 2.0)


def frame(kit):
    paint = ("charcoal", 1.3)
    with kit.on("frame"):
        kit.lathe(on_the_fork(-0.080, 0, 0), on_the_fork(1, 0, 0) - on_the_fork(0, 0, 0), [(0, 0.031), (0.008, 0.028), (0.158, 0.028), (0.166, 0.031)], *paint, sides=14)
        kit.pipe([on_the_fork(0.020, 0, -0.02), (-0.250, 0, 0.720), (-0.050, 0, 0.690), (0.120, 0, 0.660)], 0.022, *paint, sides=10, steps=3)
        kit.pipe([on_the_fork(-0.055, 0, -0.02), (-0.350, 0, 0.600), (-0.252, 0, 0.330), (-0.225, 0, 0.292)], 0.019, *paint, sides=10, steps=3)
        kit.small(kit.tube, [on_the_fork(-0.050, 0, -0.03), (-0.300, 0, 0.700)], 0.014, *paint, sides=6)
        for _, side in both():
            kit.pipe([(-0.232, side * 0.012, 0.300), (-0.190, side * 0.060, 0.250), (-0.080, side * 0.076, 0.238), (0.090, side * 0.080, 0.240), (0.142, side * 0.084, 0.290), (0.150, side * 0.088, 0.420), (0.120, side * 0.080, 0.560), (0.080, side * 0.050, 0.655)], 0.0135, *paint, sides=8, steps=4)
            kit.pipe([(0.060, side * 0.040, 0.660), (0.180, side * 0.094, 0.662), (0.420, side * 0.106, 0.664), (0.640, side * 0.100, 0.676), (0.850, side * 0.070, 0.690)], 0.0125, *paint, sides=8, steps=3)
            kit.tube([(0.150, side * 0.088, 0.400), (0.300, side * 0.100, 0.560), (0.420, side * 0.106, 0.660)], 0.011, *paint, sides=8)
            # The plate that holds the swingarm and the engine.
            plate = [(0.108, 0.300), (0.172, 0.300), (0.182, 0.360), (0.166, 0.430), (0.118, 0.430)]
            kit.small(kit.plate, plate, [(side * 0.080, 1), (side * 0.092, 1)], *paint)
            kit.small(kit.lathe, (0.140, side * 0.090, 0.360), SIDE * side, [(0, 0.015), (0.008, 0.015), (0.009, 0.010), (0.016, 0.010)], "sheet_metal", 0.8, sides=6)
            top = SHOCK_TOP * Vector((1, side, 1))
            kit.tube([(top.x + 0.01, side * 0.100, 0.664), top], 0.012, *paint, sides=8)
        kit.small(kit.tube, [(0.640, -0.100, 0.676), (0.640, 0.100, 0.676)], 0.011, *paint, sides=8)
        # It holds the front of the engine.
        kit.box((-0.205, 0, 0.400), (0.150, 0.036, 0.034), *paint, cut=0.008)


def covers(kit):
    outline = [(0.012, 0.650), (0.040, 0.600), (0.092, 0.542), (0.150, 0.508), (0.228, 0.476), (0.262, 0.494), (0.318, 0.570), (0.368, 0.648), (0.360, 0.676), (0.230, 0.684), (0.080, 0.688), (0.024, 0.676)]
    for name, side in both():
        with kit.on(f"side_cover_{name}"):
            layers = [(side * 0.100, 0.985), (side * 0.120, 1.0), (side * 0.138, 0.93), (side * 0.146, 0.80)]
            kit.plate(outline, layers if not kit.light else layers[1::2], "bike_red", 1.0, middle=(0.195, 0.600))
            if kit.light:
                continue
            # A cream badge, two screws and slots for the air.
            badge = [(0.110, 0.622), (0.250, 0.606), (0.300, 0.634), (0.290, 0.652), (0.112, 0.656)]
            kit.plate(badge, [(side * 0.144, 1), (side * 0.1485, 1)], "wall_cream", 1.0)
            for i in range(4):
                kit.box((0.176 + i * 0.022, side * 0.144, 0.560 + i * 0.002), (0.008, 0.010, 0.046 - i * 0.004), "charcoal", 1.2, Matrix.Rotation(0.35, 3, "Y"))
            for x, z in ((0.070, 0.660), (0.330, 0.662)):
                kit.bolt((x, side * 0.137, z), SIDE * side, 0.008, 0.005, shade=1.1)


def battery(kit):
    """Under the covers: the box that filters the air on the right, the battery on the left."""
    with kit.on("frame"):
        kit.box((0.205, 0.030, 0.575), (0.200, 0.120, 0.150), "charcoal", 1.5, cut=0.020)
        kit.box((0.300, -0.045, 0.485), (0.130, 0.090, 0.008), "charcoal", 1.5)
    with kit.on("battery"):
        kit.box((0.300, -0.050, 0.540), (0.112, 0.068, 0.100), "charcoal", 2.2, cut=0.006)
        kit.box((0.300, -0.050, 0.594), (0.114, 0.070, 0.010), "cloth_blue", 1.0)
        if not kit.light:
            for x, colour in ((0.264, "bike_red"), (0.336, "charcoal")):
                kit.lathe((x, -0.062, 0.598), (0, 0, 1), [(0, 0.008), (0.012, 0.007)], colour, 1.2, sides=8)
                kit.pipe([(x, -0.062, 0.608), (x + 0.010, -0.040, 0.632), (0.300, -0.010, 0.650)], 0.0035, colour, 1.0, sides=5, steps=4)
            kit.box((0.300, -0.050, 0.545), (0.020, 0.074, 0.110), "charcoal", 1.2)


def rear(kit):
    with kit.on("mudguard_rear"):
        arc(kit, REAR_AXLE, 0.352, math.radians(152), math.radians(26), 0.068, "sheet_metal", 1.08, 18)
        flap(kit, (0.892, 0.470), (0.962, 0.288), 0.064, 0.074)
    tail(kit)
    with kit.on("frame"):
        for _, side in both():
            kit.tube([(0.835, side * 0.030, 0.690), (0.835, side * 0.080, 0.655)], 0.009, "charcoal", 1.4, sides=6)
            kit.small(kit.tube, [(0.850, side * 0.045, 0.690), (0.888, side * 0.045, 0.620)], 0.006, "charcoal", 1.4, sides=6)


def tail(kit):
    """The red lamp and the number plate."""
    with kit.on("tail_lamp"):
        kit.box((0.866, 0, 0.700), (0.030, 0.104, 0.076), "charcoal", 1.6, cut=0.008)
        shape = [(0.878, 0.050, 0.036), (0.908, 0.050, 0.036), (0.922, 0.042, 0.028)]
        kit.loft([[Vector((x, y, 0.702 + z)) for y, z in ((-w, -h), (w, -h), (w, h), (-w, h))] for x, w, h in shape], "bike_red", 1.15)
        if not kit.light:
            for z in (-0.013, 0.013):
                kit.box((0.918, 0, 0.702 + z), (0.012, 0.086, 0.003), "bike_red", 0.7)
            kit.box((0.892, 0, 0.6625), (0.020, 0.060, 0.006), "wall_cream", 1.0)
    with kit.on("plate"):
        lean = Matrix.Rotation(-0.36, 3, "Y")
        kit.box((0.908, 0, 0.592), (0.004, 0.176, 0.098), "wall_cream", 1.0, lean)
        kit.box((0.905, 0, 0.592), (0.004, 0.186, 0.108), "charcoal", 1.3, lean)
        if not kit.light:
            for y in (-0.066, 0.066):
                kit.bolt(Vector((0.908, y, 0.592)) + lean @ Vector((0.002, 0, 0.034)), lean @ Vector((1, 0, 0)), 0.006, 0.003)


def rack(kit):
    metal = ("sheet_metal", 1.05)
    with kit.on("rack"):
        for _, side in both():
            kit.pipe([(0.405, side * 0.140, 0.660), (0.480, side * 0.158, 0.690), (0.560, side * 0.164, 0.760), (0.640, side * 0.160, 0.806), (0.790, side * 0.158, 0.822), (0.950, side * 0.140, 0.836), (0.990, side * 0.090, 0.838), (0.996, 0, 0.838)], 0.0095, *metal, sides=8, steps=4)
            kit.tube([(0.800, side * 0.157, 0.822), (0.700, side * 0.150, 0.740), (0.600, side * 0.112, 0.676)], 0.008, *metal, sides=8)
            for y in (0.048, 0.098):
                kit.tube([(0.806, side * y, 0.826), (0.994 if y < 0.09 else 0.984, side * y, 0.842)], 0.0065, *metal, sides=6)
            kit.small(kit.pipe, [(0.930, side * 0.144, 0.830), (0.936, side * 0.146, 0.796), (0.950, side * 0.146, 0.786), (0.964, side * 0.144, 0.798)], 0.005, *metal, sides=6, steps=3)
        for x, z in ((0.806, 0.822), (0.900, 0.829)):
            kit.tube([(x, -0.156, z), (x, 0.156, z)], 0.0085, *metal, sides=8)
        if not kit.light:
            # A strip of inner tube, ready for the next load.
            for x in (0.852, 0.868):
                line = [(x, y, z) for y, z in ((-0.160, 0.812), (-0.168, 0.832), (-0.140, 0.846), (0, 0.850), (0.140, 0.846), (0.168, 0.832), (0.160, 0.812))]
                kit.tube(curve(line, 2), 0.007, "charcoal", 1.1, sides=6, flat=0.45)


GUARD = [(0.590, 0.115, 0.660), (0.640, 0.190, 0.600), (0.676, 0.222, 0.500), (0.660, 0.222, 0.400), (0.610, 0.216, 0.356), (0.480, 0.212, 0.350), (0.330, 0.200, 0.350), (0.220, 0.150, 0.350), (0.150, 0.100, 0.348)]


def guards(kit, loop=GUARD):
    """The bar in front of the engine, and on each side the bar of the step. `loop` is the right one."""
<<<<<<< HEAD
    bumper(kit)
    steps(kit, loop)


def bumper(kit):
=======
>>>>>>> origin/main
    metal = ("sheet_metal", 1.08)
    with kit.on("guard_front"):
        for _, side in both():
            kit.pipe([(-0.300, 0, 0.606), (-0.312, side * 0.120, 0.606), (-0.318, side * 0.232, 0.584), (-0.322, side * 0.276, 0.510), (-0.316, side * 0.274, 0.420), (-0.296, side * 0.224, 0.350), (-0.264, side * 0.110, 0.326), (-0.238, 0, 0.326)], 0.0125, *metal, sides=10, steps=5)
            if not kit.light:
                kit.tube([(-0.3215, side * 0.277, 0.494), (-0.3185, side * 0.277, 0.436)], 0.0195, "charcoal", 1.3, sides=10)
        kit.box((-0.300, 0, 0.606), (0.040, 0.060, 0.034), "sheet_metal", 0.8, cut=0.006)


def steps(kit, loop=GUARD):
    metal = ("sheet_metal", 1.08)
    for name, side in both():
        with kit.on(f"guard_{name}"):
            kit.pipe([(x, side * y, z) for x, y, z in loop], 0.0105, *metal, sides=8, steps=4)
            # The step for the feet of the clients.
            kit.box((0.500, side * 0.192, 0.366), (0.250, 0.062, 0.010), "sheet_metal", 0.85)
            if not kit.light:
                for i in range(7):
                    kit.box((0.400 + i * 0.034, side * 0.192, 0.373), (0.008, 0.052, 0.006), "charcoal", 1.4)


def stand(kit):
    with kit.on("stand"):
        kit.tube([(0.100, -0.082, 0.222), (0.100, 0.082, 0.222)], 0.011, "charcoal", 1.4, sides=8)
        for _, side in both():
            kit.tube([(0.100, side * 0.070, 0.220), (0.103, side * 0.090, 0.130), (0.108, side * 0.112, 0.026)], 0.0105, "charcoal", 1.4, sides=8)
            kit.box((0.106, side * 0.116, 0.020), (0.050, 0.034, 0.010), "charcoal", 1.6)
        kit.small(kit.tube, [(0.103, -0.088, 0.132), (0.103, 0.088, 0.132)], 0.008, "charcoal", 1.4, sides=6)
        kit.small(kit.tube, [(0.104, -0.100, 0.060), (0.116, -0.158, 0.048)], 0.007, "charcoal", 1.4, sides=6)
        if not kit.light:
            kit.spring((0.096, 0.060, 0.215), (0.100, 0.066, 0.140), 0.008, 0.0022, 9, "sheet_metal", 0.9)
