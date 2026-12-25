"""The shape that all small cars share: a lower body, a cabin on it, and what every car has."""

import math
from dataclasses import dataclass, field

from mathutils import Vector
from mathutils.bvhtree import BVHTree

from vehicles.forms import grown, hull, prism, rounded, smooth, tower
from vehicles.trim import exhaust, handle, mirror, plate, wheel, wiper


@dataclass
class Car:
    """The measures of one car, in metres. The keys along x and z are those of `hull` and `tower`."""

    ends: tuple
    hull: dict
    heights: tuple
    front: list
    rear: list
    half: list
    wheels: tuple
    radius: float
    track: float
    panes: tuple
    doors: tuple
    screens: tuple
    lamps: list
    tails: list
    # The lowest and the highest edge of each bumper, and how far it reaches along the side.
    bumpers: tuple
    grille: list
    tower: dict = field(default_factory=dict)
    bow: tuple = (0.13, 0.09)
    lean: float = 0.05
    tyre: float = 0.185
    rim: str = "cap"
    strip: tuple = ()
    lids: tuple = ()
    handles: tuple = ()
    bars: int = 4
    # Bright, thick bars in the grille.
    chrome: bool = False
    plates: tuple = ("LT 482 KB", 0.40, 0.70)
    mirrors: tuple = (-0.66, 0.90, 0.965)
    wipers: bool = True
    bumper: str = "plastic"
    bumper_out: float = 0.05
    arch: float = 0.055
    # How far the hole of a wheel goes behind its tyre.
    room: float = 0.10


def bent(car):
    """Lets the nose and the tail curve, and the nose lean back."""
    (front, rear), (nose, tail) = car.ends, car.bow

    def warp(x, y, z):
        share = (y / 0.8) ** 2
        ahead, behind = max(0.0, 2 * x / front - 1) if x < 0 else 0.0, max(0.0, 2 * x / rear - 1) if x > 0 else 0.0
        return x + nose * share * ahead - tail * share * behind + car.lean * max(0.0, z - 0.55) * max(0.0, ahead * 5 - 4), y, z

    return warp


def arches(v, skin, wheels, radius, inside, outside):
    """Takes the room of each wheel out of the body."""
    steps = v.pick(10, 22, 44)
    for x, z in wheels:
        ring = [(x + math.cos(2 * math.pi * (i + 0.5) / steps) * radius, z + math.sin(2 * math.pi * (i + 0.5) / steps) * radius) for i in range(steps)]
        for side in (1, -1):
            v.cut(skin, prism(ring, "y", *sorted((side * inside, side * outside))))


def bumper(v, skin, reach, height, out=0.05, kind="plastic", soft=0.016):
    """A bumper that follows the body, from an end of the car up to `reach` along x."""
    if not v.detail:
        return
    (low, high), (start, end) = height, sorted(reach)

    def sheet(grow):
        return [(start, low - grow), (end, low - grow), (end, high + grow), (start, high + grow)]

    for grow, more in ((soft, out * 0.45), (soft * 0.55, out * 0.80), (0, out)) if v.is_fine else ((0, out),):
        v.layer(skin, sheet(grow), "y", (-3, 3), more, kind, always=True)


def flipped(outline, side):
    return [(a * side, b) for a, b in outline]


def mouth(v, skin, outline, x, bars, kind="dark", deep=0.05, colour="charcoal", shade=1.7, badge=0.036, surface=None, thick=0.006):
    """A grille: a dark hollow with bars. `surface(y, z)` tells where the skin lies along x."""
    if not v.detail:
        return
    if v.is_fine:
        v.cut(skin, prism(outline, "x", x[0], x[1]))
        v.layer(skin, grown(outline, 0.002), "x", (x[0], x[1] + 0.1), -deep, kind)
    zs = [p[1] for p in outline]
    low, high = min(zs), max(zs)
    with v.kit.on("body"):
        for i in range(bars):
            z = low + (high - low) * (i + 0.5) / bars
            half = max(abs(y) for y, at in outline if abs(at - z) < (high - low) * 0.6)
            line = [(surface(y, z) + 0.012, y, z) for y in (half * share / 4 for share in range(-4, 5, v.pick(4, 2, 1)))]
            v.kit.tube(line, thick, colour, shade * v.pick(1, 1.4, 1), sides=v.pick(3, 3, 6))
        if badge:
            z = (low + high) / 2
            v.kit.lathe((surface(0, z) + 0.004, 0, z), (-1, 0, 0), [(-0.02, badge), (0.004, badge), (0.010, badge * 0.8)], "sheet_metal", 1.15, sides=v.pick(8, 12, 20))


def nose_of(skin):
    """Where the front of a skin lies along x, for a place across and up."""
    tree = BVHTree.FromBMesh(skin.whole)

    def at(y, z, way=1):
        hit = tree.ray_cast(Vector((-20 * way, y, z)), Vector((way, 0, 0)))[0]
        return hit.x if hit else 0.0

    return at


