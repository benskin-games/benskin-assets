"""The measures of the yellow tricycle that the player drives, in metres.

It is the `prop-keke` of the streets, around the driver of the first bike. He sits lower than on the bike, and
so does the handlebar, by `LOWER`. The bench for three clients stands behind him.
"""

from contextlib import contextmanager

from bike import places as town
from bike.places import STEER_AHEAD, STEER_UP
from mathutils import Vector

# How much lower than on the first bike the driver and the handlebar are.
LOWER = Vector((0, 0, -0.150))
STEER_AT = town.STEER_AT + LOWER
WHEEL, WIDE, TRACK = 0.205, 0.115, 0.530
FRONT_AXLE = Vector((-0.760, 0.0, WHEEL))
REAR_AXLE = Vector((1.371, 0.0, WHEEL))

# The rear axle swings around a point below the floor.
SWING_AT = Vector((0.960, 0.0, 0.250))
SHOCK_TOP = Vector((1.400, 0.330, 0.520))
SHOCK_FOOT = Vector((1.400, 0.330, 0.225))
SPRING_UP = (SHOCK_TOP - SHOCK_FOOT).normalized()

# The floor under the feet, the top of the body, and the lowest and the highest point of the roof.
FLOOR, BELT, EAVES, ROOF = 0.360, 1.050, 1.530, 1.720
# Where the three clients sit: the middle of the bench, how far apart, and how high.
BENCH, APART, SEAT = 1.290, 0.360, 0.715
# The seat of the driver: its middle, and how high.
DRIVER, STOOL = 0.200, 0.650

LAMP_AT = Vector((-0.665, 0.0, 0.790))
INDICATOR_FRONT = Vector((-0.640, 0.300, 0.620))
INDICATOR_REAR = Vector((1.735, 0.500, 0.735))
MIRROR = Vector((-0.480, 0.385, 1.100))

HOLDERS = {
    "wheel_front": ("handlebar", FRONT_AXLE),
    "tyre_front": ("wheel_front", FRONT_AXLE),
    "mudguard_front": ("handlebar", Vector()),
    "fork_lower": ("handlebar", Vector()),
    "brake_front": ("handlebar", Vector()),
    "dials": ("handlebar", Vector()),
    "cables": ("handlebar", Vector()),
    "handlebar": (None, STEER_AT),
    "headlamp": (None, LAMP_AT + Vector((0.050, 0, 0))),
    "headlamp_glass": ("headlamp", Vector()),
    "indicator_front_left": (None, INDICATOR_FRONT * Vector((1, -1, 1))),
    "indicator_front_right": (None, INDICATOR_FRONT),
    "indicator_rear_left": (None, INDICATOR_REAR * Vector((1, -1, 1))),
    "indicator_rear_right": (None, INDICATOR_REAR),
    "mirror_left": (None, MIRROR * Vector((1, -1, 1))),
    "mirror_right": (None, MIRROR),
    "wheel_rear": (None, REAR_AXLE),
    "tyre_rear": ("wheel_rear", REAR_AXLE),
    "swingarm": (None, SWING_AT),
    "brake_rear": ("swingarm", SWING_AT),
    "chain": ("swingarm", SWING_AT),
    "shock_left": (None, SHOCK_TOP * Vector((1, -1, 1))),
    "shock_right": (None, SHOCK_TOP),
    "kick_starter": (None, Vector((0.080, -0.300, FLOOR))),
    "tail_lamp": (None, Vector((1.700, 0, 0.650))),
}
UPRIGHT = {"handlebar": STEER_UP, "shock_left": SPRING_UP, "shock_right": SPRING_UP}


def on_the_fork(up, side=0.0, ahead=0.0):
    """A place on the front end: along the steering tube, to one side, and ahead of the tube."""
    return STEER_AT + STEER_UP * up + STEER_AHEAD * ahead + Vector((0, side, 0))


@contextmanager
def as_a_bike(kit, body="frame"):
    """The shapes of the vehicles of the streets that this block draws get the yellow of the tricycle,
    and what is their body becomes this part."""
    on, paint = kit.on, kit.paint
    kit.on = lambda name: on({"body": body}.get(name, name))
    kit.paint = lambda face, colour, shade=1.0: paint(face, {"paint": "ripe_plantain"}.get(colour, colour), shade)
    yield
    kit.on, kit.paint = on, paint
