"""Checks every concept recipe against the format in docs/reference/recipes.md."""

import re
import sys
import tomllib
from pathlib import Path

FIELDS = {"series", "status", "version", "subject", "style", "colours", "provider", "licence"}
SERIES = {"zone", "bike", "passenger", "uniform", "bandit", "prop", "building"}
STATUSES = {"draft", "approved"}


def problems(recipe: dict, palette: set[str]) -> list[str]:
    found = [f"missing field {name}" for name in sorted(FIELDS - recipe.keys())]
    found += [f"unknown field {name}" for name in sorted(recipe.keys() - FIELDS)]
    if found:
        return found
    if recipe["series"] not in SERIES:
        found.append(f"unknown series {recipe['series']}")
    if recipe["status"] not in STATUSES:
        found.append(f"unknown status {recipe['status']}")
    if (recipe["status"] == "approved") != (recipe["version"] > 0):
        found.append("an approved recipe, and only an approved one, has a version above 0")
    found += [f"colour {name} is not in the palette" for name in recipe["colours"] if name not in palette]
    return found


def main() -> int:
    root = Path(__file__).parent.parent
    colours = tomllib.loads((root / "style/palette.toml").read_text())["colours"]
    failures = [
        f"palette.toml: {name} is not a #RRGGBB colour"
        for name, value in colours.items()
        if not re.fullmatch(r"#[0-9A-F]{6}", value)
    ]
    recipes = sorted((root / "recipes/concepts").glob("*.toml"))
    for path in recipes:
        recipe = tomllib.loads(path.read_text())
        failures += [f"{path.name}: {problem}" for problem in problems(recipe, set(colours))]
    print(*failures, f"check-recipes: {len(recipes)} recipe(s), {len(failures)} problem(s)", sep="\n")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
