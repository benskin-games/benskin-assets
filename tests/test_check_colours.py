import struct
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
from check_colours import (
    delta_e,
    hex_to_rgb,
    main_colours,
    nearest,
    problems,
    read_png,
    srgb_to_lab,
)

PALETTE = {"laterite": "#A8532B", "asphalt": "#4A4A4F", "sky_day": "#9EC7E0"}


def chunk(tag: bytes, payload: bytes) -> bytes:
    return struct.pack(">I", len(payload)) + tag + payload + struct.pack(">I", zlib.crc32(tag + payload))


def png(width: int, height: int, rows: list[bytes], colour_type: int = 2) -> bytes:
    channels = 4 if colour_type == 6 else 3
    header = struct.pack(">IIBBBBB", width, height, 8, colour_type, 0, 0, 0)
    scanlines = b"".join(b"\x00" + row for row in rows)
    assert len(rows) == height and all(len(row) == width * channels for row in rows)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(scanlines)) + chunk(b"IEND", b"")


class ColourMaths(unittest.TestCase):
    def test_reads_a_hex_colour(self):
        self.assertEqual(hex_to_rgb("#A8532B"), (168, 83, 43))

    def test_refuses_a_bad_hex_colour(self):
        for text in ("A8532B", "#A8532", "#GGGGGG"):
            with self.assertRaises(ValueError):
                hex_to_rgb(text)

    def test_white_and_black_are_the_end_of_the_lightness(self):
        white = srgb_to_lab((255, 255, 255))
        black = srgb_to_lab((0, 0, 0))
        self.assertAlmostEqual(white[0], 100.0, places=2)
        self.assertAlmostEqual(white[1], 0.0, places=2)
        self.assertAlmostEqual(white[2], 0.0, places=2)
        self.assertEqual(black, (0.0, 0.0, 0.0))

    def test_red_matches_its_published_lab(self):
        lab = srgb_to_lab((255, 0, 0))
        self.assertAlmostEqual(lab[0], 53.24, places=1)
        self.assertAlmostEqual(lab[1], 80.09, places=1)
        self.assertAlmostEqual(lab[2], 67.20, places=1)

    def test_ciede2000_matches_the_sharma_pairs(self):
        pairs = [
            ((50.0, 2.6772, -79.7751), (50.0, 0.0, -82.7485), 2.0425),
            ((50.0, 3.1571, -77.2803), (50.0, 0.0, -82.7485), 2.8615),
            ((50.0, 2.8361, -74.0200), (50.0, 0.0, -82.7485), 3.4412),
            ((50.0, -1.3802, -84.2814), (50.0, 0.0, -82.7485), 1.0000),
            ((50.0, 0.0, 0.0), (50.0, -1.0, 2.0), 2.3669),
        ]
        for first, second, expected in pairs:
            self.assertAlmostEqual(delta_e(first, second), expected, places=4)

    def test_ciede2000_is_symmetric(self):
        a = srgb_to_lab((168, 83, 43))
        b = srgb_to_lab((74, 74, 79))
        self.assertAlmostEqual(delta_e(a, b), delta_e(b, a), places=10)


