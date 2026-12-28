"""Finishes a building: rounds its light, paints its picture and writes the file."""

from pathlib import Path

import bmesh
import bpy
import numpy as np

from .afar import lesser_copy
from .apart import apart
from .layout import groups, lay_out
from .light import light_copy
from .solid import MATERIALS
from .wear import material

MODELS = Path(__file__).parents[2] / "models"
# The most triangles of a light copy. The whole model shows up to 45 metres away.
MOST_WHEN_LIGHT = 20_000
# The same for a thing of the street, such as a chair.
MOST_WHEN_SMALL = 900
# The same for a painted sign, whose letters would tear, and for a branch with its leaves.
MOST_WHEN_PAINTED = 2_000
# The same for what stands together beside a house.
MOST_BESIDE = 4_000
# The same in the port. The game shows many stacks and low things at once, and the ship carries letters that would tear.
IN_THE_PORT = {
    "building-container-stack": 12_000,
    "building-quay-wall": 8_000,
    "building-open-container": 5_000,
    "building-log-pile": 5_000,
    "building-port-goods": 5_000,
    "building-cargo-ship": 30_000,
}


def ways_of(mesh):
    """The long way of each part, for the grain of wood and the run of rain."""
    points = np.array([v.co for v in mesh.vertices])
    part = groups(len(points), [(e.vertices[0], e.vertices[1]) for e in mesh.edges])
    found = np.zeros((len(points), 3))
    by_part = np.argsort(part, kind="stable")
    for verts in np.split(by_part, np.nonzero(np.diff(part[by_part]))[0] + 1):
        spread = points[verts] - points[verts].mean(0)
        found[verts] = np.linalg.eigh(spread.T @ spread)[1][:, -1]
    return found


def to_thing(solid, name):
    mesh = bpy.data.meshes.new(name)
    bmesh.ops.triangulate(solid.mesh, faces=solid.mesh.faces[:])
    flat = [face for face in solid.mesh.faces if face.calc_area() < 1e-9]
    bmesh.ops.delete(solid.mesh, geom=flat, context="FACES_ONLY")
    solid.mesh.to_mesh(mesh)
    thing = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(thing)
    mesh.polygons.foreach_set("use_smooth", np.ones(len(mesh.polygons), bool))
    mesh.set_sharp_from_angle(angle=0.75)
    points = np.array([v.co for v in mesh.vertices])
    print("BUILT", name, len(mesh.polygons), "triangles, from", points.min(0).round(2), "to", points.max(0).round(2))
    return thing


def shown(name, image=None):
    """The material of the file: the picture, or the plain colours of the faces."""
    made = bpy.data.materials.new(name)
    made.use_nodes = True
    nodes, links = made.node_tree.nodes, made.node_tree.links
    main = nodes["Principled BSDF"]
    main.inputs["Roughness"].default_value = 0.9
    if image:
        source = nodes.new("ShaderNodeTexImage")
        source.image = image
    else:
        source = nodes.new("ShaderNodeAttribute")
        source.attribute_name = "colour"
    links.new(source.outputs["Color"], main.inputs["Base Color"])
    return made


def bake(thing, name, folder, pixels):
    mesh = thing.data
    along = mesh.attributes.new("along", "FLOAT_VECTOR", "POINT")
    along.data.foreach_set("vector", ways_of(mesh).astype(np.float32).ravel())
    lay_out(thing, pixels)
    image = bpy.data.images.new(name, pixels, pixels, alpha=False)
    kinds = np.empty(len(mesh.polygons), np.int32)
    mesh.attributes["material"].data.foreach_get("value", kinds)
    used = sorted(set(kinds.tolist()))
    for kind in used:
        mesh.materials.append(material(MATERIALS[kind], image))
    mesh.polygons.foreach_set("material_index", np.searchsorted(used, kinds).astype(np.int32))
    scene = bpy.context.scene
    scene.render.engine, scene.cycles.device, scene.cycles.samples = "CYCLES", "CPU", 6
    scene.cycles.use_denoising = False
    scene.render.bake.margin, scene.render.bake.margin_type = 2, "EXTEND"
    bpy.ops.object.bake(type="EMIT", uv_layer="picture")
    image.filepath_raw, image.file_format = str(folder / f"{name}-fine.png"), "PNG"
    image.save()
    image.pack()
    mesh.materials.clear()
    mesh.polygons.foreach_set("material_index", np.zeros(len(kinds), np.int32))
    mesh.materials.append(shown(name, image))


def finish(solid, name, folder, pixels, plain):
    for thing in list(bpy.context.scene.objects):
        bpy.data.objects.remove(thing)
    thing = to_thing(solid, name)
    if plain:
        thing.data.materials.append(shown(name))
        bpy.ops.wm.save_as_mainfile(filepath=str(folder / f"{name}.blend"))
        return
    bake(thing, name, folder, pixels)
    for attribute in ("colour", "material", "own", "along"):
        thing.data.attributes.remove(thing.data.attributes[attribute])
    write(thing, folder / f"{name}-fine.glb")
    apart(folder / f"{name}-fine.glb")
    lighten(thing, name, folder)


def lighten(thing, name, folder):
    """Writes the light copy. The game takes the picture from the whole model."""
    painted = {"prop-sign-": MOST_WHEN_PAINTED, "prop-billboard": MOST_WHEN_PAINTED, "prop-branch": MOST_WHEN_PAINTED}
    limits = {
        "beside-": MOST_BESIDE,
        **painted,
        "prop-": MOST_WHEN_SMALL,
        **IN_THE_PORT,
    }
    most = next((most for start, most in limits.items() if name.startswith(start)), MOST_WHEN_LIGHT)
    write(light_copy(thing, most), folder / f"{name}-fine-light.glb", export_image_format="NONE")


def finished(name):
    """Reads a finished building from its file in `models/`."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(MODELS / f"{name}-fine.glb"))
    (thing,) = [thing for thing in bpy.data.objects if thing.type == "MESH"]
    thing.name = name
    return thing


def lighten_again(name, folder):
    """Makes the light copy of a finished building again."""
    lighten(finished(name), name, folder)


def from_afar(name, folder, kind):
    """Makes one of the copies of a finished building that show from farther away."""
    thing = finished(name)
    picture = bpy.data.images.load(str(MODELS / f"{name}-fine.jpg"))
    write(lesser_copy(thing, picture, shown, kind), folder / f"{name}-fine-{kind.ending}.glb")


def write(thing, path, **options):
    bpy.ops.object.select_all(action="DESELECT")
    thing.select_set(True)
    options = {"export_image_format": "JPEG", "export_jpeg_quality": 92, **options}
    bpy.ops.export_scene.gltf(filepath=str(path), use_selection=True, export_apply=True, **options)
