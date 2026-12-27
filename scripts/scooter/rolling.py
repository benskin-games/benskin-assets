"""What rolls and springs on the scooter: small wheels with ten spokes, and the case of the belt."""

import math

from bike.kit import SIDE
from bike.places import both
from bike.rolling import disc, drum
from mathutils import Matrix, Vector
from scooter.places import FORK_SIDE, FRONT_AXLE, REAR_AXLE, SHOCK_FOOT, SHOCK_TOP, SWING_AT, WHEEL, on_the_fork

SPOKES = 10


def rolling(kit):
    for name, axle in (("front", FRONT_AXLE), ("rear", REAR_AXLE)):
        with kit.on(f"tyre_{name}"):
            tyre(kit, axle)
        with kit.on(f"wheel_{name}"):
            rim(kit, axle)
            if name == "front":
                disc(kit, axle)
    arm(kit)
    belt(kit)
    brakes(kit)
    shocks(kit)


def tyre(kit, axle):
    """Smooth, with thin grooves that lean, for a good road."""
    half = [(0.0, WHEEL), (0.018, WHEEL - 0.002), (0.036, WHEEL - 0.011), (0.047, WHEEL - 0.028), (0.047, WHEEL - 0.044), (0.038, 0.176)]
    profile = [(-y, r) for y, r in reversed(half[1:])] + half
    if kit.light:
        kit.ring(axle, SIDE, [profile[i] for i in (0, 2, 4, 6, 8, 10)], "charcoal", 1.0, sides=36)
        return
    left, right = {2, 3, 4}, {6, 7, 8}

    def is_cut(i, j):
        return (i + abs(j - 5)) % 6 == 0 and (j in left or j in right)

    kit.ring(axle, SIDE, profile, "charcoal", 1.1, sides=84, shift=lambda i, j: -0.005 if is_cut(i, j) else 0)


