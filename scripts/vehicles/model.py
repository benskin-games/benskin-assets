"""One vehicle while it is built: round skins with windows cut into them, and small things drawn with the kit of the bike."""

import math

import bmesh
import bpy
import numpy as np
from bike.kit import Kit
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from vehicles.forms import grown, moved, prism

# What a skin is made of, by number. The painter gives each its colours.
KINDS = ("paint", "glass", "rubber", "plastic", "lamp", "orange", "red", "metal", "dark", "plate", "cloth", "soil", "wood", "inner")
# These show one plain colour: nobody paints them, and other skins would cover them on the pictures.
PLAIN = {"dark": ("charcoal", 0.55), "inner": ("paint", 0.72)}
# The parts that shine at night, with the names that the player's bike uses.
HEADLAMP, TAIL_LAMP = "headlamp_glass", "tail_lamp"
# An edge that turns less than this looks round.
ROUND = math.radians(40)
# The plain model goes without the triangles that move its skin by less than this, in metres. Its light and its
# picture come from the whole skin. It finds the fewest triangles in so many tries.
NEAR, TRIES = 0.003, 8


class Skin:
    """A large round shell of one group, which has its own pictures from five sides."""

    def __init__(self, mesh, group, kind="paint"):
        self.whole, self.group, self.kind = mesh, group, KINDS.index(kind)
        self.mesh = mesh.copy()
        self.fill(self.mesh, self.kind)
        self.layers = []

    @staticmethod
    def fill(mesh, kind):
        for face in mesh.faces:
            face.material_index = kind


def solve(one, two, operation):
    """Joins, cuts or crosses two closed shapes. The faces keep their kinds."""
    things = []
    for mesh in (one, two):
        data = bpy.data.meshes.new("shape")
        mesh.to_mesh(data)
        for kind in KINDS:
            data.materials.append(bpy.data.materials.get(kind) or bpy.data.materials.new(kind))
        thing = bpy.data.objects.new("shape", data)
        bpy.context.collection.objects.link(thing)
        things.append(thing)
    change = things[0].modifiers.new("cut", "BOOLEAN")
    change.operation, change.solver, change.object, change.material_mode = operation, "MANIFOLD", things[1], "INDEX"
    result = bmesh.new()
    done = things[0].evaluated_get(bpy.context.evaluated_depsgraph_get())
    result.from_mesh(done.to_mesh())
    done.to_mesh_clear()
    for thing in things:
        data = thing.data
        bpy.data.objects.remove(thing)
        bpy.data.meshes.remove(data)
    if not result.faces:
        raise SystemExit(f"{operation} left nothing: the two shapes do not meet")
    return result


