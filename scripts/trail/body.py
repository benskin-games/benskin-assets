"""The frame of the trail bike and what it carries: a slim tank, a long flat seat, high mudguards."""

import math

from bike.body import few, guards, rack, seams, slices
from bike.front import flap
from bike.kit import SIDE
from bike.places import both
from mathutils import Matrix, Vector
from trail.front import sheet
from trail.places import SHOCK_TOP, on_the_fork

# Places along the tank: x, its lowest and highest z, its half width, and how square it is.
TANK = [
    (-0.352, 0.762, 0.806, 0.030, 2.0),
    (-0.340, 0.716, 0.850, 0.074, 2.3),
    (-0.308, 0.678, 0.888, 0.112, 2.6),
    (-0.258, 0.658, 0.909, 0.136, 2.8),
    (-0.195, 0.648, 0.915, 0.145, 2.9),
    (-0.130, 0.646, 0.905, 0.141, 2.9),
    (-0.065, 0.646, 0.882, 0.127, 2.9),
    (0.000, 0.648, 0.851, 0.111, 2.8),
    (0.058, 0.650, 0.816, 0.097, 2.6),
    (0.110, 0.660, 0.780, 0.083, 2.4),
    (0.136, 0.680, 0.742, 0.060, 2.2),
]
SEAT = [
    (0.080, 0.742, 0.794, 0.044, 2.4),
    (0.100, 0.708, 0.806, 0.074, 2.8),
    (0.160, 0.688, 0.802, 0.096, 3.0),
    (0.240, 0.690, 0.799, 0.112, 3.2),
    (0.320, 0.694, 0.801, 0.122, 3.4),
    (0.375, 0.698, 0.810, 0.126, 3.4),
    (0.430, 0.706, 0.826, 0.128, 3.4),
    (0.520, 0.714, 0.836, 0.128, 3.4),
    (0.620, 0.718, 0.838, 0.126, 3.4),
    (0.720, 0.722, 0.841, 0.118, 3.2),
    (0.772, 0.728, 0.834, 0.102, 3.0),
    (0.798, 0.746, 0.806, 0.072, 2.6),
]
# The bar of the step, inside the pot of the exhaust.
STEP = [(0.560, 0.102, 0.682), (0.594, 0.150, 0.590), (0.616, 0.202, 0.500), (0.616, 0.216, 0.410), (0.590, 0.216, 0.358), (0.480, 0.212, 0.350), (0.330, 0.200, 0.350), (0.220, 0.150, 0.350), (0.150, 0.100, 0.348)]
# The middle line of the rear mudguard: x, z and half its width.
GUARD = [(0.318, 0.560, 0.056), (0.348, 0.622, 0.062), (0.408, 0.668, 0.068), (0.500, 0.693, 0.072), (0.610, 0.699, 0.074), (0.710, 0.697, 0.076), (0.790, 0.684, 0.074), (0.850, 0.662, 0.068), (0.876, 0.648, 0.060)]


def body(kit):
    frame(kit)
    tank(kit)
    seat(kit)
    covers(kit)
    battery(kit)
    rear(kit)
    rack(kit)
    guards(kit, STEP)
    stand(kit)


def tank(kit):
    count = 10 if kit.light else 28
    plain = ("wall_cream", 1.0)
    with kit.on("tank"):

        def striped(i, j):
            # Red on the lower half, with a yellow line over it. The corners go around from the bottom.
            if j < 0:
                return plain
            from_the_bottom = min(j, count - 1 - j)
            if kit.light:
                return ("bike_red", 1.0) if from_the_bottom in (1, 2) and i > 0 else plain
            if count // 4 - 2 <= from_the_bottom < count // 4 + 1 and i > 0:
                return ("bike_red", 1.0)
            return ("ripe_plantain", 1.0) if from_the_bottom == count // 4 + 1 and i > 0 else plain

        kit.loft(slices(kit, few(kit, TANK, (0, 1, 3, 5, 8, 10)), count), "wall_cream", look=striped)
        cap = Vector((-0.180, 0, 0.908))
        kit.lathe(cap, (0.05, 0, 1), [(-0.004, 0.044), (0.008, 0.044), (0.010, 0.040), (0.022, 0.038), (0.026, 0.028)], "charcoal", 1.7, sides=20)
        if not kit.light:
            for i in range(8):
                way = Matrix.Rotation(2 * math.pi * i / 8, 3, "Z") @ Vector((1, 0, 0))
                kit.tube([cap + way * 0.041 + Vector((0, 0, 0.000)), cap + way * 0.040 + Vector((0, 0, 0.020))], 0.004, "charcoal", 1.5, sides=5)
            kit.pipe([cap + Vector((0, 0, 0.024)), cap + Vector((-0.020, 0.004, 0.050)), (-0.262, 0.014, 0.948), (-0.330, 0.018, 0.935)], 0.0040, "charcoal", 1.4, sides=6, steps=4)


