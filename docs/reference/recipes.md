# The recipe formats

## A concept image

One TOML file in `recipes/concepts/` describes one image. The file name is its id.

| Field | Type | Meaning |
|---|---|---|
| `series` | text | `zone`, `bike`, `passenger`, `uniform`, `bandit`, `prop` or `building` |
| `status` | text | `draft` or `approved`; only a person writes `approved` |
| `version` | number | 0 for a draft; 1 for the first approved image, then one more for each new one |
| `subject` | text | What the image shows, the view and the light |
| `style` | text | The part of the prompt that every recipe shares |
| `colours` | list | Names from `style/palette.toml` |
| `provider` | table | `name`, `api` and `model` that made the image |
| `licence` | table | `output` licence, and the `references` used with theirs |

`just recipes` checks this format.

## A mesh

One TOML file in `recipes/meshes/` describes one mesh. It has the name of its concept recipe.

| Field | Type | Meaning |
|---|---|---|
| `length_m` | number | The real length of the longest horizontal side, in metres |
| `triangles` | number | The limit. A mesh above it fails |
| `provider` | table | `name`, `api`, `model` and `settings` that made the mesh |

`just meshes` reads `length_m`, `triangles` and the `colours` of the concept recipe.

## What `just meshes` does to a mesh

| Step | Result |
|---|---|
| Shape | Fails when the mesh has too many triangles, or when a part has a hole |
| Size and origin | The length of the recipe. The origin is on the ground, in the centre |
| Colours | Each part gets one colour of its concept recipe: the nearest for most of its surface |
| Grain | The light and dark lines of the original stay, around that colour |
| Texture | 256 pixels. The run fails when a side is too far from its palette colour |

A part that needs two colours is not supported: model it as two parts.
