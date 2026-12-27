"""What rolls and springs on the tricycle for goods: the front wheel of the first bike, and two of steel on one axle."""

from bike.kit import SIDE
from bike.places import FRONT_AXLE, both
from bike.rolling import disc, front_brake, rim, tyre
from cargo.places import REAR_AXLE, SHOCK_FOOT, SHOCK_TOP, SWING_AT, TRACK, WHEEL, WIDE
from keke.rolling import shocks
from mathutils import Vector
from vehicles.model import Vehicle
from vehicles.trim import wheel

STEEL = ("charcoal", 1.4)


def rolling(kit):
    with kit.on("tyre_front"):
        tyre(kit, FRONT_AXLE)
    with kit.on("wheel_front"):
        rim(kit, FRONT_AXLE)
        disc(kit, FRONT_AXLE)
    front_brake(kit)
    v = Vehicle(1 if kit.light else 2)
    v.kit = kit
    for side in (1, -1):
        wheel(v, "wheel_rear", REAR_AXLE + SIDE * side * TRACK, WHEEL, WIDE, side, tyre_on="tyre_rear")
    axle(kit)
    shocks(kit, SHOCK_TOP, SHOCK_FOOT)


def axle(kit):
    """One stiff axle between two arms. A shaft drives it: it is the chain of the tricycle."""
    with kit.on("swingarm"):
        kit.tube([SWING_AT - SIDE * 0.300, SWING_AT + SIDE * 0.300], 0.020, *STEEL, sides=10)
        kit.tube([REAR_AXLE - SIDE * (TRACK - 0.040), REAR_AXLE + SIDE * (TRACK - 0.040)], 0.028, *STEEL, sides=12)
        for _, side in both():
            kit.tube([SWING_AT + SIDE * side * 0.270, REAR_AXLE + SIDE * side * 0.270], 0.024, *STEEL, sides=10)
        kit.lathe(REAR_AXLE, Vector((1, 0, 0)), [(-0.120, 0.035), (-0.070, 0.085), (0, 0.105), (0.070, 0.085), (0.100, 0.040)], *STEEL, sides=20)
    with kit.on("chain"):
        kit.tube([(SWING_AT.x - 0.060, 0, 0.400), (REAR_AXLE.x - 0.100, 0, WHEEL)], 0.022, "sheet_metal", 0.7, sides=12)
        kit.lathe((SWING_AT.x - 0.060, 0, 0.400), (1, 0, 0), [(-0.030, 0.026), (-0.020, 0.038), (0.030, 0.038), (0.040, 0.026)], "sheet_metal", 0.6, sides=12)
    with kit.on("brake_rear"):
        for _, side in both():
            kit.lathe(REAR_AXLE + SIDE * side * (TRACK - 0.110), SIDE * side, [(0, 0.110), (0.028, 0.118), (0.036, 0.108)], "sheet_metal", 0.75, sides=22)
