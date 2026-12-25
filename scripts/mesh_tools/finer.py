"""More triangles where they show: round parts get rounder, and hard edges get a bevel."""

from collections import Counter, defaultdict
from math import radians

import bmesh
import bpy
from mathutils import Vector

from mesh_tools.shape import find_parts

# Two faces of a round part turn less than this from one to the next. A small part may turn further,
# because a thin pipe has six sides.
ROUND_TURN, ROUND_TURN_SMALL = radians(50), radians(62)
# The largest face of a small part, in square metres.
SMALL_FACE = 0.02
# An edge gets a new corner when it bends at least this much, in metres and as a share of its length.
BENT, BENT_SHARE = 0.0004, 0.02
# No new corner lies further from the old edge than this share of its length.
MOST_BENT = 0.16
# How often the round parts can get rounder.
ROUNDS = 3
# A bevel is this wide at most, in metres, and takes at most this share of the shortest hard edge.
WIDEST_BEVEL, BEVEL_SHARE = 0.006, 0.25
# Nobody sees a bevel narrower than this, in metres.
NARROWEST_BEVEL = 0.0008
# A bevel is for an edge that turns at least this far.
HARD_TURN = radians(40)
# A piece that turns further than this from the face it was cut from is a crease, not a curve.
CREASE = radians(50)
# A part whose creases take a smaller share of its surface looks fine.
CREASED_SHARE = 0.02


def count(mesh):
    return sum(len(face.verts) - 2 for face in mesh.faces)


def is_round(edge):
    """Whether the light flows over this edge."""
    if len(edge.link_faces) != 2:
        return False
    small = max(face.calc_area() for face in edge.link_faces) < SMALL_FACE
    return edge.calc_face_angle(3.2) < (ROUND_TURN_SMALL if small else ROUND_TURN)


def corner_normals(faces):
    """The normal of each corner of the faces of a part: the mean of the faces around that no hard edge parts from it."""
    normals = {}
    for vert in {vert for face in faces for vert in face.verts}:
        left = set(vert.link_faces)
        while left:
            group, queue = set(), [left.pop()]
            while queue:
                face = queue.pop()
                group.add(face)
                for edge in face.edges:
                    if edge.smooth and vert in edge.verts:
                        for near in edge.link_faces:
                            if near in left:
                                left.discard(near)
                                queue.append(near)
            # A wide face counts more than the narrow one beside it, so that it stays flat.
            total = sum((face.normal * face.calc_area() for face in group), Vector())
            for face in group:
                normals[vert, face] = total.normalized() if total.length else face.normal.copy()
    return normals


def bend(edge, normals):
    """How far the middle of this edge lies from the curve through its ends."""
    (one, other), faces = edge.verts, edge.link_faces
    way = other.co - one.co
    if len(faces) != 2 or not way.length:
        return Vector()

    def along(vert):
        """The direction of the curve at this end."""
        first, second = (normals[vert, face] for face in faces)
        if edge.smooth:
            return way - first * way.dot(first)
        across = first.cross(second)
        if across.length < 0.2:
            return way
        across.normalize()
        return across * way.dot(across)

    move = (along(one) - along(other)) / 8
    most = MOST_BENT * way.length
    return move if move.length <= most else move * (most / move.length)


def rounder(mesh, faces, room, stays_inside):
    """Gives the bent edges of these faces a corner on their curve. Returns the new faces, or None without room.

    With `stays_inside`, the old corners move in and the new ones stay on the old sides. So the part never
    comes through what covers it, such as a stripe, a cloth or a label.
    """
    normals = corner_normals(faces)
    edges = {edge for face in faces for edge in face.edges}
    bends = {edge: bend(edge, normals) for edge in edges}
    bends = {edge: move for edge, move in bends.items() if move.length > max(BENT, BENT_SHARE * edge.calc_length())}
    if not bends:
        return faces
    if sum(cost(face, bends) for face in faces) > room:
        return None
    middles, around = {}, defaultdict(list)
    for edge, move in bends.items():
        for vert in edge.verts:
            around[vert].append(move)
    moves = {vert: sum(near, Vector()) / len(near) for vert, near in around.items()} if stays_inside else {}
    for edge, move in bends.items():
        one, other = edge.verts
        place = (one.co + other.co) / 2 + move - (moves[one] + moves[other]) / 2 if moves else (one.co + other.co) / 2 + move
        _, vert = bmesh.utils.edge_split(edge, edge.verts[0], 0.5)
        middles[vert] = place
    corners = {vert: vert.co - move for vert, move in moves.items()}
    # The faces are cut before the corners move, while each one is still flat.
    made = [piece for face in faces for piece in cut(face, middles, corners)]
    for vert, place in (middles | corners).items():
        vert.co = place
    return made


