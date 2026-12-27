"""The measures of the city scooter, in metres.

The driver finds the grips and the seat where he knows them from the first bike. His feet are at the same
height too, but on a flat floor. Its small wheels stand on the ground of the file.
"""

from bike import places as town
from bike.places import STEER_AHEAD, STEER_UP
from mathutils import Vector

WHEEL = 0.240
FRONT_AXLE = Vector((-0.723, 0.0, WHEEL))
REAR_AXLE = Vector((0.560, 0.0, WHEEL))
FORK_SIDE = 0.074

# The engine and the rear wheel swing together, around a point below the seat.
SWING_AT = Vector((0.200, 0.0, 0.290))
SHOCK_TOP = Vector((0.440, 0.126, 0.560))
SHOCK_FOOT = Vector((0.530, 0.126, 0.285))
SPRING_UP = (SHOCK_TOP - SHOCK_FOOT).normalized()

LAMP_AT = Vector((-0.486, 0, 0.992))
FLOOR = 0.290

HOLDERS = {
    **town.HOLDERS,
    "wheel_front": ("handlebar", FRONT_AXLE),
    "tyre_front": ("wheel_front", FRONT_AXLE),
    "headlamp": ("handlebar", Vector((-0.440, 0, 0.990))),
    "indicator_front_left": ("handlebar", Vector((-0.420, -0.120, 1.005))),
    "indicator_front_right": ("handlebar", Vector((-0.420, 0.120, 1.005))),
    "wheel_rear": (None, REAR_AXLE),
    "tyre_rear": ("wheel_rear", REAR_AXLE),
    "swingarm": (None, SWING_AT),
    "brake_rear": ("swingarm", SWING_AT),
    "chain": ("swingarm", SWING_AT),
    "shock_left": (None, SHOCK_TOP * Vector((1, -1, 1))),
    "shock_right": (None, SHOCK_TOP),
    "kick_starter": (None, Vector((0.300, -0.170, 0.262))),
    "indicator_rear_left": (None, Vector((0.800, -0.120, 0.640))),
    "indicator_rear_right": (None, Vector((0.800, 0.120, 0.640))),
}
UPRIGHT = {"handlebar": STEER_UP, "shock_left": SPRING_UP, "shock_right": SPRING_UP}


def on_the_fork(up, side=0.0, ahead=town.FORK_AHEAD):
    """A place on the front end: along the steering tube, to one side, and ahead of the tube."""
    return town.STEER_AT + STEER_UP * up + STEER_AHEAD * ahead + Vector((0, side, 0))
