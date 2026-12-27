"""What rolls and springs: the wheels, the brakes, the chain, the swingarm and the shock absorbers."""

import math

from bike.kit import SIDE, circle
from bike.places import FRONT_AXLE, REAR_AXLE, SHOCK_FOOT, SHOCK_TOP, SWING_AT, WHEEL, both, on_the_fork
from mathutils import Matrix, Vector

SPOKES = 5
CHAIN_Y = -0.064
SPROCKET, PINION = 0.078, 0.031
PINION_AT = Vector((0.080, 0, 0.345))


def wheels(kit):
    for name, axle in (("front", FRONT_AXLE), ("rear", REAR_AXLE)):
        with kit.on(f"tyre_{name}"):
            tyre(kit, axle)
        with kit.on(f"wheel_{name}"):
            rim(kit, axle)
            if name == "front":
                disc(kit, axle)
            else:
                sprocket(kit, axle)


def tyre(kit, axle):
    """The tread has blocks that change sides, so that you see it roll."""
    half = [(0.0, WHEEL), (0.020, WHEEL - 0.003), (0.037, WHEEL - 0.014), (0.047, WHEEL - 0.034), (0.042, WHEEL - 0.056)]
    profile = [(-y, r) for y, r in reversed(half[1:])] + half + [(0.034, 0.244), (-0.034, 0.244)]
    if kit.light:
        profile = [(-0.040, 0.246), (-0.047, 0.276), (-0.024, 0.306), (0.024, 0.306), (0.047, 0.276), (0.040, 0.246)]
        kit.ring(axle, SIDE, profile, "charcoal", 1.0, sides=36)
        return
    left, right = {2, 3}, {5, 6}

    def is_cut(i, j):
        return (i % 4 == 0 and j in left) or (i % 4 == 2 and j in right)

    def shade(i, j):
        if is_cut(i, j) or is_cut(i + 1, j):
            return ("charcoal", 0.75)
        return ("charcoal", 1.5 if j in (0, 7) else 1.15)

    kit.ring(axle, SIDE, profile, "charcoal", sides=88, look=shade, shift=lambda i, j: -0.006 if is_cut(i, j) else 0)


def rim(kit, axle):
    outer = [(-0.036, 0.252), (-0.036, 0.236), (-0.026, 0.228), (-0.014, 0.214), (0.014, 0.214), (0.026, 0.228), (0.036, 0.236), (0.036, 0.252)]
    if kit.light:
        outer = [(-0.036, 0.250), (-0.030, 0.214), (0.030, 0.214), (0.036, 0.250)]
    kit.ring(axle, SIDE, outer, "sheet_metal", 1.0, sides=48)
    hub = [(-0.046, 0.030), (-0.044, 0.046), (-0.022, 0.052), (0.022, 0.052), (0.044, 0.046), (0.046, 0.030)]
    kit.lathe(axle, SIDE, hub, "sheet_metal", 0.82, sides=20)
    kit.small(kit.lathe, axle, SIDE, [(-0.100, 0.010), (0.100, 0.010)], "sheet_metal", 0.7, sides=8)
    for spoke in range(SPOKES):
        turn = Matrix.Rotation(2 * math.pi * spoke / SPOKES, 3, "Y")
        rings = []
        for out, wide, deep in ((0.044, 0.026, 0.018), (0.110, 0.014, 0.014), (0.180, 0.013, 0.012), (0.222, 0.026, 0.016)):
            corners = [(-wide, -deep), (0, -deep * 0.55), (wide, -deep), (wide, deep), (0, deep * 0.55), (-wide, deep)]
            if kit.light:
                corners = [corners[i] for i in (0, 2, 3, 5)]
            rings.append([axle + turn @ Vector((x, y, out)) for x, y in corners])
        kit.loft(rings if not kit.light else [rings[0], rings[-1]], "sheet_metal", 1.04)
    valve = Matrix.Rotation(math.pi / SPOKES, 3, "Y") @ Vector((0, 0, 1))
    if not kit.light:
        kit.lathe(axle + valve * 0.214, -valve, [(0, 0.004), (0.022, 0.003)], "charcoal", 1.6, sides=6)


def disc(kit, axle):
    """The front brake disc, with its holes."""
    at = axle + Vector((0, -0.056, 0))
    kit.ring(at, SIDE, [(-0.002, 0.120), (-0.002, 0.078), (0.002, 0.078), (0.002, 0.120)], "sheet_metal", 1.12, sides=40)
    for arm in range(5):
        way = Matrix.Rotation(2 * math.pi * arm / 5, 3, "Y") @ Vector((0, 0, 1))
        kit.tube([at + way * 0.040, at + way * 0.084], 0.007, "sheet_metal", 0.6, sides=6)
    if not kit.light:
        for hole in range(20):
            way = Matrix.Rotation(2 * math.pi * hole / 20, 3, "Y") @ Vector((0, 0, 1))
            kit.lathe(at + way * (0.092 if hole % 2 else 0.106), SIDE, [(-0.0026, 0.004), (0.0026, 0.004)], "charcoal", 1.6, sides=6)


