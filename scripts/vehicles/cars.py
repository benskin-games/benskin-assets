"""The small cars: the saloon with the taxi and the police car, the hatchback, the station wagon and the SUV."""

from bike.kit import SIDE
from mathutils import Vector

from vehicles.body import Car, bumper, build, side_at
from vehicles.forms import rounded, smooth
from vehicles.letters import letters
from vehicles.trim import lip, rack


def box(y0, z0, y1, z1, soft=0.02):
    """An outline with straight sides and soft corners."""
    return rounded([(y0, z0), (y1, z0), (y1, z1), (y0, z1)], soft, 4)


# The top of a pane is at least this wide, in metres.
SLIM = 0.05


def lean(front, rear, low, high, first, posts, last, drop=0.0):
    """Side windows between the windscreen and the rear window. `posts` are the places of the posts between them, as (from, to)."""
    f, r = smooth(front), smooth(rear)
    edges = [(f(low) + first[0], f(high) + first[1]), *[(x, x) for post in posts for x in post], (r(low) - last[0], r(high) - last[1])]
    panes = []
    for one, two in zip(edges[::2], edges[1::2]):
        end = high - (drop if two is edges[-1] else 0)
        if two[1] < one[1] + SLIM:
            # The rear leans so much that this pane ends in a point under the roof.
            top = low + (high - low) * (two[0] - one[0] - SLIM) / (two[0] - two[1])
            panes.append([(one[0], low), (two[0], low), (one[1] + SLIM, top), (one[1], top)])
            continue
        panes.append([(one[0], low), (two[0], low), (two[1], end), (one[1], high)])
    return tuple(panes)


FRONT = [(0.80, -1.10), (0.92, -0.93), (1.30, -0.27), (1.41, 0.0)]
REAR = [(0.80, 1.78), (0.95, 1.62), (1.30, 1.06), (1.41, 0.80)]
# The ordinary saloon of the 1990s, 4.4 m long.
SALOON = Car(
    ends=(-2.15, 2.15),
    hull={
        "low": [(-2.2, 0.24), (-1.7, 0.21), (0, 0.19), (1.6, 0.22), (2.2, 0.28)],
        "belt": [(-2.2, 0.60), (-1.6, 0.71), (-0.7, 0.80), (0.8, 0.84), (1.7, 0.85), (2.2, 0.80)],
        "top": [(-2.2, 0.68), (-1.7, 0.80), (-0.9, 0.915), (0, 0.95), (1.3, 0.97), (1.7, 0.975), (2.2, 0.95)],
        "wide": [(-2.2, 0.77), (-1.5, 0.83), (0, 0.855), (1.4, 0.845), (2.2, 0.78)],
        "square": 3.2, "radius": (0.16, 0.12), "lift": (0.2, 0.45),
    },
    heights=(0.80, 1.385), front=FRONT, rear=REAR, half=[(0.80, 0.80), (0.92, 0.775), (1.30, 0.635), (1.41, 0.58)],
    wheels=(-1.33, 1.31), radius=0.30, track=0.735,
    panes=lean(FRONT, REAR, 0.925, 1.295, (0.25, 0.20), ((0.20, 0.28), (0.96, 1.01)), (0.27, 0.13), 0.02),
    doors=([(-0.80, 0.30), (0.24, 0.30), (0.24, 0.86), (-0.80, 0.86)], [(0.24, 0.30), (0.98, 0.30), (1.20, 0.62), (1.20, 0.86), (0.24, 0.86)]),
    screens=((0.935, 1.305, 0.10), (0.965, 1.305, 0.10)),
    lamps=[(box(0.42, 0.57, 0.92, 0.69), "lamp", 0.006, 0.012), (box(0.75, 0.572, 0.96, 0.688, 0.01), "orange", 0.009, 0)],
    tails=[(box(0.44, 0.63, 0.95, 0.795), "red", 0.006, 0.012), (box(0.62, 0.635, 0.76, 0.79, 0.01), "orange", 0.009, 0), (box(0.50, 0.64, 0.60, 0.70, 0.01), "lamp", 0.009, 0)],
    bumpers=(((-2.5, -1.72), (0.30, 0.52)), ((1.72, 2.5), (0.34, 0.57))),
    grille=rounded([(-0.38, 0.575), (0.38, 0.575), (0.40, 0.685), (-0.40, 0.685)], 0.025, 4),
    lids=(([(-1.93, -0.66), (-0.95, -0.70), (-0.95, 0.70), (-1.93, 0.66)], "z", (0.6, 1.4)), ([(1.60, -0.64), (2.4, -0.62), (2.4, 0.62), (1.60, 0.64)], "z", (0.86, 1.4)), ([(-0.60, 0.60), (0.60, 0.60), (0.62, 0.90), (-0.62, 0.90)], "x", (1.9, 2.6))),
    strip=((-0.86, 0.22, 0.50, 0.545), (0.26, 0.92, 0.50, 0.545)),
    handles=((0.10, 0.755), (1.02, 0.765)),
)


