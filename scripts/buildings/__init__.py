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
    "building-bank": ("bank", "build"),
    "building-glass-office": ("glass_office", "build"),
    "building-water-tower": ("water_tower", "build"),
    "building-station-gate": ("station_gate", "build"),
    "building-market-hall": ("market_hall", "build"),
    "building-merchant-house": ("merchant", "build"),
    "building-merchant-house-2": ("merchant", "second"),
    "building-chief-hall": ("chief_hall", "build"),
    "building-stilt-house": ("stilt_house", "build"),
    "building-stilt-house-2": ("stilt_house", "second"),
    "building-monument": ("monument", "build"),
    "building-hill-mast": ("hill_mast", "build"),
    "building-power-station": ("power_station", "build"),
    "building-fuel-tanks": ("fuel_tanks", "build"),
    "building-transformer-yard": ("transformer_yard", "build"),
    "building-warehouse": ("warehouse", "build"),
    "building-warehouse-2": ("warehouse_gable", "build"),
    "building-factory": ("factory", "build"),
    "building-bottling-works": ("bottling_works", "build"),
}


def build(name, solid):
    """Puts the shapes of a building into `solid`."""
    file, function = BUILDINGS[name]
    getattr(importlib.import_module(f"{__name__}.{file}"), function)(solid)