class PngReader(unittest.TestCase):
    def test_reads_a_rgb_image(self):
        data = png(2, 2, [bytes([255, 0, 0, 0, 255, 0]), bytes([0, 0, 255, 255, 255, 255])])
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "tiny.png"
            path.write_bytes(data)
            width, height, pixels = read_png(path)
        self.assertEqual((width, height), (2, 2))
        self.assertEqual(pixels[0], (255, 0, 0, 255))
        self.assertEqual(pixels[2], (0, 0, 255, 255))
        self.assertEqual(len(pixels), 4)

    def test_reads_a_transparent_pixel(self):
        data = png(1, 1, [bytes([10, 20, 30, 0])], colour_type=6)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "clear.png"
            path.write_bytes(data)
            self.assertEqual(read_png(path)[2], [(10, 20, 30, 0)])

    def test_unfilters_a_sub_line(self):
        # Two pixels: (200, 100, 50) then a pixel stored as a difference from it.
        line = bytes([200, 100, 50, 10, 10, 10])
        raw = zlib.compress(b"\x01" + line)
        header = struct.pack(">IIBBBBB", 2, 1, 8, 2, 0, 0, 0)
        data = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", raw) + chunk(b"IEND", b"")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sub.png"
            path.write_bytes(data)
            pixels = read_png(path)[2]
        self.assertEqual(pixels[0], (200, 100, 50, 255))
        self.assertEqual(pixels[1], (210, 110, 60, 255))

    def test_unfilters_an_up_line(self):
        # Row 2 is stored as a difference from row 1.
        raw = zlib.compress(b"\x00" + bytes([10, 20, 30]) + b"\x02" + bytes([5, 5, 5]))
        header = struct.pack(">IIBBBBB", 1, 2, 8, 2, 0, 0, 0)
        data = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", raw) + chunk(b"IEND", b"")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "up.png"
            path.write_bytes(data)
            pixels = read_png(path)[2]
        self.assertEqual(pixels, [(10, 20, 30, 255), (15, 25, 35, 255)])

    def test_refuses_a_file_that_is_not_a_png(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "note.png"
            path.write_bytes(b"hello, not an image")
            with self.assertRaises(ValueError):
                read_png(path)

    def test_refuses_huge_dimensions_before_allocating(self):
        header = struct.pack(">IIBBBBB", 100000, 100000, 8, 2, 0, 0, 0)
        data = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(b"\x00")) + chunk(b"IEND", b"")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "huge.png"
            path.write_bytes(data)
            with self.assertRaises(ValueError):
                read_png(path)

    def test_refuses_an_unknown_colour_type(self):
        data = png(1, 1, [bytes([1, 2, 3])], colour_type=2)
        header = struct.pack(">IIBBBBB", 1, 1, 8, 5, 0, 0, 0)
        broken = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(b"\x00\x01\x02\x03")) + chunk(b"IEND", b"")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "odd.png"
            path.write_bytes(broken)
            with self.assertRaises(ValueError):
                read_png(path)


class MainColours(unittest.TestCase):
    def test_keeps_the_colours_that_cover_the_image(self):
        pixels = [(200, 0, 0, 255)] * 200 + [(0, 0, 200, 255)] * 50 + [(0, 200, 0, 255)] * 6
        found = main_colours(pixels, min_share=0.05)
        colours = [colour for colour, _ in found]
        self.assertEqual(colours, [(200, 0, 0), (0, 0, 200)])

    def test_ignores_transparent_pixels(self):
        pixels = [(200, 0, 0, 255)] * 10 + [(0, 255, 0, 0)] * 90
        self.assertEqual([colour for colour, _ in main_colours(pixels)], [(200, 0, 0)])

    def test_merges_near_identical_shades(self):
        pixels = [(200, 0, 0, 255)] * 60 + [(201, 0, 0, 255)] * 40
        found = main_colours(pixels)
        self.assertEqual(len(found), 1)
        self.assertAlmostEqual(found[0][1], 1.0)


class Palette(unittest.TestCase):
    def test_nearest_names_the_closest_palette_colour(self):
        name, distance = nearest((168, 83, 43), PALETTE)
        self.assertEqual(name, "laterite")
        self.assertAlmostEqual(distance, 0.0, places=6)

    def test_a_colour_on_the_palette_is_no_problem(self):
        self.assertEqual(problems([((168, 83, 43), 0.9)], PALETTE), [])

    def test_a_foreign_colour_is_a_problem(self):
        found = problems([((220, 40, 30), 0.5)], PALETTE)
        self.assertEqual(len(found), 1)
        self.assertIn("#DC281E", found[0])
        self.assertIn("laterite", found[0])


if __name__ == "__main__":
    unittest.main()
