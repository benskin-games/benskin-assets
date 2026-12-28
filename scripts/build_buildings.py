"""Builds the detailed buildings from shapes. Runs inside Blender.

`blender -b -P scripts/build_buildings.py -- --out DIR [--size 4096] [--plain | --light | --afar | --apart] NAME...`

Writes `NAME-fine.glb` with a small picture, `NAME-fine.jpg` with the large one, and `NAME-fine-light.glb`, the
light copy that shows from 45 metres on. `--afar` reads those from `models/` and writes `NAME-fine-afar.glb`, which
shows from 220 metres on.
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
    options.add_argument("--afar", action="store_true", help="only the copies for afar, from the files in models/")
    options.add_argument("--apart", action="store_true", help="only takes the large pictures out of the files in --out")
    chosen = options.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    chosen.out.mkdir(parents=True, exist_ok=True)
    for name in chosen.names:
        if chosen.apart:
            surface.apart(chosen.out / f"{name}-fine.glb")
            continue
        if chosen.light:
            surface.lighten_again(name, chosen.out)
            continue
        if chosen.afar:
            surface.from_afar(name, chosen.out)
            continue
        solid = Solid()
        build(name, solid)
        surface.finish(solid, name, chosen.out, chosen.size, chosen.plain)


if __name__ == "__main__":
    main()
