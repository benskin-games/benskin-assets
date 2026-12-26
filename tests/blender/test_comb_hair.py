"""Tests of scripts/comb_hair.py. They run inside Blender: `just mesh-tests`."""

import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import comb_hair


class CombHair(unittest.TestCase):
    def test_hairs_that_stand_close_become_one_solid_piece(self):
        full = np.zeros((60, 60, 60), bool)
        full[20:40:4, 20:40:4, 20:40] = True
        solid = comb_hair.solid(full)
        self.assertTrue(solid[24:33, 24:33, 26:34].all())

    def test_a_hair_that_stands_alone_goes_away(self):
        full = np.zeros((60, 60, 60), bool)
        full[30, 30, 20:40] = True
        self.assertFalse(comb_hair.solid(full).any())


if __name__ == "__main__":
    unittest.main(argv=[__file__])
