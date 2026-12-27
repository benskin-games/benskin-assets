"""The colours of each vehicle and of each of its coats."""

import bpy
import numpy as np


class Look:
    """Paint, what lies on it, and how old it is.

    `bands` are (lowest, highest, colour) along z, with the group they lie on when there are several. `patches` are ((from, to) along x, (from, to) along z,
    side, colour): a door or a wing of another car. `words` are (text, group, side, middle, height, colour).
    `inks` give other colours to the small things that name them.
    """

    def __init__(self, paint, bands=(), rust=0.25, dust=0.6, fade=0.5, patches=(), words=(), **inks):
        self.paint, self.bands, self.rust, self.dust, self.fade = paint, bands, rust, dust, fade
        self.patches, self.words, self.inks = patches, words, inks


def wing(colour):
    """The left front wing of another car."""
    return [((-2.0, -0.725), (0.2, 1.2), -1, colour)]


CHARCOAL = "#3A3A3E"
LOOKS = {
    "prop-car": {
        None: Look("#8E9698"),
        "blue": Look("cloth_blue", rust=0.1),
        "cream": Look("wall_cream", rust=0.9),
        "green": Look("foliage", rust=0.8),
        "red": Look("bike_red", rust=0.15),
    },
    "prop-taxi": {
        None: Look("ripe_plantain", rust=0.12, taxi_sign="ripe_plantain"),
        "worn": Look("#D2A236", rust=0.8, dust=1.0, fade=1.0, patches=[((0.245, 1.20), (0.30, 0.86), -1, "#8E9698")], words=[("Tout passe", "body", "top", (1.36, 0, 1.2), 0.10, "wall_cream")], taxi_sign="ripe_plantain"),
        "blue": Look("cloth_blue", taxi_sign="ripe_plantain"),
        "green": Look("foliage", taxi_sign="ripe_plantain"),
        "red": Look("bike_red", taxi_sign="ripe_plantain"),
    },
    "prop-police-car": {None: Look("wall_cream", bands=[(0.56, 0.78, "cloth_blue")], rust=0.1, words=[("POLICE", "body", side, (-0.28, 0, 0.67), 0.11, "wall_cream") for side in ("left", "right")])},
    "prop-hatchback": {
        None: Look("bike_red", rust=0.3, patches=wing(CHARCOAL)),
        "blue": Look("cloth_blue", patches=wing("wall_cream")),
        "cream": Look("wall_cream", rust=0.3, patches=wing("foliage")),
        "green": Look("foliage", patches=wing(CHARCOAL)),
    },
    "prop-station-wagon": {
        None: Look("wall_cream", rust=0.4, patches=[((-0.92, 0.21), (0.36, 0.90), -1, "foliage")]),
        "blue": Look("cloth_blue"),
        "green": Look("foliage"),
        "yellow": Look("ripe_plantain", rust=0.3, words=[("Bienvenue", "body", "rear", (2.3, 0, 0.80), 0.10, "bike_red")]),
    },
    "prop-suv": {None: Look("#2E3036", rust=0, dust=0.5), "cream": Look("wall_cream", rust=0), "green": Look("foliage", rust=0), "grey": Look("#8FA0A8", rust=0)},
}


def striped(paint, stripe, words=(), rust=0.25, dust=0.7, low=0.72, **more):
    """A minibus with a band along its side, and words on the band."""
    return Look(paint, bands=[(low, 0.92, stripe)], rust=rust, dust=dust, words=words, **more)


def on_both_sides(words, x, z, high, colour, group="body"):
    return [(words, group, side, (x, 0, z), high, colour) for side in ("left", "right")]


def slogan(side, back, colour="wall_cream", at=0.82):
    """Words on both sides of a minibus, and others on its back."""
    found = on_both_sides(side, 0.10, at, 0.11, colour) if side else []
    return [*found, *([(back, "body", "rear", (2.2, 0, at), 0.11, colour)] if back else [])]


