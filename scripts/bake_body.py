"""Puts the pictures of a detailed person or animal on a light body, on the skeleton of the one before.

Run it inside Blender: `bake_body.py -- BEFORE.glb DETAILED.glb AFTER.glb [--triangles 6000]`.
BEFORE gives the skeleton, its clips and how each point follows the bones. DETAILED stands in the
same pose, with any number of triangles. AFTER shows its colours and the shade in its folds, with
few triangles. The other coats of BEFORE, the files `BEFORE-<coat>.png`, get the new layout too.
"""

import argparse
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils.kdtree import KDTree

sys.path.insert(0, str(Path(__file__).parent))
from mesh_tools.colours import to_lab, to_srgb
from mesh_tools.texture import new_image, save_original

# The picture that the body gets, in pixels.
SIZE = 2048
# How far the detailed surface may be from the light one, in shares of the height.
REACH = 0.006
# The bones of the face and the hands, and how much sharper they are than the rest.
FINE_BONES = ("Head", "Hand", "head", "jaw", "lid.L", "lid.R")
SHARPER = {"person": 1.7, "animal": 1.4}
# The share of the triangles that they keep, and how many times to try for it.
FINE_SHARE, TRIES = {"person": 0.4, "animal": 0.3}, 7
# The share of the shade in the folds that the colours keep.
SHADE = 0.45
# What is nearer than this shades a fold, in shares of the height.
FOLD = 0.09
# How many texels around each piece have its colour.
GUTTER = 8
MOST_BONES = 4
# How far the body before may be from the new one, in metres, when it gives its coats.
COAT_REACH = 0.05
# How far to look for the same colour, in texels, and in which steps. A far one counts less.
SEARCH, SEARCH_STEP, FAR = 24, 2, 0.15
# How many texels around count when it compares two places, and the cost of a place without a colour.
AROUND, LOST = 9, 2000
# The width over which a difference in tone goes away, in texels.
TONE = 61


