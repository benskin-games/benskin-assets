"""The engine with its carburettor, the exhaust, and what the feet of the driver move."""

import math

from bike.kit import SIDE
from bike.places import SWING_AT
from mathutils import Matrix, Vector

# The cylinder leans to the front.
LEAN = Matrix.Rotation(math.radians(-13), 3, "Y")
CYLINDER = Vector((-0.072, 0, 0.435))
FIN = 0.0145
# The end of the arm that starts the engine.
KICK = (0.140, 0.156, 0.500)


def engine(kit):
    motor(kit)
    exhaust(kit)


def motor(kit, kick=KICK):
    """All of the engine but its exhaust. `kick` is the end of the arm that starts it."""
    with kit.on("engine"):
        case(kit)
        cylinder(kit)
        carburettor(kit)
        gear_lever(kit)
    kick_starter(kit, kick)


def on_the_cylinder(up, ahead=0.0, side=0.0):
    return CYLINDER + LEAN @ Vector((-ahead, side, up))


def case(kit):
    outline = [(-0.150, 0.300), (-0.118, 0.262), (-0.030, 0.252), (0.080, 0.262), (0.122, 0.300), (0.126, 0.380), (0.100, 0.436), (0.030, 0.452), (-0.040, 0.458), (-0.130, 0.440), (-0.156, 0.380)]
    kit.plate(outline, [(-0.066, 0.94), (-0.058, 1), (-0.004, 1), (-0.002, 1.02), (0.002, 1.02), (0.004, 1), (0.058, 1), (0.066, 0.94)] if not kit.light else [(-0.064, 1), (0.064, 1)], "sheet_metal", 0.72)
    # The left cover holds the dynamo, the right one the clutch.
    covers = (
        (-1, Vector((-0.030, 0, 0.358)), 0.078, 0.132, Vector((0.076, 0, 0.345)), 0.050),
        (1, Vector((0.012, 0, 0.362)), 0.086, 0.136, Vector((-0.092, 0, 0.332)), 0.052),
    )
    for side, at, radius, out, second, small in covers:
        start = at + SIDE * side * 0.050
        long = out - 0.050
        dome = [(0, radius), (long * 0.55, radius), (long * 0.85, radius * 0.90), (long, radius * 0.66)]
        kit.lathe(start, SIDE * side, dome if not kit.light else dome[::3], "sheet_metal", 0.98, sides=24)
        kit.small(kit.lathe, start, SIDE * side, [(long - 0.004, radius * 0.46), (long + 0.003, radius * 0.44), (long + 0.005, radius * 0.36)], "sheet_metal", 0.8, sides=20)
        other = second + SIDE * side * 0.050
        kit.lathe(other, SIDE * side, [(0, small), (0.044, small * 0.84)] if kit.light else [(0, small), (0.032, small), (0.044, small * 0.84)], "sheet_metal", 0.88, sides=18)
        for i in range(8):
            way = Vector((math.cos(i * math.pi / 4 + 0.3), 0, math.sin(i * math.pi / 4 + 0.3)))
            kit.bolt(start + way * (radius + 0.001) + SIDE * side * long * 0.30, SIDE * side, 0.0065, 0.010, shade=1.1)
    # Oil: the cap that you open, and the screw below.
    kit.small(kit.lathe, (0.072, 0.056, 0.425), (0, 0.8, 0.6), [(0, 0.016), (0.022, 0.016), (0.026, 0.012)], "charcoal", 1.7, sides=10)
    kit.bolt((-0.020, 0, 0.253), (0, 0, -1), 0.011, 0.007)
    # The starter motor, in front.
    kit.small(kit.lathe, (-0.122, -0.052, 0.456), SIDE, [(0, 0.020), (0.004, 0.024), (0.088, 0.024), (0.092, 0.018)], "charcoal", 1.8, sides=12)


def plate_around(up, thick, ahead, side, corner):
    """The corners of one flat fin."""
    outline = [(-ahead + corner, -side), (ahead - corner, -side), (ahead, -side + corner), (ahead, side - corner), (ahead - corner, side), (-ahead + corner, side), (-ahead, side - corner), (-ahead, -side + corner)]
    return [[on_the_cylinder(up + h, x, y) for x, y in outline] for h in (0, thick)]


