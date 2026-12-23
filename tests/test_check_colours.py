import contextlib
import io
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
    main,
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


def filtered_png(width: int, height: int, rows: list[tuple[int, bytes]]) -> bytes:
    """A PNG whose rows carry their own filter kind and stored bytes."""
    header = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    scanlines = b"".join(bytes([kind]) + row for kind, row in rows)
    assert len(rows) == height and all(len(row) == width * 3 for _, row in rows)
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

    def test_mid_grey_uses_the_srgb_curve(self):
        # 128 is 0.2159 linear, not 128/255 = 0.5020: the published L* is 53.585.
        lab = srgb_to_lab((128, 128, 128))
        self.assertAlmostEqual(lab[0], 53.585, places=2)
        self.assertAlmostEqual(lab[1], 0.0, places=2)
        self.assertAlmostEqual(lab[2], 0.0, places=2)

    def test_ciede2000_matches_the_sharma_pairs(self):
        pairs = [
            ((50.0, 2.6772, -79.7751), (50.0, 0.0, -82.7485), 2.0425),
            ((50.0, 3.1571, -77.2803), (50.0, 0.0, -82.7485), 2.8615),
            ((50.0, 2.8361, -74.0200), (50.0, 0.0, -82.7485), 3.4412),
            ((50.0, -1.3802, -84.2814), (50.0, 0.0, -82.7485), 1.0000),
            ((50.0, 0.0, 0.0), (50.0, -1.0, 2.0), 2.3669),
            ((50.0, 2.5, 0.0), (73.0, 25.0, -18.0), 27.1492),
            ((50.0, 2.5, 0.0), (61.0, -5.0, 29.0), 22.8977),
            ((50.0, 2.5, 0.0), (56.0, -27.0, -3.0), 31.9030),
            ((50.0, 2.5, 0.0), (58.0, 24.0, 15.0), 19.4535),
            ((60.2574, -34.0099, 36.2677), (60.4626, -34.1751, 39.4387), 1.2644),
            ((63.0109, -31.0961, -5.8663), (62.8187, -29.7946, -4.0864), 1.2630),
            ((35.0831, -44.1164, 3.7933), (35.0232, -40.0716, 1.5901), 1.8645),
            ((22.7233, 20.0904, -46.6940), (23.0331, 14.9730, -42.5619), 2.0373),
            ((90.8027, -2.0831, 1.4410), (91.1528, -1.6435, 0.0447), 1.4441),
            ((90.9257, -0.5406, -0.9208), (88.6381, -0.8985, -0.7239), 1.5381),
            ((6.7747, -0.2908, -2.4247), (5.8714, -0.0985, -2.2286), 0.6377),
            ((2.0776, 0.0795, -1.1350), (0.9033, -0.0636, -0.5514), 0.9082),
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

    def test_unfilters_an_average_line(self):
        # Row 2 is each pixel minus the mean of its left and up neighbours.
        rows = [(0, bytes([10, 20, 30, 40, 50, 60])), (3, bytes([95, 100, 105, 60, 60, 60]))]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "average.png"
            path.write_bytes(filtered_png(2, 2, rows))
            pixels = read_png(path)[2]
        self.assertEqual(pixels, [(10, 20, 30, 255), (40, 50, 60, 255), (100, 110, 120, 255), (130, 140, 150, 255)])

    def test_unfilters_a_paeth_line(self):
        # Row 2 is each pixel minus the Paeth predictor of its left, up and up-left neighbours.
        rows = [(0, bytes([10, 20, 30, 40, 50, 60])), (4, bytes([90, 90, 90, 30, 30, 30]))]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "paeth.png"
            path.write_bytes(filtered_png(2, 2, rows))
            pixels = read_png(path)[2]
        self.assertEqual(pixels, [(10, 20, 30, 255), (40, 50, 60, 255), (100, 110, 120, 255), (130, 140, 150, 255)])

    def test_refuses_a_file_that_is_not_a_png(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "note.png"
            path.write_bytes(b"hello, not an image")
            with self.assertRaises(ValueError):
                read_png(path)

    def test_refuses_a_side_over_the_limit(self):
        # Valid pixel data, so only the 4096 limit can refuse this 4097 x 1 image.
        data = png(4097, 1, [bytes([7, 8, 9]) * 4097])
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "wide.png"
            path.write_bytes(data)
            with self.assertRaises(ValueError) as raised:
                read_png(path)
        self.assertIn("size limits", str(raised.exception))

    def test_refuses_more_pixels_than_the_cap(self):
        # 2828 x 2829 is 8,000,412 pixels: each side is under 4096, so only the pixel cap can refuse it.
        header = struct.pack(">IIBBBBB", 2828, 2829, 8, 2, 0, 0, 0)
        data = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(b"\x00")) + chunk(b"IEND", b"")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "many.png"
            path.write_bytes(data)
            with self.assertRaises(ValueError) as raised:
                read_png(path)
        self.assertIn("size limits", str(raised.exception))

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

    def test_many_shades_of_one_colour_are_one_main_colour(self):
        # 125 shades, each 0.8% of the image, under the minimum share on its own.
        pixels = [(200 + index % 5, index // 5 % 5, index // 25, 255) for index in range(125) for _ in range(8)]
        found = main_colours(pixels, min_share=0.01)
        self.assertEqual(len(found), 1)
        self.assertAlmostEqual(found[0][1], 1.0)

    def test_keeps_at_most_the_max_colours(self):
        # Five reds, each 20%, far apart from one another.
        pixels = [(red, 0, 0, 255) for red in (0, 60, 120, 180, 240) for _ in range(20)]
        self.assertEqual(len(main_colours(pixels, max_colours=3)), 3)
        self.assertEqual(len(main_colours(pixels, max_colours=20)), 5)


class Main(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.palette = self.folder / "palette.toml"
        self.palette.write_text('[colours]\nlaterite = "#A8532B"\n')

    def image(self, colour, name="image.png"):
        path = self.folder / name
        path.write_bytes(png(2, 2, [bytes(colour) * 2] * 2))
        return path

    def run_main(self, *arguments):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = main([str(argument) for argument in (*arguments, "--palette", self.palette)])
        return code, output.getvalue()

    def test_a_matching_image_exits_zero(self):
        code, _ = self.run_main(self.image((168, 83, 43)))
        self.assertEqual(code, 0)

    def test_a_far_colour_exits_one(self):
        code, output = self.run_main(self.image((255, 0, 255)))
        self.assertEqual(code, 1)
        self.assertIn("too far", output)

    def test_an_unreadable_image_exits_one(self):
        path = self.folder / "note.png"
        path.write_text("not an image")
        self.assertEqual(self.run_main(path)[0], 1)

    def test_a_transparent_image_is_nothing_to_measure(self):
        path = self.folder / "clear.png"
        path.write_bytes(png(2, 2, [bytes([10, 20, 30, 0]) * 2] * 2, colour_type=6))
        code, output = self.run_main(path)
        self.assertEqual(code, 1)
        self.assertIn("nothing to measure", output)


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
