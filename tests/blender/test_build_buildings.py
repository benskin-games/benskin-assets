"""Tests of scripts/build_buildings.py. They run inside Blender."""

import math
import sys
import tempfile
import unittest
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).parent))
from mesh_helpers import ROOT

sys.path.insert(0, str(ROOT / "scripts"))
from buildings import BUILDINGS, build, surface
from buildings.light import light_copy
from buildings.solid import Solid
from small_files import read_glb

# The most triangles of a building, and of a house with the wall and the gate of its yard.
MOST_TRIANGLES, MOST_WITH_A_YARD = 75_000, 100_000
# A building with a side longer than this, in metres, has more windows and shops, but still one picture.
LARGE, MOST_WHEN_LARGE = 20, 100_000
# The same for a thing on the terrace of a bar.
MOST_OF_A_THING = 12_000
# The same for a group of things beside a house.
MOST_OF_A_GROUP = 32_000
# What stands together in one detailed model: the plain models, where they are and how wide they are drawn.
FENCE = 5.9


def yard(house, wall):
    return [(house, 0, 1.1, 1), *((wall, x, -FENCE, 1) for x in (-4.3, 4.3)), ("building-gate", 0, -FENCE, 1)]


TOGETHER = {
    "building-yard-wall": [("building-wall", 0, 0, 0.5)],
    "building-villa-yard": yard("building-villa", "building-wall"),
    "building-villa-guarded": yard("building-villa", "building-barbed-wall"),
    "building-terrace": [("prop-parasol-red", -1.95, 0, 1), ("prop-bottle-crates", 2.1, 0.3, 1)],
    "building-terrace-2": [("prop-parasol-green", 1.95, 0, 1), ("prop-grill", -2.2, -0.1, 1)],
    "building-brick-villa": yard("building-brick-hipped-house", "building-wall"),
    "building-brick-villa-2": yard("building-brick-hipped-house-2", "building-barbed-wall"),
    # The pot stands 0.17 m higher, on the stones of the fire.
    "prop-cooking": [("prop-cooking-fire", 0, 0, 1), ("prop-cooking-pot", 0, 0, 1)],
    "building-stadium": [("building-stadium-stand", 0, 0, 1), ("building-stadium-roof", 0, -0.36, 1)],
    # These turn as well. The game has the same places in `show/town_look/clutter.rs`.
    "beside-sand": [("prop-site-sand", 0.0, 1.0, 1, 0.0), ("prop-site-wheelbarrow", 0.2, -1.4, 1, -math.pi / 2 + 0.3)],
    "beside-blocks": [
        ("prop-site-rebar", -0.95, 0.0, 1, math.pi / 2),
        ("prop-site-poles", -0.2, 0.4, 1, math.pi / 2),
        ("prop-site-blocks", 0.75, -1.2, 1, math.pi / 2),
    ],
    "beside-concrete": [
        ("prop-site-gravel", 0.0, 1.15, 1, 0.0),
        ("prop-site-cement", -0.4, -0.4, 1, 0.0),
        ("prop-site-mixer", 0.3, -1.5, 1, 0.0),
    ],
    "beside-scaffold": [("prop-site-scaffold", 0.0, 0.0, 1, math.pi / 2)],
    "beside-rubble": [("prop-rubbish-rubble", 0.0, 0.0, 1, 0.0)],
    "beside-carpentry": [
        ("prop-craft-doors", 0.0, 1.65, 1, 0.0),
        ("prop-craft-bed", 0.0, 0.0, 1, 0.0),
        ("prop-craft-workbench", 0.1, -1.7, 1, 0.0),
    ],
    "beside-sofas": [("prop-craft-sofa", 0.0, 0.45, 1, 0.0), ("prop-craft-stools", 0.3, -0.65, 1, 0.0)],
    "beside-gate": [("prop-craft-gate", 0.0, 0.0, 1, 0.0)],
    "beside-sewing": [("prop-craft-sewing", 0.0, 0.0, 1, 0.0)],
    "beside-pots": [("prop-craft-pots", -0.4, 0.0, 1, 0.0), ("prop-craft-basins", 0.6, 0.0, 1, 0.0)],
    "beside-rubbish": [("prop-rubbish-heap", 0.0, 0.85, 1, 0.0), ("prop-rubbish-litter", 0.1, -1.1, 1, 0.0)],
    "beside-container": [
        ("prop-rubbish-container", 0.0, 0.85, 1, 0.0),
        ("prop-rubbish-litter", 0.3, -0.75, 1, math.pi),
    ],
    "beside-machines": [("prop-rubbish-fridge", 0.0, 0.4, 1, 0.0), ("prop-rubbish-tv", 0.0, -0.7, 1, 0.0)],
    "beside-ashes": [("prop-rubbish-ashes", 0.0, 0.0, 1, 0.0)],
    "beside-bin": [("prop-rubbish-bin", 0.0, 0.0, 1, 0.0)],
    "beside-flowers": [("prop-plant-tyre-pot", 0.0, 0.45, 1, 0.0), ("prop-plant-tyre-pot", 0.0, -0.45, 1, 2.0)],
    "beside-fence": [
        ("prop-plant-thorn-fence", 0.0, 1.22, 1, math.pi / 2),
        ("prop-plant-thorn-fence", 0.0, -1.22, 1, -math.pi / 2),
    ],
    "beside-wash": [
        ("prop-drum", -0.5, 0.7, 1, 0.0),
        ("prop-craft-basins", 0.35, 0.6, 1, 0.0),
        ("prop-jerrycan", 0.7, -0.05, 1, 0.4),
        ("prop-jerrycan", -0.72, 0.0, 1, -0.3),
    ],
}

