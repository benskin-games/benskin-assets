"""Measures the main colours of a PNG image against the palette, with the CIEDE2000 distance."""

import argparse
import math
import struct
import sys
import tomllib
import zlib
from pathlib import Path

SIGNATURE = b"\x89PNG\r\n\x1a\n"
CHANNELS = {2: 3, 6: 4}
MAX_SIDE = 4096
MAX_PIXELS = 8_000_000
MAX_DISTANCE = 5.0


def hex_to_rgb(text: str) -> tuple[int, int, int]:
    if len(text) != 7 or not text.startswith("#"):
        raise ValueError(f"{text} is not a #RRGGBB colour")
    try:
        value = int(text[1:], 16)
    except ValueError:
        raise ValueError(f"{text} is not a #RRGGBB colour") from None
    return value >> 16 & 255, value >> 8 & 255, value & 255


def _linear(byte: int) -> float:
    channel = byte / 255
    return channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4


def srgb_to_lab(rgb: tuple[int, int, int]) -> tuple[float, float, float]:
    red, green, blue = (_linear(channel) for channel in rgb)
    x = 0.4124564 * red + 0.3575761 * green + 0.1804375 * blue
    y = 0.2126729 * red + 0.7151522 * green + 0.0721750 * blue
    z = 0.0193339 * red + 0.1191920 * green + 0.9503041 * blue

    def f(t: float) -> float:
        return t ** (1 / 3) if t > 216 / 24389 else (24389 / 27 * t + 16) / 116

    fx, fy, fz = f(x / 0.95047), f(y), f(z / 1.08883)
    return 116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)


def delta_e(first: tuple[float, float, float], second: tuple[float, float, float]) -> float:
    """The CIEDE2000 distance between two CIELAB colours (Sharma's formulas, kL=kC=kH=1)."""
    l1, a1, b1 = first
    l2, a2, b2 = second
    c1, c2 = math.hypot(a1, b1), math.hypot(a2, b2)
    c_mean = (c1 + c2) / 2
    g = 0.5 * (1 - math.sqrt(c_mean**7 / (c_mean**7 + 25**7)))
    a1p, a2p = (1 + g) * a1, (1 + g) * a2
    c1p, c2p = math.hypot(a1p, b1), math.hypot(a2p, b2)
    h1p = math.degrees(math.atan2(b1, a1p)) % 360
    h2p = math.degrees(math.atan2(b2, a2p)) % 360
    dl = l2 - l1
    dc = c2p - c1p
    if c1p * c2p == 0:
        dh = 0.0
        h_mean = h1p + h2p
    else:
        dh = h2p - h1p
        if dh > 180:
            dh -= 360
        elif dh < -180:
            dh += 360
        if abs(h1p - h2p) <= 180:
            h_mean = (h1p + h2p) / 2
        elif h1p + h2p < 360:
            h_mean = (h1p + h2p + 360) / 2
        else:
            h_mean = (h1p + h2p - 360) / 2
    dh_bar = 2 * math.sqrt(c1p * c2p) * math.sin(math.radians(dh / 2))
    l_mean = (l1 + l2) / 2
    c_bar = (c1p + c2p) / 2
    t = (
        1
        - 0.17 * math.cos(math.radians(h_mean - 30))
        + 0.24 * math.cos(math.radians(2 * h_mean))
        + 0.32 * math.cos(math.radians(3 * h_mean + 6))
        - 0.20 * math.cos(math.radians(4 * h_mean - 63))
    )
    sl = 1 + 0.015 * (l_mean - 50) ** 2 / math.sqrt(20 + (l_mean - 50) ** 2)
    sc = 1 + 0.045 * c_bar
    sh = 1 + 0.015 * c_bar * t
    rt = (
        -2
        * math.sqrt(c_bar**7 / (c_bar**7 + 25**7))
        * math.sin(math.radians(60 * math.exp(-(((h_mean - 275) / 25) ** 2))))
    )
    return math.sqrt((dl / sl) ** 2 + (dc / sc) ** 2 + (dh_bar / sh) ** 2 + rt * (dc / sc) * (dh_bar / sh))


def _paeth(left: int, up: int, up_left: int) -> int:
    estimate = left + up - up_left
    distances = (abs(estimate - left), abs(estimate - up), abs(estimate - up_left))
    if distances[0] <= distances[1] and distances[0] <= distances[2]:
        return left
    return up if distances[1] <= distances[2] else up_left


