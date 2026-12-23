import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
from check_recipes import mesh_problems, problems

PALETTE = {"laterite"}


def recipe(**changes):
    base = {
        "series": "zone", "status": "draft", "version": 0, "subject": "A street", "style": "Flat",
        "colours": ["laterite"], "provider": {}, "licence": {},
    }
    return base | changes


class Problems(unittest.TestCase):
    def test_accepts_a_complete_draft(self):
        self.assertEqual(problems(recipe(), PALETTE), [])

    def test_refuses_a_colour_outside_the_palette(self):
        self.assertIn("colour neon is not in the palette", problems(recipe(colours=["neon"]), PALETTE))

    def test_refuses_an_approved_recipe_without_a_version(self):
        self.assertEqual(len(problems(recipe(status="approved"), PALETTE)), 1)

    def test_names_a_missing_field(self):
        incomplete = recipe()
        del incomplete["licence"]
        self.assertEqual(problems(incomplete, PALETTE), ["missing field licence"])


class MeshProblems(unittest.TestCase):
    def test_accepts_a_recipe_without_a_texture_size(self):
        self.assertEqual(mesh_problems({"length_m": 1.5}), [])

    def test_accepts_each_size_that_the_game_bakes(self):
        for size in (64, 128, 256, 512, 1024, 2048):
            self.assertEqual(mesh_problems({"texture_px": size}), [])

    def test_refuses_any_other_size(self):
        for size in (0, 32, 1000, 4096, 512.0, "512", True):
            self.assertEqual(len(mesh_problems({"texture_px": size})), 1, size)


if __name__ == "__main__":
    unittest.main()