def saloon(v, sign=None):
    build(v, SALOON)
    if v.is_fine:
        with v.kit.on("body"):
            v.kit.tube([(0.80, 0.42, 1.36), (0.94, 0.44, 1.70)], [0.004, 0.0015], "charcoal", 1.0, sides=6)
    if sign == "taxi":
        roof_sign(v)
    elif sign == "police":
        blue_lights(v)


def roof_sign(v):
    """The yellow sign on the roof of a taxi."""
    sharp = [(-0.055, 0), (0.055, 0), (0.040, 0.10), (-0.040, 0.10)]
    outline, foot = rounded(sharp, 0.018, 3) if v.is_fine else sharp, 1.398
    layers = ((-0.19, 0.7), (-0.175, 1), (0.175, 1), (0.19, 0.7))
    with v.kit.on("body"):
        rings = [[Vector((0.36 + x * s, y, foot + z * (0.6 + 0.4 * s))) for x, z in outline] for y, s in (layers if v.is_fine else layers[1:3])]
        v.kit.loft(rings, "taxi_sign", 1.0)
        v.kit.small(v.kit.box, (0.36, 0, foot), (0.15, 0.42, 0.030), "charcoal", 1.2, cut=0.005)
        if v.is_fine:
            for turn in (-1, 1):
                up = Vector((-turn * 0.15, 0, 1)).normalized()
                letters(v, "TAXI", Vector((0.36 + turn * 0.0482, 0, foot + 0.052)), SIDE * turn, up, 0.050, "charcoal")


def blue_lights(v):
    """The lamps on the roof of the police."""
    sharp = [(-0.10, 0), (0.10, 0), (0.085, 0.10), (-0.085, 0.10)]
    outline = rounded(sharp, 0.03, 4) if v.is_fine else sharp
    with v.kit.on("body"):
        v.kit.box((0.30, 0, 1.412), (0.26, 1.02, 0.034), "charcoal", 1.1, cut=0.008)
        v.kit.small(v.kit.box, (0.30, 0.44, 1.385), (0.10, 0.05, 0.05), "charcoal", 0.9)
        v.kit.small(v.kit.box, (0.30, -0.44, 1.385), (0.10, 0.05, 0.05), "charcoal", 0.9)
        for start, end, colour in ((-0.49, -0.09, "bike_red"), (-0.08, 0.08, "wall_cream"), (0.09, 0.49, "cloth_blue")):
            layers = [(start, 0.86), (start + 0.012, 1), (end - 0.012, 1), (end, 0.86)] if v.is_fine else [(start, 1), (end, 1)]
            v.kit.loft([[Vector((0.30 + x * s, y, 1.428 + z * s)) for x, z in outline] for y, s in layers], colour, 1.1)


