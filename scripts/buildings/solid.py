"""Closed shapes with rounded edges, each with a colour and a material. The front looks towards -y."""

import math
import random
from contextlib import contextmanager
from pathlib import Path

import bmesh
import tomllib
from mathutils import Matrix, Vector

PALETTE = Path(__file__).parents[2] / "style" / "palette.toml"
# What a face is made of: the surface gives each of them its own wear.
MATERIALS = (
    "plaster",
    "concrete",
    "sheet",
    "wood",
    "paint",
    "iron",
    "glass",
    "cloth",
    "plain",
    "earth",
    "blocks",
    "canvas",
    "steel",
    "brick",
    "coat",
)


def colours():
    entries = tomllib.loads(PALETTE.read_text())["colours"].items()
    return {name: Vector(int(value[i : i + 2], 16) / 255 for i in (1, 3, 5)) for name, value in entries}


COLOURS = colours()


def mixed(**shares):
    """A colour from the palette, by shares: mixed(wall_cream=0.8, laterite=0.2)."""
    return sum((COLOURS[name] * share for name, share in shares.items()), Vector((0, 0, 0))) / sum(shares.values())


def moved(x=0.0, y=0.0, z=0.0, turn=0.0, tilt=0.0, roll=0.0):
    """A place: turned around z, then tilted around x, then rolled around y."""
    turned = Matrix.Rotation(turn, 4, "Z") @ Matrix.Rotation(tilt, 4, "X") @ Matrix.Rotation(roll, 4, "Y")
    return Matrix.Translation((x, y, z)) @ turned


