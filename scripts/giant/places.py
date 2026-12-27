"""The measures of the giant bike, in metres: the first bike, with a longer frame for six clients.

All that is behind the driver is this much further back. The driver, the front and the engine stay.
"""

from contextlib import contextmanager

from bike import places as town
from bike.places import SHOCK_TOP, SWING_AT, WHEEL
from bike.places import UPRIGHT as UPRIGHT
from mathutils import Vector

LONGER = Vector((1.200, 0, 0))
FRONT_AXLE = town.FRONT_AXLE
REAR_AXLE = town.REAR_AXLE + LONGER
SWING_AT, SHOCK_TOP = SWING_AT + LONGER, SHOCK_TOP + LONGER

BEHIND = ("wheel_rear", "tyre_rear", "swingarm", "brake_rear", "chain", "shock_left", "shock_right", "tail_lamp")
BEHIND += ("indicator_rear_left", "indicator_rear_right")
HOLDERS = {name: (holder, at + LONGER if name in BEHIND else at) for name, (holder, at) in town.HOLDERS.items()}

__all__ = ["FRONT_AXLE", "HOLDERS", "LONGER", "REAR_AXLE", "SHOCK_TOP", "SWING_AT", "UPRIGHT", "WHEEL", "further_back", "in_colours"]


@contextmanager
def further_back(kit, by=LONGER):
    """The shapes of the first bike that this block draws stand this much further back."""
    before = len(kit.mesh.verts)
    yield
    kit.mesh.verts.ensure_lookup_table()
    for vert in kit.mesh.verts[before:]:
        vert.co += by


@contextmanager
def in_colours(kit, others):
    """The shapes of the first bike that this block draws get other colours: old name to new name."""
    paint = kit.paint
    kit.paint = lambda face, colour, shade=1.0: paint(face, others.get(colour, colour), shade)
    yield
    kit.paint = paint
