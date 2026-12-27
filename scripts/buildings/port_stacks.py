"""Containers in the port: two stacks, and one that stands open with its sacks."""

import math
import random

from . import looks, signs
from .port_parts import BOXES, FLOOR_WOOD, HIGH, LETTERS, LINES, WIDE, container, frame, leaf, papers, waves
from .solid import moved


def stack(s, long, plan, seed, middle, gap=0.10):
    """`plan[row][column]` is how many stand over each other. Only the walls that people see are drawn."""
    chance, last = random.Random(seed), []
    rows, columns = len(plan), len(plan[0])

    def high(row, column):
        return plan[row][column] if 0 <= row < rows and 0 <= column < columns else 0

    for i in range(rows):
        for j in range(columns):
            for level in range(plan[i][j]):
                colour = chance.choice([name for name in BOXES if name not in last[-2:]])
                last.append(colour)
                seen = {
                    "f": high(i - 1, j) <= level, "b": high(i + 1, j) <= level,
                    "l": high(i, j - 1) <= level or j > 0, "r": high(i, j + 1) <= level or j < columns - 1,
                }  # fmt: skip
                x = j * (long + 0.32) + chance.uniform(-0.03, 0.03) - middle[0]
                y = i * (WIDE + gap) + chance.uniform(-0.02, 0.02) - middle[1]
                turned = j == 0 and long < 7
                sides = "".join(name for name, is_seen in seen.items() if is_seen)
                place = moved(x, y, level * 2.60)
                if turned:
                    place = moved(x + long, y + WIDE, level * 2.60, turn=math.pi)
                    sides = sides.translate(str.maketrans("fblr", "bfrl"))
                line = LINES.get(colour) if chance.random() < 0.75 else None
                with s.at(place):
                    container(s, long, colour, sides, line, level == plan[i][j] - 1, level < 2)


def long_stack(s):
    stack(s, 12.19, [[3], [4], [2]], 5, (6.095, 3.76))


def short_stack(s):
    stack(s, 6.06, [[2, 1], [3, 2], [2, 3]], 12, (6.22, 3.76))


def open_container(s):
    """A green container with both doors open. Sacks fill it, and some already lie outside."""
    long, look = 6.06, BOXES["green"]
    with s.at(moved(-4.14, -1.18)):
        frame(s, long, look)
        z = (0.13, HIGH - 0.09)
        for place, wide in (
            (moved(y=0.03), long), (moved(long, WIDE - 0.03, turn=math.pi), long),
            (moved(0.03, WIDE, turn=-math.pi / 2), WIDE),
        ):  # fmt: skip
            with s.at(place):
                waves(s, (0.13, wide - 0.13), z, look)
                if wide == long:
                    signs.words(s, "KMC", long / 2, 1.45, 0.72, LETTERS, 0.0, 0.005, 2.4)
        s.box((0.05, long - 0.05), (0.05, WIDE - 0.05), (HIGH - 0.06, HIGH - 0.03), look, 5, 0)
        for i in range(10):
            x = 0.30 + 0.56 * i
            s.box((x, x + 0.28), (0.16, WIDE - 0.16), (HIGH - 0.035, HIGH - 0.018), look, 8, 0.006)
        for i in range(8):
            y = 0.10 + 0.28 * i
            s.box((0.08, long - 0.03), (y, y + 0.272), (0.10, 0.17), FLOOR_WOOD, s.random.uniform(-9, 7), 0.004)
        for y, way, turn in ((0.02, 1, -0.38), (WIDE - 0.02, -1, 0.12)):
            with s.at(moved(long + 0.02, y, 0.15, turn=turn)):
                leaf(s, 1.17, look, 1 if way > 0 else 1)
                if way < 0:
                    papers(s, 0.62)
        for i in range(3):
            for level in range(4 if i < 2 else 3):
                for j in range(4):
                    if i == 2 or j in (0, 3) or level > 1:
                        x = long - 0.62 - i * 0.92 + s.random.uniform(-0.03, 0.03)
                        lying(s, x, 0.42 + j * 0.535, 0.17 + level * 0.215, s.random.uniform(-0.09, 0.09))
        for x, y, z0, turn in ((1.68, 0.75, 0.0, 0.35), (1.76, 1.35, 0.0, -0.21), (1.70, 1.05, 0.215, 1.05)):
            lying(s, long + x, y, z0, turn)


def lying(s, x, y, z, turn=0.0, long=0.86, wide=0.52, high=0.23, look=looks.SACK, sides=12):
    """A full sack on its side: soft, with a seam at both ends and a print on top."""
    with s.at(moved(x, y, z, turn=turn)):
        rings = []
        for t, q in ((-1, 0.12), (-0.94, 0.45), (-0.70, 0.90), (0, 1.0), (0.70, 0.90), (0.94, 0.45), (1, 0.12)):
            rings.append(
                [
                    (
                        t * long / 2,
                        math.cos(2 * math.pi * j / sides) * wide / 2 * (0.80 + 0.20 * q),
                        high / 2 + math.sin(2 * math.pi * j / sides) * high / 2 * q,
                    )
                    for j in range(sides)
                ]
            )
        s.loft(rings, look, s.random.uniform(-8, 6))
