"""Things that stand around a poor house: chairs, blocks, bricks and firewood."""

import math

from . import looks
from .solid import moved


def armchair(s, x, y, z, turn, look=looks.WOOD):
    """A wooden armchair, as carpenters sell beside the road. It looks towards -y."""
    with s.at(moved(x, y, z, turn=turn)):
        for e in (-0.29, 0.29):
            s.box((e - 0.028, e + 0.028), (-0.30, -0.245), (0.0, 0.575), look, 0, 0.006)
            s.loft(
                [
                    [(e - 0.026, b, c), (e + 0.026, b, c), (e + 0.026, b + 0.05, c), (e - 0.026, b + 0.05, c)]
                    for b, c in ((0.24, 0.0), (0.22, 0.36), (0.31, 0.93))
                ],
                look,
                -4,
            )
            s.box((e - 0.045, e + 0.045), (-0.34, 0.27), (0.575, 0.602), look, 5, 0.008, 2)
            s.box((e - 0.014, e + 0.014), (-0.245, 0.23), (0.27, 0.34), look, -7, 0.004)
        s.box((-0.262, 0.262), (-0.295, -0.268), (0.26, 0.35), look, 3, 0.004)
        for i in range(5):
            b = -0.29 + 0.107 * i
            s.box((-0.262, 0.262), (b, b + 0.095), (0.35 - 0.007 * i, 0.369 - 0.007 * i), look, 0, 0.005)
        for i in range(4):
            c = 0.44 + 0.125 * i
            b = 0.222 + (c - 0.36) * 0.158
            with s.at(moved(0, b, c, tilt=-0.156)):
                s.box((-0.262, 0.262), (-0.012, 0.008), (0.0, 0.10), look, 0, 0.005)


def block(s, x, y, z, turn=0.0, look=looks.GREY_BLOCK):
    """A concrete block of 40 cm with its two deep holes, which lies on its side."""
    with s.at(moved(x, y, z, turn=turn)):
        s.box((-0.20, 0.20), (-0.10, 0.10), (0.0, 0.195), look, 0, 0.007)
        for e in (-0.095, 0.095):
            s.box((e - 0.065, e + 0.065), (-0.055, 0.055), (0.12, 0.1965), looks.DARK, 0, 0)


def brick_pile(s, x, y, rows=(3, 2, 1), step=0.41, high=0.232, deep=0.22):
    """Earth bricks that nobody used. The rows get shorter towards the top."""
    for row, count in enumerate(rows):
        for i in range(count):
            at = x + (i - (count - 1) / 2) * step + s.random.uniform(-0.02, 0.02)
            with s.at(moved(at, y + s.random.uniform(-0.01, 0.01), row * high, turn=s.random.uniform(-0.05, 0.05))):
                s.box((-0.19, 0.19), (-deep / 2, deep / 2), (0.0, high - 0.004), looks.EARTH_BRICK, 0, 0.016, 2)


def firewood(s, x, y, z, wide=1.3, high=0.62, long=0.42):
    """Split logs in a stack against a wall. Their ends look towards -y."""
    r, row, c = 0.052, 0, z + 0.056
    while c < z + high:
        count = int((wide - (r if row % 2 else 0)) / (2 * r))
        for i in range(count):
            thick = r * s.random.uniform(0.78, 1.05)
            a = x - wide / 2 + r * (2 * i + 1 + row % 2)
            b = y + s.random.uniform(-0.03, 0.03)
            s.tube([(a, b - long / 2, c), (a, b + long / 2, c)], thick, looks.OLD_WOOD, s.random.uniform(-10, 14), 7)
        row, c = row + 1, c + r * math.sqrt(3)
