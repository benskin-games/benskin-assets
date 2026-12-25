"""Tests of scripts/mesh_tools/finer.py. They run inside Blender: `just mesh-tests`."""

import sys
import unittest
from pathlib import Path

import bmesh
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "scripts"))
from mesh_tools.finer import count, make_finer
from mesh_tools.shape import find_parts


def add(mesh, kind, at=(0, 0, 0), **options):
    """Adds a shape whose faces all show one point of the texture. Its height gives the point."""
    verts = getattr(bmesh.ops, f"create_{kind}")(mesh, matrix=Matrix.Translation(at), **options)["verts"]
    uv = mesh.loops.layers.uv.active or mesh.loops.layers.uv.new()
    for loop in {loop for vert in verts for loop in vert.link_loops}:
        loop[uv].uv = (0.2 + at[2] / 2, 0.5)
    return verts


def pipe(mesh, sides=10, radius=0.2, **options):
    return add(mesh, "cone", cap_ends=True, segments=sides, radius1=radius, radius2=radius, depth=0.4, **options)


class Finer(unittest.TestCase):
    def setUp(self):
        self.mesh = bmesh.new()
        self.addCleanup(self.mesh.free)

    def assert_closed(self):
        self.assertTrue(all(len(edge.link_faces) == 2 for edge in self.mesh.edges))

    def test_a_pipe_gets_round_and_never_leaves_its_old_shape(self):
        pipe(self.mesh)
        before = count(self.mesh)
        make_finer(self.mesh, 5000)
        self.assertGreater(count(self.mesh), 4 * before)
        self.assert_closed()
        away = [vert.co.xy.length for vert in self.mesh.verts if vert.co.xy.length > 0.17]
        self.assertLess(max(away), 0.2)
        # A side of the old pipe was 5% closer to the middle than its corners.
        self.assertGreater(min(away) / max(away), 0.97)

    def test_a_box_keeps_its_size_and_gets_a_narrow_bevel(self):
        add(self.mesh, "cube", size=0.5)
        make_finer(self.mesh, 5000)
        self.assert_closed()
        self.assertEqual(count(self.mesh), 44)
        for axis in range(3):
            self.assertAlmostEqual(max(vert.co[axis] for vert in self.mesh.verts), 0.25, places=5)
            self.assertGreater(min(abs(vert.co[axis]) for vert in self.mesh.verts), 0.24)

    def test_an_angular_fruit_becomes_round(self):
        add(self.mesh, "icosphere", subdivisions=1, radius=0.05)
        make_finer(self.mesh, 5000)
        away = [vert.co.length for vert in self.mesh.verts]
        self.assertGreater(min(away) / max(away), 0.95)
        self.assertGreater(count(self.mesh), 200)

    def test_no_face_folds_back_where_a_round_side_meets_a_flat_end(self):
        # The top of this arm is round along its length, and its two ends are flat.
        profile = [(-0.15, 0), (0.15, 0), (0.17, 0.4), (0.08, 0.55), (-0.08, 0.55), (-0.17, 0.4)]
        ends = [[self.mesh.verts.new((x, y, z)) for x, z in profile] for y in (0, 0.8)]
        self.mesh.faces.new(ends[0])
        self.mesh.faces.new(ends[1][::-1])
        for index in range(6):
            after = (index + 1) % 6
            self.mesh.faces.new((ends[0][after], ends[0][index], ends[1][index], ends[1][after]))
        self.mesh.loops.layers.uv.new()
        bmesh.ops.triangulate(self.mesh, faces=self.mesh.faces)
        bmesh.ops.recalc_face_normals(self.mesh, faces=self.mesh.faces)
        make_finer(self.mesh, 5000)
        bmesh.ops.triangulate(self.mesh, faces=self.mesh.faces)
        self.mesh.normal_update()
        for face in self.mesh.faces:
            middle = face.calc_center_median()
            if abs(middle.y) < 1e-4:
                self.assertLess(face.normal.y, 0)

    def test_a_tray_with_a_thin_rim_does_not_crease(self):
        rings = [(0.3, 0.2, 0), (0.45, 0.3, 0.2), (0.44, 0.29, 0.2), (0.29, 0.19, 0.01)]
        rings = [[self.mesh.verts.new((x * a, y * b, z)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for x, y, z in rings]
        self.mesh.faces.new(rings[0][::-1])
        self.mesh.faces.new(rings[3])
        for lower, upper in zip(rings, rings[1:]):
            for index in range(4):
                after = (index + 1) % 4
                self.mesh.faces.new((lower[index], lower[after], upper[after], upper[index]))
        self.mesh.loops.layers.uv.new()
        bmesh.ops.triangulate(self.mesh, faces=self.mesh.faces)
        make_finer(self.mesh, 5000)
        rim = [vert.co for vert in self.mesh.verts if vert.co.z > 0.15]
        self.assertGreater(min(co.z for co in rim), 0.18)

    def test_it_never_passes_the_limit(self):
        for index in range(5):
            pipe(self.mesh, at=(index, 0, 0))
        for most in (180, 300, 700, 2000):
            with self.subTest(most):
                mesh = self.mesh.copy()
                self.assertLessEqual(make_finer(mesh, most), most)
                mesh.free()

    def test_each_new_face_shows_the_colour_of_its_part(self):
        pipe(self.mesh)
        add(self.mesh, "cube", at=(1, 0, 1), size=0.4)
        make_finer(self.mesh, 5000)
        uv = self.mesh.loops.layers.uv.active
        for part in find_parts(self.mesh):
            shown = {round(loop[uv].uv.x, 4) for face in part for loop in face.loops}
            self.assertEqual(shown, {0.2 if part[0].calc_center_median().x < 0.5 else 0.7})

    def test_a_stripe_around_a_pipe_stays_outside_of_it(self):
        pipe(self.mesh)
        bmesh.ops.scale(self.mesh, vec=(1.02, 1.02, 0.2), verts=pipe(self.mesh))
        make_finer(self.mesh, 5000)
        inner, outer = sorted(find_parts(self.mesh), key=lambda part: -max(vert.co.z for face in part for vert in face.verts))
        far = [max(vert.co.xy.length for face in part for vert in face.verts) for part in (inner, outer)]
        near = min(vert.co.xy.length for face in outer for vert in face.verts if abs(vert.co.xy.length - far[1]) < 0.01)
        self.assertGreater(near, far[0] - 0.0005)


if __name__ == "__main__":
    unittest.main(argv=["test_finer"])
