"""The texture of a mesh: its layout, its paint, and its files."""

from collections import defaultdict

import bpy
import numpy as np

from mesh_tools.colours import sample, side_colour, to_lab, to_srgb
from mesh_tools.shape import find_sides, is_flat
from small_files import choose_colours, write_png

# The side of the texture beside the GLB, from which the game bakes the sizes that it streams.
ORIGINAL_SIZE = 2048
# Free texels around each piece of the texture, at the size in the GLB.
GUTTER = 3
# Free texels around all the pieces of one colour, at the original size. At 64 px, a texel is 32
# of them, and the graphics chip reads half a texel further. Two more, for rounding.
COLOUR_GUTTER = 32 + 16 + 2
# How much darker and lighter than the palette colour the grain may be, in CIELAB lightness.
# Splits in the wood are dark. Light lines are mostly colours that leaked from the next part.
GRAIN_DARKER, GRAIN_LIGHTER = -20, 8


def pack(mesh, parts, chosen, size):
    """Moves the pieces of the texture apart, so a small texture does not mix their colours.

    The pieces of one colour lie in rows, in a band of their own. Only the bands need a wide gutter:
    with one around each of its 540 pieces, the bike would lose two thirds of its sharpness.
    """
    before, after = mesh.loops.layers.uv["before"], mesh.loops.layers.uv[0]
    bands = defaultdict(list)
    for part, colour in zip(parts, chosen):
        bands[colour].extend(part)
    bands = [[Island(loops, before) for loops in find_islands(faces, before)] for _, faces in sorted(bands.items())]
    for band in bands:
        band.sort(key=lambda island: -island.size[1])
    # The largest scale at which every band fits.
    low, high = 0, 1 / max(island.size[0] for band in bands for island in band)
    for _ in range(30):
        middle = (low + high) / 2
        low, high = (middle, high) if place(bands, middle, GUTTER / size) else (low, middle)
    for island, corner in place(bands, low, GUTTER / size):
        for loop, point in zip(island.loops, island.points):
            loop[after].uv = corner + point * low
    return before, after


class Island:
    """A piece of the texture, turned so that it is wider than high."""

    def __init__(self, loops, uv):
        self.loops = loops
        points = np.array([loop[uv].uv for loop in loops])
        if np.ptp(points[:, 1]) > np.ptp(points[:, 0]):
            points = np.stack([points[:, 1], -points[:, 0]], axis=-1)
        self.points = points - points.min(axis=0)
        self.size = self.points.max(axis=0)


def find_islands(faces, uv):
    """Groups the loops of the faces that share a point of the texture."""
    groups = {}
    for face in faces:
        loops = list(face.loops)
        keys = [tuple(round(value, 6) for value in loop[uv].uv) for loop in loops]
        near = {id(groups[key]): groups[key] for key in keys if key in groups}
        largest = max(near.values(), key=lambda group: len(group[0]), default=([], []))
        for group in near.values():
            if group is not largest:
                largest[0].extend(group[0])
                largest[1].extend(group[1])
                groups.update(dict.fromkeys(group[1], largest))
        largest[0].extend(loops)
        largest[1].extend(keys)
        groups.update(dict.fromkeys(keys, largest))
    return [loops for loops, _ in {id(group): group for group in groups.values()}.values()]


def place(bands, scale, gutter):
    """Lists each island with its corner in the texture, or nothing when they do not fit."""
    edge, found = COLOUR_GUTTER / ORIGINAL_SIZE, []
    x, y, row = edge, edge, 0
    for band in bands:
        for island in band:
            width, height = island.size * scale
            if x + width > 1 - edge:
                x, y, row = edge, y + row + 2 * gutter, 0
            if x + width > 1 - edge or y + height > 1 - edge:
                return None
            found.append((island, np.array([x, y])))
            x, row = x + width + 2 * gutter, max(row, height)
        x, y, row = edge, y + row + 2 * edge, 0
    return found


def texture_span(mesh, uv):
    """Returns the metres of surface that the width of the texture covers. Flat faces do not count."""
    flat = mesh.faces.layers.int.get("flat")
    metres = texture = 0
    for face in (face for face in mesh.faces if not is_flat(face, flat)):
        a, b, c = (loop[uv].uv for loop in face.loops)
        metres += face.calc_area()
        texture += abs((b - a).cross(c - a)) / 2
    return round((metres / texture) ** 0.5, 3)