def cost(face, bends):
    """How many triangles the new corners add to this face."""
    new = sum(edge in bends for edge in face.edges)
    return new + (2 if new == 4 and len(face.edges) == 4 else 0)


def fan(face, start):
    """Cuts a face into triangles that all share this corner."""
    pieces = []
    while len(face.verts) > 3:
        third = next(loop for loop in face.loops if loop.vert is start).link_loop_next.link_loop_next.vert
        other, line = bmesh.utils.face_split(face, start, third)
        line.edge.smooth = True
        small, face = sorted((face, other), key=lambda it: len(it.verts))
        pieces.append(small)
    return [*pieces, face]


def cut(face, middles, corners):
    """Cuts a face between the new corners on its sides, and returns the pieces."""
    new = [loop.vert for loop in face.loops if loop.vert in middles]
    sides = len(face.verts) - len(new)
    if not new:
        return [face]
    if len(new) == 1:
        # Every cut starts at the new corner. A triangle on one side alone would fold back over the next face.
        return fan(face, new[0])
    if sides == 4 and len(new) == 4:
        # A middle joins the four sides, and lies on the surface that their curves span.
        old = [loop.vert for loop in face.loops if loop.vert not in middles]
        first, _ = bmesh.utils.face_split(face, new[0], new[2])
        second = next(it for it in new[0].link_faces if it is not first and new[2] in it.verts and new[0] in it.verts)
        line = next(edge for edge in new[0].link_edges if edge.other_vert(new[0]) is new[2])
        line.smooth = True
        _, middle = bmesh.utils.edge_split(line, new[0], 0.5)
        middles[middle] = sum((middles[vert] for vert in new), Vector()) / 2 - sum((corners.get(vert, vert.co) for vert in old), Vector()) / 4
        pieces = []
        for half in (first, second):
            side = next(vert for vert in (new[1], new[3]) if vert in half.verts)
            other, line = bmesh.utils.face_split(half, middle, side)
            line.edge.smooth = True
            pieces += [half, other]
        return pieces
    if sides == 4 and len(new) == 2 or sides == 3 and len(new) == 2:
        other, line = bmesh.utils.face_split(face, new[0], new[1])
        if other:
            line.edge.smooth = True
            return [face, other]
        return [face]
    pieces, left = [], face
    for one, other in zip(new, [*new[1:], new[0]]):
        loops = [loop.vert for loop in left.loops]
        if len(loops) <= 3 or abs(loops.index(one) - loops.index(other)) in (1, len(loops) - 1):
            continue
        piece, line = bmesh.utils.face_split(left, one, other)
        line.edge.smooth = True
        # The larger piece still holds the other new corners.
        small, left = sorted((left, piece), key=lambda it: sum(vert in middles for vert in it.verts) * 10 + len(it.verts))
        pieces.append(small)
    return [*pieces, left]


