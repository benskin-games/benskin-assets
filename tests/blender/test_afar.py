"""Tests of scripts/buildings/afar.py. They run inside Blender."""

import sys
import unittest
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).parent))
from mesh_helpers import ROOT

sys.path.insert(0, str(ROOT / "scripts"))
from buildings import BUILDINGS
from buildings.afar import HALFWAY, KIND, STEPS, fewer, joined
from small_files import read_glb

# A light copy has 20,000 triangles.
MOST = STEPS[-1]


def corners(path):
    """The lowest and the highest corner of the model in a file, its triangles and the bytes of its picture."""
    description, _ = read_glb(path)
    (mesh,) = description["meshes"]
    (part,) = mesh["primitives"]
    places = description["accessors"][part["attributes"]["POSITION"]]
    pictures = [description["bufferViews"][image["bufferView"]]["byteLength"] for image in description.get("images", [])]
    return np.array(places["min"]), np.array(places["max"]), description["accessors"][part["indices"]]["count"] // 3, pictures


def tree_of(path):
    """The triangles of a model, for rays, and the places at its ends."""
    description, rest = read_glb(path)
    places, order = [], []
    for part in (part for mesh in description["meshes"] for part in mesh["primitives"]):
        found = []
        for number, kind in ((part["attributes"]["POSITION"], "<f4"), (part["indices"], None)):
            accessor = description["accessors"][number]
            view = description["bufferViews"][accessor["bufferView"]]
            kind = kind or {5123: "<u2", 5125: "<u4"}[accessor["componentType"]]
            count = accessor["count"] * (3 if accessor["type"] == "VEC3" else 1)
            start = view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
            found.append(np.frombuffer(rest, kind, count, start).reshape(-1, 3))
        order.append(found[1].astype(int) + sum(map(len, places)))
        places.append(found[0])
    places = np.concatenate(places)
    return BVHTree.FromPolygons(places.tolist(), np.concatenate(order).tolist()), places.min(0), places.max(0)


def depths(tree, low, high, axis, way, count=24):
    """How far one can look into the building from one side, at many places. What is beyond it counts as its far end."""
    across = [i for i in range(3) if i != axis]
    lines = [low[i] + (high[i] - low[i]) * (np.arange(count) + 0.5) / count for i in across]
    ray = np.zeros(3)
    ray[axis] = way
    long, seen = high[axis] - low[axis] + 2, []
    for one in lines[0]:
        for other in lines[1]:
            start = np.zeros(3)
            start[across] = one, other
            start[axis] = low[axis] - 1 if way > 0 else high[axis] + 1
            hit = tree.ray_cast(start, ray, long)[3]
            seen.append(long if hit is None else hit)
    return np.array(seen)


class Files(unittest.TestCase):
    def test_no_wall_and_no_roof_is_lost(self):
        for name in BUILDINGS:
            if not name.startswith(KIND):
                continue
            whole, low, high = tree_of(ROOT / f"models/{name}-fine.glb")
            for ending in ("halfway", "afar"):
                copy, _, _ = tree_of(ROOT / f"models/{name}-fine-{ending}.glb")
                for axis, way in ((0, 1), (0, -1), (2, 1), (2, -1), (1, -1)):
                    one, other = (depths(tree, low, high, axis, way) for tree in (whole, copy))
                    differ = np.mean(np.abs(one - other) > 0.6)
                    self.assertLess(differ, 0.25, f"{name}, {ending}, along {axis} {way}")

    def test_each_building_has_a_copy_with_few_triangles_that_fills_the_same_place(self):
        for name in BUILDINGS:
            if not name.startswith(KIND):
                continue
            low, high, _, _ = corners(ROOT / f"models/{name}-fine.glb")
            low_afar, high_afar, triangles, pictures = corners(ROOT / f"models/{name}-fine-afar.glb")
            self.assertLessEqual(triangles, MOST, name)
            self.assertEqual(len(pictures), 1, f"{name} has a picture of its own")
            # Only thin things reach farther out, such as a rod on a roof.
            self.assertLess(np.abs((high_afar + low_afar - high - low) / 2).max(), 0.6, name)
            self.assertTrue(np.all(high_afar < high + 0.15) and np.all(low_afar > low - 0.15), name)

    def test_each_building_has_a_copy_for_halfway(self):
        for name in BUILDINGS:
            if not name.startswith(KIND):
                continue
            low, high, _, _ = corners(ROOT / f"models/{name}-fine.glb")
            low_half, high_half, triangles, pictures = corners(ROOT / f"models/{name}-fine-halfway.glb")
            # The light copy has 20,000.
            self.assertLess(triangles, 18_000, name)
            self.assertEqual(len(pictures), 1, f"{name} has a picture of its own")
            self.assertTrue(np.all(high_half < high + 0.1) and np.all(low_half > low - 0.1), name)


