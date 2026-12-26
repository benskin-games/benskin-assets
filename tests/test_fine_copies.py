"""Each fine copy that a recipe or the builder of buildings names has its file, and there is no other one."""

import sys
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from buildings import BUILDINGS


class FineCopies(unittest.TestCase):
    def test_a_recipe_with_fine_has_its_file(self):
        wanted = {path.stem for path in (ROOT / "recipes/meshes").glob("*.toml") if "fine" in tomllib.loads(path.read_text())}
        there = {path.stem.removesuffix("-fine") for path in (ROOT / "models").glob("*-fine.glb")}
        # `scripts/build_buildings.py` makes the fine buildings without a recipe line.
        self.assertEqual(wanted | BUILDINGS.keys(), there)


if __name__ == "__main__":
    unittest.main()
