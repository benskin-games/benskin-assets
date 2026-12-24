"""What the tests of the mesh scripts share. They run inside Blender."""

import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tomllib
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from mesh_tools.colours import hex_to_srgb, sample, side_colour, to_lab
from mesh_tools.shape import find_parts


def run(root, seed="0"):
    """Cleans the meshes of a folder in a Blender of its own."""
    command = [bpy.app.binary_path, "--background", "--factory-startup", "--python-exit-code", "1"]
    command += ["--python", ROOT / "scripts/clean_meshes.py", "--", "--root", root]
    return subprocess.run(command, capture_output=True, text=True, env=os.environ | {"PYTHONHASHSEED": seed})


def edit(path, change):
    """Rewrites a GLB after `change` has edited its description and its binary data."""
    data = path.read_bytes()
    length = struct.unpack_from("<I", data, 12)[0]
    content, binary = json.loads(data[20 : 20 + length]), bytearray(data[28 + length :])
    change(content, binary)
    text = json.dumps(content).encode()
    text += b" " * (-len(text) % 4)
    chunks = struct.pack("<I4s", len(text), b"JSON") + text + struct.pack("<I4s", len(binary), b"BIN\0") + binary
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 12 + len(chunks)) + chunks)


def read_png(path):
    """Returns the colours of a PNG in CIELAB, from the bottom row up, as the UV layout counts them."""
    image = bpy.data.images.load(str(path))
    return to_lab(np.array(image.pixels).reshape(image.size[1], image.size[0], -1)[..., :3])


def furthest_leak(mesh, lab, chroma):
    """Returns how far any texel that a face reads at 64 px is from the nearest colour of the mesh.

    Each point also reads the texels around it, as the graphics chip does.
    """
    step = len(lab) // 64
    small = lab.reshape(64, step, 64, step, 3).mean(axis=(1, 3))
    uv, furthest = mesh.loops.layers.uv.active, 0
    grid = np.array([(i, j, 8 - i - j) for i in range(9) for j in range(9 - i)]) / 8
    for part in find_parts(mesh):
        colour = side_colour(part, uv, lab)[1:]
        colour = chroma[np.linalg.norm(chroma - colour, axis=1).argmin()]
        points = np.concatenate([grid @ np.array([loop[uv].uv for loop in face.loops]) for face in part])
        for corner in ((-0.5, -0.5), (-0.5, 0.5), (0.5, -0.5), (0.5, 0.5)):
            near = sample(small, points + np.array(corner) / 64)[:, 1:]
            furthest = max(furthest, np.linalg.norm(near - colour, axis=1).max())
    return furthest


def chroma_of(*names):
    palette = tomllib.loads((ROOT / "style/palette.toml").read_text())["colours"]
    return np.array([to_lab(hex_to_srgb(palette[name]))[1:] for name in names])


def copy_bike(root):
    """Copies the bike and what its cleaning reads. Returns its recipe and its clean version."""
    for name in ("recipes", "style"):
        shutil.copytree(ROOT / name, root / name)
    (root / "models").mkdir()
    shutil.copy(ROOT / "models/bike.glb", root / "models/bike.glb")
    recipe = root / "recipes/meshes/bike.toml"
    # Each coat takes seconds. `CoatsOfTheBike` tests them with one of its own.
    recipe.write_text(re.sub(r"(?ms)^\[coats\..*?(?=^\[(?!coats))", "", recipe.read_text()))
    return recipe, root / "models/clean/bike.glb"
