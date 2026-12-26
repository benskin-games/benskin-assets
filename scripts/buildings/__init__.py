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
    "building-bar": ("bar", "build"),
    "building-stall-food": ("stalls", "food"),
    "building-stall-cloth": ("stalls", "cloth"),
    "building-yard-wall": ("walls", "yard_wall"),
    "building-villa-yard": ("villa", "build"),
    "building-villa-guarded": ("villa", "guarded"),
    "building-brick-villa": ("brick_villa", "build"),
    "building-brick-villa-2": ("brick_villa", "second"),
    "building-hill-house": ("hill_house", "build"),
    "building-hill-house-2": ("hill_house", "second"),
    "building-hill-house-3": ("hill_house", "third"),
    "building-balcony-house": ("balcony_house", "build"),
    "building-balcony-house-2": ("balcony_house", "second"),
    "building-tin-house": ("tin_house", "build"),
    "building-plank-house": ("plank_house", "build"),
    "building-plank-house-2": ("plank_house", "second"),
    "building-earth-brick-house": ("earth_house", "build"),
    "building-earth-brick-house-2": ("earth_house", "second"),
    "building-room-row": ("room_row", "build"),
    "building-room-row-2": ("room_row", "second"),
    "building-unfinished": ("unfinished", "build"),
    "building-half-finished-home": ("half_finished", "build"),
    "building-half-finished-home-2": ("half_finished", "second"),
    "building-flats": ("flats", "build"),
    "prop-plastic-table": ("terrace", "table"),
    "prop-chair-red": ("terrace", "chair_red"),
    "prop-chair-blue": ("terrace", "chair_blue"),
    "prop-chair-white": ("terrace", "chair_white"),
    "prop-parasol-red": ("terrace", "parasol_red"),
    "prop-parasol-green": ("terrace", "parasol_green"),
    "prop-bottle-crates": ("terrace", "crates"),
    "prop-grill": ("grill", "grill"),
    "building-terrace": ("terrace", "terrace"),
    "building-terrace-2": ("terrace", "second_terrace"),
}


def build(name, solid):
    """Puts the shapes of a building into `solid`."""
    file, function = BUILDINGS[name]
    getattr(importlib.import_module(f"{__name__}.{file}"), function)(solid)
