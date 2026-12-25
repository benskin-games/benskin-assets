"""Paints the picture of a vehicle, and one more for each coat."""

import math

import numpy as np
from mathutils import Vector

from vehicles.letters import shapes
from vehicles.looks import LOOKS
from vehicles.model import KINDS, ways
from vehicles.paint import BAND, SIDES, SIZE, SQUARE, SQUARES, layers, mix, noise, rgb, spread, step

SMALL = 512
# How rough each kind is: 0 is a mirror.
ROUGH = {"paint": 0.25, "glass": 0.08, "rubber": 0.95, "plastic": 0.60, "lamp": 0.08, "orange": 0.08, "red": 0.08, "metal": 0.15, "dark": 0.9, "plate": 0.5, "cloth": 0.95, "soil": 1.0, "wood": 0.95, "inner": 0.5}
SQUARE_ROUGH = {"sheet_metal": 0.45, "charcoal": 0.85, "sky_day": 0.15, "paint": 0.25, "taxi_sign": 0.3, "wall_cream": 0.15}
# Paint is no metal: it would lose its colour in the shade.
METALS = {"metal", "sheet_metal", "sky_day"}
CORNER = 8


def shade_of(canvas, tree):
    """How dark each corner is, from 0 to 1. One look in each square of 8 pixels is enough."""
    known = canvas.kind >= 0
    all_ways = ways(40)
    small = np.zeros((SIZE // CORNER, SIZE // CORNER), np.float32)
    has = np.zeros(small.shape, bool)
    for row in range(small.shape[0]):
        for column in range(small.shape[1]):
            y, x = row * CORNER + CORNER // 2, column * CORNER + CORNER // 2
            if not known[y, x]:
                continue
            spot, normal = Vector(canvas.place[y, x].tolist()), Vector(canvas.normal[y, x].tolist())
            start, most, dark = spot + normal * 0.004, 0.0, 0.0
            for way in all_ways:
                up = way.dot(normal)
                if up <= 0.05:
                    continue
                most += up
                away = tree.ray_cast(start, way, 0.5)[3]
                if way.z < -0.01:
                    ground = start.z / -way.z
                    away = min(away, ground) if away is not None else ground if ground < 0.5 else None
                if away is not None:
                    dark += up * (1 - away / 0.5)
            small[row, column], has[row, column] = dark / max(most, 1e-6), True
    full = spread(small[..., None], has, 3)[..., 0]
    # Between the looks, the shade changes softly.
    at = (np.arange(SIZE) + 0.5) / CORNER - 0.5
    low = np.clip(np.floor(at).astype(int), 0, full.shape[0] - 2)
    part = np.clip(at - low, 0, 1).astype(np.float32)
    rows = full[low] * (1 - part)[:, None] + full[low + 1] * part[:, None]
    return rows[:, low] * (1 - part) + rows[:, low + 1] * part


def write_words(canvas, texts):
    """Which pixels the words cover, by their colour, from 0 to 1."""
    found = {}
    for words, group, side, at, high, colour in texts:
        x0, y0, across, tall, scale, _ = canvas.atlas.charts[group, side]
        middle = canvas.atlas.spot(group, side, np.array(at, np.float64))
        corners = [np.array(it) for it in shapes(words, high)]
        cover = found.setdefault(colour, np.zeros((SIZE, SIZE), np.float32))
        for triangle in corners:
            spots = middle + triangle * scale
            (ax, ay), (bx, by), (cx, cy) = spots
            area = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
            if abs(area) < 1e-6:
                continue
            left, right = int(spots[:, 0].min()) - 1, int(spots[:, 0].max()) + 2
            foot, head = int(spots[:, 1].min()) - 1, int(spots[:, 1].max()) + 2
            grid = (np.arange(4) + 0.5) / 4
            px = (np.arange(left, right)[:, None] + grid).ravel()
            py = (np.arange(foot, head)[:, None] + grid).ravel()[:, None]
            v = ((px - ax) * (cy - ay) - (cx - ax) * (py - ay)) / area
            w = ((bx - ax) * (py - ay) - (px - ax) * (by - ay)) / area
            inside = ((v >= 0) & (w >= 0) & (v + w <= 1)).astype(np.float32)
            cover[foot:head, left:right] += inside.reshape(head - foot, 4, right - left, 4).mean((1, 3))
    return {key: np.clip(cover, 0, 1) for key, cover in found.items()}


def colour_of(name, palette):
    return rgb(palette.get(name, name))


def cloth_of(look, group, get):
    """The cloth of a load. A group may have a colour of its own, under its name."""
    colours = np.broadcast_to(get(look.inks.get("cloth", "#7E8578")), (len(group), 3)).copy()
    for name in look.inks.keys() & set(group.tolist()):
        colours[group == name] = get(look.inks[name])
    return colours


def weave_of(look, group, place, normal):
    """The flat threads of a woven sack, 6 mm wide, on the groups that have a colour of their own."""
    has = np.isin(group, [*look.inks])
    axis = np.abs(normal).argmax(-1)
    one, two = np.where(axis == 0, place[:, 1], place[:, 0]), np.where(axis == 2, place[:, 1], place[:, 2])
    over = (np.floor(one / 0.006) + np.floor(two / 0.006)) % 2
    return np.where(has, 0.975 + 0.04 * over, 1.0).astype(np.float32)


def paint_skin(look, place, normal, kind, group, dark, words, palette):
    """The colour of each known pixel."""
    get = lambda name: colour_of(name, palette)
    is_kind = lambda name: kind == KINDS.index(name)
    colours = np.zeros((len(kind), 3), np.float32)
    z = place[:, 2]
    large, small, spots = layers(place, 1.3, 1), layers(place, 0.16, 5), layers(place, 0.42, 9)
    # Old paint: paler where the sun lies on it, and never quite even.
    base = np.broadcast_to(get(look.paint), colours.shape).copy()
    edge = 0.0025
    for low, high, colour, *only in look.bands:
        band = step(low - edge, low + edge, z) * (1 - step(high - edge, high + edge, z))
        base = mix(base, get(colour), band * np.isin(group, only) if only else band)
    for (x0, x1), (z0, z1), side, colour in look.patches:
        # The bonnet between the wings keeps its paint.
        base[(place[:, 0] > x0) & (place[:, 0] < x1) & (z > z0) & (z < z1) & (place[:, 1] * side > 0.60)] = get(colour)
    pale = base * 0.80 + 0.20 * base.mean(-1, keepdims=True) + 0.05
    base = mix(base, pale, look.fade * step(0.35, 0.75, large) * np.clip(normal[:, 2] * 0.6 + 0.5, 0, 1))
    base = base * (0.955 + 0.09 * small)[:, None]
    rust = step(0.70 - 0.16 * look.rust, 0.78 - 0.10 * look.rust, spots * 0.75 + 0.25 * small + 0.22 * dark) * min(1, look.rust * 2.2)
    base = mix(base, mix(get("laterite_wet"), get("laterite"), small), rust * 0.85)
    paint = is_kind("paint")
    colours[paint] = base[paint]
    # Dark glass that holds a pale sky at its top.
    glass = mix(get("#1D262E"), get("#54707F"), step(0.0, 1.0, np.clip(normal[:, 2] * 0.9 + 0.22 + 0.25 * (large - 0.5), 0, 1)))
    shine = np.exp(-(((place[:, 0] * 0.8 + place[:, 1] * 0.6 + z * 1.1) % 1.7 - 0.6) / 0.07) ** 2)
    glass = mix(glass, get("sky_day"), 0.16 * shine)
    for name, colour in (("glass", glass), ("rubber", get("#26252A")), ("plastic", get("#37383C") * (0.93 + 0.14 * small)[:, None]), ("metal", get("sheet_metal") * (0.9 + 0.2 * small)[:, None]), ("dark", get("#17171A")), ("plate", get("ripe_plantain")), ("cloth", cloth_of(look, group, get) * (0.88 + 0.24 * large)[:, None] * weave_of(look, group, place, normal)[:, None]), ("soil", get(look.inks.get("soil", "laterite")) * (0.80 + 0.42 * small)[:, None]), ("wood", get("#8A6242") * (0.8 + 0.4 * noise(place * np.array((0.3, 1, 1)), 0.03, 3))[:, None])):
        chosen = is_kind(name)
        colours[chosen] = np.broadcast_to(colour, colours.shape)[chosen]
    # Ribs in the lamps catch the light.
    ribs = 0.90 + 0.14 * (np.sin((place[:, 0] + place[:, 1]) * 260) > 0)
    for name, colour in (("lamp", "#E4E8E4"), ("orange", "#E07A22"), ("red", "#B8241C")):
        chosen = is_kind(name)
        colours[chosen] = (get(colour) * ribs[:, None])[chosen]
    for colour, cover in words.items():
        colours = mix(colours, get(colour), cover * 0.94)
    # Dust from the road lies low, and on what looks up.
    low = (1 - step(0.10, 0.75, z + 0.25 * (small - 0.5))) * 0.65 + 0.10 * step(0.45, 0.8, large)
    share = np.clip(look.dust * low * (0.55 + 0.7 * small), 0, 0.75)
    share[is_kind("dark") | is_kind("soil")] *= 0.4
    colours = mix(colours, get("laterite_dust"), share)
    return colours * (1 - 0.55 * np.clip(dark * 1.15 - 0.10, 0, 1))[:, None]


def squares_of(look, squares, palette):
    """The band of plain colours, and how rough and how much of a metal each one is."""
    small = SQUARE // 2
    band, rough = np.full((BAND, SIZE, 3), 0.3, np.float32), np.full((BAND, SIZE, 2), (0.7, 0.0), np.float32)
    own = {"paint": look.paint, **look.inks}
    for (colour, shade, dark), number in squares.known.items():
        row, column = number // (SQUARES * 4), number % (SQUARES * 4)
        box = (slice(row * small, (row + 1) * small), slice(column * small, (column + 1) * small))
        band[box] = np.clip(colour_of(own.get(colour, colour), palette) * shade * (1 - 0.5 * dark / 3), 0, 1)
        rough[box] = SQUARE_ROUGH.get(colour, 0.55), colour in METALS
    return band, rough


def shrink(pixels, size):
    by = pixels.shape[0] // size
    return pixels.reshape(size, by, size, by, -1).mean((1, 3))


def paint_all(name, canvas, squares, tree, coats, palette):
    """The pictures of all coats, whole and small, and how the vehicle shines."""
    known = canvas.kind >= 0
    place, normal, kind = canvas.place[known], canvas.normal[known], canvas.kind[known]
    group = canvas.group[known]
    dark = shade_of(canvas, tree)[known]
    found = {}
    for coat in (None, *coats):
        look = LOOKS[name][coat]
        words = {colour: cover[known] for colour, cover in write_words(canvas, look.words).items()}
        picture = np.zeros((SIZE, SIZE, 3), np.float32)
        picture[known] = np.clip(paint_skin(look, place, normal, kind, group, dark, words, palette), 0, 1)
        picture = spread(picture, known)
        band, rough = squares_of(look, squares, palette)
        picture[:BAND] = band
        found[coat] = {"whole": picture, "small": shrink(picture, SMALL)}
        if coat is None:
            shine = np.full((SIZE, SIZE, 3), (1.0, 0.6, 0.0), np.float32)
            amount = np.array([ROUGH[it] for it in KINDS], np.float32)[kind]
            low = 1 - step(0.15, 0.7, place[:, 2])
            shine[known, 1] = np.clip(amount + 0.30 * low * look.dust, 0.05, 1)
            shine[known, 2] = np.isin(kind, [KINDS.index(it) for it in KINDS if it in METALS])
            shine = spread(shine, known)
            shine[:BAND, :, 1:] = rough
            found["shine"] = shrink(shine, 256)
    return found
