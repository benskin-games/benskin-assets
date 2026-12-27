"""The front of the first bike, in blue."""

from bike.front import cables, dials, fork, handlebar, headlamp, indicators, mirrors, mudguard
from cargo.places import INDICATOR_REAR
from giant.places import in_colours


def front(kit):
    fork(kit)
    mudguard(kit)
    with in_colours(kit, {"ripe_plantain": "cloth_blue"}):
        handlebar(kit)
    headlamp(kit)
    mirrors(kit)
    dials(kit)
    # The arms of the rear ones hide in the beam under the box.
    indicators(kit, rear=tuple(INDICATOR_REAR))
    cables(kit)
