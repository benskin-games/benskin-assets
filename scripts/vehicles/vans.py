"""The minibus, the big bus and the pickup."""

from vehicles.body import Car, arches, build, bumper, flipped, mouth, nose_of, side_at
from vehicles.cars import box, lean
from vehicles.forms import prism, rounded, smooth, tower
from vehicles.trim import exhaust, handle, mirror, plate, rack, round_lamp, tall_mirror, wheel, wiper


def set_wheels(v, front, rear, track, radius, tyre, kind="steel", double=0.0, rear_track=None):
    for end, x, out, gap in (("front", front, track, 0.0), ("rear", rear, rear_track or track, double)):
        for name, side in (("left", -1), ("right", 1)):
            wheel(v, f"wheel_{end}_{name}", (x, side * out, radius), radius, tyre, side, kind=kind, double=gap)


def screen(v, skin, half, low, high, inset, ends, round_by=0.07, seal=0.025, at=0.0):
    """A window across the end of a skin. `at` moves its middle."""
    pane = [(-half(low) + inset, low), (half(low) - inset, low), (half(high) - inset, high), (-half(high) + inset, high)]
    v.window(skin, rounded([(y + at, z) for y, z in pane], round_by, 5), "x", ends, seal=seal)


def minibus(v):
    """4.7 m long, with its engine under the driver."""
    front = [(0.30, -2.14), (0.55, -2.20), (0.85, -2.19), (1.08, -2.06), (1.62, -1.60), (1.98, -1.20)]
    rear = [(0.30, 2.20), (0.60, 2.25), (1.10, 2.24), (1.75, 2.14), (1.98, 2.04)]
    half = [(0.30, 0.80), (0.60, 0.865), (1.05, 0.875), (1.70, 0.775), (1.98, 0.70)]
    body = v.skin(tower((0.30, 1.96), front, rear, half, corner=(0.26, 0.14), bow=(0.16, 0.06), barrel=0.02, edge=0.12, crown=0.035,
                        up=v.pick(4, 12, 26), along=v.pick(3, 10, 26), turns=v.pick(1, 4, 6), across=v.pick(2, 4, 7)))
    f, w = smooth(front), smooth(half)
    low, high = 1.09, 1.63
    for pane in ([(f(low) + 0.36, low), (-0.92, low), (-0.92, high), (f(high) + 0.31, high)], [(-0.78, low), (0.42, low), (0.42, high), (-0.78, high)], [(0.52, low), (2.00, low), (1.95, high), (0.52, high)]):
        v.both(v.window, body, rounded(pane, 0.06, 5), (0.3, 1.4), seal=0.02)
    if v.is_fine:
        out = side_at(body)
        with v.kit.on("body"):
            # The sliding panes of the large windows.
            for x in (-0.18, 1.24):
                for side in (1, -1):
                    v.kit.tube([(x, side * (out(x, z) - 0.004), z) for z in (low + 0.01, (low + high) / 2, high - 0.01)], 0.010, "charcoal", 1.2, sides=6)
    screen(v, body, w, 1.105, 1.665, 0.10, (-3, -0.9), 0.09)
    for side in (1, -1):
        pane = [(side * 0.045, 1.13), (side * 0.72, 1.13), (side * 0.655, 1.66), (side * 0.045, 1.66)]
        v.window(body, rounded(pane, 0.05, 5), "x", (1.5, 3), seal=0.018)
        for corners in ([(side * 0.012, 0.52), (side * 0.80, 0.52), (side * 0.80, 1.05), (side * 0.70, 1.76), (side * 0.012, 1.76)],):
            v.groove(body, rounded(corners, 0.04, 4), "x", (1.7, 3))
        lamp = rounded([(0.46, 0.655), (0.80, 0.665), (0.80, 0.815), (0.48, 0.815)], 0.02, 4)
        v.lens(body, flipped(lamp, side), "x", (-2.8, -1.75))
        v.layer(body, flipped(box(0.72, 0.660, 0.90, 0.812, 0.01), side), "x", (-2.8, -1.70), 0.009, "orange")
        v.lens(body, flipped(box(0.755, 0.62, 0.92, 1.00, 0.02), side), "x", (1.95, 3), "red")
        v.layer(body, flipped(box(0.757, 0.76, 0.92, 0.86, 0.008), side), "x", (1.96, 3), 0.009, "orange")
        v.layer(body, flipped(box(0.757, 0.64, 0.92, 0.72, 0.008), side), "x", (1.96, 3), 0.009, "lamp")
    v.both(v.groove, body, rounded([(-1.72, 0.68), (-1.62, 0.40), (-0.85, 0.40), (-0.85, 1.72), (-1.28, 1.72), (-1.72, 1.10)], 0.06, 4), (0.4, 1.4))
    v.groove(body, rounded([(-0.85, 0.40), (0.47, 0.40), (0.47, 1.72), (-0.85, 1.72)], 0.05, 4), "y", (0.4, 1.4))
    # The rail of the sliding door.
    v.layer(body, box(0.50, 0.985, 2.02, 1.015, 0.008), "y", (0.4, 1.4), 0.008, "dark")
    nose = nose_of(body)
    mouth(v, body, rounded([(-0.43, 0.665), (0.43, 0.665), (0.45, 0.805), (-0.45, 0.805)], 0.02, 4), (-2.8, -2.02), 5, surface=nose)
    bumper(v, body, (-3, -1.72), (0.36, 0.60), 0.05)
    bumper(v, body, (1.70, 3), (0.36, 0.56), 0.05)
    arches(v, body, [(-1.257, 0.323), (1.226, 0.323)], 0.385, 0.60, 1.4)
    set_wheels(v, -1.257, 1.226, 0.765, 0.323, 0.19)
    out = side_at(body)
    for side in (1, -1):
        mirror(v, (-1.42, side * 0.985, 1.20), side, (0.05, 0.085, 0.115), arm=0.03)
        handle(v, (-0.98, side * out(-0.98, 0.93), 0.93), side)
    handle(v, (-0.70, out(-0.70, 0.93), 0.93), 1)
    if v.is_fine:
        with v.kit.on("body"):
            v.kit.pipe([(2.225, 0.07, 0.93), (2.275, 0.08, 0.93), (2.275, 0.20, 0.93), (2.225, 0.21, 0.93)], 0.010, "charcoal", 1.2, sides=8, steps=3)
    if v.detail:
        lift = (-0.7, 0, 0.7)
        for foot, middle, long in ((0.10, -0.34, 0.50), (-0.50, 0.24, 0.44)):
            wiper(v, (nose(foot, 1.10) - 0.012, foot, 1.10), (nose(middle, 1.22) - 0.010, middle, 1.22), lift, long)
    plate(v, (nose(0, 0.48) - 0.055, 0, 0.48), (-1, 0, 0), "LT 207 EA")
    plate(v, (nose(0, 0.70, -1) + 0.004, -0.40, 0.70), (1, 0, 0), "LT 207 EA")
    exhaust(v, (2.10, 0.45, 0.30))
    rack(v, (-0.78, 1.92, 0.62, 2.078), [(-0.50, 1.95), (0.57, 1.96), (1.62, 1.94)], bars=9, high=0.16, thick=0.013)