def rim(kit, axle):
    outer = [(-0.036, 0.180), (-0.038, 0.168), (-0.028, 0.160), (-0.016, 0.147), (0.016, 0.147), (0.028, 0.160), (0.038, 0.168), (0.036, 0.180)]
    kit.ring(axle, SIDE, outer if not kit.light else [outer[i] for i in (0, 3, 4, 7)], "sheet_metal", 1.0, sides=44)
    hub = [(-0.044, 0.026), (-0.040, 0.042), (-0.018, 0.047), (0.018, 0.047), (0.040, 0.042), (0.044, 0.026)]
    kit.lathe(axle, SIDE, hub if not kit.light else hub[1::3], "sheet_metal", 0.82, sides=20)
    kit.small(kit.lathe, axle, SIDE, [(-0.088, 0.010), (0.088, 0.010)], "sheet_metal", 0.7, sides=8)
    for spoke in range(SPOKES if not kit.light else SPOKES // 2):
        turn = Matrix.Rotation(2 * math.pi * spoke / (SPOKES if not kit.light else SPOKES // 2), 3, "Y")
        rings = []
        for out, wide, deep in ((0.040, 0.011, 0.016), (0.100, 0.007, 0.012), (0.152, 0.012, 0.015)):
            corners = [(-wide, -deep), (wide, -deep), (wide, deep), (-wide, deep)]
            rings.append([axle + turn @ Vector((x, y, out)) for x, y in corners])
        kit.loft(rings if not kit.light else rings[::2], "sheet_metal", 1.04)


def arm(kit):
    """Engine and wheel swing on it."""
    with kit.on("swingarm"):
        kit.tube([SWING_AT - SIDE * 0.082, SWING_AT + SIDE * 0.082], 0.020, "charcoal", 1.4, sides=10)
        for _, side in both():
            foot = SHOCK_FOOT * Vector((1, side, 1))
            kit.tube([SWING_AT + SIDE * side * 0.074, (0.330, side * 0.086, 0.262), (0.470, side * 0.088, 0.246), REAR_AXLE + Vector((0.020, side * 0.088, 0))], [0.017, 0.016, 0.016, 0.015], "charcoal", 1.4, sides=8)
            kit.small(kit.tube, [(foot.x, side * 0.088, foot.z - 0.030), (foot.x, side * 0.128, foot.z)], 0.009, "charcoal", 1.4, sides=6)
            kit.small(kit.lathe, REAR_AXLE + SIDE * side * 0.092, SIDE * side, [(0, 0.017), (0.014, 0.017), (0.015, 0.011), (0.024, 0.011)], "sheet_metal", 0.85, sides=6)


def belt(kit):
    """A belt drives the wheel, inside this case on the left. It is the chain of the scooter."""
    front, rear, small, large = Vector((0.300, 0, 0.262)), REAR_AXLE, 0.070, 0.058

    def outline(grow):
        way = rear - front
        tilt = math.atan2(way.z, way.x)
        corners = 5 if kit.light else 11
        line = []
        for middle, r, start in ((rear, large, -math.pi / 2), (front, small, math.pi / 2)):
            for i in range(corners):
                angle = tilt + start + math.pi * i / (corners - 1)
                line.append((middle.x + math.cos(angle) * r * grow, middle.z + math.sin(angle) * r * grow))
        return line

    with kit.on("chain"):
        layers = ((-0.098, 0.96), (-0.106, 1.0), (-0.138, 1.0), (-0.148, 0.90))
        layers = layers if not kit.light else layers[1::2]
        kit.loft([[Vector((x, y, z)) for x, z in outline(grow)] for y, grow in layers], "charcoal", 1.8)
        if kit.light:
            return
        for at, r in ((front, 0.044), (rear, 0.034)):
            kit.lathe(at - SIDE * 0.146, -SIDE, [(0, r), (0.005, r * 0.96), (0.006, r * 0.6)], "sheet_metal", 0.85, sides=20)
        # Ribs that make the case stiff, and its screws.
        for up in (-0.018, 0.0, 0.018):
            kit.tube([(0.366, -0.148, 0.257 + up), (0.500, -0.148, 0.246 + up * 0.8)], 0.0045, "charcoal", 2.2, sides=5)
        for x, z in outline(0.86)[::3]:
            kit.bolt((x, -0.146, z), -SIDE, 0.006, 0.005)


def brakes(kit):
    with kit.on("brake_front"):
        at = FRONT_AXLE + Vector((0.080, -0.056, 0.076))
        turn = Matrix.Rotation(-0.55, 3, "Y")
        kit.box(at - SIDE * 0.018, (0.040, 0.020, 0.066), "sheet_metal", 0.70, turn, cut=0.010)
        kit.box(at + SIDE * 0.012, (0.038, 0.013, 0.060), "sheet_metal", 0.60, turn, cut=0.008)
        for up in (-0.020, 0.020):
            kit.bolt(at + turn @ Vector((0, -0.027, up)), -SIDE, 0.006, 0.004)
        kit.tube([at + Vector((0.004, -0.014, 0.0)), on_the_fork(-0.560, -FORK_SIDE)], 0.008, "sheet_metal", 0.6, sides=6)
    with kit.on("brake_rear"):
        at = drum(kit, REAR_AXLE)
        reach = at + Vector((-0.012, 0.022, -0.050))
        kit.small(kit.tube, [reach, reach + Vector((-0.020, 0.004, -0.030))], [0.009, 0.006], "sheet_metal", 0.95, sides=6)
        kit.small(kit.tube, [reach + Vector((-0.020, 0.004, -0.028)), (0.330, 0.094, 0.176)], 0.0035, "sheet_metal", 1.05, sides=5)


def shocks(kit):
    for name, side in both():
        top, foot = (place * Vector((1, side, 1)) for place in (SHOCK_TOP, SHOCK_FOOT))
        way, long = (foot - top).normalized(), (foot - top).length
        with kit.on(f"shock_{name}"):
            kit.lathe(top, way, [(-0.012, 0.013), (0.010, 0.014), (0.012, 0.025), (0.026, 0.026), (0.030, 0.018), (0.100, 0.017)], "charcoal", 1.7, sides=12)
            kit.lathe(top + way * 0.090, way, [(0, 0.008), (long - 0.120, 0.008)], "sheet_metal", 1.2, sides=8)
            kit.lathe(top + way * (long - 0.062), way, [(0, 0.025), (0.008, 0.025), (0.010, 0.017), (0.050, 0.014), (0.070, 0.013)], "sheet_metal", 0.85, sides=12)
            if kit.light:
                coil = [(0.028 + i * (long - 0.090) / 6, 0.019 if i % 2 else 0.027) for i in range(7)]
                kit.lathe(top, way, coil, "sheet_metal", 1.2, sides=10)
            else:
                kit.spring(top + way * 0.028, top + way * (long - 0.058), 0.0230, 0.0048, 7, "sheet_metal", 1.25)
            for end in (top, foot):
                kit.small(kit.lathe, end, SIDE * side, [(-0.014, 0.014), (0.014, 0.014), (0.015, 0.009), (0.021, 0.009)], "sheet_metal", 0.75, sides=8)
