"""Where each face lies in the picture: no two at one place, and more room for what a rider sees."""

import math

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

PADDING = 4
# Where on a triangle one looks around, as shares of its corners.
MIDDLE = np.full((1, 3), 1 / 3)
# For the large triangles of a simple copy: a small thing in front of the middle does not hide the rest.
ALL_OVER = np.vstack([MIDDLE, np.full((3, 3), 0.1) + 0.7 * np.eye(3), np.full((3, 3), 0.45) - 0.35 * np.eye(3)])


def corners_of(mesh):
    points = np.empty(len(mesh.vertices) * 3, np.float32)
    mesh.vertices.foreach_get("co", points)
    order = np.empty(len(mesh.polygons) * 3, np.int32)
    mesh.polygons.foreach_get("vertices", order)
    return points.reshape(-1, 3), order.reshape(-1, 3)


def groups(count, pairs):
    """Joins what touches: gives each of the `count` things the number of its group."""
    root = list(range(count))

    def top(i):
        while root[i] != i:
            root[i] = root[root[i]]
            i = root[i]
        return i

    for a, b in pairs:
        root[top(b)] = top(a)
    return np.array([top(i) for i in range(count)])


def openness(points, order, normals, ways=18, spots=MIDDLE):
    """How much of the sky and the street each face sees, from 0 to 1, at the best of these spots."""
    tree = BVHTree.FromPolygons(points.tolist(), order.tolist())
    golden = math.pi * (3 - math.sqrt(5))
    around = [
        Vector((math.cos(golden * i) * r, math.sin(golden * i) * r, z))
        for i in range(ways)
        for z in [1 - 2 * (i + 0.5) / ways]
        for r in [math.sqrt(1 - z * z)]
    ]
    seen = np.zeros(len(order))
    for i, corners in enumerate(points[order]):
        normal = Vector(normals[i])
        facing = [way if way.dot(normal) > 0 else -way for way in around]
        for spot in spots @ corners:
            free = sum(tree.ray_cast(Vector(spot) + normal * 0.004, way, 4.0)[0] is None for way in facing)
            seen[i] = max(seen[i], free / ways)
    return seen


def weights(points, order, normals, spots):
    middle = points[order].mean(1)
    seen = openness(points, order, normals, spots=spots)
    weight = np.where(normals[:, 1] < -0.3, 1.35, np.where(normals[:, 1] > 0.6, 0.7, 1.0))
    weight *= np.where(middle[:, 2] < 2.6, 1.25, 0.9)
    weight *= np.where(normals[:, 2] < -0.6, 0.55, 1.0)
    return weight * np.where(seen < 0.02, 0.12, np.where(seen < 0.15, 0.5, 1.0)), seen


def turned_flat(points):
    """The turn with the smallest box around the points, long side first."""
    hull = points[np.argsort(points[:, 0])[:: max(1, len(points) // 60)]]
    best = None
    for angle in np.linspace(0, math.pi / 2, 46)[:-1]:
        turn = np.array([[math.cos(angle), -math.sin(angle)], [math.sin(angle), math.cos(angle)]])
        size = np.ptp(hull @ turn, axis=0)
        if best is None or size[0] * size[1] < best[0]:
            best = (size[0] * size[1], turn)
    points = points @ best[1]
    if np.ptp(points[:, 1]) > np.ptp(points[:, 0]):
        points = points[:, ::-1] * [1, -1]
    return points - points.min(0)


def shelves(sizes, scale, pixels, least):
    """Places boxes in rows, the highest first. None when they do not fit. No side is shorter than `least` pixels."""
    x = y = row = 0
    found = []
    for wide, high in sizes:
        a, b = max(least, wide * scale) + PADDING, max(least, high * scale) + PADDING
        if a > pixels:
            return None
        if x + a > pixels:
            x, y, row = 0, y + row, 0
        row = max(row, b)
        found.append((x + PADDING / 2, y + PADDING / 2))
        x += a
    return found if y + row <= pixels else None


def lay_out(thing, pixels, spots=MIDDLE, least=1.0, stretches=False):
    """Makes the layout `picture` of a mesh of triangles. Gives back how open each face is.

    Gives back None when the picture is too small for so many faces. Each group of faces gets room for `least` pixels
    along each side. When `stretches` is set, it also fills them.
    """
    mesh = thing.data
    points, order = corners_of(mesh)
    cross = np.cross(points[order[:, 1]] - points[order[:, 0]], points[order[:, 2]] - points[order[:, 0]])
    area = np.linalg.norm(cross, axis=1) / 2
    weight, seen = weights(points, order, cross / np.maximum(area * 2, 1e-12)[:, None], spots)
    mesh.uv_layers.new(name="picture")
    bpy.context.view_layer.objects.active = thing
    thing.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(56), island_margin=0, correct_aspect=False, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    layer = mesh.uv_layers["picture"]
    flat = np.empty(len(order) * 6, np.float32)
    layer.data.foreach_get("uv", flat)
    flat = flat.reshape(-1, 3, 2).astype(np.float64)
    keys, pairs = {}, []
    for i, face in enumerate(order):
        for vert, (u, v) in zip(face, flat[i]):
            pairs.append((keys.setdefault((int(vert), round(u, 5), round(v, 5)), i), i))
    island = groups(len(order), pairs)
    by_island = np.argsort(island, kind="stable")
    boxes = []
    for faces in np.split(by_island, np.nonzero(np.diff(island[by_island]))[0] + 1):
        place = turned_flat(flat[faces].reshape(-1, 2))
        a, b, c = place[0::3], place[1::3], place[2::3]
        drawn = np.abs((b - a)[:, 0] * (c - a)[:, 1] - (b - a)[:, 1] * (c - a)[:, 0]).sum() / 2
        scale = math.sqrt(area[faces].sum() / max(drawn, 1e-14)) * np.average(weight[faces], weights=area[faces] + 1e-9)
        boxes.append((faces, place * min(scale, 14 / max(np.ptp(place[:, 0]), 1e-9))))
    boxes.sort(key=lambda box: -np.ptp(box[1][:, 1]))
    sizes = [np.ptp(place, axis=0) for _, place in boxes]
    low, high = 1.0, 4000.0
    for _ in range(30):
        middle = math.sqrt(low * high)
        low, high = (middle, high) if shelves(sizes, middle, pixels, least) else (low, middle)
    placed = shelves(sizes, low, pixels, least)
    if placed is None:
        return None
    for (faces, place), at, size in zip(boxes, placed, sizes):
        grown = np.maximum(low, least / np.maximum(size, 1e-9)) if stretches else low
        flat[faces] = ((place * grown + at) / pixels).reshape(-1, 3, 2)
    layer.data.foreach_set("uv", flat.astype(np.float32).ravel())
    print(f"LAYOUT {len(boxes)} islands, {low:.0f} pixels for a metre")
    return seen
