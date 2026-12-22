import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
from check_recipes import problems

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


if __name__ == "__main__":
    unittest.main()
