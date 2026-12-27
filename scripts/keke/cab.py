"""The bodywork of the tricycle: a round front, a black canvas roof on posts, open doors, and the seats."""


from bike.kit import SHEET, SIDE, SKIN
from bike.places import both
from mathutils import Matrix, Vector
from vehicles.body import arches
from vehicles.cars import box
from vehicles.forms import moved, prism, rounded, smooth, tower
from vehicles.model import KINDS, Vehicle, read, solve
from vehicles.trim import plate, wiper

from keke.places import APART, BELT, BENCH, DRIVER, EAVES, FLOOR, INDICATOR_FRONT, INDICATOR_REAR, LAMP_AT, MIRROR, REAR_AXLE, ROOF, SEAT, STOOL, WHEEL, as_a_bike

YELLOW, BLACK, CUSHION = ("ripe_plantain", 1.0), ("charcoal", 1.3), ("charcoal", 1.25)
# The canvas hangs over the body down to here.
HEM = 0.79
# How each kind of skin of a vehicle looks here.
LOOKS = {
    "paint": YELLOW,
    "inner": ("ripe_plantain", 0.72),
    "dark": ("charcoal", 0.7),
    "cloth": ("charcoal", 1.15),
    "glass": ("sky_day", 0.75),
    "rubber": ("charcoal", 1.0),
    "orange": ("street_lamp", 1.0),
    "red": ("bike_red", 1.15),
}
# What the bodywork leaves open at its sides, seen from the right: the door of the driver, the panel behind
# him, the door of the clients and the low wall behind it.
OPEN = [(-0.30, 2.0), (-0.30, 1.02), (-0.27, 0.41), (0.12, 0.41), (0.18, 0.70), (0.45, 0.70), (0.50, 0.41), (0.90, 0.41), (0.98, 0.76), (1.24, 0.82), (1.85, 0.87), (1.85, 2.0)]
CORNERS = [0, 0.05, 0.08, 0.08, 0.05, 0.05, 0.10, 0.10, 0.08, 0, 0, 0]
# The room inside, seen from the side. The front wheel turns below the shelf, and the bench stands on the step.
ROOM = [(-0.425, FLOOR), (1.02, FLOOR), (1.02, 0.60), (1.64, 0.60), (1.64, 2.0), (-0.90, 2.0), (-0.90, 0.60), (-0.425, 0.60)]
# The canvas is open below this line, up to its rear wall.
UNDER = [(-2.0, 0.5), (1.241, 0.5), (1.241, 0.90), (1.281, 1.30), (1.221, EAVES), (-2.0, EAVES)]


def cab(kit):
    v = Vehicle(1 if kit.light else 2)
    v.kit = kit
    with as_a_bike(kit):
        tub(v)
        canopy(v)
        windscreen(v)
        wiper(v, (-0.522, 0.13, 1.045), (-0.516, -0.10, 1.082), (-1, 0, 0.3), 0.34)
    number(v)
    inside(kit)
    seats(kit)
    lamps(kit)
    mirrors(kit)
    below(kit)
    panels(kit)


def narrow(x, y, z):
    """The front is narrower than the bench."""
    return x, y * smooth([(-0.75, 0.72), (-0.34, 0.82), (0.30, 1.0), (2.0, 1.0)])(x), z


def hang(kit, part, skin):
    """Puts a skin with all that was cut out of it into the bike, with the light of the whole round shape."""
    with kit.on(part):
        for mesh, shell, is_sheet in [(skin.mesh, skin.whole, False), *((*layer[:2], True) for layer in skin.layers)]:
            corners, lights, kinds = read(mesh, shell)
            known = {}
            for spots, light, kind in zip(corners, lights, kinds):
                keys = [tuple(round(c, 5) for c in spot) for spot in spots]
                if len(set(keys)) < 3:
                    continue
                verts = [known.get(key) or known.setdefault(key, kit.mesh.verts.new(spot)) for key, spot in zip(keys, spots)]
                try:
                    face = kit.mesh.faces.new(verts)
                except ValueError:
                    continue  # The same triangle twice.
                kit.paint(face, *LOOKS[KINDS[kind]])
                face[kit.skin] = SHEET if is_sheet else SKIN
                for loop, way in zip(face.loops, light):
                    loop[kit.light_of] = way


