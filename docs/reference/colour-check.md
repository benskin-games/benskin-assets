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
| `--min-share` | `0.01` | A main colour under this share of the pixels is not reported |
| `--max-colours` | `8` | The most main colours reported |

It reads 8-bit RGB and RGBA PNG files, up to 4096 pixels a side and 8,000,000 pixels in all.
It ignores transparent pixels. It merges the shades of a colour first, then keeps the main
colours that cover at least `--min-share` of the pixels.

## Output

Each main colour gets a line: the colour, its share of the pixels, the nearest palette colour and
the CIEDE2000 distance. The last line counts the problems. The exit code is 1 when a main colour
sits farther than the limit from every palette colour. It is also 1 when there is nothing to
measure, as in a fully transparent image.

The limit of 5 comes from `benskin-concept-art`: the main colours of an image stay within a
CIEDE2000 distance of 5 from the palette.
