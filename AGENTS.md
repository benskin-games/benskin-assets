# Agent guide: Benskin assets

`CLAUDE.md` is a symlink to this file. Edit `AGENTS.md` only.

This repository holds the recipes of every Benskin image and mesh, the palette and the
licences. The files themselves are in the releases.

## How we work

This repository follows AA-SSDLC. Run `just setup` to install the skills, then load
`aa-ssdlc` before any change. Load `benskin-concept-art` for an image and `benskin-meshes`
for a mesh or a Blender script.

Rules of this repository that override the skills:

1. No generated file enters git: no image, mesh, lock file or installed skill, even where
   `aa-ssdlc` says to commit it.
2. Only a person writes `status = "approved"`.
3. Never write an API key in a file. Read it from the environment.

## Checks

`just check` runs what CI runs.
