"""Tests of scripts/clean_meshes.py on the bike, its parts and its coats. They run inside Blender."""

import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

import bmesh
import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from mesh_helpers import ROOT, chroma_of, copy_bike, furthest_leak, read_png, run
from mesh_tools.colours import hex_to_srgb, sample, side_colour, to_lab
from mesh_tools.shape import find_parts, find_sides, middle_of, within


class CleanBike(unittest.TestCase):
    """The bike has parts, which the game finds by name and moves."""

    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.root = Path(folder.name)
        _, cls.clean = copy_bike(cls.root)
        cls.result = run(cls.root)
        assert cls.result.returncode == 0, cls.result.stdout
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=str(cls.clean), import_shading="FLAT")
        bpy.context.view_layer.update()
        cls.parts = {thing.name: thing for thing in bpy.context.scene.objects if thing.type == "MESH"}
        material = cls.parts["frame"].data.materials[0]
        cls.image = next(n.image for n in material.node_tree.nodes if n.type == "TEX_IMAGE")
        cls.lab = to_lab(np.array(cls.image.pixels).reshape(*cls.image.size[::-1], -1)[..., :3])
        palette = tomllib.loads((ROOT / "style/palette.toml").read_text())["colours"]
        cls.palette = {name: to_lab(hex_to_srgb(colour)) for name, colour in palette.items()}

    def mesh(self, name):
        """Returns a part as it stands on the bike, with the vertices of its seams joined."""
        mesh = bmesh.new()
        self.addCleanup(mesh.free)
        mesh.from_mesh(self.parts[name].data)
        mesh.transform(self.parts[name].matrix_world)
        bmesh.ops.remove_doubles(mesh, verts=mesh.verts, dist=1e-5)
        return mesh

    def points(self, *names):
        return np.array([vert.co for name in names for vert in self.mesh(name).verts])

    def colours(self, name):
        """Returns the palette colours of a part, and how far its sides are from them."""
        mesh, found, furthest = self.mesh(name), set(), 0
        for side in (side for piece in find_parts(mesh) for side in find_sides(piece)):
            colour = side_colour(side, mesh.loops.layers.uv.active, self.lab)
            distances = {name: np.linalg.norm(colour - lab) for name, lab in self.palette.items()}
            found.add(min(distances, key=distances.get))
            furthest = max(furthest, min(distances.values()))
        return found, furthest

    def test_each_part_hangs_from_what_moves_it(self):
        parents = {name: thing.parent.name.split(".")[0] for name, thing in self.parts.items()}
        moving = {"handlebar": "bike", "wheel_front": "handlebar", "tyre_front": "wheel_front"}
        moving |= {"mudguard_front": "handlebar", "headlamp": "handlebar", "headlamp_glass": "headlamp"}
        moving |= {"mirror_left": "handlebar", "mirror_right": "handlebar"}
        moving |= {"wheel_rear": "bike", "tyre_rear": "wheel_rear"}
        fixed = ("frame", "seat", "tank", "side_cover_left", "side_cover_right", "rack")
        fixed += ("guard_front", "guard_left", "guard_right", "stand")
        self.assertEqual(parents, moving | dict.fromkeys(fixed, "bike"))

    def test_no_piece_moves_to_another_part(self):
        # A person looked at these pieces, each part in its own colour. The other 62 are the frame.
        expected = {"handlebar": 22, "wheel_front": 8, "wheel_rear": 8, "rack": 8, "headlamp": 4, "mudguard_front": 4}
        expected |= dict.fromkeys(("tank", "stand", "guard_left", "guard_right", "mirror_left", "mirror_right"), 2)
        one = ("seat", "side_cover_left", "side_cover_right", "guard_front", "headlamp_glass", "tyre_front", "tyre_rear")
        expected |= dict.fromkeys(one, 1) | {"frame": 62}
        self.assertEqual({name: len(find_parts(self.mesh(name))) for name in self.parts}, expected)

    def test_the_bike_is_two_metres_long_and_stands_on_the_ground(self):
        points = self.points(*self.parts)
        self.assertAlmostEqual(np.ptp(points[:, 0]), 2, places=2)
        self.assertAlmostEqual(points[:, 2].min(), 0, places=2)

    def test_the_bike_respects_its_limit_with_every_part_closed(self):
        triangles = 0
        for name in self.parts:
            mesh = self.mesh(name)
            triangles += len(mesh.faces)
            self.assertFalse([edge for edge in mesh.edges if len(edge.link_faces) == 1], f"{name} has a hole")
        self.assertLessEqual(triangles, 6000)

    def test_a_wheel_turns_around_its_axle(self):
        for name in ("front", "rear"):
            tyre = np.array([vert.co for vert in self.parts[f"tyre_{name}"].data.vertices])
            self.assertEqual(self.parts[f"tyre_{name}"].location.length, 0)
            radius = np.hypot(tyre[:, 0], tyre[:, 2])
            np.testing.assert_allclose(np.sort(radius)[-36:], 0.31, atol=1e-4)
            np.testing.assert_allclose([tyre[:, 1].min(), tyre[:, 1].max()], [-0.05, 0.05], atol=1e-4)

    def test_the_handlebar_turns_around_the_line_of_the_fork(self):
        up = self.parts["handlebar"].matrix_world.to_3x3().col[2]
        legs = [p for p in find_parts(self.mesh("handlebar")) if np.ptp([v.co.z for f in p for v in f.verts]) > 0.5]
        self.assertEqual(len(legs), 2)
        for leg in legs:
            points = np.array([vert.co for face in leg for vert in face.verts])
            along = np.linalg.svd(points - points.mean(axis=0))[2][0]
            self.assertGreater(abs(np.dot(along, up)), 0.999)

    def test_the_handlebar_turns_just_behind_the_fork(self):
        turns_at, up = self.parts["handlebar"].matrix_world.translation, self.parts["handlebar"].matrix_world.to_3x3().col[2]
        axle = self.parts["wheel_front"].matrix_world.translation
        self.assertAlmostEqual(turns_at.y, 0, places=3)
        ahead = (axle - turns_at) - (axle - turns_at).dot(up) * up
        self.assertLess(ahead.x, 0)
        self.assertLess(ahead.length, 0.08)

    def test_what_folds_or_breaks_turns_at_its_fixing_point(self):
        for name in ("stand", "headlamp", "mirror_left", "mirror_right"):
            place, points = np.array(self.parts[name].matrix_world.translation), self.points(name)
            gap = np.maximum(points.min(axis=0) - place, place - points.max(axis=0)).max()
            self.assertLess(gap, 0.03, name)

    def test_left_and_right_are_those_of_the_driver(self):
        # The bike looks towards -x, so its left is towards -y.
        self.assertLess(self.points("headlamp")[:, 0].max(), self.points("seat")[:, 0].min())
        for name in ("mirror", "side_cover", "guard"):
            self.assertLess(self.points(f"{name}_left")[:, 1].max(), 0)
            self.assertGreater(self.points(f"{name}_right")[:, 1].min(), 0)

    def test_each_part_has_its_own_colours(self):
        expected = {"tank": {"ripe_plantain", "sheet_metal"}, "seat": {"charcoal"}, "headlamp_glass": {"wall_cream"}}
        expected |= {"side_cover_left": {"bike_red"}, "side_cover_right": {"bike_red"}, "stand": {"charcoal"}}
        expected |= {"tyre_front": {"charcoal"}, "tyre_rear": {"charcoal"}, "rack": {"sheet_metal"}}
        expected |= {"wheel_front": {"sheet_metal"}, "guard_front": {"sheet_metal"}}
        for name, colours in expected.items():
            found, furthest = self.colours(name)
            self.assertEqual(found, colours, name)
            self.assertLess(furthest, 3, name)

    def test_the_number_plate_is_gone(self):
        middles = [middle_of(piece) for piece in find_parts(self.mesh("frame"))]
        self.assertFalse([m for m in middles if within(m, [0.88, -0.03, 0.54, 0.94, 0.03, 0.60])])

    def test_no_other_colour_leaks_in_at_64_pixels(self):
        original = read_png(self.clean.with_suffix(".png"))
        chroma = chroma_of("charcoal", "sheet_metal", "ripe_plantain", "bike_red", "wall_cream")
        for name in self.parts:
            self.assertLess(furthest_leak(self.mesh(name), original, chroma), 12, name)

    def test_the_texture_has_the_size_of_the_recipe(self):
        self.assertEqual(tuple(self.image.size), (1024, 1024))

    def test_the_same_input_gives_the_same_bytes(self):
        first = self.clean.read_bytes()
        run(self.root, seed="7")
        self.assertEqual(self.clean.read_bytes(), first)


