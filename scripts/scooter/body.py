"""The body of the scooter: a leg shield, a flat floor, a smooth tail with the seat, and the rack."""

import math

from bike.body import SEAT, few, rack, seams, slices, stand, steps, tail
from bike.front import arc, flap
from bike.kit import SIDE, curve
from bike.places import both
from mathutils import Matrix, Vector
from scooter.places import FLOOR, REAR_AXLE, SHOCK_TOP

# The leg shield from its foot to its top: z, x of its front and of its back, half its width.
SHIELD = [
    (0.262, -0.318, -0.262, 0.182),
    (0.310, -0.342, -0.272, 0.192),
    (0.380, -0.366, -0.292, 0.198),
    (0.460, -0.392, -0.312, 0.201),
    (0.540, -0.428, -0.326, 0.203),
    (0.610, -0.468, -0.334, 0.203),
    (0.690, -0.494, -0.338, 0.197),
    (0.770, -0.482, -0.336, 0.180),
    (0.840, -0.456, -0.332, 0.152),
    (0.885, -0.432, -0.332, 0.118),
    (0.908, -0.412, -0.336, 0.082),
]
# The tail: x, its lowest and highest z, half its width, and how square it is.
TAIL = [
    (0.100, 0.300, 0.560, 0.096, 3.0),
    (0.122, 0.284, 0.668, 0.122, 3.2),
    (0.170, 0.290, 0.722, 0.136, 3.4),
    (0.230, 0.330, 0.736, 0.142, 3.4),
    (0.290, 0.440, 0.740, 0.146, 3.4),
    (0.350, 0.540, 0.742, 0.148, 3.2),
    (0.430, 0.584, 0.742, 0.148, 3.0),
    (0.560, 0.592, 0.742, 0.142, 2.8),
    (0.680, 0.594, 0.740, 0.128, 2.6),
    (0.780, 0.606, 0.736, 0.106, 2.4),
    (0.850, 0.632, 0.730, 0.078, 2.2),
    (0.874, 0.655, 0.718, 0.052, 2.0),
]
# One side panel, seen from the side, and its middle.
PANEL = [(0.128, 0.400), (0.150, 0.330), (0.196, 0.312), (0.262, 0.352), (0.340, 0.430), (0.440, 0.496), (0.560, 0.536), (0.690, 0.572), (0.800, 0.616), (0.858, 0.662), (0.850, 0.700), (0.760, 0.706), (0.620, 0.694), (0.460, 0.672), (0.320, 0.640), (0.210, 0.588), (0.150, 0.506)]
MIDDLE = (0.440, 0.590)


def smooth(places, steps):
    """More places between these, on a smooth line through them. A place may hold five numbers."""
    first = curve([place[:3] for place in places], steps)
    rest = curve([(*place[3:], 0, 0)[:3] for place in places], steps)
    return [(*a, *b)[: len(places[0])] for a, b in zip(first, rest)]


def body(kit):
    shield(kit)
    floor(kit)
    middle(kit)
    seat(kit)
    panels(kit)
    battery(kit)
    rear(kit)
    rack(kit)
    bars(kit)
    steps(kit)
    stand(kit)


def shield(kit):
    """It keeps rain, mud and wind off the legs. Green in front, cream at its sides."""
    places = few(kit, SHIELD, (0, 2, 4, 6, 8, 10)) if kit.light else smooth(SHIELD, 3)
    across = [-1, -0.93, -0.80, -0.62, -0.42, -0.21, 0, 0.21, 0.42, 0.62, 0.80, 0.93, 1] if not kit.light else [-1, -0.62, 0, 0.62, 1]
    rings = []
    for z, ahead, behind, wide in places:
        outer = [Vector((ahead + (behind - ahead) * 0.80 * abs(t) ** 2.4, t * wide, z)) for t in across]
        # The back is hollow, so that there is room for the knees.
        inner = [Vector((behind - 0.012 * (1 - t * t), t * wide * 0.97, z)) for t in reversed(across)]
        rings.append(outer + inner)
    count = len(across)

    def look(_, j):
        if j >= count - 1 or j < 0:
            return ("foliage", 0.85)
        return ("foliage", 1.0) if abs(across[j] + across[j + 1]) / 2 < 0.62 else ("wall_cream", 1.0)

    with kit.on("tank"):
        kit.loft(rings, "foliage", look=look)
        if kit.light:
            return
        # Slots for the air, a small ridge, and the box for gloves with its lock.
        for i in range(4):
            wide = 0.120 - i * 0.022
            x = -0.404 - i * 0.0125
            kit.box((x, 0, 0.478 + i * 0.026), (0.020, wide, 0.009), "charcoal", 1.2, cut=0.003)
        for _, side in both():
            kit.tube([(-0.489, side * 0.004, 0.740), (-0.482, side * 0.038, 0.766)], 0.006, "wall_cream", 1.0, sides=5)
        kit.box((-0.326, 0, 0.660), (0.030, 0.230, 0.150), "charcoal", 1.7, cut=0.010)
        kit.box((-0.309, 0, 0.728), (0.008, 0.170, 0.008), "charcoal", 1.2)
        kit.lathe((-0.314, 0.070, 0.690), (1, 0, 0), [(0, 0.011), (0.006, 0.010)], "sheet_metal", 1.1, sides=10)
        # The hook for a bag.
        kit.pipe([(-0.334, 0, 0.782), (-0.300, 0, 0.774), (-0.288, 0, 0.790), (-0.292, 0, 0.808)], 0.005, "sheet_metal", 1.1, sides=6, steps=3)