def seat(kit):
    count = 10 if kit.light else 24
    places = few(kit, SEAT, (0, 2, 5, 6, 9, 11)) if kit.light else seams(SEAT)
    with kit.on("seat"):
        kit.loft(slices(kit, places, count), "charcoal", 1.35)
        if kit.light:
            return
        for _, side in both():
            edge = [(x, side * (wide + 0.001), low + 0.020) for x, low, _, wide, _ in SEAT[2:-1]]
            kit.tube(edge, 0.0035, "wall_cream", 0.95, sides=5)
        strap = [(y, z) for y, z in ((-0.131, 0.726), (-0.129, 0.784), (-0.096, 0.818), (0, 0.824), (0.096, 0.818), (0.129, 0.784), (0.131, 0.726))]
        rings = [[Vector((0.395 + x, y, z)) + Vector((0, y, z - 0.74)).normalized() * o for x, o in ((-0.013, 0), (0.013, 0), (0.013, 0.005), (-0.013, 0.005))] for y, z in strap]
        kit.loft(rings, "charcoal", 2.0)


def frame(kit):
    paint = ("charcoal", 1.3)
    with kit.on("frame"):
        kit.lathe(on_the_fork(-0.016, 0, 0), on_the_fork(1, 0, 0) - on_the_fork(0, 0, 0), [(0, 0.031), (0.008, 0.028), (0.114, 0.028), (0.122, 0.031)], *paint, sides=14)
        kit.pipe([on_the_fork(0.050, 0, -0.02), (-0.250, 0, 0.740), (-0.050, 0, 0.690), (0.120, 0, 0.660)], 0.022, *paint, sides=10, steps=3)
        kit.pipe([on_the_fork(0.004, 0, -0.02), (-0.328, 0, 0.640), (-0.246, 0, 0.350), (-0.228, 0, 0.292)], 0.020, *paint, sides=10, steps=3)
        kit.small(kit.tube, [on_the_fork(0.010, 0, -0.03), (-0.300, 0, 0.700)], 0.014, *paint, sides=6)
        for _, side in both():
            kit.pipe([(-0.238, side * 0.012, 0.300), (-0.190, side * 0.060, 0.250), (-0.080, side * 0.076, 0.238), (0.090, side * 0.080, 0.240), (0.142, side * 0.084, 0.290), (0.150, side * 0.088, 0.420), (0.120, side * 0.080, 0.560), (0.080, side * 0.050, 0.655)], 0.0135, *paint, sides=8, steps=4)
            kit.pipe([(0.060, side * 0.040, 0.660), (0.180, side * 0.090, 0.668), (0.420, side * 0.103, 0.672), (0.640, side * 0.099, 0.684), (0.850, side * 0.066, 0.706)], 0.0125, *paint, sides=8, steps=3)
            kit.tube([(0.150, side * 0.088, 0.400), (0.290, side * 0.098, 0.560), (0.390, side * 0.100, 0.668)], 0.011, *paint, sides=8)
            plate = [(0.108, 0.300), (0.172, 0.300), (0.182, 0.360), (0.166, 0.430), (0.118, 0.430)]
            kit.small(kit.plate, plate, [(side * 0.080, 1), (side * 0.092, 1)], *paint)
            kit.small(kit.lathe, (0.140, side * 0.090, 0.360), SIDE * side, [(0, 0.015), (0.008, 0.015), (0.009, 0.010), (0.016, 0.010)], "sheet_metal", 0.8, sides=6)
            top = SHOCK_TOP * Vector((1, side, 1))
            kit.tube([(top.x + 0.006, side * 0.100, 0.674), top], 0.012, *paint, sides=8)
        kit.box((-0.205, 0, 0.400), (0.150, 0.036, 0.034), *paint, cut=0.008)


