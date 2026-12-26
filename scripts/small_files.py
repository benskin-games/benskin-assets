"""Makes the clean files of a character small, for players who pay for each megabyte.

Nothing here needs Blender. A flat, angular character loses nothing that a player can see.
"""

import json
import struct
import zlib

import numpy as np

# The steps of a second, a metre or a turn that the game keeps, as a share of one. Numbers with few digits compress well.
STEPS = {"POSITION": 4096, "NORMAL": 64, "TEXCOORD_0": 4096, "WEIGHTS_0": 1024}
MOVES = 8192
WIDTHS = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
FLOAT = 5126
# A PNG with a palette holds this many colours at most.
COLOURS = 256
ROUNDS = 12


def read_glb(path):
    """Returns the description and the binary part of a GLB file."""
    data = path.read_bytes()
    length = struct.unpack_from("<I", data, 12)[0]
    return json.loads(data[20 : 20 + length]), bytearray(data[28 + length :])


def write_glb(path, description, binary):
    text = json.dumps(description, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    chunks = struct.pack("<I4s", len(text), b"JSON") + text + struct.pack("<I4s", len(binary), b"BIN\0") + binary
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 12 + len(chunks)) + chunks)


def numbers(description, binary, index):
    """Shows the numbers of an accessor, one row for each point, or nothing when they are whole."""
    accessor = description["accessors"][index]
    view = description["bufferViews"][accessor["bufferView"]]
    width = WIDTHS[accessor["type"]]
    if accessor["componentType"] != FLOAT or "byteStride" in view:
        return None
    start = view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
    return np.frombuffer(binary, np.float32, accessor["count"] * width, start).reshape(-1, width)


def round_numbers(description, binary):
    """Drops the digits that nobody sees."""
    for mesh in description["meshes"]:
        for name, index in ((name, index) for part in mesh["primitives"] for name, index in part["attributes"].items()):
            values = numbers(description, binary, index)
            if name not in STEPS or values is None:
                continue
            values[:] = np.round(values * STEPS[name]) / STEPS[name]
            if name == "WEIGHTS_0":
                # They must add up to one, or the point moves towards the feet.
                values[np.arange(len(values)), values.argmax(axis=1)] += 1 - values.sum(axis=1)
            accessor = description["accessors"][index]
            if "min" in accessor:
                accessor["min"], accessor["max"] = values.min(axis=0).tolist(), values.max(axis=0).tolist()
    for index in {sampler["output"] for clip in description.get("animations", []) for sampler in clip["samplers"]}:
        values = numbers(description, binary, index)
        if values is not None:
            values[:] = np.round(values * MOVES) / MOVES


def share_texture(description, binary, name):
    """Takes the only texture out of the file, which then reads it from the file `name` beside it."""
    (image,) = description["images"]
    gone = image.pop("bufferView")
    image["uri"] = name
    views, left = [], bytearray()
    for index, view in enumerate(description["bufferViews"]):
        if index == gone:
            continue
        start = view.get("byteOffset", 0)
        views.append(view | {"byteOffset": len(left)})
        left += binary[start : start + view["byteLength"]]
        left += b"\0" * (-len(left) % 4)
    description["bufferViews"] = views
    description["buffers"] = [{"byteLength": len(left)}]
    for thing in description["accessors"]:
        thing["bufferView"] -= thing["bufferView"] > gone
    return left


def shrink_glb(path, texture=None, last_bones=()):
    """Makes one GLB small. Its texture is then the file `texture`, in the same folder.

    The bones of `last_bones` come last in its skeleton. So a file without them shares the numbers of all others.
    """
    description, binary = read_glb(path)
    round_numbers(description, binary)
    put_last(description, binary, set(last_bones))
    write_glb(path, description, share_texture(description, binary, texture) if texture else binary)


def put_last(description, binary, names):
    """Moves these bones to the end of the skeleton, with all that names a bone by its number."""
    if not names:
        return
    (skin,) = description["skins"]
    order = sorted(range(len(skin["joints"])), key=lambda at: description["nodes"][skin["joints"][at]]["name"] in names)
    skin["joints"] = [skin["joints"][at] for at in order]
    rests = numbers(description, binary, skin["inverseBindMatrices"])
    rests[:] = rests[order]
    now = np.argsort(order)
    for mesh in description["meshes"]:
        for part in mesh["primitives"]:
            accessor = description["accessors"][part["attributes"]["JOINTS_0"]]
            view = description["bufferViews"][accessor["bufferView"]]
            start = view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
            kind = {5121: np.uint8, 5123: np.uint16}[accessor["componentType"]]
            joints = np.frombuffer(binary, kind, accessor["count"] * 4, start)
            joints[:] = now[joints]


def choose_colours(lab, count=COLOURS):
    """Picks the colours that show a picture best, and which one each texel gets.

    A small detail, such as a badge, keeps its own colour: a common colour counts for less than all its texels.
    """
    flat = lab.reshape(-1, 3)
    cells, where, texels = np.unique(np.round(flat).astype(int), axis=0, return_inverse=True, return_counts=True)
    where = where.reshape(-1)
    points, weights = cells.astype(np.float32), np.sqrt(texels).astype(np.float32)
    # Start from colours that are far apart.
    chosen = [int(weights.argmax())]
    away = ((points - points[chosen[0]]) ** 2).sum(axis=1)
    while len(chosen) < min(count, len(points)):
        chosen.append(int((away * np.sqrt(weights)).argmax()))
        away = np.minimum(away, ((points - points[chosen[-1]]) ** 2).sum(axis=1))
    colours = points[chosen]
    nearest = nearest_colour(points, colours)
    for _ in range(ROUNDS):
        for axis in range(3):
            total = np.bincount(nearest, weights, len(colours))
            mean = np.bincount(nearest, weights * points[:, axis], len(colours)) / np.maximum(total, 1e-9)
            colours[:, axis] = np.where(total > 0, mean, colours[:, axis])
        nearest = nearest_colour(points, colours)
    return colours, nearest[where].reshape(lab.shape[:2])


def nearest_colour(points, colours):
    away = (points**2).sum(axis=1)[:, None] - 2 * points @ colours.T + (colours**2).sum(axis=1)
    return away.argmin(axis=1)


def write_png(path, colours, which):
    """Writes a PNG with a palette. `colours` are sRGB from 0 to 1, and row 0 of `which` is at the bottom, as in Blender."""

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    height, width = which.shape
    rows = np.hstack([np.zeros((height, 1), np.uint8), which[::-1].astype(np.uint8)])
    header = struct.pack(">IIBBBBB", width, height, 8, 3, 0, 0, 0)
    palette = np.rint(np.clip(colours, 0, 1) * 255).astype(np.uint8).tobytes()
    data = zlib.compress(rows.tobytes(), 9)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"PLTE", palette) + chunk(b"IDAT", data) + chunk(b"IEND", b""))