HATCH_FRONT = [(0.78, -0.98), (0.90, -0.82), (1.32, -0.24), (1.46, 0.02)]
HATCH_REAR = [(0.78, 1.78), (0.92, 1.735), (1.32, 1.42), (1.46, 1.28)]
HATCHBACK = Car(
    ends=(-1.80, 1.80),
    hull={
        "low": [(-1.8, 0.24), (-1.4, 0.21), (0, 0.20), (1.3, 0.22), (1.8, 0.28)],
        "belt": [(-1.8, 0.62), (-1.4, 0.72), (-0.6, 0.80), (0.8, 0.84), (1.8, 0.82)],
        "top": [(-1.8, 0.71), (-1.5, 0.80), (-0.8, 0.905), (0, 0.94), (1.2, 0.95), (1.8, 0.93)],
        "wide": [(-1.8, 0.74), (-1.3, 0.80), (0, 0.825), (1.2, 0.82), (1.8, 0.77)],
        "square": 3.4, "radius": (0.13, 0.11), "lift": (0.2, 0.3),
    },
    heights=(0.78, 1.445), front=HATCH_FRONT, rear=HATCH_REAR, half=[(0.78, 0.785), (0.92, 0.765), (1.32, 0.66), (1.46, 0.61)],
    wheels=(-1.137, 1.221), radius=0.28, track=0.715, tyre=0.165, rim="steel", bow=(0.09, 0.07),
    panes=lean(HATCH_FRONT, HATCH_REAR, 0.925, 1.345, (0.24, 0.19), ((0.33, 0.42),), (0.20, 0.16), 0.02),
    doors=([(-0.72, 0.30), (0.375, 0.30), (0.375, 0.86), (-0.72, 0.86)],),
    screens=((0.925, 1.355, 0.10), (0.955, 1.340, 0.12)),
    lamps=[(box(0.40, 0.565, 0.74, 0.695, 0.015), "lamp", 0.006, 0.012), (box(0.72, 0.57, 0.92, 0.690, 0.01), "orange", 0.009, 0.0)],
    tails=[(box(0.56, 0.60, 0.95, 0.84), "red", 0.006, 0.012), (box(0.58, 0.72, 0.95, 0.78, 0.008), "orange", 0.009, 0), (box(0.58, 0.61, 0.68, 0.66, 0.008), "lamp", 0.009, 0)],
    bumpers=(((-2.2, -1.42), (0.31, 0.50)), ((1.52, 2.2), (0.34, 0.53))),
    grille=rounded([(-0.37, 0.575), (0.37, 0.575), (0.38, 0.685), (-0.38, 0.685)], 0.02, 4), bars=5,
    lids=(([(-1.62, -0.62), (-0.84, -0.66), (-0.84, 0.66), (-1.62, 0.62)], "z", (0.6, 1.4)), ([(-0.52, 0.57), (0.52, 0.57), (0.60, 0.95), (-0.60, 0.95)], "x", (1.5, 2.2))),
    strip=((-0.70, 0.35, 0.47, 0.51), (0.40, 0.86, 0.47, 0.51)),
    handles=((0.22, 0.77),), plates=("OU 715 CF", 0.405, 0.665), mirrors=(-0.56, 0.87, 0.955), bumper_out=0.045,
)


def hatchback(v):
    build(v, HATCHBACK)


