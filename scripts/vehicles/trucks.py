"""The trucks: an old one with a bonnet and a cover, a dump truck and a tanker."""

import math

import bmesh
from bike.kit import SIDE
from mathutils import Vector

from vehicles.body import mouth, nose_of, side_at
from vehicles.cars import box
from vehicles.forms import barrel, hull, prism, rounded, smooth, spread, tower
from vehicles.model import TAIL_LAMP
from vehicles.trim import fender, handle, plate, round_lamp, tall_mirror, wiper
from vehicles.vans import screen, set_wheels


def rails(v, front, rear, height, half=0.42, deep=0.18):
    """The two beams that carry a truck, with what hangs on them."""
    with v.kit.on("body"):
        for side in (1, -1):
            v.kit.box(((front + rear) / 2, side * half, height), (rear - front, 0.09, deep), "charcoal", 1.25)
        if not v.detail:
            return
        for x in spread(front + 0.3, rear - 0.06, 6 if v.is_fine else 2):
            v.kit.box((x, 0, height), (0.09, 2 * half, deep * 0.8), "charcoal", 1.1)


def axle(v, x, z, half, springs=0.42):
    """A beam between two wheels, on its springs."""
    if not v.detail:
        return
    with v.kit.on("body"):
        v.kit.tube([(x, -half, z), (x, half, z)], 0.06, "charcoal", 1.1, sides=12)
        if v.is_fine:
            v.kit.lathe((x, 0, z), (1, 0, 0), [(-0.20, 0.07), (-0.13, 0.17), (0, 0.21), (0.13, 0.17), (0.20, 0.07)], "charcoal", 1.2, sides=20)
            for side in (1, -1):
                for leaf in range(4):
                    long = 0.56 - leaf * 0.11
                    line = [(x + a * long, side * springs, z + 0.075 + leaf * -0.022 + 0.10 * a * a * (long / 0.56)) for a in (-1, -0.5, 0, 0.5, 1)]
                    v.kit.loft([[Vector(p) + Vector((0, b, c)) for b, c in ((-0.04, 0), (0.04, 0), (0.04, 0.016), (-0.04, 0.016))] for p in line], "charcoal", 1.3)


def tank(v, at, long, radius, side):
    """A fuel tank with its straps and its lid."""
    if not v.detail:
        return
    x, y, z = at
    with v.kit.on("body"):
        ends = [(-long / 2, radius * 0.90), (-long / 2 + 0.02, radius), (long / 2 - 0.02, radius), (long / 2, radius * 0.90)]
        v.kit.lathe(at, (1, 0, 0), ends, "sheet_metal", 0.75, sides=v.pick(8, 20, 28))
        if v.is_fine:
            for off in (-long * 0.28, long * 0.28):
                v.kit.lathe((x + off, y, z), (1, 0, 0), [(-0.025, radius * 1.02), (0.025, radius * 1.02)], "charcoal", 1.2, sides=28)
            v.kit.lathe((x + long * 0.40, y + side * radius * 0.6, z + radius * 0.7), (0, side * 0.6, 0.8), [(0, 0.05), (0.05, 0.05), (0.055, 0.035)], "charcoal", 1.0, sides=16)


