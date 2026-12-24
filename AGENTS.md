# Agent guide: Benskin assets

`CLAUDE.md` is a symlink to this file. Edit `AGENTS.md` only.

This repository holds the recipes of every Benskin image, mesh and sound, the palette and the
licences. The chosen images are in `concepts/` and the chosen meshes in `models/` and the
chosen sounds in `sounds/`, each under the name of its recipe.

## How we work

This repository follows AA-SSDLC. Run `just setup` to install the skills, then load
`aa-ssdlc` before any change. Load `benskin-concept-art` for an image and `benskin-meshes`
for a mesh or a Blender script.

Rules of this repository that override the skills:

1. No build output enters git: no lock file or installed skill, even where `aa-ssdlc` says to
   commit it. Commit the image, mesh or sound that a person chose, never the failed tries.
2. Only a person writes `status = "approved"`.
3. Never write an API key in a file. Read it from the environment.

## Checks

`just check` runs what CI runs.
