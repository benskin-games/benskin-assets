"""What rolls and springs on the trail bike: wheels with spokes, tyres with blocks, long springs."""

import math

from bike.kit import SIDE
from bike.places import both
from bike.rolling import CHAIN_Y, disc, drum, links, sprocket
from mathutils import Matrix, Vector
from trail.places import FORK_SIDE, FRONT_AXLE, FRONT_WHEEL, REAR_AXLE, REAR_WHEEL, SHOCK_FOOT, SHOCK_TOP, SWING_AT, on_the_fork

SPOKES = 32
# How high the blocks of a tyre are.
BLOCK = 0.017
# The same on the light copy, whose tyre has few corners.
STEP = 0.007


def rolling(kit):
    wheels(kit)
    swingarm(kit)
    links(kit, REAR_AXLE)
    brakes(kit)
    shocks(kit)


def wheels(kit):
    # Its radius, that of its rim, half its width, and how many rows of blocks go around it.
    sizes = (("front", FRONT_AXLE, FRONT_WHEEL, 0.262, 0.041, 36), ("rear", REAR_AXLE, REAR_WHEEL, 0.232, 0.052, 32))
    for name, axle, radius, rim_at, half, rows in sizes:
        with kit.on(f"tyre_{name}"):
            tyre(kit, axle, radius, rim_at, half, rows)
        with kit.on(f"wheel_{name}"):
            rim(kit, axle, rim_at, half)
            spokes(kit, axle, rim_at)
            if name == "front":
                disc(kit, axle)
            else:
                sprocket(kit, axle)


def around(angle):
    return Vector((math.cos(angle), 0, math.sin(angle)))


def tyre(kit, axle, radius, rim_at, half, rows):
    floor = radius - BLOCK
    if kit.light:
        # Its blocks are low steps in the tread.
        floor = radius - STEP
        profile = [(-half * 0.8, rim_at), (-half, floor - 0.024), (-half * 0.6, floor), (half * 0.6, floor), (half, floor - 0.024), (half * 0.8, rim_at)]
        steps = 32
        rings = []
        for i in range(steps):
            out = around(2 * math.pi * i / steps)
            rings.append([axle + SIDE * y + out * (r + (STEP if i % 2 == 0 and j in (2, 3) else 0)) for j, (y, r) in enumerate(profile)])
        kit.loft(rings, "charcoal", 1.2, loop=True)
        return
    # It ends just inside the lip of the rim, where nobody sees more of it.
    side = [(0.0, floor), (half * 0.80, floor - 0.013), (half * 0.98, floor - 0.030), (half, floor - 0.044), (half * 0.86, rim_at + 0.001)]
    profile = [(-y, r) for y, r in reversed(side[1:])] + side
    kit.ring(axle, SIDE, profile, "charcoal", 1.05, sides=48)
    step = 2 * math.pi / rows
    long = step * radius
    for row in range(rows):
        # Pairs in the middle change places with single ones. The shoulders grip in soft ground.
        middle = ((-0.42, 0.50), (0.42, 0.50)) if row % 2 else ((0.0, 0.62),)
        for at, wide in middle:
            block(kit, axle, row * step, at * half, radius - BLOCK / 2 - 0.002 * abs(at), (long * 0.62, wide * half, BLOCK + 0.006), 0.0)
        for hand in (-1, 1):
            block(kit, axle, (row + 0.5) * step, hand * half * 0.90, radius - 0.023, (long * (0.62 if row % 2 else 0.48), half * 0.36, 0.026), hand * 0.62)


