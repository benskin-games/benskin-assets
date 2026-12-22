import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
from pack_meshes import Rejected, pack

RECIPE = """
[provider]
name = "fal"
model = "some/model"

[licence]
output = "CC-BY-4.0"
references = []
"""


class Pack(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.target = self.root / "output/meshes"
        self.write("models/bench.glb", "original")
        self.write("models/clean/bench.glb", "clean")
        self.write("recipes/concepts/bench.toml", RECIPE)
        self.write("recipes/meshes/bench.toml", '[provider]\nname = "fal"\nmodel = "mesh/model"\n')

    def write(self, path, text):
        (self.root / path).parent.mkdir(parents=True, exist_ok=True)
        (self.root / path).write_text(text)

    def read(self, name):
        return (self.target / name).read_text()

    def test_packs_the_clean_mesh_and_not_the_original(self):
        pack(self.root, self.target)
        self.assertEqual(self.read("bench.glb"), "clean")

    def test_lists_the_sha256_as_sha256sum_reads_it(self):
        pack(self.root, self.target)
        self.assertEqual(self.read("SHA256SUMS"), f"{hashlib.sha256(b'clean').hexdigest()}  bench.glb\n")

    def test_names_the_licence_and_the_models_that_made_the_mesh(self):
        pack(self.root, self.target)
        line = next(line for line in self.read("LICENCES.md").splitlines() if "bench.glb" in line)
        for expected in ("CC-BY-4.0", "some/model", "mesh/model", "none"):
            self.assertIn(expected, line)

    def test_leaves_out_a_clean_file_whose_original_is_gone(self):
        self.write("models/clean/old.glb", "old")
        self.write("output/meshes/older.glb", "older")
        pack(self.root, self.target)
        names = sorted(path.name for path in self.target.iterdir())
        self.assertEqual(names, ["LICENCES.md", "SHA256SUMS", "bench.glb"])

    def test_refuses_a_mesh_that_is_not_clean(self):
        (self.root / "models/clean/bench.glb").unlink()
        with self.assertRaisesRegex(Rejected, "run `just meshes` first"):
            pack(self.root, self.target)

    def test_refuses_a_mesh_without_a_licence(self):
        self.write("recipes/concepts/bench.toml", RECIPE.split("[licence]")[0])
        with self.assertRaisesRegex(Rejected, "no licence"):
            pack(self.root, self.target)

    def test_refuses_to_pack_nothing(self):
        (self.root / "models/bench.glb").unlink()
        with self.assertRaisesRegex(Rejected, "no mesh"):
            pack(self.root, self.target)


if __name__ == "__main__":
    unittest.main()