class Vehicle:
    """Collects the skins and the details. `detail` is 2 for the fine model, 1 for the plain one and 0 for the light copy.
    The plain one leaves out the triangles that nobody misses, except when it is `whole`."""

    def __init__(self, detail, whole=False):
        self.detail, self.whole = detail, whole
        self.kit = Kit(light=detail < 2)
        if detail == 1:
            # The kit counts for the light copy of a bike. A wheel of a car is larger and needs more sides.
            self.kit.sides = lambda count: next(few for most, few in ((6, 4), (8, 5), (14, 7), (20, 12), (24, 22), (99, 24)) if count <= most)
        self.skins = []
        # Where each wheel turns.
        self.turns = {}

    @property
    def is_fine(self):
        return self.detail == 2

    def pick(self, *values):
        """The value for the light copy, the plain model or the fine one."""
        return values[self.detail]

    def skin(self, mesh, group="body", kind="paint"):
        self.skins.append(Skin(mesh, group, kind))
        return self.skins[-1]

    def cut(self, skin, tool, kind="dark"):
        """Takes a shape out of a skin. The new faces are of this kind."""
        Skin.fill(tool, KINDS.index(kind))
        skin.mesh = solve(skin.mesh, tool, "DIFFERENCE")

    def layer(self, skin, outline, axis, span, by, kind, hole=None, always=False, part="body"):
        """A piece of the skin inside an outline, moved out or in, as glass or a lamp. `hole` leaves its middle out.
        The other models only show it on their picture, or as a shape too with `always`."""
        if not (self.is_fine or always):
            return
        shell = moved(skin.whole, by)
        Skin.fill(shell, KINDS.index(kind))
        tool = prism(outline, axis, *span)
        if hole:
            tool = solve(tool, prism(hole, axis, span[0] - 1, span[1] + 1), "DIFFERENCE")
        Skin.fill(tool, KINDS.index(kind))
        piece = solve(shell, tool, "INTERSECT")
        if axis == "x" and kind in ("glass", "rubber"):
            # A window in front or behind also meets the sides, where the skin bends. Nothing of it belongs there.
            way = 1 if sum(span) > 0 else -1
            piece.normal_update()
            bmesh.ops.delete(piece, geom=[face for face in piece.faces if face.normal.x * way < 0.2], context="FACES")
        skin.layers.append((piece, shell, part))

    def window(self, skin, outline, axis, span, seal=0.022, kind="glass", deep=0.014):
        """A pane in its rubber, a little behind the paint."""
        if not self.is_fine:
            return
        self.cut(skin, prism(outline, axis, *span), "rubber")
        inner = grown(outline, -seal)
        self.layer(skin, grown(outline, 0.002), axis, span, -deep * 0.35, "rubber", inner)
        self.layer(skin, grown(inner, 0.002), axis, span, -deep, kind)

    def lens(self, skin, outline, axis, span, kind="lamp", out=0.006, frame=0.012):
        """A lamp that follows the skin, in a dark gap. Headlamps and tail lamps are parts of their own, so that the game can light them."""
        part = {("lamp", True): HEADLAMP, ("red", False): TAIL_LAMP}.get((kind, span[1] < 0), "body")
        if not self.is_fine:
            if part != "body":
                skin.layers.append((patch(skin.whole, outline, span[1] < 0, self.pick(1, 3), KINDS.index(kind)), skin.whole, part))
            return
        if frame:
            self.cut(skin, prism(grown(outline, frame), axis, *span), "dark")
            self.layer(skin, grown(outline, frame + 0.001), axis, span, -0.02, "dark")
        self.layer(skin, outline, axis, span, out, kind, part=part)

    def groove(self, skin, outline, axis, span, wide=0.007, deep=0.010):
        """The gap around a door or a lid."""
        if not self.is_fine:
            return
        ring = solve(prism(grown(outline, wide / 2), axis, *span), prism(grown(outline, -wide / 2), axis, span[0] - 1, span[1] + 1), "DIFFERENCE")
        self.cut(skin, solve(ring, moved(skin.whole, -deep), "DIFFERENCE"))

    def both(self, act, skin, outline, span, **more):
        """Does the same on the right side and on the left one. `span` tells how far from the middle."""
        for side in (1, -1):
            act(skin, outline, "y", tuple(sorted((side * span[0], side * span[1]))), **more)

    def triangles(self):
        """Every triangle of the skins: corners, normals, kind, group and part."""
        found = []
        for skin in self.skins:
            for mesh, shell, part in [(skin.mesh, skin.whole, "body"), *skin.layers]:
                if self.detail == 1 and not self.whole:
                    mesh = fewer(mesh)
                found.append((*read(mesh, shell), skin.group, part))
        return found


def fewer(mesh):
    """The same skin with as few triangles as it can have while it stays where it was, up to `NEAR`."""
    bmesh.ops.remove_doubles(mesh, verts=mesh.verts, dist=2e-5)
    bmesh.ops.dissolve_degenerate(mesh, edges=mesh.edges, dist=2e-5)
    bmesh.ops.triangulate(mesh, faces=mesh.faces[:])
    best, low, high = mesh, 0.0, 1.0
    for _ in range(TRIES):
        share = (low + high) / 2
        tried = decimated(mesh, share)
        if apart(mesh, tried) > NEAR or apart(tried, mesh) > NEAR:
            low = share
        else:
            best, high = tried, share
    return best


