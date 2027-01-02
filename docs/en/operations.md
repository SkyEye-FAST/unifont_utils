# Batch operations

`unifont_utils.operations` processes glyph sets in bulk. Unless noted otherwise, these functions return new glyph sets or glyphs and leave their arguments unchanged.

``` python
from unifont_utils.operations import merge_glyph_sets, select_range
```

## Merging

`merge_glyph_sets` merges sets in order; for a code point in several sets, the later glyph wins, as in GNU `hexmerge`:

``` python
merged = merge_glyph_sets(base, overrides)
```

## Selecting

`select_range` copies the glyphs of an inclusive range:

``` python
latin = select_range(glyphs, "0020", "007E")
```

`select_hangul` copies Hangul syllables (U+AC00 to U+D7A3): by default the 399 syllables without a final consonant, or with `ksx=True` the 2350 syllables of KS X 1001:

``` python
from unifont_utils.operations import select_hangul

no_final = select_hangul(glyphs)
ksx1001 = select_hangul(glyphs, ksx=True)
```

## Statistics

`page_counts` counts the glyphs in each 256-code-point page, keyed by page number:

``` python
from unifont_utils.operations import page_counts

page_counts(glyphs)  # {0: 256, 1: 256, ...}
```

`coverage` counts the glyphs in each block. Blocks are `(start, end, name)` tuples, which [`read_blocks`](formats.md#data-tables) reads from Unicode's `Blocks.txt`:

``` python
from unifont_utils.formats import read_blocks
from unifont_utils.operations import coverage

for block in coverage(glyphs, read_blocks("Blocks.txt")):
    print(block["name"], block["defined"], block["total"])
```

Each result is a dictionary with `name`, `start`, `end`, `defined` (glyphs present) and `total` (block size).

## Comparing glyph sets

`diff_glyph_sets` lists the code points added, removed and changed between two sets:

``` python
from unifont_utils.operations import diff_glyph_sets

diff_glyph_sets(before, after)
# {"added": ["E000"], "removed": [], "changed": ["0041"]}
```

For `diff_glyphs`, which compares two glyphs pixel by pixel, see [Patterns and diffs](patterns.md#diffs).

## Transformations

`rotate_glyph` rotates a glyph clockwise by quarter turns and always returns a 16x16 glyph. Glyphs narrower than 16 pixels (4, 8 or 12) are first centered in a 16-pixel-wide cell; 20-pixel glyphs raise a `ValueError`. `quarter_turns=0` only centers them:

``` python
from unifont_utils.operations import rotate_glyph

rotated = rotate_glyph(glyph)  # 90 degrees clockwise
upside_down = rotate_glyph(glyph, 2)
counterclockwise = rotate_glyph(glyph, -1)
```

`add_combining_circles` draws GNU Unifont's dashed circle on combining glyphs. `offsets` maps combining code points to their horizontal offsets in pixels, as in GNU Unifont's `combining.txt`, which [`read_combining`](formats.md#data-tables) reads. Code points in `nonprinting` get no circle:

``` python
from unifont_utils.formats import read_combining
from unifont_utils.operations import add_combining_circles

circled = add_combining_circles(glyphs, read_combining("combining.txt"), nonprinting=["034F"])
```

`column_hex` serializes a glyph column by column for display controllers, as GNU `unihexpose` does: the top eight rows first, then the bottom eight, one byte per column with the top pixel in the most significant bit. The result is not a row-major `.hex` bitmap:

``` python
from unifont_utils.operations import column_hex

column_hex(glyph)
```
