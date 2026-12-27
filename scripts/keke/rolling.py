"""What rolls and springs on the tricycle: three small wheels of steel, the rear arm, its shafts and its springs."""

from bike.kit import SIDE
from bike.places import both
from mathutils import Vector
from vehicles.model import Vehicle
from vehicles.trim import wheel

from keke.places import FRONT_AXLE, REAR_AXLE, SHOCK_FOOT, SHOCK_TOP, SWING_AT, TRACK, WHEEL, WIDE


def rolling(kit):
    v = Vehicle(1 if kit.light else 2)
    v.kit = kit
    wheel(v, "wheel_front", FRONT_AXLE, WHEEL, WIDE - 0.015, 1, holes=6, tyre_on="tyre_front")
    # Everybody sees both faces of the front wheel.
    rim(kit)
    for side in (1, -1):
        wheel(v, "wheel_rear", REAR_AXLE + SIDE * side * TRACK, WHEEL, WIDE, side, holes=6, tyre_on="tyre_rear")
    arm(kit)
    shocks(kit)


def rim(kit):
    """The left face of the front wheel."""
    half, r = (WIDE - 0.015) / 2, WHEEL * 0.62
    dish = [(half * 0.70, r * 0.98), (half * 0.95, r), (half * 0.95, r * 0.90), (half * 0.82, r * 0.82), (half * 0.86, r * 0.34), (half * 1.1, r * 0.26), (half * 1.1, 0.001)]
    with kit.on("wheel_front"):
        kit.lathe(FRONT_AXLE, -SIDE, dish if not kit.light else dish[1::2], "sheet_metal", sides=36, look=lambda i, j: ("sheet_metal", {2: 0.75, 3: 0.95}.get(i, 1.05)))


def arm(kit):
    """One arm for each rear wheel. A shaft in a rubber sleeve drives each: they are the chain of the tricycle."""
    with kit.on("swingarm"):
        kit.tube([SWING_AT - SIDE * 0.420, SWING_AT + SIDE * 0.420], 0.020, "charcoal", 1.4, sides=10)
        for _, side in both():
            kit.tube([SWING_AT + SIDE * side * 0.380, REAR_AXLE + SIDE * side * 0.430], [0.024, 0.028], "charcoal", 1.4, sides=10)
            foot = SHOCK_FOOT.copy()
            foot.y *= side
            kit.tube([foot, REAR_AXLE + SIDE * side * 0.430], 0.018, "charcoal", 1.4, sides=8)
    with kit.on("chain"):
        for _, side in both():
            kit.lathe(REAR_AXLE + SIDE * side * 0.215, SIDE * side, [(0, 0.044), (0.020, 0.040), (0.040, 0.026), (0.150, 0.016), (0.225, 0.016)], "charcoal", 1.5, sides=14)
    with kit.on("brake_rear"):
        for _, side in both():
            kit.lathe(REAR_AXLE + SIDE * side * 0.440, SIDE * side, [(0, 0.092), (0.024, 0.098), (0.030, 0.090)], "sheet_metal", 0.75, sides=22)


def shocks(kit, high=SHOCK_TOP, low=SHOCK_FOOT):
    """`high` and `low` are the two ends of the right one."""
    for name, side in both():
        top, foot = (end * Vector((1, side, 1)) for end in (high, low))
        way, long = (foot - top).normalized(), (foot - top).length
        with kit.on(f"shock_{name}"):
            kit.lathe(top, way, [(-0.010, 0.030), (0.012, 0.034), (0.016, 0.018), (0.120, 0.017)], "charcoal", 1.7, sides=12)
            kit.lathe(top + way * 0.110, way, [(0, 0.009), (long - 0.120, 0.009)], "sheet_metal", 1.2, sides=8)
            kit.lathe(top + way * (long - 0.030), way, [(0, 0.034), (0.010, 0.034), (0.030, 0.018)], "sheet_metal", 0.85, sides=12)
            if kit.light:
                kit.lathe(top, way, [(0.020, 0.028), (long - 0.034, 0.028)], "sheet_metal", 1.0, sides=10)
            else:
                kit.spring(top + way * 0.018, top + way * (long - 0.028), 0.028, 0.0055, 7, "sheet_metal", 1.25)
