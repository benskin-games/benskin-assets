# The interface

The icons are in `icons/`, one SVG file each. The font and the text sizes are in `style/type.toml`.

## The icons

| Icon | Where the game shows it |
|---|---|
| `mood-worried` | Above a client who is worried |
| `mood-wants-off` | Above a client who wants to get off |
| `map-driver` | In the middle of the map. The point shows where the driver goes |
| `map-bike` | On the map, where the bike waits while the driver is on foot |
| `map-destination` | On the map, where the client goes |
| `map-repair-shop` | On the map, at the repair shop |
| `map-shop`, `map-bar`, `map-bank` | On the map, at each of them that has room |
| `map-counter` | On the map, where the driver deposits money |
| `map-home` | On the map, where the driver lives |
| `map-visited` | On the map, beside each place where the driver stopped |
| `map-picked` | On the map, at the point that the player picked |
| `get-off`, `get-on` | On the button of a stopped bike |
| `kick` | On the button that kicks an animal away |
| `flame` | On the yellow button of the turbo |
| `stand` | On the button that makes the driver stand on the footrests |
| `money` | Beside an amount |
| `pause`, `close`, `check` | In the menus. `check` marks what the bike already has |
| `bike` | Beside the small map: the whole bike |
| `bike-headlamp`, `bike-wheel`, `bike-mudguard`, `bike-seat`, `bike-mirror` | Over `bike`, at the same place, while that part is broken |
| `bike-engine`, `bike-chain`, `bike-brakes`, `bike-shocks`, `bike-tail-lamp` | The same, for parts that cannot break yet |
| `umbrella`, `padlock`, `finish` | At the counter of the repair shop |

The game colours each part of the bike: yellow when the driver mends it, red when the repair shop does.

A calm client shows no icon. The map has no icon for the police or for bandits, because it never
shows them.

## The format of an icon

- The box is 64 by 64, and the icon has no background.
- The shapes are polygons and lines with straight sides, as the models have.
- Each colour comes from `style/palette.toml`.
- A dark edge goes around an icon that the game draws over the street.
- Two icons for the same place have two outlines, so that they read without colour.

`just recipes` checks the box, the shapes and the colours. A person checks the rest.

## The colours of text

| Text | Background | Contrast |
|---|---|---|
| `wall_cream` | `charcoal` | 12.9 |
| `ripe_plantain` | `charcoal` | 9.1 |
| `charcoal` | `ripe_plantain` | 9.1 |
| `wall_cream` | `asphalt` | 6.7 |

WCAG AA asks for 4.5. `bike_red` never carries text: cream on it reaches only 4.0.

## The font

Baloo 2 is under the SIL Open Font License 1.1. A game may contain it, sold or free, when the
licence text comes with it. Nobody may sell the font alone.

It has every French accent. It does not have:

- U+202F, the narrow space before `?` and `!` in French. Use U+00A0.
- `ɔ`, `ɛ`, `ɓ` and `ɗ`, which some languages of Cameroon use.

Each file is 420 kB, because it also holds Devanagari. With only the Latin letters it is 93 kB. The
licence allows that change, because the font has no reserved name.
