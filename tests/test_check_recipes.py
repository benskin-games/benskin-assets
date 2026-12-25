import struct
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
from check_recipes import (
    material_file_problems,
    material_problems,
    mesh_problems,
    problems,
    sound_file_problems,
    sound_problems,
)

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


    def test_refuses_an_unknown_material_and_fields_that_do_nothing_with_one(self):
        self.assertEqual(mesh_problems({"material": "village"}, {"village"}), [])
        self.assertEqual(mesh_problems({"material": "town"}, {"village"}), ["material town has no recipe in recipes/materials"])
        self.assertEqual(
            mesh_problems({"material": "village", "light": 900}, {"village"}), ["light does nothing on a mesh with a material"]
        )
        self.assertEqual(mesh_problems({"material": "village", "sheets": True}, {"village"}), [])
        self.assertEqual(mesh_problems({"sheets": True}), ["sheets does nothing on a mesh without a material"])


def material(**changes):
    base = {
        "about": "Old boards", "pixels_per_metre": 853, "licence": "CC0-1.0", "terms": [], "sources": ["a"],
        "bands": {"wood": [0, 2000], "tin": [2000, 48]},
    }
    return base | changes


class MaterialProblems(unittest.TestCase):
    def test_accepts_bands_that_fill_the_picture(self):
        self.assertEqual(material_problems(material()), [])

    def test_refuses_bands_that_overlap_or_leave_a_gap(self):
        self.assertEqual(material_problems(material(bands={"wood": [0, 2000], "tin": [1990, 58]})), ["band tin starts at 1990, not at 2000"])
        self.assertEqual(material_problems(material(bands={"wood": [0, 2000]})), ["the bands end at 2000, not at 2048"])

    def test_refuses_a_picture_without_its_sources(self):
        self.assertEqual(material_problems(material(sources=[])), ["sources is empty"])
        incomplete = material()
        del incomplete["licence"]
        self.assertEqual(material_problems(incomplete), ["missing field licence"])

    def test_pairs_each_recipe_with_its_three_sizes(self):
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)

            def picture(file, side):
                (folder / file).write_bytes(b"\x89PNG\r\n\x1a\n" + bytes(8) + struct.pack(">II", side, side))

            picture("village-256.png", 256)
            picture("village-1024.png", 512)
            picture("town-256.png", 256)
            self.assertEqual(
                material_file_problems({"village"}, folder),
                [
                    "materials/village-2048.png is missing",
                    "materials/town-256.png has no recipe",
                    "materials/village-1024.png is not a PNG of 1024 pixels",
                ],
            )


def sound(**changes):
    base = {
        "prompt": "Rain on a tin roof", "loop": True,
        "provider": {"name": "fal", "api": "text-to-audio", "model": "a/b", "settings": {"seed": 1}},
        "licence": {"output": "CC-BY-4.0", "terms": "https://example.com/terms"},
    }
    return base | changes


class SoundProblems(unittest.TestCase):
    def test_accepts_a_complete_recipe(self):
        self.assertEqual(sound_problems(sound()), [])
        self.assertEqual(sound_problems(sound(rpm=2074)), [])

    def test_refuses_a_sound_without_the_terms_of_its_service(self):
        self.assertEqual(sound_problems(sound(licence={"output": "CC-BY-4.0"})), ["licence has no terms"])

    def test_names_a_missing_and_an_unknown_field(self):
        incomplete = sound(volume=3)
        del incomplete["licence"]
        self.assertEqual(sound_problems(incomplete), ["missing field licence", "unknown field volume"])

    def test_refuses_a_wrong_loop_or_rpm(self):
        self.assertEqual(len(sound_problems(sound(loop="yes"))), 1)
        for rpm in (0, -5, 20.5, "2000", True):
            self.assertEqual(len(sound_problems(sound(rpm=rpm))), 1, rpm)


class SoundFileProblems(unittest.TestCase):
    def test_pairs_each_recipe_with_an_ogg_vorbis_file(self):
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            (folder / "rain.ogg").write_bytes(b"OggS" + bytes(24) + b"\x01vorbis" + bytes(23))
            (folder / "wind.ogg").write_bytes(b"RIFF" + bytes(60))
            (folder / "horn.ogg").write_bytes(b"OggS")
            self.assertEqual(
                sound_file_problems({"rain", "wind", "skid"}, folder),
                ["sounds/skid.ogg is missing", "sounds/horn.ogg has no recipe", "sounds/wind.ogg is not an Ogg Vorbis file"],
            )


if __name__ == "__main__":
    unittest.main()
