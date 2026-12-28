"""The copies of a finished building that show from more than 110 and 220 metres away, each with a small picture.

At 220 metres, a pixel of a large screen is as wide as a hand. So the waves of a roof become flat, and a picture
holds what they looked like.
"""

import math

import bmesh
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils.geometry import convex_hull_2d

from .layout import ALL_OVER, corners_of, groups, lay_out, openness
from .parts import SAME, Copy, add_boxes, boxes_apart, in_parts, parts_of, pull_apart

# Only what has a name that starts so shows from that far away.
KIND = "building-"
# How far the picture looks for the building, in front of the copy and behind it, in metres.
BEFORE, BEHIND = 0.2, 0.5

# With its boxes, no copy has more triangles than this.
MOST = 17_500
# Each face fills so many pixels of the picture. A pipe or a frame that covers none would take the colour of a neighbour.
SEEN = 2.0
STEPS = (650, 950, 1_400, 2_000, 2_800, 4_000, 5_600, 8_000, 11_000)
AFAR = Copy("afar", 0.035, 0.25, 0.75, 0.2, 0.03, 0.1, math.inf, math.inf, math.inf, STEPS, 256, 7)
HALFWAY = Copy("halfway", 0.018, 0.15, 0.92, 0.07, 0.015, 0.05, 0.2, 0.4, 0.4, STEPS[1:] + (14_000,), 512, 12)


def squares_of(triangles, square):
    """How many squares of this size these triangles touch, from many places on each one."""
    lengths = np.linalg.norm(np.roll(triangles, -1, 1) - triangles, axis=2)
    # The shortest side first: most triangles of a wave are long and narrow.
    first = (np.argmin(lengths, 1)[:, None] + np.arange(3)) % 3
    start, second, third = np.moveaxis(np.take_along_axis(triangles, first[:, :, None], 1), 1, 0)
    sides = np.stack([second - start, third - start])
    # Those of about the same size are done together.
    steps = 2 ** np.ceil(np.log2(np.maximum(np.linalg.norm(sides, axis=2) / square * 1.5, 1))).astype(int)
    found = []
    for counts in np.unique(steps, axis=1).T:
        one, other = np.meshgrid(*(np.arange(count + 1) / count for count in counts))
        inside = one + other <= 1.0001
        some = np.all(steps == counts[:, None], axis=0)
        ways = one[inside][:, None] * sides[0][some][:, None] + other[inside][:, None] * sides[1][some][:, None]
        squares = np.floor((start[some][:, None] + ways) / square).astype(np.int64)
        found.append(np.unique(squares[:, :, 0] * 1_000_003 + squares[:, :, 1]))
    return len(np.unique(np.concatenate(found)))


def is_a_board(points, faces, kind):
    """Whether these faces, seen together, look like one board."""
    used = points[np.unique(faces)]
    middle = used.mean(0)
    axes = np.linalg.eigh((used - middle).T @ (used - middle))[1]
    sides = np.ptp((used - middle) @ axes, axis=0)
    long, wide = max(sides[1:]), min(sides[1:])
    if sides[0] > kind.thick or wide < kind.thin or long < kind.short:
        return False
    flat = ((points - middle) @ axes)[:, 1:]
    around = outline(flat[np.unique(faces)])
    return squares_of(flat[faces], kind.square) > kind.filled * squares_of(around, kind.square)


def outline(flat):
    """The triangles of the outline around the places."""
    order = convex_hull_2d(flat.tolist())
    return np.array([[flat[order[0]], flat[one], flat[other]] for one, other in zip(order[1:], order[2:])])


def boards(points, parts, kind):
    """The parts that look like a board together, board by board. Those in one row that make none are split in two."""
    if is_a_board(points, np.concatenate([part.faces for part in parts]), kind):
        return [parts]
    if len(parts) == 1:
        return []
    middles = np.array([part.middle for part in parts])
    along = middles[:, np.argmax(np.ptp(middles, axis=0))]
    order = np.argsort(along, kind="stable")
    half = len(order) // 2
    return [board for some in (order[:half], order[half:]) for board in boards(points, [parts[i] for i in some], kind)]