def block(kit, axle, angle, across, out, size, lean):
    """A block of rubber, a little smaller at its top."""
    turn = Matrix((around(angle + math.pi / 2), SIDE, around(angle))).transposed() @ Matrix.Rotation(-lean, 3, "X")
    x, y, z = (length / 2 for length in size)
    middle = axle + around(angle) * out + SIDE * across
    rings = []
    for high, small in ((-z, 1.0), (z, 0.84)):
        rings.append([middle + turn @ Vector((a * x * small, b * y * small, high)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    kit.loft(rings, "charcoal", 1.45)


def rim(kit, axle, rim_at, half):
    w = half * 0.76
    if kit.light:
        outer = [(-w, rim_at + 0.008), (-w * 0.55, rim_at - 0.018), (w * 0.55, rim_at - 0.018), (w, rim_at + 0.008)]
    else:
        # The tyre hides its outer side.
        outer = [(-w - 0.003, rim_at + 0.004), (-w, rim_at - 0.010), (-w * 0.42, rim_at - 0.021), (w * 0.42, rim_at - 0.021), (w, rim_at - 0.010), (w + 0.003, rim_at + 0.004)]
    kit.ring(axle, SIDE, outer, "sheet_metal", 1.15, sides=48 if not kit.light else 60)
    hub = [(-0.046, 0.026), (-0.042, 0.048), (-0.034, 0.048), (-0.028, 0.030), (0.028, 0.030), (0.034, 0.048), (0.042, 0.048), (0.046, 0.026)]
    kit.lathe(axle, SIDE, hub if not kit.light else hub[1::5], "sheet_metal", 0.85, sides=20)
    kit.small(kit.lathe, axle, SIDE, [(-0.100, 0.010), (0.100, 0.010)], "sheet_metal", 0.7, sides=8)


def spokes(kit, axle, rim_at):
    count = SPOKES if not kit.light else 10
    for spoke in range(count):
        angle = 2 * math.pi * spoke / count
        # They leave the hub to one side or the other, and cross on their way.
        hand, turn = (1 if spoke % 2 else -1), (1 if spoke // 2 % 2 else -1)
        root = axle + around(angle + turn * 0.85) * 0.043 + SIDE * hand * 0.038
        end = axle + around(angle) * (rim_at - 0.016) + SIDE * hand * 0.004
        kit.tube([root, end], 0.0028 if not kit.light else 0.0035, "sheet_metal", 1.2, sides=3)


def swingarm(kit):
    way = (REAR_AXLE - SWING_AT).normalized()
    with kit.on("swingarm"):
        for _, side in both():
            # A square arm of light metal, thinner at its end.
            rings = []
            for along, y, high, wide in ((0.0, 0.066, 0.021, 0.012), (0.16, 0.080, 0.025, 0.013), (0.36, 0.088, 0.021, 0.012), (0.505, 0.088, 0.017, 0.010)):
                middle = SWING_AT + way * along + SIDE * side * y
                up = Vector((-way.z, 0, way.x))
                rings.append([middle + up * high * a + SIDE * wide * b for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1))])
            kit.loft(rings, "sheet_metal", 1.0)
            kit.small(kit.lathe, REAR_AXLE + SIDE * side * 0.098, SIDE * side, [(0, 0.017), (0.004, 0.017), (0.005, 0.012), (0.016, 0.012)], "sheet_metal", 0.75, sides=6)
            foot = SHOCK_FOOT * Vector((1, side, 1))
            kit.tube([Vector((foot.x - 0.004, side * 0.086, foot.z - 0.024)), foot], 0.010, "charcoal", 1.5, sides=6)
        kit.tube([SWING_AT - SIDE * 0.078, SWING_AT + SIDE * 0.078], 0.024, "sheet_metal", 0.85, sides=12)
        kit.small(kit.tube, [SWING_AT + way * 0.095 - SIDE * 0.070, SWING_AT + way * 0.095 + SIDE * 0.070], 0.015, "sheet_metal", 0.95, sides=8)
        # The guard over the upper run of the chain, and the rubber that it glides on.
        up = Vector((-way.z, 0, way.x))
        line = [(0.03, 0.062), (0.20, 0.080), (0.36, 0.092), (0.46, 0.088), (0.54, 0.054), (0.52, 0.046), (0.45, 0.076), (0.36, 0.080), (0.20, 0.068), (0.03, 0.050)]
        guard = [SWING_AT + way * a + up * b for a, b in line]
        kit.plate([(p.x, p.z) for p in guard], [(CHAIN_Y - 0.016, 1), (CHAIN_Y + 0.012, 1)], "charcoal", 1.5)


def brakes(kit):
    with kit.on("brake_front"):
        at = FRONT_AXLE + Vector((0.092, -0.056, 0.062))
        turn = Matrix.Rotation(-0.55, 3, "Y")
        kit.box(at + SIDE * -0.018, (0.046, 0.022, 0.078), "ripe_plantain", 0.9, turn, cut=0.012)
        kit.box(at + SIDE * 0.012, (0.042, 0.013, 0.070), "ripe_plantain", 0.75, turn, cut=0.010)
        kit.small(kit.box, at + Vector((0.020, -0.004, 0.014)), (0.016, 0.030, 0.050), "sheet_metal", 0.6, turn)
        for up in (-0.024, 0.024):
            kit.bolt(at + turn @ Vector((0, -0.029, up)), -SIDE, 0.007, 0.004)
        kit.tube([at + Vector((0.004, -0.014, 0.0)), on_the_fork(-0.560, -FORK_SIDE)], 0.008, "sheet_metal", 0.6, sides=6)
    with kit.on("brake_rear"):
        at = drum(kit, REAR_AXLE)
        arm = at + Vector((-0.010, 0.022, -0.052))
        kit.small(kit.tube, [arm, arm + Vector((-0.016, 0.004, -0.046))], [0.009, 0.006], "sheet_metal", 0.95, sides=6)
        kit.small(kit.tube, [arm + Vector((-0.016, 0.004, -0.044)), (0.330, 0.096, 0.208), (0.148, 0.104, 0.258)], 0.0035, "sheet_metal", 1.05, sides=5)
        kit.tube([at + Vector((-0.050, 0.012, -0.040)), SWING_AT + Vector((0.190, 0.080, -0.075))], 0.006, "charcoal", 1.6, sides=5)


def shocks(kit):
    """Long springs, which show how far the wheel goes."""
    for name, side in both():
        top, foot = (place * Vector((1, side, 1)) for place in (SHOCK_TOP, SHOCK_FOOT))
        way = (foot - top).normalized()
        long = (foot - top).length
        with kit.on(f"shock_{name}"):
            kit.lathe(top, way, [(-0.012, 0.014), (0.010, 0.015), (0.012, 0.027), (0.026, 0.028), (0.030, 0.020), (0.130, 0.019)], "charcoal", 1.7, sides=12)
            kit.lathe(top + way * 0.120, way, [(0, 0.0085), (long - 0.160, 0.0085)], "sheet_metal", 1.25, sides=8)
            kit.lathe(top + way * (long - 0.070), way, [(0, 0.028), (0.008, 0.028), (0.010, 0.020), (0.054, 0.016), (0.078, 0.014)], "sheet_metal", 0.85, sides=12)
            if kit.light:
                coil = [(0.030 + i * (long - 0.100) / 8, 0.020 if i % 2 else 0.030) for i in range(9)]
                kit.lathe(top, way, coil, "ripe_plantain", 0.95, sides=10)
            else:
                kit.spring(top + way * 0.028, top + way * (long - 0.066), 0.0255, 0.0052, 9, "ripe_plantain", 0.98)
                # The bottle of gas behind the damper.
                bottle = top + Vector((0.040, 0, -0.012))
                kit.lathe(bottle, way, [(0, 0.012), (0.006, 0.016), (0.080, 0.016), (0.086, 0.012)], "sheet_metal", 1.0, sides=12)
                kit.tube([top + way * 0.006, bottle + way * 0.012], 0.007, "charcoal", 1.6, sides=6)
            for end in (top, foot):
                kit.small(kit.lathe, end, SIDE * side, [(-0.014, 0.015), (0.014, 0.015), (0.015, 0.009), (0.022, 0.009)], "sheet_metal", 0.75, sides=8)