# The game puts blocks under the houses of the hill, down to this depth. A detailed one brings its own.
FOUNDATION = {"building-hill-house": 0.9, "building-hill-house-2": 0.9, "building-hill-house-3": 0.9}


def old_size(name):
    """The lowest and the highest corner of the plain model that the detailed one replaces."""
    corners = []
    for model, x, y, wide, *turn in TOGETHER.get(name, [(name, 0, 0, 1)]):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=str(ROOT / f"models/{model}.glb"))
        turned = Matrix.Rotation(turn[0] if turn else 0.0, 4, "Z")
        points = [
            turned @ thing.matrix_world @ v.co
            for thing in bpy.data.objects
            if thing.type == "MESH"
            for v in thing.data.vertices
        ]
        corners += [np.array(end) * (wide, 1, 1) + (x, y, 0) for end in (np.min(points, 0), np.max(points, 0))]
    return np.min(corners, 0), np.max(corners, 0) + (0, 0, FOUNDATION.get(name, 0))


class Shapes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.solids = {}
        for name in BUILDINGS:
            solid = Solid()
            build(name, solid)
            cls.solids[name] = solid.mesh

    def test_a_building_fills_the_place_of_the_plain_one(self):
        """The game keeps the walls that a bike hits, the doors and the ways of the plain model."""
        for name, mesh in self.solids.items():
            points = np.array([vert.co for vert in mesh.verts])
            for new, old in zip((points.min(0), points.max(0)), old_size(name)):
                self.assertLess(np.abs(new - old).max(), 0.2, f"{name}: {new} instead of {old}")

    def test_nothing_is_below_the_ground(self):
        for name, mesh in self.solids.items():
            self.assertGreater(min(vert.co.z for vert in mesh.verts), -1e-4, name)

    def test_a_building_keeps_to_its_triangles(self):
        for name, mesh in self.solids.items():
            count = sum(len(face.verts) - 2 for face in mesh.faces)
            low, high = old_size(name)
            most = MOST_WHEN_LARGE if max(high - low) > LARGE else MOST_TRIANGLES
            most = MOST_WITH_A_YARD if len(TOGETHER.get(name, [])) > 1 else most
            most = MOST_OF_A_THING if name.startswith("prop-") else most
            most = MOST_OF_A_GROUP if name.startswith("beside-") else most
            self.assertLess(count, most, name)

    def test_no_shape_has_a_hole(self):
        for name, mesh in self.solids.items():
            self.assertEqual(sum(edge.is_boundary for edge in mesh.edges), 0, name)

    def test_a_light_copy_keeps_the_outline_and_the_layout_of_the_picture(self):
        """The game shows it from 45 metres away, with the picture of the whole model."""
        bpy.ops.wm.read_factory_settings(use_empty=True)
        solid = Solid()
        build("building-shop-row", solid)
        whole = surface.to_thing(solid, "building-shop-row")
        whole.data.uv_layers.new(name="picture")
        light = light_copy(whole, surface.MOST_WHEN_LIGHT)
        self.assertLessEqual(len(light.data.polygons), surface.MOST_WHEN_LIGHT)
        self.assertIn("picture", light.data.uv_layers)
        corners = [np.array([v.co for v in thing.data.vertices]) for thing in (whole, light)]
        for side in (np.min, np.max):
            far_off = np.abs(side(corners[0], 0) - side(corners[1], 0)).max()
            self.assertLess(far_off, 0.1)

    def test_a_light_copy_loses_no_roof_and_no_wall(self):
        """Few triangles are left for each patch of the picture here. A roof once got dark holes that way."""
        bpy.ops.wm.read_factory_settings(use_empty=True)
        solid = Solid()
        build("building-brick-villa", solid)
        whole = surface.to_thing(solid, "building-brick-villa")
        surface.lay_out(whole, 1024)
        light = light_copy(whole, 5_000)
        left, had = (sum(face.area for face in thing.data.polygons) for thing in (light, whole))
        self.assertGreater(left / had, 0.7)

    def test_the_large_picture_goes_in_a_file_of_its_own(self):
        """The game would unpack the pictures of all models at once, and take too much memory."""
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.mesh.primitive_cube_add()
        cube, picture = bpy.context.object, bpy.data.images.new("cube", 2048, 2048)
        picture.pixels.foreach_set(np.tile(np.float32((0.6, 0.3, 0.1, 1.0)), 2048 * 2048))
        picture.pack()
        cube.data.materials.append(surface.shown("cube", picture))
        with tempfile.TemporaryDirectory() as folder:
            model = Path(folder) / "cube-fine.glb"
            surface.write(cube, model)
            before = read_glb(model)
            surface.apart(model)
            large = model.with_suffix(".jpg").read_bytes()
            self.assertIn(large, bytes(before[1]))
            # Once more changes nothing.
            surface.apart(model)
            self.assertEqual(model.with_suffix(".jpg").read_bytes(), large)
            self.assertEqual(len(list(Path(folder).iterdir())), 2)
            bpy.ops.wm.read_factory_settings(use_empty=True)
            bpy.ops.import_scene.gltf(filepath=str(model))
            self.assertEqual([tuple(it.size) for it in bpy.data.images if it.size[0]], [(1024, 1024)])
            (again,) = [thing for thing in bpy.data.objects if thing.type == "MESH"]
            self.assertEqual(len(again.data.polygons), 12)


if __name__ == "__main__":
    unittest.main(argv=["test_build_buildings"], verbosity=2)
