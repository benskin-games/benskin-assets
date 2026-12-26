"""Puts the large picture of a finished building in a file of its own, and leaves a small one in the model.

The game shows the small picture at once. It brings the large ones a few at a time, so that the memory for them does
not grow with the number of buildings.
"""

import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).parents[1]))
from small_files import read_glb, write_glb

# How many texels each side of the picture inside the model has.
INSIDE = 1024


def with_picture(description, binary, picture):
    """The parts of a GLB file with another picture in place of its only one."""
    (image,) = description["images"]
    parts = bytearray()
    for number, view in enumerate(description["bufferViews"]):
        at = view.get("byteOffset", 0)
        part = picture if number == image["bufferView"] else binary[at : at + view["byteLength"]]
        view["byteOffset"], view["byteLength"] = len(parts), len(part)
        parts += part + bytes(-len(part) % 4)
    description["buffers"][0]["byteLength"] = len(parts)
    return description, parts


def apart(model):
    """Writes the picture of `NAME-fine.glb` to `NAME-fine.jpg`. A model whose picture is small stays as it is."""
    description, binary = read_glb(model)
    (image,) = description["images"]
    view = description["bufferViews"][image["bufferView"]]
    at = view.get("byteOffset", 0)
    picture = binary[at : at + view["byteLength"]]
    scratch = model.with_name(f"{model.stem}-scratch.jpg")
    scratch.write_bytes(picture)
    shown = bpy.data.images.load(str(scratch))
    if shown.size[0] > INSIDE:
        model.with_suffix(".jpg").write_bytes(picture)
        shown.scale(INSIDE, INSIDE)
        shown.file_format = "JPEG"
        shown.save(filepath=str(scratch), quality=92)
        write_glb(model, *with_picture(description, binary, scratch.read_bytes()))
    bpy.data.images.remove(shown)
    scratch.unlink()
