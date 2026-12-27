"""The yellow tricycle for passengers: a round front with a windscreen, a black canvas roof, and open sides."""

from bike.kit import SIDE
from mathutils import Matrix, Vector

from vehicles.body import arches, flipped
from vehicles.cars import box
from vehicles.forms import grown, moved, prism, rounded, smooth, tower
from vehicles.model import solve
from vehicles.trim import exhaust, fender, plate, round_lamp, wheel, wiper

FRONT, REAR, TRACK, WHEEL, WIDE = -1.02, 0.93, 0.53, 0.205, 0.115
# The floor under the feet, the top of the body, and the lowest and the highest point of the roof.
FLOOR, BELT, EAVES, ROOF = 0.36, 1.05, 1.53, 1.72
# The canvas hangs over the body down to here.
HEM = 0.79
CANVAS, PAINT = ("charcoal", 1.05), ("paint", 1.0)
# What the bodywork leaves open at its sides, seen from the right: the door of the driver, the panel
# beside the engine, the door of the passengers and the low wall behind it.
OPEN = [(-0.60, 2.0), (-0.60, 1.02), (-0.57, 0.41), (-0.24, 0.41), (-0.19, 0.72), (0.0, 0.72), (0.05, 0.41), (0.46, 0.41), (0.54, 0.76), (0.80, 0.82), (1.17, 0.86), (1.17, 2.0)]
# The room inside, seen from the side. The bench stands on the step behind.
ROOM = [(-0.665, FLOOR), (0.58, FLOOR), (0.58, 0.60), (1.20, 0.60), (1.20, 2.0), (-0.70, 2.0)]
# The canvas is open below this line, up to its rear wall.
UNDER = [(-2.0, 0.5), (0.80, 0.5), (0.80, 0.90), (0.84, 1.30), (0.78, EAVES), (-2.0, EAVES)]


def narrow(x, y, z):
    """The front is narrower than the bench."""
    return x, y * smooth([(-1.0, 0.70), (-0.60, 0.80), (0.05, 1.0), (1.4, 1.0)])(x), z


def tub(v):
    """The yellow bodywork, from the round front to the wall behind the bench."""
    front = [(0.27, -0.84), (0.50, -0.90), (0.80, -0.87), (BELT, -0.77)]
    rear = [(0.27, 1.20), (0.60, 1.28), (BELT, 1.25)]
    half = [(0.27, 0.55), (0.60, 0.635), (BELT, 0.625)]
    skin = v.skin(tower((0.27, BELT), front, rear, half, corner=(0.22, 0.14), bow=(0.10, 0.03), barrel=0.0, edge=0.05, crown=0.0,
                        up=v.pick(2, 9, 22), along=v.pick(3, 12, 30), turns=v.pick(1, 4, 7), across=v.pick(2, 4, 7), warp=narrow))
    room = solve(moved(skin.whole, -0.028), prism(rounded(ROOM, 0.04 if v.detail else 0, v.pick(1, 2, 4)), "y", -2, 2), "INTERSECT")
    # It reaches through the lid of the body.
    v.cut(skin, room, "inner")
    v.cut(skin, prism([(-0.70, BELT - 0.09), (1.20, BELT - 0.09), (1.20, 2.0), (-0.70, 2.0)], "y", -0.42, 0.42), "inner")
    v.cut(skin, prism(rounded(OPEN, [0, 0.05, 0.08, 0.08, 0.05, 0.05, 0.10, 0.10, 0.08, 0, 0, 0] if v.detail else 0, v.pick(1, 3, 6)), "y", -2, 2), "inner")
    # The room of the wheels.
    v.cut(skin, prism(rounded([(-2.0, -1.0), (-0.735, -1.0), (-0.735, 0.38), (-0.80, 0.52), (-2.0, 0.52)], 0.06, v.pick(1, 2, 4)), "y", -0.125, 0.125))
    arches(v, skin, [(REAR, WHEEL)], 0.262, 0.42, 1.2)
    for side in (1, -1):
        v.lens(skin, flipped(box(0.44, 0.60, 0.57, 0.70, 0.02), side), "x", (1.0, 3), "red")
        v.layer(skin, flipped(box(0.44, 0.71, 0.57, 0.77, 0.01), side), "x", (1.0, 3), 0.006, "orange")
        v.layer(skin, box(-0.76, 0.76, -0.63, 0.83, 0.015), "y", tuple(sorted((side * 0.2, side * 2))), 0.010, "orange")
    v.groove(skin, box(-0.36, 0.52, 0.36, 0.86, 0.03), "x", (1.1, 3))
    return skin


