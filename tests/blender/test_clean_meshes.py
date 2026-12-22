"""Tests of scripts/clean_meshes.py. They run inside Blender: `just mesh-tests`."""

import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import bpy
import numpy as np

ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import clean_meshes as script

RECIPE = "length_m = {length}\ntriangles = {triangles}\n"


def run(root, seed="0"):
    """Cleans the meshes of a folder in a Blender of its own."""
    command = [bpy.app.binary_path, "--background", "--factory-startup", "--python-exit-code", "1"]
    command += ["--python", ROOT / "scripts/clean_meshes.py", "--", "--root", root]
    return subprocess.run(command, capture_output=True, text=True, env=os.environ | {"PYTHONHASHSEED": seed})


def edit(path, change):
    """Rewrites a GLB after `change` has edited its description and its binary data."""
    data = path.read_bytes()
    length = struct.unpack_from("<I", data, 12)[0]
    content, binary = json.loads(data[20 : 20 + length]), bytearray(data[28 + length :])
    change(content, binary)
    text = json.dumps(content).encode()
    text += b" " * (-len(text) % 4)
    chunks = struct.pack("<I4s", len(text), b"JSON") + text + struct.pack("<I4s", len(binary), b"BIN\0") + binary
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 12 + len(chunks)) + chunks)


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
        shutil.copy(ROOT / "models/prop-bench.glb", self.source)

    def recipe(self, length=1.5, triangles=200):
        (self.root / "recipes/meshes/prop-bench.toml").write_text(RECIPE.format(length=length, triangles=triangles))

    def clean_once(self):
        """Cleans the bench of the repository. The tests that only read the result share one run."""
        if CleanMeshes.cleaned is None:
            self.assertEqual(run(self.root).returncode, 0)
            CleanMeshes.cleaned = self.clean.read_bytes()
        self.clean.parent.mkdir(exist_ok=True)
        self.clean.write_bytes(CleanMeshes.cleaned)

    def load(self, path):
        """Returns the mesh of a file, and its texture in CIELAB."""
        thing, mesh = script.load(path)
        image = next(n.image for n in thing.data.materials[0].node_tree.nodes if n.type == "TEX_IMAGE")
        pixels = np.array(image.pixels).reshape(image.size[1], image.size[0], -1)[..., :3]
        return mesh, script.to_lab(pixels)

    def assert_refused(self, reason):
        self.clean.parent.mkdir()
        self.clean.write_text("an older clean version")
        result = run(self.root)
        self.assertEqual(result.returncode, 1)
        self.assertIn(reason, result.stdout)
        self.assertFalse(self.clean.exists())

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
        expected = script.to_lab(np.array([script.hex_to_srgb(c) for c in ("#A8532B", "#EADFC8")]))
        used = set()
        for side in (side for part in script.find_parts(mesh) for side in script.find_sides(part)):
            colour = script.side_colour(side, mesh.loops.layers.uv.active, lab)
            distances = np.linalg.norm(expected - colour, axis=1)
            used.add(int(distances.argmin()))
            self.assertLess(distances.min(), 3)
        self.assertEqual(used, {0, 1})

    def test_the_grain_of_the_wood_stays(self):
        self.clean_once()
        light = []
        for path in (self.source, self.clean):
            mesh, lab = self.load(path)
            top = max(script.find_sides(script.find_parts(mesh)[0]), key=lambda side: sum(f.calc_area() for f in side))
            uv = mesh.loops.layers.uv.active
            grid = np.array([(i, j, 40 - i - j) for i in range(41) for j in range(41 - i)]) / 40
            points = [grid @ np.array([loop[uv].uv for loop in face.loops]) for face in top]
            light.append(script.sample(lab, np.concatenate(points))[:, 0])
        self.assertGreater(np.corrcoef(*light)[0, 1], 0.8)

    def test_no_colour_leaks_over_the_edge_of_a_part(self):
        self.clean_once()
        mesh, lab = self.load(self.clean)
        uv = mesh.loops.layers.uv.active
        edges = np.array([(i, 20 - i, 0) for i in range(21)]) / 20
        for part in script.find_parts(mesh):
            colour = script.side_colour(part, uv, lab)
            for face in part:
                corners = np.array([loop[uv].uv for loop in face.loops])
                points = np.concatenate([np.roll(edges, turn, axis=1) @ corners for turn in range(3)])
                for corner in ((-0.5, -0.5), (-0.5, 0.5), (0.5, -0.5), (0.5, 0.5)):
                    near = script.sample(lab, points + np.array(corner) / 256)
                    self.assertLess(np.abs(near - colour)[:, 1:].max(), 12)

    def test_the_texture_does_not_wrap_around(self):
        self.clean_once()
        thing, _ = script.load(self.clean)
        nodes = thing.data.materials[0].node_tree.nodes
        self.assertEqual([n.extension for n in nodes if n.type == "TEX_IMAGE"], ["EXTEND"])

    def test_the_texture_is_256_pixels(self):
        self.clean_once()
        self.assertEqual(self.load(self.clean)[1].shape, (256, 256, 3))

    def test_the_same_input_gives_the_same_bytes(self):
        run(self.root, seed="1")
        first = self.clean.read_bytes()
        run(self.root, seed="2")
        self.assertEqual(self.clean.read_bytes(), first)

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
        black = np.zeros((256, 256, 3))
        with mock.patch.object(script, "paint", return_value=black), self.assertRaisesRegex(script.Rejected, "away from"):
            script.clean(self.source, self.clean, {"length_m": 1.5, "triangles": 200}, list(palette), palette)

    def test_refuses_a_mesh_without_a_recipe(self):
        (self.root / "recipes/meshes/prop-bench.toml").unlink()
        self.assert_refused("recipes/meshes/prop-bench.toml")


class Colours(unittest.TestCase):
    def test_lab_matches_the_published_value_of_srgb_red(self):
        np.testing.assert_allclose(script.to_lab(np.array([1.0, 0, 0])), [53.24, 80.09, 67.20], atol=0.05)

    def test_a_colour_survives_the_way_there_and_back(self):
        colours = np.array([script.hex_to_srgb(c) for c in ("#A8532B", "#EADFC8", "#1E1B1A")])
        np.testing.assert_allclose(script.to_srgb(script.to_lab(colours)), colours, atol=1e-9)


if __name__ == "__main__":
    unittest.main(argv=["mesh-tests"])
