"""What rolls and springs on the giant bike: the usual parts, further back, and a second chain."""

from bike.kit import SIDE
from bike.places import FRONT_AXLE, REAR_AXLE
from bike.rolling import CHAIN_Y, PINION_AT, chain, disc, front_brake, rear_brake, rim, shocks, sprocket, swingarm, tyre
from giant.places import LONGER, further_back


def rolling(kit):
    with kit.on("tyre_front"):
        tyre(kit, FRONT_AXLE)
    with kit.on("wheel_front"):
        rim(kit, FRONT_AXLE)
        disc(kit, FRONT_AXLE)
    front_brake(kit)
    with further_back(kit):
        with kit.on("tyre_rear"):
            tyre(kit, REAR_AXLE)
        with kit.on("wheel_rear"):
            rim(kit, REAR_AXLE)
            sprocket(kit, REAR_AXLE)
        swingarm(kit)
        chain(kit)
        rear_brake(kit)
        shocks(kit)
    first_chain(kit)


def first_chain(kit):
    """The welders put a second shaft at the swingarm. A chain in a long case drives it."""
    front, rear = PINION_AT + SIDE * CHAIN_Y, PINION_AT + LONGER + SIDE * CHAIN_Y
    with kit.on("frame"):
        for z in (-0.032, 0.032):
            kit.box(((front.x + rear.x) / 2 + 0.040, front.y, front.z + z), (rear.x - front.x - 0.120, 0.022, 0.014), "charcoal", 1.7, cut=0.004)
        kit.lathe(rear - SIDE * 0.016, SIDE, [(0, 0.044), (0.010, 0.044)], "sheet_metal", 0.6, sides=18)
        kit.lathe(rear - SIDE * 0.020, SIDE, [(0, 0.012), (0.160, 0.012)], "sheet_metal", 0.8, sides=8)
