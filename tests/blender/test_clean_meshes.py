"""Tests of scripts/clean_meshes.py. They run inside Blender: `just mesh-tests`."""

import hashlib
import json
import shutil
import struct
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import bmesh
import numpy as np
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).parent))
# First: it puts the scripts on the path.
from mesh_helpers import ROOT, chroma_of, edit, furthest_leak, read_png, run
import clean_meshes as script
from mesh_tools.colours import hex_to_srgb, sample, side_colour, to_lab
from mesh_tools.light import keep_largest
from mesh_tools.shape import Rejected, find_parts, find_sides, load

RECIPE = "length_m = {length}\ntriangles = {triangles}\n"


def drop_last_triangle(content, binary):
    content["accessors"][content["meshes"][0]["primitives"][0]["indices"]]["count"] -= 3


def move_texture_outside(content, binary):
    accessor = content["accessors"][content["meshes"][0]["primitives"][0]["attributes"]["TEXCOORD_0"]]
    start = content["bufferViews"][accessor["bufferView"]].get("byteOffset", 0) + accessor.get("byteOffset", 0)
    struct.pack_into("<f", binary, start, 1.5)


def add_second_mesh(content, binary):
    content["nodes"].append({"mesh": 0})
    content["scenes"][0]["nodes"].append(len(content["nodes"]) - 1)


