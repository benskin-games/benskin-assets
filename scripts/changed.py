"""Says whether the tests inside Blender have work to do: whether a file that they read has changed.

A file that no rule names counts as read, so a new kind of file runs too much and never too little.
Usage: changed.py [BASE]. BASE is a commit, by default the parent of HEAD.
"""

import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
IGNORED = re.compile(
    r".*\.md|LICENSE.*|docs/.*|concepts/.*|icons/.*|sounds/.*|walls/.*|grounds/.*"
    r"|recipes/(sounds/.*|walls\.toml|grounds\.toml)"
    r"|tests/test_\w+\.py|scripts/(check_\w+|pack_grounds)\.py"
)
MODEL = re.compile(r"(?:models|recipes/concepts|recipes/meshes)/([^/]+)\.(?:glb|png|toml)")


def tested_names(folder=ROOT / "tests/blender"):
    """The words between quotes in the tests: `models/driver.glb` gives `driver`, and `passenger-*.toml` gives `passenger-`."""
    names = set()
    for path in folder.glob("*.py"):
        for text in re.findall(r"""["']([^"'\s]+)["']""", path.read_text()):
            # What an f-string puts in comes from a word that is between quotes elsewhere.
            names.update(re.findall(r"[a-z][\w-]{2,}", re.sub(r"[\w-]*\{[^}]*\}[\w-]*", " ", text)))
    return names


def involved(paths, names):
    """The changed files that the tests read: of the models, only those with a tested name in theirs."""
    tested = re.compile(rf"(?:^|.*-)(?:{'|'.join(map(re.escape, sorted(names)))})")

    def reads(path):
        model = MODEL.fullmatch(path)
        return bool(tested.match(model[1])) if model else not IGNORED.fullmatch(path)

    return [path for path in paths if reads(path)]


def main():
    base = sys.argv[1] if len(sys.argv) > 1 else "HEAD^"
    # A renamed file counts under both of its names.
    command = ["git", "diff", "--name-only", "--no-renames", "-z", base, "HEAD"]
    output = subprocess.run(command, cwd=ROOT, check=True, capture_output=True, text=True).stdout
    changes = [path for path in output.split("\0") if path]
    found = involved(changes, tested_names())
    # Nothing changed when someone starts a green run again, and then they want it to run.
    runs = bool(found) or not changes
    if found:
        more = f" and {len(found) - 5} more" if len(found) > 5 else ""
        why = f"Blender tests: run, because of {', '.join(map(ascii, found[:5]))}{more}"
    elif runs:
        why = "Blender tests: run, because no file differs"
    else:
        why = f"Blender tests: skipped, because they read none of the {len(changes)} changed files"
    print(why)
    for variable, line in (("GITHUB_STEP_SUMMARY", why), ("GITHUB_OUTPUT", f"runs={str(runs).lower()}")):
        if variable in os.environ:
            with open(os.environ[variable], "a") as file:
                file.write(f"{line}\n")


if __name__ == "__main__":
    main()
