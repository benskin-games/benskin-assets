"""Makes the fine copy of a person who has no detailed model: more triangles, on the curves of the body itself.

Run it inside Blender: `rounder_body.py -- BODY.glb AFTER.glb [--times 2]`. It adds no new detail. Cheeks,
sleeves and shoes lose their corners, and the person looks the same. The picture and the skeleton stay.
"""

import argparse
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
from bake_body import load
from finer_body import save

# An edge between two sides that differ more than this is a corner that someone made, in degrees.
SHARP = 60
# An edge that bends less than this is flat to the eye, in metres and as a share of its length.
BENT, BENT_SHARE = 0.0002, 0.006
# No new corner lies further from the old edge than this share of its length.
MOST_BENT = 0.16


def curves(mesh):
    """The new corner of each edge, on the curve that the normals of its two ends ask for."""
    corners = np.array([vert.co for vert in mesh.vertices])
    light = np.array([corner.vector for corner in mesh.corner_normals])
    ends = np.array([edge.vertices for edge in mesh.edges])
    bends, count = np.zeros((len(ends), 3)), np.zeros(len(ends))
    for face in mesh.polygons:
        loops = list(face.loop_indices)
        for loop, after in zip(loops, loops[1:] + loops[:1]):
            one, other = mesh.loops[loop], mesh.loops[after]
            way = corners[other.vertex_index] - corners[one.vertex_index]
            # The middle of the side of a curved point-normal triangle.
            bends[one.edge_index] += (light[after] * (way @ light[after]) - light[loop] * (way @ light[loop])) / 8
            count[one.edge_index] += 1
    bends /= np.maximum(count, 1)[:, None]
    lengths = np.linalg.norm(corners[ends[:, 1]] - corners[ends[:, 0]], axis=1)
    size = np.linalg.norm(bends, axis=1)
    bends *= np.minimum(1, MOST_BENT * lengths / np.maximum(size, 1e-9))[:, None]
    return bends, size > np.maximum(BENT, BENT_SHARE * lengths)


def rounder(mesh):
    """Cuts each edge that bends into two, and puts the new corner on the curve."""
    bends, is_bent = curves(mesh)
    shape = bmesh.new()
    shape.from_mesh(mesh)
    bent = [(edge, Vector(bends[edge.index])) for edge in shape.edges if is_bent[edge.index]]
    for edge, bend in bent:
        _, new = bmesh.utils.edge_split(edge, edge.verts[0], 0.5)
        new.co += bend
    bmesh.ops.triangulate(shape, faces=[face for face in shape.faces if len(face.verts) > 3], quad_method="SHORT_EDGE")
    shape.to_mesh(mesh)
    shape.free()


def main():
    options = argparse.ArgumentParser()
    options.add_argument("body", type=Path)
    options.add_argument("after", type=Path)
    options.add_argument("--times", type=int, default=2)
    options = options.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    body, skeleton = load(options.body)
    skeleton.data.pose_position = "REST"
    bpy.context.view_layer.update()
    mesh = body.data
    mesh.shade_smooth()
    mesh.set_sharp_from_angle(angle=math.radians(SHARP))
    before = len(mesh.polygons)
    for _ in range(options.times):
        rounder(mesh)
    save(body, skeleton, body.name, options.after)
    print(f"rounder-body: {options.after.name}: {before} triangles, now {len(mesh.polygons)}")


if __name__ == "__main__":
    main()
