"""Checks the recipes against the formats in docs/reference/recipes.md."""

import re
import sys
import tomllib
from pathlib import Path

FIELDS = {"series", "status", "version", "subject", "style", "colours", "provider", "licence"}
SERIES = {"zone", "bike", "passenger", "uniform", "bandit", "prop", "building"}
STATUSES = {"draft", "approved"}
# The largest texture that the game may stream for a mesh.
TEXTURE_SIZES = (64, 128, 256, 512, 1024, 2048)
SOUND_FIELDS = {"prompt", "loop", "provider", "licence"}
PROVIDER_FIELDS = {"name", "api", "model", "settings"}
SOUND_LICENCE_FIELDS = {"output", "terms"}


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


def mesh_problems(recipe: dict) -> list[str]:
    size = recipe.get("texture_px", 64)
    if type(size) is int and size in TEXTURE_SIZES:
        return []
    return [f"texture_px is {size!r}: it must be a power of two from 64 to 2048"]


def sound_problems(recipe: dict) -> list[str]:
    found = [f"missing field {name}" for name in sorted(SOUND_FIELDS - recipe.keys())]
    found += [f"unknown field {name}" for name in sorted(recipe.keys() - SOUND_FIELDS - {"rpm"})]
    if found:
        return found
    for table, fields in (("provider", PROVIDER_FIELDS), ("licence", SOUND_LICENCE_FIELDS)):
        found += [f"{table} has no {name}" for name in sorted(fields) if not recipe[table].get(name)]
    if type(recipe["loop"]) is not bool:
        found.append("loop must be true or false")
    if "rpm" in recipe and not (type(recipe["rpm"]) is int and recipe["rpm"] > 0):
        found.append(f"rpm is {recipe['rpm']!r}: it must be a whole number above 0")
    return found


def sound_file_problems(recipes: set[str], folder: Path) -> list[str]:
    """Each recipe has its sound, and no sound is there without a recipe, so without a licence."""
    files = {path.name for path in folder.glob("*")}
    expected = {f"{name}.ogg" for name in recipes}
    found = [f"sounds/{name} is missing" for name in sorted(expected - files)]
    found += [f"sounds/{name} has no recipe" for name in sorted(files - expected)]
    for name in sorted(expected & files):
        # The first page of an Ogg Vorbis file: the game plays no other format.
        head = (folder / name).read_bytes()[:64]
        if not (head.startswith(b"OggS") and b"\x01vorbis" in head):
            found.append(f"sounds/{name} is not an Ogg Vorbis file")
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
    meshes = sorted((root / "recipes/meshes").glob("*.toml"))
    for path in meshes:
        failures += [f"meshes/{path.name}: {problem}" for problem in mesh_problems(tomllib.loads(path.read_text()))]
    sounds = sorted((root / "recipes/sounds").glob("*.toml"))
    for path in sounds:
        failures += [f"sounds/{path.name}: {problem}" for problem in sound_problems(tomllib.loads(path.read_text()))]
    failures += sound_file_problems({path.stem for path in sounds}, root / "sounds")
    recipes += meshes + sounds
    print(*failures, f"check-recipes: {len(recipes)} recipe(s), {len(failures)} problem(s)", sep="\n")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