def tub(v):
    """The yellow bodywork, from the round front to the wall behind the bench."""
    front = [(0.27, -0.60), (0.50, -0.66), (0.80, -0.63), (BELT, -0.53)]
    rear = [(0.27, 1.641), (0.60, 1.721), (BELT, 1.691)]
    half = [(0.27, 0.55), (0.60, 0.635), (BELT, 0.625)]
    skin = v.skin(tower((0.27, BELT), front, rear, half, corner=(0.22, 0.14), bow=(0.10, 0.03), barrel=0.0, edge=0.05, crown=0.0,
                        up=v.pick(2, 5, 16), along=v.pick(3, 5, 20), turns=v.pick(1, 2, 6), across=v.pick(2, 2, 6), warp=narrow))
    room = solve(moved(skin.whole, -0.028), prism(rounded(ROOM, [0.04] * 5 + [0, 0, 0.04], v.pick(1, 1, 4)), "y", -2, 2), "INTERSECT")
    v.cut(skin, room, "inner")
    # It reaches through the lid of the body.
    v.cut(skin, prism([(-0.46, BELT - 0.09), (1.64, BELT - 0.09), (1.64, 2.0), (-0.46, 2.0)], "y", -0.42, 0.42), "inner")
    v.cut(skin, prism(rounded(OPEN, CORNERS, v.pick(1, 2, 6)), "y", -2, 2), "inner")
    # The front wheel turns in here.
    v.cut(skin, prism(rounded([(-2.0, -1.0), (-0.455, -1.0), (-0.455, 0.565), (-2.0, 0.565)], 0.05, v.pick(1, 1, 4)), "y", -0.235, 0.235))
    arches(v, skin, [(REAR_AXLE.x, WHEEL)], 0.262, 0.42, 1.2)
    v.groove(skin, box(-0.36, 0.52, 0.36, 0.86, 0.03), "x", (1.5, 3))
    hang(v.kit, "frame", skin)


def canopy(v):
    """The canvas over everybody. It hangs down behind the bench."""
    front = [(HEM, -0.38), (EAVES, -0.40), (ROOF, -0.28)]
    rear = [(HEM, 1.746), (BELT, 1.731), (1.30, 1.703), (ROOF, 1.600)]
    half = [(HEM, 0.662), (BELT, 0.655), (1.30, 0.640), (ROOF, 0.600)]
    skin = v.skin(tower((HEM, ROOF), front, rear, half, corner=(0.12, 0.16), bow=(0.03, 0.03), barrel=0.0, edge=0.11, crown=0.03,
                        up=v.pick(2, 4, 13), along=v.pick(2, 4, 16), turns=v.pick(1, 2, 5), across=v.pick(2, 2, 5), warp=narrow), "roof", "cloth")
    inside = solve(moved(skin.whole, -0.022), prism([(-2, 0.5), (2, 0.5), (2, 2), (-2, 2)], "y", -2, 2), "INTERSECT")
    v.cut(skin, inside, "dark")
    v.cut(skin, prism(rounded(UNDER, [0, 0, 0.02, 0.10, 0.06, 0], v.pick(1, 2, 6)), "y", -2, 2), "dark")
    # Nothing closes it below.
    v.cut(skin, prism(rounded([(-2, -0.62), (1.70, -0.62), (1.70, 0.62), (-2, 0.62)], [0, 0.20, 0.20, 0], v.pick(1, 3, 6)), "z", 0.5, HEM + 0.10), "dark")
    v.window(skin, box(-0.27, 1.18, 0.27, 1.40, 0.05), "x", (1.65, 3), seal=0.018, deep=0.006)
    hang(v.kit, "frame", skin)
    kit = v.kit
    with kit.on("frame"):
        # A yellow band along the edge of the canvas, and the seams over the hoops.
        for _, side in both():
            line = [(x, side * (narrow(x, 0.648, 0)[1] + 0.004), EAVES + 0.012) for x in (-0.10, 0.1, 0.35, 0.7, 1.13)]
            kit.small(kit.tube, line, 0.008, "ripe_plantain", 0.95, sides=6)


