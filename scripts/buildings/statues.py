"""Three monuments: a family of drums, a rider with a mountain of luggage, and a zebu on its column."""

import math
from collections import Counter
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

from . import looks, poles
from .poles import limb
from .solid import mixed, moved

ZEBU = Path(__file__).parents[2] / "models" / "zebu.glb"
RED, GREEN, GOLD, BLACK, ORANGE = (
    (look[0], "plaster") for look in (looks.RED, looks.GREEN, looks.YELLOW, looks.DARK, looks.ORANGE)
)
BLUE, WHITE, BROWN = (
    (looks.BLUE[0], "plaster"),
    (looks.WHITE[0], "plaster"),
    (mixed(laterite_wet=0.70, charcoal=0.30), "plaster"),
)
SKIN = (mixed(wall_cream=0.80, laterite_dust=0.20), "plaster")
FACE = (mixed(laterite_wet=0.62, charcoal=0.38), "plaster")
# The country's flag is night blue and earth red.
NIGHT, EARTH = (mixed(sky_night=1.0), "plaster"), (mixed(laterite=1.0), "plaster")
PAVING = (mixed(laterite=0.44, laterite_dust=0.30, asphalt=0.26), "concrete")
CHROME = (mixed(sheet_metal=0.9, wall_cream=0.1), "plaster")


def ring(s, place, r, thick, look, sides=36, round_=8, flat=1.0, tone=0.0):
    """A ring around the z axis of a place."""
    with s.at(place):
        rows = []
        for i in range(sides):
            a = 2 * math.pi * i / sides
            turns = [2 * math.pi * (j + 0.5) / round_ for j in range(round_)]
            rows.append(
                [
                    s.vert(
                        (
                            (r + thick * math.cos(b)) * math.cos(a),
                            (r + thick * math.cos(b)) * math.sin(a),
                            thick * flat * math.sin(b),
                        )
                    )
                    for b in turns
                ]
            )
        new, faces = s.mesh.faces.new, []
        for i in range(sides):
            for j in range(round_):
                a, b, k = rows[i], rows[(i + 1) % sides], (j + 1) % round_
                faces.append(new((a[j], a[k], b[k], b[j])))
        s.close(faces, look, tone)


def ground(s, wide, inner, high, look):
    """A ring of paving stones, and a round floor in it with white teeth on its edge."""
    count = 40
    for i in range(count):
        a, b = (2 * math.pi * (i + e) / count + (0.004, -0.004)[e] for e in (0, 1))
        for r0, r1 in ((inner - 0.05, (inner + wide) / 2 - 0.006), ((inner + wide) / 2 + 0.006, wide)):
            top = 0.135 + s.random.uniform(-0.006, 0.006)
            line = [(r0, 0.0), (r1, 0.0), (r1, top - 0.02), (r1 - 0.02, top), (r0, top)]
            s.loft(
                [[(r * math.cos(q), r * math.sin(q), z) for r, z in line] for q in (a, b)],
                PAVING,
                s.random.uniform(-12, 8),
            )
    s.turned([(inner, 0.02), (inner, high - 0.05), (inner - 0.05, high), (0.02, high + 0.01)], look, 0, 72)
    teeth(s, inner, 0.18, high - 0.06, 28, WHITE)


def teeth(s, r, low, high, count, look, thick=0.014):
    """Painted triangles around a round wall."""
    half = math.pi / count
    for i in range(count):
        q = 2 * math.pi * i / count
        rows = []
        for out in (r - 0.01, r + thick):
            rows.append(
                [
                    (out * math.cos(q + e * half), out * math.sin(q + e * half), z)
                    for e, z in (
                        (-0.92, low),
                        (-0.46, low),
                        (0, low),
                        (0.46, low),
                        (0.92, low),
                        (0.46, (low + high) / 2),
                        (0, high),
                        (-0.46, (low + high) / 2),
                    )
                ]
            )
        s.loft(rows, look, s.random.uniform(-6, 4))


BODY = (
    (0.70, 0.10),
    (0.60, 0.30),
    (0.46, 0.62),
    (0.405, 0.95),
    (0.45, 1.25),
    (0.62, 1.58),
    (0.82, 1.95),
    (0.94, 2.35),
    (0.985, 2.70),
    (0.97, 2.95),
)


