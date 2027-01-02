# Glyph generators

`unifont_utils.generators` ports GNU Unifont's algorithmic glyph generators to Python, producing bitmaps identical to GNU Unifont 18.0.01. The upstream programs are distributed under GPL-2.0-or-later; their original authors are credited in the module docstring.

``` python
from unifont_utils.generators import braille_glyphs, code_point_glyph, fill_ranges, kinya_glyphs
```

## Code point boxes

`code_point_glyph` generates a 16×16 placeholder box displaying the code point in inverse hexadecimal digits, matching `unihexgen`. Code points in the Basic Multilingual Plane appear as two rows of two digits, while supplementary-plane code points appear as two rows of three digits:

``` python
box = code_point_glyph("E000")
```

`fill_ranges` generates placeholder boxes for every code point across one or more inclusive ranges, matching `unihexfill`. Overlapping or adjacent intervals are merged automatically and surrogate code points (`U+D800`–`U+DFFF`) are skipped, so each valid code point is generated once:

``` python
boxes = fill_ranges([("E000", "E0FF"), ("F0000", "F00FF")])
```

You can also load range definitions from a `unihexfill` text file with [`read_ranges`](formats.md#data-tables).

## Braille

`braille_glyphs` generates all 256 8×16 Braille patterns from `U+2800` to `U+28FF`, matching `hexbraille`. Unraised dot positions are marked with single-pixel guide dots:

``` python
braille = braille_glyphs()
```

## Kinya syllables

`kinya_glyphs` generates all 3,696 Kinya syllable glyphs in the CSUR private-use area (`U+F0000`–`U+F0E6F`), matching `hexkinya`:

``` python
kinya = kinya_glyphs()
```

On the command line, these generators correspond to `generate filler`, `generate braille`, and `generate kinya`; see [Command line](cli.md#generate).
