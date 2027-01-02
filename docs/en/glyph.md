# Glyphs

## The `.hex` format

Each line of a GNU Unifont `.hex` file is one glyph: a code point and a hexadecimal bitmap separated by a colon. For example, the Latin letter "A" (U+0041):

``` text
0041:0000000018242442427E424242420000
```

Glyphs are 16 pixels high and 8 or 16 pixels wide. The bitmap lists the rows from top to bottom, and each hexadecimal digit holds four pixels with the most significant bit on the left, so 8-pixel glyphs have 32 digits and 16-pixel glyphs have 64. The bitmap above unpacks to:

``` text
00 00000000 --------
00 00000000 --------
00 00000000 --------
00 00000000 --------
18 00011000 ---##---
24 00100100 --#--#--
24 00100100 --#--#--
42 01000010 -#----#-
42 01000010 -#----#-
7E 01111110 -######-
42 01000010 -#----#-
42 01000010 -#----#-
42 01000010 -#----#-
42 01000010 -#----#-
00 00000000 --------
00 00000000 --------
```

## Creating a `Glyph`

A `Glyph` holds a code point and its bitmap. The code point is a hexadecimal string (in either case, without the "U+" prefix) or an integer, and the bitmap is 16 pixels high with a supported width of 4, 8, 12, 16 or 20 pixels (16, 32, 48, 64 or 80 hexadecimal digits; GNU Unifont's standard widths are 8 and 16):

``` python
from unifont_utils import Glyph

glyph = Glyph("5B57", "020001007FFE400280041FE0004000800100FFFE010001000100010005000200")
glyph = Glyph(0x5B57, "020001007FFE400280041FE0004000800100FFFE010001000100010005000200")
```

!!! warning
    String code points are always hexadecimal: `Glyph("23383", ...)` is U+23383, not decimal 23383.

A `ValueError` is raised for code points outside U+0000 to U+10FFFF and for bitmaps of the wrong length or with non-hexadecimal characters.

Glyphs can also be created from a list of pixels or from a line of a `.hex` file:

``` python
glyph = Glyph.from_data("0041", [0] * 128)  # 8x16: 128 pixels
glyph = Glyph.parse("0041:0000000018242442427E424242420000")
```

`Glyph.init_from_hex(code_point, hex_str)` is equivalent to `Glyph(code_point, hex_str)`.

## Reading glyph information

| Attribute | Description | Example |
| --- | --- | --- |
| `code_point` | Normalized code point: four digits in the Basic Multilingual Plane, six elsewhere | `"5B57"`, `"01F600"` |
| `label` | Code point with "U+" and no unneeded zeroes | `"U+5B57"`, `"U+1F600"` |
| `character` | Character of the code point | `"字"` |
| `unicode_name` | Unicode character name, or an empty string for unnamed code points | `"CJK UNIFIED IDEOGRAPH-5B57"` |
| `hex_str` | Uppercase `.hex` bitmap | `"0200…0200"` |
| `width` | Width: 8 or 16 | `16` |
| `data` | Pixels as `0` and `1`, row by row from the top-left corner | `[0, 0, 0, 0, 0, 0, 1, …]` |

`str(glyph)` returns the glyph's line in a `.hex` file, such as `"5B57:0200…0200"`. Glyphs are equal when their code points and bitmaps are equal.

## Editing the bitmap

`data` returns a new list every time, so changing the list does not change the glyph. Assign the list back to update the bitmap, or assign to `hex_str` directly:

``` python
data = glyph.data
data[0] = 1  # Set the top-left pixel
glyph.data = data

glyph.hex_str = "00" * 32
```

There must be 128 (8x16) or 256 (16x16) pixels; otherwise a `ValueError` is raised.

`copy()` returns an independent copy. The code point of a glyph cannot be changed.

## Printing in the terminal

`print_glyph` draws a glyph in the terminal with [Rich](https://rich.readthedocs.io/). The terminal must support ANSI escape sequences; on Windows, use a modern terminal such as Windows Terminal.

``` python
from unifont_utils import print_glyph

print_glyph(glyph)
```

![print_glyph](../assets/images/print_glyph.svg)

`show_hex` and `show_bits` print the hexadecimal digits and bits of each row before it:

``` python
print_glyph(glyph, show_hex=True, show_bits=True)
```

![print_glyph with row data](../assets/images/print_glyph_rows.svg)

`color_scheme` selects the colors, `black_and_white` (black on white) by default. Transparency shows the terminal's own background. See [Color schemes](color_scheme.md).

``` python
print_glyph(glyph, color_scheme="inverted_black_and_white")
```

![Inverted colors](../assets/images/print_glyph_inverted.svg)

To send the output elsewhere, for example to record it as SVG, pass a Rich `Console` as `console`.

## Images

Conversion between glyphs and images is provided by `unifont_utils.formats`; see [Images and pages](images.md).