def floor(kit):
    """Cream sides, and black rubber where the feet stand."""
    places = [(-0.322, 0.236, 0.276, 0.176, 4), (-0.300, 0.218, 0.284, 0.206, 6), (-0.200, 0.212, 0.285, 0.226, 7), (0.040, 0.212, 0.285, 0.230, 7), (0.120, 0.214, 0.287, 0.214, 7), (0.180, 0.224, 0.300, 0.180, 6), (0.216, 0.250, 0.300, 0.140, 4)]
    with kit.on("frame"):
        kit.loft(slices(kit, few(kit, places, (0, 1, 3, 5, 6)), 8 if kit.light else 20), "wall_cream", 1.0)
        outline = [(-0.268, -0.196), (0.060, -0.206), (0.108, -0.190), (0.108, 0.190), (0.060, 0.206), (-0.268, 0.196)]
        kit.loft([[Vector((x, y, z)) for x, y in outline] for z in (0.280, FLOOR)], "charcoal", 1.5)
        if not kit.light:
            for i in range(11):
                y = (i - 5) * 0.034
                kit.box((-0.080, y, FLOOR + 0.001), (0.330, 0.012, 0.006), "charcoal", 1.9)
        # Under the floor: the two tubes of the frame.
        for _, side in both():
            kit.pipe([(-0.300, side * 0.070, 0.262), (-0.262, side * 0.078, 0.214), (0.000, side * 0.084, 0.206), (0.160, side * 0.086, 0.216), (0.250, side * 0.090, 0.330)], 0.0125, "charcoal", 1.3, sides=8, steps=3)


def middle(kit):
    with kit.on("frame"):
        kit.loft(slices(kit, few(kit, TAIL, (0, 1, 3, 5, 7, 9, 11)) if kit.light else smooth(TAIL, 3), 10 if kit.light else 28), "foliage", 1.0)
        for _, side in both():
            top = SHOCK_TOP * Vector((1, side, 1))
            kit.tube([(top.x, side * 0.080, 0.610), top], 0.012, "charcoal", 1.4, sides=8)


def seat(kit):
    places = few(kit, SEAT, (0, 2, 5, 6, 9, 11)) if kit.light else seams(SEAT)
    # The body below is high, so the seat is not as thick as on the other bikes.
    places = [(x, max(low, 0.722), high, wide, square) for x, low, high, wide, square in places]
    with kit.on("seat"):
        kit.loft(slices(kit, places, 10 if kit.light else 24), "charcoal", 1.35)
        if not kit.light:
            for _, side in both():
                edge = [(x, side * (wide + 0.001), 0.738) for x, _, _, wide, _ in SEAT[2:-1]]
                kit.tube(edge, 0.0035, "charcoal", 2.2, sides=5)


def panels(kit):
    for name, side in both():
        with kit.on(f"side_cover_{name}"):
            layers = [(side * 0.112, 0.97), (side * 0.138, 1.0), (side * 0.154, 0.96), (side * 0.164, 0.86), (side * 0.168, 0.70)]
            outline = PANEL[::2] if kit.light else [(x, z) for x, z, _ in curve([(*p, 0) for p in (*PANEL, PANEL[0])], 3)][:-1]
            kit.plate(outline, layers if not kit.light else layers[1::2], "wall_cream", 1.0, middle=MIDDLE)
            if not kit.light:
                # A line of chrome, and the slots that cool the engine.
                line = [(0.236, 0.548), (0.360, 0.612), (0.520, 0.648), (0.700, 0.668)]
                kit.pipe([(x, side * 0.166, z) for x, z in line], 0.0045, "sheet_metal", 1.2, sides=6, steps=3)
                for i in range(4):
                    kit.box((0.236 + i * 0.026, side * 0.1680, 0.436 + i * 0.020), (0.009, 0.010, 0.056), "charcoal", 1.2, Matrix.Rotation(0.35, 3, "Y"))


def battery(kit):
    with kit.on("battery"):
        kit.box((0.250, -0.060, 0.392), (0.090, 0.060, 0.080), "charcoal", 2.2, cut=0.006)
        kit.box((0.250, -0.060, 0.435), (0.092, 0.062, 0.010), "cloth_blue", 1.0)


def rear(kit):
    with kit.on("mudguard_rear"):
        arc(kit, REAR_AXLE, 0.322, math.radians(128), math.radians(18), 0.066, "charcoal", 1.5, 16)
        flap(kit, (0.868, 0.352), (0.918, 0.200), 0.060, 0.070)
    tail(kit)
    with kit.on("frame"):
        kit.tube([(0.838, 0, 0.660), (0.886, 0, 0.612)], 0.010, "charcoal", 1.4, sides=6)
        for _, side in both():
            kit.small(kit.tube, [(0.770, side * 0.050, 0.620), (0.862, side * 0.052, 0.372)], 0.007, "charcoal", 1.4, sides=6)


def bars(kit):
    """A bent bar on each side of the leg shield, against scratches."""
    with kit.on("guard_front"):
        for _, side in both():
            kit.pipe([(-0.292, side * 0.180, 0.300), (-0.350, side * 0.218, 0.318), (-0.398, side * 0.228, 0.380), (-0.402, side * 0.228, 0.460), (-0.374, side * 0.216, 0.530), (-0.322, side * 0.186, 0.548)], 0.0105, "sheet_metal", 1.08, sides=10, steps=5)
            kit.small(kit.tube, [(-0.4022, side * 0.229, 0.450), (-0.3990, side * 0.229, 0.394)], 0.0165, "charcoal", 1.3, sides=10)
