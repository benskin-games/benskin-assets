"""What turns with the handlebar of the tricycle: the bar of the first bike, its column, and the arms of the wheel."""

from bike.front import dials, handlebar
from bike.kit import SIDE
from bike.places import STEER_UP, both
from giant.places import further_back
from vehicles.model import Vehicle
from vehicles.trim import fender

from keke.places import FRONT_AXLE, LOWER, WHEEL, as_a_bike, on_the_fork


def front(kit):
    with further_back(kit, LOWER):
        handlebar(kit)
        dials(kit)
    column(kit)
    arms(kit)
    mudguard(kit)
    cables(kit)


def column(kit):
    """It goes through the shelf, down to the wheel."""
    with kit.on("handlebar"):
        kit.lathe(on_the_fork(-0.250), STEER_UP, [(0, 0.026), (0.390, 0.026), (0.396, 0.040), (0.410, 0.040)], "charcoal", 1.5, sides=16)
        kit.box(on_the_fork(0.150, ahead=0.012), (0.100, 0.130, 0.036), "charcoal", 1.7, cut=0.010)
        kit.box(on_the_fork(-0.262), (0.070, 0.190, 0.040), "sheet_metal", 0.7, cut=0.010)
        for _, side in both():
            top, foot = on_the_fork(-0.265, side * 0.088), on_the_fork(-0.440, side * 0.088)
            kit.tube([top, foot], 0.017, "sheet_metal", 0.8, sides=10)


def arms(kit):
    """The wheel hangs on two short arms ahead of the column, as on a scooter."""
    with kit.on("fork_lower"):
        for _, side in both():
            top, foot = on_the_fork(-0.400, side * 0.088), on_the_fork(-0.500, side * 0.088)
            kit.tube([top, foot, FRONT_AXLE + SIDE * side * 0.088], [0.021, 0.021, 0.019], "sheet_metal", 0.95, sides=12)
            kit.small(kit.lathe, FRONT_AXLE + SIDE * side * 0.088, SIDE * side, [(0.010, 0.021), (0.024, 0.021), (0.025, 0.013), (0.034, 0.013)], "sheet_metal", 0.7, sides=6)
        kit.small(kit.lathe, FRONT_AXLE, SIDE, [(-0.100, 0.010), (0.100, 0.010)], "sheet_metal", 0.7, sides=8)
    with kit.on("brake_front"):
        kit.lathe(FRONT_AXLE - SIDE * 0.050, -SIDE, [(0, 0.070), (0.014, 0.070), (0.018, 0.058)], "sheet_metal", 0.75, sides=20)
        kit.small(kit.tube, [FRONT_AXLE - SIDE * 0.072, on_the_fork(-0.470, -0.078)], 0.006, "sheet_metal", 0.9, sides=6)


def mudguard(kit):
    v = Vehicle(1 if kit.light else 2)
    v.kit = kit
    with as_a_bike(kit, "mudguard_front"):
        fender(v, FRONT_AXLE, WHEEL + 0.030, 0.150, 58, 172, "paint", 1.0, 0.012, 0.035)


def cables(kit):
    """They bend from the hands into the column, and one goes down to the brake."""
    lines = [[(-0.342, side * 0.190, 0.904), (-0.420, side * 0.140, 0.915), (-0.450, side * 0.060, 0.850), on_the_fork(0.080, side * 0.020, 0.020)] for side in (-1, 1)]
    lines.append([on_the_fork(-0.270, -0.050, 0.030), on_the_fork(-0.330, -0.106, 0.034), on_the_fork(-0.420, -0.112, 0.030), on_the_fork(-0.490, -0.078, 0.010)])
    with kit.on("cables"):
        for line in lines:
            kit.pipe(line, 0.0050, "charcoal", 1.25, sides=6, steps=6)
