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
    "zebu": Parts(pair(0.0918, -0.8072, 1.3763), 0.0184, ((-1.0016, 1.1355), (-0.8936, 1.1355), (-0.71, 1.1873)), {"L": "ear.L", "R": "ear.R"}, (1.4519, 9), chews=True),
    "goat": Parts(pair(0.0552, -0.3694, 0.6687), 0.0067, ((-0.4472, 0.576), (-0.4112, 0.589), (-0.3368, 0.6034)), {"L": ((0.0648, -0.3008, 0.6874), (0.1392, -0.2888, 0.7018)), "R": ((-0.0648, -0.3008, 0.6874), (-0.1392, -0.2888, 0.7018))}, (0.7162, 9), chews=True),
    "crossing-dog": Parts(pair(0.027, -0.359, 0.547), 0.0078, ((-0.405, 0.4755), (-0.362, 0.485), (-0.315, 0.492)), {"L": "ear.L", "R": "ear.R"}),
    "crossing-pig": Parts(pair(0.0532, -0.3955, 0.6004), 0.0123, ((-0.5047, 0.4604), (-0.4403, 0.4912), (-0.3619, 0.5192)), {"L": "ear.L", "R": "ear.R"}, chews=True),
    "crossing-cat": Parts(pair(0.0146, -0.1867, 0.3035), 0.0067, ((-0.207, 0.2742), (-0.1913, 0.272), (-0.1665, 0.281)), {"L": "neck_05", "R": "neck_04"}),
    "crossing-donkey": Parts(pair(0.0704, -0.6382, 0.9803), 0.0104, ((-0.7182, 0.7547), (-0.6782, 0.7947), (-0.5422, 0.8867)), {"L": "head_08", "R": "head_09"}, chews=True),
    "crossing-camel": Parts(pair(0.1162, -0.8854, 2.0347), 0.02, ((-1.1604, 1.916), (-1.0229, 1.966), (-0.7979, 1.9785)), {"L": ((0.1063, -0.7167, 2.041), (0.1438, -0.7041, 2.1347)), "R": ((-0.1063, -0.7167, 2.041), (-0.1438, -0.7041, 2.1347))}, chews=True),
    "crossing-sheep": Parts(((0.057, -0.427, 0.794), (-0.070, -0.427, 0.794)), 0.009, ((-0.565, 0.693), (-0.515, 0.703), (-0.40, 0.74)), {"L": "head_02", "R": "head_01"}, chews=True),
    "hen": Parts(pair(0.0168, -0.0337, 0.418), 0.0053, wing=((-0.0337, 0.2644), (0.0983, 0.1612))),
    "crossing-duck": Parts(pair(0.0239, -0.1454, 0.4091), 0.006, wing=((-0.1018, 0.2241), (0.1484, 0.1425))),
    "crossing-egret": Parts(pair(0.0208, -0.0793, 0.5687), 0.0058, wing=((-0.0415, 0.4167), (0.1569, 0.1447))),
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