def decimated(mesh, share):
    """This share of the triangles is left, the same on the left side and on the right one."""
    data = bpy.data.meshes.new("shape")
    mesh.to_mesh(data)
    for kind in KINDS:
        data.materials.append(bpy.data.materials.get(kind) or bpy.data.materials.new(kind))
    thing = bpy.data.objects.new("shape", data)
    bpy.context.collection.objects.link(thing)
    change = thing.modifiers.new("fewer", "DECIMATE")
    change.ratio, change.use_symmetry, change.symmetry_axis = share, True, "Y"
    result = bmesh.new()
    done = thing.evaluated_get(bpy.context.evaluated_depsgraph_get())
    result.from_mesh(done.to_mesh())
    done.to_mesh_clear()
    bpy.data.objects.remove(thing)
    bpy.data.meshes.remove(data)
    return result


def apart(one, two):
    """How far one mesh gets from the other. Each kind must stay on its own kind."""
    worst = 0.0
    for kind in {face.material_index for face in one.faces}:
        points, order = [], []
        for face in two.faces:
            if face.material_index == kind:
                order.append(range(len(points), len(points) + len(face.verts)))
                points += [vert.co for vert in face.verts]
        if not order:
            return math.inf
        tree = BVHTree.FromPolygons(points, order)
        for face in one.faces:
            if face.material_index == kind:
                spots = [vert.co for vert in face.verts]
                spots += [face.calc_center_median(), *(edge.verts[0].co.lerp(edge.verts[1].co, 0.5) for edge in face.edges)]
                worst = max(worst, *(tree.find_nearest(spot)[3] for spot in spots))
    return worst


def patch(shell, outline, is_front, columns, kind):
    """A thin sheet over an end of a shell, where the lamp is. It stays in front of every flat face behind it."""
    way = -1 if is_front else 1
    tree = BVHTree.FromBMesh(shell)

    def at(y, z, facing=0.35):
        place, normal, _, _ = tree.ray_cast(Vector((20 * way, y, z)), Vector((-way, 0, 0)))
        return place.x if place and abs(normal.x) > facing else None

    # The corners of the outline: near the middle and far from it, low and high.
    side = 1 if sum(y for y, _ in outline) > 0 else -1
    corners = [max(outline, key=lambda p: p[0] * side * across + p[1] * up) for across in (-1, 1) for up in (-1, 1)]

    def spot(share, up):
        near, far = (Vector(corners[i]).lerp(Vector(corners[i + 1]), up) for i in (0, 2))
        return near.lerp(far, share)

    # The part of the outline that has skin behind it, from the middle of the vehicle outwards.
    def found_by(facing):
        return [all(at(*spot(k / 40, up), facing) is not None for up in (0, 0.5, 1)) for k in range(41)]

    # The edge of a bonnet may turn away from a lamp that reaches up to it.
    facing = next((it for it in (0.35, 0.2) if True in found_by(it)), None)
    if facing is None:
        raise SystemExit("a lamp lies beside its skin")
    hits = found_by(facing)
    first = hits.index(True)
    last = next((k for k in range(first, 41) if not hits[k]), 41) - 1
    start, wide = first / 40, (last - first) / 40
    # Near the edge of the skin a ray may miss: the place beside it will do.
    places = [round((start + wide * i / columns) * 40) / 40 for i in range(columns + 1)]
    found = [[(at(*spot(share, up), facing), *spot(share, up)) for up in (0, 1)] for share in places]
    ahead = 0.0
    for i in range(columns):
        for k in range(5):
            for up in (0, 0.25, 0.5, 0.75, 1):
                share = k / 4
                flat = sum(found[i + a][b][0] * (share if a else 1 - share) * (up if b else 1 - up) for a in (0, 1) for b in (0, 1))
                behind = at(*spot(places[i] + (places[i + 1] - places[i]) * share, up), facing)
                ahead = max(ahead, (behind - flat) * way if behind is not None else 0.0)
    sheet = bmesh.new()
    rows = [[sheet.verts.new((x + way * (ahead + 0.006), y, z)) for x, y, z in line] for line in found]
    for one, two in zip(rows, rows[1:]):
        face = sheet.faces.new((one[0], two[0], two[1], one[1]))
        face.material_index = kind
        face.normal_update()
        if face.normal.x * way < 0:
            face.normal_flip()
    return sheet


