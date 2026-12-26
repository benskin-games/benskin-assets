"""Where the joints of each animal are in its detailed model, for `fit_animal.py`.

All places are `(y, z)` in the units of the detailed model, seen from its left: `-y` is ahead and `z` is up.
Someone read them from pictures of the models. The left side gives the name of a joint of the legs, and the
right side follows. The script finds the width by itself.
"""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Fit:
    """How one detailed model becomes an animal of the game."""

    # How many metres one unit of the detailed model is.
    scale: float
    joints: dict
    # Bones that stand beside the middle, such as ears: how far to the left. One that ends in `.L` has its mirror.
    beside: dict = field(default_factory=dict)


FITS = {
    "zebu": Fit(
        1.08,
        {
            "hips": (0.57, 0.28), "spine2": (0.22, 0.22), "chest": (-0.13, 0.26), "neck1": (-0.42, 0.22), "head": (-0.62, 0.30), "ear.L": (-0.63, 0.455),
            "clavicle.L": (-0.15, 0.28), "frontUpr.L": (-0.26, -0.02), "frontLwr.L": (-0.19, -0.24), "frontHorselink.L": (-0.20, -0.47), "frontToe.L": (-0.17, -0.72),
            "rearUpr.L": (0.60, 0.17), "rearLwr.L": (0.55, -0.18), "rearHorselink.L": (0.735, -0.42), "rearToe.L": (0.695, -0.70),
            "tail_01": (0.80, 0.28), "tail1": (0.87, 0.17), "tail2": (0.90, 0.0), "tail3": (0.91, -0.18), "tail4": (0.91, -0.36), "tail_06": (0.91, -0.50),
        },
        {"ear.L": 0.115},
    ),
    "goat": Fit(
        0.48,
        {
            "root": (0.43, 0.17), "hips": (0.25, 0.25), "spine2": (0.0, 0.24), "chest": (-0.28, 0.22), "neck_01": (-0.40, 0.25), "neck1": (-0.50, 0.34), "neck2": (-0.60, 0.52), "head": (-0.63, 0.54),
            "clavicle.L": (-0.30, 0.22), "frontUpr.L": (-0.36, 0.02), "frontLwr.L": (-0.27, -0.27), "frontHorselink.L": (-0.265, -0.46), "frontToe.L": (-0.265, -0.68),
            "rearUpr.L": (0.43, 0.17), "rearLwr.L": (0.38, -0.20), "rearHorselink.L": (0.565, -0.42), "rearToe.L": (0.50, -0.68),
        },
    ),
    "crossing-pig": Fit(
        0.56,
        {
            "hips": (0.55, 0.35), "spine2": (0.25, 0.36), "chest": (-0.03, 0.35), "neck1": (-0.35, 0.34), "neck_02": (-0.48, 0.35), "head": (-0.54, 0.34), "ear.L": (-0.57, 0.48),
            "clavicle.L": (-0.18, 0.35), "frontUpr.L": (-0.24, 0.10), "frontLwr.L": (-0.16, -0.10), "frontHorselink.L": (-0.145, -0.36), "frontToe.L": (-0.14, -0.55),
            "rearUpr.L": (0.55, 0.30), "rearLwr.L": (0.58, -0.06), "rearHorselink.L": (0.765, -0.32), "rearToe.L": (0.71, -0.56),
            "tail1": (0.86, 0.42), "tail3": (0.92, 0.20), "tail_03": (0.915, -0.05),
        },
        {"ear.L": 0.13},
    ),
    "crossing-cat": Fit(
        0.225,
        {
            "hips": (0.40, 0.22), "spine2": (0.12, 0.22), "spine_03": (-0.10, 0.22), "chest": (-0.30, 0.22), "neck1": (-0.46, 0.25), "neck2": (-0.62, 0.45), "head": (-0.68, 0.50),
            "neck_04": (-0.67, 0.67), "neck_05": (-0.67, 0.67),
            "clavicle.L": (-0.42, 0.24), "frontUpr.L": (-0.42, 0.08), "frontLwr.L": (-0.33, -0.15), "frontHorselink.L": (-0.365, -0.62), "frontToe.L": (-0.43, -0.74),
            "rearUpr.L": (0.42, 0.12), "rearLwr.L": (0.38, -0.17), "rearHorselink.L": (0.70, -0.50), "rearToe.L": (0.56, -0.73),
            "tail_01": (0.68, 0.22), "tail1": (0.77, 0.10), "tail3": (0.84, -0.02), "tail4": (0.875, -0.14), "tail_05": (0.875, -0.24),
        },
        {"neck_04": -0.115, "neck_05": 0.115},
    ),
    "crossing-donkey": Fit(
        0.8,
        {
            "hips": (0.55, 0.25), "spine2": (0.35, 0.23), "spine_03": (0.15, 0.22), "chest": (-0.02, 0.22), "neck1": (-0.25, 0.24), "mane": (-0.20, 0.42), "neck2": (-0.40, 0.30),
            "head_05": (-0.42, 0.56), "neck3": (-0.53, 0.39), "head": (-0.63, 0.46), "head_06": (-0.66, 0.54), "head_07": (-0.57, 0.60), "head_08": (-0.68, 0.56), "head_09": (-0.68, 0.56),
            "clavicle.L": (-0.22, 0.15), "frontUpr.L": (-0.18, -0.06), "frontLwr.L": (-0.165, -0.40), "frontHorselink.L": (-0.16, -0.64), "frontToe.L": (-0.20, -0.71),
            "rearUpr.L": (0.62, 0.12), "rearLwr.L": (0.55, -0.15), "rearHorselink.L": (0.70, -0.38), "rearFoot.L": (0.68, -0.64), "rearToe.L": (0.64, -0.71),
            "tail1": (0.79, 0.28), "tail2": (0.85, 0.20), "tail3": (0.885, 0.0), "tail4": (0.89, -0.18), "tail_05": (0.90, -0.30),
        },
        {"head_08": 0.075, "head_09": -0.075},
    ),
    "crossing-camel": Fit(
        1.25,
        {
            "root": (0.72, 0.38), "hips": (0.60, 0.38), "spine2": (0.40, 0.38), "spine_03": (0.10, 0.36), "chest": (-0.20, 0.30), "neck1": (-0.42, 0.30), "neck2": (-0.57, 0.42), "head": (-0.60, 0.64),
            "clavicle.L": (-0.20, 0.30), "frontUpr.L": (-0.08, 0.02), "frontLwr.L": (-0.075, -0.37), "frontHorselink.L": (-0.06, -0.58), "frontToe.L": (-0.06, -0.74),
            "rearUpr.L": (0.72, 0.33), "rearLwr.L": (0.68, -0.02), "rearHorselink.L": (0.79, -0.37), "rearToe.L": (0.76, -0.73),
            "tail1": (0.80, 0.42), "tail2": (0.87, 0.30), "tail4": (0.90, 0.12), "tail_04": (0.91, -0.05),
        },
    ),
    "hen": Fit(
        0.24,
        {"root": (-0.20, -0.945), "hips": (-0.15, -0.15), "leg.L": (-0.20, -0.50), "shank.L": (-0.21, -0.62), "foot.L": (-0.23, -0.87), "neck": (-0.28, 0.35), "head": (-0.28, 0.68), "tail": (0.25, 0.0)},
    ),
    "crossing-duck": Fit(
        0.272,
        {"root": (-0.05, -0.79), "hips": (-0.05, -0.08), "leg.L": (-0.13, -0.45), "shank.L": (-0.14, -0.58), "foot.L": (-0.14, -0.73), "neck": (-0.50, 0.28), "head": (-0.50, 0.58), "tail": (0.45, -0.33)},
    ),
    "crossing-egret": Fit(
        0.32,
        {"root": (-0.03, -0.95), "hips": (-0.03, 0.05), "leg.L": (-0.02, -0.22), "shank.L": (0.02, -0.51), "foot.L": (-0.05, -0.88), "neck": (-0.30, 0.55), "head": (-0.25, 0.76), "tail": (0.25, -0.20)},
    ),
}
