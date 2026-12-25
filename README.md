# Benskin assets

Every image, icon, mesh and sound of [Benskin](https://github.com/benskin-games/benskin):
the files, and the prompts, palette, providers and licences behind them.

| Folder | Holds |
|---|---|
| `recipes/concepts/` | One recipe for each image: how it was made, and its licence |
| `recipes/meshes/` | One recipe for each mesh: its real size, its triangle limit and how it was made |
| `recipes/sounds/` | One recipe for each sound: its prompt, how it was made, and its licence |
| `recipes/grounds.toml` | The free photos of real ground behind the roads of the game, and their licence |
| `recipes/walls.toml` | The free photos of real walls, roofs and boards behind the houses of the game, and their licence |
| `concepts/` | The images, as `<recipe name>.png` |
| `icons/` | The icons of the interface, as SVG |
| `style/` | The palette, the font and the text sizes |
| `recipes/materials/` | The pictures that several models share, with their free photos and licence |
| `materials/` | These pictures, in three sizes |
| `models/` | The meshes from Meshy that a person chose, as `<recipe name>.glb` |
| `models/alternatives/` | Good meshes that the game does not use. The file beside each one says why. `just meshes` skips them |
| `sounds/` | The sounds that a person chose by listening, as `<recipe name>.ogg` |
| `grounds/`, `walls/` | The photos of the ground and of the walls, packed for the game by `scripts/pack_grounds.py` |
| `models/clean/` | The meshes for the game. `just meshes` makes them, and git ignores them |

- [Add a sound](docs/how-to/add-a-sound.md) (how-to)
- [Make a concept image](docs/how-to/make-a-concept-image.md) (how-to)
- [Clean a mesh](docs/how-to/clean-a-mesh.md) (how-to)
- [The recipe formats](docs/reference/recipes.md) (reference)
- [The interface](docs/reference/interface.md) (reference)

## Licence

Recipes, images, icons, meshes and sounds: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Scripts: [MIT](LICENSE-MIT).
Photos in `grounds/`, `walls/` and `materials/`: [CC0](https://creativecommons.org/publicdomain/zero/1.0/), as their sources.
The font is not in this repository. It has its own licence: see `style/type.toml`.