def bus(v):
    """10.8 m long, for the road between towns."""
    front = [(0.42, -5.24), (0.80, -5.30), (1.40, -5.29), (3.30, -5.02)]
    rear = [(0.42, 5.24), (0.90, 5.30), (1.60, 5.29), (3.30, 5.12)]
    half = [(0.42, 1.19), (0.80, 1.25), (1.60, 1.25), (3.30, 1.13)]
    body = v.skin(tower((0.42, 3.32), front, rear, half, corner=(0.26, 0.24), bow=(0.13, 0.08), barrel=0.0, edge=0.22, crown=0.05,
                        up=v.pick(3, 10, 24), along=v.pick(3, 14, 40), turns=v.pick(1, 4, 6), across=v.pick(2, 4, 8)))
    w, nose, out = smooth(half), nose_of(body), side_at(body)
    low, high = 1.78, 2.66
    for i in range(7):
        x = -3.72 + i * 1.235
        v.both(v.window, body, rounded([(x, low), (x + 1.13, low), (x + 1.13, high), (x, high)], 0.09, 5), (0.7, 1.6), seal=0.03, deep=0.018)
        if v.is_fine:
            with v.kit.on("body"):
                for side in (1, -1):
                    v.kit.tube([(x + 0.03, side * (out(x, 2.38) - 0.006), 2.38), (x + 1.10, side * (out(x, 2.38) - 0.006), 2.38)], 0.013, "charcoal", 1.2, sides=6)
    # The window of the driver on the left, and the folding door on the right.
    v.window(body, rounded([(-4.88, 1.62), (-3.88, 1.62), (-3.88, high), (-4.80, high)], 0.09, 5), "y", (-1.6, -0.7), seal=0.03, deep=0.018)
    v.groove(body, rounded([(-4.92, 0.56), (-3.86, 0.56), (-3.86, 2.78), (-4.86, 2.78)], 0.05, 4), "y", (0.7, 1.6), wide=0.02, deep=0.015)
    for x in (-4.80, -4.36):
        for z0, z1 in ((0.72, 1.55), (1.68, 2.66)):
            v.window(body, rounded([(x, z0), (x + 0.38, z0), (x + 0.38, z1), (x, z1)], 0.05, 4), "y", (0.7, 1.6), seal=0.02)
    for side in (1, -1):
        pane = [(side * 0.03, 1.60), (side * 1.08, 1.60), (side * 1.00, 2.74), (side * 0.03, 2.74)]
        v.window(body, rounded(pane, [0.03, 0.12, 0.12, 0.03], 6), "x", (-6, -4.6), seal=0.028)
        # Four round lamps, and tall ones behind.
        v.lens(body, flipped(box(0.52, 0.78, 1.14, 1.06, 0.05), side), "x", (-6, -4.85), "metal", 0.004, 0.012)
        for y in (0.69, 0.97):
            z = 0.92
            round_lamp(v, (nose(y, z) + 0.010, side * y, z), 0.105, (-1, side * 0.12, 0), ring="sheet_metal")
        v.lens(body, flipped(box(0.84, 0.82, 1.12, 1.18, 0.03), side), "x", (4.9, 6), "red")
        v.layer(body, flipped(box(0.842, 0.95, 1.12, 1.06, 0.008), side), "x", (4.9, 6), 0.009, "orange")
        v.layer(body, flipped(box(0.842, 0.835, 1.12, 0.92, 0.008), side), "x", (4.9, 6), 0.009, "lamp")
    screen(v, body, w, 1.72, 2.72, 0.20, (4.6, 6), 0.12)
    mouth(v, body, box(-0.46, 0.80, 0.46, 1.04, 0.04), (-6, -5.1), 5, surface=nose, badge=0.055, thick=0.011)
    v.layer(body, box(-0.62, 0.84, 0.62, 1.16, 0.03), "x", (4.9, 6), 0.004, "dark")
    if v.is_fine:
        with v.kit.on("body"):
            for i in range(7):
                z = 0.865 + i * 0.044
                v.kit.tube([(nose(y, z, -1) + 0.008, y, z) for y in (-0.60, -0.3, 0, 0.3, 0.60)], 0.013, "charcoal", 1.5, sides=6)
    # The lids of the luggage under the seats.
    for x0, x1 in ((-2.10, -1.05), (-0.98, 0.07), (0.14, 1.19), (3.30, 4.30)):
        v.both(v.groove, body, rounded([(x0, 0.58), (x1, 0.58), (x1, 1.12), (x0, 1.12)], 0.04, 4), (0.7, 1.6))
        for side in (1, -1):
            handle(v, ((x0 + x1) / 2, side * out(0, 0.66), 0.66), side, 0.13, "sheet_metal", 0.9)
    bumper(v, body, (-6, -4.75), (0.46, 0.70), 0.07, "metal", 0.03)
    bumper(v, body, (4.72, 6), (0.46, 0.70), 0.07, "metal", 0.03)
    arches(v, body, [(-3.04, 0.595), (2.283, 0.595)], 0.68, 0.58, 1.6)
    set_wheels(v, -3.04, 2.283, 1.09, 0.595, 0.27, "truck", double=0.05)
    for side in (1, -1):
        tall_mirror(v, (-5.42, side * 1.42, 2.20), (-5.02, side * 1.10, 2.25), side, (0.045, 0.11, 0.21))
    if v.detail:
        for foot, middle in ((0.95, 0.52), (-0.10, -0.52)):
            wiper(v, (nose(foot, 1.56) - 0.012, foot, 1.56), (nose(middle, 1.90) - 0.012, middle, 1.90), (-1, 0, 0.12), 0.70)
    plate(v, (nose(0, 0.58) - 0.076, 0, 0.58), (-1, 0, 0), "CE 118 TR", (0.52, 0.13))
    plate(v, (nose(0, 0.58, -1) + 0.076, 0, 0.58), (1, 0, 0), "CE 118 TR", (0.52, 0.13))
    exhaust(v, (5.0, 0.80, 0.42), (1, 0, -0.1), 0.045, 0.26)
    rack(v, (1.30, 4.70, 0.88, 3.46), [(1.60, 3.33), (3.0, 3.33), (4.40, 3.33)], bars=10, colour="sheet_metal", shade=0.9, high=0.22, thick=0.020)
    # The ladder to the roof.
    if v.is_fine:
        with v.kit.on("body"):
            for y in (-0.92, -0.62):
                v.kit.pipe([(5.40, y, 1.30), (5.40, y, 3.20), (5.20, y, 3.52), (4.70, y, 3.52)], 0.018, "sheet_metal", 0.85, sides=8)
            for i in range(7):
                z = 1.40 + i * 0.28
                v.kit.tube([(5.40, -0.92, z), (5.40, -0.62, z)], 0.014, "sheet_metal", 0.85, sides=6)
            for y in (-0.92, -0.62):
                for z in (1.45, 2.95):
                    v.kit.tube([(5.40, y, z), (nose(y, z, -1) - 0.02, y, z)], 0.014, "sheet_metal", 0.85, sides=6)


