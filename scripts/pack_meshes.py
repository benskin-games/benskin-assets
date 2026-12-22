"""Packs the clean meshes for a release: the files, their SHA-256 and their licences."""

import hashlib
import shutil
import sys
import tomllib
from pathlib import Path

HEADER = """\
# Meshes of Benskin

Made by Benskin Games, <https://github.com/benskin-games/benskin-assets>.
CC-BY-4.0 is <https://creativecommons.org/licenses/by/4.0/>. Name Benskin Games when you share a file.

| File | SHA-256 | Licence | Image made with | Mesh made with | References |
|---|---|---|---|---|---|
"""


class Rejected(Exception):
    """A reason not to publish."""


def pack(root: Path, target: Path) -> int:
    names = sorted(path.stem for path in (root / "models").glob("*.glb"))
    if not names:
        raise Rejected("no mesh in models/")
    shutil.rmtree(target, ignore_errors=True)
    target.mkdir(parents=True)
    sums, rows = "", ""
    for name in names:
        file = f"{name}.glb"
        clean = root / "models/clean" / file
        if not clean.exists():
            raise Rejected(f"{file} is not clean: run `just meshes` first")
        concept, mesh = (
            tomllib.loads((root / f"recipes/{kind}/{name}.toml").read_text()) for kind in ("concepts", "meshes")
        )
        if not concept.get("licence", {}).get("output"):
            raise Rejected(f"{file} has no licence in its concept recipe")
        shutil.copyfile(clean, target / file)
        digest = hashlib.sha256(clean.read_bytes()).hexdigest()
        licence = concept["licence"]
        references = ", ".join(map(str, licence["references"])) or "none"
        sums += f"{digest}  {file}\n"
        rows += f"| {file} | `{digest}` | {licence['output']} "
        rows += f"| {concept['provider']['model']} | {mesh['provider']['model']} | {references} |\n"
    (target / "SHA256SUMS").write_text(sums)
    (target / "LICENCES.md").write_text(HEADER + rows)
    return len(names)


if __name__ == "__main__":
    here = Path(__file__).parent.parent
    try:
        print(f"pack-meshes: {pack(here, here / 'output/meshes')} mesh(es) in output/meshes")
    except Rejected as error:
        sys.exit(f"pack-meshes: FAILED: {error}")
