"""Packs the photos of recipes/grounds.toml into the two pictures that the game reads.

Each photo becomes a square of four numbers: how light it is, how high it stands, and which way it
leans along x and z. The colours come from the game. Needs Pillow and numpy, and downloads about
150 MB: python scripts/pack_grounds.py
"""

import io
import json
import tomllib
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).parent.parent
SIZES = (512, 1024)
MAPS = ("Color", "NormalGL", "Displacement", "AmbientOcclusion")
POLY_HAVEN = ("Diffuse", "nor_gl", "Displacement", "AO")


def download(address: str) -> bytes:
    request = urllib.request.Request(address, headers={"User-Agent": "pack-grounds"})
    with urllib.request.urlopen(request) as answer:
        return answer.read()


def maps(source: str) -> list[Image.Image]:
    """The colours, the lean, the height and the shade of a photo, at 2048 px."""
    if "ambientcg.com" in source:
        name = source.split("id=")[1]
        archive = zipfile.ZipFile(io.BytesIO(download(f"https://ambientcg.com/get?file={name}_2K-JPG.zip")))
        files = [archive.read(f"{name}_2K-JPG_{kind}.jpg") for kind in MAPS]
    else:
        listed = json.loads(download(f"https://api.polyhaven.com/files/{source.rsplit('/', 1)[1]}"))
        files = [download(listed[kind]["2k"]["jpg"]["url"]) for kind in POLY_HAVEN]
    return [Image.open(io.BytesIO(content)) for content in files]


def numbers(picture: Image.Image, mode: str, size: int) -> np.ndarray:
    return np.asarray(picture.convert(mode).resize((size, size), Image.LANCZOS), "f4")


def stains(light: np.ndarray) -> np.ndarray:
    """The light without its details. It goes on over the border, as the photo does."""
    size, small = light.shape[0], light.shape[0] // 8
    picture = Image.fromarray((np.clip(light, 0, 1) * 255).astype("u1")).resize((small, small), Image.BOX)
    around = Image.fromarray(np.tile(np.asarray(picture), (3, 3)))
    middle = around.filter(ImageFilter.GaussianBlur(0.12 * small)).crop((small, small, 2 * small, 2 * small))
    return np.asarray(middle.resize((size, size), Image.BICUBIC), "f4") / 255


def packed(photo: list[Image.Image], flatten: float, size: int) -> np.ndarray:
    color, lean, height, shade = photo
    color = numbers(color, "RGB", size) / 255
    linear = np.where(color <= 0.04045, color / 12.92, ((color + 0.055) / 1.055) ** 2.4)
    light = linear @ np.array([0.2126, 0.7152, 0.0722], "f4")
    light = light / (stains(np.sqrt(light)) ** 2 * flatten + light.mean() * (1 - flatten))
    light /= light.mean()
    height = numbers(height, "F", size)
    low, high = np.percentile(height, [0.5, 99.5])
    height = np.clip((height - low) / (high - low), 0, 1) * (0.5 + 0.5 * numbers(shade, "L", size) / 255)
    lean = numbers(lean, "RGB", size) / 127.5 - 1
    channels = [np.sqrt(np.clip(light, 0, 4)) / 2, height, lean[..., 0] * 0.5 + 0.5, -lean[..., 1] * 0.5 + 0.5]
    return (np.clip(np.dstack(channels), 0, 1) * 255 + 0.5).astype("u1")


def main() -> None:
    recipe = tomllib.loads((ROOT / "recipes/grounds.toml").read_text())
    photos = [(maps(photo["source"]), photo["flatten"]) for photo in recipe["photo"]]
    for size in SIZES:
        layers = [packed(photo, flatten, size) for photo, flatten in photos]
        path = ROOT / f"grounds/ground-{size}.png"
        Image.fromarray(np.concatenate(layers)).save(path)
        print(path.relative_to(ROOT))


if __name__ == "__main__":
    main()