def cylinder(kit):
    barrel = [on_the_cylinder(0), on_the_cylinder(0.175)]
    kit.lathe(barrel[0], barrel[1] - barrel[0], [(0, 0.050), (0.172, 0.050)], "sheet_metal", 0.45, sides=14)
    fins = range(11) if not kit.light else range(0, 11, 3)
    for i in fins:
        is_head = i > 6
        grow = 0.004 * math.sin(math.pi * i / 10)
        size = (0.066 + grow, 0.066 + grow, 0.018) if not is_head else (0.070, 0.064, 0.024)
        kit.loft(plate_around(0.006 + i * FIN, 0.0062 if not kit.light else 0.020, *size), "sheet_metal", 0.92 if is_head else 0.80)
    top = 0.006 + 11 * FIN
    cover = plate_around(top - 0.004, 0.012, 0.056, 0.050, 0.016) + plate_around(top + 0.018, 0.006, 0.044, 0.038, 0.014)
    kit.loft(cover[1:] if not kit.light else cover[::3], "sheet_metal", 1.02)
    for ahead in (-0.044, 0.044):
        for side in (-0.038, 0.038):
            kit.bolt(on_the_cylinder(top + 0.008, ahead, side), LEAN @ Vector((0, 0, 1)), 0.0065, 0.006, shade=0.6)
    # The two round caps over the valves.
    for ahead in (-1, 1):
        at = on_the_cylinder(top - 0.010, ahead * 0.052)
        kit.small(kit.lathe, at, LEAN @ Vector((-ahead, 0, 0.35)), [(0, 0.022), (0.012, 0.022), (0.013, 0.013), (0.020, 0.012)], "sheet_metal", 0.9, sides=10)
    # The spark plug on the left, and its cable.
    plug = on_the_cylinder(0.132, 0.012, -0.060)
    kit.small(kit.lathe, plug, (0, -1, 0.25), [(0, 0.008), (0.014, 0.008), (0.015, 0.0055), (0.024, 0.0055)], "wall_cream", 1.0, sides=8)
    cap = plug + Vector((0, -0.024, 0.006))
    kit.small(kit.lathe, cap, (0, -1, 0.25), [(0, 0.0085), (0.020, 0.0085), (0.026, 0.005)], "charcoal", 1.3, sides=8)
    kit.small(kit.pipe, [cap + Vector((0, -0.016, 0.006)), cap + Vector((0.020, -0.018, 0.036)), (-0.040, -0.060, 0.640), (0.010, -0.030, 0.650)], 0.0035, "charcoal", 1.2, sides=5, steps=5)


def carburettor(kit):
    """Behind the cylinder: the air comes from the box under the seat."""
    start = on_the_cylinder(0.112, -0.062)
    kit.pipe([start, (0.030, 0.010, 0.560), (0.050, 0.012, 0.566)], 0.017, "sheet_metal", 0.7, sides=10, steps=3)
    body = Vector((0.062, 0.012, 0.568))
    kit.box(body, (0.044, 0.044, 0.050), "sheet_metal", 1.08, cut=0.010)
    kit.lathe(body - Vector((0, 0, 0.022)), (0, 0, -1), [(0, 0.024), (0.008, 0.024), (0.009, 0.020), (0.032, 0.019), (0.036, 0.012)], "sheet_metal", 0.95, sides=12)
    kit.small(kit.lathe, body + Vector((0, 0, 0.022)), (0, 0, 1), [(0, 0.017), (0.022, 0.017), (0.024, 0.008), (0.034, 0.006)], "sheet_metal", 0.8, sides=12)
    folds = [(i * 0.008, 0.026 if i % 2 else 0.021) for i in range(8)]
    kit.lathe(body + Vector((0.022, 0, 0)), (1, 0, 0), folds if not kit.light else folds[::7], "charcoal", 1.4, sides=12)
    if not kit.light:
        kit.pipe([(0.010, -0.012, 0.648), (0.030, -0.030, 0.620), (0.056, -0.018, 0.590)], 0.004, "charcoal", 1.7, sides=6, steps=4)


def gear_lever(kit):
    root = Vector((0.052, -0.098, 0.292))
    kit.small(kit.lathe, root + SIDE * 0.010, -SIDE, [(0, 0.011), (0.030, 0.011)], "sheet_metal", 0.75, sides=8)
    kit.tube([root - SIDE * 0.014, (-0.020, -0.128, 0.284), (-0.092, -0.132, 0.288)], 0.0062, "sheet_metal", 1.1, sides=6)
    kit.small(kit.lathe, (-0.092, -0.126, 0.288), -SIDE, [(0, 0.010), (0.046, 0.010)], "charcoal", 1.3, sides=8)


