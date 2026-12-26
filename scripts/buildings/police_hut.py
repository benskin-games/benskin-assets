"""The hut of the police beside the road: a room, a bench under the roof, and the flag of the country on its mast."""

import math

from . import civic, fittings, looks, roofs, signs, things, works
from .solid import mixed, moved

NAVY, CREAM, EARTH, GOLD = (
    (mixed(sky_night=1.0), "plain"),
    (looks.WHITE[0], "plain"),
    (mixed(laterite=1.0), "plain"),
    (looks.YELLOW[0], "plain"),
)
X, Y = (-2.41, 1.34), (-0.80, 1.88)
BLUE = (looks.BLUE_PAINT[0], "plaster")


def flag(s, x, y, top, wide=0.86, high=0.57):
    """The flag "Le Virage": a cream road between the night above and the earth below, with a golden wheel."""
    count = 26

    def at(u, v, out=0.0):
        """A point of the cloth, from its corner at the mast. The wind blows it in waves."""
        wave = 0.075 * math.sin(6.6 * u + 0.6 * v) * u**0.6
        return x + wide * u, y + wave + out, top - high * v - 0.10 * high * u**1.6

    def road(u):
        return 0.92 - 0.42 * min(1.0, u / 0.42) ** 1.5 if u < 0.42 else 0.50 - 0.46 * ((u - 0.42) / 0.58) ** 0.8

    def strip(low, high_, look):
        rings = []
        for i in range(count + 1):
            u = i / count
            a, b = low(u), high_(u)
            if b - a < 0.004:
                a, b = (a + b) / 2 - 0.002, (a + b) / 2 + 0.002
            rings.append([at(u, a, -0.004), at(u, b, -0.004), at(u, b, 0.004), at(u, a, 0.004)])
        s.loft(rings, look)

    half = 0.07
    strip(lambda u: 0.0, lambda u: max(0.002, road(u) - half), NAVY)
    strip(lambda u: max(0.0, road(u) - half), lambda u: min(1.0, road(u) + half), CREAM)
    strip(lambda u: min(0.998, road(u) + half), lambda u: 1.0, EARTH)
    for way in (-1, 1):

        def ring(q, r):
            u, v = 0.22 + r / 1.5 * math.cos(q), 0.29 + r * math.sin(q)
            return [at(u, v, way * 0.004), at(u, v, way * 0.007)]

        turns = [2 * math.pi * i / 24 for i in range(25)]
        s.loft([[*ring(q, 0.18), *ring(q, 0.14)[::-1]] for q in turns], GOLD)
        s.loft([[ring(q, r)[i] for q in turns[:-1]] for r, i in ((0.045, 0), (0.045, 1))], GOLD)
        for k in range(6):
            q = math.pi * k / 3
            s.loft([[*ring(q - e, r), *ring(q + e, r)[::-1]] for r, e in ((0.03, 0.45), (0.15, 0.09))], GOLD)


def roof(s):
    slope = roofs.Slope((-2.62, 1.92), (-2.15, 2.42), (2.15, 2.98))
    roofs.sheets(s, slope, 0.76, 2, 0.115, 0.017, 6, look=works.SHEETS, by_chance=True)
    roofs.timber(s, slope, 1.05, 4)
    roofs.nails(s, slope, (0.12, 1.5, 2.9, slope.long - 0.15), 0.5)
    roofs.weight(s, slope, -1.6, 3.2, "stone")
    roofs.weight(s, slope, 0.9, 2.4, "block")
    s.box((-2.48, 1.62), (-2.10, -2.065), (2.05, 2.40), looks.BLUE_PAINT, 0, 0.006)
    with s.at(moved(-0.45, -2.10)):
        signs.words(s, "POLICE", 0, 2.20, 0.19, looks.WHITE, 0.0, 0.006)
        for way in (-1, 1):
            s.box(sorted((way * 0.62, way * 1.75)), (-0.004, 0.0), (2.18, 2.22), looks.WHITE_PAINT, 0, 0)