def read(mesh, shell):
    """The corners, the normals and the kinds of the triangles of a mesh. Where it lies on its shell, it takes the light of the shell."""
    bmesh.ops.remove_doubles(mesh, verts=mesh.verts, dist=2e-5)
    bmesh.ops.dissolve_degenerate(mesh, edges=mesh.edges, dist=2e-5)
    bmesh.ops.triangulate(mesh, faces=mesh.faces[:])
    mesh.normal_update()
    skin = shell.copy()
    bmesh.ops.triangulate(skin, faces=skin.faces[:])
    skin.normal_update()
    skin.faces.ensure_lookup_table()
    tree = BVHTree.FromBMesh(skin)
    smooth = corner_normals(skin)
    corners, normals, kinds = [], [], []
    own = corner_normals(mesh)
    for face in mesh.faces:
        if face.calc_area() < 1e-9:
            continue
        spots = [vert.co.copy() for vert in face.verts]
        middle = face.calc_center_median()
        _, normal, _, away = tree.find_nearest(middle)
        lies_on_it = away < 1e-3 and normal.dot(face.normal) > 0.9
        found = []
        for i, spot in enumerate(spots):
            light = own[face.index][i]
            if lies_on_it:
                light = light_at(tree, smooth, skin, spot.lerp(middle, 0.02)) or light
            found.append(light)
        corners.append(spots)
        normals.append(found)
        kinds.append(face.material_index)
    return np.array(corners, np.float64), np.array(normals, np.float64), np.array(kinds)


def corner_normals(mesh):
    """The normal of each corner of each face, round over edges that turn little."""
    mesh.faces.index_update()
    found = {}
    for face in mesh.faces:
        line = []
        for loop in face.loops:
            total = Vector()
            for other in loop.vert.link_faces:
                if other.normal.dot(face.normal) > math.cos(ROUND):
                    near = next(it for it in other.loops if it.vert is loop.vert)
                    total += other.normal * near.calc_angle()
            line.append(total.normalized() if total.length > 1e-6 else face.normal.copy())
        found[face.index] = line
    return found


def light_at(tree, smooth, skin, spot):
    place, _, index, _ = tree.find_nearest(spot)
    if place is None:
        return None
    a, b, c = (vert.co for vert in skin.faces[index].verts)
    one, two, off = b - a, c - a, place - a
    aa, ab, bb, oa, ob = one.dot(one), one.dot(two), two.dot(two), off.dot(one), off.dot(two)
    under = aa * bb - ab * ab
    if abs(under) < 1e-14:
        return None
    v, w = (bb * oa - ab * ob) / under, (aa * ob - ab * oa) / under
    normals = smooth[index]
    light = normals[0] * (1 - v - w) + normals[1] * v + normals[2] * w
    return light.normalized() if light.length > 1e-6 else None


def ways(count):
    """Even directions over a ball."""
    found = []
    for i in range(count):
        up = 1 - 2 * (i + 0.5) / count
        out, turned = math.sqrt(1 - up * up), i * 2.39996
        found.append(Vector((out * math.cos(turned), out * math.sin(turned), up)))
    return found


def seen(tree, spot, normal, all_ways):
    """Whether anybody outside can see this spot."""
    start = spot + normal * 0.002
    return any(way.dot(normal) > 0.05 and tree.ray_cast(start, way, 12)[0] is None for way in all_ways)


def visible(corners, normals, tree):
    """Which triangles anybody can see from outside."""
    all_ways, keep = ways(56), np.ones(len(corners), bool)
    sizes = np.linalg.norm(corners - np.roll(corners, 1, 1), axis=-1).max(1)
    for i, spots in enumerate(corners):
        a, b, c = (Vector(spot) for spot in spots)
        normal = (b - a).cross(c - a)
        if normal.length < 1e-12:
            keep[i] = False
            continue
        normal.normalize()
        middle = (a + b + c) / 3
        places = [middle, *(middle.lerp(spot, 0.8) for spot in (a, b, c))]
        if sizes[i] > 0.12:
            places += [spot.lerp(other, share).lerp(middle, 0.06) for spot, other in ((a, b), (b, c), (c, a)) for share in (0.03, 0.27, 0.5, 0.73)]
        keep[i] = any(seen(tree, place, normal, all_ways) for place in places)
    return keep

