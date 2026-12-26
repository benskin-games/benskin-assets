"""Each recipe that asks for a fine copy has the file with its triangles."""

import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).parent.parent


class FineCopies(unittest.TestCase):
    def test_a_recipe_with_fine_has_its_file(self):
        wanted = {path.stem for path in (ROOT / "recipes/meshes").glob("*.toml") if "fine" in tomllib.loads(path.read_text())}
        there = {path.stem.removesuffix("-fine") for path in (ROOT / "models").glob("*-fine.glb")}
        self.assertEqual(wanted, there)


if __name__ == "__main__":
    unittest.main()