def windscreen(v):
    """The glass in its frame, and the posts and hoops that carry the canvas."""
    kit = v.kit
    low, high = (-0.500, 0.385, 1.02), (-0.352, 0.436, 1.520)
    with kit.on("frame"):
        glass = [Vector((x + 0.006, side * y, z)) for (x, y, z), side in ((low, -1), (low, 1), (high, 1), (high, -1))]
        # Only its rim shows: whoever sits inside looks through it.
        for one, two in zip(glass, glass[1:] + glass[:1]):
            kit.tube([one, two], 0.014, "charcoal", 1.0, sides=6)
        for side in (1, -1):
            kit.tube([(low[0], side * low[1], low[2] - 0.05), (high[0], side * high[1], high[2])], 0.022, *YELLOW, sides=10)
        for x, y, z in (low, high):
            kit.tube([(x, -y, z), (x - 0.02, 0, z), (x, y, z)], 0.020, *YELLOW, sides=10)
        for side in (1, -1):
            for x, foot in ((0.42, 0.69), (1.27, 0.79)):
                y = narrow(x, 0.600, 0)[1]
                kit.tube([(x, side * y, foot), (x, side * (y - 0.015), EAVES + 0.04)], 0.016, *BLACK, sides=8)
        for x in (0.10, 0.42, 0.85, 1.27):
            y = narrow(x, 0.585, 0)[1]
            kit.small(kit.pipe, [(x, -y, EAVES + 0.03), (x, -y * 0.8, ROOF - 0.055), (x, 0, ROOF - 0.03), (x, y * 0.8, ROOF - 0.055), (x, y, EAVES + 0.03)], 0.011, "charcoal", 1.6, sides=8, steps=4)


def number(v):
    at, size = (1.738, 0, 0.445), (0.34, 0.085)
    if v.kit.light:
        with v.kit.on("plate"):
            v.kit.box(at, (0.012, *size), "wall_cream")
        return
    with as_a_bike(v.kit, "plate"):
        plate(v, at, (1, 0, 0), "BO 4172-T", size)


def inside(kit):
    """The wall behind the driver with a bar for the hands of the clients, and the box for gloves under the bar."""
    with kit.on("frame"):
        kit.box((0.435, 0, 0.62), (0.030, 1.13, 0.53), "ripe_plantain", 0.85)
        kit.tube([(0.445, -0.56, 0.97), (0.445, 0.56, 0.97)], 0.014, "sheet_metal", 0.95, sides=8)
        for _, side in both():
            kit.small(kit.tube, [(0.445, side * 0.30, 0.88), (0.445, side * 0.30, 0.97)], 0.011, "sheet_metal", 0.9, sides=8)
        # Rubber on the floor, with ribs.
        for x, long, wide in ((-0.10, 0.52, 0.84), (0.73, 0.52, 1.02)):
            kit.box((x, 0, FLOOR + 0.004), (long, wide, 0.010), "charcoal", 1.1)
            for i in range(0 if kit.light else 9):
                kit.box((x, wide * ((i + 0.5) / 9 - 0.5), FLOOR + 0.011), (long * 0.94, 0.020, 0.005), "charcoal", 1.5)
    with kit.on("tank"):
        for _, side in both():
            kit.box((-0.485, side * 0.260, 0.675), (0.150, 0.180, 0.150), "charcoal", 1.5, cut=0.025)
            kit.small(kit.box, (-0.408, side * 0.260, 0.680), (0.006, 0.140, 0.090), "charcoal", 2.0, cut=0.002)
            kit.small(kit.lathe, (-0.404, side * 0.260, 0.705), (1, 0, 0), [(0, 0.011), (0.012, 0.010)], "sheet_metal", 1.1, sides=10)
    with kit.on("kick_starter"):
        # A lever on the floor starts the engine: he pulls it.
        kit.tube([(0.080, -0.300, FLOOR), (0.060, -0.300, 0.470), (0.030, -0.300, 0.560)], 0.011, "sheet_metal", 0.95, sides=8)
        kit.lathe((0.030, -0.300, 0.555), (-0.32, 0, 1), [(0, 0.010), (0.008, 0.019), (0.030, 0.020), (0.040, 0.012)], "charcoal", 1.6, sides=12)