def canopy(v):
    """The canvas over everybody. It hangs down behind the bench."""
    front = [(HEM, -0.60), (EAVES, -0.62), (ROOF, -0.50)]
    rear = [(HEM, 1.305), (BELT, 1.290), (1.30, 1.262), (ROOF, 1.16)]
    half = [(HEM, 0.662), (BELT, 0.655), (1.30, 0.640), (ROOF, 0.60)]
    skin = v.skin(tower((HEM, ROOF), front, rear, half, corner=(0.12, 0.16), bow=(0.03, 0.03), barrel=0.0, edge=0.11, crown=0.03,
                        up=v.pick(2, 8, 18), along=v.pick(2, 10, 26), turns=v.pick(1, 3, 6), across=v.pick(2, 4, 6), warp=narrow), "roof", "cloth")
    inside = solve(moved(skin.whole, -0.022), prism([(-2, 0.5), (2, 0.5), (2, 2), (-2, 2)], "y", -2, 2), "INTERSECT")
    v.cut(skin, inside, "dark")
    v.cut(skin, prism(rounded(UNDER, [0, 0, 0.02, 0.10, 0.06, 0] if v.detail else 0, v.pick(1, 3, 6)), "y", -2, 2), "dark")
    # Nothing closes it below.
    v.cut(skin, prism(rounded([(-2, -0.62), (1.26, -0.62), (1.26, 0.62), (-2, 0.62)], [0, 0.20, 0.20, 0], v.pick(1, 3, 6)), "z", 0.5, HEM + 0.10), "dark")
    # A small window of plastic behind.
    v.window(skin, box(-0.27, 1.18, 0.27, 1.40, 0.05), "x", (1.21, 3), seal=0.018, deep=0.006)
    return skin


def windscreen(v):
    """The frame, its glass, and the posts that carry the canvas."""
    kit = v.kit
    low, high = (-0.735, 0.375, 1.02), (-0.582, 0.430, 1.535)
    with kit.on("body"):
        glass = [Vector((x + 0.006, side * y, z)) for (x, y, z), side in ((low, -1), (low, 1), (high, 1), (high, -1))]
        kit.loft([glass, [p + Vector((0.008, 0, 0.002)) for p in glass]], "sky_day", 0.62)
        for side in (1, -1):
            kit.tube([(low[0], side * low[1], low[2] - 0.05), (high[0], side * high[1], high[2])], 0.022, *PAINT, sides=v.pick(4, 6, 10))
        for x, y, z in (low, high):
            kit.tube([(x, -y, z), (x - 0.02, 0, z), (x, y, z)], 0.020, *PAINT, sides=v.pick(4, 6, 10))
        for side in (1, -1):
            for x, foot in ((-0.10, 0.69),) if not v.detail else ((-0.10, 0.69), (0.83, 0.79)):
                y = narrow(x, 0.600, 0)[1]
                kit.tube([(x, side * y, foot), (x, side * (y - 0.015), EAVES + 0.04)], 0.016, "charcoal", 1.3, sides=v.pick(3, 5, 8))
        if v.is_fine:
            for x in (-0.10, 0.40):
                y = narrow(x, 0.585, 0)[1]
                kit.pipe([(x, -y, EAVES + 0.03), (x, -y * 0.8, ROOF - 0.055), (x, 0, ROOF - 0.03), (x, y * 0.8, ROOF - 0.055), (x, y, EAVES + 0.03)], 0.011, "charcoal", 1.2, sides=8, steps=4)
    if v.detail:
        wiper(v, (-0.742, 0.05, 1.06), (-0.680, -0.14, 1.24), (-1, 0, 0.3), 0.36)


def seats(v):
    """The bench of the passengers, the seat of the driver on its box, and the wall between them."""
    kit, dark = v.kit, ("charcoal", 1.25)
    with kit.on("body"):
        kit.box((0.86, 0, 0.655), (0.52, 1.12, 0.12), *dark, cut=0.035)
        back = Matrix.Rotation(-0.16, 3, "Y")
        kit.box((1.145, 0, 0.93), (0.09, 1.10, 0.44), *dark, turn=back, cut=0.03)
        kit.box((-0.30, 0, 0.655), (0.30, 0.66, 0.10), *dark, cut=0.03)
        kit.box((-0.28, 0, 0.480), (0.24, 0.56, 0.25), "paint", 0.80, cut=0.01)
        kit.box((-0.085, 0, 0.60), (0.03, 1.13, 0.49), "paint", 0.85)
        if v.detail:
            kit.box((-0.135, 0, 0.93), (0.06, 0.46, 0.26), *dark, turn=Matrix.Rotation(-0.10, 3, "Y"), cut=0.02)
            kit.tube([(-0.09, -0.56, 0.98), (-0.09, 0.56, 0.98)], 0.014, "sheet_metal", 0.9, sides=8)
        if v.is_fine:
            # The seams of the bench.
            for y in (-0.37, 0, 0.37):
                kit.box((0.86, y, 0.716), (0.48, 0.010, 0.006), "charcoal", 0.8)
                kit.box((1.095, y, 0.94), (0.006, 0.010, 0.38), "charcoal", 0.8, turn=back)


