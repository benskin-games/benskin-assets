"""The front of the first bike, in blue."""

from bike.front import cables, dials, fork, handlebar, headlamp, indicators, mirrors, mudguard
from giant.places import LONGER, in_colours


def front(kit):
    fork(kit)
    mudguard(kit)
    with in_colours(kit, {"ripe_plantain": "cloth_blue"}):
        handlebar(kit)
    headlamp(kit)
    mirrors(kit)
    dials(kit)
    indicators(kit, rear=(0.835 + LONGER.x, 0.075, 0.655))
    cables(kit)
