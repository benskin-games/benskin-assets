"""Hair with volume, and earrings, for the fine copy of a person.

The picture of a person shows the hair as a smooth cap. This covers the cap with small coils. They take the
colour of the cap below them, so every coat fits.
"""

import bpy
import numpy as np
from mathutils import Matrix, Vector

from mesh_tools.colours import to_srgb
from mesh_tools.shape import Rejected

HEAD = "mixamorig:Head"
# For each cut: how far apart the coils are, and how high they stand, in metres.
CUTS = {"short": (0.0085, 0.005), "coils": (0.0095, 0.010), "afro": (0.0125, 0.020)}
# The face is in front, in shares of the depth of the head, and below the brow, in shares of its height.
FRONT, BROW = 0.42, 0.62
# The hair fades out over this distance from its edge, in metres.
FADE = 0.014
SIDES = 5
# How many places compete for one coil.
TRIES = 9
# An ear reaches this far from its outermost place, in metres.
EAR = 0.012
# Gold, as linear red, green and blue.
GOLD = (0.62, 0.36, 0.07)
# The foot of a coil gets less light than its tip.
SHADE = 0.42
COLOUR = "Col"


def head_faces(body):
    """The triangles of the head and their areas."""
    mesh = body.data
    group = body.vertex_groups[HEAD].index
    on_the_head = [any(it.group == group and it.weight > 0.4 for it in vert.groups) for vert in mesh.vertices]
    faces = [face for face in mesh.polygons if all(on_the_head[vert] for vert in face.vertices)]
    return faces, np.array([face.area for face in faces])


def to_linear(lab):
    """Close enough to the curve of sRGB for a tint."""
    return np.maximum(to_srgb(lab), 0.02) ** 2.2


def colour_at(uv, lab):
    height, width = lab.shape[:2]
    at = np.clip((uv * (width, height)).astype(int), 0, (width - 1, height - 1))
    return lab[at[:, 1], at[:, 0]]


class Head:
    """Many points on the skin of a head: where they are, what they look like, and which are hair."""

    def __init__(self, body, lab, gap):
        mesh = body.data
        faces, areas = head_faces(body)
        layer = mesh.uv_layers.active.data
        random = np.random.default_rng(0)
        picked = random.choice(len(faces), int(TRIES * areas.sum() / gap**2), p=areas / areas.sum())
        # A place anywhere on a triangle, as shares of its three corners.
        one, two = np.sqrt(random.random(len(picked))), random.random(len(picked))
        shares = np.stack([1 - one, one * (1 - two), one * two], axis=1)[:, :, None]
        loops = np.array([face.loop_indices for face in faces])[picked]
        verts = np.array([face.vertices for face in faces])[picked]
        self.places = (np.array([vert.co for vert in mesh.vertices])[verts] * shares).sum(axis=1)
        self.normals = (np.array([vert.normal for vert in mesh.vertices])[verts] * shares).sum(axis=1)
        self.uv = (np.array([it.uv for it in layer])[loops] * shares).sum(axis=1)
        self.points = verts[np.arange(len(verts)), shares[:, :, 0].argmax(axis=1)]
        self.colours = colour_at(self.uv, lab)
        low, high = self.places.min(axis=0), self.places.max(axis=0)
        self.share = (self.places - low) / (high - low)
        cheeks = (self.share[:, 1] < 0.25) & (self.share[:, 2] > 0.3) & (self.share[:, 2] < 0.5)
        self.skin = np.median(self.colours[cheeks], axis=0)

    def hair(self):
        """What has the colour of the crown and not that of the cheeks, outside the face."""
        crown = np.median(self.colours[self.share[:, 2] > 0.93], axis=0)
        # The shade of the folds lies on the picture, so black hair can be darker than the crown.
        away = self.colours - crown
        away[:, 0] += np.maximum(-away[:, 0], 0) * (crown[0] < self.skin[0])
        found = np.linalg.norm(away, axis=1) < 0.8 * np.linalg.norm(self.colours - self.skin, axis=1)
        found &= ~((self.share[:, 1] < FRONT) & (self.share[:, 2] < BROW)) & (self.share[:, 2] > 0.25)
        if found.mean() < 0.1:
            raise Rejected("the head has no hair of one colour")
        return found

    def lobe(self, side):
        """The lowest place of an ear: the skin that is farthest to the side, between the face and the neck."""
        skin = np.linalg.norm(self.colours - self.skin, axis=1) < 14
        skin &= (self.share[:, 2] > 0.2) & (self.share[:, 2] < 0.65) & (self.share[:, 1] > 0.3) & (self.share[:, 1] < 0.8)
        places = self.places[skin & (self.places[:, 0] * side > 0)]
        out = places[:, 0] * side
        ear = places[out > out.max() - EAR]
        ear = ear[ear[:, 2] < ear[:, 2].min() + 0.006]
        return ear.mean(axis=0)


