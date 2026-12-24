"""Cleans every mesh of models/ into models/clean/. Runs inside Blender: `just meshes`.

`clean_characters.py` cleans the models with a skeleton.
"""

import argparse
import sys
import tomllib
from collections import Counter, defaultdict
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).parent))
from small_files import choose_colours, write_png  # noqa: E402

# The side of the texture in the GLB in pixels, when the recipe asks for no other. More than the
# limit is too heavy for a phone.
TEXTURE_SIZE, TEXTURE_LIMIT = 256, 1024
# The side of the texture beside the GLB, from which the game bakes the sizes that it streams.
ORIGINAL_SIZE = 2048
# Free texels around each piece of the texture, at the size in the GLB.
GUTTER = 3
# Free texels around all the pieces of one colour, at the original size. At 64 px, a texel is 32
# of them, and the graphics chip reads half a texel further. Two more, for rounding.
COLOUR_GUTTER = 32 + 16 + 2
# Plain distance in CIELAB. People judge with CIEDE2000, and a limit of 5.
COLOUR_LIMIT = 3
# How much darker and lighter than the palette colour the grain may be, in CIELAB lightness.
# Splits in the wood are dark. Light lines are mostly colours that leaked from the next part.
GRAIN_DARKER, GRAIN_LIGHTER = -20, 8
# How deep the tip of a lid lies under the hole that it closes, in metres.
LID_DEPTH = 0.004
# A part of a light copy with this many triangles or fewer keeps all of them.
SIMPLE = 24
# The share of its triangles that a larger part needs in a light copy to keep its shape.
KEPT = 0.3
# Two texels closer than this in Lab are one colour.
SAME_COLOUR = 1.0
# A round part turns less than this from one face to the next, in radians: 80 degrees.
ROUND_TURN = 1.4
WHITE = np.array([0.95047, 1.0, 1.08883])
TO_XYZ = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750], [0.0193339, 0.1191920, 0.9503041]])


class Rejected(Exception):
    """The mesh breaks a rule, so no clean version is written."""


def to_lab(srgb):
    linear = np.where(srgb <= 0.04045, srgb / 12.92, ((srgb + 0.055) / 1.055) ** 2.4)
    xyz = linear @ TO_XYZ.T / WHITE
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], axis=-1)


def to_srgb(lab):
    y = (lab[..., 0] + 16) / 116
    f = np.stack([y + lab[..., 1] / 500, y, y - lab[..., 2] / 200], axis=-1)
    xyz = np.where(f > 0.206893, f**3, (f - 16 / 116) / 7.787) * WHITE
    linear = np.clip(xyz @ np.linalg.inv(TO_XYZ).T, 0, 1)
    srgb = np.where(linear <= 0.0031308, linear * 12.92, 1.055 * linear ** (1 / 2.4) - 0.055)
    return np.rint(srgb * 255) / 255


def hex_to_srgb(colour):
    return np.array([int(colour[i : i + 2], 16) for i in (1, 3, 5)]) / 255


