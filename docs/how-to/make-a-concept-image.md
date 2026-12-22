# Make a concept image

To make a concept image, you need access to the team's fal.ai account and the tools of this
repository (`mise install`, then `just setup`). To let an agent make the image, connect it to
[the fal.ai MCP server](https://fal.ai/docs/documentation/model-apis/mcp.md).

1. Copy a recipe of the same series in `recipes/concepts/` and rename it.
2. Describe the subject and pick its colours from `style/palette.toml`.
3. Run `just recipes`.
4. Generate the image with the provider and the model named in the recipe, three tries at most. Save it in `output/`, which git ignores.
5. Create a draft release and attach the image.
6. Open a pull request with the recipe and a link to the draft.
7. The Photography agent writes its colour checks in the pull request.
8. A person approves: they set `status = "approved"`, raise `version`, publish the release and merge.

Related: [the recipe format](../reference/recipes.md).