def bevel(mesh, faces, room):
    """Cuts the hard edges that stand out, so that they catch the light. Returns how many triangles it adds."""
    edges = {edge for face in faces for edge in face.edges}
    hard = [edge for edge in edges if not edge.smooth and edge.is_convex and edge.calc_face_angle(0) > HARD_TURN]
    # Each edge becomes a narrow face, and each corner where three of them meet another one.
    met = Counter(vert for edge in hard for vert in edge.verts)
    if not hard or 2 * len(hard) + sum(max(edges, 2) for edges in met.values()) > room:
        return 0
    lengths = sorted(edge.calc_length() for edge in hard)
    width = min(WIDEST_BEVEL, BEVEL_SHARE * lengths[len(lengths) // 10])
    if width < NARROWEST_BEVEL:
        return 0
    before = count(mesh)
    made = bmesh.ops.bevel(
        mesh, geom=hard, offset=width, offset_type="OFFSET", segments=1, profile=0.5, affect="EDGES", clamp_overlap=True, material=-1
    )
    for face in made["faces"]:
        for edge in face.edges:
            edge.smooth = True
    return count(mesh) - before


def is_large(part):
    return -sum(face.calc_area() for face in part)


def is_ball(part):
    """Whether this part is a fruit or a ball: its corners lie on an egg, which a box and a pipe do not."""
    points = {vert: vert.co for face in part for vert in face.verts}.values()
    low, high = (Vector(map(best, zip(*points))) for best in (min, max))
    half, middle = (high - low) / 2, (high + low) / 2
    if len(points) < 6 or min(half) < 0.3 * max(half) or max(half) > 0.2:
        return False
    away = [Vector((point - middle)[axis] / half[axis] for axis in range(3)).length for point in points]
    return min(away) > 0.7 and max(away) < 1.3


def is_closed(mesh):
    return all(len(edge.link_faces) == 2 for edge in mesh.edges)


def is_creased(faces, facing, source):
    """Whether many pieces turned away from the face they were cut from, as on the thin rim of a tray."""
    for face in faces:
        face.normal_update()
    creases = sum(face.calc_area() for face in faces if face.normal.angle(facing[face[source]], 0) > CREASE)
    return creases > CREASED_SHARE * sum(face.calc_area() for face in faces)


def refine(mesh, most, skipped):
    """Does the work of `make_finer`, but for the steps in `skipped`. Returns the step that spoiled the shape, if any."""
    source = mesh.faces.layers.int["source"]
    facing = {face[source]: face.normal.copy() for face in mesh.faces}
    for face in mesh.faces:
        face.smooth = True
    for edge in mesh.edges:
        edge.smooth = is_round(edge)
    parts = sorted(find_parts(mesh), key=is_large)
    balls = {index for index, part in enumerate(parts) if is_ball(part)}
    for edge in {edge for index in balls for face in parts[index] for edge in face.edges}:
        edge.smooth = True
    for turn in range(ROUNDS):
        mesh.normal_update()
        for index, part in enumerate(parts):
            if (turn, index) not in skipped:
                parts[index] = rounder(mesh, part, most - count(mesh), index not in balls) or part
                opened = any(len(edge.link_faces) != 2 for face in parts[index] for edge in face.edges)
                if opened or index not in balls and is_creased(parts[index], facing, source):
                    return turn, index
    mesh.normal_update()
    for index, part in enumerate(parts):
        if ("bevel", index) not in skipped and bevel(mesh, part, most - count(mesh)) and not is_closed(mesh):
            return "bevel", index
    return None


def make_finer(mesh, most):
    """Adds triangles until there are at most this many. Large parts come first.

    Each face shows one point of the texture, and each new face shows that of its neighbour.
    """
    uv = mesh.loops.layers.uv.active
    source = mesh.faces.layers.int.new("source")
    spots = []
    for face in mesh.faces:
        face[source] = len(spots)
        spots.append(sum((loop[uv].uv for loop in face.loops), Vector((0, 0))) / len(face.loops))
    mesh.normal_update()
    # A part whose surface touches itself can open where it is cut, and a thin one can crease. It then stays as it was.
    skipped = set()
    while True:
        trial = mesh.copy()
        opened = refine(trial, most, skipped)
        trial.free()
        if opened is None:
            break
        skipped.add(opened)
    refine(mesh, most, skipped)
    for face in mesh.faces:
        for loop in face.loops:
            loop[uv].uv = spots[face[source]]
    mesh.faces.layers.int.remove(source)
    mesh.normal_update()
    return count(mesh)


def flatten_light(thing):
    """Keeps wide faces flat beside a bevel: the light turns only on the narrow face."""
    bpy.context.view_layer.objects.active = thing
    weigh = thing.modifiers.new("Weigh", "WEIGHTED_NORMAL")
    weigh.mode, weigh.keep_sharp, weigh.weight = "FACE_AREA", True, 100
    bpy.ops.object.modifier_apply(modifier=weigh.name)
