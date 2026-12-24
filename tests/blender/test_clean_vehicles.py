"""Tests of scripts/clean_meshes.py on the handcart and the vehicles. They run inside Blender."""

import re
import shutil
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from mesh_helpers import ROOT, read_png, run
from mesh_tools.colours import sample, to_lab, to_srgb
from mesh_tools.light import light_copy
from mesh_tools.texture import ORIGINAL_SIZE, save_original


class CleanHandcart(unittest.TestCase):
    """The handcart keeps the rust and the dirt of its texture, and its wheels turn."""

    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.root = Path(folder.name)
        for name in ("concepts", "meshes"):
            (cls.root / "recipes" / name).mkdir(parents=True)
            shutil.copy(ROOT / f"recipes/{name}/handcart.toml", cls.root / "recipes" / name)
        shutil.copytree(ROOT / "style", cls.root / "style")
        (cls.root / "models").mkdir()
        shutil.copy(ROOT / "models/handcart.glb", cls.root / "models")
        cls.recipe, cls.clean = cls.root / "recipes/meshes/handcart.toml", cls.root / "models/clean/handcart.glb"
        cls.result = run(cls.root)
        assert cls.result.returncode == 0, cls.result.stdout
        cls.before = cls.colours(cls.root / "models/handcart.glb")
        cls.after = cls.colours(cls.clean, cls.clean.with_suffix(".png"))
        cls.parts = {thing.name: thing for thing in bpy.context.scene.objects if thing.type == "MESH"}

    @staticmethod
    def colours(path, original=None):
        """Opens a file, and lists the colour in the middle of each face, in the order of its place in the texture."""
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=str(path))
        things = [thing for thing in bpy.context.scene.objects if thing.type == "MESH"]
        points = np.array([np.mean([t.data.uv_layers.active.data[i].uv[:] for i in f.loop_indices], axis=0) for t in things for f in t.data.polygons])
        points = points[np.lexsort(np.round(points, 4).T)]
        if original:
            return sample(read_png(original), points)
        image = next(n.image for n in things[0].data.materials[0].node_tree.nodes if n.type == "TEX_IMAGE")
        return sample(to_lab(np.array(image.pixels).reshape(*image.size[::-1], -1)[..., :3]), points)

    def test_the_colours_of_the_texture_stay(self):
        self.assertEqual(self.after.shape, self.before.shape)
        self.assertLess(np.percentile(np.linalg.norm(self.after - self.before, axis=-1), 95), 1)

    def test_only_the_wheels_are_apart_from_the_frame(self):
        self.assertEqual(sorted(self.parts), ["frame", "wheel_left", "wheel_right"])

    def test_a_wheel_turns_around_its_axle(self):
        for name, side in (("wheel_left", -1), ("wheel_right", 1)):
            points = np.array([vert.co for vert in self.parts[name].data.vertices])
            radius = np.hypot(points[:, 0], points[:, 2])
            self.assertAlmostEqual(radius.max(), 0.33, delta=0.01)
            np.testing.assert_allclose((points.max(axis=0) + points.min(axis=0))[[0, 2]] / 2, 0, atol=0.01)
            place = self.parts[name].matrix_world.translation
            self.assertGreater(side * place.y, 0)
            self.assertAlmostEqual(place.z - radius.max(), 0, delta=0.01)

    def test_refuses_to_keep_the_colours_and_add_a_block(self):
        text = self.recipe.read_text()
        files = {path: path.read_bytes() for path in (self.clean, self.clean.with_suffix(".png"))}
        try:
            block = '[[blocks]]\nbox = [0, 0, 1, 0.1, 0.1, 1.1]\ncolour = "charcoal"\npart = "frame"\n\n[provider]'
            self.recipe.write_text(text.replace("[provider]", block))
            result = run(self.root)
            self.assertEqual(result.returncode, 1)
            self.assertIn("cannot add faces", result.stdout)
        finally:
            self.recipe.write_text(text)
            for path, content in files.items():
                path.write_bytes(content)

    def clean_with_a_coat(self, folder):
        """Cleans a copy of the handcart whose recipe asks for a coat in a file."""
        root = Path(folder) / "copy"
        shutil.copytree(self.root, root)
        recipe = root / "recipes/meshes/handcart.toml"
        recipe.write_text('coats = ["blue"]\n' + recipe.read_text())
        return root

    def test_a_coat_keeps_the_colours_of_its_file(self):
        with tempfile.TemporaryDirectory() as folder:
            root = self.clean_with_a_coat(folder)
            blue = np.full((ORIGINAL_SIZE, ORIGINAL_SIZE, 3), (0.2, 0.4, 0.8))
            save_original(root / "models/handcart-blue.png", blue)
            result = run(root)
            self.assertEqual(result.returncode, 0, result.stdout)
            found = to_srgb(read_png(root / "models/clean/handcart-blue.png"))
            np.testing.assert_allclose(found, blue, atol=0.01)
            small = to_srgb(read_png(root / "models/clean/handcart-blue-small.png"))
            width = tomllib.loads((root / "recipes/meshes/handcart.toml").read_text())["texture"]
            self.assertEqual(small.shape[:2], (width, width))
            np.testing.assert_allclose(small, np.broadcast_to(blue[0, 0], small.shape), atol=0.01)
            self.assertEqual((root / "models/clean/handcart.glb").read_bytes(), self.clean.read_bytes())

    def test_refuses_a_coat_without_a_file(self):
        with tempfile.TemporaryDirectory() as folder:
            result = run(self.clean_with_a_coat(folder))
            self.assertEqual(result.returncode, 1)
            self.assertIn("the coat blue has no file handcart-blue.png", result.stdout)

    def test_the_same_input_gives_the_same_bytes(self):
        first = [self.clean.read_bytes(), self.clean.with_suffix(".png").read_bytes()]
        run(self.root, seed="7")
        self.assertEqual([self.clean.read_bytes(), self.clean.with_suffix(".png").read_bytes()], first)