def drum(s, place, size, body, trim, sides, pegs):
    """A drum on a waist: a bowl, a foot, a skin that is held by cords and pegs, and carved diamonds."""
    with s.at(place):
        line = [(p.x, p.y) for p in poles.curved([(r, z, 0) for r, z in BODY], 4 if size > 1.5 else 2)]
        s.turned([(r * size, z * size) for r, z in ((0.62, 0.0), (0.71, 0.04), *line, (0.90, 3.02))], body, 0, sides)
        s.turned(
            [
                (r * size, z * size)
                for r, z in (
                    (0.97, 2.93),
                    (1.03, 2.96),
                    (1.06, 3.02),
                    (1.05, 3.08),
                    (1.0, 3.13),
                    (0.88, 3.16),
                    (0.02, 3.18),
                )
            ],
            SKIN,
            0,
            sides,
        )
        for r, z in ((0.415, 1.0), (0.70, 1.68), (1.0, 2.72)):
            for k in (-1, 1):
                ring(s, moved(z=(z + 0.035 * k) * size), r * size, 0.040 * size, trim, sides, 6)

        def at(r, z, q):
            return Vector((r * size * math.cos(q), r * size * math.sin(q), z * size))

        half = math.pi / pegs
        for i in range(pegs):
            q = 2 * math.pi * i / pegs
            for way in (-1, 1):
                cord = [
                    at(1.035, 2.72, q),
                    at(1.0, 2.45, q + way * half * 0.27),
                    at(0.955, 2.18, q + way * half * 0.55),
                    at(0.75, 1.72, q + way * half),
                ]
                s.tube(cord, 0.020 * size, SKIN, 0, 6)
            limb(
                s,
                [at(1.0, 2.62, q), at(1.09, 2.80, q), at(1.15, 2.96, q)],
                [0.040 * size, 0.052 * size, 0.056 * size],
                trim,
                0,
                10,
                2,
            )

        def out(z):
            return next(
                r0 + (r1 - r0) * (z - z0) / (z1 - z0) for (r0, z0), (r1, z1) in zip(line, line[1:]) if z0 <= z <= z1
            )

        for i in range(10):
            q = 2 * math.pi * i / 10
            corners = [
                (-0.2, 0.30),
                (-0.1, 0.24),
                (0, 0.18),
                (0.1, 0.24),
                (0.2, 0.30),
                (0.1, 0.365),
                (0, 0.43),
                (-0.1, 0.365),
            ]
            s.loft([[at(out(z) + d, z, q + e) for e, z in corners] for d in (-0.02, 0.014)], trim)


def beater(s, a, b):
    """A stick with a head of leather that is bound to it."""
    a, b = Vector(a), Vector(b)
    limb(s, [a.lerp(b, 0.10), a.lerp(b, 0.55), b], [0.085, 0.095, 0.115], BROWN, 0, 14, 3)
    with s.at(poles.aimed(a.lerp(b, 0.04), b)):
        s.turned(
            [
                (0.03, -0.52),
                (0.16, -0.48),
                (0.28, -0.36),
                (0.33, -0.16),
                (0.33, 0.08),
                (0.27, 0.28),
                (0.16, 0.41),
                (0.09, 0.47),
            ],
            WHITE,
            0,
            22,
        )
        for z in (0.36, 0.42):
            ring(s, moved(z=z), 0.155 - 0.4 * (z - 0.36), 0.022, BROWN, 18, 6)


def drums(s):
    ground(s, 4.49, 3.8, 0.50, ORANGE)
    s.turned([(1.88, 0.45), (1.88, 0.84), (1.83, 0.90), (0.02, 0.90)], BLACK, 0, 48)
    teeth(s, 1.88, 0.55, 0.84, 16, GOLD)
    drum(s, moved(0, 0.35, 0.89), 2.05, RED, GOLD, 48, 12)
    drum(s, moved(-2.5, -1.2, 0.49, roll=-0.10), 0.92, BROWN, ORANGE, 30, 9)
    drum(s, moved(2.5, -1.1, 0.49, roll=0.12), 1.12, GREEN, GOLD, 30, 9)
    drum(s, moved(0.35, -2.65, 0.49, tilt=0.10), 0.62, GOLD, RED, 28, 8)
    for way in (-1, 1):
        beater(s, (way * -1.35, 0.35 + way * 0.10, 7.42), (way * 1.9, 0.35 - way * 0.30, 9.0))