def seats(kit):
    """The bench of the clients, the seat of the driver on its box, and their backs."""
    lean = Matrix.Rotation(-0.16, 3, "Y")
    with kit.on("seat"):
        kit.box((BENCH + 0.010, 0, SEAT - 0.055), (0.520, 1.120, 0.110), *CUSHION, cut=0.035)
        kit.box((1.586, 0, 0.930), (0.090, 1.100, 0.440), *CUSHION, turn=lean, cut=0.030)
        kit.box((DRIVER, 0, STOOL - 0.050), (0.360, 0.560, 0.100), *CUSHION, cut=0.030)
        kit.box((0.395, 0, 0.850), (0.055, 0.440, 0.220), *CUSHION, turn=Matrix.Rotation(-0.10, 3, "Y"), cut=0.018)
        for _, side in both():
            # Red piping along the front of both seats, and the seams between the three places.
            kit.small(kit.tube, [(BENCH - 0.238, 0, SEAT - 0.012), (BENCH - 0.238, side * 0.555, SEAT - 0.012)], 0.007, "bike_red", 0.95, sides=6)
            kit.small(kit.tube, [(DRIVER - 0.168, 0, STOOL - 0.010), (DRIVER - 0.168, side * 0.276, STOOL - 0.010)], 0.006, "bike_red", 0.95, sides=6)
            kit.small(kit.box, (BENCH, side * APART / 2, SEAT - 0.001), (0.470, 0.012, 0.007), "charcoal", 0.7)
            kit.small(kit.box, (1.537, side * APART / 2, 0.940), (0.007, 0.012, 0.380), "charcoal", 0.7, turn=lean)
    with kit.on("frame"):
        kit.box((DRIVER + 0.010, 0, 0.455), (0.300, 0.500, 0.200), "ripe_plantain", 0.82, cut=0.012)
    with kit.on("battery"):
        kit.box((0.300, -0.330, 0.440), (0.130, 0.080, 0.130), "charcoal", 2.2, cut=0.006)
        kit.box((0.300, -0.330, 0.510), (0.134, 0.084, 0.012), "cloth_blue", 1.0)


def lamps(kit):
    """One lamp in the round front, orange lamps at the four corners, and two red ones behind."""
    way = Vector((-1, 0, -0.03)).normalized()
    with kit.on("headlamp"):
        kit.lathe(LAMP_AT, way, [(-0.060, 0.096), (0.012, 0.100), (0.024, 0.094)], "charcoal", 1.3, sides=28)
        ring = [(0.004, 0.094), (0.010, 0.106), (0.030, 0.107), (0.040, 0.100), (0.036, 0.090), (0.024, 0.090)]
        kit.ring(LAMP_AT, way, ring if not kit.light else [ring[i] for i in (1, 2, 4)], "sheet_metal", 1.25, sides=32)
    with kit.on("headlamp_glass"):
        dome = [(0.022, 0.090), (0.034, 0.091), (0.043, 0.070), (0.049, 0.040), (0.051, 0.012)]
        kit.lathe(LAMP_AT, way, dome if not kit.light else dome[1::2], "wall_cream", sides=24, look=lambda i, j: ("wall_cream", 1.0 if j % 2 or i == 0 else 0.955))
    for name, side in both():
        with kit.on(f"indicator_front_{name}"):
            at = INDICATOR_FRONT * Vector((1, side, 1))
            kit.lathe(at + Vector((0.080, 0, 0)), (-1, side * 0.12, 0), [(0, 0.044), (0.060, 0.050)], *BLACK, sides=18)
            kit.lathe(at + Vector((0.020, 0, 0)), (-1, side * 0.12, 0), [(0, 0.046), (0.014, 0.045), (0.024, 0.030)], "street_lamp", 1.0, sides=18)
        with kit.on(f"indicator_rear_{name}"):
            at = INDICATOR_REAR * Vector((1, side, 1))
            kit.box(at - Vector((0.012, 0, 0)), (0.034, 0.140, 0.056), "charcoal", 1.3, cut=0.006)
            kit.box(at + Vector((0.006, 0, 0)), (0.018, 0.124, 0.040), "street_lamp", 1.0, cut=0.005)
        with kit.on("tail_lamp"):
            kit.box((1.722, side * 0.500, 0.635), (0.034, 0.140, 0.124), "charcoal", 1.3, cut=0.008)
            kit.box((1.739, side * 0.500, 0.635), (0.020, 0.122, 0.106), "bike_red", 1.15, cut=0.006)
            for up in (-0.026, 0.026):
                kit.small(kit.box, (1.7495, side * 0.500, 0.635 + up), (0.003, 0.112, 0.004), "bike_red", 0.7)


def mirrors(kit):
    for name, side in both():
        with kit.on(f"mirror_{name}"):
            root, head = (p * Vector((1, side, 1)) for p in (MIRROR, Vector((-0.560, 0.620, 1.140))))
            kit.pipe([root, (-0.525, side * 0.490, 1.150), head - SIDE * side * 0.030 + Vector((-0.012, 0, 0))], 0.008, "charcoal", 1.5, sides=6, steps=4)
            kit.lathe(head, (-1, side * 0.10, 0), [(-0.006, 0.060), (0.010, 0.061), (0.022, 0.044), (0.028, 0.020)], "charcoal", 1.5, sides=24)
            kit.lathe(head, (1, -side * 0.10, 0), [(0.002, 0.054), (0.009, 0.052)], "sky_day", 0.95, sides=24)


