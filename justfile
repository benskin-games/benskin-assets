# Run `mise install` once, then `just setup`.

skills := "https://github.com/benskin-games/skills/archive/0fb911ea8f2f83f2774bf04784e665cb2d6888b3.tar.gz"
blender := "blender --background --factory-startup --python-exit-code 1 --python"

default:
    @just --list

# Install the agent skills
setup:
    npx --yes "{{ skills }}"

# Everything CI checks
check: recipes mesh-tests guard docs

# Recipe format and its tests
recipes:
    python -m unittest discover -s tests
    python scripts/check_recipes.py

# Clean every mesh of models/ into models/clean/
meshes:
    {{ blender }} scripts/clean_meshes.py

# Pack the clean meshes, their SHA-256 and their licences in output/meshes
pack:
    python scripts/pack_meshes.py

# The tests of the mesh cleaning, inside Blender
mesh-tests:
    {{ blender }} tests/blender/test_clean_meshes.py

# No build output in git
guard:
    node .agents/skills/benskin-no-generated-files/scripts/check-vcs.mjs

# Plain language and the size of AGENTS.md
docs:
    node .agents/skills/aa-context-budget/scripts/context-budget.mjs --strict
    node .agents/skills/aa-plain-language/scripts/prose-check.mjs --strict README.md AGENTS.md docs/*/*.md