class Solid:
    """One building. Every shape is closed and is a part of its own."""

    def __init__(self, seed=7):
        self.mesh = bmesh.new()
        faces = self.mesh.faces.layers
        self.colour = faces.float_vector.new("colour")
        self.material = faces.int.new("material")
        self.own = faces.float.new("own")
        self.random = random.Random(seed)
        self.matrix = Matrix()

    @contextmanager
    def at(self, matrix):
        """Shapes inside the block stand at this place."""
        before, self.matrix = self.matrix, self.matrix @ matrix
        yield self
        self.matrix = before

    def paint(self, faces, look, tone=0.0):
        """Gives the faces of one part a look: its colour and its material."""
        colour, material = look
        light = 1 + (tone + self.random.uniform(-2.5, 2.5)) / 100
        own = self.random.random()
        for face in faces:
            face[self.colour] = [min(1.0, max(0.0, c * light)) for c in colour]
            face[self.material] = MATERIALS.index(material)
            face[self.own] = own

    def close(self, faces, look, tone=0.0):
        bmesh.ops.recalc_face_normals(self.mesh, faces=faces)
        self.paint(faces, look, tone)
        return faces

    def vert(self, point):
        return self.mesh.verts.new(self.matrix @ Vector(point))

    def loft(self, rings, look, tone=0.0):
        """A skin over rings of points, with a face at each end."""
        rows = [[self.vert(p) for p in ring] for ring in rings]
        faces, count = [], len(rows[0])
        for low, high in zip(rows, rows[1:]):
            for j in range(count):
                k = (j + 1) % count
                faces.append(self.mesh.faces.new((low[j], low[k], high[k], high[j])))
        faces += [self.mesh.faces.new(rows[0][::-1]), self.mesh.faces.new(rows[-1])]
        return self.close(faces, look, tone)

    def box(self, x, y, z, look, tone=0.0, round_=0.008, steps=1):
        """A box between two values on each axis, with rounded edges."""
        points = [(a, b, c) for c in z for a, b in ((x[0], y[0]), (x[1], y[0]), (x[1], y[1]), (x[0], y[1]))]
        v = [self.vert(p) for p in points]
        sides = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0), (4, 5, 6, 7)]
        faces = [self.mesh.faces.new([v[i] for i in side]) for side in sides]
        least = min(abs(b - a) for a, b in (x, y, z))
        round_ = min(round_, least * 0.3)
        if round_ > 0.001:
            edges = {edge for face in faces for edge in face.edges}
            made = bmesh.ops.bevel(
                self.mesh, geom=list(edges), offset=round_, segments=steps, affect="EDGES", profile=0.5
            )
            faces = list({face for vert in made["verts"] for face in vert.link_faces})
        return self.close(faces, look, tone)

    def tube(self, points, radius, look, tone=0.0, sides=8, ends=None):
        """A pipe or a pole along points. `ends` gives another radius for the last point."""
        points = [Vector(p) for p in points]
        rings, side, last = [], None, len(points) - 1
        for i, p in enumerate(points):
            way = (points[min(i + 1, last)] - points[max(i - 1, 0)]).normalized()
            side = (way.orthogonal() if side is None else side - way * side.dot(way)).normalized()
            across = way.cross(side)
            r = radius if ends is None else radius + (ends - radius) * i / last
            turns = [2 * math.pi * j / sides for j in range(sides)]
            rings.append([p + (side * math.cos(a) + across * math.sin(a)) * r for a in turns])
        return self.loft(rings, look, tone)

    def turned(self, profile, look, tone=0.0, sides=16, wide=1.0):
        """A shape turned around the z axis, from (radius, height) pairs."""
        turns = [2 * math.pi * j / sides for j in range(sides)]
        rings = [[(r * math.cos(a) * wide, r * math.sin(a), z) for a in turns] for r, z in profile]
        return self.loft(rings, look, tone)

    def plate(self, outline, depth, look, tone=0.0):
        """A flat outline of (x, z) points between two values of y."""
        return self.loft([[(x, y, z) for x, z in outline] for y in depth], look, tone)

    def wall(self, x, z, depth, look, holes=(), top=None, tone=0.0, round_=0.018, steps=2):
        """A wall with real holes, `(x0, x1, z0, z1)` each. `top` gives the height at x, for a gable.

        The front edges of the holes and of the wall are rounded, as plaster is.
        """
        x, z = [tuple(round(e, 3) for e in pair) for pair in (x, z)]
        holes = [
            tuple(round(e, 3) for e in (max(a, x[0]), min(b, x[1]), max(c, z[0]), min(d, z[1]))) for a, b, c, d in holes
        ]
        xs = sorted({*x, *(e for hole in holes for e in hole[:2]), *(top.bends if top else ())})
        zs = sorted({z[0], *(e for hole in holes for e in hole[2:])} - {z[1]}) + [z[1]]
        gaps = [b - a for line in (xs, zs) for a, b in zip(line, line[1:])]
        assert min(gaps) > 2 * round_, f"two edges of a wall are {min(gaps):.3f} m apart: bring the holes in line"

        def up(a, c):
            return top(a) if top and c == z[1] else c

        rows = [
            {(i, j): self.vert((a, y, up(a, c))) for i, a in enumerate(xs) for j, c in enumerate(zs)} for y in depth
        ]
        cells = set()
        for i in range(len(xs) - 1):
            for j in range(len(zs) - 1):
                a, c = (xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2
                if not any(h[0] < a < h[1] and h[2] < c < h[3] for h in holes):
                    cells.add((i, j))
        faces, front = [], []
        new = self.mesh.faces.new
        for i, j in cells:
            corners = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
            front.append(new([rows[0][c] for c in corners]))
            faces.append(new([rows[1][c] for c in corners[::-1]]))
            around = ((0, -1), (1, 0), (0, 1), (-1, 0))
            for n, (di, dj) in enumerate(around):
                if (i + di, j + dj) not in cells:
                    a, b = corners[n], corners[(n + 1) % 4]
                    faces.append(new([rows[0][b], rows[0][a], rows[1][a], rows[1][b]]))
        faces += front
        bmesh.ops.delete(self.mesh, geom=[v for row in rows for v in row.values() if not v.link_faces], context="VERTS")
        self.close(faces, look, tone)
        if not round_:
            return
        rims = [e for face in front for e in face.edges if sum(f in front for f in e.link_faces) == 1]
        made = bmesh.ops.bevel(self.mesh, geom=rims, offset=round_, segments=steps, affect="EDGES", profile=0.5)
        self.paint(whole(made["verts"][0]), look, tone)


def whole(vert):
    """All faces of the part that a corner belongs to."""
    found, open_ = set(), [vert]
    seen = {vert}
    while open_:
        for face in open_.pop().link_faces:
            found.add(face)
            fresh = [v for v in face.verts if v not in seen]
            seen.update(fresh)
            open_ += fresh
    return list(found)
