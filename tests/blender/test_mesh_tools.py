"""Tests of scripts/mesh_tools/. They run inside Blender: `just mesh-tests`."""

import sys
import unittest
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "scripts"))
from mesh_tools.colours import hex_to_srgb, to_lab, to_srgb
from mesh_tools.light import drop_smallest, plain_faces, show_one_colour
from mesh_tools.shape import round_off


class RoundOff(unittest.TestCase):
    """The light flows over a fruit, and a box keeps its edges."""

    def test_only_the_part_without_a_sharp_edge_is_smooth(self):
        mesh = bmesh.new()
        box = bmesh.ops.create_cube(mesh, size=1)["verts"]
        bmesh.ops.create_uvsphere(mesh, u_segments=8, v_segments=5, radius=0.1)
        bmesh.ops.triangulate(mesh, faces=mesh.faces)
        for thing in (*mesh.faces, *mesh.edges):
            thing.smooth = False
        round_off(mesh)
        of_box = {face for vert in box for face in vert.link_faces}
        self.assertEqual([face.smooth for face in mesh.faces], [face not in of_box for face in mesh.faces])
        self.assertFalse(any(edge.smooth for vert in box for edge in vert.link_edges))
        mesh.free()


class PlainLight(unittest.TestCase):
    """The light copy of a thing that shows one plain square of the texture for each shade."""

    def boxes(self, sizes):
        """Boxes in a row. The uv of each lies in the left half of the texture, that of the last one in the right half."""
        mesh = bmesh.new()
        uv = mesh.loops.layers.uv.new()
        for index, size in enumerate(sizes):
            verts = bmesh.ops.create_cube(mesh, size=size, matrix=Matrix.Translation((2 * index, 0, 0)))["verts"]
            for loop in {loop for vert in verts for loop in vert.link_loops}:
                loop[uv].uv = (0.75 if index == len(sizes) - 1 else 0.25, 0.5)
        bmesh.ops.triangulate(mesh, faces=mesh.faces)
        return mesh, uv

    def test_the_smallest_parts_go_first_and_no_more_than_needed(self):
        mesh, _ = self.boxes((1, 0.2, 0.5))
        drop_smallest(mesh, 24)
        self.assertEqual({round(vert.co.x / 2) for vert in mesh.verts}, {0, 2})
        drop_smallest(mesh, 24)
        self.assertEqual(len(mesh.faces), 24)
        mesh.free()

    def test_a_face_between_two_colours_takes_one_of_them(self):
        mesh, uv = self.boxes((1, 1))
        lab = np.zeros((4, 4, 3))
        lab[:, 2:] = 50
        plain = plain_faces(mesh, uv, lab)
        data = bpy.data.meshes.new("light")
        mesh.to_mesh(data)
        mesh.free()
        for index, loop in enumerate(data.uv_layers[0].data):
            loop.uv = (index % 3 / 3, 0.5)
        show_one_colour(data, plain)
        for face in data.polygons:
            shown = {round(data.uv_layers[0].data[loop].uv.x, 2) for loop in face.loop_indices}
            self.assertEqual(shown, {0.25 if face.center.x < 1 else 0.75})

    def test_a_texture_with_grain_is_not_plain(self):
        mesh, uv = self.boxes((1,))
        for face in mesh.faces:
            for loop, spot in zip(face.loops, ((0, 0), (0.9, 0), (0, 0.9))):
                loop[uv].uv = spot
        self.assertIsNone(plain_faces(mesh, uv, np.random.default_rng(1).uniform(0, 90, (16, 16, 3))))
        mesh.free()


class Colours(unittest.TestCase):
    def test_lab_matches_the_published_value_of_srgb_red(self):
        np.testing.assert_allclose(to_lab(np.array([1.0, 0, 0])), [53.24, 80.09, 67.20], atol=0.05)

    def test_a_colour_survives_the_way_there_and_back(self):
        colours = np.array([hex_to_srgb(c) for c in ("#A8532B", "#EADFC8", "#1E1B1A")])
        np.testing.assert_allclose(to_srgb(to_lab(colours)), colours, atol=1e-9)


if __name__ == "__main__":
    unittest.main(argv=["mesh-tests"])
