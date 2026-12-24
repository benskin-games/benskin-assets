"""Tests of scripts/clean_meshes.py. They run inside Blender: `just mesh-tests`."""

import hashlib
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest import mock

import bmesh
import bpy
import numpy as np
from mathutils import Matrix

ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import clean_meshes as script

RECIPE = "length_m = {length}\ntriangles = {triangles}\n"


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


def drop_last_triangle(content, binary):
    content["accessors"][content["meshes"][0]["primitives"][0]["indices"]]["count"] -= 3


def move_texture_outside(content, binary):
    accessor = content["accessors"][content["meshes"][0]["primitives"][0]["attributes"]["TEXCOORD_0"]]
    start = content["bufferViews"][accessor["bufferView"]].get("byteOffset", 0) + accessor.get("byteOffset", 0)
    struct.pack_into("<f", binary, start, 1.5)


def add_second_mesh(content, binary):
    content["nodes"].append({"mesh": 0})
    content["scenes"][0]["nodes"].append(len(content["nodes"]) - 1)


def read_png(path):
    """Returns the colours of a PNG in CIELAB, from the bottom row up, as the UV layout counts them."""
    image = bpy.data.images.load(str(path))
    return script.to_lab(np.array(image.pixels).reshape(image.size[1], image.size[0], -1)[..., :3])


def furthest_leak(mesh, lab, chroma):
    """Returns how far any texel that a face reads at 64 px is from the nearest colour of the mesh.

    Each point also reads the texels around it, as the graphics chip does.
    """
    step = len(lab) // 64
    small = lab.reshape(64, step, 64, step, 3).mean(axis=(1, 3))
    uv, furthest = mesh.loops.layers.uv.active, 0
    grid = np.array([(i, j, 8 - i - j) for i in range(9) for j in range(9 - i)]) / 8
    for part in script.find_parts(mesh):
        colour = script.side_colour(part, uv, lab)[1:]
        colour = chroma[np.linalg.norm(chroma - colour, axis=1).argmin()]
        points = np.concatenate([grid @ np.array([loop[uv].uv for loop in face.loops]) for face in part])
        for corner in ((-0.5, -0.5), (-0.5, 0.5), (0.5, -0.5), (0.5, 0.5)):
            near = script.sample(small, points + np.array(corner) / 64)[:, 1:]
            furthest = max(furthest, np.linalg.norm(near - colour, axis=1).max())
    return furthest


def chroma_of(*names):
    palette = tomllib.loads((ROOT / "style/palette.toml").read_text())["colours"]
    return np.array([script.to_lab(script.hex_to_srgb(palette[name]))[1:] for name in names])


