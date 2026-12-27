"""The long frame that welders made between the wheels, and what it carries: the seat for six, the boards for
their feet, the tank, the rack and the stand."""

from bike.body import SEAT, battery, bumper, covers, few, rack, rear, slices, stand, tank
from bike.kit import SIDE, curve
from bike.places import both, on_the_fork
from giant.places import LONGER, SHOCK_TOP, further_back, in_colours
from mathutils import Vector

STEEL = ("sheet_metal", 1.02)
JOINT = ("bike_red", 1.0)
# The long tubes of the frame: how far aside they are, and how high.
ASIDE, TOP, FOOT = 0.100, 0.664, 0.280
# Where the braces meet the upper and the lower tube.
UPPER = (0.420, 0.720, 1.020, 1.320)
LOWER = (0.270, 0.570, 0.870, 1.170)
# The board for the feet: where it starts and ends, how far aside its middle is, and how high.
BOARD = (0.330, 1.850, 0.196, 0.366)


def body(kit):
    frame(kit)
    with in_colours(kit, {"ripe_plantain": "cloth_blue", "wall_cream": "cloth_blue", "bike_red": "cloth_blue"}):
        tank(kit)
    seat(kit)
    with in_colours(kit, {"bike_red": "charcoal", "wall_cream": "bike_red"}):
        covers(kit)
    battery(kit)
    with further_back(kit):
        rear(kit)
        rack(kit)
    struts(kit)
    bumper(kit)
    boards(kit)
    stand(kit)


def frame(kit):
    paint = ("charcoal", 1.3)
    with kit.on("frame"):
        head = on_the_fork(1, 0, 0) - on_the_fork(0, 0, 0)
        kit.lathe(on_the_fork(-0.080, 0, 0), head, [(0, 0.031), (0.008, 0.028), (0.158, 0.028), (0.166, 0.031)], *paint, sides=14)
        kit.pipe([on_the_fork(0.020, 0, -0.02), (-0.250, 0, 0.720), (-0.050, 0, 0.690), (0.120, 0, 0.660)], 0.022, *paint, sides=10, steps=3)
        kit.pipe([on_the_fork(-0.055, 0, -0.02), (-0.350, 0, 0.600), (-0.252, 0, 0.330), (-0.225, 0, 0.292)], 0.019, *paint, sides=10, steps=3)
        # It holds the front of the engine.
        kit.box((-0.205, 0, 0.400), (0.150, 0.036, 0.034), *paint, cut=0.008)
        for _, side in both():
            truss(kit, side)
        for x in (0.640, 1.150, 1.480):
            kit.small(kit.tube, [(x, -ASIDE, TOP), (x, ASIDE, TOP)], 0.011, *STEEL, sides=6)
        for x in LOWER[1:]:
            kit.small(kit.tube, [(x, -ASIDE, FOOT), (x, ASIDE, FOOT)], 0.012, *STEEL, sides=6)