def load(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    fresh = [thing for thing in bpy.data.objects if thing not in before]
    bodies = [thing for thing in fresh if thing.type == "MESH" and thing.data.materials]
    return max(bodies, key=lambda thing: len(thing.data.polygons)), next((thing for thing in fresh if thing.type == "ARMATURE"), None)


def only(*things):
    bpy.ops.object.select_all(action="DESELECT")
    for thing in things:
        thing.select_set(True)
    bpy.context.view_layer.objects.active = things[-1]


def points(thing):
    return np.array([thing.matrix_world @ vert.co for vert in thing.data.vertices])


def stand_like(body, model):
    """Gives the body the height, the middle and the ground of the model."""
    here, there = points(body), points(model)
    scale = np.ptp(there[:, 2]) / np.ptp(here[:, 2])
    middle = [(cloud.min(axis=0) + cloud.max(axis=0)) / 2 for cloud in (here, there)]
    moved = (here - [*middle[0][:2], here[:, 2].min()]) * scale + [*middle[1][:2], there[:, 2].min()]
    body.matrix_world.identity()
    body.data.vertices.foreach_set("co", moved.astype(np.float32).ravel())


def join_corners(body):
    """Makes one skin of a file that has a point for each side of a seam."""
    body.data.transform(body.matrix_world)
    body.matrix_world.identity()
    only(body)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.remove_doubles(threshold=1e-5)
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    body.data.shade_smooth()


def follow(body, model):
    """Copies how each point follows the bones, from the nearest place of the model."""
    copy = body.modifiers.new("Follow", "DATA_TRANSFER")
    copy.object = model
    copy.use_vert_data = True
    copy.data_types_verts = {"VGROUP_WEIGHTS"}
    copy.vert_mapping = "POLYINTERP_NEAREST"
    only(body)
    bpy.ops.object.datalayout_transfer(modifier=copy.name)
    bpy.ops.object.modifier_apply(modifier=copy.name)


def tidy_weights(body):
    bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL", limit=MOST_BONES)
    bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL", lock_active=False)
    bpy.ops.object.vertex_group_clean(group_select_mode="ALL", limit=0)


def fine_points(body):
    names = {group.index for group in body.vertex_groups if group.name.endswith(FINE_BONES)}
    return {vert.index for vert in body.data.vertices if sum(group.weight for group in vert.groups if group.group in names) > 0.5}


def lighter(body, most, kind):
    """Takes triangles away. The face and hands keep their share of them, and the rest stays round."""
    fine = fine_points(body)
    whole = body.data
    low, high = 0.0, 1.0
    for _ in range(TRIES):
        spare = (low + high) / 2
        body.data = whole.copy()
        fewer_triangles(body, most, fine, spare)
        kept = fine_points(body)
        share = np.mean([all(vert in kept for vert in face.vertices) for face in body.data.polygons])
        low, high = (spare, high) if share > FINE_SHARE[kind] else (low, spare)
    body.data.validate()


def fewer_triangles(body, most, fine, spare):
    """Joins corners until `most` triangles are left. The fine ones go at the pace `spare`, from 0 to 1."""
    group = body.vertex_groups.new(name="spare")
    group.add([vert.index for vert in body.data.vertices if vert.index not in fine], 1, "REPLACE")
    group.add(sorted(fine), spare, "REPLACE")
    only(body)
    fewer = body.modifiers.new("Fewer", "DECIMATE")
    fewer.vertex_group = "spare"
    fewer.ratio = most / len(body.data.polygons)
    fewer.use_collapse_triangulate = True
    bpy.ops.object.modifier_apply(modifier=fewer.name)
    body.vertex_groups.remove(body.vertex_groups["spare"])


def lay_out(body, kind):
    """Cuts the surface into flat pieces for the picture. The face and hands get more of it."""
    only(body)
    while body.data.uv_layers:
        body.data.uv_layers.remove(body.data.uv_layers[0])
    body.data.uv_layers.new(name="UVMap")
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=1.2, island_margin=0.0, area_weight=0.5)
    # A fold may lie on itself in the picture, and would show the colours of the other place.
    bpy.context.tool_settings.use_uv_select_sync = True
    for limit in (0.8, 0.4, 0.1):
        bpy.ops.mesh.select_all(action="DESELECT")
        bpy.ops.uv.select_overlap()
        if not body.data.count_selected_items()[2]:
            break
        bpy.ops.uv.smart_project(angle_limit=limit, island_margin=0.0, area_weight=0.5)
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.average_islands_scale()
        bpy.ops.uv.pack_islands(rotate=False, margin=0.001, shape_method="AABB")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.object.mode_set(mode="OBJECT")
    fine = fine_points(body)
    uv = body.data.uv_layers[0].data
    for island in islands(body.data):
        share = sum(all(vert in fine for vert in body.data.polygons[face].vertices) for face in island) / len(island)
        if share > 0.5:
            for face in island:
                for loop in body.data.polygons[face].loop_indices:
                    uv[loop].uv = uv[loop].uv * SHARPER[kind]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=True, margin=6 / SIZE, margin_method="FRACTION")
    bpy.ops.object.mode_set(mode="OBJECT")


def islands(mesh):
    """Lists the pieces of the picture, as the numbers of their faces."""
    uv = mesh.uv_layers[0].data
    leader = list(range(len(mesh.polygons)))

    def find(face):
        while leader[face] != face:
            leader[face] = face = leader[leader[face]]
        return face

    seen = {}
    for face in mesh.polygons:
        for vert, loop in zip(face.vertices, face.loop_indices):
            key = (vert, round(uv[loop].uv[0], 5), round(uv[loop].uv[1], 5))
            leader[find(seen.setdefault(key, face.index))] = find(face.index)
    pieces = {}
    for face in range(len(leader)):
        pieces.setdefault(find(face), []).append(face)
    return list(pieces.values())


def take(body, source, reach, kind, samples=1, plain=False, margin=GUTTER):
    """Bakes one picture of the source, or of the body itself, on the body. Returns its pixels."""
    material = body.data.materials[0]
    picture = next(node for node in material.node_tree.nodes if node.type == "TEX_IMAGE")
    material.node_tree.nodes.active = picture
    picture.image = bpy.data.images.new("taken", SIZE, SIZE, alpha=False, float_buffer=source is None)
    if plain:
        picture.image.colorspace_settings.name = "Non-Color"
    only(*filter(None, (source, body)))
    bpy.context.scene.cycles.samples = samples
    bpy.ops.object.bake(**kind, use_selected_to_active=source is not None, cage_extrusion=reach, max_ray_distance=2 * reach, margin=margin)
    pixels = np.empty(SIZE * SIZE * 4, np.float32)
    picture.image.pixels.foreach_get(pixels)
    return pixels.reshape(SIZE, SIZE, 4)[..., :3]


