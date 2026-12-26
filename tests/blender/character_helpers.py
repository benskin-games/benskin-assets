"""What the tests of the characters share. They run inside Blender."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from mesh_tools.skeleton import BONES


def run(root, name="clean_characters", seed="0"):
    command = [bpy.app.binary_path, "--background", "--factory-startup", "--python-exit-code", "1"]
    command += ["--python", ROOT / f"scripts/{name}.py", "--", "--root", root]
    return subprocess.run(command, capture_output=True, text=True, env=os.environ | {"PYTHONHASHSEED": seed})


def copy_person(name, root):
    """Copies the recipe of a person, the mesh, its fine copy and the other coats."""
    shutil.copy(ROOT / f"recipes/meshes/{name}.toml", root / "recipes/meshes")
    others = [path for kind in ("fine.glb", "*.png") for path in (ROOT / "models").glob(f"{name}-{kind}")]
    for path in (ROOT / f"models/{name}.glb", *others):
        shutil.copy(path, root / "models")


def corners(body):
    """Lists the place, the texture point and the weights of each corner."""
    names = [group.name for group in body.vertex_groups]
    uv = body.data.uv_layers.active.data
    found = []
    for loop in body.data.loops:
        vert = body.data.vertices[loop.vertex_index]
        weights = {names[group.group]: group.weight for group in vert.groups}
        found.append([*vert.co, *uv[loop.index].uv, *(weights.get(name, 0) for name in sorted(BONES))])
    return np.array(found)


def farthest(corners, others):
    """How far any corner is from the nearest of the others, in its place, its texture point or a weight."""
    most = 0
    for some in np.array_split(corners, 40):
        nearest = ((some[:, None, :5] - others[None, :, :5]) ** 2).sum(axis=-1).argmin(axis=1)
        most = max(most, np.abs(some - others[nearest]).max())
    return most
