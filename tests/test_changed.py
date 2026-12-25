import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
from changed import involved, tested_names

NAMES = tested_names()


class Involved(unittest.TestCase):
    def reads(self, path):
        return involved([path], NAMES) == [path]

    def test_leaves_out_what_no_blender_test_reads(self):
        for path in ("README.md", "docs/reference/recipes.md", "concepts/driver.png", "icons/map-home.svg", "sounds/horn.ogg"):
            self.assertFalse(self.reads(path), path)
        for path in ("recipes/sounds/horn.toml", "recipes/walls.toml", "tests/test_changed.py", "scripts/check_icons.py"):
            self.assertFalse(self.reads(path), path)

    def test_leaves_out_a_model_that_no_test_names(self):
        for path in ("models/building-mill.glb", "models/building-mill-red.png", "recipes/meshes/building-mill.toml"):
            self.assertFalse(self.reads(path), path)

    def test_a_model_counts_when_a_test_names_it_or_a_part_of_its_name(self):
        for name in ("driver", "passenger-nurse", "handcart", "prop-bench", "prop-timber-truck", "bandit-cap-revealed-tall"):
            for path in (f"models/{name}.glb", f"recipes/meshes/{name}.toml", f"recipes/concepts/{name}.toml"):
                self.assertTrue(self.reads(path), path)

    def test_a_coat_of_a_tested_model_counts(self):
        self.assertTrue(self.reads("models/driver-red.png"))

    def test_scripts_tests_and_unknown_files_count(self):
        for path in ("scripts/clean_meshes.py", "scripts/mesh_tools/new.py", "scripts/changed.py", "tests/blender/test_stance.py"):
            self.assertTrue(self.reads(path), path)
        for path in ("justfile", "mise.toml", "style/palette.toml", ".github/workflows/check.yml", "new/file.bin"):
            self.assertTrue(self.reads(path), path)


if __name__ == "__main__":
    unittest.main()
