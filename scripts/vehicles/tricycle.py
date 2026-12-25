"""The tricycle for goods: the front half of the player's bike, with a steel box on two wheels behind it."""

from bike import engine as motor
from bike import front as nose
from bike import rolling
from bike.body import SEAT, slices
from bike.body import tank as fuel
from bike.kit import Kit
from bike.places import FRONT_AXLE, on_the_fork
from mathutils import Vector

from vehicles.forms import grown, prism, rounded
from vehicles.model import HEADLAMP, TAIL_LAMP
from vehicles.trim import plate, wheel

# How far the front axle lies ahead of the one of the bike.
SHIFT = Vector((-0.632, 0, 0))
# The colours of the bike that the coat of the tricycle takes over.
COLOURS = {"ripe_plantain": "paint", "bike_red": "paint"}
# The box: its front, its rear, half its width, its floor and its edge.
FRONT, REAR, HALF, LOW, FLOOR, HIGH = -0.10, 1.62, 0.64, 0.63, 0.712, 1.10
AXLE, TRACK, WHEEL = 0.854, 0.503, 0.286


def borrow(v, *draws):
    """Takes parts of the player's bike. All but its front wheel and its lamp hang on the body."""
    kit = Kit(light=not v.is_fine)
    for draw in draws:
        draw(kit)
    corners = {vert: v.kit.mesh.verts.new(vert.co + SHIFT) for vert in kit.mesh.verts}
    for face in kit.mesh.faces:
        name, (colour, shade) = kit.names[face[kit.part]], kit.looks[face[kit.look]]
        with v.kit.on(name if name in ("wheel_front", HEADLAMP) else "body"):
            v.kit.paint(v.kit.mesh.faces.new([corners[vert] for vert in face.verts]), COLOURS.get(colour, colour), shade)


def front_wheel(kit):
    with kit.on("wheel_front"):
        rolling.tyre(kit, FRONT_AXLE)
        rolling.rim(kit, FRONT_AXLE)
        if not kit.light:
            rolling.disc(kit, FRONT_AXLE)


def saddle(kit):
    """The seat of the driver alone."""
    places = [*SEAT[:5], (0.400, 0.686, 0.812, 0.140, 3.0), (0.425, 0.706, 0.794, 0.110, 2.6)]
    with kit.on("seat"):
        kit.loft(slices(kit, places if not kit.light else places[::2], 24 if not kit.light else 8), "charcoal", 1.35)


def frame(kit):
    """The tubes of the bike, down to the beams that carry the box."""
    paint = ("charcoal", 1.3)
    with kit.on("frame"):
        kit.lathe(on_the_fork(-0.080, 0, 0), on_the_fork(1, 0, 0) - on_the_fork(0, 0, 0), [(0, 0.031), (0.008, 0.028), (0.158, 0.028), (0.166, 0.031)], *paint, sides=14)
        kit.pipe([on_the_fork(-0.055, 0, -0.02), (-0.350, 0, 0.600), (-0.252, 0, 0.330), (-0.225, 0, 0.292)], 0.019, *paint, sides=10, steps=3)
        for side in (1, -1):
            kit.pipe([(-0.232, side * 0.012, 0.300), (-0.190, side * 0.060, 0.250), (-0.080, side * 0.090, 0.238), (0.150, side * 0.110, 0.240), (0.300, side * 0.200, 0.300), (0.420, side * 0.270, 0.470), (0.560, side * 0.270, 0.575)], 0.0165, *paint, sides=10, steps=4)
            kit.pipe([(0.060, side * 0.040, 0.660), (0.180, side * 0.094, 0.662), (0.330, side * 0.180, 0.640), (0.560, side * 0.270, 0.590)], 0.015, *paint, sides=8, steps=3)
            # The step for the foot of the driver.
            kit.box((0.060, side * 0.185, 0.250), (0.110, 0.190, 0.016), "charcoal", 1.5, cut=0.006)
        kit.box((0.205, 0, 0.575), (0.230, 0.150, 0.190), "charcoal", 1.5, cut=0.03)