def zebu(s):
    """The column with its flutes, and the animal in white cement. It looks to the right."""
    wide = 72
    s.turned([(2.35, 0.0), (2.35, 0.24), (2.32, 0.30), (2.26, 0.33), (0.02, 0.33)], looks.CEMENT, 0, wide, 1.3)
    s.turned([(1.95, 0.32), (1.95, 0.62), (1.92, 0.68), (1.86, 0.71), (0.02, 0.71)], looks.CEMENT, 0, wide, 1.36)
    s.turned(
        [(1.62, 0.70), (1.62, 0.80), (1.58, 0.87), (1.50, 0.92), (1.45, 1.0), (1.45, 1.02), (0.02, 1.02)],
        looks.CEMENT,
        0,
        wide,
        1.5,
    )
    s.turned([(1.44, 1.01), (1.45, 1.03), (1.45, 1.21), (1.41, 1.25), (0.02, 1.25)], EARTH, 0, wide, 1.5)
    flutes, line = 30, []
    for i in range(flutes * 6):
        q, k = 2 * math.pi * i / (flutes * 6), i % 6
        r = 1.375 - (0.0, 0.0, 0.028, 0.042, 0.042, 0.028)[k]
        line.append((1.5 * r * math.cos(q), r * math.sin(q)))
    s.loft([[(x, y, z) for x, y in line] for z in (1.24, 3.30)], WHITE)
    s.turned([(1.38, 3.29), (1.42, 3.32), (1.42, 3.55), (1.39, 3.58), (0.02, 3.58)], NIGHT, 0, wide, 1.5)
    head = [
        (1.38, 3.57),
        (1.40, 3.70),
        (1.46, 3.80),
        (1.55, 3.87),
        (1.60, 3.92),
        (1.62, 4.0),
        (1.62, 4.12),
        (1.59, 4.19),
        (1.53, 4.23),
        (0.02, 4.23),
    ]
    s.turned(head, looks.CEMENT, 0, wide, 1.5)
    # A plate with the names of those who paid for it.
    s.box((-0.62, 0.62), (-1.42, -1.33), (2.15, 2.75), looks.TIN, 0, 0.015, 2)
    animal(s, 4.215, 3.9)


def animal(s, foot, high):
    """The zebu of the game, smoothed, as a sculptor of the town would have cast it."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(ZEBU))
    fresh = [thing for thing in bpy.data.objects if thing not in before]
    for thing in fresh:
        if thing.type == "ARMATURE":
            thing.data.pose_position = "REST"
    body = next(thing for thing in fresh if thing.type == "MESH" and len(thing.data.polygons) > 300)
    bpy.context.view_layer.update()
    shape = bmesh.new()
    seen = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    shape.from_mesh(seen.to_mesh())
    shape.transform(body.matrix_world)
    bmesh.ops.remove_doubles(shape, verts=shape.verts, dist=1e-4)
    plain = bpy.data.meshes.new("zebu")
    shape.to_mesh(plain)
    shape.free()
    thing = bpy.data.objects.new("zebu", plain)
    bpy.context.scene.collection.objects.link(thing)
    solid = thing.modifiers.new("solid", "REMESH")
    solid.mode, solid.voxel_size = "VOXEL", 0.0075
    smooth = thing.modifiers.new("smooth", "SMOOTH")
    smooth.factor, smooth.iterations = 0.5, 6
    less = thing.modifiers.new("less", "DECIMATE")
    less.ratio = 0.12
    bpy.context.view_layer.update()
    mesh = thing.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    points = [v.co.copy() for v in mesh.vertices]
    low, top = (Vector(f(p[i] for p in points) for i in range(3)) for f in (min, max))
    size, middle = high / (top.z - low.z), (low + top) / 2
    place = moved(z=foot, turn=math.pi / 2) @ Matrix.Scale(size, 4) @ Matrix.Translation((-middle.x, -middle.y, -low.z))
    with s.at(place):
        verts = [s.vert(p) for p in points]
    # Two triangles on the same three corners are a flat scrap of the simpler shape: both go.
    corners = Counter(frozenset(polygon.vertices) for polygon in mesh.polygons)
    kept = [polygon for polygon in mesh.polygons if corners[frozenset(polygon.vertices)] == 1]
    faces = [s.mesh.faces.new([verts[i] for i in polygon.vertices]) for polygon in kept]
    bmesh.ops.delete(s.mesh, geom=[v for v in verts if not v.link_faces], context="VERTS")
    dark = [f for f in faces if f.calc_center_median().z < foot + 0.17]
    s.close(faces, WHITE)
    s.paint(dark, BLACK)
    for one in [*fresh, thing]:
        bpy.data.objects.remove(one)
