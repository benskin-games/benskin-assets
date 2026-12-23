import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
from check_icons import problems

PALETTE = {"#1E1B1A"}


def icon(inside='<polygon points="0,0 9,0 9,9" fill="#1E1B1A"/>', box="0 0 64 64"):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{box}">{inside}</svg>'


class Problems(unittest.TestCase):
    def test_accepts_straight_shapes_in_a_palette_colour(self):
        self.assertEqual(problems(icon(), PALETTE), [])

    def test_accepts_a_line_without_a_fill(self):
        line = '<polyline points="0,0 9,9" fill="none" stroke="#1E1B1A"/>'
        self.assertEqual(problems(icon(line), PALETTE), [])

    def test_refuses_a_colour_outside_the_palette(self):
        found = problems(icon('<polygon points="0,0 9,0 9,9" fill="#FF00FF"/>'), PALETTE)
        self.assertEqual(found, ["colour #FF00FF is not in the palette"])

    def test_refuses_a_shape_that_is_not_straight(self):
        self.assertIn("unknown shape circle", problems(icon('<circle r="3" fill="none"/>'), PALETTE))

    def test_refuses_a_shape_without_a_fill(self):
        self.assertEqual(len(problems(icon('<polygon points="0,0 9,0 9,9"/>'), PALETTE)), 1)

    def test_refuses_another_box(self):
        self.assertEqual(len(problems(icon(box="0 0 24 24"), PALETTE)), 1)

    def test_refuses_a_file_that_is_not_an_svg(self):
        self.assertEqual(len(problems("<svg>", PALETTE)), 1)


if __name__ == "__main__":
    unittest.main()
