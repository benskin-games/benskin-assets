"""The measures of the trail bike, in metres.

The driver, his clients and what they carry sit on it as on the bike that every rider starts with: the seat,
the grips and the footrests are in the same places. The whole bike stands higher, so its wheels are
lower in the file, and the ground is at -LIFT.
"""

from bike import places as town
from bike.places import STEER_AHEAD, STEER_UP
from mathutils import Vector

# How much higher than the other bike it stands.
LIFT = 0.080
FRONT_WHEEL, REAR_WHEEL = 0.335, 0.315
FRONT_AXLE = Vector((-0.716, 0.0, FRONT_WHEEL - LIFT))
REAR_AXLE = Vector((0.585, 0.0, REAR_WHEEL - LIFT))
FORK_SIDE = 0.092

SWING_AT = town.SWING_AT
SHOCK_TOP = Vector((0.392, 0.130, 0.655))
SHOCK_FOOT = Vector((0.496, 0.130, 0.292))
SPRING_UP = (SHOCK_TOP - SHOCK_FOOT).normalized()

LAMP_AT = Vector((-0.560, 0, 0.912))

# What holds each part, and the point that it turns around, where it differs from the other bike.
HOLDERS = {
    **town.HOLDERS,
    "wheel_front": ("handlebar", FRONT_AXLE),
    "tyre_front": ("wheel_front", FRONT_AXLE),
    "headlamp": ("handlebar", Vector((-0.5, 0, 0.90))),
    "indicator_front_left": ("handlebar", Vector((-0.475, -0.110, 0.880))),
    "indicator_front_right": ("handlebar", Vector((-0.475, 0.110, 0.880))),
    "wheel_rear": (None, REAR_AXLE),
    "tyre_rear": ("wheel_rear", REAR_AXLE),
    "shock_left": (None, SHOCK_TOP * Vector((1, -1, 1))),
    "shock_right": (None, SHOCK_TOP),
    "indicator_rear_left": (None, Vector((0.880, -0.050, 0.752))),
    "indicator_rear_right": (None, Vector((0.880, 0.050, 0.752))),
}
UPRIGHT = {"handlebar": STEER_UP, "shock_left": SPRING_UP, "shock_right": SPRING_UP}


def on_the_fork(up, side=0.0, ahead=town.FORK_AHEAD):
    """A place on the front end: along the steering tube, to one side, and ahead of the tube."""
    return town.STEER_AT + STEER_UP * up + STEER_AHEAD * ahead + Vector((0, side, 0))