class CleanMeshes(unittest.TestCase):
    cleaned = None

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        for name in ("recipes", "style"):
            shutil.copytree(ROOT / name, self.root / name)
        (self.root / "models").mkdir()
        self.source = self.root / "models/prop-bench.glb"
        self.clean = self.root / "models/clean/prop-bench.glb"
        self.original = self.clean.with_suffix(".png")
        shutil.copy(ROOT / "models/prop-bench.glb", self.source)

    def recipe(self, length=1.5, triangles=200):
        (self.root / "recipes/meshes/prop-bench.toml").write_text(RECIPE.format(length=length, triangles=triangles))

    def clean_once(self):
        """Cleans the bench of the repository. The tests that only read the result share one run."""
        if CleanMeshes.cleaned is None:
            self.assertEqual(run(self.root).returncode, 0)
            CleanMeshes.cleaned = self.clean.read_bytes(), self.original.read_bytes()
        self.clean.parent.mkdir(exist_ok=True)
        self.clean.write_bytes(CleanMeshes.cleaned[0])
        self.original.write_bytes(CleanMeshes.cleaned[1])

    def load(self, path):
        """Returns the mesh of a file, and its texture in CIELAB."""
        thing, mesh = script.load(path)
        image = next(n.image for n in thing.data.materials[0].node_tree.nodes if n.type == "TEX_IMAGE")
        pixels = np.array(image.pixels).reshape(image.size[1], image.size[0], -1)[..., :3]
        return mesh, script.to_lab(pixels)

    def assert_refused(self, reason):
        self.clean.parent.mkdir()
        self.clean.write_text("an older clean version")
        self.original.write_text("an older original")
        result = run(self.root)
        self.assertEqual(result.returncode, 1)
        self.assertIn(reason, result.stdout)
        self.assertFalse(self.clean.exists())
        self.assertFalse(self.original.exists())

    def test_the_length_of_the_recipe_is_the_real_length(self):
        self.recipe(length=2)
        self.assertEqual(run(self.root).returncode, 0)
        points = np.array([vert.co for vert in self.load(self.clean)[0].verts])
        self.assertAlmostEqual(np.ptp(points[:, 0]), 2, places=4)

    def test_the_origin_is_on_the_ground_in_the_centre(self):
        self.clean_once()
        points = np.array([vert.co for vert in self.load(self.clean)[0].verts])
        low, high = points.min(axis=0), points.max(axis=0)
        np.testing.assert_allclose([*(low + high)[:2], low[2]], 0, atol=1e-5)

    def test_each_side_has_a_palette_colour_of_the_recipe(self):
        self.clean_once()
        mesh, lab = self.load(self.clean)
        expected = script.to_lab(np.array([script.hex_to_srgb(c) for c in ("#A8532B", "#EADFC8")]))
        used = set()
        for side in (side for part in script.find_parts(mesh) for side in script.find_sides(part)):
            colour = script.side_colour(side, mesh.loops.layers.uv.active, lab)
            distances = np.linalg.norm(expected - colour, axis=1)
            used.add(int(distances.argmin()))
            self.assertLess(distances.min(), 3)
        self.assertEqual(used, {0, 1})

    def test_the_grain_of_the_wood_stays(self):
        self.clean_once()
        light = []
        for path in (self.source, self.clean):
            mesh, lab = self.load(path)
            top = max(script.find_sides(script.find_parts(mesh)[0]), key=lambda side: sum(f.calc_area() for f in side))
            uv = mesh.loops.layers.uv.active
            grid = np.array([(i, j, 40 - i - j) for i in range(41) for j in range(41 - i)]) / 40
            points = [grid @ np.array([loop[uv].uv for loop in face.loops]) for face in top]
            light.append(script.sample(lab, np.concatenate(points))[:, 0])
        self.assertGreater(np.corrcoef(*light)[0, 1], 0.8)

    def test_no_colour_leaks_over_the_edge_of_a_part(self):
        self.clean_once()
        mesh, lab = self.load(self.clean)
        uv = mesh.loops.layers.uv.active
        edges = np.array([(i, 20 - i, 0) for i in range(21)]) / 20
        for part in script.find_parts(mesh):
            colour = script.side_colour(part, uv, lab)
            for face in part:
                corners = np.array([loop[uv].uv for loop in face.loops])
                points = np.concatenate([np.roll(edges, turn, axis=1) @ corners for turn in range(3)])
                for corner in ((-0.5, -0.5), (-0.5, 0.5), (0.5, -0.5), (0.5, 0.5)):
                    near = script.sample(lab, points + np.array(corner) / 256)
                    self.assertLess(np.abs(near - colour)[:, 1:].max(), 12)

    def test_the_texture_does_not_wrap_around(self):
        self.clean_once()
        thing, _ = script.load(self.clean)
        nodes = thing.data.materials[0].node_tree.nodes
        self.assertEqual([n.extension for n in nodes if n.type == "TEX_IMAGE"], ["EXTEND"])

    def test_the_texture_is_256_pixels(self):
        self.clean_once()
        self.assertEqual(self.load(self.clean)[1].shape, (256, 256, 3))

    def test_the_original_is_a_solid_srgb_png_of_2048_pixels(self):
        self.clean_once()
        data = self.original.read_bytes()
        # Width, height, 8 bits a channel, and colour type 2: no transparency.
        self.assertEqual(struct.unpack_from(">4sIIBB", data, 12), (b"IHDR", 2048, 2048, 8, 2))
        self.assertLess(len(data), 10_000_000)

    def test_the_original_has_the_colours_of_the_texture_in_the_glb(self):
        self.clean_once()
        mesh, small = self.load(self.clean)
        large, uv = read_png(self.original), mesh.loops.layers.uv.active
        for side in (side for part in script.find_parts(mesh) for side in script.find_sides(part)):
            off = script.side_colour(side, uv, large) - script.side_colour(side, uv, small)
            self.assertLess(np.linalg.norm(off), 3)

    def test_no_other_colour_leaks_in_at_64_pixels(self):
        self.clean_once()
        mesh = self.load(self.clean)[0]
        self.assertLess(furthest_leak(mesh, read_png(self.original), chroma_of("laterite", "wall_cream")), 12)

    def test_the_glb_says_how_many_metres_its_texture_covers(self):
        self.clean_once()
        data = self.clean.read_bytes()
        node = json.loads(data[20 : 20 + struct.unpack_from("<I", data, 12)[0]])["nodes"][0]
        mesh = self.load(self.clean)[0]
        uv = mesh.loops.layers.uv.active
        # Each edge of the bench keeps its length in the texture, at this scale.
        for edge in mesh.edges:
            loop = edge.link_loops[0]
            length = (loop.link_loop_next[uv].uv - loop[uv].uv).length * node["extras"]["texture_span_m"]
            self.assertAlmostEqual(length, edge.calc_length(), delta=0.02)

    def test_the_bench_in_the_game_does_not_change(self):
        self.clean_once()
        # The value of `SOURCES.txt` in the game. Change both when the bench changes on purpose.
        expected = "ce4728f4f0aa850654df55d2843cb5c2cd49ff71bdc1e42b38303bddc3d0b7ef"
        self.assertEqual(hashlib.sha256(self.clean.read_bytes()).hexdigest(), expected)

    def test_the_same_input_gives_the_same_bytes(self):
        run(self.root, seed="1")
        first = self.clean.read_bytes(), self.original.read_bytes()
        run(self.root, seed="2")
        self.assertEqual((self.clean.read_bytes(), self.original.read_bytes()), first)

    def test_refuses_a_mesh_over_its_triangle_limit(self):
        self.recipe(triangles=185)
        self.assert_refused("186 triangles, over the limit of 185")

    def test_refuses_a_part_with_a_hole(self):
        edit(self.source, drop_last_triangle)
        self.assert_refused("a part has a hole")

    def test_refuses_a_texture_that_repeats(self):
        edit(self.source, move_texture_outside)
        self.assert_refused("the texture repeats")

    def test_refuses_a_file_with_two_meshes(self):
        edit(self.source, add_second_mesh)
        self.assert_refused("expected one mesh")

    def test_refuses_a_colour_too_far_from_the_palette(self):
        palette = {"laterite": "#A8532B", "wall_cream": "#EADFC8"}
        black = np.zeros((2048, 2048, 3)), np.ones((2048, 2048), bool)
        with mock.patch.object(script, "paint", return_value=black), self.assertRaisesRegex(script.Rejected, "away from"):
            script.clean(self.source, self.clean, {"length_m": 1.5, "triangles": 200}, list(palette), palette)

    def test_refuses_a_light_copy_that_loses_every_piece(self):
        self.recipe()
        recipe = self.root / "recipes/meshes/prop-bench.toml"
        recipe.write_text(recipe.read_text() + "light = 100\nlight_scraps = 9\n")
        self.assert_refused("the light copy has no piece of 9 m or more")

    def test_refuses_a_mesh_without_a_recipe(self):
        (self.root / "recipes/meshes/prop-bench.toml").unlink()
        self.assert_refused("recipes/meshes/prop-bench.toml")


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
        cls.lab = script.to_lab(np.array(cls.image.pixels).reshape(*cls.image.size[::-1], -1)[..., :3])
        palette = tomllib.loads((ROOT / "style/palette.toml").read_text())["colours"]
        cls.palette = {name: script.to_lab(script.hex_to_srgb(colour)) for name, colour in palette.items()}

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
        for side in (side for piece in script.find_parts(mesh) for side in script.find_sides(piece)):
            colour = script.side_colour(side, mesh.loops.layers.uv.active, self.lab)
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
        self.assertEqual({name: len(script.find_parts(self.mesh(name))) for name in self.parts}, expected)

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
        legs = [p for p in script.find_parts(self.mesh("handlebar")) if np.ptp([v.co.z for f in p for v in f.verts]) > 0.5]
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
        middles = [script.middle_of(piece) for piece in script.find_parts(self.mesh("frame"))]
        self.assertFalse([m for m in middles if script.within(m, [0.88, -0.03, 0.54, 0.94, 0.03, 0.60])])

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
        return np.linalg.norm(script.sample(self.coat, points) - script.sample(self.first, points), axis=1)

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
            return script.sample(read_png(original), points)
        image = next(n.image for n in things[0].data.materials[0].node_tree.nodes if n.type == "TEX_IMAGE")
        return script.sample(script.to_lab(np.array(image.pixels).reshape(*image.size[::-1], -1)[..., :3]), points)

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
            blue = np.full((script.ORIGINAL_SIZE, script.ORIGINAL_SIZE, 3), (0.2, 0.4, 0.8))
            script.save_original(root / "models/handcart-blue.png", blue)
            result = run(root)
            self.assertEqual(result.returncode, 0, result.stdout)
            found = script.to_srgb(read_png(root / "models/clean/handcart-blue.png"))
            np.testing.assert_allclose(found, blue, atol=0.01)
            small = script.to_srgb(read_png(root / "models/clean/handcart-blue-small.png"))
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
        for file in (path, script.light_copy(path)):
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