def truck(v):
    """7 m long, with its engine in front and a cloth over its load."""
    nose = v.skin(hull(
        (-3.22, -1.10),
        low=[(-3.3, 0.86), (-1, 0.80)], belt=[(-3.3, 1.30), (-2.6, 1.38), (-1, 1.42)], top=[(-3.3, 1.47), (-2.7, 1.56), (-1, 1.62)],
        wide=[(-3.3, 0.44), (-2.4, 0.56), (-1.7, 0.74), (-1, 0.80)], foot=0.98, waist=(1.0, 0.5), square=2.6, radius=(0.12, 0.02), lift=(0.3, 0.8), edge=0.05,
        along=v.pick(2, 12, 30), up=v.pick(2, 5, 10), corner=v.pick(1, 3, 5),
        warp=lambda x, y, z: (x + (0.10 * y * y / 0.2 if x < -2.7 else 0) * min(1, (-2.7 - x) / 0.4), y, z),
    ))
    front, rear, half = [(0.80, -1.92), (1.56, -1.90), (2.10, -1.70), (2.26, -1.52)], [(0.80, -0.62), (2.26, -0.66)], [(0.80, 0.90), (1.50, 0.92), (2.10, 0.81), (2.26, 0.74)]
    cab = v.skin(tower((0.80, 2.24), front, rear, half, corner=(0.20, 0.16), bow=(0.10, 0.02), barrel=0.01, edge=0.17, crown=0.05,
                       up=v.pick(3, 7, 16), along=v.pick(2, 6, 16), turns=v.pick(1, 3, 6), across=v.pick(2, 4, 7)))
    f, w = smooth(front), smooth(half)
    low, high = 1.585, 2.045
    v.both(v.window, cab, rounded([(f(low) + 0.30, low), (-0.80, low), (-0.80, high), (f(high) + 0.27, high)], 0.07, 5), (0.4, 1.4), seal=0.022)
    v.both(v.groove, cab, rounded([(-1.68, 0.90), (-0.74, 0.90), (-0.74, 2.10), (-1.45, 2.10), (-1.66, 1.55)], 0.07, 5), (0.4, 1.4))
    for side in (1, -1):
        pane = [(side * 0.018, 1.625), (side * 0.72, 1.625), (side * 0.66, 2.06), (side * 0.018, 2.06)]
        v.window(cab, rounded(pane, [0.02, 0.08, 0.08, 0.02], 5), "x", (-3, -1.2), seal=0.022)
    screen(v, cab, w, 1.62, 2.02, 0.28, (-0.9, 0), 0.07)
    at, out = nose_of(nose), side_at(cab)
    if v.detail:
        # The grille of the 1960s: upright bars in a round frame.
        frame = rounded([(-0.34, 0.92), (0.34, 0.92), (0.31, 1.36), (-0.31, 1.36)], 0.09, 6)
        if v.is_fine:
            v.cut(nose, prism(frame, "x", -4, -3.02))
            v.layer(nose, frame, "x", (-4, -2.9), -0.06, "dark")
        with v.kit.on("body"):
            for i in range(9):
                y = -0.28 + i * 0.07
                v.kit.tube([(at(y, z) + 0.012, y, z) for z in (0.93, 1.05, 1.2, 1.35)], 0.011, "sheet_metal", 1.0, sides=v.pick(3, 3, 8))
            v.kit.lathe((at(0, 1.42) + 0.01, 0, 1.415), (-1, 0, 0.15), [(-0.02, 0.05), (0.004, 0.05), (0.012, 0.038)], "sheet_metal", 1.1, sides=20)
            # The seam in the middle of the bonnet, and the slits in its sides.
            v.kit.tube([(x, 0, z) for x, z in ((-3.12, 1.515), (-2.9, 1.552), (-2.6, 1.573), (-2.3, 1.588), (-1.95, 1.602))], 0.012, "paint", 0.9, sides=8)
            side_skin = side_at(nose)
            for i in range(5):
                x = -2.62 + i * 0.13
                for side in (1, -1):
                    v.kit.box((x, side * (side_skin(x, 1.24) + 0.002), 1.24), (0.045, 0.02, 0.20), "charcoal", 0.8, cut=0.008)
    for side in (1, -1):
        fender(v, (-2.218, side * 0.90, 0.54), 0.60, 0.46, 18, 172, thick=0.07, drop=0.16)
        with v.kit.on("body"):
            # What fills the room between the bonnet and the mudguard, and the step under the door.
            v.kit.small(v.kit.box, (-2.30, side * 0.60, 1.00), (1.0, 0.24, 0.10), "charcoal", 1.0)
            v.kit.box((-1.18, side * 0.94, 0.66), (0.90, 0.30, 0.05), "charcoal", 1.3, cut=0.015)
            if v.is_fine:
                for x in (-1.50, -0.86):
                    v.kit.tube([(x, side * 0.92, 0.66), (x, side * 0.74, 0.86)], 0.022, "charcoal", 1.1, sides=8)
        if v.is_fine:
            with v.kit.on("body"):
                v.kit.lathe((-2.93, side * 0.80, 1.02), (-1, 0, 0), [(-0.26, 0.05), (-0.16, 0.115), (-0.02, 0.145)], "paint", 1.0, sides=28)
        round_lamp(v, (-2.93 if v.is_fine else -2.80, side * 0.80, 1.02), 0.125)
        if v.is_fine:
            with v.kit.on("body"):
                v.kit.lathe((-2.42, side * 1.00, 1.20), (-0.3, 0, 1), [(-0.03, 0.045), (0.03, 0.045), (0.05, 0.025)], "#E07A22", 1.0, sides=14)
        tall_mirror(v, (-1.92, side * 1.17, 1.80), (-1.72, side * 0.86, 1.78), side, (0.03, 0.075, 0.15))
        handle(v, (-0.90, side * out(-0.90, 1.44), 1.44), side)
    if v.detail:
        glass = nose_of(cab)
        for foot, middle in ((0.36, 0.30), (-0.36, -0.42)):
            wiper(v, (glass(foot, 1.60) - 0.012, foot, 1.60), (glass(middle, 1.76) - 0.012, middle, 1.76), (-1, 0, 0.3), 0.34)
    steel_bumper(v, -3.42, 0.72, 1.02, 0.20)
    plate(v, (-3.475, 0, 0.72), (-1, 0, 0), "PM 0716-A")
    rails(v, -3.30, 3.30, 0.72)
    axle(v, -2.218, 0.50, 0.75)
    axle(v, 1.611, 0.50, 0.70)
    tank(v, (0.05, -0.78, 0.68), 0.80, 0.22, -1)
    flat_bed(v)
    cover(v)
    set_wheels(v, -2.218, 1.611, 0.905, 0.50, 0.24, "truck", double=0.05, rear_track=0.955)
    tail(v, 3.34, 0.72, 0.86, "PM 0716-A")


