# Benskin assets

Every image and mesh of [Benskin](https://github.com/benskin-games/benskin):
the files, and the prompts, palette, providers and licences behind them.

| Folder | Holds |
|---|---|
| `recipes/concepts/` | One recipe for each image: how it was made, and its licence |
| `recipes/meshes/` | One recipe for each mesh: its real size, its triangle limit and how it was made |
| `concepts/` | The images, as `<recipe name>.png` |
| `models/` | The meshes from Meshy that a person chose, as `<recipe name>.glb` |
| `models/alternatives/` | Good meshes that the game does not use. The file beside each one says why. `just meshes` skips them |
| `models/clean/` | The meshes for the game. `just meshes` makes them, and git ignores them |

- [Make a concept image](docs/how-to/make-a-concept-image.md) (how-to)
- [Clean a mesh](docs/how-to/clean-a-mesh.md) (how-to)
- [The recipe formats](docs/reference/recipes.md) (reference)

## Licence

Recipes, images and meshes: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Scripts: [MIT](LICENSE-MIT).
