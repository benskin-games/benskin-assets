# The colour check

`scripts/check_colours.py` measures the main colours of a PNG image against `style/palette.toml`.
Photography runs it on every image it reviews.

## Run it

    just colours concepts/prop-bench.png

For several images, or other options:

    python scripts/check_colours.py concepts/*.png --limit 5

## What it reads

| Argument | Default | Meaning |
|---|---|---|
| `images` | at least one | The PNG files to measure |
| `--palette` | `style/palette.toml` | The colours to compare with |
| `--limit` | `5` | The largest CIEDE2000 distance that passes |
| `--min-share` | `0.01` | A colour under this share of the pixels does not count |
| `--max-colours` | `8` | The most main colours reported |

It reads 8-bit RGB and RGBA PNG files, up to 4096 pixels a side. It ignores transparent pixels,
and it merges two shades closer than the limit.

## Output

Each main colour gets a line: the colour, its share of the pixels, the nearest palette colour and
the CIEDE2000 distance. The last line counts the problems. The exit code is 1 when a main colour
sits farther than the limit from every palette colour.

The limit of 5 comes from `benskin-concept-art`: the main colours of an image stay within a
CIEDE2000 distance of 5 from the palette.
