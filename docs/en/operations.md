# Batch operations

`unifont_utils.operations` provides bulk functions for glyph sets and individual glyphs. Unless noted otherwise, every function returns a new `GlyphSet` or `Glyph` and leaves its inputs unmodified.

``` python
from unifont_utils.operations import merge_glyph_sets, select_range
```

## Merging glyph sets

`merge_glyph_sets` combines any number of glyph sets in argument order. When the same code point appears in more than one set, the later set wins, matching GNU `hexmerge`:

``` python
merged = merge_glyph_sets(base, overrides)
```

## Selecting subsets

`select_range` copies all glyphs within an inclusive code point range into a new `GlyphSet`:

``` python
latin = select_range(glyphs, "0020", "007E")
```

`select_hangul` extracts common Hangul syllable subsets from `U+AC00`–`U+D7A3`. By default it selects the 399 syllables without a final consonant; passing `ksx=True` selects the 2,350 syllables covered by KS X 1001:

``` python
from unifont_utils.operations import select_hangul

no_final = select_hangul(glyphs)
ksx1001 = select_hangul(glyphs, ksx=True)
```

## Statistics and coverage

`page_counts` tallies how many glyphs appear in each 256-code-point page, returning a dictionary keyed by integer page number:

``` python
from unifont_utils.operations import page_counts

page_counts(glyphs)  # {0: 256, 1: 256, ...}
```

`coverage` counts defined glyphs across `(start, end, name)` character blocks, pairing directly with [`read_blocks`](formats.md#data-tables) for Unicode's `Blocks.txt`:

``` python
from unifont_utils.formats import read_blocks
from unifont_utils.operations import coverage

for block in coverage(glyphs, read_blocks("Blocks.txt")):
    print(block["name"], block["defined"], block["total"])
```

Each entry in the returned list is a dictionary containing `name`, `start`, `end`, `defined` (glyphs present in the set), and `total` (total code points in the block).

## Comparing glyph sets

`diff_glyph_sets` compares two glyph sets and lists the normalized code points added, removed, or modified between them:

``` python
from unifont_utils.operations import diff_glyph_sets

diff_glyph_sets(before, after)
# {"added": ["E000"], "removed": [], "changed": ["0041"]}
```

For pixel-by-pixel comparison of a single glyph pair with `diff_glyphs`, see [Patterns and diffs](patterns.md#comparing-glyphs).

## Transformations and column output

### Rotating glyphs

`rotate_glyph` rotates a glyph clockwise by 90-degree increments and always returns a 16×16 `Glyph`. Glyphs narrower than 16 pixels (4, 8, or 12 pixels wide) are horizontally centered inside a 16×16 cell first, and `quarter_turns=0` centers them without rotating. A 20-pixel glyph cannot fit inside 16×16 and raises `ValueError`:

``` python
from unifont_utils.operations import rotate_glyph

rotated = rotate_glyph(glyph)  # 90 degrees clockwise
upside_down = rotate_glyph(glyph, 2)  # 180 degrees
counterclockwise = rotate_glyph(glyph, -1)  # 90 degrees counterclockwise
```

### Combining character circles

`add_combining_circles` overlays GNU Unifont's dashed reference circle onto combining marks. `offsets` maps combining code points to horizontal pixel offsets (as read from GNU Unifont's `combining.txt` via [`read_combining`](formats.md#data-tables)). Code points listed in `nonprinting` (along with `U+1107F` and `U+1D1A0`, matching GNU Unifont) receive no circle:

``` python
from unifont_utils.formats import read_combining
from unifont_utils.operations import add_combining_circles

circled = add_combining_circles(glyphs, read_combining("combining.txt"), nonprinting=["034F"])
```

Target combining glyphs must use standard 8- or 16-pixel widths; encountering an extended width on a circled code point raises `ValueError`.

### Column-major serialization

`column_hex` packs a glyph column by column for dot-matrix display controllers, matching GNU `unihexpose`: the top eight rows across every column come first, followed by the bottom eight rows, with one byte per half-column and the topmost pixel in the most significant bit:

``` python
from unifont_utils.operations import column_hex

column_hex(glyph)
```

!!! note
    `column_hex` output is column-major hardware data rather than a row-major `.hex` bitmap, so do not pass it back to `Glyph`.
