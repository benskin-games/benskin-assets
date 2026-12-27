"""What years of rain, sun and red earth do to each material. Everything is baked into one picture."""

from pathlib import Path

import bpy

from .solid import COLOURS

PHOTOS = Path(__file__).parents[2] / "output" / "photos"
SOOT, EARTH, RUST, OLD_RUST = (0.045, 0.040, 0.033), (0.30, 0.125, 0.055), (0.27, 0.085, 0.030), (0.105, 0.035, 0.018)


class Nodes:
    """Short words for the nodes of a material."""

    def __init__(self, tree):
        self.tree = tree
        self.place = self.add("ShaderNodeNewGeometry").outputs["Position"]

    def add(self, kind, **inputs):
        node = self.tree.nodes.new(kind)
        for name, value in inputs.items():
            self.put(node.inputs[name], value)
        return node

    def put(self, socket, value):
        if hasattr(value, "links"):
            self.tree.links.new(value, socket)
        elif isinstance(value, tuple) and len(socket.default_value) == 4:
            socket.default_value = (*value, 1)
        else:
            socket.default_value = value

    def math(self, operation, a, b=0.0, c=0.0, clamp=False):
        node = self.add("ShaderNodeMath")
        node.operation, node.use_clamp = operation, clamp
        for socket, value in zip(node.inputs, (a, b, c)):
            self.put(socket, value)
        return node.outputs[0]

    def times(self, *values):
        found = values[0]
        for value in values[1:]:
            found = self.math("MULTIPLY", found, value)
        return found

    def plus(self, a, b):
        return self.math("ADD", a, b)

    def less(self, a):
        return self.math("SUBTRACT", 1.0, a, clamp=True)

    def ramp(self, value, low, high):
        """0 below `low`, 1 above `high`, and a soft way between them."""
        node = self.add("ShaderNodeMapRange")
        node.interpolation_type = "SMOOTHSTEP"
        for name, given in (("Value", value), ("From Min", low), ("From Max", high)):
            self.put(node.inputs[name], given)
        return node.outputs[0]

    def mix(self, share, a, b, mode="MIX"):
        node = self.add("ShaderNodeMix")
        node.data_type, node.blend_type = "RGBA", mode
        for index, value in ((0, share), (6, a), (7, b)):
            self.put(node.inputs[index], value)
        return node.outputs[2]

    def scaled(self, scale, shift=(0, 0, 0), place=None):
        return self.add("ShaderNodeMapping", Vector=place or self.place, Scale=scale, Location=shift).outputs[0]

    def noise(self, scale, detail=5.0, rough=0.55, stretch=(1, 1, 1), shift=(0, 0, 0), place=None):
        where = self.scaled(stretch, shift, place)
        return self.add("ShaderNodeTexNoise", Vector=where, Scale=scale, Detail=detail, Roughness=rough).outputs[0]

    def cells(self, scale, feature="F1", place=None, random=1.0):
        node = self.add("ShaderNodeTexVoronoi", Vector=place or self.place, Scale=scale, Randomness=random)
        node.feature = feature
        return node.outputs["Distance"]

    def attribute(self, name, output="Fac"):
        node = self.add("ShaderNodeAttribute")
        node.attribute_name = name
        return node.outputs[output]

    def hidden(self, reach, inside=False):
        """1 in a corner that nothing reaches, 0 in the open. `inside` finds the sharp edges."""
        node = self.add("ShaderNodeAmbientOcclusion", Distance=reach)
        node.inside, node.samples = inside, 4
        return self.less(node.outputs["AO"])

    def photo(self, name, metres):
        """A photo as light and dark around 1."""
        node = self.add("ShaderNodeTexImage", Vector=self.scaled((1 / metres,) * 3))
        node.projection, node.projection_blend = "BOX", 0.2
        node.image = bpy.data.images.load(str(PHOTOS / name / f"{name}_1K-JPG_Color.jpg"), check_existing=True)
        pixels = node.image.pixels[:: 4 * 997]
        light = [p / 12.92 if p < 0.04045 else ((p + 0.055) / 1.055) ** 2.4 for p in pixels]
        grey = self.add("ShaderNodeRGBToBW", Color=node.outputs[0]).outputs[0]
        return self.math("DIVIDE", grey, sum(light) / len(light))

    def lit(self, colour, light):
        both = self.add("ShaderNodeCombineColor", Red=light, Green=light, Blue=light).outputs[0]
        return self.mix(1.0, colour, both, "MULTIPLY")