WAGON_FRONT = [(0.84, -1.12), (0.96, -0.95), (1.36, -0.33), (1.49, -0.05)]
WAGON_REAR = [(0.84, 2.30), (0.96, 2.27), (1.36, 1.98), (1.49, 1.86)]
STATION_WAGON = Car(
    ends=(-2.35, 2.35),
    hull={
        "low": [(-2.4, 0.30), (-1.9, 0.26), (0, 0.24), (1.6, 0.27), (2.4, 0.34)],
        "belt": [(-2.4, 0.68), (-1.7, 0.76), (-0.8, 0.84), (0.8, 0.86), (2.4, 0.84)],
        "top": [(-2.4, 0.80), (-1.9, 0.88), (-1.0, 0.955), (0, 0.99), (1.6, 0.99), (2.4, 0.97)],
        "wide": [(-2.4, 0.76), (-1.6, 0.83), (0, 0.85), (1.4, 0.84), (2.4, 0.79)],
        "square": 3.0, "radius": (0.15, 0.12), "lift": (0.2, 0.45),
    },
    heights=(0.84, 1.475), front=WAGON_FRONT, rear=WAGON_REAR, half=[(0.84, 0.80), (0.96, 0.785), (1.36, 0.675), (1.49, 0.62)],
    wheels=(-1.614, 1.247), radius=0.335, track=0.735, tyre=0.18, rim="steel",
    panes=lean(WAGON_FRONT, WAGON_REAR, 0.975, 1.385, (0.24, 0.19), ((0.17, 0.25), (1.00, 1.08)), (0.20, 0.17), 0.02),
    doors=([(-0.92, 0.36), (0.21, 0.36), (0.21, 0.90), (-0.92, 0.90)], [(0.21, 0.36), (0.88, 0.36), (1.04, 0.66), (1.04, 0.90), (0.21, 0.90)]),
    screens=((0.985, 1.390, 0.10), (1.005, 1.375, 0.13)),
    lamps=[(rounded([(0.44, 0.645), (0.80, 0.63), (0.80, 0.775), (0.47, 0.800)], 0.03, 4), "lamp", 0.006, 0.014), (box(0.80, 0.635, 0.97, 0.765, 0.01), "orange", 0.007, 0)],
    tails=[(box(0.60, 0.56, 0.96, 0.86, 0.02), "red", 0.006, 0.012), (box(0.62, 0.70, 0.96, 0.78, 0.008), "orange", 0.009, 0), (box(0.62, 0.57, 0.74, 0.63, 0.008), "lamp", 0.009, 0)],
    bumpers=(((-2.8, -1.98), (0.42, 0.55)), ((1.98, 2.8), (0.40, 0.54))), bumper="metal", bumper_out=0.065,
    grille=rounded([(-0.40, 0.640), (0.40, 0.640), (0.43, 0.790), (-0.43, 0.790)], 0.03, 4), bars=6,
    lids=(([(-2.12, -0.64), (-1.00, -0.68), (-1.00, 0.68), (-2.12, 0.64)], "z", (0.6, 1.4)), ([(-0.56, 0.58), (0.56, 0.58), (0.60, 0.98), (-0.60, 0.98)], "x", (1.9, 2.8))),
    handles=((0.06, 0.80), (0.90, 0.80)), plates=("CE 339 AB", 0.485, 0.64), mirrors=(-0.68, 0.89, 1.015),
)


def station_wagon(v):
    build(v, STATION_WAGON)
    rack(v, (0.15, 1.72, 0.55, 1.644), [(0.42, 1.465), (1.44, 1.465)], bars=9, high=0.12, thick=0.011)