def texels(face, before, after, size):
    """Lists the texels that a triangle covers, and where each one was before packing."""
    a, b, c = (np.array(loop[after].uv) * size - 0.5 for loop in face.loops)
    low = np.maximum(np.floor(np.minimum(np.minimum(a, b), c)), 0).astype(int)
    high = np.minimum(np.ceil(np.maximum(np.maximum(a, b), c)), size - 1).astype(int)
    x, y = (axis.ravel() for axis in np.meshgrid(np.arange(low[0], high[0] + 1), np.arange(low[1], high[1] + 1)))
    area = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    if area == 0:
        return x[:0], y[:0], np.empty((0, 2))
    v = ((x - a[0]) * (c[1] - a[1]) - (y - a[1]) * (c[0] - a[0])) / area
    w = ((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])) / area
    inside = (v >= 0) & (w >= 0) & (v + w <= 1)
    v, w = v[inside], w[inside]
    return x[inside], y[inside], np.stack([1 - v - w, v, w], axis=-1) @ np.array([loop[before].uv for loop in face.loops])


def paint(parts, before, after, lab, colours, flat, plain=()):
    """Paints the original: the colour of each part, with the grain of the old texture.

    Returns it with the texels that a part covers. The faces in `plain` get no grain.
    """
    size = ORIGINAL_SIZE
    total = np.zeros((size, size, 3))
    covered = np.zeros((size, size), bool)
    last = []
    for part, colour in zip(parts, colours):
        for side in find_sides(part):
            old = [face for face in side if not is_flat(face, flat)]
            middle = side_colour(old, before, lab)[0] if old else 0
            for face in side:
                x, y, points = texels(face, before, after, size)
                if is_flat(face, flat) or face in plain:
                    last.append((y, x, colour))
                    continue
                grain = np.clip(sample(lab, points)[:, 0] - middle, GRAIN_DARKER, GRAIN_LIGHTER)
                total[y, x] = colour + grain[:, None] * [1, 0, 0]
                covered[y, x] = True
    # Two pieces can share a place in the texture. There, the plain colour wins.
    for y, x, colour in last:
        total[y, x] = colour
        covered[y, x] = True
    return total, covered


def covered_texels(mesh, uv):
    """Says which texels of the original a triangle covers."""
    known = np.zeros((ORIGINAL_SIZE, ORIGINAL_SIZE), bool)
    for face in mesh.faces:
        x, y, _ = texels(face, uv, uv, ORIGINAL_SIZE)
        known[y, x] = True
    return known


def shrink(image, known, width):
    """Averages the known texels of each square, down to a texture of this width."""
    step = len(image) // width
    count = known.reshape(width, step, width, step).sum(axis=(1, 3))
    total = (image * known[..., None]).reshape(width, step, width, step, 3).sum(axis=(1, 3))
    return total / np.maximum(count, 1)[..., None], count > 0


def spread(image, known):
    """Fills the unused texels from the nearest used ones, so no edge shows a wrong colour."""
    if len(image) > 512:
        # A smaller copy is exact enough for the free space, and much faster.
        step = len(image) // 512
        small = spread(*shrink(image, known, 512))
        return np.where(known[..., None], image, small.repeat(step, axis=0).repeat(step, axis=1))
    while not known.all():
        fresh = known.copy()
        for here, there in ((np.s_[1:], np.s_[:-1]), (np.s_[:-1], np.s_[1:]), (np.s_[:, 1:], np.s_[:, :-1]), (np.s_[:, :-1], np.s_[:, 1:])):
            take = known[there] & ~fresh[here]
            image[here][take] = image[there][take]
            fresh[here] |= take
        known = fresh
    return image


def new_image(name, srgb):
    height, width = srgb.shape[:2]
    image = bpy.data.images.new(name, width, height, alpha=False)
    image.pixels.foreach_set(np.dstack([srgb, np.ones((height, width))]).astype(np.float32).ravel())
    return image


def save_original(path, srgb):
    """Writes a PNG with 8 bits a channel, in sRGB and without transparency."""
    image = new_image("original", srgb)
    image.file_format = "PNG"
    image.save(filepath=str(path))
    bpy.data.images.remove(image)


def save_small(path, srgb):
    """Writes a small PNG with a palette, for a game that does not stream."""
    colours, which = choose_colours(to_lab(srgb))
    write_png(path, to_srgb(colours), which)


def set_texture(thing, srgb):
    image = new_image(thing.name, srgb)
    image.pack()
    for node in thing.data.materials[0].node_tree.nodes:
        if node.type == "TEX_IMAGE":
            node.image, node.extension = image, "EXTEND"