PICKUP_FRONT = [(1.02, -1.10), (1.14, -0.96), (1.60, -0.46), (1.74, -0.22)]
PICKUP_REAR = [(1.02, 0.56), (1.14, 0.55), (1.60, 0.47), (1.74, 0.42)]
PICKUP = Car(
    ends=(-2.38, 2.40),
    hull={
        "low": [(-2.4, 0.52), (-1.9, 0.48), (0, 0.46), (1.6, 0.48), (2.4, 0.52)],
        "belt": [(-2.4, 0.92), (-1.8, 1.00), (-0.8, 1.04), (0.6, 1.07), (2.4, 1.07)],
        "top": [(-2.4, 1.02), (-2.0, 1.07), (-1.0, 1.125), (0.5, 1.13), (2.4, 1.13)],
        "wide": [(-2.4, 0.80), (-1.6, 0.855), (0, 0.865), (2.4, 0.85)],
        "square": 5.0, "radius": (0.09, 0.05), "lift": (0.2, 0.3), "edge": 0.06,
    },
    heights=(1.02, 1.735), front=PICKUP_FRONT, rear=PICKUP_REAR, half=[(1.02, 0.83), (1.14, 0.815), (1.60, 0.70), (1.74, 0.65)],
    tower={"corner": (0.11, 0.09), "bow": (0.10, 0.03), "edge": 0.085}, bow=(0.06, 0.02), lean=0.03,
    wheels=(-1.513, 1.336), radius=0.408, track=0.78, tyre=0.235, rim="steel", arch=0.075, room=0.045,
    panes=lean(PICKUP_FRONT, PICKUP_REAR, 1.155, 1.60, (0.24, 0.19), (), (0.15, 0.13)),
    doors=([(-0.80, 0.57), (0.46, 0.57), (0.46, 1.09), (-0.80, 1.09)],),
    screens=((1.165, 1.625, 0.10), (1.19, 1.585, 0.12)),
    lamps=[(box(0.46, 0.79, 0.72, 0.955, 0.02), "lamp", 0.006, 0.016), (box(0.735, 0.785, 0.92, 0.960, 0.01), "orange", 0.007, 0.006)],
    tails=[(box(0.70, 0.68, 0.95, 0.99, 0.015), "red", 0.008, 0.012), (box(0.71, 0.83, 0.95, 0.91, 0.006), "orange", 0.011, 0), (box(0.71, 0.69, 0.95, 0.75, 0.006), "lamp", 0.011, 0)],
    bumpers=(((-3, -2.06), (0.52, 0.70)), ((2.12, 3), (0.52, 0.64))), bumper="dark", bumper_out=0.075,
    grille=box(-0.42, 0.79, 0.42, 0.955, 0.02), bars=5,
    lids=(([(-2.12, -0.68), (-1.04, -0.70), (-1.04, 0.70), (-2.12, 0.68)], "z", (0.9, 1.6)), ([(-0.66, 0.67), (0.66, 0.67), (0.66, 1.2), (-0.66, 1.2)], "x", (2.2, 3))),
    handles=((0.32, 0.985),), plates=("OU 260 BD", 0.61, 0.77), mirrors=(-0.70, 0.955, 1.225),
)


