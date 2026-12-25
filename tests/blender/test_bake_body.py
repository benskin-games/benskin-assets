"""Tests of scripts/bake_body.py and scripts/round_animal.py. They run inside Blender: `just mesh-tests`."""

import sys
import unittest
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "scripts"))
import bake_body
import round_animal

bake_body.SIZE = 256


def body(cells, colour):
    """A ball of 2 metres. Its top follows the first bone and the rest the second."""
    mesh = bpy.data.meshes.new("ball")
    shape = bmesh.new()
    bmesh.ops.create_icosphere(shape, subdivisions=cells, radius=1, calc_uvs=True)
    shape.to_mesh(mesh)
    shape.free()
    thing = bpy.data.objects.new("ball", mesh)
    bpy.context.collection.objects.link(thing)
    for name, above in (("Head", True), ("Spine", False)):
        group = thing.vertex_groups.new(name=name)
        group.add([vert.index for vert in mesh.vertices if (vert.co.z > 0.6) == above], 1, "REPLACE")
    material = bpy.data.materials.new("paint")
    material.use_nodes = True
    material.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*colour, 1)
    mesh.materials.append(material)
    mesh.uv_layers.active or mesh.uv_layers.new()
    return thing


class BakeBody(unittest.TestCase):
    def setUp(self):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.scene.render.engine = "CYCLES"

    def test_the_head_keeps_its_share_of_the_triangles_and_no_more(self):
        ball = body(6, (1, 0, 0))
        bake_body.lighter(ball, 1000, "person")
        head = bake_body.fine_points(ball)
        share = np.mean([all(vert in head for vert in face.vertices) for face in ball.data.polygons])
        self.assertLessEqual(len(ball.data.polygons), 1000)
        self.assertAlmostEqual(share, bake_body.FINE_SHARE["person"], delta=0.06)

    def test_no_place_of_the_picture_belongs_to_two_faces(self):
        ball = body(3, (1, 0, 0))
        # Folds the ball flat, so that one side lies on the other.
        for vert in ball.data.vertices:
            vert.co.y *= 0.01
        bake_body.lay_out(ball, "person")
        bpy.context.tool_settings.use_uv_select_sync = True
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="DESELECT")
        bpy.ops.uv.select_overlap()
        self.assertEqual(ball.data.count_selected_items()[2], 0)
        bpy.ops.object.mode_set(mode="OBJECT")

    def test_a_place_that_finds_nothing_copies_the_nearest_colour(self):
        light, detailed = body(3, (0, 0, 0)), body(4, (1, 0, 0))
        bake_body.lay_out(light, "person")
        light.data.materials[0].node_tree.nodes.new("ShaderNodeTexImage")
        # Moves a part of the light ball too far from the detailed one.
        for vert in light.data.vertices:
            if vert.co.x > 0.8:
                vert.co.x += 0.3
        colour = bake_body.take_near(light, detailed, {"type": "DIFFUSE", "pass_filter": {"COLOR"}})
        _, used = bake_body.places(light)
        self.assertGreater(used.sum(), 1000)
        self.assertGreater(colour[used][:, 0].min(), 0.9)

    def test_a_bone_above_the_ground_turns_the_body_around_itself(self):
        ball = body(2, (1, 0, 0))
        ball.vertex_groups["Head"].add([vert.index for vert in ball.data.vertices], 1, "REPLACE")
        ball.vertex_groups.remove(ball.vertex_groups["Spine"])
        bpy.ops.object.armature_add(location=(0, 0, 0.6))
        skeleton = bpy.context.object
        skeleton.data.bones[0].name = "Head"
        bake_body.wear(ball, skeleton)
        skeleton.pose.bones[0].rotation_mode = "XYZ"
        skeleton.pose.bones[0].rotation_euler.x = np.pi / 2
        bpy.context.view_layer.update()
        seen = ball.evaluated_get(bpy.context.evaluated_depsgraph_get())
        middle = np.mean([seen.matrix_world @ vert.co for vert in seen.data.vertices], axis=0)
        # The middle was 0.6 m below the bone. A quarter turn puts it 0.6 m beside the bone.
        self.assertAlmostEqual(middle[2], 0.6, places=3)
        self.assertAlmostEqual(np.hypot(*middle[:2]), 0.6, places=3)


class RoundAnimal(unittest.TestCase):
    def test_a_body_gets_round_and_keeps_its_size(self):
        mesh = bmesh.new()
        self.addCleanup(mesh.free)
        bmesh.ops.create_icosphere(mesh, subdivisions=1, radius=1, matrix=Matrix())
        places = np.array([vert.co for vert in mesh.verts])
        round_animal.split(mesh, 2)

        def corners():
            return max(edge.calc_face_angle(0) for edge in mesh.edges)

        before = corners()
        round_animal.make_round(mesh, places, np.ones(len(places)), 0.2)
        self.assertLess(corners(), before / 3)
        self.assertGreater(min(vert.co.length for vert in mesh.verts), 0.7)
        self.assertLess(max(vert.co.length for vert in mesh.verts), 1.01)


if __name__ == "__main__":
    unittest.main(argv=[__file__, "-v"])
