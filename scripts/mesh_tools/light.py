"""The light copy of a mesh, with fewer triangles for the slowest phones."""

from collections import Counter

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from mesh_tools.shape import Rejected, find_parts, longest_side

# A part of a light copy with this many triangles or fewer keeps all of them.
SIMPLE = 24
# The share of its triangles that a larger part needs in a light copy to keep its shape.
KEPT = 0.3
# Two texels closer than this in Lab are one colour.
SAME_COLOUR = 1.0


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


def keep_largest(mesh, most):
    """Removes the parts with the least surface, simple or not, until the light copy can fit. A building with a painted surface keeps its walls, and loses its bars and bolts."""
    parts = sorted(find_parts(mesh), key=lambda part: sum(face.calc_area() for face in part))
    # A simple part keeps all of its triangles, and a larger one some of them.
    costs = [len(part) if len(part) <= SIMPLE else KEPT * len(part) for part in parts]
    over = sum(costs) - most
    gone = []
    for part, cost in zip(parts, costs):
        if over <= 0:
            break
        over -= cost
        gone += part
    bmesh.ops.delete(mesh, geom=gone, context="FACES")


def save_light(data, target, most, scraps=0, plain=None, largest=False):
    """Writes one object of at most this many triangles. It has no texture: that of the whole mesh fits it.

    It loses the pieces that are shorter than `scraps` metres, whichever way they lie.
    With `largest`, it also loses those with the least surface.
    """
    mesh = bmesh.new()
    mesh.from_mesh(data)
    # The file has a point for each side of a seam. Apart, they would open when their triangles go.
    bmesh.ops.remove_doubles(mesh, verts=mesh.verts, dist=1e-5)
    bmesh.ops.triangulate(mesh, faces=mesh.faces)
    small = [part for part in find_parts(mesh) if longest_side(part) < scraps]
    bmesh.ops.delete(mesh, geom=[face for part in small for face in part], context="FACES")
    if largest:
        keep_largest(mesh, most)
    elif plain:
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