def pickup(v):
    """5 m long, with an open bed."""
    body, _ = build(v, PICKUP)
    bed = rounded([(0.70, -0.75), (2.34, -0.75), (2.34, 0.75), (0.70, 0.75)], 0.03, v.pick(1, 2, 3))
    if v.detail:
        v.cut(body, prism(bed if v.is_fine else [(0.70, -0.75), (2.34, -0.75), (2.34, 0.75), (0.70, 0.75)], "z", 0.805, 1.6), "inner")
    if v.is_fine:
        # The gap between the cabin and the bed, and the ribs of the floor.
        for side in (1, -1):
            v.cut(body, prism([(0.60, 0.40), (0.615, 0.40), (0.615, 1.4), (0.60, 1.4)], "y", *sorted((side * 0.80, side * 1.2))))
    with v.kit.on("body"):
        if v.is_fine:
            for i in range(9):
                v.kit.box((1.52, -0.60 + i * 0.15, 0.812), (1.60, 0.05, 0.016), "paint", 0.8, cut=0.004)
            for side in (1, -1):
                # The box over each wheel: its top, and the side that you see from the bed.
                v.kit.box((1.336, side * 0.680, 0.895), (0.86, 0.17, 0.10), "paint", 0.78, cut=0.03)
                v.kit.box((1.336, side * 0.606, 0.860), (0.80, 0.018, 0.12), "paint", 0.76)
                v.kit.pipe([(0.68, side * 0.80, 1.125), (0.72, side * 0.80, 1.142), (2.30, side * 0.80, 1.142), (2.35, side * 0.80, 1.125)], 0.020, "charcoal", 1.2, sides=8)
        ladder(v)
        guard_bar(v)


