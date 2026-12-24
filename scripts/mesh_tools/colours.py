"""Colours in CIELAB: conversion, and the colour that a side or a part of a mesh shows."""

from collections import defaultdict

import numpy as np

from mesh_tools.shape import find_sides

WHITE = np.array([0.95047, 1.0, 1.08883])
TO_XYZ = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750], [0.0193339, 0.1191920, 0.9503041]])


def to_lab(srgb):
    linear = np.where(srgb <= 0.04045, srgb / 12.92, ((srgb + 0.055) / 1.055) ** 2.4)
    xyz = linear @ TO_XYZ.T / WHITE
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], axis=-1)


def to_srgb(lab):
    y = (lab[..., 0] + 16) / 116
    f = np.stack([y + lab[..., 1] / 500, y, y - lab[..., 2] / 200], axis=-1)
    xyz = np.where(f > 0.206893, f**3, (f - 16 / 116) / 7.787) * WHITE
    linear = np.clip(xyz @ np.linalg.inv(TO_XYZ).T, 0, 1)
    srgb = np.where(linear <= 0.0031308, linear * 12.92, 1.055 * linear ** (1 / 2.4) - 0.055)
    return np.rint(srgb * 255) / 255


def hex_to_srgb(colour):
    return np.array([int(colour[i : i + 2], 16) for i in (1, 3, 5)]) / 255


def sample(lab, points):
    limits = np.array(lab.shape[1::-1])
    column, row = np.clip(points * limits, 0, limits - 1).astype(int).T
    return lab[row, column]


def side_colour(side, uv, lab):
    """Returns the median colour of a side, from points spread evenly over its faces."""
    steps = [(i, j, 8 - i - j) for i in range(9) for j in range(9 - i)]
    points = np.concatenate([np.array(steps) / 8 @ np.array([loop[uv].uv for loop in face.loops]) for face in side])
    return np.median(sample(lab, points), axis=0)


def choose_colour(part, uv, lab, swatches):
    """Returns the colour that is nearest for most of the surface of a part."""
    votes = defaultdict(float)
    for side in find_sides(part):
        colour = side_colour(side, uv, lab)
        nearest = min(swatches, key=lambda name: np.linalg.norm(colour - swatches[name]))
        votes[nearest] += sum(face.calc_area() for face in side)
    return max(votes, key=votes.get)