def steel_bumper(v, x, z, half, high, colour="charcoal", shade=1.35):
    """A steel beam whose ends bend back."""
    if not v.detail:
        with v.kit.on("body"):
            v.kit.box((x, 0, z), (0.10, 2 * half, high), colour, shade)
        return
    section = rounded([(-0.05, -high / 2), (0.05, -high / 2), (0.05, high / 2), (-0.05, high / 2)], 0.025, 4 if v.is_fine else 1)
    line = [(0.26, -half), (0.10, -half + 0.05), (0.015, -half + 0.16), (0, -half + 0.32), (0, half - 0.32), (0.015, half - 0.16), (0.10, half - 0.05), (0.26, half)]
    if not v.is_fine:
        line = [line[i] for i in (0, 3, 4, 7)]
    with v.kit.on("body"):
        v.kit.loft([[Vector((x + dx + a * (0.4 if i in (0, len(line) - 1) else 1), y, z + b)) for a, b in section] for i, (dx, y) in enumerate(line)], colour, shade)


def tail(v, x, z, half, words):
    """The beam with the lamps at the back."""
    with v.kit.on("body"):
        v.kit.box((x, 0, z), (0.07, 2 * half, 0.14), "charcoal", 1.3, cut=0.02)
    for side in (1, -1):
        for y, colour, part in ((half - 0.10, "#B8241C", TAIL_LAMP), (half - 0.24, "#E07A22", "body"))[: v.pick(1, 2, 2)]:
            with v.kit.on(part):
                if v.is_fine:
                    v.kit.lathe((x + 0.035, side * y, z), (1, 0, 0), [(-0.02, 0.058), (0.010, 0.058), (0.012, 0.050), (0.026, 0.042), (0.030, 0.015)], colour, 1.0, sides=20)
                else:
                    v.kit.box((x + 0.04, side * y, z), (0.03, 0.10, 0.10), colour, 1.0)
    plate(v, (x + 0.042, 0, z), (1, 0, 0), words)


def boards(v, front, rear, half, low, high, count, colour, thick=0.05, posts=6, lids=True):
    """The sides of a load, made of boards or of ribbed sheets between posts."""
    kit = v.kit
    with kit.on("body"):
        for side in (1, -1):
            step = (high - low) / count
            for i in range(count if v.detail else 1):
                deep = step if v.detail else high - low
                z = low + step * (i + 0.5) if v.detail else (low + high) / 2
                kit.box(((front + rear) / 2, side * half, z), (rear - front, thick, deep - (0.012 if v.detail else 0)), colour, 1.0 if i % 2 else 0.93, cut=0)
            for i in range(posts if v.detail else 0):
                x = front + 0.05 + (rear - front - 0.10) * i / (posts - 1)
                kit.box((x, side * (half + thick * 0.9), (low + high) / 2), (0.075, 0.05, high - low + 0.03), colour, 0.80)
        for x in (front, rear) if lids else (front,):
            for i in range(count if v.detail else 1):
                deep = step if v.detail else high - low
                z = low + step * (i + 0.5) if v.detail else (low + high) / 2
                kit.box((x, 0, z), (thick, 2 * half - thick, deep - (0.012 if v.detail else 0)), colour, 0.97 if i % 2 else 0.90)
            if v.detail:
                out = thick * 0.9 if x > 0 else -thick * 0.9
                for y in (-half * 0.62, 0, half * 0.62):
                    kit.box((x + out, y, (low + high) / 2), (0.05, 0.075, high - low + 0.03), colour, 0.80)


