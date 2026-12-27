"""The engine of the trail bike: the same one, with a high exhaust and a plate of metal under it."""

import math

from bike.engine import LEAN, motor, on_the_cylinder
from bike.kit import curve
from mathutils import Matrix, Vector

# Where the pot of the exhaust starts and ends.
POT = (Vector((0.650, 0.104, 0.606)), Vector((0.985, 0.150, 0.664)))


def power(kit):
    # A short arm, which stays under the exhaust.
    motor(kit, (0.176, 0.162, 0.424))
    exhaust(kit)
    skid_plate(kit)


def exhaust(kit):
    """It runs beside the engine and under the seat, far from water and stones."""
    with kit.on("exhaust"):
        port = on_the_cylinder(0.110, 0.062, 0.012)
        kit.small(kit.lathe, port, LEAN @ Vector((-1, 0, 0)), [(0, 0.026), (0.010, 0.026), (0.012, 0.020)], "sheet_metal", 0.8, sides=10)
        line = [port, (-0.222, 0.030, 0.522), (-0.236, 0.072, 0.492), (-0.190, 0.108, 0.476), (-0.080, 0.122, 0.484), (0.080, 0.128, 0.500), (0.210, 0.134, 0.516), (0.300, 0.122, 0.534), (0.370, 0.092, 0.556), (0.440, 0.079, 0.572), (0.560, 0.084, 0.590), POT[0]]
        kit.pipe(line, 0.0170, "sheet_metal", 0.80, sides=10, steps=3)
        start, end = POT
        way, long = (end - start).normalized(), (end - start).length
        pot = [(0, 0.018), (0.020, 0.030), (0.045, 0.042), (0.052, 0.046), (long - 0.050, 0.046), (long - 0.044, 0.042), (long - 0.010, 0.036), (long, 0.028)]
        kit.lathe(start, way, pot if not kit.light else [pot[i] for i in (0, 3, 4, 7)], "charcoal", 1.7, sides=18)
        kit.small(kit.lathe, start + way * (long - 0.004), way, [(0, 0.017), (0.030, 0.017)], "charcoal", 1.0, sides=10)
        if not kit.light:
            for along in (0.060, long - 0.060):
                kit.ring(start, way, [(along - 0.006, 0.048), (along, 0.044), (along + 0.006, 0.048)], "sheet_metal", 1.05, sides=18)
        shield(kit, curve(line, 3))
        kit.small(kit.tube, [start + way * 0.200, (0.850, 0.066, 0.680)], 0.008, "charcoal", 1.5, sides=6)


def shield(kit, line):
    """Metal with slots, which keeps the leg of the driver off the hot pipe."""
    line = [p for p in line if -0.10 < p.x < 0.25]
    if kit.light:
        line = line[:: len(line) - 1]
    rings = []
    for i, p in enumerate(line):
        wide = 0.026 if 0 < i < len(line) - 1 or kit.light else 0.012
        rings.append([p + Vector((0, out, up)) for out, up in ((0.014, -wide), (0.024, -wide * 0.55), (0.024, wide * 0.55), (0.014, wide), (0.010, wide), (0.019, wide * 0.50), (0.019, -wide * 0.50), (0.010, -wide))])
    kit.loft(rings, "sheet_metal", 1.15)
    if not kit.light:
        for p in line[2:-1:2]:
            kit.box(p + Vector((0, 0.024, 0)), (0.020, 0.002, 0.012), "charcoal", 1.0, cut=0.003)


def skid_plate(kit):
    """It takes the hits of stones for the engine."""
    with kit.on("frame"):
        line = [(-0.282, 0.376), (-0.274, 0.322), (-0.246, 0.262), (-0.190, 0.222), (-0.060, 0.212), (0.074, 0.212)]
        if kit.light:
            line = line[::2] + line[-1:]
        rings = []
        for i, (x, z) in enumerate(line):
            before, after = line[max(i - 1, 0)], line[min(i + 1, len(line) - 1)]
            out = Vector((after[1] - before[1], 0, before[0] - after[0])).normalized()
            wide = 0.056 + 0.036 * min(1, i / 3)
            middle = Vector((x, 0, z))
            section = [(-wide, -0.030), (-wide * 0.82, 0.0), (wide * 0.82, 0.0), (wide, -0.030), (wide - 0.004, -0.032), (wide * 0.80, -0.005), (-wide * 0.80, -0.005), (-wide + 0.004, -0.032)]
            rings.append([middle + out * deep + Vector((0, y, 0)) for y, deep in section])
        kit.loft(rings, "sheet_metal", 1.05)
        if not kit.light:
            for x in (-0.150, -0.090, -0.030):
                kit.box((x, 0, 0.2118 + max(0, -0.06 - x) * 0.077), (0.022, 0.090, 0.003), "charcoal", 1.0)
            for y in (-0.026, 0.026):
                kit.box((-0.263, y, 0.294), (0.003, 0.014, 0.060), "charcoal", 1.0, Matrix.Rotation(math.radians(-28), 3, "Y"))