def kick_starter(kit, end=KICK):
    end = Vector(end)
    with kit.on("kick_starter"):
        at = Vector((0.088, 0.066, 0.350))
        kit.lathe(at, SIDE, [(0, 0.015), (0.076, 0.015)], "sheet_metal", 0.8, sides=10)
        bend = Vector((end.x - 0.012, end.y - 0.008, end.z - 0.080))
        kit.tube([at + SIDE * 0.070, bend, end], [0.011, 0.009, 0.007], "sheet_metal", 1.12, sides=8)
        kit.small(kit.lathe, end + Vector((0, -0.006, 0.002)), (0.1, 1, 0.1), [(0, 0.010), (0.056, 0.010), (0.060, 0.007)], "charcoal", 1.3, sides=8)


def exhaust(kit):
    with kit.on("exhaust"):
        port = on_the_cylinder(0.110, 0.062, 0.012)
        kit.small(kit.lathe, port, LEAN @ Vector((-1, 0, 0)), [(0, 0.026), (0.010, 0.026), (0.012, 0.020)], "sheet_metal", 0.8, sides=10)
        line = [port, (-0.232, 0.028, 0.520), (-0.262, 0.056, 0.450), (-0.254, 0.092, 0.340), (-0.206, 0.116, 0.262), (-0.100, 0.132, 0.236), (0.080, 0.142, 0.232), (0.230, 0.150, 0.244)]
        kit.pipe(line, 0.0175, "sheet_metal", 1.10, sides=12, steps=6)
    silencer(kit)


def silencer(kit):
    """The thick end of the exhaust, beside the rear wheel."""
    with kit.on("exhaust"):
        start, end = Vector((0.215, 0.150, 0.243)), Vector((0.835, 0.172, 0.322))
        way = (end - start).normalized()
        long = (end - start).length
        pot = [(0, 0.019), (0.070, 0.030), (0.150, 0.043), (long - 0.110, 0.047), (long - 0.050, 0.042), (long - 0.046, 0.045), (long - 0.030, 0.045), (long, 0.030)]
        kit.lathe(start, way, pot if not kit.light else [pot[i] for i in (0, 2, 3, 7)], "sheet_metal", 1.10, sides=18)
        kit.small(kit.lathe, start + way * (long - 0.004), way, [(0, 0.017), (0.022, 0.017)], "charcoal", 1.0, sides=10)
        # A shield keeps the leg of the client off the hot pipe.
        high = Matrix.Rotation(math.radians(-62), 3, way) @ way.cross(SIDE).normalized()
        shield = []
        for along, wide in ((0.150, 0.010), (0.170, 0.024), (0.420, 0.024), (0.440, 0.010)):
            middle, flat = start + way * along + high * 0.052, way.cross(high)
            shield.append([middle - flat * wide - high * 0.010, middle - high * 0.0, middle + flat * wide - high * 0.010, middle + flat * wide - high * 0.016, middle - high * 0.008, middle - flat * wide - high * 0.016])
        kit.loft(shield, "charcoal", 1.6)
        kit.small(kit.tube, [(0.470, 0.158, 0.330), (0.480, 0.110, 0.400)], 0.008, "charcoal", 1.5, sides=6)


def feet(kit):
    """The footrests of the driver and the pedal of the rear brake. They belong to the frame."""
    with kit.on("frame"):
        kit.tube([(0.046, -0.180, 0.268), (0.046, 0.180, 0.268)], 0.010, "charcoal", 1.5, sides=8)
        for side in (-1, 1):
            place = [(0.150 + i * 0.0092, 0.017 if i % 2 else 0.0145) for i in range(12)]
            kit.lathe((0.046, 0, 0.279), SIDE * side, place if not kit.light else place[::11], "charcoal", 1.2, sides=10)
        root = SWING_AT + Vector((0.004, 0.100, -0.098))
        kit.tube([root, (0.040, 0.158, 0.232), (-0.052, 0.176, 0.262), (-0.092, 0.178, 0.276)], [0.010, 0.007, 0.007, 0.007], "sheet_metal", 1.0, sides=6)
        kit.small(kit.box, (-0.100, 0.180, 0.282), (0.046, 0.040, 0.010), "sheet_metal", 0.85, Matrix.Rotation(0.3, 3, "Y"))

