# The recipe format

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
