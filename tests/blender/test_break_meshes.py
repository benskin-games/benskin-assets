"""Tests of scripts/break_meshes.py. They run inside Blender: `just mesh-tests`."""

import json
import os
import shutil
import struct
import subprocess
import tempfile
import tomllib
import unittest
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform

ROOT = Path(__file__).parent.parent.parent
COLOUR = "laterite_dust"


def run(root, name, seed="0"):
    command = [bpy.app.binary_path, "--background", "--factory-startup", "--python-exit-code", "1"]
    command += ["--python", ROOT / f"scripts/{name}.py", "--", "--root", root]
    return subprocess.run(command, capture_output=True, text=True, env=os.environ | {"PYTHONHASHSEED": seed})


def read_mesh(path):
    """Returns the meshes of a GLB by name, in place, with the vertices of their seams joined."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(path), import_shading="FLAT")
    bpy.context.view_layer.update()
    found = {}
    for thing in (thing for thing in bpy.context.scene.objects if thing.type == "MESH"):
        mesh = bmesh.new()
        mesh.from_mesh(thing.data)
        mesh.transform(thing.matrix_world)
        bmesh.ops.remove_doubles(mesh, verts=mesh.verts, dist=1e-5)
        inside = [slot.material.name.startswith("inside") for slot in thing.material_slots]
        found[thing.name] = mesh, inside
    return found


class BreakBench(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.root = Path(folder.name)
        shutil.copytree(ROOT / "style", cls.root / "style")
        # Only the bench: a recipe of another model that breaks would fail here, without its model.
        for name in ("recipes/concepts/prop-bench.toml", "recipes/meshes/prop-bench.toml", "models/prop-bench.glb"):
            (cls.root / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / name, cls.root / name)
        assert run(cls.root, "clean_meshes").returncode == 0
        result = run(cls.root, "break_meshes")
        assert result.returncode == 0, result.stdout + result.stderr
        cls.recipe = cls.root / "recipes/meshes/prop-bench.toml"
        cls.broken = cls.root / "models/clean/prop-bench-broken.glb"
        cls.whole = read_mesh(cls.broken.with_name("prop-bench.glb"))["prop-bench"][0]
        cls.pieces = read_mesh(cls.broken)

    def faces(self, inside):
        return [f for mesh, slots in self.pieces.values() for f in mesh.faces if slots[f.material_index] == inside]

    def test_the_bench_breaks_in_two_named_pieces(self):
        self.assertEqual(sorted(self.pieces), ["piece_1", "piece_2"])

    def test_the_pieces_respect_their_limit_of_triangles(self):
        limit = 1.5 * tomllib.loads(self.recipe.read_text())["triangles"]
        self.assertLessEqual(sum(len(mesh.faces) for mesh, _ in self.pieces.values()), limit)

    def test_each_piece_is_closed(self):
        for name, (mesh, _) in self.pieces.items():
            self.assertFalse([edge for edge in mesh.edges if len(edge.link_faces) != 2], name)

    def test_together_the_pieces_have_the_volume_and_the_surface_of_the_bench(self):
        volume = sum(mesh.calc_volume() for mesh, _ in self.pieces.values())
        self.assertAlmostEqual(volume, self.whole.calc_volume(), places=6)
        surface = sum(face.calc_area() for face in self.faces(inside=False))
        self.assertAlmostEqual(surface, sum(face.calc_area() for face in self.whole.faces), places=4)

    def test_each_point_of_the_pieces_shows_the_same_texel_as_the_bench(self):
        whole, uv = BVHTree.FromBMesh(self.whole), self.whole.loops.layers.uv.active
        self.whole.faces.ensure_lookup_table()
        for face in self.faces(inside=False):
            layer = next(m for m, _ in self.pieces.values() if face in set(m.faces)).loops.layers.uv.active
            point = face.calc_center_median()
            place, normal, index, distance = whole.find_nearest(point)
            self.assertLess(distance, 1e-4)
            self.assertGreater(normal.dot(face.normal), 0.99)
            source = self.whole.faces[index]
            corners = [loop[uv].uv.to_3d() for loop in source.loops]
            expected = barycentric_transform(place, *(vert.co for vert in source.verts), *corners)
            got = sum((loop[layer].uv.to_3d() for loop in face.loops), expected * 0) / 3
            self.assertLess((expected - got).length * 2048, 1)

    def test_both_sides_of_the_cut_fit_together(self):
        sides = [
            {tuple(round(value, 4) for value in vert.co) for f in mesh.faces if slots[f.material_index] for vert in f.verts}
            for mesh, slots in self.pieces.values()
        ]
        self.assertGreater(len(sides[0]), 8)
        self.assertEqual(*sides)

    def test_the_cut_is_rough(self):
        x = [vert.co.x for face in self.faces(inside=True) for vert in face.verts]
        self.assertGreater(max(x) - min(x), 0.04)

    def test_the_inside_has_its_palette_colour(self):
        data = self.broken.read_bytes()
        content = json.loads(data[20 : 20 + struct.unpack_from("<I", data, 12)[0]])
        inside = next(m for m in content["materials"] if m["name"] == "inside")
        linear = np.array(inside["pbrMetallicRoughness"]["baseColorFactor"][:3])
        srgb = np.rint((1.055 * linear ** (1 / 2.4) - 0.055) * 255).astype(int)
        palette = tomllib.loads((ROOT / "style/palette.toml").read_text())["colours"]
        self.assertEqual("#" + "".join(f"{value:02X}" for value in srgb), palette[COLOUR])

    def test_the_same_input_gives_the_same_bytes(self):
        first = self.broken.read_bytes()
        run(self.root, "break_meshes", seed="7")
        self.assertEqual(self.broken.read_bytes(), first)

    def assert_refused(self, old, new, reason):
        text, bytes_before = self.recipe.read_text(), self.broken.read_bytes()
        self.assertEqual(text.count(old), 1)
        try:
            self.recipe.write_text(text.replace(old, new))
            result = run(self.root, "break_meshes")
            self.assertEqual(result.returncode, 1)
            self.assertIn(reason, result.stdout)
            self.assertFalse(self.broken.exists())
        finally:
            self.recipe.write_text(text)
            self.broken.write_bytes(bytes_before)

    def test_refuses_too_many_triangles(self):
        self.assert_refused("triangles = 200", "triangles = 100", "over the limit of 150")

    def test_refuses_a_cut_beside_the_bench(self):
        self.assert_refused("cuts = [0.03]", "cuts = [2.0]", "no piece is left")

    def test_refuses_a_colour_outside_the_palette(self):
        self.assert_refused(f'"{COLOUR}"', '"neon"', "neon is not in the palette")


if __name__ == "__main__":
    unittest.main(argv=["break-tests"])