class RefusedParts(unittest.TestCase):
    def assert_refused(self, old, new, reason):
        """Cleans the bike with one change in its recipe."""
        with tempfile.TemporaryDirectory() as folder:
            recipe, clean = copy_bike(Path(folder))
            text = recipe.read_text()
            self.assertEqual(text.count(old), 1)
            recipe.write_text(text.replace(old, new))
            result = run(Path(folder))
            self.assertEqual(result.returncode, 1)
            self.assertIn(reason, result.stdout)
            self.assertFalse(clean.exists())

    def test_refuses_a_texture_that_is_too_heavy(self):
        self.assert_refused("texture = 1024", "texture = 2048", "a texture of 2048 pixels")

    def test_refuses_a_box_with_no_piece(self):
        self.assert_refused("[0.90, -0.01, 0.56, 0.92, 0.01, 0.58]", "[3, 3, 3, 4, 4, 4]", "no piece has its middle in the box")

    def test_refuses_a_part_with_no_piece(self):
        self.assert_refused("at = [[0.4, -0.02, 0.7, 0.5, 0.02, 0.78]]", "at = [[3, 3, 3, 4, 4, 4]]", "no piece belongs to seat")

    def test_refuses_a_coat_for_a_part_that_does_not_exist(self):
        self.assert_refused("[provider]", '[coats.night]\nwing = "charcoal"\n\n[provider]', "paints wing, which is not a part")

    def test_refuses_a_coat_with_a_colour_outside_the_palette(self):
        self.assert_refused("[provider]", '[coats.night]\ntank = "pink"\n\n[provider]', "the colour pink, which is not in the palette")

    def test_refuses_a_coat_in_a_file_when_the_palette_gives_the_colours(self):
        self.assert_refused("texture = 1024", 'texture = 1024\ncoats = ["night"]', "only a recipe that keeps the colours")


