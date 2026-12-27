"""The engine of the scooter, low behind the floor, and its exhaust."""

import math

from bike.kit import SIDE
from mathutils import Matrix, Vector

# The cylinder lies almost flat, and points to the front.
FLAT = Matrix.Rotation(math.radians(-72), 3, "Y")
CYLINDER = Vector((0.262, 0.010, 0.286))


def power(kit):
    with kit.on("engine"):
        case(kit)
        cylinder(kit)
    kick_starter(kit)
    exhaust(kit)


def on_the_cylinder(up, ahead=0.0, side=0.0):
    return CYLINDER + FLAT @ Vector((-ahead, side, up))


def case(kit):
    """A block ahead of the rear wheel, and a flat half beside it. The tyre turns between this and the belt."""
    block = [(0.222, 0.226), (0.240, 0.206), (0.290, 0.206), (0.300, 0.226), (0.300, 0.300), (0.290, 0.326), (0.240, 0.326), (0.222, 0.300)]
    kit.plate(block, [(-0.092, 0.94), (-0.084, 1), (0.084, 1), (0.092, 0.94)], "sheet_metal", 0.75)
    half = [(0.262, 0.236), (0.310, 0.196), (0.390, 0.182), (0.448, 0.196), (0.462, 0.240), (0.452, 0.312), (0.410, 0.346), (0.320, 0.344), (0.268, 0.306)]
    kit.plate(half, [(0.060, 0.95), (0.066, 1), (0.104, 1), (0.112, 0.92)], "sheet_metal", 0.75)
    # The fan that cools it, on the right, behind a grille.
    fan = Vector((0.366, 0.106, 0.266))
    kit.lathe(fan, SIDE, [(0, 0.074), (0.026, 0.074), (0.034, 0.066)], "charcoal", 1.7, sides=24)
    if not kit.light:
        for i in range(9):
            way = Matrix.Rotation(2 * math.pi * i / 9, 3, "Y") @ Vector((0, 0, 1))
            kit.tube([fan + SIDE * 0.035 + way * 0.018, fan + SIDE * 0.035 + way * 0.062], 0.004, "charcoal", 2.4, sides=4)
        kit.lathe(fan + SIDE * 0.032, SIDE, [(0, 0.018), (0.006, 0.015)], "charcoal", 2.4, sides=12)
    kit.bolt((0.262, 0, 0.206), (0, 0, -1), 0.011, 0.006)


def cylinder(kit):
    kit.lathe(on_the_cylinder(0), on_the_cylinder(1) - on_the_cylinder(0), [(0, 0.044), (0.120, 0.044)], "sheet_metal", 0.45, sides=14)
    for i in range(0, 7, 3 if kit.light else 1):
        thick, size, corner = 0.007 if not kit.light else 0.022, 0.058, 0.016
        outline = [(-size + corner, -size), (size - corner, -size), (size, -size + corner), (size, size - corner), (size - corner, size), (-size + corner, size), (-size, size - corner), (-size, -size + corner)]
        kit.loft([[on_the_cylinder(0.012 + i * 0.0155 + h, x, y) for x, y in outline] for h in (0, thick)], "sheet_metal", 0.86)
    kit.small(kit.lathe, on_the_cylinder(0.120), on_the_cylinder(1) - on_the_cylinder(0), [(0, 0.052), (0.020, 0.050), (0.026, 0.036)], "sheet_metal", 1.0, sides=16)


def kick_starter(kit):
    """On the left, on the case of the belt."""
    with kit.on("kick_starter"):
        at = Vector((0.300, -0.150, 0.262))
        kit.lathe(at, -SIDE, [(0, 0.015), (0.024, 0.015)], "sheet_metal", 0.8, sides=10)
        end = Vector((0.452, -0.180, 0.292))
        kit.tube([at - SIDE * 0.018, (0.380, -0.172, 0.268), end], [0.010, 0.008, 0.007], "sheet_metal", 1.12, sides=8)
        kit.small(kit.lathe, end + SIDE * 0.006, -SIDE, [(0, 0.009), (0.044, 0.009), (0.048, 0.006)], "charcoal", 1.3, sides=8)


def exhaust(kit):
    with kit.on("exhaust"):
        port = on_the_cylinder(0.080, -0.054, 0.004)
        line = [port, (0.176, 0.044, 0.196), (0.214, 0.096, 0.172), (0.310, 0.140, 0.172), (0.420, 0.156, 0.186)]
        kit.pipe(line, 0.0140, "sheet_metal", 0.85, sides=10, steps=4)
        start, end = Vector((0.404, 0.156, 0.184)), Vector((0.800, 0.170, 0.278))
        way, long = (end - start).normalized(), (end - start).length
        pot = [(0, 0.016), (0.030, 0.034), (0.060, 0.047), (0.072, 0.050), (long - 0.050, 0.050), (long - 0.040, 0.045), (long - 0.006, 0.040), (long, 0.028)]
        kit.lathe(start, way, pot if not kit.light else [pot[i] for i in (0, 3, 4, 7)], "charcoal", 1.7, sides=20)
        kit.small(kit.lathe, start + way * (long - 0.006), way, [(0, 0.015), (0.026, 0.015)], "sheet_metal", 0.8, sides=10)
        # Metal that keeps the leg of the client off it.
        high = Matrix.Rotation(math.radians(-58), 3, way) @ way.cross(SIDE).normalized()
        shell = []
        for along, wide in ((0.090, 0.012), (0.108, 0.028), (0.300, 0.028), (0.318, 0.012)):
            middle, flat = start + way * along + high * 0.058, way.cross(high)
            shell.append([middle - flat * wide - high * 0.010, middle, middle + flat * wide - high * 0.010, middle + flat * wide - high * 0.015, middle - high * 0.006, middle - flat * wide - high * 0.015])
        kit.loft(shell, "sheet_metal", 1.15)
