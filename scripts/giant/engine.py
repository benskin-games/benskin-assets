"""The usual engine, with a long pipe to the end of the bike."""

from bike.engine import LEAN, motor, on_the_cylinder, silencer
from giant.places import LONGER, further_back
from mathutils import Vector


def power(kit):
    motor(kit)
    with kit.on("exhaust"):
        port = on_the_cylinder(0.110, 0.062, 0.012)
        kit.small(kit.lathe, port, LEAN @ Vector((-1, 0, 0)), [(0, 0.026), (0.010, 0.026), (0.012, 0.020)], "sheet_metal", 0.8, sides=10)
        line = [port, (-0.232, 0.028, 0.520), (-0.262, 0.056, 0.450), (-0.254, 0.092, 0.340), (-0.206, 0.116, 0.262), (-0.100, 0.132, 0.236)]
        kit.pipe(line, 0.0175, "sheet_metal", 1.10, sides=12, steps=4)
        end = Vector((0.230, 0.150, 0.243)) + LONGER
        kit.tube([(-0.104, 0.1315, 0.2363), (0.080, 0.142, 0.232), end], 0.0175, "sheet_metal", 1.10, sides=12)
        # Clamps hold it to the frame.
        for x in (0.350, 0.880):
            kit.small(kit.ring, (x, 0.1455, 0.2345), (1, 0, 0), [(-0.010, 0.0215), (0.010, 0.0215), (0.010, 0.017), (-0.010, 0.017)], "bike_red", 0.9, sides=10)
    with further_back(kit):
        silencer(kit)
