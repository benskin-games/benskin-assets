"""Tests of scripts/small_files.py. They run inside Blender, which brings numpy: `just mesh-tests`."""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "scripts"))
import small_files as script


class Colours(unittest.TestCase):
    def test_a_small_badge_keeps_its_colour(self):
        """The badge tells an officer from a thief in uniform."""
        random = np.random.default_rng(0)
        cloth = np.stack([random.uniform(20, 80, (256, 256)), random.uniform(-10, 10, (256, 256)), random.uniform(-40, 0, (256, 256))], axis=-1)
        badge = np.array([75, 10, 60])
        cloth[100:104, 100:104] = badge
        colours, which = script.choose_colours(cloth, 64)
        self.assertLess(np.linalg.norm(colours[which[102, 102]] - badge), 1)

    def test_few_colours_stay_exact(self):
        lab = np.zeros((4, 4, 3))
        lab[2:] = [50, 20, -30]
        colours, which = script.choose_colours(lab)
        np.testing.assert_allclose(colours[which], lab, atol=1e-4)


if __name__ == "__main__":
    unittest.main(argv=["small-files-tests"])