def flat_bed(v):
    with v.kit.on("body"):
        v.kit.box((1.45, 0, 1.09), (3.95, 2.20, 0.10), "charcoal", 1.35)
        for side in (1, -1):
            v.kit.box((1.45, side * 0.40, 0.93), (3.75, 0.08, 0.24), "charcoal", 1.2)
        if v.is_fine:
            # Beams across, but over the wheels.
            for x in (-0.30, 0.20, 0.70, 2.40, 2.80, 3.20):
                v.kit.box((x, 0, 1.015), (0.07, 2.10, 0.06), "charcoal", 1.15)
    boards(v, -0.45, 3.40, 1.10, 1.15, 1.65, 4, "board", posts=7)
    for side in (1, -1):
        if v.detail:
            with v.kit.on("body"):
                fold = [(2.22, side * 0.93, 1.04), (2.26, side * 0.93, 0.68), (2.24, side * 0.93, 0.34)]
                v.kit.loft([[Vector(p) + Vector((a, b, 0)) for a, b in ((0, -0.22), (0, 0.22), (0.012, 0.22), (0.012, -0.22))] for p in fold], "charcoal", 1.1)


def cover(v):
    """The cloth hangs a little between its hoops, and its foot is tied down."""
    hoops, front, rear = 5, -0.47, 3.44
    step = (rear - front - 0.2) / (hoops - 1)

    def sag(x):
        return 0.5 - 0.5 * math.cos(2 * math.pi * (x - front - 0.1) / step)

    def warp(x, y, z):
        up = max(0.0, min(1.0, (z - 1.60) / 1.0))
        hang = sag(x) if front + 0.1 < x < rear - 0.1 else 0
        wave = 0.010 * math.sin(x * 9 + z * 5) + 0.007 * math.sin(x * 23 + 1)
        return x, y * (1 - 0.022 * hang * up) + math.copysign(wave * (1 - up * 0.5), y) * (abs(y) > 0.5), z - 0.055 * hang * max(0.0, up - 0.5) * 2 * (1 - (y / 1.2) ** 2 * 0.4)

    v.skin(hull(
        (front, rear), low=[(front, 1.57)], belt=[(front, 2.61)], top=[(front, 3.05)], wide=[(front, 1.15)],
        foot=1.17, waist=(1.0, 0.5), square=2.3, radius=(0.05, 0.05), lift=(0.0, 0.8), edge=0.02,
        along=v.pick(2, 18, 64), up=v.pick(2, 6, 12), corner=v.pick(1, 3, 5), warp=warp if v.detail else None,
    ), "load", "cloth")
    if v.is_fine:
        with v.kit.on("body"):
            for side in (1, -1):
                line = [(front + 0.04 + i * (rear - front - 0.08) / 24, side * (1.205 + 0.006 * (i % 2)), 1.61 - 0.05 * (i % 2)) for i in range(25)]
                v.kit.tube(line, 0.008, "wall_cream", 0.85, sides=5)


