# Patterns and diffs

## Patterns

When working on many glyphs, you often need to replace one component with another shape everywhere. Unifont Utils describes what to find and what to write with two kinds of pattern:

- `SearchPattern`: the shape to find, with `0` and `1` pixels. A match only requires every `1` of the pattern to be `1` in the glyph; `0` pixels are not compared.
- `ReplacePattern`: the shape to write, with `-1`, `0` and `1` pixels. `0` and `1` are written to the glyph and `-1` leaves the glyph pixel unchanged.

Patterns are 3 to 20 pixels wide and 3 to 16 pixels high, and list their pixels row by row from the top-left corner.

### Creating patterns directly

Pass the pixels and the width. The height can be omitted; it is the number of pixels divided by the width:

``` python
from unifont_utils import ReplacePattern, SearchPattern

search = SearchPattern([1, 1, 1, 1, 0, 1, 1, 1, 1], 3)
replace = ReplacePattern([-1, 0, -1, 0, 1, 0, -1, 0, -1], 3, 3)
```

### Creating patterns from images

Patterns can also be drawn in another program and read with `from_image`. Black is `1`, white `0` and transparency `-1`:

``` python
search = SearchPattern.from_image("search.png")
replace = ReplacePattern.from_image("replace.png")
```

Colors must be exactly black `(0, 0, 0, 255)`, white `(255, 255, 255, 255)` or transparent `(0, 0, 0, 0)`; otherwise a `ValueError` is raised. Images of a `SearchPattern` cannot have transparent pixels.

## Finding and replacing

`find_matches` returns the `(row, col)` coordinates of the top-left corner of every match:

``` python
matches = glyph.find_matches(search)  # For example [(9, 0)]
```

`replace` writes a same-sized replacement pattern at every match. Matches are all found before anything is replaced, so replacements never create new matches:

``` python
glyph.replace(search, replace)
```

`apply_pattern` writes a replacement pattern at a given position and raises a `ValueError` if the pattern does not fit inside the glyph:

``` python
glyph.apply_pattern(9, 0, replace)
```

!!! tip
    To confirm matches one by one, use the interactive pattern replacement of [UniPie](https://github.com/SkyEye-FAST/unipie).

## Diffs

`diff_glyphs` compares two glyphs of the same width pixel by pixel. It accepts `Glyph` objects or `.hex` bitmaps:

``` python
from unifont_utils.operations import diff_glyphs

marks = diff_glyphs(before, after)
```

The result has one mark per pixel:

| Mark | Meaning |
| --- | --- |
| `0` | `0` in both glyphs |
| `1` | `1` in both glyphs |
| `+` | `1` only in the second glyph (added) |
| `-` | `1` only in the first glyph (removed) |

`print_diff` shows the glyph before the change, the diff and the glyph after the change side by side in the terminal, with added pixels in green and removed pixels in red:

``` python
from unifont_utils import print_diff

print_diff(before, after)
```

The example below replaces the walk radical "辶" at the lower left of "過" with "⻎":

![print_diff](../assets/images/print_diff.svg)

Like `print_glyph`, `print_diff` accepts `color_scheme` and `console`. To compare the code points added, removed and changed between two `.hex` files, see [Batch operations](operations.md#comparing-glyph-sets).