def build(s):
    works.slab(s, (-2.49, 1.42), (-2.01, 1.94), looks.CEMENT, 0.15, 2.0)
    found = {
        "front": [
            civic.door(-1.72, 0.16, 0.86, 2.02, looks.BLUE_PAINT, looks.WHITE_PAINT),
            civic.panes(0.32, 1.12, 1.35, 0.95, looks.BLUE_PAINT, 3, barred=True),
        ],
        "left": [civic.blades(-0.75, 1.15, 0.95, 0.90, looks.WHITE_PAINT, barred=True)],
        "right": [civic.blades(0.75, 1.15, 0.95, 0.90, looks.WHITE_PAINT, barred=True)],
        "back": [civic.pierced(0.5, 1.85, 0.9, 0.35, 5, 2)],
    }
    civic.hull(s, X, Y, (0.13, 2.50), looks.CREAM, found, BLUE, 0.98)
    # What closes the wall up to the roof that rises to the back.
    s.box((X[0] + 0.02, X[1] - 0.02), (Y[1] - 0.15, Y[1] - 0.01), (2.48, 2.90), looks.CREAM, 0, 0)
    for e in (X[0] + 0.02, X[1] - 0.14):
        with s.at(moved(e, turn=math.pi / 2)):
            s.plate(
                [(Y[0] + 0.02, 2.48), (Y[1] - 0.02, 2.48), (Y[1] - 0.02, 2.90), (Y[0] + 0.02, 2.55)],
                (-0.12, 0.0),
                looks.CREAM,
            )
    roof(s)
    for x in (-2.23, 1.17):
        s.tube([(x, -1.79, 0.14), (x, -1.79, 2.43)], 0.045, works.STEEL, 0, 12)
        s.box((x - 0.1, x + 0.1), (-1.89, -1.69), (0.14, 0.16), looks.IRON, 0, 0.004)
        s.tube([(x, -1.79, 0.18), (x, -1.79, 1.0)], 0.047, works.BRIGHT_BLUE, 0, 12)
    s.box((-2.4, 1.3), (-1.83, -1.75), (2.36, 2.43), looks.OLD_WOOD, 0, 0.006)
    things.bench(s, 0.17, -1.03, 0.15, 1.42, 0.32)
    with s.at(moved(y=Y[0])):
        things.lamp(s, -0.95, 2.16)
        signs.sign_small(s, -0.78, 1.42, 0.40, 0.50, looks.WHITE_BOARD, "POSTE\nDE\nPOLICE", looks.BLUE)
        fittings.papers(s, 1.14, 1.3, 2)
    with s.at(moved(X[1], turn=math.pi / 2)):
        things.meter(s, -0.25, 1.35)
    # Cones that wait for the next check of papers.
    for i in range(3):
        with s.at(moved(-1.05 + 0.02 * i, -1.32, 0.15 + 0.075 * i)):
            s.box((-0.16, 0.16), (-0.16, 0.16), (0.0, 0.025), looks.DARK, 0, 0.006)
            s.turned(
                [(0.115, 0.025), (0.075, 0.22), (0.078, 0.225), (0.056, 0.32), (0.028, 0.45), (0.018, 0.455)],
                looks.ORANGE,
                0,
                16,
            )
            s.turned([(0.090, 0.18), (0.094, 0.182), (0.064, 0.305), (0.060, 0.305)], looks.WHITE, 0, 16)
    x, y = 1.71, -0.54
    s.box((x - 0.16, x + 0.16), (y - 0.16, y + 0.16), (0.002, 0.16), looks.CEMENT, 0, 0.02, 2)
    s.tube([(x, y, 0.15), (x, y, 4.34)], 0.032, works.STEEL, 0, 12, 0.022)
    with s.at(moved(x, y, 4.34)):
        s.turned([(0.02, 0.0), (0.04, 0.015), (0.045, 0.035), (0.03, 0.055), (0.004, 0.062)], works.YELLOW, 0, 12)
    s.tube(
        [(x + 0.03, y - 0.03, 4.28), (x + 0.045, y - 0.035, 1.2), (x + 0.03, y - 0.03, 1.15)], 0.005, looks.WHITE, 0, 4
    )
    flag(s, x + 0.045, y, 4.28)