def tall_cab(v, x, foot, roof, half, wheel, words, sleeper=1.45):
    """A cabin over the engine. `x` is its front, and `wheel` is (x, z, radius)."""
    high = roof - foot
    front = [(foot, x + 0.05), (foot + high * 0.42, x), (foot + high * 0.90, x + 0.17), (roof, x + 0.24)]
    rear, wide = [(foot, x + sleeper), (roof, x + sleeper - 0.06)], [(foot, half * 0.98), (foot + high * 0.45, half), (foot + high * 0.90, half * 0.93), (roof, half * 0.88)]
    cab = v.skin(tower((foot, roof), front, rear, wide, corner=(0.20, 0.12), bow=(0.09, 0.01), barrel=0.0, edge=0.16, crown=0.05,
                       up=v.pick(3, 8, 20), along=v.pick(2, 6, 18), turns=v.pick(1, 4, 6), across=v.pick(2, 4, 8)))
    f, w = smooth(front), smooth(wide)
    low, top = foot + high * 0.49, foot + high * 0.875
    screen(v, cab, w, low, top, 0.13, (x - 1, x + 0.6), 0.09, seal=0.03)
    door = [(x + 0.24, foot + 0.12), (x + sleeper - 0.42, foot + 0.12), (x + sleeper - 0.28, foot + 0.45), (x + sleeper - 0.28, top + 0.06), (x + 0.36, top + 0.06)]
    v.both(v.groove, cab, rounded(door, 0.07, 5), (half * 0.5, half * 1.4))
    v.both(v.window, cab, rounded([(f(low) + 0.32, low - 0.04), (x + sleeper - 0.36, low - 0.04), (x + sleeper - 0.36, top), (f(top) + 0.27, top)], 0.07, 5), (half * 0.5, half * 1.4), seal=0.025)
    nose, out = nose_of(cab), side_at(cab)
    at = foot + high * 0.22
    mouth(v, cab, box(-half * 0.55, at - 0.14, half * 0.55, at + 0.16, 0.05), (x - 1, x + 0.20), 5, surface=nose, badge=0.06, thick=0.015)
    if v.detail:
        # The panel under the windscreen, and the steps to the door.
        v.groove(cab, box(-half * 0.80, foot + 0.05, half * 0.80, low - 0.10, 0.06), "x", (x - 1, x + 0.25))
        for foot_at, middle in ((half * 0.52, half * 0.30), (-half * 0.05, -half * 0.30)):
            wiper(v, (nose(foot_at, low - 0.02) - 0.014, foot_at, low - 0.02), (nose(middle, low + 0.22) - 0.012, middle, low + 0.22), (-1, 0, 0.15), 0.55)
    # The wheels need their room, and a dark lip runs around it.
    steps = v.pick(8, 22, 44)
    ring = [(wheel[0] + math.cos(2 * math.pi * (i + 0.5) / steps) * wheel[2], wheel[1] + math.sin(2 * math.pi * (i + 0.5) / steps) * wheel[2]) for i in range(steps)]
    for side in (1, -1):
        v.cut(cab, prism(ring, "y", *sorted((side * half * 0.5, side * 2))))
        fender(v, (wheel[0], side * (half - 0.14), wheel[1]), wheel[2] - 0.03, 0.38, -2, 182, "charcoal", 1.25, 0.03, 0.03)
        tall_mirror(v, (x - 0.06, side * (half + 0.20), low + 0.22), (x + 0.20, side * half * 0.95, low + 0.24), side, (0.04, 0.09, 0.19))
        handle(v, (x + sleeper - 0.44, side * out(x + sleeper - 0.44, low - 0.16), low - 0.16), side)
        z = foot + 0.02
        with v.kit.on("body"):
            if v.is_fine:
                v.kit.lathe((x + 0.17, side * (half - 0.005), low - 0.25), (-0.2, side, 0), [(-0.03, 0.05), (0.012, 0.05), (0.022, 0.03)], "#E07A22", 1.0, sides=14)
        round_lamp(v, (nose(side * half * 0.76, z + 0.17) + 0.01, side * half * 0.76, z + 0.17), 0.095, (-1, side * 0.10, 0))
    steel_bumper(v, x - 0.06, foot - 0.10, half + 0.02, 0.26)
    plate(v, (x - 0.115, 0, foot - 0.10), (-1, 0, 0), words, (0.50, 0.12))
    return cab