def load(source):
    """Imports one GLB as a single object, with the vertices of its seams joined again."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source), import_shading="FLAT")
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    if len(meshes) != 1 or len(meshes[0].data.materials) != 1:
        raise Rejected("expected one mesh with one material")
    thing = meshes[0]
    thing.data.transform(thing.matrix_world)
    thing.parent = None
    thing.matrix_world.identity()
    thing.name = thing.data.name = source.stem
    mesh = bmesh.new()
    mesh.from_mesh(thing.data)
    bmesh.ops.remove_doubles(mesh, verts=mesh.verts, dist=max(thing.dimensions) * 1e-5)
    mesh.faces.ensure_lookup_table()
    return thing, mesh


def check_shape(mesh, limit):
    triangles = sum(len(face.verts) - 2 for face in mesh.faces)
    if triangles > limit:
        raise Rejected(f"{triangles} triangles, over the limit of {limit}")
    holes = sum(len(edge.link_faces) != 2 for edge in mesh.edges)
    if holes:
        raise Rejected(f"a part has a hole: {holes} edges do not join two faces")
    return triangles


def resize(mesh, length):
    """Sets the longest horizontal side, and puts the origin on the ground in the centre."""
    points = np.array([vert.co for vert in mesh.verts])
    low, high = points.min(axis=0), points.max(axis=0)
    centre = [(low[0] + high[0]) / 2, (low[1] + high[1]) / 2, low[2]]
    points = (points - centre) * (length / max(high[:2] - low[:2]))
    for vert, point in zip(mesh.verts, points):
        vert.co = point
    return np.ptp(points, axis=0)


def find_parts(mesh):
    """Lists the faces of each part. A part is a group of faces that touch."""
    parts, seen = [], set()
    for first in mesh.faces:
        if first in seen:
            continue
        seen.add(first)
        part = [first]
        for face in part:
            for near in (f for edge in face.edges for f in edge.link_faces if f not in seen):
                seen.add(near)
                part.append(near)
        parts.append(part)
    return parts


def round_off(mesh):
    """Lets the light flow over the parts without a sharp edge, such as a fruit. The others stay flat."""
    mesh.normal_update()
    for part in find_parts(mesh):
        edges = {edge for face in part for edge in face.edges}
        if all(edge.calc_face_angle(np.pi) < ROUND_TURN for edge in edges):
            for thing in (*part, *edges):
                thing.smooth = True


def find_sides(part):
    """Groups the faces of a part by the direction they look at: up, down, left..."""
    sides = defaultdict(list)
    for face in part:
        axis = max(range(3), key=lambda i: abs(face.normal[i]))
        sides[axis, face.normal[axis] > 0].append(face)
    return list(sides.values())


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


def sample(lab, points):
    limits = np.array(lab.shape[1::-1])
    column, row = np.clip(points * limits, 0, limits - 1).astype(int).T
    return lab[row, column]


def side_colour(side, uv, lab):
    """Returns the median colour of a side, from points spread evenly over its faces."""
    steps = [(i, j, 8 - i - j) for i in range(9) for j in range(9 - i)]
    points = np.concatenate([np.array(steps) / 8 @ np.array([loop[uv].uv for loop in face.loops]) for face in side])
    return np.median(sample(lab, points), axis=0)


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


def is_flat(face, flat):
    """Says whether this script added the face, so the old texture has nothing for it."""
    return flat is not None and face[flat] == 1


def longest_side(piece):
    """The longest side of the box around a piece, in metres."""
    points = np.array([vert.co for face in piece for vert in face.verts])
    return np.ptp(points, axis=0).max()


def middle_of(piece):
    points = np.array([vert.co for face in piece for vert in face.verts])
    return (points.min(axis=0) + points.max(axis=0)) / 2


def within(point, box):
    return all(low <= value <= high for low, value, high in zip(box[:3], point, box[3:]))


def pieces_at(mesh, box):
    """Lists the pieces whose middle is in a box: x, y and z of one corner, then of the other."""
    found = [piece for piece in find_parts(mesh) if within(middle_of(piece), box)]
    if not found:
        raise Rejected(f"no piece has its middle in the box {box}")
    return found


class Changes:
    """Changes the shape as the recipe asks, and remembers the part and the colour of each face."""

    def __init__(self, mesh, recipe, lab, swatches):
        self.mesh, self.recipe, self.lab, self.swatches = mesh, recipe, lab, swatches
        self.colours = list(swatches)
        self.names = ["frame"] + [part["name"] for part in recipe["parts"]]
        new = mesh.faces.layers.int.new
        self.flat, self.colour, self.part = new("flat"), new("colour"), new("part")
        self.uv, self.turns_at = mesh.loops.layers.uv.active, {}

    def apply(self):
        self.delete_scraps(self.recipe.get("scraps", 0))
        for box in self.recipe.get("delete", []):
            self.delete(pieces_at(self.mesh, box))
        for cut in self.recipe.get("cuts", []):
            self.cut(**cut)
        for coat in self.recipe.get("paint", []):
            for face in (face for piece in pieces_at(self.mesh, coat["at"]) for face in piece):
                face[self.colour] = self.colours.index(coat["colour"]) + 1
        for wheel in self.recipe.get("wheels", []):
            self.round_wheel(**wheel)
        for block in self.recipe.get("blocks", []):
            self.add_block(**block)
        self.close_holes()
        self.name_parts()

    def delete_scraps(self, limit):
        """Deletes the open pieces of a few triangles that the 3D model left between its parts."""
        is_open = lambda piece: any(len(edge.link_faces) == 1 for face in piece for edge in face.edges)
        self.delete([piece for piece in find_parts(self.mesh) if len(piece) <= limit and is_open(piece)])

    def delete(self, pieces):
        bmesh.ops.delete(self.mesh, geom=[face for piece in pieces for face in piece], context="FACES")

    def cut(self, at, colours=None, faces=None, colour=None):
        """Cuts pieces where two colours meet, or cuts the faces in a box away and colours them."""
        for piece in pieces_at(self.mesh, at):
            if faces:
                chosen = {face: colour if within(face.calc_center_median(), faces) else None for face in piece}
            else:
                chosen = {face: self.nearest(side_colour([face], self.uv, self.lab), colours) for face in piece}
                smooth(chosen)
            for face, name in chosen.items():
                if name:
                    face[self.colour] = self.colours.index(name) + 1
            # Dictionaries keep their order, so the same input gives the same bytes. Sets do not.
            edges = dict.fromkeys(edge for face in piece for edge in face.edges)
            seams = [e for e in edges if len({chosen[f] for f in e.link_faces}) > 1]
            bmesh.ops.split_edges(self.mesh, edges=seams)

    def nearest(self, colour, names):
        return min(names, key=lambda name: np.linalg.norm(colour - self.swatches[name]))

    def round_wheel(self, at, sides, tyre, rim, name):
        """Replaces a tyre by a rounder one and its rim. Each profile lists radius and side."""
        old = max(pieces_at(self.mesh, at), key=lambda piece: sum(face.calc_area() for face in piece))
        axle = middle_of(old)
        self.delete([old])
        for profile, colour, part in ((tyre, "charcoal", f"tyre_{name}"), (rim, "sheet_metal", f"wheel_{name}")):
            turns = [2 * np.pi * step / sides - np.pi / 2 for step in range(sides)]
            rings = [
                [self.mesh.verts.new(axle + [r * np.cos(turn), side, r * np.sin(turn)]) for r, side in profile]
                for turn in turns
            ]
            around = [(ring, rings[(i + 1) % sides]) for i, ring in enumerate(rings)]
            quads = [
                (one[j], one[(j + 1) % len(profile)], two[(j + 1) % len(profile)], two[j])
                for one, two in around
                for j in range(len(profile))
            ]
            self.add([self.mesh.faces.new(quad) for quad in quads], colour, part)
            self.turns_at[part] = axle

    def add_block(self, box, colour, part):
        """Adds a box inside a part that lets the light through."""
        low, high = np.array(box[:3]), np.array(box[3:])
        shape = bmesh.ops.create_cube(self.mesh, matrix=Matrix.LocRotScale((low + high) / 2, None, high - low))
        self.add(list(dict.fromkeys(face for vert in shape["verts"] for face in vert.link_faces)), colour, part)

    def add(self, faces, colour, part=None):
        """Triangulates the faces of a new piece, and gives them one flat colour."""
        bmesh.ops.recalc_face_normals(self.mesh, faces=faces)
        self.paint_flat(bmesh.ops.triangulate(self.mesh, faces=faces)["faces"], colour, part)

    def paint_flat(self, faces, colour, part=None):
        """Gives new triangles a colour. They share one small triangle of the texture for each colour."""
        for face in faces:
            face[self.flat], face[self.colour] = 1, self.colours.index(colour) + 1
            if part:
                face[self.part] = self.names.index(part)
            for loop, (x, y) in zip(face.loops, ((0, 0), (1, 0), (0, 1))):
                loop[self.uv].uv = 2 + face[self.colour] + x / 64, y / 64

    def close_holes(self):
        """Closes each hole with a flat cone, whose tip is just inside the piece."""
        # An edge of three faces joins pieces that only touch.
        bmesh.ops.split_edges(self.mesh, edges=[edge for edge in self.mesh.edges if len(edge.link_faces) > 2])
        self.delete_scraps(2)
        bmesh.ops.delete(self.mesh, geom=[vert for vert in self.mesh.verts if not vert.link_faces], context="VERTS")
        self.mesh.normal_update()
        colours = {}
        for piece in find_parts(self.mesh):
            if any(len(edge.link_faces) == 1 for face in piece for edge in face.edges):
                colours |= dict.fromkeys(piece, self.vote(piece))
        for hole in find_holes(self.mesh):
            faces = [loop.face for loop in hole]
            inside = -sum((face.normal for face in faces), Vector()).normalized() * LID_DEPTH
            tip = self.mesh.verts.new(sum((loop.vert.co for loop in hole), Vector()) / len(hole) + inside)
            lid = [self.mesh.faces.new((loop.link_loop_next.vert, loop.vert, tip)) for loop in hole]
            self.paint_flat(lid, colours[faces[0]])

    def vote(self, piece):
        """Returns the palette colour of a piece: the nearest for most of its surface."""
        forced = {face[self.colour] for face in piece if face[self.colour]}
        if forced:
            return self.colours[max(forced) - 1]
        return choose_colour([f for f in piece if not f[self.flat]], self.uv, self.lab, self.expected())

    def expected(self):
        return {name: self.swatches[name] for name in self.recipe["colours"]}

    def name_parts(self):
        """Gives each piece the first part that has its middle in a box. The others are the frame."""
        found = Counter()
        for piece in find_parts(self.mesh):
            middle, given = middle_of(piece), max(face[self.part] for face in piece)
            matches = (i for i, part in enumerate(self.recipe["parts"], 1) if any(within(middle, b) for b in part.get("at", [])))
            chosen = given or next(matches, 0)
            found[chosen] += 1
            for face in piece:
                face[self.part] = chosen
        missing = [name for i, name in enumerate(self.names) if not found[i]]
        if missing:
            raise Rejected(f"no piece belongs to {', '.join(missing)}")


def find_holes(mesh):
    """Lists the holes. Each one is the loops around it, and passes once by each vertex."""
    after = defaultdict(list)
    for edge in mesh.edges:
        if len(edge.link_faces) == 1:
            after[edge.link_loops[0].vert].append(edge.link_loops[0])
    holes = []
    while start := next((vert for vert in mesh.verts if after.get(vert)), None):
        path, here = [], start
        while after[here]:
            path.append(after[here].pop())
            here = path[-1].link_loop_next.vert
            closed = next((i for i, loop in enumerate(path) if loop.vert is here), None)
            if closed is not None:
                holes.append(path[closed:])
                del path[closed:]
        if path:
            raise Rejected("a hole does not close")
    return holes


def smooth(chosen):
    """Gives a face the colour of most of its neighbours, so a shadow does not become a part."""
    for _ in range(8):
        for face in list(chosen):
            around = Counter(chosen[f] for edge in face.edges for f in edge.link_faces if f is not face and f in chosen)
            colour, count = around.most_common(1)[0] if around else (chosen[face], 0)
            if count >= 2:
                chosen[face] = colour


def choose_colour(part, uv, lab, swatches):
    """Returns the colour that is nearest for most of the surface of a part."""
    votes = defaultdict(float)
    for side in find_sides(part):
        colour = side_colour(side, uv, lab)
        nearest = min(swatches, key=lambda name: np.linalg.norm(colour - swatches[name]))
        votes[nearest] += sum(face.calc_area() for face in side)
    return max(votes, key=votes.get)


def split(thing, changes):
    """Makes one object for each part. Its origin is where the part turns, and `axis` is up."""
    root = bpy.data.objects.new(thing.name, None)
    bpy.context.collection.objects.link(root)
    objects, places = {}, {None: Matrix()}
    parts = [{"name": "frame"}, *changes.recipe["parts"]]
    for index, part in enumerate(parts):
        up = Vector(part.get("axis", (0, 0, 1))).normalized()
        # From the vertical, so a part with no `axis` keeps the directions of the whole mesh.
        place = Matrix.Translation(part.get("turns_at", changes.turns_at.get(part["name"], (0, 0, 0)))) @ Vector((0, 0, 1)).rotation_difference(up).to_matrix().to_4x4()
        mesh = changes.mesh.copy()
        layer = mesh.faces.layers.int["part"]
        bmesh.ops.delete(mesh, geom=[face for face in mesh.faces if face[layer] != index], context="FACES")
        mesh.transform(place.inverted())
        for name in ("flat", "colour", "part"):
            mesh.faces.layers.int.remove(mesh.faces.layers.int[name])
        data = bpy.data.meshes.new(part["name"])
        mesh.to_mesh(data)
        mesh.free()
        data.materials.append(thing.data.materials[0])
        objects[part["name"]] = bpy.data.objects.new(part["name"], data)
        places[part["name"]] = place
        bpy.context.collection.objects.link(objects[part["name"]])
    for part in parts:
        parent = part.get("parent")
        objects[part["name"]].parent = objects[parent] if parent else root
        objects[part["name"]].matrix_local = places[parent].inverted() @ places[part["name"]]
    bpy.data.objects.remove(thing)
    return root


def light_copy(target):
    """The same mesh with fewer triangles, for the slowest phones."""
    return target.with_name(f"{target.stem}-light.glb")


def plain_faces(mesh, uv, lab):
    """Where each face lies and the point of the texture it shows, or None if a face shows more than one colour."""
    height, width = lab.shape[:2]
    spots = []
    for face in mesh.faces:
        corners = [loop[uv].uv for loop in face.loops]
        middle = sum(corners, Vector((0, 0))) / len(corners)
        seen = [lab[min(int(v * height), height - 1), min(int(u * width), width - 1)] for u, v in (*(corner.lerp(middle, 0.1) for corner in corners), middle)]
        if np.ptp(seen, axis=0).max() > SAME_COLOUR:
            return None
        spots.append(middle)
    return BVHTree.FromBMesh(mesh), spots


def show_one_colour(data, plain):
    """Gives each face the colour that the whole mesh shows at most of its points. A face that joins two squares would show all between them."""
    tree, spots = plain
    uv = data.uv_layers[0].data
    for face in data.polygons:
        near = [face.center, *(face.center.lerp(data.vertices[index].co, 0.7) for index in face.vertices)]
        spot = Counter(tuple(spots[tree.find_nearest(point)[2]]) for point in near).most_common(1)[0][0]
        for loop in face.loop_indices:
            uv[loop].uv = spot


def drop_smallest(mesh, most):
    """Removes the smallest simple parts, such as leaves and letters, until the light copy can fit. Nobody sees them from far."""
    parts = find_parts(mesh)
    simple = sorted((part for part in parts if len(part) <= SIMPLE), key=lambda part: sum(face.calc_area() for face in part))
    room = most - KEPT * sum(len(part) for part in parts if len(part) > SIMPLE)
    over = sum(map(len, simple)) - room
    gone = []
    for part in simple:
        if over <= 0:
            break
        over -= len(part)
        gone += part
    bmesh.ops.delete(mesh, geom=gone, context="FACES")


def save_light(data, target, most, scraps=0, plain=None):
    """Writes one object of at most this many triangles. It has no texture: that of the whole mesh fits it.

    It loses the pieces that are shorter than `scraps` metres, whichever way they lie.
    """
    mesh = bmesh.new()
    mesh.from_mesh(data)
    # The file has a point for each side of a seam. Apart, they would open when their triangles go.
    bmesh.ops.remove_doubles(mesh, verts=mesh.verts, dist=1e-5)
    bmesh.ops.triangulate(mesh, faces=mesh.faces)
    small = [part for part in find_parts(mesh) if longest_side(part) < scraps]
    bmesh.ops.delete(mesh, geom=[face for part in small for face in part], context="FACES")
    if plain:
        drop_smallest(mesh, most)
    before = len(mesh.faces)
    if not before:
        raise Rejected(f"the light copy has no piece of {scraps} m or more")
    mesh.verts.index_update()
    rich = {vert.index for part in find_parts(mesh) if len(part) > SIMPLE for face in part for vert in face.verts}
    mesh.to_mesh(data)
    mesh.free()
    thing = bpy.data.objects.new(light_copy(target).stem, data)
    for other in list(bpy.context.scene.objects):
        bpy.data.objects.remove(other)
    bpy.context.collection.objects.link(thing)
    bpy.context.view_layer.objects.active = thing
    thing.select_set(True)
    # A board that loses a triangle is gone, and what it carries floats.
    thing.vertex_groups.new(name="rich").add(sorted(rich), 1, "REPLACE")
    fewer = thing.modifiers.new("Fewer", "DECIMATE")
    fewer.vertex_group = "rich"
    fewer.ratio = min(most / before, 1)
    fewer.use_collapse_triangulate = True
    bpy.ops.object.modifier_apply(modifier=fewer.name)
    # Welding can leave two triangles on the same points.
    data.validate()
    if plain:
        show_one_colour(data, plain)
    left = len(data.polygons)
    if left > most:
        raise Rejected(f"the light copy still has {left} triangles, over {most}")
    bpy.ops.export_scene.gltf(filepath=str(light_copy(target)), export_format="GLB", export_animations=False, export_image_format="NONE")
    return left


def clean(source, target, recipe, expected, palette):
    width = recipe.get("texture", TEXTURE_SIZE)
    if width not in (64, 128, 256, 512, TEXTURE_LIMIT):
        raise Rejected(f"a texture of {width} pixels: it must be a power of two from 64 to {TEXTURE_LIMIT}")
    thing, mesh = load(source)
    size = resize(mesh, recipe["length_m"])
    uv = mesh.loops.layers.uv.active
    images = [n.image for n in thing.data.materials[0].node_tree.nodes if n.type == "TEX_IMAGE" and n.image]
    if uv is None or len(images) != 1:
        raise Rejected("expected one texture")
    if any(not 0 <= value <= 1 for face in mesh.faces for loop in face.loops for value in loop[uv].uv):
        raise Rejected("the texture repeats, which this script does not support")
    pixels = np.empty(len(images[0].pixels), np.float32)
    images[0].pixels.foreach_get(pixels)
    lab = to_lab(pixels.reshape(images[0].size[1], images[0].size[0], -1)[..., :3].astype(float))
    mesh.normal_update()

    swatches = {name: to_lab(hex_to_srgb(colour)) for name, colour in palette.items()}
    changes = Changes(mesh, recipe | {"colours": expected}, lab, swatches) if "parts" in recipe else None
    if changes:
        changes.apply()
    triangles = check_shape(mesh, recipe["triangles"])

    if recipe.get("keep_colours", False):
        coats = read_coats(source, recipe.get("coats", []))
        count, (original, embedded, coats) = len(find_parts(mesh)), keep_colours(mesh, uv, lab, width, coats)
    else:
        coats = recipe.get("coats", {})
        check_coats(coats, changes, swatches)
        count, (original, embedded, coats) = use_palette(mesh, lab, changes, swatches, expected, width, coats)

    if recipe.get("round", False):
        round_off(mesh)
    uv = mesh.loops.layers.uv[0]
    span = texture_span(mesh, uv)
    mesh.to_mesh(thing.data)
    light = thing.data.copy() if "light" in recipe else None
    plain = plain_faces(mesh, uv, lab) if light and recipe.get("keep_colours", False) else None
    set_texture(thing, embedded)
    whole = split(thing, changes) if changes else thing
    # The game reads it to choose the size that it streams.
    whole["texture_span_m"] = span
    target.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(target), export_format="GLB", export_animations=False, export_extras=True)
    save_original(target.with_suffix(".png"), original)
    for name, (coat, small) in coats.items():
        save_original(coat_file(target, name), coat)
        save_small(coat_file(target, f"{name}-small"), small)
    if light:
        triangles = f"{triangles} and {save_light(light, target, recipe['light'], recipe.get('light_scraps', 0), plain)}"
    sides = " x ".join(f"{side:.2f}" for side in size)
    return f"{triangles} triangles, {count} parts, {sides} m, {target.stat().st_size} bytes, texture over {span} m"


def coat_file(model, coat):
    """The other texture of a model: beside its source, or beside its clean mesh."""
    return model.with_name(f"{model.stem}-{coat}.png")


def read_coats(source, names):
    """Reads the coats of a mesh that keeps its colours. Each is a texture with the layout of the GLB."""
    if not isinstance(names, list):
        raise Rejected("a recipe that keeps the colours has a list of coats, one file for each")
    coats = {}
    for name in names:
        path = coat_file(source, name)
        if not path.exists():
            raise Rejected(f"the coat {name} has no file {path.name}")
        image = bpy.data.images.load(str(path))
        if tuple(image.size) != (ORIGINAL_SIZE, ORIGINAL_SIZE):
            raise Rejected(f"the coat {name} must have {ORIGINAL_SIZE} pixels")
        pixels = np.empty(len(image.pixels), np.float32)
        image.pixels.foreach_get(pixels)
        coats[name] = to_lab(pixels.reshape(ORIGINAL_SIZE, ORIGINAL_SIZE, -1)[..., :3].astype(float))
        bpy.data.images.remove(image)
    return coats


def check_coats(coats, changes, swatches):
    """Fails when a coat of palette colours names a part or a colour that does not exist."""
    if not isinstance(coats, dict):
        raise Rejected("only a recipe that keeps the colours can have coats in files")
    for coat, colours in coats.items():
        for part, colour in colours.items():
            if not changes or part not in changes.names:
                raise Rejected(f"the coat {coat} paints {part}, which is not a part")
            if colour not in swatches:
                raise Rejected(f"the coat {coat} has the colour {colour}, which is not in the palette")


def keep_colours(mesh, uv, lab, width, coats):
    """Keeps the texture and its layout: the original, the texture of the GLB, and the coats."""
    if lab.shape[:2] != (ORIGINAL_SIZE, ORIGINAL_SIZE):
        raise Rejected(f"expected one texture of {ORIGINAL_SIZE} pixels")
    flat = mesh.faces.layers.int.get("flat")
    if any(is_flat(face, flat) for face in mesh.faces):
        raise Rejected("a recipe that keeps the colours cannot add faces: the texture has nothing for them")
    known = covered_texels(mesh, uv)

    def both(lab):
        return to_srgb(spread(lab, known)), to_srgb(spread(*shrink(lab, known, width)))

    return *both(lab), {name: both(coat) for name, coat in coats.items()}


def use_palette(mesh, lab, changes, swatches, expected, width, coats):
    """Gives each part one palette colour: how many parts, the original, the texture of the GLB, and the coats."""
    before = mesh.loops.layers.uv.new("before")
    before.copy_from(mesh.loops.layers.uv[0])
    mesh.normal_update()
    parts, flat = find_parts(mesh), mesh.faces.layers.int.get("flat")
    if changes:
        changes.uv = before
        changes.flat, changes.colour = flat, mesh.faces.layers.int["colour"]
        chosen = [changes.vote(part) for part in parts]
    else:
        chosen = [choose_colour(part, before, lab, {name: swatches[name] for name in expected}) for part in parts]
    layer = mesh.faces.layers.int.get("part")
    looks = {coat: [new.get(changes.names[part[0][layer]], name) for part, name in zip(parts, chosen)] for coat, new in coats.items()}
    # Pieces that share a colour in one coat only need the wide gutter too.
    before, uv = pack(mesh, parts, list(zip(chosen, *looks.values())) if looks else chosen, width)

    def painted(chosen, plain=()):
        """Returns the original, the texture of the GLB, and the parts whose colour is wrong in one of them."""
        colours = [swatches[name] for name in chosen]
        whole = paint(parts, before, uv, lab, colours, flat, plain)
        final = [to_srgb(spread(*whole)), to_srgb(spread(*shrink(*whole, width)))]
        wrong = []
        for result in map(to_lab, final):
            sides = ((side, part, name, colour) for part, name, colour in zip(parts, chosen, colours) for side in find_sides(part))
            distances = [(np.linalg.norm(side_colour(side, uv, result) - colour), part, name) for side, part, name, colour in sides]
            wrong += [off for off in distances if off[0] > COLOUR_LIMIT]
        return final, wrong

    def finished(chosen):
        final, wrong = painted(chosen)
        if wrong and changes:
            # These parts are too small to show their grain: a few texels would change their colour.
            final, wrong = painted(chosen, {face for _, part, _ in wrong for face in part})
        if wrong:
            distance, _, name = wrong[0]
            raise Rejected(f"a side is {distance:.1f} away from {name}, over the limit of {COLOUR_LIMIT}")
        return final

    original, embedded = finished(chosen)
    painted_coats = {coat: finished(look) for coat, look in looks.items()}
    mesh.loops.layers.uv.remove(before)
    return len(parts), (original, embedded, painted_coats)


def remove(files):
    for file in files:
        file.unlink(missing_ok=True)


def main():
    options = argparse.ArgumentParser()
    options.add_argument("--root", type=Path, default=Path(__file__).parent.parent)
    options = options.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])

    def read(path):
        try:
            return tomllib.loads((options.root / path).read_text())
        except FileNotFoundError:
            raise FileNotFoundError(f"{path} not found") from None

    palette = read("style/palette.toml")["colours"]
    characters = {path.stem for path in (options.root / "recipes/meshes").glob("*.toml") if "height_m" in tomllib.loads(path.read_text())}
    sources = [path for path in sorted((options.root / "models").glob("*.glb")) if path.stem not in characters]
    failures = 0
    for source in sources:
        target = options.root / "models/clean" / source.name
        files = [target, light_copy(target), target.with_suffix(".png")]
        remove(files)
        try:
            recipe = read(f"recipes/meshes/{source.stem}.toml")
            for coat in recipe.get("coats", []):
                if coat_file(source, coat).with_suffix(".glb").exists():
                    raise Rejected(f"the coat {coat} has the name of the model {source.stem}-{coat}")
                files.append(coat_file(target, coat))
            remove(files)
            expected = read(f"recipes/concepts/{source.stem}.toml")["colours"]
            print(f"{source.name}: {clean(source, target, recipe, expected, palette)}")
        except (Rejected, FileNotFoundError, KeyError, RuntimeError) as error:
            failures += 1
            # The light copy can fail after the others are written.
            remove(files)
            reason = f"the recipe has no {error}" if isinstance(error, KeyError) else error
            print(f"{source.name}: FAILED: {reason}")
    print(f"clean-meshes: {len(sources)} mesh(es), {failures} problem(s)")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