def below(kit):
    """The engine behind the bench, its pipe, and what shows below the bodywork."""
    with kit.on("engine"):
        kit.box((1.430, 0.060, 0.330), (0.280, 0.300, 0.170), "sheet_metal", 0.70, cut=0.030)
        kit.small(kit.lathe, (1.430, 0.205, 0.330), SIDE, [(0, 0.080), (0.030, 0.076), (0.034, 0.050)], "sheet_metal", 0.85, sides=22)
        for i in range(0 if kit.light else 6):
            kit.box((1.340 + i * 0.030, -0.130, 0.340), (0.010, 0.120, 0.150), "sheet_metal", 0.80)
        kit.small(kit.box, (1.415, -0.130, 0.340), (0.150, 0.090, 0.120), "sheet_metal", 0.6)
    with kit.on("exhaust"):
        kit.pipe([(1.300, -0.180, 0.330), (1.260, -0.250, 0.240), (1.400, -0.285, 0.205), (1.520, -0.285, 0.205)], 0.018, "sheet_metal", 1.0, sides=10, steps=4)
        kit.lathe((1.500, -0.285, 0.205), (1, 0, 0), [(0, 0.030), (0.012, 0.046), (0.200, 0.046), (0.212, 0.032)], "sheet_metal", 0.8, sides=18)
        kit.lathe((1.700, -0.285, 0.205), (1, 0, -0.1), [(0, 0.017), (0.080, 0.017)], "charcoal", 0.8, sides=12)
    with kit.on("rack"):
        # The bar behind keeps the other cars off.
        for z in (0.290, 0.355):
            kit.pipe([(1.660, -0.560, z), (1.752, -0.530, z), (1.768, -0.400, z), (1.772, 0, z), (1.768, 0.400, z), (1.752, 0.530, z), (1.660, 0.560, z)], 0.013, "sheet_metal", 1.05, sides=8, steps=3)
        for y in (-0.42, -0.14, 0.14, 0.42):
            kit.small(kit.tube, [(1.770, y, 0.285), (1.770, y, 0.360)], 0.010, "sheet_metal", 1.0, sides=6)
    for name, side in both():
        with kit.on(f"guard_{name}"):
            # The step at the door.
            kit.box((0.700, side * 0.610, 0.290), (0.420, 0.090, 0.012), "sheet_metal", 0.9)
            for i in range(0 if kit.light else 8):
                kit.box((0.532 + i * 0.048, side * 0.610, 0.298), (0.012, 0.076, 0.006), "charcoal", 1.4)
            for x in (0.540, 0.860):
                kit.small(kit.tube, [(x, side * 0.500, 0.300), (x, side * 0.640, 0.283)], 0.010, *BLACK, sides=6)
        with kit.on("frame"):
            kit.small(kit.box, (0.360, side * 0.560, 0.285), (1.140, 0.045, 0.034), *BLACK, cut=0.008)
    with kit.on("guard_front"):
        for z in (0.500, 0.585):
            line = [(-0.470, -0.435, z), (-0.640, -0.375, z), (-0.728, -0.220, z), (-0.752, 0, z), (-0.728, 0.220, z), (-0.640, 0.375, z), (-0.470, 0.435, z)]
            if z > 0.55:
                kit.pipe(line, 0.013, "sheet_metal", 1.1, sides=10, steps=4)


def panels(kit):
    """A panel with slots on each side behind the driver, and the flaps behind the rear wheels."""
    outline = [(0.215, 0.440), (0.445, 0.440), (0.430, 0.660), (0.235, 0.660)]
    for name, side in both():
        with kit.on(f"side_cover_{name}"):
            y = narrow(0.33, 0.622, 0)[1]
            kit.plate(outline, [(side * (y - 0.050), 1.0), (side * (y + 0.008), 1.0), (side * (y + 0.014), 0.94)], "charcoal", 1.4)
            for i in range(0 if kit.light else 5):
                kit.box((0.333, side * (y + 0.014), 0.480 + i * 0.034), (0.140, 0.010, 0.012), "charcoal", 0.7)
        with kit.on("mudguard_rear"):
            x = REAR_AXLE.x + WHEEL + 0.045
            rings = [[Vector((x + a + d, side * 0.530 + b, z)) for a, b in ((0, -0.085), (0, 0.085), (0.006, 0.085), (0.006, -0.085))] for z, d in ((0.400, 0.0), (0.250, 0.006), (0.110, 0.022))]
            kit.loft(rings, "charcoal", 1.2)