def take_near(body, source, kind, **options):
    """Bakes what is near. A texel that finds nothing, such as at a thin hem, copies the nearest that did."""
    colour = take(body, source, REACH * source.dimensions.z, kind, margin=0, **options)
    place, used = places(body)
    lost = used & grown(colour.max(axis=-1) == 0, 2)
    found = np.argwhere(used & ~lost)[::5]
    tree = KDTree(len(found))
    for number, (row, column) in enumerate(found):
        tree.insert(place[row, column], number)
    tree.balance()
    for row, column in np.argwhere(lost):
        near = found[[number for _, number, _ in tree.find_n(place[row, column], 6)]]
        colour[row, column] = colour[near[:, 0], near[:, 1]].mean(axis=0)
    return spread(colour, used, GUTTER)


def spread(colour, known, steps):
    """Paints the gutter around each piece with the colour of its edge."""
    colour = np.where(known[..., None], colour, 0)
    for _ in range(steps):
        sides = [(axis, step) for axis in (0, 1) for step in (-1, 1)]
        count = sum(np.roll(known, step, axis).astype(np.float32) for axis, step in sides)
        total = sum(np.roll(colour, step, axis) for axis, step in sides)
        fresh = ~known & (count > 0)
        colour[fresh] = total[fresh] / count[fresh][:, None]
        known = known | fresh
    return colour


def grown(mask, steps):
    for _ in range(steps):
        mask = mask | np.roll(mask, 1, 0) | np.roll(mask, -1, 0) | np.roll(mask, 1, 1) | np.roll(mask, -1, 1)
    return mask


def places(body):
    """Where each texel is on the body, and which ones the body uses."""
    place = take(body, None, 0, {"type": "POSITION"}, plain=True, margin=0)
    return place, np.abs(place).max(axis=-1) > 0


