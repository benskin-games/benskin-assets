"""Closed shapes in palette colours, each on a named part of the bike.

The bike looks towards -x, its left is -y, and z is up. All places are in metres.
"""

import math
from contextlib import contextmanager

import bmesh
from mathutils import Matrix, Vector

UP = Vector((0, 0, 1))
SIDE = Vector((0, 1, 0))
# The kinds of faces that come with their own light: a closed round skin that shapes were cut out of, and an open
# sheet that lies on or behind it, such as a window.
SKIN, SHEET = 1, 2


def circle(sides, turn=0.0):
    """The corners of a circle with radius 1, as pairs."""
    return [(math.cos(turn + 2 * math.pi * i / sides), math.sin(turn + 2 * math.pi * i / sides)) for i in range(sides)]


def across(way):
    """Two directions at right angles to a way: the first one is as high as it can be."""
    way = Vector(way).normalized()
    high = UP - way * way.dot(UP)
    high = high.normalized() if high.length > 1e-3 else Vector((-1, 0, 0))
    return high, way.cross(high)


def curve(points, steps):
    """A smooth line through the points, with some steps between each two of them."""
    points = [Vector(p) for p in points]
    ends = [2 * points[0] - points[1], *points, 2 * points[-1] - points[-2]]
    line = []
    for a, b, c, d in zip(ends, ends[1:], ends[2:], ends[3:]):
        for step in range(steps):
            t = step / steps
            line.append(((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3) / 2)
    return [*line, points[-1]]


class Kit:
    """Collects the faces of the bike. With `light`, round things have fewer sides."""

    def __init__(self, light=False):
        self.mesh = bmesh.new()
        self.light = light
        self.names, self.looks = [], []
        self.part = self.mesh.faces.layers.int.new("part")
        self.look = self.mesh.faces.layers.int.new("look")
        # SKIN, SHEET or 0 for each face, and the light of each corner of the first two.
        self.skin = self.mesh.faces.layers.int.new("skin")
        self.light_of = self.mesh.loops.layers.float_vector.new("light")
        self.now = None

    @contextmanager
    def on(self, name):
        """The shapes inside this block belong to a part."""
        before, self.now = self.now, name
        if name not in self.names:
            self.names.append(name)
        yield
        self.now = before

    def sides(self, count):
        """How many sides a round thing gets."""
        if not self.light:
            return count
        return next(few for most, few in ((6, 3), (8, 4), (14, 5), (20, 8), (24, 10), (99, 16)) if count <= most)

    def steps(self, count):
        return max(1, count // 3) if self.light else count

    def paint(self, face, colour, shade=1.0):
        if (colour, shade) not in self.looks:
            self.looks.append((colour, shade))
        face[self.part], face[self.look] = self.names.index(self.now), self.looks.index((colour, shade))

    def close(self, faces):
        bmesh.ops.recalc_face_normals(self.mesh, faces=faces)

    def loft(self, rings, colour, shade=1.0, loop=False, look=None):
        """A skin over rings with as many corners each. `look(i, j)` may give a face its own colour."""
        rows = [[self.mesh.verts.new(p) for p in ring] for ring in rings]
        around, faces = len(rows[0]), []
        for i in range(len(rows) if loop else len(rows) - 1):
            one, two = rows[i], rows[(i + 1) % len(rows)]
            for j in range(around):
                k = (j + 1) % around
                face = self.mesh.faces.new((one[j], one[k], two[k], two[j]))
                self.paint(face, *(look(i, j) if look else (colour, shade)))
                faces.append(face)
        if not loop:
            for end, i in ((rows[0], 0), (rows[-1], len(rows) - 2)):
                face = self.mesh.faces.new(end)
                self.paint(face, *(look(i, -1) if look else (colour, shade)))
                faces.append(face)
        self.close(faces)
        return faces

    def sheet(self, outline, way, colour, shade=1.0):
        """One flat face that looks along a way, on something that hides its back."""
        face = self.mesh.faces.new([self.mesh.verts.new(p) for p in outline])
        self.paint(face, colour, shade)
        face.normal_update()
        if face.normal.dot(way) < 0:
            face.normal_flip()

    def tube(self, points, radius, colour, shade=1.0, sides=8, flat=1.0):
        """A tube along a line. `radius` may be a list, one for each point. `flat` squeezes its height."""
        points = [Vector(p) for p in points]
        radii = radius if isinstance(radius, (list, tuple)) else [radius] * len(points)
        sides, rings, high = self.sides(sides), [], None
        for i, (point, r) in enumerate(zip(points, radii)):
            way = (points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]).normalized()
            high = across(way)[0] if high is None else (high - way * high.dot(way)).normalized()
            wide = way.cross(high)
            rings.append([point + (high * x * flat + wide * y) * r for x, y in circle(sides, math.pi / sides)])
        return self.loft(rings, colour, shade)

    def pipe(self, points, radius, colour, shade=1.0, sides=8, steps=5):
        """A tube that bends smoothly through the points."""
        return self.tube(curve(points, self.steps(steps)), radius, colour, shade, sides)

    def lathe(self, at, way, profile, colour, shade=1.0, sides=16, look=None):
        """Turns a profile of (place along the way, radius) around a line. It ends in flat lids."""
        at, way = Vector(at), Vector(way).normalized()
        high, wide = across(way)
        corners = circle(self.sides(sides))
        rings = [[at + way * along + (high * x + wide * y) * max(r, 0.0004) for x, y in corners] for along, r in profile]
        return self.loft(rings, colour, shade, look=look)

    def ring(self, at, way, profile, colour, shade=1.0, sides=32, look=None, shift=None):
        """Turns a closed profile of (place along the way, radius) around a line, as a tyre."""
        at, way = Vector(at), Vector(way).normalized()
        high, wide = across(way)
        rings = []
        for i, (x, y) in enumerate(circle(self.sides(sides))):
            moved = [(along, r + (shift(i, j) if shift else 0)) for j, (along, r) in enumerate(profile)]
            rings.append([at + way * along + (high * x + wide * y) * r for along, r in moved])
        return self.loft(rings, colour, shade, loop=True, look=look)

    def small(self, draw, *shape, **look):
        """Draws a detail that the light copy goes without."""
        if not self.light:
            draw(*shape, **look)

    def box(self, at, size, colour, shade=1.0, turn=None, cut=0.0):
        """A box around its middle. `cut` takes its long edges off, which gives eight sides."""
        x, y, z = (side / 2 for side in size)
        if cut and not self.light:
            c = min(cut, x * 0.9, z * 0.9)
            outline = [(-x + c, -z), (x - c, -z), (x, -z + c), (x, z - c), (x - c, z), (-x + c, z), (-x, z - c), (-x, -z + c)]
        else:
            outline = [(-x, -z), (x, -z), (x, z), (-x, z)]
        place = Matrix.Translation(at) @ (turn.to_4x4() if turn else Matrix())
        return self.loft([[place @ Vector((a, side, b)) for a, b in outline] for side in (-y, y)], colour, shade)

    def plate(self, outline, layers, colour, shade=1.0, look=None, middle=None):
        """Stacks an outline of (x, z) along y. Each layer is (y, size), and shrinks towards the middle."""
        count = len(outline)
        mid = middle or (sum(p[0] for p in outline) / count, sum(p[1] for p in outline) / count)
        rings = [[(mid[0] + (x - mid[0]) * s, y, mid[1] + (z - mid[1]) * s) for x, z in outline] for y, s in layers]
        return self.loft(rings, colour, shade, look=look)

    def spring(self, start, end, radius, wire, turns, colour, shade=1.0):
        """A coil around the line from start to end."""
        start, end = Vector(start), Vector(end)
        high, wide = across(end - start)
        per_turn = 10
        count = turns * per_turn
        line = []
        for i in range(count + 1):
            angle = 2 * math.pi * i / per_turn
            line.append(start.lerp(end, i / count) + (high * math.cos(angle) + wide * math.sin(angle)) * radius)
        return self.tube(line, wire, colour, shade, sides=5)

    def bolt(self, at, way, radius=0.006, height=0.005, colour="sheet_metal", shade=0.75):
        """A small six-sided head. The light copy has none."""
        if not self.light:
            self.lathe(at, way, [(-0.002, radius), (height, radius)], colour, shade, sides=6)
