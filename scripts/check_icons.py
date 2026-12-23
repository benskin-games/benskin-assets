"""Checks the icons against the rules in docs/reference/interface.md."""

import re
import sys
import tomllib
import xml.etree.ElementTree as ElementTree
from pathlib import Path

NAMESPACE = "{http://www.w3.org/2000/svg}"
VIEW_BOX = "0 0 64 64"
# Straight lines only, as the models have, and nothing that a small SVG reader would miss.
SHAPES = {"svg", "g", "polygon", "polyline"}
PAINTS = ("fill", "stroke")


def problems(svg: str, palette: set[str]) -> list[str]:
    try:
        root = ElementTree.fromstring(svg)
    except ElementTree.ParseError as error:
        return [f"not an SVG: {error}"]
    found = []
    if root.get("viewBox") != VIEW_BOX:
        found.append(f"viewBox is {root.get('viewBox')!r}: it must be {VIEW_BOX!r}")
    for element in root.iter():
        name = element.tag.removeprefix(NAMESPACE)
        if name not in SHAPES:
            found.append(f"unknown shape {name}")
        if "style" in element.attrib:
            found.append(f"{name} has a style: use fill and stroke")
        for paint in PAINTS:
            colour = element.get(paint, "none")
            if colour != "none" and colour not in palette:
                found.append(f"colour {colour} is not in the palette")
        if name in {"polygon", "polyline"} and "fill" not in element.attrib:
            found.append(f"{name} has no fill, so it would be black")
    return found


def main() -> int:
    root = Path(__file__).parent.parent
    palette = set(tomllib.loads((root / "style/palette.toml").read_text())["colours"].values())
    icons = sorted((root / "icons").glob("*.svg"))
    failures = [f"{icon.name}: {problem}" for icon in icons for problem in problems(icon.read_text(), palette)]
    failures += [
        f"{icon.name}: use small letters and hyphens"
        for icon in icons
        if not re.fullmatch(r"[a-z]+(-[a-z]+)*", icon.stem)
    ]
    print(*failures, f"check-icons: {len(icons)} icon(s), {len(failures)} problem(s)", sep="\n")
    return 1 if failures or not icons else 0


if __name__ == "__main__":
    sys.exit(main())