def soften(picture, width):
    """The mean of the texels around each one, in a square of about this width."""
    for axis in (0, 1):
        line = np.cumsum(np.concatenate([np.roll(picture, width // 2 + 1, axis=axis), np.roll(picture, width // 2 + 1, axis=axis)], axis=axis), axis=axis)
        size = picture.shape[axis]
        picture = (np.take(line, np.arange(width, width + size), axis=axis) - np.take(line, np.arange(size), axis=axis)) / width
    return picture


def nearest_like(wanted, had, seen):
    """For each texel, the place nearby that looked the same on the person before, with what is around it.

    The hems and cuffs of the two bodies are a few centimetres apart, so the same place is not enough.
    """
    size = len(wanted)
    rows, columns = np.indices((size, size), np.int32)
    best, place = np.full((size, size), np.inf, np.float32), np.stack([rows, columns])
    for down in range(-SEARCH, SEARCH + 1, SEARCH_STEP):
        for right in range(-SEARCH, SEARCH + 1, SEARCH_STEP):
            there = np.roll(seen, (-down, -right), axis=(0, 1))
            cost = ((wanted - np.roll(had, (-down, -right), axis=(0, 1))) ** 2).sum(axis=-1)
            cost = soften(np.where(there, cost, LOST), AROUND) + (down**2 + right**2) * FAR
            better = there & (cost < best)
            best[better] = cost[better]
            place[0][better] = (rows[better] + down) % size
            place[1][better] = (columns[better] + right) % size
    return place


def show_picture(thing, image):
    for node in thing.data.materials[0].node_tree.nodes:
        if node.type == "TEX_IMAGE":
            node.image = image


def dress(body, old, colour, coats):
    """Paints the other clothes and skins of the person before on the new body."""
    if not coats:
        return {}
    kind = {"type": "DIFFUSE", "pass_filter": {"COLOR"}}

    def small(picture):
        """Half the size is sharp enough to find a place, and four times faster."""
        return picture.reshape(SIZE // 2, 2, SIZE // 2, 2, 3).mean(axis=(1, 3)).astype(np.float32)

    before = take(body, old, COAT_REACH, kind)
    seen = small(before).max(axis=-1) > 0
    had, fine = to_lab(small(before)), to_lab(colour)
    wanted = small(fine)
    rows, columns = nearest_like(wanted.astype(np.float32), had.astype(np.float32), seen)
    # The two bodies differ a little in tone. The coat keeps its own, and takes only the fine detail.
    detail = fine - np.kron(soften(had[rows, columns] + soften(wanted - had[rows, columns], TONE), 3), np.ones((2, 2, 1)))
    dressed = {}
    for name, path in coats.items():
        show_picture(old, bpy.data.images.load(str(path)))
        coat = to_lab(small(take(body, old, COAT_REACH, kind)))
        dressed[name] = np.clip(to_srgb(np.kron(soften(coat[rows, columns], 3), np.ones((2, 2, 1))) + detail), 0, 1)
    return dressed


def show_shade(detailed):
    """Makes the detailed body glow where its folds are open, whatever stands around it."""
    material = bpy.data.materials.new("Shade")
    material.use_nodes = True
    nodes, links = material.node_tree.nodes, material.node_tree.links
    nodes.clear()
    fold, glow, out = (nodes.new(f"ShaderNode{kind}") for kind in ("AmbientOcclusion", "Emission", "OutputMaterial"))
    fold.only_local = True
    fold.samples = 16
    fold.inputs["Distance"].default_value = FOLD * detailed.dimensions.z
    links.new(fold.outputs["AO"], glow.inputs["Color"])
    links.new(glow.outputs[0], out.inputs["Surface"])
    detailed.data.materials.clear()
    detailed.data.materials.append(material)


def bake(body, detailed, old, coats):
    """Takes the colours of the detailed person, and a part of the shade in its folds. Returns the coats."""
    material = bpy.data.materials.new("Material_0")
    material.use_nodes = True
    nodes = material.node_tree.nodes
    body.data.materials.clear()
    body.data.materials.append(material)
    bpy.context.scene.render.engine = "CYCLES"
    picture = nodes.new("ShaderNodeTexImage")
    colour = take_near(body, detailed, {"type": "DIFFUSE", "pass_filter": {"COLOR"}})
    show_shade(detailed)
    shade = take_near(body, detailed, {"type": "EMIT"}, samples=4, plain=True)[..., :1]
    shade = 1 - SHADE * (1 - np.clip(shade, 0, 1))
    dressed = {name: coat * shade for name, coat in dress(body, old, colour, coats).items()}
    picture.image = new_image("colour", colour * shade)
    picture.image.pack()
    surface = nodes["Principled BSDF"]
    surface.inputs["Roughness"].default_value = 0.85
    material.node_tree.links.new(picture.outputs[0], surface.inputs["Base Color"])
    return dressed


def wear(body, skeleton):
    """Hangs the body from the skeleton, and keeps its place: an animal has its skeleton above the ground."""
    body.data.transform(skeleton.matrix_world.inverted())
    body.parent = skeleton
    body.modifiers.new("Armature", "ARMATURE").object = skeleton


def main():
    options = argparse.ArgumentParser()
    options.add_argument("before", type=Path)
    options.add_argument("detailed", type=Path)
    options.add_argument("after", type=Path)
    options.add_argument("--triangles", type=int, default=6000)
    options.add_argument("--kind", choices=SHARPER, default="person")
    options.add_argument("--shape", type=Path, help="takes the shape from this file, such as one of comb_hair.py")
    options.add_argument("--here", action="store_true", help="DETAILED already stands in its place, see fit_animal.py")
    options = options.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    # The clips have 30 poses in a second.
    bpy.context.scene.render.fps = 30
    old, skeleton = load(options.before)
    skeleton.data.pose_position = "REST"
    bpy.context.view_layer.update()
    detailed, _ = load(options.detailed)
    if not options.here:
        stand_like(detailed, old)
    join_corners(detailed)
    shape = load(options.shape)[0] if options.shape else detailed
    if options.shape:
        join_corners(shape)
    body = shape.copy()
    body.data = shape.data.copy()
    bpy.context.collection.objects.link(body)
    if options.shape:
        bpy.data.objects.remove(shape)
    follow(body, old)
    lighter(body, options.triangles, options.kind)
    tidy_weights(body)
    lay_out(body, options.kind)
    stem = options.before.stem
    coats = {path.stem.removeprefix(f"{stem}-"): path for path in sorted(options.before.parent.glob(f"{stem}-*.png"))}
    for name, picture in bake(body, detailed, old, coats).items():
        save_original(options.after.with_name(f"{stem}-{name}.png"), picture)
    name = old.name
    for thing in list(bpy.data.objects):
        if thing not in (body, skeleton):
            bpy.data.objects.remove(thing)
    bpy.data.orphans_purge()
    body.name = body.data.name = name
    wear(body, skeleton)
    skeleton.data.pose_position = "POSE"
    bpy.ops.export_scene.gltf(filepath=str(options.after), export_format="GLB", export_animation_mode="ACTIONS")
    print(f"bake-body: {len(body.data.polygons)} triangles")


if __name__ == "__main__":
    main()