def joined(thing, kind=AFAR):
    """A copy of the building in one colour, with a board in place of what is thin."""
    copy = thing.copy()
    copy.data = thing.data.copy()
    copy.name = copy.data.name = f"{thing.name}-{kind.ending}"
    bpy.context.scene.collection.objects.link(copy)
    shape = bmesh.new()
    shape.from_mesh(copy.data)
    for layer in list(shape.loops.layers.uv):
        shape.loops.layers.uv.remove(layer)
    # The file has a corner more than once where its colour or its light changes.
    bmesh.ops.remove_doubles(shape, verts=shape.verts, dist=SAME)
    if kind.post < math.inf:
        pull_apart(shape)
    shape.to_mesh(copy.data)
    points, parts = in_parts(copy.data, kind)
    joining = [part for part in parts if part.may_join()]
    pairs = [(i, j) for i, one in enumerate(joining) for j in range(i) if one.is_beside(joining[j], kind.thick)]
    group = groups(len(joining), pairs)
    rows = [[joining[i] for i in np.nonzero(group == one)[0]] for one in np.unique(group)]
    as_boards = [board for row in rows for board in boards(points, row, kind)]
    gone = [part.verts for part in parts if part.is_gone] + [part.verts for board in as_boards for part in board]
    shape.verts.ensure_lookup_table()
    gone = [shape.verts[i] for i in set(np.concatenate(gone).tolist())] if gone else []
    bmesh.ops.delete(shape, geom=gone, context="VERTS")
    for board in as_boards:
        corners = [shape.verts.new(place) for part in board for place in points[part.verts]]
        made = bmesh.ops.convex_hull(shape, input=corners)
        inside = {vert for vert in made["geom_interior"] + made["geom_unused"] if isinstance(vert, bmesh.types.BMVert)}
        bmesh.ops.delete(shape, geom=list(inside), context="VERTS")
    bmesh.ops.triangulate(shape, faces=shape.faces[:])
    shape.to_mesh(copy.data)
    shape.free()
    copy.data.materials.clear()
    for name in ("custom_normal", "sharp_edge", "sharp_face"):
        if name in copy.data.attributes:
            copy.data.attributes.remove(copy.data.attributes[name])
    return copy


def how_far_off(places, mesh):
    points, order = corners_of(mesh)
    tree = BVHTree.FromPolygons(points.tolist(), order.tolist())
    return np.array([tree.find_nearest(place)[3] for place in places])