def side_at(skin):
    """How far out the side of a skin lies, for a place along and up."""
    tree = BVHTree.FromBMesh(skin.whole)

    def at(x, z):
        hit = tree.ray_cast(Vector((x, 20, z)), Vector((0, -1, 0)))[0]
        return hit.y if hit else 0.0

    return at


def build(v, car):
    """The whole car. Returns its lower body and its cabin."""
    body = v.skin(hull(car.ends, **car.hull, along=v.pick(5, 18, 44), up=v.pick(2, 5, 9), corner=v.pick(1, 3, 5), warp=bent(car)))
    shape = {"corner": (0.13, 0.15), "bow": (0.13, 0.10), "barrel": 0.035, "edge": 0.075, "crown": 0.03} | car.tower
    cabin = v.skin(tower(car.heights, car.front, car.rear, car.half, **shape, up=v.pick(2, 5, 10), along=v.pick(2, 8, 18), turns=v.pick(1, 3, 5), across=v.pick(2, 4, 6)))
    glass(v, car, cabin)
    face(v, car, body)
    for corners in car.doors:
        v.both(v.groove, body, rounded(corners, 0.05, 4), (0.45, 1.4))
    for corners, axis, span in car.lids:
        v.groove(body if axis != "tail" else cabin, rounded(corners, 0.07, 4), "x" if axis == "tail" else axis, span)
    for x0, x1, low, high in car.strip:
        v.both(v.layer, body, rounded([(x0, low), (x1, low), (x1, high), (x0, high)], 0.018, 3), (0.5, 1.4), by=0.012, kind="plastic")
    for (reach, height) in car.bumpers:
        bumper(v, body, reach, height, car.bumper_out, car.bumper)
    arches(v, body, [(x, car.radius) for x in car.wheels], car.radius + car.arch, car.track - car.tyre * 0.5 - car.room, 1.4)
    for end, x in zip(("front", "rear"), car.wheels):
        for name, side in (("left", -1), ("right", 1)):
            wheel(v, f"wheel_{end}_{name}", (x, side * car.track, car.radius), car.radius, car.tyre, side, kind=car.rim)
    out, nose = side_at(body), nose_of(body)
    for side in (1, -1):
        mirror(v, (car.mirrors[0], side * car.mirrors[1], car.mirrors[2]), side)
        for x, z in car.handles:
            handle(v, (x, side * out(x, z), z), side)
    words, front, rear = car.plates
    # On the bumper when it lies there, or on the skin.
    low = car.bumpers[0][1] if car.bumpers else (0, 0)
    ahead = car.bumper_out if low[0] < front < low[1] else 0
    plate(v, (nose(0, front) - ahead - 0.004, 0, front), (-1, 0, 0), words)
    high = car.bumpers[1][1] if len(car.bumpers) > 1 else (0, 0)
    behind = car.bumper_out if high[0] < rear < high[1] else 0
    plate(v, (nose(0, rear, -1) + behind + 0.004, 0, rear), (1, 0, 0), words)
    exhaust(v, (car.ends[1] - 0.10, 0.45, car.hull["low"][-1][1] - 0.04))
    return body, cabin


def glass(v, car, cabin):
    for corners in car.panes:
        v.both(v.window, cabin, rounded(corners, 0.035, 4), (0.25, 1.4), seal=0.016)
    ahead, half = smooth(car.front), smooth(car.half)
    for (low, high, inset), ends in zip(car.screens, ((-4, None), (None, 4))):
        pane = [(-half(low) + inset, low), (half(low) - inset, low), (half(high) - inset * 0.85, high), (-half(high) + inset * 0.85, high)]
        middle = (ahead(high) + smooth(car.rear)(high)) / 2
        v.window(cabin, rounded(pane, [0.05, 0.05, 0.07, 0.07], 5), "x", (ends[0] if ends[0] else middle, ends[1] if ends[1] else middle), seal=0.02)
    if car.wipers and v.detail:
        low, high, _ = car.screens[0]
        at = nose_of(cabin)
        lift = (-0.55, 0, 0.8)
        for foot, start, end in ((0.10, -0.12, -0.52), (-0.42, 0.0, 0.34)):
            z = low + (high - low) * 0.26
            middle = (start + end) / 2
            wiper(v, (at(foot, low) - 0.014, foot, low), (at(middle, z) - 0.010, middle, z), lift, abs(end - start))


def face(v, car, body):
    """The lamps in front and behind, and the grille. A lamp is an outline of (y, z), its kind and how far it stands out."""
    front, rear = car.ends
    for outline, kind, out, frame in car.lamps:
        for side in (1, -1):
            v.lens(body, flipped(outline, side), "x", (front - 0.5, front * 0.80), kind, out, frame)
    for outline, kind, out, frame in car.tails:
        for side in (1, -1):
            v.lens(body, flipped(outline, side), "x", (rear * 0.84, rear + 0.5), kind, out, frame)
    if car.grille:
        mouth(v, body, car.grille, (front - 0.5, front + 0.13), car.bars, surface=nose_of(body), **({"colour": "sheet_metal", "shade": 1.15, "thick": 0.013, "badge": 0.05} if car.chrome else {}))