class Boards(unittest.TestCase):
    def setUp(self):
        bpy.ops.wm.read_factory_settings(use_empty=True)

    def model(self, boxes):
        """A model of upright boxes: for each one, its middle and its size."""
        shape = bmesh.new()
        for middle, size in boxes:
            made = bmesh.ops.create_cube(shape, size=1)
            for vert in made["verts"]:
                vert.co = [m + s * c for m, s, c in zip(middle, size, vert.co)]
        bmesh.ops.triangulate(shape, faces=shape.faces[:])
        mesh = bpy.data.meshes.new("model")
        shape.to_mesh(mesh)
        thing = bpy.data.objects.new("model", mesh)
        bpy.context.scene.collection.objects.link(thing)
        return thing

    def test_the_planks_of_a_wall_become_one_board(self):
        planks = [((0.21 * i, 0, 1), (0.2, 0.02, 2)) for i in range(20)]
        wall = joined(self.model(planks))
        self.assertLess(len(wall.data.polygons), 100)
        points = np.array([v.co for v in wall.data.vertices])
        np.testing.assert_allclose(np.ptp(points, axis=0), (0.21 * 19 + 0.2, 0.02, 2), atol=1e-3)

    def test_the_bars_of_a_fence_stay_apart(self):
        bars = [((0.3 * i, 0, 1), (0.06, 0.06, 2)) for i in range(20)]
        self.assertEqual(len(joined(self.model(bars)).data.polygons), 20 * 12)

    def test_a_railing_keeps_its_gaps_halfway(self):
        bars = [((0.12 * i, 0, 0.5), (0.07, 0.05, 1)) for i in range(20)]
        self.assertEqual(len(joined(self.model(bars), HALFWAY).data.polygons), 20 * 12)

    def test_no_post_is_lost_halfway(self):
        rows = [((0.5 * i, 0.5 * j, 0.25), (0.45, 0.45, 0.5)) for i in range(30) for j in range(30)]
        shape = fewer(joined(self.model([((20, 0, 1), (0.06, 0.06, 2)), *rows]), HALFWAY), HALFWAY)
        corners = [vert.co for vert in shape.data.vertices if vert.co.x > 19]
        np.testing.assert_allclose(np.ptp(corners, axis=0), (0.06, 0.06, 2), atol=1e-3)

    def test_a_window_stays_straight_in_front_of_its_glass(self):
        window = [((0, 0, 0.6), (1.2, 0.12, 1.2)), ((0, 0, 0.6), (1.1, 0.03, 1.1))]
        rows = [((0.5 * i, 9 + 0.5 * j, 0.25), (0.45, 0.45, 0.5)) for i in range(30) for j in range(30)]
        shape = fewer(self.model(window + rows), HALFWAY)
        depths = {round(vert.co.y, 3) for vert in shape.data.vertices if vert.co.y < 5}
        self.assertEqual(depths, {-0.06, 0.06})

    def test_a_door_keeps_the_frame_around_its_leaf(self):
        door = [((0, 0, 1), (1, 0.04, 2)), ((0, 0, 2.03), (1, 0.08, 0.05))]
        rows = [((0.5 * i, 9 + 0.5 * j, 0.25), (0.45, 0.45, 0.5)) for i in range(30) for j in range(30)]
        shape = fewer(self.model(door + rows), HALFWAY)
        top = max(vert.co.z for vert in shape.data.vertices if vert.co.y < 5)
        self.assertAlmostEqual(top, 2.055, 3)

    def test_a_cable_that_hangs_becomes_no_beam(self):
        bits = [((0.5 * i, 0, 3 + 0.2 * (i / 10 - 1) ** 2), (0.51, 0.02, 0.02)) for i in range(21)]
        cable = self.model(bits)
        shape = bmesh.new()
        shape.from_mesh(cable.data)
        bmesh.ops.remove_doubles(shape, verts=shape.verts, dist=0.03)
        shape.to_mesh(cable.data)
        area = sum(face.area for face in fewer(cable, HALFWAY).data.polygons)
        self.assertLess(area, 1.5)

    def test_two_walls_that_meet_make_no_board_across_the_corner(self):
        walls = [((0.21 * i, 0, 1), (0.2, 0.02, 2)) for i in range(15)]
        walls += [((-0.1, 0.12 + 0.21 * i, 1), (0.02, 0.2, 2)) for i in range(15)]
        points = np.array([v.co for v in joined(self.model(walls)).data.vertices])
        self.assertFalse(np.any((points[:, 0] > 0.2) & (points[:, 1] > 0.2)))

    def test_a_wire_is_too_thin_to_show(self):
        there = [((0, 0, 1), (1, 1, 2)), ((3, 0, 1), (4, 0.01, 0.01))]
        self.assertEqual(len(joined(self.model(there)).data.polygons), 12)

    def test_a_copy_has_no_more_triangles_than_it_needs(self):
        self.assertLess(len(fewer(joined(self.model([((0, 0, 1), (3, 3, 2))]))).data.polygons), 13)


if __name__ == "__main__":
    unittest.main(argv=["test_afar"], verbosity=2)