def scatter(places, wanted, gap):
    """Picks places that lie at least this far apart."""
    taken, cells = [], {}
    near = [(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1)]
    for number in np.flatnonzero(wanted).tolist():
        cell = np.floor(places[number] / gap).astype(int)
        around = [other for step in near for other in cells.get(tuple(cell + step), ())]
        if not around or np.linalg.norm(places[around] - places[number], axis=1).min() >= gap:
            cells.setdefault(tuple(cell), []).append(number)
            taken.append(number)
    return taken


def ring(up, radius, sides):
    return [Vector((radius * np.cos(angle), radius * np.sin(angle), up)) for angle in np.arange(sides) * 2 * np.pi / sides]


def tube(rings, sides, is_closed=False):
    """The triangles between rings of corners that follow each other."""
    faces = []
    for number in range(rings if is_closed else rings - 1):
        for one in range(sides):
            below, above = number * sides, (number + 1) % rings * sides
            other = (one + 1) % sides
            faces += [(below + one, below + other, above + other), (below + one, above + other, above + one)]
    return faces


def coil(place, normal, wide, high, random):
    """One coil: a short bead that leans a little. Returns its corners, its triangles and its shades."""
    lean = Vector(normal + random.normal(0, 0.22, 3)).normalized()
    turn = lean.to_track_quat("Z", "Y").to_matrix() @ Matrix.Rotation(random.uniform(0, 6.3), 3, "Z")
    # Only a high coil shows that it is round from the side.
    rings = [(-0.25, 0.50, SHADE), (0.55, 0.56, 0.85)] if high < 0.008 else [(-0.2, 0.42, SHADE), (0.4, 0.58, 0.7), (0.8, 0.42, 0.95)]
    points = [point for up, radius, _ in rings for point in ring(up * high, radius * wide, SIDES)]
    last = len(points) - SIDES
    faces = tube(len(rings), SIDES) + [(last + one, last + (one + 1) % SIDES, len(points)) for one in range(SIDES)]
    points.append(Vector((0, 0, high)))
    return [Vector(place) + turn @ point for point in points], faces, [shade for *_, shade in rings for _ in range(SIDES)] + [1.0]


def coils(body, lab, cut):
    """The corners, the triangles, the shades and the places in the picture of all coils, and the points they grow from."""
    gap, high = CUTS[cut]
    random = np.random.default_rng(0)
    head = Head(body, lab, gap)
    hair = head.hair()
    bare = head.places[~hair]
    corners, triangles, shades, places, roots = [], [], [], [], []
    for number in scatter(head.places, hair, gap):
        edge = np.linalg.norm(bare - head.places[number], axis=1).min()
        size = min(1, 0.35 + 0.65 * edge / FADE) * random.uniform(0.8, 1.15)
        points, faces, light = coil(head.places[number], head.normals[number], 1.62 * gap * min(size + 0.25, 1.1), high * size, random)
        triangles += [tuple(corner + len(corners) for corner in it) for it in faces]
        corners += points
        shades += light
        places += [head.uv[number]] * len(points)
        roots += [int(head.points[number])] * len(points)
    return corners, triangles, np.repeat(np.array(shades)[:, None], 3, axis=1), places, roots


def hoop(size):
    """A ring that hangs from its highest place."""
    around, thick = 14, 5
    points = []
    for angle in np.arange(around) * 2 * np.pi / around:
        turn = Matrix.Rotation(angle, 3, "X")
        points += [turn @ (Vector((0, 0, size)) + Vector((0.0016 * np.cos(it), 0, 0.0016 * np.sin(it)))) - Vector((0, 0, size)) for it in np.arange(thick) * 2 * np.pi / thick]
    return points, tube(around, thick, is_closed=True)


