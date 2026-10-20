# Glyph generators

`unifont_utils.generators` ports the GNU Unifont programs that draw glyphs by algorithm, and matches the output of GNU Unifont 18.0.01. The original programs are released under GPL-2.0-or-later; their authors are credited in the module docstring.

``` python
from unifont_utils.generators import braille_glyphs, code_point_glyph, fill_ranges, kinya_glyphs
```

## Code point boxes

`code_point_glyph` draws a 16x16 box showing the code point in inverse hexadecimal digits, as `unihexgen` does. Code points in the Basic Multilingual Plane are shown as two rows of two digits; other code points as two rows of three digits:

``` python
box = code_point_glyph("E000")
```

`fill_ranges` draws a box for every code point of inclusive ranges, as `unihexfill` does; overlapping ranges are drawn once:

``` python
boxes = fill_ranges([("E000", "E0FF"), ("F0000", "F00FF")])
```

[`read_ranges`](formats.md#data-tables) reads ranges from a `unihexfill` range file.

## Braille

`braille_glyphs` draws the 256 Braille patterns U+2800 to U+28FF, as `hexbraille` does. Dots that are not raised are marked with small dots:

``` python
braille = braille_glyphs()
```

## Kinya

`kinya_glyphs` draws the 3696 Kinya syllables of the CSUR, U+F0000 to U+F0E6F, as `hexkinya` does:

``` python
kinya = kinya_glyphs()
```

On the command line, use `generate filler`, `generate braille` and `generate kinya`; see [Command line](cli.md#generate).