def sprocket(kit, axle):
    at = axle + Vector((0, CHAIN_Y, 0))
    teeth = 12 if kit.light else 72

    def tooth(i, _):
        return 0 if kit.light or i % 4 < 2 else -0.007

    profile = [(-0.003, SPROCKET), (-0.003, 0.034), (0.003, 0.034), (0.003, SPROCKET)]
    high, rings = 0.0, []
    for i, (x, z) in enumerate(circle(teeth)):
        rings.append([at + Vector((x * r, y, z * r)) for y, r in [(y, r + (tooth(i, 0) if r > 0.05 else high)) for y, r in profile]])
    kit.loft(rings, "sheet_metal", 0.55, loop=True)
    kit.small(kit.lathe, at, SIDE, [(-0.007, 0.036), (0.022, 0.040)], "sheet_metal", 0.7, sides=16)
    for bolt in range(5):
        way = Matrix.Rotation(2 * math.pi * bolt / 5, 3, "Y") @ Vector((0, 0, 1))
        kit.bolt(at + way * 0.050 - SIDE * 0.003, -SIDE, 0.006, 0.004)


def chain_line(steps, axle):
    """The line of the chain around the pinion and the sprocket, in equal steps."""
    front, rear = PINION_AT + SIDE * CHAIN_Y, axle + SIDE * CHAIN_Y
    way = rear - front
    tilt = math.atan2(way.z, way.x)
    lean = math.asin((SPROCKET - PINION) / way.length)
    line = []
    for middle, r, start in ((rear, SPROCKET, math.pi / 2 + lean), (front, PINION, -math.pi / 2 - lean)):
        turn = -(math.pi + 2 * lean) if middle is rear else -(math.pi - 2 * lean)
        for i in range(17):
            angle = tilt + start + turn * i / 16
            line.append(middle + Vector((math.cos(angle), 0, math.sin(angle))) * r)
    line.append(line[0])
    lengths = [(b - a).length for a, b in zip(line, line[1:])]
    total, places = sum(lengths), []
    for step in range(steps):
        rest, i = total * step / steps, 0
        while rest > lengths[i]:
            rest, i = rest - lengths[i], i + 1
        places.append(line[i].lerp(line[i + 1], rest / lengths[i]))
    # The lower run hangs a little, as on a bike that works every day.
    low, high = PINION_AT.x + 0.03, axle.x - 0.03
    for place in places:
        if low < place.x < high and place.z < front.z + (place.x - front.x) * way.z / way.x:
            place.z -= 0.010 * math.sin(math.pi * (place.x - low) / (high - low))
    return places


def links(kit, axle):
    """The chain itself, around the sprocket on this axle."""
    with kit.on("chain"):
        places = chain_line(14 if kit.light else 64, axle)
        around = list(zip(places, places[1:] + places[:1]))
        if kit.light:
            rings = []
            middle = sum(places, Vector()) / len(places)
            for place in places:
                out = (place - middle).normalized() * 0.005
                rings.append([place + out - SIDE * 0.006, place - out - SIDE * 0.006, place - out + SIDE * 0.006, place + out + SIDE * 0.006])
            kit.loft(rings, "sheet_metal", 0.5, loop=True)
        else:
            for i, (one, two) in enumerate(around):
                way = two - one
                turn = Matrix.Rotation(-math.atan2(way.z, way.x), 3, "Y")
                wide, dark = (0.012, 0.42) if i % 2 else (0.008, 0.72)
                kit.box((one + two) / 2, (way.length * 1.12, wide, 0.010), "sheet_metal", dark, turn)


def chain(kit):
    links(kit, REAR_AXLE)
    with kit.on("swingarm"):
        # A guard over the upper run only, so that the chain shows.
        guard = [(0.15, 0.412), (0.30, 0.416), (0.46, 0.418), (0.60, 0.414), (0.668, 0.372), (0.690, 0.318), (0.672, 0.316), (0.650, 0.362), (0.592, 0.396), (0.46, 0.400), (0.30, 0.398), (0.15, 0.394)]
        kit.plate(guard, [(CHAIN_Y - 0.016, 1), (CHAIN_Y + 0.012, 1)], "charcoal", 1.5)
        rim_of = [(x, z - 0.030) if i < 6 else (x, z - 0.016) for i, (x, z) in enumerate(guard)]
        kit.plate([*guard[:6], *reversed(rim_of[:6])], [(CHAIN_Y - 0.020, 1), (CHAIN_Y - 0.017, 1)], "charcoal", 1.7)


