"""Where the small parts of each animal are: its eyes, jaw, ears, wings and toes.

All places are in metres on the standing animal, as `x` to its left, `-y` ahead and `z` up. Someone read
them from pictures of the models, so a new body of an animal needs new numbers.
"""

from dataclasses import dataclass, field

import numpy as np

# How deep the axis of an eyelid is under the eye, and how far its skin reaches, in half heights of the eye.
LID_DEPTH = 3.0
LID_WIDE, LID_FADES = 1.5, 2.6
# How soft the edge between the jaw and the head is, in shares of the length of the jaw: at the lips and at the hinge.
LIP, CHEEK = 0.1, 0.35


@dataclass(frozen=True)
class Parts:
    """The parts of one animal. The left eye comes first, then the right one."""

    eyes: tuple
    # Half the height of an eye.
    eye: float
    # The front of the mouth, its corner and the hinge of the jaw, as `y` and `z`.
    jaw: tuple = ()
    # Which bone of the file holds each ear, or where a new one starts and ends.
    ears: dict = field(default_factory=dict)
    # Nothing above this height belongs to an ear when it is nearer to the middle than this.
    horns: tuple = ()
    # The shoulder of the left wing and its tip, as `y` and `z`.
    wing: tuple = ()
    chews: bool = False


def pair(x, y, z):
    return ((x, y, z), (-x, y, z))


ANIMALS = {
    "zebu": Parts(((0.022, -0.92, 1.13), (-0.19, -0.92, 1.13)), 0.022, ((-1.10, 0.886), (-1.04, 0.875), (-0.85, 0.98)), {"L": "ear.L", "R": "ear.R"}, (1.22, 9), chews=True),
    "goat": Parts(
        pair(0.061, -0.365, 0.640),
        0.0135,
        ((-0.475, 0.534), (-0.43, 0.543), (-0.34, 0.59)),
        {"L": ((0.063, -0.315, 0.655), (0.110, -0.305, 0.692)), "R": ((-0.066, -0.315, 0.655), (-0.133, -0.305, 0.735))},
        (0.695, 0.08),
        chews=True,
    ),
    "crossing-dog": Parts(pair(0.036, -0.44, 0.523), 0.010, ((-0.515, 0.463), (-0.435, 0.458), (-0.39, 0.48)), {"L": "ear.L", "R": "ear.R"}),
    "crossing-pig": Parts(pair(0.062, -0.467, 0.405), 0.011, ((-0.58, 0.256), (-0.50, 0.305), (-0.40, 0.32)), {"L": "ear.L", "R": "ear.R"}, chews=True),
    "crossing-cat": Parts(pair(0.023, -0.294, 0.278), 0.0098, ((-0.31, 0.246), (-0.29, 0.243), (-0.265, 0.255)), {"L": "neck_05", "R": "neck_04"}),
    "crossing-donkey": Parts(pair(0.10, -0.633, 0.94), 0.017, ((-0.73, 0.695), (-0.665, 0.745), (-0.53, 0.84)), {"L": "head_08", "R": "head_09"}, chews=True),
    "crossing-camel": Parts(
        pair(0.112, -1.065, 1.95),
        0.023,
        ((-1.32, 1.80), (-1.20, 1.835), (-1.00, 1.88)),
        {"L": ((0.12, -0.93, 1.99), (0.215, -0.93, 2.08)), "R": ((-0.12, -0.93, 1.99), (-0.215, -0.93, 2.08))},
        chews=True,
    ),
    "crossing-sheep": Parts(((0.057, -0.427, 0.794), (-0.070, -0.427, 0.794)), 0.009, ((-0.565, 0.693), (-0.515, 0.703), (-0.40, 0.74)), {"L": "head_02", "R": "head_01"}, chews=True),
    "hen": Parts(pair(0.0145, -0.172, 0.375), 0.0045, wing=((-0.085, 0.25), (0.07, 0.215))),
    "crossing-duck": Parts(pair(0.03, -0.19, 0.385), 0.005, wing=((-0.11, 0.22), (0.18, 0.14))),
    "crossing-egret": Parts(pair(0.0175, -0.154, 0.581), 0.005, wing=((-0.075, 0.385), (0.16, 0.21))),
    "crossing-rooster": Parts(pair(0.026, -0.266, 0.473), 0.005, wing=((-0.14, 0.285), (0.03, 0.255))),
    "crossing-chick": Parts(pair(0.013, -0.0505, 0.092), 0.0033, wing=((-0.025, 0.072), (0.026, 0.053))),
}


def step(low, high, value):
    """Goes softly from 0 at `low` to 1 at `high`."""
    share = np.clip((value - low) / (high - low), 0, 1)
    return share * share * (3 - 2 * share)


def lid_share(places, eye, outwards, half):
    """How much each place follows an eyelid, which closes from above.

    The rim of the lid follows it whole. The eye under it folds down to its lower edge, and the skin above it
    stretches.
    """
    up = np.array([0, 0, 1.0])
    up = up - outwards * (up @ outwards)
    up /= np.linalg.norm(up)
    along = np.cross(up, outwards)
    away = (places - eye) / half
    high, wide, deep = away @ up, np.abs(away @ along), np.abs(away @ outwards)
    share = np.where(high < 1, (high + 1) / 2, 1 - step(1, 3.5, high))
    return np.clip(share, 0, 1) * (1 - step(LID_WIDE, LID_FADES, wide)) * (1 - step(2, 3, deep))


def jaw_share(places, jaw):
    """How much each place of the head follows the jaw: what is under the line of the mouth, up to the hinge."""
    lips, corner, hinge = (np.array(place) for place in jaw)
    length = np.linalg.norm(hinge - lips)
    share = np.zeros(len(places))
    back = (places[:, 1] - lips[0]) / (hinge[0] - lips[0])
    at_corner = (corner[0] - lips[0]) / (hinge[0] - lips[0])
    line = np.interp(back, [0, at_corner, 1], [lips[1], corner[1], hinge[1]])
    soft = np.interp(back, [at_corner, 1], [LIP, CHEEK]) * length
    share = step(-soft / 2, soft / 2, line - places[:, 2])
    return share * (1 - step(0.45, 1.0, back))