def under_the_box(v):
    """Two beams, the axle with its springs, and the shaft that drives it."""
    kit = v.kit
    with kit.on("body"):
        for side in (1, -1):
            kit.box(((FRONT + REAR) / 2, side * 0.27, 0.590), (REAR - FRONT - 0.10, 0.05, 0.075), "charcoal", 1.25)
        if not v.detail:
            return
        kit.tube([(AXLE, -TRACK, WHEEL), (AXLE, TRACK, WHEEL)], 0.028, "charcoal", 1.2, sides=12)
        if not v.is_fine:
            return
        kit.lathe((AXLE, 0, WHEEL), (1, 0, 0), [(-0.12, 0.035), (-0.07, 0.085), (0, 0.105), (0.07, 0.085), (0.10, 0.04)], "charcoal", 1.3, sides=20)
        kit.tube([(-0.52, 0, 0.330), (AXLE - 0.10, 0, WHEEL)], 0.022, "sheet_metal", 0.7, sides=12)
        for x in (FRONT + 0.12, 0.45, 1.25, REAR - 0.10):
            kit.box((x, 0, 0.590), (0.045, 0.54, 0.05), "charcoal", 1.15)
        for side in (1, -1):
            for leaf in range(4):
                long = 0.36 - leaf * 0.075
                line = [(AXLE + a * long, side * 0.27, WHEEL + 0.060 - leaf * 0.014 + 0.205 * a * a * (long / 0.36) ** 2) for a in (-1, -0.6, -0.2, 0.2, 0.6, 1)]
                kit.loft([[Vector(p) + Vector((0, b, c)) for b, c in ((-0.025, 0), (0.025, 0), (0.025, 0.010), (-0.025, 0.010))] for p in line], "charcoal", 1.4)
            # A sheet of rubber behind each wheel.
            fold = [(1.24, side * TRACK, 0.63), (1.27, side * TRACK, 0.42), (1.26, side * TRACK, 0.22)]
            kit.loft([[Vector(p) + Vector((a, b, 0)) for a, b in ((0, -0.08), (0, 0.08), (0.008, 0.08), (0.008, -0.08))] for p in fold], "charcoal", 1.1)


def box(v):
    """The steel box, with ribs, a round edge and a door behind."""
    kit = v.kit
    outline = rounded([(FRONT, -HALF), (REAR, -HALF), (REAR, HALF), (FRONT, HALF)], 0.05, v.pick(1, 2, 6))
    inside = grown(outline, -0.022)
    skin = v.skin(prism(outline, "z", LOW, HIGH), "load")
    v.cut(skin, prism(inside, "z", FLOOR, HIGH + 1), "inner")
    with kit.on("body"):
        if not v.detail:
            return
        middle = grown(outline, -0.011)
        edge = [Vector((x, y, HIGH)) for x, y in middle]
        kit.loft([[p + out * a + Vector((0, 0, b)) for a, b in ((-0.022, -0.012), (0.022, -0.012), (0.022, 0.010), (0.012, 0.020), (-0.012, 0.020), (-0.022, 0.010))] for p, out in zip(edge, outwards(middle))], "paint", 0.92, loop=True)
        if not v.is_fine:
            return
        # Ribs that stand up, and a flat one at the foot.
        for side in (1, -1):
            for i in range(7):
                kit.box((FRONT + 0.09 + (REAR - FRONT - 0.18) * i / 6, side * (HALF + 0.008), (LOW + HIGH) / 2), (0.045, 0.026, HIGH - LOW - 0.03), "paint", 0.93, cut=0.010)
            kit.box(((FRONT + REAR) / 2, side * (HALF + 0.010), LOW + 0.025), (REAR - FRONT - 0.10, 0.030, 0.05), "paint", 0.85, cut=0.010)
        for i in range(7):
            kit.box(((FRONT + REAR) / 2, -0.51 + i * 0.17, FLOOR + 0.002), (REAR - FRONT - 0.10, 0.05, 0.012), "paint", 0.66, cut=0.004)
        for y in (-0.56, 0.56):
            kit.box((REAR + 0.008, y, (LOW + HIGH) / 2), (0.026, 0.045, HIGH - LOW - 0.03), "paint", 0.93, cut=0.010)
            # The latch of the door, and its hinge.
            kit.pipe([(REAR + 0.010, y * 0.86, 1.00), (REAR + 0.045, y * 0.86, 0.99), (REAR + 0.045, y * 0.86, 0.90)], 0.009, "sheet_metal", 0.8, sides=8, steps=3)
            kit.lathe((REAR + 0.016, y * 0.80, LOW + 0.030), (0, 1, 0), [(-0.05, 0.014), (0.05, 0.014)], "sheet_metal", 0.7, sides=12)
        for y in (-0.3, 0, 0.3):
            kit.box((FRONT - 0.008, y, (LOW + HIGH) / 2), (0.026, 0.045, HIGH - LOW - 0.03), "paint", 0.93, cut=0.010)


