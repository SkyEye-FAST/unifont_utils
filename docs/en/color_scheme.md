# Color schemes

Unifont bitmaps are saved as images in different colors. GNU's own bitmaps use white for `0` and black for `1`, while Minecraft uses transparency for `0` and white for `1`. The `ColorScheme` enum lists the four supported schemes:

| Scheme | Enum member | Foreground (`1`) | Background (`0`) | Sample |
| --- | --- | --- | --- | --- |
| `black_and_white` | `BLACK_AND_WHITE` | Black | White | ![black_and_white](../assets/images/black_and_white.png) |
| `inverted_black_and_white` | `INVERTED_BLACK_AND_WHITE` | White | Black | ![inverted_black_and_white](../assets/images/inverted_black_and_white.png) |
| `transparent_and_white` | `TRANSPARENT_AND_WHITE` | White | Transparent | ![transparent_and_white](../assets/images/transparent_and_white.png) |
| `transparent_and_black` | `TRANSPARENT_AND_BLACK` | Black | Transparent | ![transparent_and_black](../assets/images/transparent_and_black.png) |

Every function that takes a color scheme accepts either the name or the enum member:

``` python
from unifont_utils import ColorScheme

scheme = ColorScheme("transparent_and_white")
scheme is ColorScheme.TRANSPARENT_AND_WHITE  # True
scheme.background  # (0, 0, 0, 0)
scheme.foreground  # (255, 255, 255, 255)
```

Colors are RGBA tuples: white is `(255, 255, 255, 255)`, black `(0, 0, 0, 255)` and transparent `(0, 0, 0, 0)`.

## Detection

When an image is read without a color scheme, PNG color-scheme metadata written by `save_glyph_image` is used if present; otherwise the scheme is detected:

- if the image has transparent pixels, transparency is the background;
- otherwise the top-right pixel is the background.

An explicit `color_scheme` always overrides metadata.

Colors other than these three, or black, white and transparency together, raise a `ValueError`. Single-color images always read as blank glyphs.

Detection can also be called directly with the pixels and a pixel known to be background:

``` python
from unifont_utils.colors import BLACK, WHITE

ColorScheme.detect([WHITE, BLACK, WHITE], background=WHITE)  # BLACK_AND_WHITE
```

## Converting pixels

`to_rgba` turns `0` and `1` pixels into colors, and `to_data` turns colors back into pixels. `to_data` raises a `ValueError` for colors that are not part of the scheme.

``` python
colors = ColorScheme.BLACK_AND_WHITE.to_rgba([0, 1])  # [WHITE, BLACK]
ColorScheme.BLACK_AND_WHITE.to_data(colors)  # [0, 1]
```
