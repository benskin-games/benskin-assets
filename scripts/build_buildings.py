"""Builds the detailed buildings from shapes. Runs inside Blender.

`blender -b -P scripts/build_buildings.py -- --out DIR [--size 4096] [--plain | --light] NAME...`

Writes `NAME-fine.glb` with its picture, and `NAME-fine-light.glb`, the light copy for afar.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from buildings import BUILDINGS, build, surface
from buildings.solid import Solid


def main():
    options = argparse.ArgumentParser()
    options.add_argument("names", nargs="*", default=list(BUILDINGS))
    options.add_argument("--out", type=Path, required=True)
    options.add_argument("--size", type=int, default=4096)
    options.add_argument("--plain", action="store_true", help="colours only, for a quick look at the shapes")
    options.add_argument("--light", action="store_true", help="only the light copies, from the files in models/")
    chosen = options.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    chosen.out.mkdir(parents=True, exist_ok=True)
    for name in chosen.names:
        if chosen.light:
            surface.lighten_again(name, chosen.out)
            continue
        solid = Solid()
        build(name, solid)
        surface.finish(solid, name, chosen.out, chosen.size, chosen.plain)


if __name__ == "__main__":
    main()
