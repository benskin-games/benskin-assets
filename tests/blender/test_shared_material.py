"""Tests of the meshes that wear a shared picture. They run inside Blender: `just mesh-tests`."""

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
# First: it puts the scripts on the path.
from mesh_helpers import ROOT, run
from mesh_tools.shape import load

BOAT = "prop-fishing-boat"


def points(path):
    _, mesh = load(path)
    return np.array([vert.co for vert in mesh.verts]), mesh


class SharedMaterial(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        for name in ("recipes", "style", "materials"):
            shutil.copytree(ROOT / name, self.root / name)
        (self.root / "models").mkdir()

    def add(self, name):
        shutil.copy(ROOT / f"models/{name}.glb", self.root / "models")
        return self.root / f"models/clean/{name}.glb"

    def refuse(self, old, new, reason):
        clean = self.add(f"{BOAT}-simple")
        recipe = self.root / f"recipes/meshes/{BOAT}-simple.toml"
        text = recipe.read_text()
        self.assertIn(old, text)
        recipe.write_text(text.replace(old, new))
        result = run(self.root)
        self.assertEqual(result.returncode, 1)
        self.assertIn(reason, result.stdout)
        self.assertFalse(clean.exists())

    def test_the_clean_mesh_keeps_its_layout_and_its_place_and_holds_no_picture(self):
        clean = self.add(f"{BOAT}-simple")
        self.assertEqual(run(self.root).returncode, 0)
        self.assertFalse(clean.with_suffix(".png").exists())
        before, mesh = points(ROOT / f"models/{BOAT}-simple.glb")
        layout = sorted(tuple(round(v, 4) for v in loop[mesh.loops.layers.uv.active].uv) for face in mesh.faces for loop in face.loops)
        after, mesh = points(clean)
        self.assertEqual(len(bpy.data.images), 0)
        self.assertEqual([m.name for m in bpy.data.materials], ["fishing-village"])
        kept = sorted(tuple(round(v, 4) for v in loop[mesh.loops.layers.uv.active].uv) for face in mesh.faces for loop in face.loops)
        np.testing.assert_allclose(kept, layout, atol=2e-4)
        np.testing.assert_allclose([after.min(axis=0), after.max(axis=0)], [before.min(axis=0), before.max(axis=0)], atol=1e-4)

    def test_refuses_a_mesh_that_has_not_its_real_size(self):
        self.refuse("length_m = 9", "length_m = 8", "has its real size")

    def test_refuses_a_material_without_a_picture(self):
        self.refuse('"fishing-village"', '"harbour"', "the material harbour has no file harbour-2048.png")

    def test_leaves_may_have_open_edges_only_when_the_recipe_says_so(self):
        name = "prop-goods-greens-simple"
        clean = self.add(name)
        self.assertEqual(run(self.root).returncode, 0)
        self.assertEqual(clean.read_bytes(), (ROOT / f"models/{name}.glb").read_bytes())
        recipe = self.root / f"recipes/meshes/{name}.toml"
        recipe.write_text(recipe.read_text().replace("sheets = true", "sheets = false"))
        result = run(self.root)
        self.assertEqual(result.returncode, 1)
        self.assertIn("a part has a hole", result.stdout)

    def test_refuses_too_many_triangles(self):
        self.refuse("triangles = 1000", "triangles = 100", "over the limit of 100")


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0]])
