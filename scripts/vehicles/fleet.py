"""Every vehicle that the script builds: its shape, the most triangles of its three files, and its coats."""

from functools import partial

from vehicles import cars, handcart, keke, tricycle, trucks, vans

# Triangles of the fine model, the plain one and the light copy.
CAR = (32_000, 8_000, 900)
LARGE = (45_000, 10_500, 1_000)
# The front of a bike has many small parts.
TRICYCLE = (32_000, 5_500, 800)
# Sacks and plantains are round too.
LOADED = (48_000, 9_000, 1_200)
KEKE = (32_000, 8_000, 1_150)
# It carries seven round things, and it has no engine.
HANDCART = (36_000, 9_000, 1_600)

FLEET = {
    "prop-car": (cars.saloon, CAR, ("blue", "cream", "green", "red")),
    "prop-taxi": (partial(cars.saloon, sign="taxi"), CAR, ("blue", "green", "red", "worn")),
    "prop-police-car": (partial(cars.saloon, sign="police"), CAR, ()),
    "prop-hatchback": (cars.hatchback, CAR, ("blue", "cream", "green")),
    "prop-station-wagon": (cars.station_wagon, CAR, ("blue", "green", "yellow")),
    "prop-suv": (cars.suv, CAR, ("cream", "green", "grey")),
    "prop-pickup": (vans.pickup, CAR, ("cream", "green", "red")),
    "prop-minibus": (vans.minibus, CAR, ("ambulance", "blue", "worn", "yellow")),
    "prop-bus": (vans.bus, LARGE, ("green", "red", "worn")),
    "prop-truck": (trucks.truck, LARGE, ("blue", "red", "yellow")),
    "prop-dump-truck": (trucks.dump_truck, LARGE, ("blue", "green", "red", "sand")),
    "prop-tanker": (trucks.tanker, LARGE, ("blue", "green")),
    "prop-tricycle": (tricycle.tricycle, TRICYCLE, ("blue", "green", "yellow")),
    "prop-tricycle-sand": (partial(tricycle.tricycle, load=tricycle.sand), LOADED, ("red",)),
    "prop-tricycle-goods": (partial(tricycle.tricycle, load=tricycle.goods), LOADED, ("green",)),
    "prop-keke": (keke.keke, KEKE, ("worn",)),
    "handcart": (handcart.handcart, HANDCART, ()),
}