def dump_truck(v):
    """7 m long, with a heap of laterite."""
    tall_cab(v, -3.38, 0.86, 2.74, 1.14, (-1.83, 0.594, 0.70), "BO 6392-G", sleeper=2.0)
    rails(v, -3.0, 3.25, 0.82, 0.44, 0.20)
    axle(v, -1.83, 0.594, 0.9)
    axle(v, 1.905, 0.594, 0.8)
    tank(v, (0.20, -0.86, 0.72), 0.80, 0.25, -1)
    set_wheels(v, -1.83, 1.905, 1.07, 0.594, 0.29, "truck", double=0.05, rear_track=1.10)
    front, rear, half, low, high = -1.10, 3.38, 1.24, 1.36, 2.36
    with v.kit.on("body"):
        v.kit.box(((front + rear) / 2, 0, low - 0.04), (rear - front, 2 * half, 0.10), "skip", 0.8)
        if v.is_fine:
            for side in (1, -1):
                v.kit.box(((front + rear) / 2, side * 0.44, 1.10), (rear - front - 0.3, 0.10, 0.36), "charcoal", 1.2, cut=0.02)
            # The ram that lifts the skip.
            v.kit.tube([(-0.60, 0, 0.92), (0.55, 0, 1.25)], 0.075, "sheet_metal", 0.8, sides=16)
    boards(v, front, rear, half, low, high, 1, "skip", 0.055, 9)
    with v.kit.on("body"):
        for side in (1, -1):
            if v.detail:
                v.kit.box(((front + rear) / 2, side * (half + 0.03), high), (rear - front + 0.06, 0.12, 0.09), "skip", 0.9, cut=0.02)
                v.kit.tube([(rear + 0.02, side * (half - 0.06), high + 0.02), (rear + 0.02, side * (half - 0.06), high + 0.14)], 0.04, "skip", 0.7, sides=12)
        # The roof of the skip keeps stones off the cabin.
        v.kit.box((front - 0.24, 0, 2.90), (0.60, 2 * half, 0.05), "skip", 0.95, cut=0.02)
        v.kit.box((front + 0.02, 0, 2.55), (0.05, 2 * half - 0.05, 0.70), "skip", 0.88)
        if v.detail:
            for y in (-0.9, -0.3, 0.3, 0.9):
                v.kit.box((front - 0.02, y, 2.55), (0.06, 0.07, 0.68), "skip", 0.75)
                v.kit.box((front - 0.24, y, 2.865), (0.56, 0.07, 0.04), "skip", 0.75)
    v.skin(heap(front + 0.03, rear - 0.03, half - 0.03, high - 0.22, 0.72, v.pick((5, 3), (18, 10), (56, 30))), "load", "soil")
    for side in (1, -1):
        if v.detail:
            fender(v, (1.905, side * 0.93, 0.594), 0.635, 0.70, 20, 160, "charcoal", 1.2, 0.03, 0.04)
    tail(v, 3.30, 0.80, 0.95, "BO 6392-G")


def heap(front, rear, half, foot, tall, steps, rough=1.0):
    """A heap of soil that fills a box up to its edges. `rough` tells how high its bumps are."""
    mesh, (along, across) = bmesh.new(), steps
    rows = []
    for i in range(along + 1):
        row = []
        for j in range(across + 1):
            a, b = 2 * i / along - 1, 2 * j / across - 1
            round_top = max(0.0, 1 - abs(a) ** 2.2) ** 0.8 * max(0.0, 1 - abs(b) ** 2.0) ** 0.75
            bump = 0.035 * math.sin(a * 9 + b * 4) * math.cos(b * 7 - a * 3) + 0.018 * math.sin(a * 23 + b * 17)
            row.append(mesh.verts.new(((front + rear) / 2 + a * (rear - front) / 2, b * half, foot + tall * round_top + rough * bump * min(1, round_top * 3))))
        rows.append(row)
    for one, two in zip(rows, rows[1:]):
        for j in range(across):
            mesh.faces.new((one[j], two[j], two[j + 1], one[j + 1]))
    edge = [*[row[0] for row in rows], *rows[-1][1:], *[row[-1] for row in reversed(rows[:-1])], *reversed(rows[0][1:-1])]
    below = [mesh.verts.new((vert.co.x, vert.co.y, foot - 0.15)) for vert in edge]
    for i in range(len(edge)):
        k = (i + 1) % len(edge)
        mesh.faces.new((edge[i], edge[k], below[k], below[i]))
    mesh.faces.new(below)
    bmesh.ops.recalc_face_normals(mesh, faces=mesh.faces[:])
    return mesh