def steering(v):
    """The column and the bar, as on a scooter."""
    if not v.detail:
        return
    kit = v.kit
    with kit.on("body"):
        kit.tube([(-0.66, 0, FLOOR), (-0.585, 0, 0.93)], 0.032, "paint", 0.9, sides=12)
        kit.box((-0.585, 0, 0.955), (0.11, 0.20, 0.08), "charcoal", 1.5, cut=0.02)
        for side in (1, -1):
            kit.pipe([(-0.585, side * 0.06, 0.955), (-0.580, side * 0.20, 0.975), (-0.535, side * 0.31, 0.975)], 0.013, "sheet_metal", 1.1, sides=8, steps=4)
            kit.tube([(-0.568, side * 0.235, 0.976), (-0.525, side * 0.335, 0.974)], 0.019, "charcoal", 1.3, sides=10)
        if v.is_fine:
            kit.lathe((-0.575, 0, 0.992), (0.35, 0, 1), [(0, 0.045), (0.010, 0.045), (0.012, 0.038)], "wall_cream", 0.95, sides=20)


def front_end(v):
    """The wheel in front, its guard, its arm, and the two lamps beside it."""
    kit = v.kit
    wheel(v, "wheel_front", (FRONT, 0, WHEEL), WHEEL, WIDE - 0.015, 1, holes=6)
    with kit.on("wheel_front"):
        # Everybody sees both faces of this wheel.
        half, r = (WIDE - 0.015) / 2, WHEEL * 0.62
        if v.detail:
            kit.lathe((FRONT, 0, WHEEL), -SIDE, [(half * 0.70, r * 0.98), (half * 0.95, r * 1.0), (half * 0.95, r * 0.90), (half * 0.82, r * 0.82), (half * 0.86, r * 0.34), (half * 1.1, r * 0.26), (half * 1.1, 0.001)], "sheet_metal", sides=v.pick(8, 24, 36), look=lambda i, j: ("sheet_metal", {2: 0.75, 3: 0.95}.get(i, 1.05)))
    fender(v, (FRONT, 0, WHEEL), WHEEL + 0.035, 0.165, 62, 176, "paint", 1.0, 0.012, 0.035)
    with kit.on("body"):
        if v.detail:
            kit.tube([(FRONT, 0.082, WHEEL), (FRONT + 0.10, 0.094, 0.33), (-0.84, 0.085, 0.47)], 0.018, "sheet_metal", 0.8, sides=8)
            kit.small(kit.lathe, (FRONT, 0.045, WHEEL), SIDE, [(0, 0.022), (0.052, 0.022), (0.056, 0.014)], "sheet_metal", 0.7, sides=10)
        for side in (1, -1):
            # The lamp stands on a short arm from the round front.
            kit.tube([(-0.84, side * 0.20, 0.545), (-1.02, side * 0.195, 0.545)], [0.058, 0.074], "charcoal", 1.4, sides=v.pick(5, 10, 20))
    for side in (1, -1):
        round_lamp(v, (-1.025, side * 0.195, 0.545), 0.072)


def mirrors(v):
    if not v.detail:
        return
    kit = v.kit
    with kit.on("body"):
        for side in (1, -1):
            head = Vector((-0.80, side * 0.60, 1.12))
            kit.pipe([(-0.715, side * 0.385, 1.10), (-0.76, side * 0.48, 1.13), head - SIDE * side * 0.02], 0.008, "charcoal", 1.3, sides=6, steps=3)
            kit.lathe(head, (-1, 0, 0), [(-0.012, 0.056), (0.004, 0.058), (0.020, 0.035)], "charcoal", 1.4, sides=20)
            kit.small(kit.lathe, head + Vector((0.013, 0, 0)), (1, 0, 0), [(-0.002, 0.050), (0.002, 0.050)], "sky_day", 0.95, sides=20)


def under(v):
    """What shows below the bodywork."""
    kit = v.kit
    with kit.on("body"):
        if v.detail:
            kit.tube([(REAR, -TRACK + 0.04, WHEEL), (REAR, TRACK - 0.04, WHEEL)], 0.030, "charcoal", 1.2, sides=10)
            kit.box((0.98, 0, 0.250), (0.36, 0.42, 0.10), "charcoal", 1.3, cut=0.03)
            kit.box((1.270, 0, 0.330), (0.05, 1.05, 0.07), "charcoal", 1.3, cut=0.015)
        if v.is_fine:
            for side in (1, -1):
                kit.box((-0.07, side * 0.585, 0.300), (0.95, 0.045, 0.030), "charcoal", 1.2, cut=0.008)


def keke(v):
    """2.7 m long. Three people sit behind the driver, and often a fourth."""
    tub(v)
    canopy(v)
    windscreen(v)
    seats(v)
    steering(v)
    front_end(v)
    mirrors(v)
    under(v)
    for name, side in (("left", -1), ("right", 1)):
        wheel(v, f"wheel_rear_{name}", (REAR, side * TRACK, WHEEL), WHEEL, WIDE, side, holes=6)
    plate(v, (1.292, 0, 0.445), (1, 0, 0), "GF 2286-T", (0.34, 0.085))
    exhaust(v, (1.16, 0.28, 0.24), radius=0.018, long=0.14)