BOARDS = {"cream": "#CFC3A8", "grey": "#8F8470"}
LOOKS |= {
    "prop-pickup": {
        None: Look("cloth_blue", bands=[(0.965, 1.0, "wall_cream")], rust=0.5, dust=1.0),
        "cream": Look("wall_cream", bands=[(0.965, 1.0, "bike_red")], rust=0.6, dust=1.0),
        "green": Look("foliage", bands=[(0.965, 1.0, "ripe_plantain")], rust=0.5, dust=1.0),
        "red": Look("bike_red", bands=[(0.965, 1.0, "wall_cream")], rust=0.5, dust=1.0),
    },
    "prop-minibus": {
        None: striped("wall_cream", "foliage"),
        "ambulance": striped("wall_cream", "bike_red", slogan("AMBULANCE", "AMBULANCE"), rust=0),
        "blue": striped("wall_cream", "cloth_blue", slogan("LA VIE CONTINUE", "")),
        "worn": striped("wall_cream", CHARCOAL, slogan("", "ESSAYONS VOIR"), rust=0.9, dust=1.0, patches=[((-0.85, 0.47), (0.40, 1.72), -1, "#A9BBC4")]),
        "yellow": striped("ripe_plantain", "bike_red", slogan("Pour tout le monde", "Suis moi")),
    },
    "prop-bus": {
        None: Look("wall_cream", bands=[(1.18, 1.46, "cloth_blue"), (1.51, 1.58, "bike_red")]),
        "green": Look("wall_cream", bands=[(1.18, 1.46, "foliage"), (1.51, 1.58, "ripe_plantain")]),
        "red": Look("wall_cream", bands=[(1.18, 1.46, "bike_red"), (1.51, 1.58, "ripe_plantain")]),
        "worn": Look("#D8CDB6", bands=[(1.18, 1.46, "#5A7FA8"), (1.51, 1.58, "#A85B50")], rust=0.8, dust=1.0, fade=1.0),
    },
    "prop-truck": {
        None: Look("#8F9284", rust=0.6, dust=1.0, board=BOARDS["grey"], cloth="#7E8578"),
        "blue": Look("cloth_blue", rust=0.7, dust=1.0, board=BOARDS["cream"], cloth="foliage"),
        "red": Look("bike_red", rust=0.3, dust=1.0, board="ripe_plantain", cloth="cloth_blue"),
        "yellow": Look("ripe_plantain", rust=0.7, dust=1.0, board="foliage", cloth="wall_cream"),
    },
    "prop-dump-truck": {
        None: Look("#E09A2B", rust=0.7, dust=1.0, skip="#8D9296"),
        "blue": Look("cloth_blue", rust=0.7, dust=1.0, skip="#8D9296"),
        "green": Look("foliage", rust=0.6, dust=1.0, skip="#8D9296"),
        "red": Look("bike_red", rust=0.5, dust=1.0, skip="#8D9296"),
        "sand": Look("wall_cream", rust=0.8, dust=1.0, skip="cloth_blue", soil="#CDAE7A"),
    },
    "prop-tanker": {
        None: Look("wall_cream", bands=[(1.74, 2.02, "bike_red", "load")], rust=0.2, dust=0.8),
        "blue": Look("wall_cream", bands=[(1.74, 2.02, "cloth_blue", "load")], rust=0.2, dust=0.8, words=on_both_sides("EAU POTABLE", 1.0, 1.88, 0.17, "wall_cream", "load")),
        "green": Look("wall_cream", bands=[(1.74, 2.02, "foliage", "load")], rust=0.2, dust=0.8),
    },
}


def behind(words, high, colour):
    """Words on the door of a tricycle. On its sides, the ribs would hide half of the letters."""
    return [(words, "load", "rear", (1.62, 0, 0.87), high, colour)]


LOOKS["prop-tricycle"] = {
    None: Look("bike_red", rust=0.4, dust=0.9),
    "blue": Look("cloth_blue", rust=0.5, dust=0.9, words=behind("LE SEUL", 0.14, "wall_cream")),
    "green": Look("foliage", rust=0.4, dust=0.9),
    "yellow": Look("ripe_plantain", rust=0.4, dust=0.9),
}
# River sand is pale, and what lies under it gets dusty.
LOOKS["prop-tricycle-sand"] = {
    None: Look("cloth_blue", rust=0.7, dust=1.0, soil="#CDAE7A"),
    "red": Look("bike_red", rust=0.7, dust=1.0, soil="#C39A66"),
}
SACKS = {"sack_a": "#E9E2D0", "sack_b": "#D8CDB6", "sack_c": "#C2A878", "sack_d": "#E9E2D0", "sack_e": "#DCCFB0", "sack_f": "#4C8F4A"}
LOOKS["prop-tricycle-goods"] = {
    None: Look("cloth_blue", rust=0.5, dust=0.9, words=behind("DIEU MERCI", 0.13, "wall_cream"), **SACKS),
    "green": Look("foliage", rust=0.5, dust=0.9, words=behind("ON VA FAIRE COMMENT", 0.075, "ripe_plantain"), **SACKS),
}
STRIPES = [(0.560, 0.585, "charcoal", "body"), (0.605, 0.630, "charcoal", "body")]
LOOKS["prop-keke"] = {
    None: Look("ripe_plantain", bands=STRIPES, rust=0.1, dust=0.6, cloth="#26252A"),
    "worn": Look("#D2A236", bands=STRIPES, rust=0.8, dust=1.0, fade=1.0, cloth="#3A3A3E", words=[("La patience", "roof", "rear", (1.25, 0, 1.06), 0.085, "wall_cream")]),
}
# Each thing on the cart has a cloth of its own, under the name of its group.
LOOKS["handcart"] = {
    None: Look(
        "#6E7276",
        dust=0.5,
        words=[("RIZ 50 KG", "sack_one", "front", (-0.9, -0.212, 0.72), 0.036, "cloth_blue"), ("CACAO", "sack_two", "left", (-0.345, -0.38, 0.70), 0.050, "wall_cream"), ("SUCRE", "sack_top", "top", (0.25, 0, 1.34), 0.040, "wall_cream")],
        bale_low="#C2A878",
        bale_top="#DCCFB0",
        sack_low="#2F6B45",
        sack_mid="ripe_plantain",
        sack_top="#3F8A57",
        sack_one="#E9E2D0",
        sack_two="#4C8F4A",
    )
}


def save(path, pixels):
    """Writes a PNG. The first row of `pixels` is the lowest one."""
    high, wide = pixels.shape[:2]
    made = bpy.data.images.new(path.stem, wide, high, alpha=False)
    full = np.ones((high, wide, 4), np.float32)
    full[..., :3] = pixels
    made.pixels.foreach_set(full.ravel())
    made.filepath_raw, made.file_format = str(path), "PNG"
    made.save()
    bpy.data.images.remove(made)