def outwards(outline):
    """The way out at each corner of an outline in x and y."""
    return [(Vector((*b, 0)) - Vector((*a, 0))).normalized() for a, b in zip(outline, grown(outline, 0.01))]


def lamps(v):
    """The lamps under the box, on their beam."""
    kit = v.kit
    with kit.on("body"):
        if v.detail:
            kit.box((REAR - 0.02, 0, 0.560), (0.04, 1.12, 0.065), "charcoal", 1.3, cut=0.010)
    for side in (1, -1):
        with kit.on(TAIL_LAMP):
            if v.is_fine:
                kit.lathe((REAR, side * 0.48, 0.560), (1, 0, 0), [(-0.01, 0.038), (0.012, 0.038), (0.022, 0.028), (0.025, 0.010)], "#B8241C", 1.0, sides=20)
            else:
                kit.box((REAR + 0.005, side * 0.48, 0.560), (0.03, 0.07, 0.06), "#B8241C", 1.0)
        if v.is_fine:
            with kit.on("body"):
                kit.lathe((REAR, side * 0.38, 0.560), (1, 0, 0), [(-0.01, 0.032), (0.012, 0.032), (0.022, 0.022), (0.025, 0.010)], "#E07A22", 1.0, sides=20)
    plate(v, (REAR + 0.004, 0, 0.560), (1, 0, 0), "LT 915 MC", (0.36, 0.085))


def simple_front(v):
    """The few shapes that the light copy shows of the bike."""
    kit = v.kit
    axle = FRONT_AXLE + SHIFT
    wheel(v, "wheel_front", axle, FRONT_AXLE.z, 0.09, 1)
    with kit.on("body"):
        top = on_the_fork(0.10, 0) + SHIFT
        for side in (1, -1):
            kit.tube([axle + Vector((0, side * 0.075, 0)), top + Vector((0, side * 0.075, 0))], 0.022, "sheet_metal", 1.0, sides=4)
            kit.tube([top, Vector((-0.86, side * 0.37, 1.045))], 0.016, "charcoal", 1.3, sides=4)
        tank = [(-0.360, 0.720, 0.830, 0.070, 2.2), (-0.240, 0.655, 0.905, 0.156, 2.4), (0.110, 0.652, 0.790, 0.094, 2.4)]
        for places, look in ((tank, ("paint", 1.0)), ([(0.090, 0.70, 0.80, 0.08, 2.6), (0.400, 0.686, 0.815, 0.143, 3.0)], ("charcoal", 1.35))):
            kit.loft([[p + SHIFT for p in ring] for ring in slices(kit, places, 6)], *look)
        kit.box(Vector((-0.02, 0, 0.44)) + SHIFT, (0.30, 0.20, 0.38), "sheet_metal", 0.7)
        kit.box(Vector((0.30, 0, 0.60)) + SHIFT, (0.55, 0.20, 0.10), "charcoal", 1.2)
    with kit.on(HEADLAMP):
        kit.lathe(nose.LAMP_AT + SHIFT, nose.LAMP_WAY, [(-0.05, 0.05), (0.03, 0.095), (0.05, 0.06)], "wall_cream", 1.0, sides=20)


def tricycle(v):
    """3.3 m long. It carries goods on short ways."""
    v.turns["wheel_front"] = tuple(FRONT_AXLE + SHIFT)
    if v.detail:
        parts = [front_wheel, nose.fork, nose.mudguard, nose.handlebar, nose.headlamp, fuel, saddle, frame, motor.case, motor.cylinder]
        fine = [nose.mirrors, nose.dials, nose.cables, motor.carburettor, motor.gear_lever, motor.kick_starter]
        borrow(v, *(with_part(draw) for draw in parts + (fine if v.is_fine else [])))
    else:
        simple_front(v)
    under_the_box(v)
    box(v)
    lamps(v)
    for name, side in (("left", -1), ("right", 1)):
        wheel(v, f"wheel_rear_{name}", (AXLE, side * TRACK, WHEEL), WHEEL, 0.125, side)


def with_part(draw):
    """Some shapes of the bike leave their part to the caller."""

    def drawn(kit):
        with kit.on("body"):
            draw(kit)

    return drawn