class RoundOff(unittest.TestCase):
    """The light flows over a fruit, and a box keeps its edges."""

    def test_only_the_part_without_a_sharp_edge_is_smooth(self):
        mesh = bmesh.new()
        box = bmesh.ops.create_cube(mesh, size=1)["verts"]
        bmesh.ops.create_uvsphere(mesh, u_segments=8, v_segments=5, radius=0.1)
        bmesh.ops.triangulate(mesh, faces=mesh.faces)
        for thing in (*mesh.faces, *mesh.edges):
            thing.smooth = False
        script.round_off(mesh)
        of_box = {face for vert in box for face in vert.link_faces}
        self.assertEqual([face.smooth for face in mesh.faces], [face not in of_box for face in mesh.faces])
        self.assertFalse(any(edge.smooth for vert in box for edge in vert.link_edges))
        mesh.free()


class PlainLight(unittest.TestCase):
    """The light copy of a thing that shows one plain square of the texture for each shade."""

    def boxes(self, sizes):
        """Boxes in a row. The uv of each lies in the left half of the texture, that of the last one in the right half."""
        mesh = bmesh.new()
        uv = mesh.loops.layers.uv.new()
        for index, size in enumerate(sizes):
            verts = bmesh.ops.create_cube(mesh, size=size, matrix=Matrix.Translation((2 * index, 0, 0)))["verts"]
            for loop in {loop for vert in verts for loop in vert.link_loops}:
                loop[uv].uv = (0.75 if index == len(sizes) - 1 else 0.25, 0.5)
        bmesh.ops.triangulate(mesh, faces=mesh.faces)
        return mesh, uv

    def test_the_smallest_parts_go_first_and_no_more_than_needed(self):
        mesh, _ = self.boxes((1, 0.2, 0.5))
        script.drop_smallest(mesh, 24)
        self.assertEqual({round(vert.co.x / 2) for vert in mesh.verts}, {0, 2})
        script.drop_smallest(mesh, 24)
        self.assertEqual(len(mesh.faces), 24)
        mesh.free()

    def test_a_face_between_two_colours_takes_one_of_them(self):
        mesh, uv = self.boxes((1, 1))
        lab = np.zeros((4, 4, 3))
        lab[:, 2:] = 50
        plain = script.plain_faces(mesh, uv, lab)
        data = bpy.data.meshes.new("light")
        mesh.to_mesh(data)
        mesh.free()
        for index, loop in enumerate(data.uv_layers[0].data):
            loop.uv = (index % 3 / 3, 0.5)
        script.show_one_colour(data, plain)
        for face in data.polygons:
            shown = {round(data.uv_layers[0].data[loop].uv.x, 2) for loop in face.loop_indices}
            self.assertEqual(shown, {0.25 if face.center.x < 1 else 0.75})

    def test_a_texture_with_grain_is_not_plain(self):
        mesh, uv = self.boxes((1,))
        for face in mesh.faces:
            for loop, spot in zip(face.loops, ((0, 0), (0.9, 0), (0, 0.9))):
                loop[uv].uv = spot
        self.assertIsNone(script.plain_faces(mesh, uv, np.random.default_rng(1).uniform(0, 90, (16, 16, 3))))
        mesh.free()


class Colours(unittest.TestCase):
    def test_lab_matches_the_published_value_of_srgb_red(self):
        np.testing.assert_allclose(script.to_lab(np.array([1.0, 0, 0])), [53.24, 80.09, 67.20], atol=0.05)

    def test_a_colour_survives_the_way_there_and_back(self):
        colours = np.array([script.hex_to_srgb(c) for c in ("#A8532B", "#EADFC8", "#1E1B1A")])
        np.testing.assert_allclose(script.to_srgb(script.to_lab(colours)), colours, atol=1e-9)


if __name__ == "__main__":
    unittest.main(argv=["mesh-tests"])
