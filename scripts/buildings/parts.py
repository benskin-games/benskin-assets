"""The parts of a finished building, for its copies that show from far away: which make a board, and which a box."""

import math
from dataclasses import dataclass

import bmesh
import numpy as np

from .layout import corners_of, groups

# Parts up to this width along their second longest side may make a board with others, such as planks and slats.
NARROW = 0.35
# So may those up to this thickness, such as the sheets of a roof.
FLAT = 0.1
# They do when they are closer than this, and lie in one plane.
CLOSE = 0.06
# Two of them lie in one plane when their directions differ by less than ten degrees.
SAME_WAY = 0.985
# A post is at most this wide, and has at least this much of the surface of its box. A cable that hangs has less.
POST, SOLID = 0.3, 0.6
# A pane or a board fills at least this much of its box.
FULL = 0.93
# What stands out of the front of a box by less than this, such as the letters of a sign, is only in its picture.
PAINTED = 0.1
# Beside the box it may reach only this far. A door frame around its leaf stays, or the dark room behind it shows.
BESIDE = 0.01
# Corners closer than this are the same one, in metres.
SAME = 0.0003


@dataclass(frozen=True)
class Copy:
    """How close to the building a copy stays. All lengths are in metres."""

    # What its file is called after the name of the building.
    ending: str
    # A part goes when its second longest side is smaller than this: it is thinner than a fifth of a pixel.
    thin: float
    # The same for its longest side.
    short: float
    # Parts become a board when they fill at least this much of it.
    filled: float
    # The board is at most this thick. A thicker one leans from the bars of a door to the curtain behind them.
    thick: float
    # The board is measured in squares of this size.
    square: float
    # How far the copy may be from the building at 99 of 100 places.
    off: float
    # The same for every place, so that no post and no letter is lost.
    farthest: float
    # A post that is longer than this becomes a box of its own. Joining its faces would leave one flat triangle.
    post: float
    # So does a pane or a board whose second longest side is longer. Otherwise its corners move by different
    # lengths, it leans, and what lies behind it comes through.
    pane: float
    # The numbers of triangles to try, until the copy is near enough.
    steps: tuple[int, ...]
    # The smallest picture has this many pixels along a side, and the largest four times as many.
    pixels: int
    # A metre has at least so many of them.
    per_metre: int


def parts_of(mesh):
    """The numbers of the points of each part."""
    part = groups(len(mesh.vertices), [(e.vertices[0], e.vertices[1]) for e in mesh.edges])
    order = np.argsort(part, kind="stable")
    return np.split(order, np.nonzero(np.diff(part[order]))[0] + 1)


def pull_apart(shape):
    """Gives each closed piece corners of its own. The four sides of a door frame touch at their ends, so welding makes
    one part of them, which is no post any more. An edge where two pieces touch has more than two faces."""
    shape.faces.index_update()
    pairs = [[face.index for face in edge.link_faces] for edge in shape.edges if len(edge.link_faces) == 2]
    piece = groups(len(shape.faces), pairs)
    # How many faces of a piece meet at each of its edges: always two when it is closed.
    is_open = np.zeros(len(piece), bool)
    for edge in shape.edges:
        met, counts = np.unique([piece[face.index] for face in edge.link_faces], return_counts=True)
        is_open[met[counts != 2]] = True
    pieces = {}
    for face in shape.faces:
        if not is_open[piece[face.index]]:
            pieces.setdefault(piece[face.index], []).append(face)
    touching = [faces for faces in pieces.values() if any(len(edge.link_faces) > 2 for f in faces for edge in f.edges)]
    for faces in touching:
        bmesh.ops.split(shape, geom=faces)


class Part:
    """A part of the building: the numbers of its points, its faces, and the box around it."""

    def __init__(self, points, verts, faces, kind):
        self.verts, self.faces = verts, faces
        places = points[verts]
        self.middle = places.mean(0)
        self.low, self.high = places.min(0) - CLOSE / 2, places.max(0) + CLOSE / 2
        self.axes = np.linalg.eigh((places - self.middle).T @ (places - self.middle))[1]
        self.sides = np.sort(np.ptp((places - self.middle) @ self.axes, axis=0))
        self.is_gone = self.sides[1] < kind.thin or self.sides[2] < kind.short
        self.is_flat = self.sides[0] < self.sides[1] / 2

    def may_join(self):
        return len(self.faces) > 0 and (self.sides[1] < NARROW or self.sides[0] < FLAT)

    def is_beside(self, other, thick):
        """Whether both may belong to one board."""
        if np.any(self.low > other.high) or np.any(other.low > self.high):
            return False
        if not (self.is_flat and other.is_flat):
            return True
        way = self.axes[:, 0]
        return abs(way @ other.axes[:, 0]) > SAME_WAY and abs(way @ (self.middle - other.middle)) < thick


