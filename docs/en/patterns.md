# Patterns and diffs

## Pattern search and replacement

When revising a large font, you often want to swap out a recurring radical or stroke shape across many glyphs. `SearchPattern` and `ReplacePattern` let you find matching pixel arrangements and overwrite them in bulk.

### Preparing patterns

Both classes take row-major pixel values starting from the top-left corner:

- `SearchPattern` holds `0` and `1` values. Matching acts as a foreground mask: every `1` in the pattern must also be `1` in the glyph, while `0` positions are ignored.
- `ReplacePattern` holds `-1`, `0`, and `1` values. `0` and `1` overwrite the corresponding glyph pixels, and `-1` leaves the existing pixel untouched.

!!! note
    Pattern widths must be between 3 and 20 pixels, heights must be between 3 and 16 pixels, and `len(data)` must equal `width * height`; otherwise `ValueError` is raised.

#### Initializing from a list

Pass the pixel list and width to construct a pattern directly. Height is optional and defaults to `len(data) // width`:

``` python
from unifont_utils import ReplacePattern, SearchPattern

search = SearchPattern([1, 1, 1, 1, 0, 1, 1, 1, 1], 3)
replace = ReplacePattern([-1, 0, -1, 0, 1, 0, -1, 0, -1], 3, 3)
```

#### Loading from an image

If drawing in an image editor is easier than typing pixel arrays, load the pattern with `from_image`:

``` python
search = SearchPattern.from_image("search.png")
replace = ReplacePattern.from_image("replace.png")
```

Black maps to `1`, white maps to `0`, and transparent pixels map to `-1`.

!!! note
    Pattern images must use exact RGBA values: `(0, 0, 0, 255)` for black, `(255, 255, 255, 255)` for white, and `(0, 0, 0, 0)` for transparent. Any other color, or any transparent pixel inside a `SearchPattern` image, raises `ValueError`.

### Finding and replacing on a glyph

`Glyph` provides three methods for working with patterns.

`find_matches` returns the `(row, col)` top-left coordinates of every match, or `[]` if the pattern is wider than the glyph:

``` python
matches = glyph.find_matches(search)  # e.g. [(9, 0)]
```

`apply_pattern` stamps a `ReplacePattern` at a specific `(row, col)` position, raising `ValueError` if the pattern extends past the glyph's edges:

``` python
glyph.apply_pattern(9, 0, replace)
```

`replace` finds every match of `search` and writes a same-sized `replace` pattern at each one. Because all match coordinates are collected before any pixels change, newly written pixels cannot trigger extra cascading matches:

``` python
glyph.replace(search, replace)
```

!!! tip
    If a glyph has multiple matches and you want to step through them and pick which ones to apply, use the interactive pattern replacer in [UniPie](https://github.com/SkyEye-FAST/unipie).

## Comparing glyphs

### Computing pixel diffs

`diff_glyphs` in `unifont_utils.operations` compares two glyphs of equal width pixel by pixel. Each argument can be either a `Glyph` instance or a `.hex` bitmap string:

``` python
from unifont_utils.operations import diff_glyphs

marks = diff_glyphs(before, after)
```

Comparing two glyphs of different widths raises `ValueError`. The returned list has one string marker per pixel:

- `"0"`: unset (`0`) in both glyphs.
- `"1"`: set (`1`) in both glyphs.
- `"+"`: changed from `0` to `1` (added pixel).
- `"-"`: changed from `1` to `0` (removed pixel).

### Printing diffs in the terminal

`print_diff` draws the original glyph, the pixel diff, and the updated glyph side by side in the terminal, highlighting added pixels in green and removed pixels in red:

``` python
from unifont_utils import print_diff

print_diff(before, after)
```

The example below shows "過" (U+904E) after replacing the lower-left radical "辶" with "⻎":

![print_diff](../assets/images/print_diff.svg)

Like `print_glyph`, `print_diff` accepts `color_scheme` and `console`. To see which code points were added, removed, or modified across two `.hex` files, see [Batch operations](operations.md#comparing-glyph-sets).