class CoatsOfTheBike(unittest.TestCase):
    """A coat gives some parts another palette colour, in the layout of the first texture."""

    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        recipe, cls.clean = copy_bike(Path(folder.name))
        coats = '[coats.test]\ntank = "cloth_blue"\nside_cover_left = "wall_cream"\n\n[provider]'
        recipe.write_text(recipe.read_text().replace("[provider]", coats))
        result = run(Path(folder.name))
        assert result.returncode == 0, result.stdout
        cls.first, cls.coat = read_png(cls.clean.with_suffix(".png")), read_png(cls.clean.with_name("bike-test.png"))
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=str(cls.clean))
        cls.parts = {thing.name: thing for thing in bpy.context.scene.objects if thing.type == "MESH"}

    def difference(self, name):
        """Returns how far the coat is from the first texture, in the middle of each face of a part."""
        data = self.parts[name].data
        points = np.array([np.mean([data.uv_layers.active.data[i].uv[:] for i in f.loop_indices], axis=0) for f in data.polygons])
        return np.linalg.norm(sample(self.coat, points) - sample(self.first, points), axis=1)

    def test_the_parts_of_the_coat_have_another_colour(self):
        for name in ("tank", "side_cover_left"):
            self.assertGreater(self.difference(name).min(), 30, name)

    def test_the_other_parts_keep_their_colour(self):
        for name in self.parts.keys() - {"tank", "side_cover_left"}:
            self.assertLess(self.difference(name).max(), 1, name)

    def test_no_other_colour_leaks_in_at_64_pixels(self):
        colours = chroma_of("ripe_plantain", "bike_red", "charcoal", "sheet_metal", "wall_cream", "cloth_blue")
        for thing in self.parts.values():
            mesh = bmesh.new()
            self.addCleanup(mesh.free)
            mesh.from_mesh(thing.data)
            bmesh.ops.remove_doubles(mesh, verts=mesh.verts, dist=1e-5)
            self.assertLess(furthest_leak(mesh, self.coat, colours), 12, thing.name)


if __name__ == "__main__":
    unittest.main(argv=["mesh-tests"])