def truss(kit, side):
    """Two long tubes, with braces between them that carry the weight. Red plates join them."""
    y, last = side * ASIDE, 1.340
    cradle = [(-0.232, side * 0.012, 0.300), (-0.190, side * 0.060, 0.250), (-0.080, side * 0.076, 0.238), (0.090, side * 0.080, 0.240), (0.200, side * 0.092, 0.262), (0.300, y, FOOT)]
    kit.tube(few(kit, cradle, (0, 1, 5)) if kit.light else curve(cradle, 3), 0.0145, *STEEL, sides=8)
    kit.tube(few(kit, [(0.296, y, FOOT), (last - 0.050, y, FOOT), (last, y, 0.300)], (0, 1)), 0.0145, *STEEL, sides=8)
    rail = [(0.050, side * 0.040, 0.660), (0.180, side * 0.092, TOP), (1.640, side * 0.104, TOP), (1.840, side * ASIDE, 0.676), (2.050, side * 0.070, 0.690)]
    kit.tube(few(kit, rail, (0, 1, 4)), 0.0145, *STEEL, sides=8)
    kit.small(kit.tube, [(0.150, side * 0.086, 0.250), (0.150, side * 0.088, 0.420), (0.120, side * 0.080, 0.650)], 0.0125, *STEEL, sides=8)
    for one, two in zip(LOWER, UPPER):
        kit.tube([(one, y, FOOT), (two, y, TOP)], 0.0115, *STEEL, sides=8)
        nearest = [x for x in LOWER if x > one] or [last]
        kit.tube([(two, y, TOP), (nearest[0], y, FOOT if nearest[0] != last else 0.330)], 0.0115, *STEEL, sides=8)
    # From the swingarm to the springs.
    kit.tube(few(kit, [(last, y, 0.300), (last, y, 0.440), (SHOCK_TOP.x - 0.030, y, TOP)], (0, 2)), 0.013, *STEEL, sides=8)
    for x, z, high in [(x, TOP, -1) for x in UPPER] + [(x, FOOT, 1) for x in LOWER[1:]]:
        if kit.light and x in (UPPER[1], LOWER[2]):
            continue  # A gap nobody sees from afar.
        plate = [(x - 0.056, z), (x + 0.056, z), (x + 0.020, z + high * 0.058), (x - 0.020, z + high * 0.058)]
        kit.plate(plate, [(y - 0.0135, 1), (y + 0.0135, 1)], *JOINT)
    # The plate that holds the swingarm and the second shaft.
    plate = [(last - 0.090, 0.310), (last + 0.030, 0.310), (last + 0.040, 0.370), (last + 0.020, 0.440), (last - 0.060, 0.420)]
    kit.small(kit.plate, plate, [(side * 0.088, 1), (side * 0.098, 1)], *JOINT)
    kit.small(kit.lathe, (last, side * 0.098, 0.360), SIDE * side, [(0, 0.015), (0.008, 0.015), (0.009, 0.010), (0.016, 0.010)], "sheet_metal", 0.8, sides=6)
    top = SHOCK_TOP * Vector((1, side, 1))
    kit.tube([(top.x - 0.020, side * 0.128, top.z), (top.x + 0.020, side * 0.128, top.z)], 0.012, *STEEL, sides=8)
    kit.small(kit.tube, [(top.x, side * 0.100, TOP), (top.x, side * 0.128, top.z)], 0.010, *STEEL, sides=6)


def seat(kit):
    """One seat for everybody. A dent marks the place of each client."""
    ahead = SEAT[:6]
    behind = [(x + LONGER.x, *rest) for x, *rest in SEAT[8:]]
    start, end = 0.430, behind[0][0]
    long = [(start + (end - start) * i / 6, 0.690, 0.838, 0.146, 3.4) for i in range(6)]
    if kit.light:
        places = few(kit, ahead, (0, 2, 5)) + [long[0], behind[0], behind[-1]]
    else:
        padded = []
        for one in long:
            x, low, high, wide, square = one
            padded += [(x - 0.007, low, high, wide, square), (x, low, high - 0.007, wide - 0.004, square), (x + 0.007, low, high, wide, square)]
        places = [*ahead, *padded, *behind]
    with kit.on("seat"):
        kit.loft(slices(kit, places, 10 if kit.light else 20), "charcoal", 1.35)
        if not kit.light:
            for _, side in both():
                edge = [(x, side * (wide + 0.001), low + 0.022) for x, low, _, wide, _ in [*ahead[2:], long[0], long[-1], *behind[:-1]]]
                kit.tube(edge, 0.0035, "bike_red", 0.95, sides=5)


def struts(kit):
    """Red bars that hold the rack, because it carries a lot."""
    with kit.on("rack"):
        for _, side in both():
            for x, foot in ((1.990, 1.900), (2.075, 1.990)):
                kit.small(kit.tube, [(foot, side * 0.092, 0.680), (x, side * 0.150, 0.818)], 0.009, *JOINT, sides=6)


def boards(kit):
    """On each side a board for the feet of the clients, on arms from the frame."""
    start, end, aside, high = BOARD
    metal = ("sheet_metal", 1.08)
    for name, side in both():
        with kit.on(f"guard_{name}"):
            for y in (aside - 0.036, aside + 0.036):
                kit.small(kit.tube, [(start, side * y, high), (end, side * y, high)], 0.0095, *metal, sides=8)
            count = 1 if kit.light else 22
            for i in range(count):
                x = start + (end - start) * (i + 0.5) / count
                kit.box((x, side * aside, high + 0.004), (end - start if kit.light else 0.036, 0.074, 0.008), "sheet_metal", 0.85)
            for x in (0.360, 0.870, 1.330):
                kit.small(kit.tube, [(x, side * ASIDE, FOOT + 0.010), (x, side * (aside - 0.030), high - 0.004)], 0.010, *metal, sides=6)
            # The bar at the end keeps the legs off the wheel.
            loop = [(1.790, 0.115, 0.660), (1.850, 0.190, 0.600), (1.886, 0.232, 0.500), (1.880, 0.234, 0.410), (1.850, 0.232, 0.366)]
            kit.pipe([(x, side * y, z) for x, y, z in loop], 0.0105, *metal, sides=8, steps=4)
