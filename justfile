# Run `mise install` once, then `just setup`.

skills := "https://github.com/benskin-games/skills/archive/f7628c60bb46b7fc2e5a5d2c2513499db28bd5f1.tar.gz"
blender := "blender --background --factory-startup --python-exit-code 1 --python"

default:
    @just --list

# Install the agent skills
setup:
    npx --yes "{{ skills }}"

# Everything CI checks
check: quick mesh-tests

# The checks that take seconds, which CI runs on every change. scripts/changed.py says when it runs the others
quick: recipes guard docs

# Format of the recipes and of the icons, and their tests
recipes:
    python -m unittest discover -s tests
    python scripts/check_recipes.py
    python scripts/check_icons.py

# Measure the colours of an image against the palette
colours image:
    python scripts/check_colours.py {{image}}

# Clean every model of models/ into models/clean/, cut those that break into pieces, and build the player's bike and the vehicles
meshes:
    {{ blender }} scripts/clean_meshes.py
    {{ blender }} scripts/clean_characters.py
    {{ blender }} scripts/break_meshes.py
    {{ blender }} scripts/build_bike.py
    {{ blender }} scripts/build_vehicles.py

# The tests of the mesh scripts, inside Blender
mesh-tests:
    {{ blender }} tests/blender/test_clean_meshes.py
    {{ blender }} tests/blender/test_clean_bike.py
    {{ blender }} tests/blender/test_build_bike.py
    {{ blender }} tests/blender/test_build_trail.py
    {{ blender }} tests/blender/test_build_scooter.py
    {{ blender }} tests/blender/test_build_giant.py
    {{ blender }} tests/blender/test_build_keke.py
    {{ blender }} tests/blender/test_build_cargo.py
    {{ blender }} tests/blender/test_build_vehicles.py
    {{ blender }} tests/blender/test_build_buildings.py
    {{ blender }} tests/blender/test_afar.py
    {{ blender }} tests/blender/test_clean_vehicles.py
    {{ blender }} tests/blender/test_mesh_tools.py
    {{ blender }} tests/blender/test_finer.py
    {{ blender }} tests/blender/test_bake_body.py
    {{ blender }} tests/blender/test_finer_body.py
    {{ blender }} tests/blender/test_arms.py
    {{ blender }} tests/blender/test_hair.py
    {{ blender }} tests/blender/test_clean_characters.py
    {{ blender }} tests/blender/test_fine_copies.py
    {{ blender }} tests/blender/test_clean_zebu.py
    {{ blender }} tests/blender/test_gestures.py
    {{ blender }} tests/blender/test_stance.py
    {{ blender }} tests/blender/test_feet.py
    {{ blender }} tests/blender/test_animals_at_water.py
    {{ blender }} tests/blender/test_animal_joints.py
    {{ blender }} tests/blender/test_fit_animal.py
    {{ blender }} tests/blender/test_comb_hair.py
    {{ blender }} tests/blender/test_break_meshes.py
    {{ blender }} tests/blender/test_small_files.py
    {{ blender }} tests/blender/test_shared_material.py

# No build output in git
guard:
    node .agents/skills/benskin-no-generated-files/scripts/check-vcs.mjs

# Plain language and the size of AGENTS.md
docs:
    node .agents/skills/aa-context-budget/scripts/context-budget.mjs --strict
    node .agents/skills/aa-plain-language/scripts/prose-check.mjs --strict README.md AGENTS.md docs/*/*.md
