"""The frame of the tricycle for goods, and what it carries: the tank, two seats, and the steel box with its rail."""

from bike.body import battery, bumper, covers, tank
from bike.engine import exhaust, feet, motor
from bike.places import both
from cargo.places import BACK, BENCH, FLOOR, FRONT, HALF, REAR, REAR_AXLE, SEAT, WHEEL, in_blue
from giant.places import further_back, in_colours
from keke.cab import hang
from mathutils import Vector
from vehicles import tricycle as street
from vehicles.model import Vehicle
from vehicles.trim import plate

BLACK, CUSHION, STEEL, WOOD = ("charcoal", 1.3), ("charcoal", 1.35), ("sheet_metal", 1.05), ("laterite_dust", 0.75)


def body(kit):
    street.frame(kit)
    motor(kit)
    exhaust(kit)
    feet(kit)
    with in_colours(kit, {"ripe_plantain": "cloth_blue"}):
        tank(kit)
    with in_colours(kit, {"bike_red": "cloth_blue"}):
        covers(kit)
    battery(kit)
    bumper(kit)
    goods_box(kit)
    seats(kit)
    steps(kit)
    lamps(kit)
    flaps(kit)


def goods_box(kit):
    """The box of the street tricycle on its beams, the rail around it, and the cases beside the seat."""
    v = Vehicle(1 if kit.light else 2)
    v.kit = kit
    with further_back(kit, BACK), in_blue(kit):
        street.box(v)
        for skin in v.skins:
            hang(kit, "frame", skin)
        street.tool_boxes(v)
    with further_back(kit, BACK), in_blue(kit, "rack"):
        street.rail(v)
    middle, long = (FRONT + REAR) / 2, REAR - FRONT - 0.10
    with kit.on("frame"):
        for _, side in both():
            kit.box((middle, side * 0.270, 0.590), (long, 0.050, 0.075), *BLACK)
            # They hold the arms of the axle.
            kit.box((0.980, side * 0.270, 0.490), (0.060, 0.030, 0.170), *BLACK, cut=0.006)
        for x in (FRONT + 0.120, 1.080, 1.900, REAR - 0.100):
            kit.small(kit.box, (x, 0, 0.590), (0.045, 0.540, 0.050), "charcoal", 1.15)


def seats(kit):
    """The seat of the driver, and a cushion on a board across the box for the client."""
    street.saddle(kit)
    with kit.on("seat"):
        kit.box((BENCH, 0, SEAT - 0.035), (0.340, 0.900, 0.070), *CUSHION, cut=0.022)
        for _, side in both():
            kit.small(kit.tube, [(BENCH - 0.166, 0, SEAT - 0.012), (BENCH - 0.166, side * 0.440, SEAT - 0.012)], 0.006, "bike_red", 0.95, sides=6)
    with kit.on("frame"):
        kit.box((BENCH, 0, SEAT - 0.082), (0.300, 2 * HALF - 0.060, 0.024), *WOOD)
        for _, side in both():
            kit.box((BENCH, side * 0.420, (FLOOR + SEAT - 0.094) / 2), (0.260, 0.030, SEAT - 0.094 - FLOOR), "laterite_dust", 0.60)


def steps(kit):
    """A step under each side of the box: the client climbs in over the edge."""
    for name, side in both():
        with kit.on(f"guard_{name}"):
            for x in (0.660, 0.900):
                kit.tube([(x, side * 0.560, 0.635), (x, side * 0.600, 0.400)], 0.012, *BLACK, sides=8)
            kit.box((0.780, side * 0.605, 0.395), (0.300, 0.110, 0.014), *STEEL)
            for i in range(0 if kit.light else 7):
                kit.box((0.660 + i * 0.040, side * 0.605, 0.404), (0.012, 0.094, 0.006), "charcoal", 1.4)


def lamps(kit):
    """The red lamps and the number on their beam under the box."""
    with kit.on("frame"):
        kit.box((REAR - 0.020, 0, 0.560), (0.040, 1.120, 0.065), *BLACK, cut=0.010)
    with kit.on("tail_lamp"):
        for _, side in both():
            profile = [(-0.010, 0.040), (0.012, 0.040), (0.022, 0.030), (0.025, 0.010)]
            kit.lathe((REAR, side * 0.500, 0.560), (1, 0, 0), profile if not kit.light else profile[1::2], "bike_red", 1.15, sides=20)
    at, size = Vector((REAR + 0.004, 0, 0.560)), (0.360, 0.085)
    if kit.light:
        with kit.on("plate"):
            kit.box(at, (0.012, *size), "wall_cream")
        return
    v = Vehicle(2)
    v.kit = kit
    with in_blue(kit, "plate"):
        plate(v, at, (1, 0, 0), "BO 7306-T", size)


def flaps(kit):
    """A sheet of rubber behind each rear wheel, and one over it, below the box."""
    with kit.on("mudguard_rear"):
        for _, side in both():
            x = REAR_AXLE.x + WHEEL + 0.070
            rings = [[Vector((x + a + d, side * 0.503 + b, z)) for a, b in ((0, -0.080), (0, 0.080), (0.007, 0.080), (0.007, -0.080))] for z, d in ((0.632, 0.0), (0.400, 0.020), (0.200, 0.030))]
            kit.loft(rings, "charcoal", 1.2)
