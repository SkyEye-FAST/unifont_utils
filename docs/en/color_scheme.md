# Color schemes

Different projects render Unifont bitmaps with different foreground and background colors. GNU's official tools draw black pixels (`1`) on a white background (`0`), whereas Minecraft font textures draw white pixels (`1`) on a transparent background (`0`).

`ColorScheme` defines the four two-color schemes supported across image loaders, image exporters, and terminal previews:

| Scheme name | Enum member | Foreground (`1`) | Background (`0`) | Sample |
| --- | --- | --- | --- | --- |
| `black_and_white` | `BLACK_AND_WHITE` | Black | White | ![black_and_white](../assets/images/black_and_white.png) |
| `inverted_black_and_white` | `INVERTED_BLACK_AND_WHITE` | White | Black | ![inverted_black_and_white](../assets/images/inverted_black_and_white.png) |
| `transparent_and_white` | `TRANSPARENT_AND_WHITE` | White | Transparent | ![transparent_and_white](../assets/images/transparent_and_white.png) |
| `transparent_and_black` | `TRANSPARENT_AND_BLACK` | Black | Transparent | ![transparent_and_black](../assets/images/transparent_and_black.png) |

## Using `ColorScheme`

Any function that takes a `color_scheme` argument accepts either the lowercase string name or the `ColorScheme` enum member.

``` python
from unifont_utils import ColorScheme

scheme = ColorScheme("transparent_and_white")
scheme is ColorScheme.TRANSPARENT_AND_WHITE  # True
scheme.background  # (0, 0, 0, 0)
scheme.foreground  # (255, 255, 255, 255)
scheme.opaque  # ColorScheme.INVERTED_BLACK_AND_WHITE
```

Colors are four-channel RGBA tuples: white is `(255, 255, 255, 255)`, black is `(0, 0, 0, 255)`, and transparent is `(0, 0, 0, 0)`. `scheme.opaque` gives the closest opaque fallback for formats like BMP that cannot store transparency.

## Automatic detection

When you read an image without passing `color_scheme`, Unifont Utils first checks for PNG color-scheme metadata embedded by [`save_glyph_image`](images.md#single-glyph-images). If none is present, it detects the scheme from the pixels:

- Any image containing transparent pixels uses transparency as the background.
- Opaque images treat the top-right pixel as the background.

Passing an explicit `color_scheme` always overrides embedded PNG metadata.

!!! note
    Images may contain only pure white, pure black, and full transparency, and cannot mix all three at once; any other color combination raises `ValueError`. An image filled with a single valid color always decodes as an all-zero blank glyph.

You can also run detection directly on raw RGBA pixels by supplying a known background pixel:

``` python
from unifont_utils.colors import BLACK, WHITE

ColorScheme.detect([WHITE, BLACK, WHITE], background=WHITE)  # BLACK_AND_WHITE
```

## Converting pixels

`to_rgba` maps `0` and `1` bits to RGBA tuples, and `to_data` converts RGBA tuples back to `0` and `1`. `to_data` raises `ValueError` if it encounters a color outside the chosen scheme.

``` python
colors = ColorScheme.BLACK_AND_WHITE.to_rgba([0, 1])  # [WHITE, BLACK]
ColorScheme.BLACK_AND_WHITE.to_data(colors)  # [0, 1]
```