SUV_FRONT = [(1.02, -1.18), (1.14, -1.02), (1.60, -0.45), (1.76, -0.12)]
SUV_REAR = [(1.02, 2.30), (1.14, 2.27), (1.60, 2.02), (1.76, 1.88)]
SUV = Car(
    ends=(-2.33, 2.33),
    hull={
        "low": [(-2.4, 0.42), (-1.9, 0.36), (0, 0.34), (1.6, 0.36), (2.4, 0.42)],
        "belt": [(-2.4, 0.90), (-1.8, 0.97), (-0.8, 1.02), (0.8, 1.04), (2.4, 1.02)],
        "top": [(-2.4, 1.055), (-2.0, 1.10), (-1.2, 1.14), (0, 1.15), (1.6, 1.15), (2.4, 1.13)],
        "wide": [(-2.4, 0.83), (-1.6, 0.91), (0, 0.925), (1.4, 0.92), (2.4, 0.86)],
        "square": 3.4, "radius": (0.13, 0.18), "lift": (0.12, 0.4), "edge": 0.08,
    },
    heights=(1.02, 1.745), front=SUV_FRONT, rear=SUV_REAR, half=[(1.02, 0.875), (1.14, 0.855), (1.60, 0.735), (1.76, 0.67)],
    tower={"corner": (0.16, 0.20), "edge": 0.10}, bow=(0.11, 0.12), lean=0.10,
    wheels=(-1.491, 1.271), radius=0.38, track=0.785, tyre=0.235, rim="cap", arch=0.06,
    panes=lean(SUV_FRONT, SUV_REAR, 1.165, 1.615, (0.25, 0.20), ((0.15, 0.23), (0.98, 1.06)), (0.27, 0.23), 0.02),
    doors=([(-0.88, 0.47), (0.19, 0.47), (0.19, 1.08), (-0.88, 1.08)], [(0.19, 0.47), (0.78, 0.47), (1.02, 0.80), (1.02, 1.08), (0.19, 1.08)]),
    screens=((1.170, 1.625, 0.11), (1.200, 1.590, 0.14)),
    lamps=[(rounded([(0.47, 0.775), (0.93, 0.80), (0.96, 0.975), (0.49, 0.985)], 0.04, 4), "lamp", 0.006, 0.012), (box(0.82, 0.805, 0.99, 0.970, 0.01), "orange", 0.009, 0), (box(0.60, 0.50, 0.74, 0.57, 0.03), "lamp", 0.004, 0.02)],
    tails=[(box(0.60, 0.80, 0.98, 1.05, 0.04), "red", 0.008, 0.012), (box(0.62, 0.90, 0.98, 0.96, 0.01), "orange", 0.011, 0), (box(0.62, 0.81, 0.76, 0.87, 0.01), "lamp", 0.011, 0)],
    bumpers=(((-2.8, -1.99), (0.43, 0.66)), ((1.80, 2.8), (0.46, 0.68))), bumper="paint", bumper_out=0.035,
    grille=rounded([(-0.38, 0.720), (0.38, 0.720), (0.43, 1.000), (-0.43, 1.000)], 0.05, 4), bars=4, chrome=True,
    lids=(([(-2.02, -0.70), (-1.08, -0.75), (-1.08, 0.75), (-2.02, 0.70)], "z", (0.8, 1.6)), ([(-0.58, 0.72), (0.58, 0.72), (0.64, 1.14), (-0.64, 1.14)], "x", (1.9, 2.8))),
    strip=((-0.90, 0.78, 0.47, 0.53),), handles=((0.04, 0.95), (0.84, 0.955)), plates=("CE 906 LK", 0.565, 0.83), mirrors=(-0.74, 0.975, 1.215),
)


def suv(v):
    body, _ = build(v, SUV)
    # Dark plastic along the foot, between the wheels, and rails on the roof.
    bumper(v, body, (-1.04, 0.82), (0.38, 0.45), 0.018)
    out = side_at(body)
    for x in SUV.wheels:
        for side in (1, -1):
            lip(v, (x, 0, SUV.radius), SUV.radius + SUV.arch + 0.022, side, out, "charcoal", 0.05, 3.09, 0.026)
    with v.kit.on("body"):
        for side in (1, -1):
            line = [(-0.02, side * 0.60, 1.715), (0.10, side * 0.61, 1.775), (0.80, side * 0.62, 1.788), (1.55, side * 0.61, 1.775), (1.68, side * 0.60, 1.715)]
            if v.is_fine:
                v.kit.pipe(line, 0.017, "charcoal", 1.2, sides=10, steps=5)
            elif v.detail:
                v.kit.tube(line, 0.018, "charcoal", 1.2, sides=3)
