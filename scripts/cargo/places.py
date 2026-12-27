"""The measures of the blue tricycle for goods that the player drives, in metres.

It is the `prop-tricycle` of the streets. Its front half is the first bike, so the driver, the handlebar and the
engine are where they always are. The box stands behind him, with a bench for one client at its front wall.
"""

from contextlib import contextmanager

from bike import places as town
from bike.places import FRONT_AXLE, STEER_UP
from giant.places import in_colours
from keke.places import as_a_bike
from mathutils import Vector
from vehicles import tricycle as street

# The box of the street tricycle stands this much further back here, where the first bike is in its place.
BACK = -street.SHIFT
FRONT, REAR = street.FRONT + BACK.x, street.REAR + BACK.x
HALF, FLOOR, EDGE = street.HALF, street.FLOOR, street.HIGH
WHEEL, WIDE, TRACK = street.WHEEL, 0.125, street.TRACK
REAR_AXLE = Vector((street.AXLE + BACK.x, 0.0, WHEEL))

# The axle swings around a point under the front of the box.
SWING_AT = Vector((0.980, 0.0, 0.420))
SHOCK_TOP = Vector((REAR_AXLE.x + 0.040, 0.270, 0.575))
SHOCK_FOOT = Vector((REAR_AXLE.x + 0.020, 0.270, 0.315))
SPRING_UP = (SHOCK_TOP - SHOCK_FOOT).normalized()

# The bench of the client: its middle, how high, and where the load starts behind it.
BENCH, SEAT, LOAD = 1.080, 1.060, 1.300

INDICATOR_REAR = Vector((REAR, 0.380, 0.560))
BEHIND = {
    "wheel_rear": (None, REAR_AXLE),
    "tyre_rear": ("wheel_rear", REAR_AXLE),
    "swingarm": (None, SWING_AT),
    "brake_rear": ("swingarm", SWING_AT),
    "chain": ("swingarm", SWING_AT),
    "shock_left": (None, SHOCK_TOP * Vector((1, -1, 1))),
    "shock_right": (None, SHOCK_TOP),
    "tail_lamp": (None, Vector((REAR, 0, 0.560))),
    "indicator_rear_left": (None, INDICATOR_REAR * Vector((1, -1, 1))),
    "indicator_rear_right": (None, INDICATOR_REAR),
}
HOLDERS = {**{name: it for name, it in town.HOLDERS.items() if name != "stand"}, **BEHIND}
UPRIGHT = {"handlebar": STEER_UP, "shock_left": SPRING_UP, "shock_right": SPRING_UP}

__all__ = ["BACK", "BENCH", "EDGE", "FLOOR", "FRONT", "FRONT_AXLE", "HALF", "HOLDERS", "INDICATOR_REAR", "LOAD", "REAR", "REAR_AXLE", "SEAT", "SHOCK_FOOT", "SHOCK_TOP", "SWING_AT", "TRACK", "UPRIGHT", "WHEEL", "WIDE", "in_blue"]


@contextmanager
def in_blue(kit, body="frame"):
    """The shapes of the street tricycle that this block draws get the blue of this one, and what is their body
    becomes this part."""
    with in_colours(kit, {"ripe_plantain": "cloth_blue"}), as_a_bike(kit, body):
        yield
