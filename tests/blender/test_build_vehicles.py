"""Tests of scripts/build_vehicles.py. They run inside Blender."""

import json
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).parent))
from mesh_helpers import ROOT

sys.path.insert(0, str(ROOT / "scripts"))
from vehicles.fleet import FLEET
from vehicles.looks import LOOKS
from vehicles.model import HEADLAMP, NEAR, TAIL_LAMP, Vehicle, apart, fewer

WHEELS = {f"wheel_{end}_{side}" for end in ("front", "rear") for side in ("left", "right")}
BUILT = "prop-tricycle"


THREE_WHEELS = {"wheel_front", "wheel_rear_left", "wheel_rear_right"}
OTHER_WHEELS = {
    **dict.fromkeys(("prop-tricycle", "prop-tricycle-sand", "prop-tricycle-goods", "prop-keke"), THREE_WHEELS),
    "handcart": {"wheel_left", "wheel_right"},
}


def wheels_of(name):
    return OTHER_WHEELS.get(name, WHEELS)


def lamps_of(name):
    """A man pushes the handcart, and it has no lamp."""
    return set() if name == "handcart" else {HEADLAMP, TAIL_LAMP}


class Shapes(unittest.TestCase):
    """The light copy of every vehicle, before anybody paints it."""

    @classmethod
    def setUpClass(cls):
        cls.vehicles, cls.sunk = {}, {}
        for name, (maker, *_) in FLEET.items():
            bpy.ops.wm.read_factory_settings(use_empty=True)
            vehicle = Vehicle(0)
            maker(vehicle)
            parts = {}
            for corners, _, _, _, part in vehicle.triangles():
                parts.setdefault(part, []).append(corners.reshape(-1, 3))
            for face in vehicle.kit.mesh.faces:
                parts.setdefault(vehicle.kit.names[face[vehicle.kit.part]], []).append(np.array([vert.co for vert in face.verts]))
            cls.vehicles[name] = {part: np.concatenate(points) for part, points in parts.items()}, vehicle.turns
            cls.sunk[name] = cls.sunk_into_wheels(vehicle)

    @staticmethod
    def sunk_into_wheels(vehicle):
        """The parts of the body whose skin goes through that of a wheel."""
        kit, wheels, body = vehicle.kit, [], []
        for face in kit.mesh.faces:
            points = [vert.co.copy() for vert in face.verts]
            is_wheel = kit.names[face[kit.part]] in vehicle.turns
            (wheels if is_wheel else body).append((points, kit.looks[face[kit.look]][0]))
        for corners, _, kinds, _, _ in vehicle.triangles():
            body += [([Vector(spot) for spot in spots], kind) for spots, kind in zip(corners, kinds)]
        trees = []
        for faces in (wheels, body):
            points, order = [], []
            for corners, _ in faces:
                order.append(range(len(points), len(points) + len(corners)))
                points += corners
            trees.append(BVHTree.FromPolygons(points, order))
        return {body[other][1] for _, other in trees[0].overlap(trees[1])}

    def test_every_vehicle_has_its_wheels_and_its_lamps(self):
        for name, (parts, turns) in self.vehicles.items():
            self.assertEqual(parts.keys(), {"body"} | lamps_of(name) | wheels_of(name), name)
            self.assertEqual(turns.keys(), wheels_of(name), name)

    def test_a_wheel_stands_on_the_ground_and_nothing_is_below_it(self):
        for name, (parts, turns) in self.vehicles.items():
            for part, points in parts.items():
                self.assertGreater(points[:, 2].min(), -1e-4, f"{name} {part}")
                if part in turns:
                    self.assertLess(points[:, 2].min(), 0.005, f"{name} {part}")

    def test_no_wheel_goes_through_the_body(self):
        for name, sunk in self.sunk.items():
            self.assertEqual(sunk, set(), name)

    def test_the_lamps_are_at_their_ends(self):
        for name, (parts, _) in self.vehicles.items():
            if not lamps_of(name):
                continue
            self.assertLess(parts[HEADLAMP][:, 0].max(), parts["body"][:, 0].min() * 0.5, name)
            self.assertGreater(parts[TAIL_LAMP][:, 0].min(), parts["body"][:, 0].max() * 0.8, name)

    def test_the_bar_of_the_handcart_is_where_the_pusher_holds_it(self):
        points = self.vehicles["handcart"][0]["body"]
        near = points[np.hypot(points[:, 0] - 0.98, points[:, 2] - 0.95) < 0.04]
        self.assertLess(near[:, 1].min(), -0.2)
        self.assertGreater(near[:, 1].max(), 0.2)

    def test_every_coat_has_its_colours(self):
        for name, (_, _, coats) in FLEET.items():
            self.assertEqual(LOOKS[name].keys(), {None, *coats}, name)