def ladder(v):
    """The steel frame over the bed, and behind the cabin."""
    thick, look, sides = 0.020, ("sheet_metal", 0.75), 10 if v.is_fine else 3
    kit = v.kit
    if not v.detail:
        return
    for side in (1, -1):
        for x in (0.74, 1.52, 2.30) if v.is_fine else (0.74, 2.30):
            kit.tube([(x, side * 0.80, 1.08), (x, side * 0.80, 1.62 if x > 1 else 1.90)], thick, *look, sides=sides)
        for z in (1.36, 1.62):
            kit.tube([(0.74, side * 0.80, z), (2.30, side * 0.80, z)], thick, *look, sides=sides)
        if v.is_fine:
            kit.lathe((2.30, side * 0.80, 1.615), (0, 0, 1), [(0, thick), (0.016, thick * 0.9), (0.024, thick * 0.4)], *look, sides=10)
    for z in (1.62, 1.90) if v.is_fine else (1.90,):
        kit.tube([(0.74, -0.80, z), (0.74, 0.80, z)], thick, *look, sides=sides)
    if v.is_fine:
        for side in (1, -1):
            kit.lathe((0.74, side * 0.80, 1.885), (0, 0, 1), [(0, thick), (0.02, thick * 1.05), (0.034, thick * 0.5)], *look, sides=10)


def guard_bar(v):
    """The steel tubes in front of the grille."""
    if not v.detail:
        return
    kit, sides, look = v.kit, 10 if v.is_fine else 3, ("charcoal", 1.35)
    draw = kit.pipe if v.is_fine else kit.tube
    draw([(-2.42, -0.46, 0.60), (-2.52, -0.46, 0.78), (-2.52, -0.42, 0.93), (-2.52, 0.42, 0.93), (-2.52, 0.46, 0.78), (-2.42, 0.46, 0.60)], 0.024, *look, sides=sides)
    if v.is_fine:
        kit.tube([(-2.52, -0.45, 0.78), (-2.52, 0.45, 0.78)], 0.018, *look, sides=8)
        for y in (-0.16, 0.16):
            kit.tube([(-2.47, y, 0.62), (-2.52, y, 0.93)], 0.016, *look, sides=8)