def ball(size, long=1.0):
    """A bead that hangs from its highest place."""
    sides, rings = 7, 5
    points = []
    for number in range(rings):
        angle = np.pi * number / (rings - 1)
        points += ring(size * long * (np.cos(angle) - 1), size * max(np.sin(angle), 0.05), sides)
    return points, [face[::-1] for face in tube(rings, sides)]


EARRINGS = {"hoops": lambda: hoop(0.014), "large-hoops": lambda: hoop(0.022), "drops": lambda: ball(0.0045, 2.6), "studs": lambda: ball(0.0038)}


def add_earrings(body, lab, kind):
    """Hangs a pair of earrings on the ears. They are golden on every coat: the white of the eyes stays the same."""
    if kind not in EARRINGS:
        raise Rejected(f"no earrings are called {kind}: choose {', '.join(EARRINGS)}")
    head = Head(body, lab, 0.004)
    eyes = (head.share[:, 1] < 0.35) & (head.share[:, 2] > 0.35) & (head.share[:, 2] < 0.65)
    white = np.flatnonzero(eyes)[np.argmax(head.colours[eyes, 0] - np.abs(head.colours[eyes, 1:]).sum(axis=1))]
    tint = np.clip(np.array(GOLD) / to_linear(head.colours[white]), 0, 1)
    corners, triangles = [], []
    for side in (1, -1):
        points, faces = EARRINGS[kind]()
        lobe = Vector(head.lobe(side)) + Vector((side * 0.001, 0, 0.002))
        triangles += [tuple(corner + len(corners) for corner in it) for it in faces]
        corners += [lobe + point for point in points]
    put_on(body, corners, triangles, np.repeat(tint[None], len(corners), axis=0), [head.uv[white]] * len(corners))
    return len(triangles)


def add_hair(body, lab, cut):
    """Puts coils on the head. Returns how many triangles they have."""
    if cut not in CUTS:
        raise Rejected(f"no hair is called {cut}: choose {', '.join(CUTS)}")
    corners, triangles, shades, places, roots = coils(body, lab, cut)
    put_on(body, corners, triangles, shades, places, roots)
    return len(triangles)


def put_on(body, corners, triangles, shades, places, roots=None):
    """Adds a shape to the body. It follows the bones of the points that it grows from, or the head."""
    mesh = bpy.data.meshes.new("more")
    mesh.from_pydata(corners, [], triangles)
    mesh.shade_smooth()
    verts = [loop.vertex_index for loop in mesh.loops]
    layer = mesh.uv_layers.new(name=body.data.uv_layers.active.name).data
    layer.foreach_set("uv", np.array(places, np.float32)[verts].ravel())
    shade = np.ones((len(verts), 4), np.float32)
    shade[:, :3] = shades[verts]
    join(body, mesh, shade, roots)


def join(body, mesh, shade, roots):
    """Joins a mesh to the body, with its own shades. The rest of the body is white."""
    for its, colours in ((body.data, None), (mesh, shade)):
        layer = its.color_attributes.get(COLOUR) or its.color_attributes.new(COLOUR, "FLOAT_COLOR", "CORNER")
        if colours is not None:
            layer.data.foreach_set("color", colours.ravel())
        elif not body.get("shaded"):
            layer.data.foreach_set("color", np.ones(4 * len(layer.data), np.float32))
            body["shaded"] = True
        its.color_attributes.active_color = layer
    for material in body.data.materials:
        mesh.materials.append(material)
    thing = bpy.data.objects.new("more", mesh)
    bpy.context.scene.collection.objects.link(thing)
    thing.matrix_world = body.matrix_world
    names = [group.name for group in body.vertex_groups]
    for vert in range(len(mesh.vertices)):
        root = [(names[it.group], it.weight) for it in body.data.vertices[roots[vert]].groups] if roots else [(HEAD, 1)]
        for name, weight in root:
            (thing.vertex_groups.get(name) or thing.vertex_groups.new(name=name)).add([vert], weight, "REPLACE")
    bpy.ops.object.select_all(action="DESELECT")
    thing.select_set(True)
    body.select_set(True)
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.join()