def in_parts(mesh, kind):
    """The places of the points, and the parts."""
    points, order = corners_of(mesh)
    points = points.astype(np.float64)
    found = parts_of(mesh)
    number = np.empty(len(points), int)
    for i, verts in enumerate(found):
        number[verts] = i
    order = order[np.argsort(number[order[:, 0]], kind="stable")]
    starts = np.searchsorted(number[order[:, 0]], np.arange(len(found) + 1))
    return points, [Part(points, verts, order[starts[i] : starts[i + 1]], kind) for i, verts in enumerate(found)]


def box_around(corners, axes):
    """The corners of the box along these axes, and the lengths of its sides."""
    along = corners @ axes
    low, high = along.min(0), along.max(0)
    return np.array(np.meshgrid(*zip(low, high))).reshape(3, 8).T @ axes.T, high - low


def as_a_box(part, points, kind):
    """The corners of the box that can take the place of a post, a pane or a board. None for any other part."""
    thin, wide, long = part.sides
    is_long = long > kind.post and wide < POST
    if not is_long and not (wide > kind.pane and thin < FLAT * 3):
        return None
    corners = points[part.faces]
    cross = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
    around, (one, two, three) = box_around(points[part.verts], part.axes)
    # The axes of a part may lean a little, or lie anywhere in a square pane. Those of the building fit most parts.
    straight, sides = box_around(points[part.verts], np.eye(3))
    if np.prod(sides) < one * two * three:
        around, (one, two, three) = straight, sides
    if is_long:
        surface = np.linalg.norm(cross, axis=1).sum() / 2
        return around if surface > SOLID * 2 * (thin + wide) * long else None
    volume = abs(np.einsum("ij,ij->", corners[:, 0] - part.middle, cross)) / 6
    return around if volume > FULL * one * two * three else None


def boxes_apart(whole, kind):
    """Takes out what a box can show, in its shape or in its picture. Gives back the corners of each box."""
    if kind.post == math.inf:
        return []
    points, parts = in_parts(whole.data, kind)
    boxes = [as_a_box(part, points, kind) for part in parts]
    gone = {i for i, box in enumerate(boxes) if box is not None}
    if not gone or len(gone) == len(parts):
        return []
    straight = [(box.min(0), box.max(0)) for box in (boxes[i] for i in gone) if is_straight(box)]
    for i, part in enumerate(parts):
        low, high = points[part.verts].min(0), points[part.verts].max(0)
        # A box goes only when another one hides it.
        out, beside = (-SAME, -SAME) if i in gone else (PAINTED, BESIDE)
        if any(is_hidden(low, high, one, other, out, beside) for one, other in straight):
            gone.add(i)
            boxes[i] = None
    shape = bmesh.new()
    shape.from_mesh(whole.data)
    shape.verts.ensure_lookup_table()
    bmesh.ops.delete(shape, geom=[shape.verts[v] for i in gone for v in parts[i].verts], context="VERTS")
    shape.to_mesh(whole.data)
    shape.free()
    return [box for box in boxes if box is not None]


def is_hidden(low, high, one, other, out, beside):
    """Whether the box from `one` to `other` can show the part from `low` to `high`. What goes around a wall, such as
    the slab on top of it, makes the wall wider on both sides, so it stays."""
    thin = np.argmin(other - one)
    if other[thin] - one[thin] > PAINTED and low[thin] < one[thin] - SAME and high[thin] > other[thin] + SAME:
        return False
    room = np.full(3, beside)
    room[thin] = out
    return np.all(low > one - room) and np.all(high < other + room)


def is_straight(box):
    """Whether the box lies along the axes of the building."""
    ends = np.minimum(np.abs(box - box.min(0)), np.abs(box - box.max(0)))
    return ends.max() < SAME * 3


def add_boxes(mesh, boxes):
    shape = bmesh.new()
    shape.from_mesh(mesh)
    for box in boxes:
        bmesh.ops.convex_hull(shape, input=[shape.verts.new(corner) for corner in box])
    bmesh.ops.triangulate(shape, faces=shape.faces[:])
    shape.to_mesh(mesh)
    shape.free()
