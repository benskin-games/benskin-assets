"""The changes that a recipe asks of a shape, and one object for each part."""

from collections import Counter

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

from mesh_tools.colours import choose_colour, side_colour
from mesh_tools.shape import Rejected, find_holes, find_parts, middle_of, pieces_at, within

# How deep the tip of a lid lies under the hole that it closes, in metres.
LID_DEPTH = 0.004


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


def smooth(chosen):
    """Gives a face the colour of most of its neighbours, so a shadow does not become a part."""
    for _ in range(8):
        for face in list(chosen):
            around = Counter(chosen[f] for edge in face.edges for f in edge.link_faces if f is not face and f in chosen)
            colour, count = around.most_common(1)[0] if around else (chosen[face], 0)
            if count >= 2:
                chosen[face] = colour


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