def _unfilter(kind: int, line: bytearray, previous: bytes, bpp: int) -> None:
    if kind == 0:
        return
    if kind not in (1, 2, 3, 4):
        raise ValueError(f"unknown filter {kind}")
    for index in range(len(line)):
        left = line[index - bpp] if index >= bpp else 0
        up = previous[index]
        up_left = previous[index - bpp] if index >= bpp else 0
        if kind == 1:
            line[index] = (line[index] + left) & 255
        elif kind == 2:
            line[index] = (line[index] + up) & 255
        elif kind == 3:
            line[index] = (line[index] + (left + up) // 2) & 255
        else:
            line[index] = (line[index] + _paeth(left, up, up_left)) & 255


def read_png(path: Path) -> tuple[int, int, list[tuple[int, int, int, int]]]:
    """Reads an 8-bit RGB or RGBA PNG without a dependency, and refuses anything else."""
    data = Path(path).read_bytes()
    if not data.startswith(SIGNATURE):
        raise ValueError(f"{path}: not a PNG file")
    header = None
    compressed = bytearray()
    offset = len(SIGNATURE)
    while offset + 8 <= len(data):
        length, tag = struct.unpack(">I4s", data[offset : offset + 8])
        payload = data[offset + 8 : offset + 8 + length]
        offset += 12 + length
        if tag == b"IHDR":
            header = payload
        elif tag == b"IDAT":
            compressed += payload
        elif tag == b"IEND":
            break
    if header is None or not compressed:
        raise ValueError(f"{path}: missing header or pixel data")
    width, height, depth, colour_type, compression, filtering, interlace = struct.unpack(">IIBBBBB", header)
    if depth != 8 or colour_type not in CHANNELS:
        raise ValueError(f"{path}: only 8-bit RGB and RGBA PNG are read")
    if compression or filtering or interlace:
        raise ValueError(f"{path}: unsupported compression, filter or interlace")
    if not (0 < width <= MAX_SIDE and 0 < height <= MAX_SIDE and width * height <= MAX_PIXELS):
        raise ValueError(f"{path}: {width}x{height} is outside the size limits")
    channels = CHANNELS[colour_type]
    stride = width * channels
    expected = height * (stride + 1)
    stream = zlib.decompressobj()
    raw = stream.decompress(bytes(compressed), expected)
    if len(raw) != expected:
        raise ValueError(f"{path}: the pixel data does not match the header")
    pixels = []
    previous = bytes(stride)
    position = 0
    for _ in range(height):
        kind = raw[position]
        line = bytearray(raw[position + 1 : position + 1 + stride])
        position += stride + 1
        _unfilter(kind, line, previous, channels)
        previous = line
        if channels == 4:
            pixels += [tuple(line[index : index + 4]) for index in range(0, stride, 4)]
        else:
            pixels += [(line[index], line[index + 1], line[index + 2], 255) for index in range(0, stride, 3)]
    return width, height, pixels


def main_colours(
    pixels: list[tuple[int, int, int, int]], min_share: float = 0.01, max_colours: int = 8, merge: float = MAX_DISTANCE
) -> list[tuple[tuple[int, int, int], float]]:
    """The colours that cover the image: every shade joins a main colour, then the small ones go."""
    counts: dict[tuple[int, int, int], int] = {}
    for red, green, blue, alpha in pixels:
        if alpha >= 128:
            colour = (red, green, blue)
            counts[colour] = counts.get(colour, 0) + 1
    total = sum(counts.values())
    if not total:
        return []
    labs = {colour: srgb_to_lab(colour) for colour in counts}
    merged: list[tuple[tuple[int, int, int], float]] = []
    for colour, count in sorted(counts.items(), key=lambda item: item[1], reverse=True):
        share = count / total
        lab = labs[colour]
        for index, (chosen, chosen_share) in enumerate(merged):
            if delta_e(lab, labs[chosen]) <= merge:
                merged[index] = (chosen, chosen_share + share)
                break
        else:
            merged.append((colour, share))
    main = sorted((entry for entry in merged if entry[1] >= min_share), key=lambda entry: entry[1], reverse=True)
    return main[:max_colours]


def nearest(colour: tuple[int, int, int], palette: dict[str, str]) -> tuple[str, float]:
    lab = srgb_to_lab(colour)
    return min(((name, delta_e(lab, srgb_to_lab(hex_to_rgb(value)))) for name, value in palette.items()), key=lambda item: item[1])


def problems(found: list[tuple[tuple[int, int, int], float]], palette: dict[str, str], limit: float = MAX_DISTANCE) -> list[str]:
    result = []
    for colour, share in found:
        name, distance = nearest(colour, palette)
        if distance > limit:
            result.append(f"#{colour[0]:02X}{colour[1]:02X}{colour[2]:02X} at {share:.1%} is {distance:.1f} from {name}")
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("images", nargs="+", type=Path)
    parser.add_argument("--palette", type=Path, default=Path(__file__).parent.parent / "style/palette.toml")
    parser.add_argument("--limit", type=float, default=MAX_DISTANCE)
    parser.add_argument("--min-share", type=float, default=0.01)
    parser.add_argument("--max-colours", type=int, default=8)
    args = parser.parse_args(argv)
    palette = tomllib.loads(args.palette.read_text())["colours"]
    failures = []
    for path in args.images:
        try:
            width, height, pixels = read_png(path)
        except (OSError, ValueError) as error:
            failures.append(str(error))
            continue
        found = main_colours(pixels, min_share=args.min_share, max_colours=args.max_colours)
        print(f"{path.name} ({width}x{height})")
        for colour, share in found:
            name, distance = nearest(colour, palette)
            mark = "ok" if distance <= args.limit else "too far"
            print(f"  #{colour[0]:02X}{colour[1]:02X}{colour[2]:02X} {share:6.1%}  nearest {name}  dE00 {distance:5.1f}  {mark}")
        if not found:
            failures.append(f"{path.name}: nothing to measure")
        failures += [f"{path.name}: {problem}" for problem in problems(found, palette, args.limit)]
    print(f"check-colours: {len(args.images)} image(s), {len(failures)} problem(s)")
    for failure in failures:
        print(f"  {failure}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