class CleanVehicles(unittest.TestCase):
    """The game turns the wheels of each vehicle, and steers those in front."""

    # The radius of the front and of the rear wheels, in metres.
    RADII = {"taxi": (0.31, 0.30), "car": (0.31, 0.31), "suv": (0.40, 0.39), "minibus": (0.34, 0.34), "bus": (0.59, 0.59), "truck": (0.54, 0.47)}
    CARS = {"pickup": (0.41, 0.41), "station-wagon": (0.35, 0.33), "midibus": (0.39, 0.39), "hatchback": (0.28, 0.28)}
    TRUCKS = {"dump-truck": (0.60, 0.62), "tanker": (0.53, 0.54), "market-truck": (0.57, 0.56), "timber-truck": (0.66, 0.67), "container-truck": (0.60, 0.60)}
    TRICYCLE = {"tricycle": (0.33, 0.29)}
    SIDES = ("left", "right")
    # The wheels of a vehicle that has more or fewer than two axles with two wheels each.
    AXLES = {f"wheel_{end}_{side}" for side in ("left", "right") for end in ("front", "middle_1", "middle_2", "rear")}
    OTHER_WHEELS = {"timber-truck": AXLES, "container-truck": AXLES, "tricycle": {"wheel_front", "wheel_rear_left", "wheel_rear_right"}}

    def test_each_wheel_turns_around_its_axle_and_stands_on_the_ground(self):
        self.check(self.RADII)

    def test_the_newer_cars_do_too(self):
        self.check(self.CARS)

    def test_the_newer_trucks_do_too(self):
        self.check(self.TRUCKS)

    def test_the_tricycle_has_one_wheel_in_front(self):
        self.check(self.TRICYCLE)

    def check(self, vehicles):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for name in ("concepts", "meshes"):
                (root / "recipes" / name).mkdir(parents=True)
            shutil.copytree(ROOT / "style", root / "style")
            (root / "models").mkdir()
            for name in vehicles:
                for kind in ("concepts", "meshes"):
                    # The coats change neither the wheels nor the light copy.
                    text = (ROOT / f"recipes/{kind}/prop-{name}.toml").read_text()
                    (root / f"recipes/{kind}/prop-{name}.toml").write_text(re.sub(r"(?m)^coats = .*\n", "", text))
                shutil.copy(ROOT / f"models/prop-{name}.glb", root / "models")
            result = run(root)
            self.assertEqual(result.returncode, 0, result.stdout)
            for name, radii in vehicles.items():
                with self.subTest(name):
                    self.check_wheels(root / f"models/clean/prop-{name}.glb", radii, self.OTHER_WHEELS.get(name))
                    recipe = tomllib.loads((ROOT / f"recipes/meshes/prop-{name}.toml").read_text())
                    self.check_light_copy(root / f"models/clean/prop-{name}.glb", recipe["light"], recipe.get("light_scraps", 0))

    def check_light_copy(self, path, most, scraps):
        shapes = []
        for file in (path, light_copy(path)):
            bpy.ops.wm.read_factory_settings(use_empty=True)
            bpy.ops.import_scene.gltf(filepath=str(file))
            bpy.context.view_layer.update()
            things = [thing for thing in bpy.context.scene.objects if thing.type == "MESH"]
            points = np.array([thing.matrix_world @ vert.co for thing in things for vert in thing.data.vertices])
            shapes.append((points.min(axis=0), points.max(axis=0)))
        [light] = things
        self.assertLessEqual(len(light.data.polygons), most)
        self.assertTrue(light.data.uv_layers, "the texture of the whole mesh does not fit it")
        self.assertFalse([image for image in bpy.data.images if image.size[0]], "it has a texture of its own")
        # Without its small pieces, such as mirrors, it may be a little smaller.
        np.testing.assert_allclose(shapes[1], shapes[0], atol=max(0.06, scraps / 2))

    def check_wheels(self, path, radii, wheels=None):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=str(path))
        bpy.context.view_layer.update()
        parts = {thing.name: thing for thing in bpy.context.scene.objects if thing.type == "MESH"}
        wheels = wheels or {f"wheel_{end}_{side}" for end in ("front", "rear") for side in self.SIDES}
        self.assertEqual(set(parts), wheels | {"frame"})
        for name in wheels:
            end, side = name.split("_")[1], name.split("_")[-1]
            place, points = parts[name].matrix_world.translation, np.array([vert.co for vert in parts[name].data.vertices])
            radius = np.hypot(points[:, 0], points[:, 2]).max()
            self.assertAlmostEqual(radius, radii[end != "front"], delta=0.03, msg=name)
            # A wheel that is not round enough would jump up and down.
            self.assertAlmostEqual(place.z + points[:, 2].min(), 0, delta=0.03, msg=name)
            if end != "middle":
                self.assertEqual(place.x < 0, end == "front", name)
            if side in self.SIDES:
                self.assertEqual(place.y < 0, side == "left", name)


if __name__ == "__main__":
    unittest.main(argv=["mesh-tests"])
