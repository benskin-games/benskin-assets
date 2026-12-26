"""Shapes and surfaces for the detailed buildings of strong computers."""

import importlib

# For each model, the file of this folder that builds it, and the function in it.
BUILDINGS = {
    "building-veranda": ("veranda", "build"),
    "building-shop": ("shop", "build"),
    "building-shop-planks": ("plank_shop", "build"),
    "building-callbox": ("callbox", "build"),
    "building-eatery": ("eatery", "build"),
    "building-shop-container": ("container", "build"),
    "building-shop-row": ("shop_row", "build"),
    "building-two-storey": ("two_storey", "build"),
    "building-tin-house": ("tin_house", "build"),
    "building-plank-house": ("plank_house", "build"),
    "building-plank-house-2": ("plank_house", "second"),
    "building-earth-brick-house": ("earth_house", "build"),
    "building-earth-brick-house-2": ("earth_house", "second"),
}


def build(name, solid):
    """Puts the shapes of a building into `solid`."""
    file, function = BUILDINGS[name]
    getattr(importlib.import_module(f"{__name__}.{file}"), function)(solid)