def fewer(whole, kind=AFAR):
    """Joins faces until the building would look different with fewer."""
    boxes = boxes_apart(whole, kind)
    count = len(whole.data.polygons)
    points, order = corners_of(whole.data)
    places = points[:: max(1, len(points) // 6_000)].tolist()
    middles = points[order].mean(1).tolist() if kind.farthest < math.inf else []
    room = MOST - 12 * len(boxes)
    for most in (min(step, room) for step in kind.steps):
        copy = whole.copy()
        copy.data = whole.data.copy()
        bpy.context.scene.collection.objects.link(copy)
        joins = copy.modifiers.new("fewer", "DECIMATE")
        joins.ratio = min(1.0, most / count)
        joins.use_collapse_triangulate = True
        with bpy.context.temp_override(object=copy, active_object=copy, selected_objects=[copy]):
            bpy.ops.object.modifier_apply(modifier="fewer")
        off = np.percentile(how_far_off(places, copy.data), 99)
        farthest = how_far_off(middles, copy.data).max(initial=0)
        if (off < kind.off and farthest < kind.farthest) or most in (kind.steps[-1], room):
            break
        bpy.data.objects.remove(copy)
    add_boxes(copy.data, boxes)
    copy.data.validate()
    print(kind.ending.upper(), whole.name, count, "to", len(copy.data.polygons), f"triangles, {off * 100:.0f} cm off")
    return copy


def turn_outwards(mesh):
    """Turns each part so that its front is the side that sees more of the street. Most sheets have only one layer,
    whose front may look into the house. There, the picture would show what is inside."""
    points, order = corners_of(mesh)
    cross = np.cross(points[order[:, 1]] - points[order[:, 0]], points[order[:, 2]] - points[order[:, 0]])
    area = np.linalg.norm(cross, axis=1)
    normals = cross / np.maximum(area, 1e-12)[:, None]
    gain = (openness(points, order, normals) - openness(points, order, -normals)) * area
    shape = bmesh.new()
    shape.from_mesh(mesh)
    shape.faces.ensure_lookup_table()
    number = np.empty(len(points), int)
    for i, part in enumerate(parts_of(mesh)):
        number[part] = i
    of_face = number[order[:, 0]]
    is_open = np.zeros(len(points), bool)
    for edge in shape.edges:
        if edge.is_boundary:
            is_open[number[edge.verts[0].index]] = True
    parts = len(np.unique(number))
    better = (np.bincount(of_face, gain, parts) < 0) & is_open[:parts]
    bmesh.ops.reverse_faces(shape, faces=[shape.faces[i] for i in np.nonzero(better[of_face])[0]])
    shape.to_mesh(mesh)
    shape.free()


def lay_out_sharp(thing, kind):
    """Lays the faces out in the smallest picture that is sharp enough. Gives back the pixels along its side."""
    # The layout fills about half of the picture.
    side = kind.per_metre * math.sqrt(sum(face.area for face in thing.data.polygons) / 0.5)
    for pixels in (kind.pixels, 2 * kind.pixels, 4 * kind.pixels):
        if (pixels >= side or pixels == 4 * kind.pixels) and lay_out(thing, pixels, ALL_OVER, SEEN, True) is not None:
            return pixels
        while thing.data.uv_layers:
            thing.data.uv_layers.remove(thing.data.uv_layers[0])
    raise ValueError(f"{thing.name} has too many small faces for its picture")


def shining(picture):
    """A material that shows the picture without any light."""
    made = bpy.data.materials.new("shining")
    made.use_nodes = True
    nodes, links = made.node_tree.nodes, made.node_tree.links
    source, light = nodes.new("ShaderNodeTexImage"), nodes.new("ShaderNodeEmission")
    source.image = picture
    links.new(source.outputs["Color"], light.inputs["Color"])
    links.new(light.outputs[0], nodes["Material Output"].inputs["Surface"])
    return made


def fill(image):
    """Spreads the colours into the places that no face shows, so that no edge turns dark in a smaller copy."""
    wide, high = image.size
    seen = np.empty(wide * high * 4, np.float32)
    image.pixels.foreach_get(seen)
    seen = seen.reshape(high, wide, 4)
    known = seen[:, :, 3] > 0.5
    seen[~known] = 0
    while known.any() and not known.all():
        around, count = np.zeros((high, wide, 3), np.float32), np.zeros((high, wide), np.float32)
        for step, axis in ((1, 0), (-1, 0), (1, 1), (-1, 1)):
            has = np.roll(known, step, axis)
            around += np.roll(seen[:, :, :3], step, axis) * has[:, :, None]
            count += has
        fresh = ~known & (count > 0)
        seen[fresh, :3] = around[fresh] / count[fresh][:, None]
        known |= fresh
    seen[:, :, 3] = 1
    image.pixels.foreach_set(seen.ravel())
    image.update()


def smooth(copy):
    """Makes what is round shine as one. A large face counts more than its small neighbours, so that it stays flat."""
    copy.data.polygons.foreach_set("use_smooth", np.ones(len(copy.data.polygons), bool))
    copy.data.set_sharp_from_angle(angle=0.6)
    weighs = copy.modifiers.new("weighs", "WEIGHTED_NORMAL")
    weighs.keep_sharp = True
    with bpy.context.temp_override(object=copy, active_object=copy, selected_objects=[copy]):
        bpy.ops.object.modifier_apply(modifier="weighs")


def paint(copy, thing, picture, shown, kind):
    """Gives the copy a small picture of what the building looks like at each place."""
    bpy.ops.object.select_all(action="DESELECT")
    pixels = lay_out_sharp(copy, kind)
    # The picture is taken straight onto each face. Along smooth normals, a window would lean and break in two.
    copy.data.polygons.foreach_set("use_smooth", np.zeros(len(copy.data.polygons), bool))
    thing.data.materials.clear()
    thing.data.materials.append(shining(picture))
    image = bpy.data.images.new(copy.name, pixels, pixels, alpha=True)
    material = shown(copy.name, image)
    copy.data.materials.append(material)
    nodes = material.node_tree.nodes
    nodes.active = next(node for node in nodes if node.type == "TEX_IMAGE")
    scene = bpy.context.scene
    scene.render.engine, scene.cycles.device, scene.cycles.samples = "CYCLES", "CPU", 32
    scene.cycles.use_denoising = False
    scene.render.bake.margin, scene.render.bake.margin_type = 2, "EXTEND"
    bpy.ops.object.select_all(action="DESELECT")
    for each in (thing, copy):
        each.select_set(True)
    bpy.context.view_layer.objects.active = copy
    bpy.ops.object.bake(
        type="EMIT", use_selected_to_active=True, cage_extrusion=BEFORE, max_ray_distance=BEFORE + BEHIND
    )
    fill(image)
    image.pack()
    smooth(copy)


def lesser_copy(thing, picture, shown, kind):
    """The copy of a building that wears `picture`. `shown` makes a material that shows a picture."""
    whole = joined(thing, kind)
    copy = fewer(whole, kind)
    bpy.data.objects.remove(whole)
    copy.name = copy.data.name = f"{thing.name}-{kind.ending}"
    turn_outwards(copy.data)
    paint(copy, thing, picture, shown, kind)
    return copy