class FewerTriangles(unittest.TestCase):
    """The plain model of a vehicle goes without the triangles that nobody misses."""

    def test_a_skin_loses_many_triangles_and_stays_where_it_was(self):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        vehicle = Vehicle(1)
        FLEET["prop-car"][0](vehicle)
        for skin in vehicle.skins:
            less = fewer(skin.mesh)
            # The skin holds triangles only since then.
            self.assertLess(len(less.faces), 0.65 * len(skin.mesh.faces))
            self.assertLessEqual(max(apart(skin.mesh, less), apart(less, skin.mesh)), NEAR)

    def test_a_colour_that_moves_counts_as_far(self):
        one = bmesh.new()
        bmesh.ops.create_grid(one, x_segments=2, y_segments=2, size=1)
        two = one.copy()
        self.assertLess(apart(one, two), 1e-6)
        one.faces.ensure_lookup_table()
        two.faces.ensure_lookup_table()
        one.faces[0].material_index = two.faces[3].material_index = 1
        self.assertGreater(apart(one, two), 0.5)


class BuiltVehicle(unittest.TestCase):
    """One vehicle, from its shapes to its files."""

    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.root = Path(folder.name)
        command = [bpy.app.binary_path, "--background", "--factory-startup", "--python-exit-code", "1", "--python"]
        command += [str(ROOT / "scripts/build_vehicles.py"), "--", "--out", str(cls.root), "--only", BUILT]
        result = subprocess.run(command, capture_output=True, text=True)
        assert result.returncode == 0, result.stdout + result.stderr
        cls.files = {suffix: cls.read(cls.root / f"{BUILT}{suffix}.glb") for suffix in ("-fine", "", "-light")}

    @staticmethod
    def read(path):
        """What the head of a GLB file says: its nodes, its accessors and its images."""
        content = path.read_bytes()
        (size,) = struct.unpack("<I", content[12:16])
        return json.loads(content[20 : 20 + size])

    @staticmethod
    def parts(file):
        """The place of each part, and its box. `y` is up here."""
        found = {}
        for node in file["nodes"]:
            if "mesh" in node:
                (shape,) = file["meshes"][node["mesh"]]["primitives"]
                box = file["accessors"][shape["attributes"]["POSITION"]]
                found[node["name"]] = np.array(node.get("translation", (0, 0, 0))), np.array(box["min"]), np.array(box["max"])
        return found

    def test_all_three_have_the_same_parts_in_the_same_places(self):
        fine, plain, light = (self.parts(file) for file in self.files.values())
        self.assertEqual(fine.keys(), {"body"} | lamps_of(BUILT) | wheels_of(BUILT))
        for other in (plain, light):
            self.assertEqual(fine.keys(), other.keys())
            for name in fine:
                np.testing.assert_allclose(fine[name][0], other[name][0], atol=1e-5)

    def test_a_wheel_turns_around_its_axle(self):
        for file in self.files.values():
            for name, (at, low, high) in self.parts(file).items():
                if name.startswith("wheel"):
                    np.testing.assert_allclose((low + high)[:2], 0, atol=0.012, err_msg=name)
                    self.assertAlmostEqual(at[1] + low[1], 0, delta=0.005)

    def test_each_file_respects_its_limit(self):
        for limit, file in zip(FLEET[BUILT][1], self.files.values()):
            shapes = [shape for mesh in file["meshes"] for shape in mesh["primitives"]]
            self.assertLessEqual(sum(file["accessors"][shape["indices"]]["count"] // 3 for shape in shapes), limit)

    def test_only_the_plain_file_holds_the_picture(self):
        self.assertEqual([len(file.get("images", [])) for file in self.files.values()], [0, 2, 0])

    def test_every_coat_has_both_its_sizes(self):
        for coat in (None, *FLEET[BUILT][2]):
            name = f"{BUILT}-{coat}" if coat else BUILT
            for path, size in [(f"{name}.png", 2048)] + ([(f"{name}-small.png", 512)] if coat else []):
                self.assertEqual(struct.unpack(">II", (self.root / path).read_bytes()[16:24]), (size, size), path)


if __name__ == "__main__":
    unittest.main(argv=["mesh-tests"])