def covers(kit):
    outline = [(0.040, 0.664), (0.070, 0.618), (0.118, 0.572), (0.178, 0.546), (0.252, 0.556), (0.300, 0.596), (0.344, 0.652), (0.340, 0.680), (0.210, 0.688), (0.066, 0.686)]
    for name, side in both():
        with kit.on(f"side_cover_{name}"):
            layers = [(side * 0.098, 0.985), (side * 0.114, 1.0), (side * 0.130, 0.93), (side * 0.137, 0.82)]
            kit.plate(outline, layers if not kit.light else layers[1::2], "bike_red", 1.0, middle=(0.195, 0.626))
            if kit.light:
                continue
            # The oval for a number, as on a bike that races.
            oval = [(0.196 + 0.066 * math.cos(a) + 0.010 * math.sin(a), 0.626 + 0.040 * math.sin(a)) for a in (2 * math.pi * i / 20 for i in range(20))]
            kit.plate(oval, [(side * 0.134, 1), (side * 0.1395, 1)], "wall_cream", 1.0)
            for x, z in ((0.076, 0.664), (0.316, 0.664)):
                kit.bolt((x, side * 0.128, z), SIDE * side, 0.008, 0.005, shade=1.1)


def battery(kit):
    with kit.on("frame"):
        kit.box((0.176, 0.024, 0.590), (0.150, 0.110, 0.130), "charcoal", 1.5, cut=0.020)
        kit.box((0.230, -0.045, 0.492), (0.110, 0.080, 0.008), "charcoal", 1.5)
    with kit.on("battery"):
        kit.box((0.230, -0.058, 0.542), (0.096, 0.052, 0.092), "charcoal", 2.2, cut=0.006)
        kit.box((0.230, -0.058, 0.592), (0.098, 0.054, 0.010), "cloth_blue", 1.0)


def rear(kit):
    with kit.on("mudguard_rear"):
        sheet(kit, GUARD, "wall_cream", deep=0.022, smooth=False)
        flap(kit, (0.868, 0.640), (0.924, 0.420), 0.056, 0.070)
    with kit.on("tail_lamp"):
        kit.box((0.866, 0, 0.700), (0.030, 0.104, 0.072), "charcoal", 1.6, cut=0.008)
        shape = [(0.878, 0.050, 0.034), (0.908, 0.050, 0.034), (0.922, 0.042, 0.026)]
        kit.loft([[Vector((x, y, 0.702 + z)) for y, z in ((-w, -h), (w, -h), (w, h), (-w, h))] for x, w, h in shape], "bike_red", 1.15)
        if not kit.light:
            for z in (-0.013, 0.013):
                kit.box((0.918, 0, 0.702 + z), (0.012, 0.086, 0.003), "bike_red", 0.7)
    with kit.on("plate"):
        lean = Matrix.Rotation(-0.36, 3, "Y")
        kit.box((0.918, 0, 0.592), (0.004, 0.176, 0.098), "wall_cream", 1.0, lean)
        kit.box((0.915, 0, 0.592), (0.004, 0.186, 0.108), "charcoal", 1.3, lean)
        if not kit.light:
            for y in (-0.066, 0.066):
                kit.bolt(Vector((0.918, y, 0.592)) + lean @ Vector((0.002, 0, 0.034)), lean @ Vector((1, 0, 0)), 0.006, 0.003)
    with kit.on("frame"):
        for _, side in both():
            kit.tube([(0.850, side * 0.050, 0.706), (0.880, side * 0.050, 0.752)], 0.008, "charcoal", 1.4, sides=6)
            kit.small(kit.tube, [(0.868, side * 0.046, 0.672), (0.902, side * 0.045, 0.624)], 0.006, "charcoal", 1.4, sides=6)


def stand(kit):
    """It is longer than that of the other bike, because this one stands higher."""
    with kit.on("stand"):
        kit.tube([(0.100, -0.082, 0.222), (0.100, 0.082, 0.222)], 0.011, "charcoal", 1.4, sides=8)
        for _, side in both():
            kit.tube([(0.100, side * 0.070, 0.220), (0.104, side * 0.092, 0.100), (0.110, side * 0.122, -0.056)], 0.0110, "charcoal", 1.4, sides=8)
            kit.box((0.108, side * 0.126, -0.062), (0.060, 0.040, 0.010), "charcoal", 1.6)
        kit.small(kit.tube, [(0.104, -0.094, 0.090), (0.104, 0.094, 0.090)], 0.008, "charcoal", 1.4, sides=6)
        kit.small(kit.tube, [(0.106, -0.108, 0.000), (0.120, -0.172, -0.014)], 0.007, "charcoal", 1.4, sides=6)
        if not kit.light:
            kit.spring((0.096, 0.060, 0.215), (0.100, 0.068, 0.130), 0.008, 0.0024, 5, "sheet_metal", 0.9)