def tanker(v):
    """8.2 m long, with a round tank for fuel or water."""
    tall_cab(v, -4.0, 0.80, 2.66, 1.13, (-2.601, 0.521, 0.63), "GF 1048-K", sleeper=1.82)
    rails(v, -3.6, 3.95, 0.82, 0.44, 0.20)
    axle(v, -2.601, 0.521, 0.9)
    axle(v, 1.835, 0.521, 0.8)
    set_wheels(v, -2.601, 1.835, 1.045, 0.521, 0.26, "truck", double=0.05, rear_track=1.07)
    middle, half, tall = 1.92, 1.16, 0.84
    front, rear = -2.02, 3.92
    v.skin(barrel((front, rear), middle, half, tall, 0.16, 2.35, v.pick(5, 14, 26), v.pick(2, 5, 40), v.pick(1, 4, 7)), "load")
    kit = v.kit
    with kit.on("body"):
        for x in (-1.30, 0.30, 1.90, 3.30) if v.is_fine else (-1.30, 3.20):
            # A cradle under the tank.
            kit.box((x, 0, 1.04), (0.12, 1.14, 0.26), "charcoal", 1.2)
        if v.is_fine:
            for x in (-1.30, 0.30, 1.90, 3.30):
                line = [(x, half * 1.004 * math.copysign(abs(math.cos(a)) ** (2 / 2.35), math.cos(a)), middle + tall * 1.004 * math.copysign(abs(math.sin(a)) ** (2 / 2.35), math.sin(a))) for a in (2 * math.pi * (i + 0.5) / 48 for i in range(48))]
                rings = [[Vector(p) + Vector((off, 0, 0)) + (Vector((0, p[1], p[2] - middle)).normalized() * up) for off, up in ((-0.03, -0.01), (0.03, -0.01), (0.03, 0.012), (-0.03, 0.012))] for p in line]
                kit.loft(rings, "sheet_metal", 0.95, loop=True)
        if v.detail:
            # The walkway, the lids and the rail on top.
            for y in (-0.24, 0.24) if v.is_fine else (0.0,):
                kit.box((0.95, y, middle + tall + 0.045), (5.0, 0.14 if v.is_fine else 0.6, 0.03), "sheet_metal", 0.8, cut=0.008)
            for x in (-0.70, 0.95, 2.60):
                sides = 28 if v.is_fine else 8
                kit.lathe((x, 0, middle + tall - 0.03), (0, 0, 1), [(0, 0.23), (0.13, 0.23), (0.135, 0.26), (0.165, 0.26), (0.185, 0.20), (0.19, 0.03)] if v.is_fine else [(0, 0.23), (0.17, 0.23)], "sheet_metal", 1.0, sides=sides)
        if v.is_fine:
            for y in (-0.42, 0.42):
                kit.pipe([(-1.55, y, middle + tall - 0.06), (-1.55, y, middle + tall + 0.20), (-1.40, y, middle + tall + 0.26), (3.25, y, middle + tall + 0.26), (3.40, y, middle + tall + 0.20), (3.40, y, middle + tall - 0.06)], 0.016, "sheet_metal", 0.95, sides=8, steps=3)
            for y in (-0.70, -0.36):
                kit.pipe([(4.02, y, 0.95), (4.02, y, 2.62), (3.92, y, 2.98), (3.40, y, 3.02)], 0.018, "sheet_metal", 1.0, sides=8)
            for i in range(6):
                z = 1.10 + i * 0.28
                kit.tube([(4.02, -0.70, z), (4.02, -0.36, z)], 0.014, "sheet_metal", 1.0, sides=6)
            # The pipes and the taps along the side.
            for side in (1, -1):
                kit.tube([(-0.9, side * 0.98, 0.94), (1.0, side * 0.98, 0.94)], 0.075, "charcoal", 1.35, sides=14)
            for i in range(3):
                at = Vector((2.72 + i * 0.26, 1.02, 0.86))
                kit.tube([(at.x, 0.55, 1.18), (at.x, 0.80, 0.90), at], 0.045, "sheet_metal", 0.7, sides=12)
                kit.lathe(at, SIDE, [(-0.02, 0.07), (0.02, 0.07), (0.05, 0.06)], "bike_red", 0.9, sides=16)
    for side in (1, -1):
        if v.detail:
            fender(v, (1.835, side * 0.92, 0.521), 0.60, 0.66, 15, 165, "charcoal", 1.2, 0.03, 0.05)
    with v.kit.on("body"):
        v.kit.box((3.95, 0, 0.58), (0.10, 2.10, 0.14), "charcoal", 1.35, cut=0.03)
        v.kit.small(v.kit.box, (3.90, -0.44, 0.70), (0.08, 0.08, 0.22), "charcoal", 1.2)
        v.kit.small(v.kit.box, (3.90, 0.44, 0.70), (0.08, 0.08, 0.22), "charcoal", 1.2)
    tail(v, 4.00, 0.80, 0.95, "GF 1048-K")
