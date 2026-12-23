# Clean a mesh

To clean a mesh, you need its concept recipe, its model in `models/` and the tools of this
repository (`mise install`, then `just setup`). Mise installs Blender too.

1. Copy a recipe in `recipes/meshes/` and give it the name of the model.
2. Set the real length in metres and the triangle limit. If the game must move a part, name it:
   copy `recipes/meshes/bike.toml` and change its boxes. For a character, copy
   `recipes/meshes/driver.toml` and change its height and its movements. For an animal with four
   legs, copy `recipes/meshes/zebu.toml`.
3. Run `just meshes`. It cleans every model, and it costs no credit.
4. Open the result in `models/clean/`, which git ignores. Each model has a GLB and a PNG of its
   texture.
5. If a model fails, read the reason. A model with a hole or too many triangles goes back to
   the person who made it.

Related: [the recipe formats](../reference/recipes.md).
