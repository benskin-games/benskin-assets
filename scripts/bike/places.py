"""The measures that several parts of the bike share, in metres."""

from mathutils import Matrix, Vector

FRONT_AXLE = Vector((-0.689, 0.0, 0.310))
REAR_AXLE = Vector((0.571, 0.0, 0.310))
WHEEL = 0.310

# The handlebar turns here, around the line of the steering tube.
STEER_AT = Vector((-0.400, 0.0, 0.820))
STEER_UP = Vector((0.438, 0.0, 0.899)).normalized()
STEER_AHEAD = Vector((-STEER_UP.z, 0.0, STEER_UP.x))
# How far the fork is ahead of the steering tube, and to each side.
FORK_AHEAD, FORK_SIDE = 0.0364, 0.084

SWING_AT = Vector((0.140, 0.0, 0.360))
SHOCK_TOP = Vector((0.405, 0.128, 0.655))
SHOCK_FOOT = Vector((0.500, 0.128, 0.345))
SPRING_UP = (SHOCK_TOP - SHOCK_FOOT).normalized()

# What holds each part, and the point that it turns around. The others hang on the bike itself.
HOLDERS = {
    "wheel_front": ("handlebar", FRONT_AXLE),
    "tyre_front": ("wheel_front", FRONT_AXLE),
    "mudguard_front": ("handlebar", Vector()),
    "fork_lower": ("handlebar", Vector()),
    "brake_front": ("handlebar", Vector()),
    "headlamp": ("handlebar", Vector((-0.5, 0, 0.89))),
    "headlamp_glass": ("headlamp", Vector()),
    "dials": ("handlebar", Vector()),
    "cables": ("handlebar", Vector()),
    "indicator_front_left": ("handlebar", Vector((-0.470, -0.085, 0.865))),
    "indicator_front_right": ("handlebar", Vector((-0.470, 0.085, 0.865))),
    "mirror_left": ("handlebar", Vector((-0.3, -0.21, 1.09))),
    "mirror_right": ("handlebar", Vector((-0.3, 0.21, 1.09))),
    "handlebar": (None, STEER_AT),
    "wheel_rear": (None, REAR_AXLE),
    "tyre_rear": ("wheel_rear", REAR_AXLE),
    "swingarm": (None, SWING_AT),
    "brake_rear": ("swingarm", SWING_AT),
    "chain": ("swingarm", SWING_AT),
    "shock_left": (None, SHOCK_TOP * Vector((1, -1, 1))),
    "shock_right": (None, SHOCK_TOP),
    "stand": (None, Vector((0.1, 0, 0.22))),
    "kick_starter": (None, Vector((0.045, 0.150, 0.345))),
    "tail_lamp": (None, Vector((0.880, 0, 0.700))),
    "indicator_rear_left": (None, Vector((0.835, -0.075, 0.655))),
    "indicator_rear_right": (None, Vector((0.835, 0.075, 0.655))),
}


def on_the_fork(up, side=0.0, ahead=FORK_AHEAD):
    """A place on the front end: along the steering tube, to one side, and ahead of the tube."""
    return STEER_AT + STEER_UP * up + STEER_AHEAD * ahead + Vector((0, side, 0))


# The parts whose z is not upright: the line of the steering tube, and that of each spring.
UPRIGHT = {"handlebar": STEER_UP, "shock_left": SPRING_UP, "shock_right": SPRING_UP}


def place_of(part, holders, upright):
    """Where the origin of a part is, and how it is turned."""
    _, at = holders.get(part, (None, Vector()))
    up = upright.get(part, Vector((0, 0, 1)))
    turn = Matrix((Vector((up.z, 0, -up.x)), (0, 1, 0), up)).transposed()
    return Matrix.Translation(at) @ turn.to_4x4()


def both():
    """The two sides of the bike, with their names."""
    return (("left", -1), ("right", 1))