class CleanMeshes(unittest.TestCase):
    cleaned = None

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        for name in ("recipes", "style"):
            shutil.copytree(ROOT / name, self.root / name)
        (self.root / "models").mkdir()
        self.source = self.root / "models/prop-bench.glb"
        self.clean = self.root / "models/clean/prop-bench.glb"
        self.original = self.clean.with_suffix(".png")
        shutil.copy(ROOT / "models/prop-bench.glb", self.source)

    def recipe(self, length=1.5, triangles=200):
        (self.root / "recipes/meshes/prop-bench.toml").write_text(RECIPE.format(length=length, triangles=triangles))

    def clean_once(self):
        """Cleans the bench of the repository. The tests that only read the result share one run."""
        if CleanMeshes.cleaned is None:
            self.assertEqual(run(self.root).returncode, 0)
            CleanMeshes.cleaned = self.clean.read_bytes(), self.original.read_bytes()
        self.clean.parent.mkdir(exist_ok=True)
        self.clean.write_bytes(CleanMeshes.cleaned[0])
        self.original.write_bytes(CleanMeshes.cleaned[1])

    def load(self, path):
        """Returns the mesh of a file, and its texture in CIELAB."""
        thing, mesh = load(path)
        image = next(n.image for n in thing.data.materials[0].node_tree.nodes if n.type == "TEX_IMAGE")
        pixels = np.array(image.pixels).reshape(image.size[1], image.size[0], -1)[..., :3]
        return mesh, to_lab(pixels)

    def assert_refused(self, reason):
        self.clean.parent.mkdir()
        self.clean.write_text("an older clean version")
        self.original.write_text("an older original")
        result = run(self.root)
        self.assertEqual(result.returncode, 1)
        self.assertIn(reason, result.stdout)
        self.assertFalse(self.clean.exists())
        self.assertFalse(self.original.exists())

    def test_the_length_of_the_recipe_is_the_real_length(self):
        self.recipe(length=2)
        self.assertEqual(run(self.root).returncode, 0)
        points = np.array([vert.co for vert in self.load(self.clean)[0].verts])
        self.assertAlmostEqual(np.ptp(points[:, 0]), 2, places=4)

    def test_the_origin_is_on_the_ground_in_the_centre(self):
        self.clean_once()
        points = np.array([vert.co for vert in self.load(self.clean)[0].verts])
        low, high = points.min(axis=0), points.max(axis=0)
        np.testing.assert_allclose([*(low + high)[:2], low[2]], 0, atol=1e-5)

    def test_each_side_has_a_palette_colour_of_the_recipe(self):
        self.clean_once()
        mesh, lab = self.load(self.clean)
        expected = to_lab(np.array([hex_to_srgb(c) for c in ("#A8532B", "#EADFC8")]))
        used = set()
        for side in (side for part in find_parts(mesh) for side in find_sides(part)):
            colour = side_colour(side, mesh.loops.layers.uv.active, lab)
            distances = np.linalg.norm(expected - colour, axis=1)
            used.add(int(distances.argmin()))
            self.assertLess(distances.min(), 3)
        self.assertEqual(used, {0, 1})

    def test_the_grain_of_the_wood_stays(self):
        self.clean_once()
        light = []
        for path in (self.source, self.clean):
            mesh, lab = self.load(path)
            top = max(find_sides(find_parts(mesh)[0]), key=lambda side: sum(f.calc_area() for f in side))
            uv = mesh.loops.layers.uv.active
            grid = np.array([(i, j, 40 - i - j) for i in range(41) for j in range(41 - i)]) / 40
            points = [grid @ np.array([loop[uv].uv for loop in face.loops]) for face in top]
            light.append(sample(lab, np.concatenate(points))[:, 0])
        self.assertGreater(np.corrcoef(*light)[0, 1], 0.8)

    def test_no_colour_leaks_over_the_edge_of_a_part(self):
        self.clean_once()
        mesh, lab = self.load(self.clean)
        uv = mesh.loops.layers.uv.active
        edges = np.array([(i, 20 - i, 0) for i in range(21)]) / 20
        for part in find_parts(mesh):
            colour = side_colour(part, uv, lab)
            for face in part:
                corners = np.array([loop[uv].uv for loop in face.loops])
                points = np.concatenate([np.roll(edges, turn, axis=1) @ corners for turn in range(3)])
                for corner in ((-0.5, -0.5), (-0.5, 0.5), (0.5, -0.5), (0.5, 0.5)):
                    near = sample(lab, points + np.array(corner) / 256)
                    self.assertLess(np.abs(near - colour)[:, 1:].max(), 12)

    def test_the_texture_does_not_wrap_around(self):
        self.clean_once()
        thing, _ = load(self.clean)
        nodes = thing.data.materials[0].node_tree.nodes
        self.assertEqual([n.extension for n in nodes if n.type == "TEX_IMAGE"], ["EXTEND"])

    def test_the_texture_is_256_pixels(self):
        self.clean_once()
        self.assertEqual(self.load(self.clean)[1].shape, (256, 256, 3))

    def test_the_original_is_a_solid_srgb_png_of_2048_pixels(self):
        self.clean_once()
        data = self.original.read_bytes()
        # Width, height, 8 bits a channel, and colour type 2: no transparency.
        self.assertEqual(struct.unpack_from(">4sIIBB", data, 12), (b"IHDR", 2048, 2048, 8, 2))
        self.assertLess(len(data), 10_000_000)

    def test_the_original_has_the_colours_of_the_texture_in_the_glb(self):
        self.clean_once()
        mesh, small = self.load(self.clean)
        large, uv = read_png(self.original), mesh.loops.layers.uv.active
        for side in (side for part in find_parts(mesh) for side in find_sides(part)):
            off = side_colour(side, uv, large) - side_colour(side, uv, small)
            self.assertLess(np.linalg.norm(off), 3)

    def test_no_other_colour_leaks_in_at_64_pixels(self):
        self.clean_once()
        mesh = self.load(self.clean)[0]
        self.assertLess(furthest_leak(mesh, read_png(self.original), chroma_of("laterite", "wall_cream")), 12)

    def test_the_glb_says_how_many_metres_its_texture_covers(self):
        self.clean_once()
        data = self.clean.read_bytes()
        node = json.loads(data[20 : 20 + struct.unpack_from("<I", data, 12)[0]])["nodes"][0]
        mesh = self.load(self.clean)[0]
        uv = mesh.loops.layers.uv.active
        # Each edge of the bench keeps its length in the texture, at this scale.
        for edge in mesh.edges:
            loop = edge.link_loops[0]
            length = (loop.link_loop_next[uv].uv - loop[uv].uv).length * node["extras"]["texture_span_m"]
            self.assertAlmostEqual(length, edge.calc_length(), delta=0.02)

    def test_the_bench_in_the_game_does_not_change(self):
        self.clean_once()
        # The value of `SOURCES.txt` in the game. Change both when the bench changes on purpose.
        expected = "ce4728f4f0aa850654df55d2843cb5c2cd49ff71bdc1e42b38303bddc3d0b7ef"
        self.assertEqual(hashlib.sha256(self.clean.read_bytes()).hexdigest(), expected)

    def test_the_same_input_gives_the_same_bytes(self):
        run(self.root, seed="1")
        first = self.clean.read_bytes(), self.original.read_bytes()
        run(self.root, seed="2")
        self.assertEqual((self.clean.read_bytes(), self.original.read_bytes()), first)

    def test_refuses_a_mesh_over_its_triangle_limit(self):
        self.recipe(triangles=185)
        self.assert_refused("186 triangles, over the limit of 185")

    def test_refuses_a_part_with_a_hole(self):
        edit(self.source, drop_last_triangle)
        self.assert_refused("a part has a hole")

    def test_refuses_a_texture_that_repeats(self):
        edit(self.source, move_texture_outside)
        self.assert_refused("the texture repeats")

    def test_refuses_a_file_with_two_meshes(self):
        edit(self.source, add_second_mesh)
        self.assert_refused("expected one mesh")

    def test_refuses_a_colour_too_far_from_the_palette(self):
        palette = {"laterite": "#A8532B", "wall_cream": "#EADFC8"}
        black = np.zeros((2048, 2048, 3)), np.ones((2048, 2048), bool)
        with mock.patch.object(script, "paint", return_value=black), self.assertRaisesRegex(Rejected, "away from"):
            script.clean(self.source, self.clean, {"length_m": 1.5, "triangles": 200}, list(palette), palette)

    def test_refuses_a_light_copy_that_loses_every_piece(self):
        self.recipe()
        recipe = self.root / "recipes/meshes/prop-bench.toml"
        recipe.write_text(recipe.read_text() + "light = 100\nlight_scraps = 9\n")
        self.assert_refused("the light copy has no piece of 9 m or more")

    def test_a_light_copy_can_keep_only_the_largest_pieces(self):
        def boxes(sides):
            mesh = bmesh.new()
            for number, side in enumerate(sides):
                bmesh.ops.create_cube(mesh, size=side, matrix=Matrix.Translation((3 * number, 0, 0)))
            return mesh

        mesh = boxes([0.1, 2, 0.2, 1])
        keep_largest(mesh, 12)
        self.assertEqual(sorted(round(sum(face.calc_area() for face in part)) for part in find_parts(mesh)), [6, 24])
        mesh.free()

    def test_refuses_a_mesh_without_a_recipe(self):
        (self.root / "recipes/meshes/prop-bench.toml").unlink()
        self.assert_refused("recipes/meshes/prop-bench.toml")


if __name__ == "__main__":
    unittest.main(argv=["mesh-tests"])