class Wear(Nodes):
    """The look of each material at each place."""

    def __init__(self, tree):
        super().__init__(tree)
        self.base = self.linear(self.attribute("colour", "Vector"))
        self.own = self.attribute("own")
        height = self.add("ShaderNodeSeparateXYZ", Vector=self.place).outputs
        self.z = height[2]
        normal = self.add(
            "ShaderNodeSeparateXYZ", Vector=self.add("ShaderNodeNewGeometry").outputs["True Normal"]
        ).outputs[2]
        self.upward, self.upright = self.ramp(normal, 0.35, 0.8), self.less(self.math("ABSOLUTE", normal))
        self.edge = self.hidden(0.009, True)
        self.tight, self.wide = self.hidden(0.16), self.hidden(1.1)
        self.streaks = self.ramp(self.noise(1.0, 6, 0.68, (7, 7, 0.35)), 0.46, 0.66)
        self.drips = self.ramp(self.noise(1.0, 5, 0.6, (28, 28, 0.9), (3, 1, 0)), 0.52, 0.70)

    def linear(self, colour):
        parts = self.add("ShaderNodeSeparateXYZ", Vector=colour).outputs
        bent = [self.math("POWER", part, 2.2) for part in parts]
        return self.add("ShaderNodeCombineColor", Red=bent[0], Green=bent[1], Blue=bent[2]).outputs[0]

    def earth(self, colour, high=0.75, most=0.8):
        """Red earth that rain throws against the foot of a wall."""
        torn = self.plus(self.z, self.math("MULTIPLY", self.math("SUBTRACT", self.noise(2.2, 7, 0.7), 0.5), 0.9))
        dots = self.less(self.ramp(self.cells(38), 0.10, 0.22))
        high_up = self.less(self.ramp(self.z, 0.2, high * 1.5))
        cover = self.plus(self.less(self.ramp(torn, 0.10, high)), self.times(dots, high_up, 0.6))
        # Earth on a blue wall stays brown: a plain mix of the two would be purple.
        parts = self.add("ShaderNodeSeparateColor", Color=self.base).outputs
        blue = self.ramp(self.math("SUBTRACT", parts[2], parts[0]), 0.02, 0.12)
        earth = self.mix(blue, EARTH, (0.20, 0.13, 0.055))
        sharp = self.math("POWER", self.math("MULTIPLY", cover, 1.0, clamp=True), self.plus(1.0, blue))
        return self.mix(self.times(sharp, most), colour, earth)

    def plaster(self):
        grain = self.math("MULTIPLY_ADD", self.photo("PaintedPlaster017", 1.7), 0.75, 0.25)
        fine = self.math("MULTIPLY_ADD", self.photo("Concrete031", 0.9), 0.22, 0.78)
        colour = self.lit(self.base, self.times(grain, fine))
        faded = self.ramp(self.noise(0.55, 5, 0.6, shift=(4, 2, 9)), 0.42, 0.68)
        colour = self.mix(self.times(faded, 0.30), colour, (0.62, 0.52, 0.40), "MULTIPLY")
        flakes = self.noise(1.5, 9, 0.66, shift=(7, 7, 3))
        low = self.less(self.ramp(self.z, 0.3, 2.6))
        torn = self.plus(flakes, self.times(low, 0.075))
        rim, bare = self.ramp(torn, 0.655, 0.668), self.ramp(torn, 0.672, 0.678)
        colour = self.mix(self.times(rim, 0.45), colour, (0.20, 0.15, 0.10))
        under = self.lit(self.mix(self.noise(9, 5), (0.40, 0.35, 0.28), (0.27, 0.24, 0.20)), fine)
        colour = self.mix(self.times(bare, 0.92), colour, under)
        shelter = self.ramp(self.wide, 0.12, 0.65)
        rain = self.times(
            self.plus(self.times(self.streaks, 0.55), self.times(self.drips, 0.35)), self.plus(0.25, shelter)
        )
        colour = self.mix(self.times(rain, self.upright, 0.62), colour, SOOT)
        web = self.add("ShaderNodeVectorMath", **{"Vector": self.place}).inputs
        bent = self.add("ShaderNodeTexNoise", Vector=self.place, Scale=1.6, Detail=7.0).outputs["Color"]
        self.put(web[1], bent)
        lines = self.less(self.ramp(self.cells(0.55, "DISTANCE_TO_EDGE", web[0].node.outputs[0]), 0.0, 0.006))
        cracks = self.times(lines, self.ramp(self.noise(0.45, 2, shift=(9, 9, 9)), 0.50, 0.58))
        colour = self.mix(self.times(cracks, 0.7), colour, SOOT)
        hands = self.times(
            self.ramp(self.noise(3.5, 6, 0.7, shift=(1, 5, 5)), 0.50, 0.72), self.less(self.ramp(self.z, 1.2, 1.9))
        )
        colour = self.mix(self.times(hands, 0.28), colour, (0.12, 0.075, 0.045))
        return self.earth(colour)

    def concrete(self):
        light = self.math("MULTIPLY_ADD", self.photo("Concrete031", 1.3), 0.85, 0.15)
        colour = self.lit(self.base, light)
        spots = self.ramp(self.noise(1.3, 8, 0.7, shift=(2, 8, 1)), 0.48, 0.70)
        colour = self.mix(self.times(spots, 0.50), colour, (0.10, 0.085, 0.065))
        colour = self.mix(self.times(self.edge, 0.55), colour, (0.42, 0.37, 0.30))
        dust = self.times(
            self.upward,
            self.ramp(self.noise(0.7, 7, 0.65, shift=(6, 1, 2)), 0.36, 0.62),
            self.less(self.ramp(self.z, 0.3, 0.8)),
        )
        colour = self.mix(self.times(dust, 0.32), colour, EARTH)
        colour = self.mix(self.times(self.streaks, self.upright, 0.45), colour, SOOT)
        return self.earth(colour, 0.35, 0.7)

    def blocks(self):
        """Concrete blocks with their joints, for the sides of a wall where the blocks are not shapes of their own."""
        x, y, z = self.add("ShaderNodeSeparateXYZ", Vector=self.place).outputs
        flat = self.add("ShaderNodeCombineXYZ", X=self.plus(x, y), Y=z).outputs[0]
        rows = self.add("ShaderNodeTexBrick", Vector=flat, Scale=1.0, Color1=(1.1,) * 3, Color2=(0.8,) * 3)
        for name, value in (("Mortar", (0.45,) * 3), ("Mortar Size", 0.009), ("Mortar Smooth", 0.4)):
            self.put(rows.inputs[name], value)
        self.put(rows.inputs["Brick Width"], 0.40)
        self.put(rows.inputs["Row Height"], 0.20)
        return self.mix(self.upright, self.concrete(), self.mix(1.0, self.concrete(), rows.outputs[0], "MULTIPLY"))

    def sheet(self):
        """Zinc: grey crystals, white bloom, rust from the edges, the nails and the overlaps."""
        crystals = self.math("MULTIPLY_ADD", self.cells(85), 0.55, 0.74)
        cloud = self.math("MULTIPLY_ADD", self.noise(1.0, 6, 0.6, (3.5, 0.5, 0.5)), 0.7, 0.66)
        colour = self.lit(self.base, self.times(crystals, cloud))
        colour = self.mix(
            self.times(self.ramp(self.noise(2.2, 7, 0.7, (1.6, 0.6, 0.6), (5, 5, 1)), 0.52, 0.72), 0.45),
            colour,
            (0.55, 0.56, 0.54),
        )
        age = self.math("POWER", self.own, 2.2)
        spread = self.noise(1.0, 9, 0.72, (4.5, 0.9, 0.9), (1, 5, 2))
        runs = self.noise(1.0, 6, 0.7, (17, 0.7, 0.7), (4, 0, 2))
        amount = self.plus(
            self.plus(self.times(spread, 0.7), self.times(runs, 0.3)),
            self.plus(self.times(age, 0.26), self.times(self.edge, 0.14)),
        )
        thin, thick = self.ramp(amount, 0.55, 0.70), self.ramp(amount, 0.66, 0.80)
        rust = self.mix(self.noise(14, 6, 0.7), RUST, OLD_RUST)
        colour = self.mix(self.times(thin, 0.62), colour, (0.42, 0.20, 0.10))
        colour = self.mix(self.times(thick, 0.93), colour, rust)
        return self.mix(self.times(self.tight, 0.4), colour, SOOT)

    def wood(self):
        along = self.attribute("along", "Vector")
        far = self.add("ShaderNodeVectorMath")
        far.operation = "DOT_PRODUCT"
        self.put(far.inputs[0], self.place)
        self.put(far.inputs[1], along)
        back = self.add("ShaderNodeVectorMath")
        back.operation = "SCALE"
        self.put(back.inputs[0], along)
        self.put(back.inputs[3], self.times(far.outputs[1], 0.955))
        flat = self.add("ShaderNodeVectorMath")
        flat.operation = "SUBTRACT"
        self.put(flat.inputs[0], self.place)
        self.put(flat.inputs[1], back.outputs[0])
        place = flat.outputs[0]
        lines = self.noise(75, 5, 0.65, place=place)
        broad = self.noise(16, 4, 0.6, place=place)
        light = self.math("MULTIPLY_ADD", lines, 0.75, 0.32)
        self.grain = self.times(light, self.math("MULTIPLY_ADD", broad, 0.8, 0.6))
        colour = self.lit(self.base, self.math("MULTIPLY_ADD", self.grain, 1.25, 0.12))
        grey = self.ramp(self.noise(3, 6, 0.65, shift=(3, 3, 3)), 0.42, 0.68)
        colour = self.mix(self.times(grey, 0.45), colour, self.lit((0.30, 0.26, 0.21), self.grain))
        self.lines = lines
        return self.mix(self.times(self.tight, 0.6), colour, SOOT)

    def painted(self):
        """Paint on wood: it goes along the grain, at the edges and at the foot."""
        self.wood()
        chalk = self.math("MULTIPLY_ADD", self.noise(5, 7, 0.65), 0.55, 0.72)
        colour = self.lit(self.base, self.times(chalk, self.math("MULTIPLY_ADD", self.lines, 0.30, 0.85)))
        torn = self.plus(
            self.plus(self.times(self.lines, 0.45), self.times(self.noise(3.2, 8, 0.7, shift=(8, 1, 6)), 0.62)),
            self.times(self.edge, 0.26),
        )
        foot = self.less(self.ramp(self.z, 0.15, 0.9))
        gone = self.ramp(self.plus(torn, self.times(foot, 0.08)), 0.63, 0.67)
        colour = self.mix(
            self.times(gone, 0.9),
            colour,
            self.lit(self.mix(self.own, (0.30, 0.20, 0.13), (0.36, 0.31, 0.25)), self.grain),
        )
        colour = self.mix(self.times(self.tight, 0.55), colour, SOOT)
        return self.earth(colour, 0.35, 0.5)

    def iron(self):
        light = self.math("MULTIPLY_ADD", self.noise(24, 5), 0.6, 0.7)
        colour = self.lit(self.base, light)
        amount = self.plus(self.noise(6, 8, 0.72, shift=(3, 7, 1)), self.times(self.tight, 0.20))
        colour = self.mix(
            self.times(self.ramp(amount, 0.50, 0.66), 0.85), colour, self.mix(self.noise(30, 4), RUST, OLD_RUST)
        )
        return colour

    def steel(self):
        """Paint on steel: rust begins in the joints and at the edges, and the rain draws it down."""
        colour = self.lit(self.base, self.math("MULTIPLY_ADD", self.noise(1.4, 6, 0.6), 0.45, 0.76))
        flakes = self.plus(self.noise(4.5, 8, 0.70, shift=(5, 3, 8)), self.times(self.tight, 0.16))
        flakes = self.plus(flakes, self.times(self.edge, 0.12))
        rust = self.mix(self.noise(28, 4), RUST, OLD_RUST)
        colour = self.mix(self.times(self.ramp(flakes, 0.585, 0.660), 0.45), colour, (0.24, 0.13, 0.07))
        colour = self.mix(self.times(self.ramp(flakes, 0.665, 0.685), 0.92), colour, rust)
        runs = self.times(self.drips, self.upright, self.ramp(self.noise(0.5, 4, shift=(2, 6, 4)), 0.44, 0.62))
        colour = self.mix(self.times(runs, 0.42), colour, (0.20, 0.085, 0.040))
        colour = self.mix(self.times(self.streaks, self.upright, 0.30), colour, SOOT)
        return self.earth(colour, 0.35, 0.5)

    def brick(self):
        """Rows of fired bricks in mortar, for walls that are too large to build brick by brick."""
        x, y, z = self.add("ShaderNodeSeparateXYZ", Vector=self.place).outputs
        normal = self.add("ShaderNodeNewGeometry").outputs["True Normal"]
        across = self.add("ShaderNodeSeparateXYZ", Vector=normal).outputs[0]
        side = self.math("GREATER_THAN", self.math("ABSOLUTE", across), 0.7071)
        along = self.plus(self.times(y, side), self.times(x, self.less(side)))
        node = self.add(
            "ShaderNodeTexBrick",
            Vector=self.add("ShaderNodeCombineXYZ", X=along, Y=z, Z=0.0).outputs[0],
            Color1=self.lit(self.base, 0.62),
            Color2=self.lit(self.base, 1.25),
            Mortar=(0.34, 0.28, 0.21),
        )
        for name, value in (("Scale", 1.0), ("Mortar Size", 0.009), ("Mortar Smooth", 0.3)):
            node.inputs[name].default_value = value
        node.inputs["Brick Width"].default_value, node.inputs["Row Height"].default_value = 0.30, 0.10
        grain = self.math("MULTIPLY_ADD", self.photo("Concrete031", 0.6), 0.5, 0.5)
        colour = self.lit(node.outputs["Color"], grain)
        rain = self.plus(self.times(self.streaks, 0.6), self.times(self.wide, 0.5))
        colour = self.mix(self.times(rain, self.upright, 0.55), colour, SOOT)
        return self.earth(colour, 0.6, 0.7)

    def cloth(self):
        """Printed cotton: rings and dots, in the colour of the cloth, white and ochre."""
        x, y, z = self.add("ShaderNodeSeparateXYZ", Vector=self.place).outputs
        place = self.add("ShaderNodeCombineXYZ", X=self.plus(x, y), Y=0.0, Z=z).outputs[0]
        far = self.cells(7.5, place=place, random=0.0)
        waves = self.math("SINE", self.times(far, 46.0))
        plain = self.ramp(self.add("ShaderNodeSeparateColor", Color=self.base).outputs[0], 0.35, 0.45)
        pattern = self.times(self.ramp(waves, 0.25, 0.45), self.less(plain))
        ochre = tuple(c**2.2 * 0.8 for c in COLOURS["ripe_plantain"])
        second = self.mix(self.ramp(far, 0.30, 0.34), (0.66, 0.60, 0.50), ochre)
        colour = self.mix(self.times(pattern, 0.85), self.base, second)
        stripes = self.times(self.ramp(self.math("SINE", self.times(z, 42.0)), 0.80, 0.90), plain)
        colour = self.mix(self.times(stripes, 0.6), colour, (0.35, 0.10, 0.07))
        weave = self.math("MULTIPLY_ADD", self.noise(260, 2), 0.35, 0.82)
        return self.mix(self.times(self.tight, 0.6), self.lit(colour, weave), SOOT)

    def canvas(self):
        """Cloth of one colour that the sun has bleached and the dust has marked."""
        bleached = self.ramp(self.noise(1.6, 5, 0.6), 0.40, 0.66)
        colour = self.mix(self.times(bleached, 0.30), self.base, (0.62, 0.55, 0.46))
        colour = self.lit(colour, self.math("MULTIPLY_ADD", self.noise(240, 2), 0.30, 0.85))
        dust = self.times(self.ramp(self.noise(4.5, 7, 0.7, shift=(2, 6, 3)), 0.50, 0.74), 0.40)
        return self.mix(dust, colour, (0.34, 0.22, 0.13))

    def glass(self):
        sky = self.ramp(self.noise(1.2, 3, stretch=(1, 1, 2)), 0.40, 0.62)
        colour = self.mix(self.times(sky, 0.55), self.base, (0.36, 0.46, 0.52))
        dust = self.times(self.ramp(self.noise(9, 6, 0.7), 0.46, 0.75), 0.45)
        return self.mix(dust, colour, (0.42, 0.33, 0.24))

    def plain(self):
        colour = self.lit(self.base, self.math("MULTIPLY_ADD", self.noise(18, 6, 0.65), 0.5, 0.75))
        return self.mix(self.times(self.edge, 0.25), colour, (0.55, 0.50, 0.44))

    def coat(self):
        """Colour laid thinly on a board or a stone. Its many edges are not worn, but the sun has bleached it."""
        colour = self.lit(self.base, self.math("MULTIPLY_ADD", self.noise(2.6, 7, 0.65, shift=(4, 2, 9)), 0.50, 0.76))
        chips = self.noise(7, 8, 0.74, shift=(1, 7, 3))
        colour = self.mix(self.times(self.ramp(chips, 0.63, 0.66), 0.6), colour, (0.40, 0.35, 0.29))
        return self.earth(colour, 0.28, 0.6)

    def fired(self):
        return self.earth(
            self.lit(self.base, self.math("MULTIPLY_ADD", self.photo("Concrete031", 0.5), 0.7, 0.3)), 0.2, 0.5
        )

    def of(self, kind):
        """The colour of one of `MATERIALS`, darker in the corners."""
        if kind == "paint":
            colour = self.painted()
        else:
            colour = getattr(self, "fired" if kind == "earth" else kind)()
        if kind == "coat":
            return self.lit(colour, self.math("MULTIPLY_ADD", self.wide, -0.34, 1.0))
        shade = self.times(
            self.math("MULTIPLY_ADD", self.tight, -0.42, 1.0), self.math("MULTIPLY_ADD", self.wide, -0.34, 1.0)
        )
        return self.lit(colour, shade)


def material(kind, image):
    """What the bake reads for one of `MATERIALS`. It writes into `image`."""
    made = bpy.data.materials.new(kind)
    made.use_nodes = True
    tree = made.node_tree
    tree.nodes.clear()
    light = tree.nodes.new("ShaderNodeEmission")
    out = tree.nodes.new("ShaderNodeOutputMaterial")
    tree.links.new(Wear(tree).of(kind), light.inputs["Color"])
    tree.links.new(light.outputs[0], out.inputs["Surface"])
    target = tree.nodes.new("ShaderNodeTexImage")
    target.image = image
    tree.nodes.active = target
    return made