def swingarm(kit):
    with kit.on("swingarm"):
        for _, side in both():
            legs = [SWING_AT + SIDE * side * 0.062, Vector((0.30, side * 0.076, 0.338)), Vector((0.50, side * 0.086, 0.318)), Vector((0.625, side * 0.086, 0.309))]
            kit.tube(legs, [0.020, 0.018, 0.017, 0.015], "charcoal", 1.4, sides=8, flat=1.15)
            # The nut of the axle, and the screw that tightens the chain.
            kit.small(kit.lathe, REAR_AXLE + SIDE * side * 0.098, SIDE * side, [(0, 0.016), (0.004, 0.016), (0.005, 0.012), (0.016, 0.012)], "sheet_metal", 0.85, sides=6)
            if not kit.light:
                kit.tube([(0.620, side * 0.086, 0.309), (0.662, side * 0.086, 0.307)], 0.004, "sheet_metal", 0.9, sides=6)
            foot = SHOCK_FOOT * Vector((1, side, 1))
            kit.small(kit.tube, [(foot.x, side * 0.078, foot.z - 0.026), (foot.x, side * 0.140, foot.z)], 0.008, "charcoal", 1.4, sides=6)
        kit.tube([SWING_AT - SIDE * 0.075, SWING_AT + SIDE * 0.075], 0.022, "charcoal", 1.4, sides=10)
        kit.small(kit.tube, [(0.235, -0.070, 0.346), (0.235, 0.070, 0.346)], 0.014, "charcoal", 1.4, sides=8)


def brakes(kit):
    front_brake(kit)
    rear_brake(kit)


def front_brake(kit):
    with kit.on("brake_front"):
        at = FRONT_AXLE + Vector((0.088, -0.056, 0.058))
        turn = Matrix.Rotation(-0.55, 3, "Y")
        kit.box(at + Vector((0, -0.020, 0)), (0.046, 0.026, 0.078), "bike_red", 0.95, turn, cut=0.012)
        kit.box(at + Vector((0, 0.013, 0)), (0.042, 0.014, 0.070), "bike_red", 0.75, turn, cut=0.010)
        kit.small(kit.box, at + Vector((0.020, -0.004, 0.014)), (0.016, 0.030, 0.050), "sheet_metal", 0.6, turn)
        for up in (-0.024, 0.024):
            kit.bolt(at + turn @ Vector((0, -0.033, up)), -SIDE, 0.007, 0.004)
        kit.tube([at + Vector((0.018, -0.010, 0.0)), on_the_fork(-0.500, -FORK_BACK)], 0.008, "sheet_metal", 0.6, sides=6)


def rear_brake(kit):
    with kit.on("brake_rear"):
        at = drum(kit, REAR_AXLE)
        # The arm that the brake rod pulls, and the bar that holds the drum.
        arm = at + Vector((-0.010, 0.022, -0.052))
        kit.small(kit.tube, [arm, arm + Vector((-0.016, 0.004, -0.052))], [0.009, 0.006], "sheet_metal", 0.95, sides=6)
        kit.small(kit.tube, [arm + Vector((-0.016, 0.004, -0.050)), (0.330, 0.092, 0.232), (0.165, 0.112, 0.242)], 0.0035, "sheet_metal", 1.05, sides=5)
        kit.tube([at + Vector((-0.050, 0.014, 0.046)), (0.330, 0.082, 0.356)], 0.006, "charcoal", 1.6, sides=5)


def drum(kit, axle):
    """The brake inside the rear wheel. Returns its middle."""
    at = axle + SIDE * 0.048
    kit.lathe(at, SIDE, [(-0.004, 0.078), (0.010, 0.078), (0.016, 0.066), (0.020, 0.030), (0.026, 0.028)], "sheet_metal", 0.75, sides=28)
    if not kit.light:
        for rib in range(8):
            way = Matrix.Rotation(2 * math.pi * rib / 8, 3, "Y") @ Vector((0, 0, 1))
            kit.tube([at + way * 0.030 + SIDE * 0.018, at + way * 0.064 + SIDE * 0.014], 0.004, "sheet_metal", 0.9, sides=4)
    return at


FORK_BACK = 0.090


def shocks(kit):
    for name, side in both():
        top, foot = (place * Vector((1, side, 1)) for place in (SHOCK_TOP, SHOCK_FOOT))
        way = (foot - top).normalized()
        long = (foot - top).length
        with kit.on(f"shock_{name}"):
            kit.lathe(top, way, [(-0.012, 0.014), (0.010, 0.015), (0.012, 0.026), (0.030, 0.027), (0.034, 0.020), (0.120, 0.019)], "charcoal", 1.7, sides=14)
            kit.lathe(top + way * 0.100, way, [(0, 0.008), (long - 0.140, 0.008)], "sheet_metal", 1.2, sides=8)
            kit.lathe(top + way * (long - 0.078), way, [(0, 0.026), (0.008, 0.026), (0.010, 0.018), (0.062, 0.015), (0.086, 0.014)], "sheet_metal", 0.85, sides=14)
            if kit.light:
                coil = [(0.034 + i * (long - 0.112) / 8, 0.020 if i % 2 else 0.029) for i in range(9)]
                kit.lathe(top, way, coil, "bike_red", 0.95, sides=10)
            else:
                kit.spring(top + way * 0.032, top + way * (long - 0.074), 0.024, 0.0050, 8, "bike_red", 0.95)
            for end in (top, foot):
                kit.small(kit.lathe, end, SIDE * side, [(-0.014, 0.015), (0.014, 0.015), (0.015, 0.009), (0.022, 0.009)], "sheet_metal", 0.75, sides=8)
