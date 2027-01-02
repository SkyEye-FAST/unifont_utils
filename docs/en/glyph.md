# Glyphs

## The `.hex` format

In a GNU Unifont `.hex` file, each line stores one glyph as a Unicode code point and a hexadecimal bitmap separated by a colon. Here is the entry for Latin capital letter "A" (U+0041):

``` text
0041:0000000018242442427E424242420000
```

Every Unifont glyph is 16 pixels tall, and official Unifont releases use widths of 8 or 16 pixels. Rows run from top to bottom, with four horizontal pixels packed into each hexadecimal digit (most significant bit on the left). That gives 32 hex digits for an 8×16 glyph and 64 hex digits for a 16×16 glyph.

Unpacked row by row, the bitmap for "A" looks like this:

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

Alongside standard 8- and 16-pixel widths, Unifont Utils also supports extended widths of 4, 12, and 20 pixels at the same 16-pixel height (16, 48, and 80 hex digits).

## Creating a `Glyph`

A `Glyph` stores a single code point and its bitmap. Pass the code point and `.hex` bitmap string to the constructor:

``` python
from unifont_utils import Glyph

hex_string = "020001007FFE400280041FE0004000800100FFFE010001000100010005000200"
glyph = Glyph("5B57", hex_string)
glyph = Glyph(0x5B57, hex_string)
glyph = Glyph(23383, hex_string)
```

`Glyph.init_from_hex(code_point, hex_str)` is kept as an alias for `Glyph(code_point, hex_str)`.

!!! warning
    Code points must be `str` or `int` values between `U+0000` and `U+10FFFF` (excluding `U+D800`–`U+DFFF` surrogates), or `Glyph` raises `ValueError`.

    String code points are **always parsed as hexadecimal** (case-insensitive, without a `U+` prefix). Watch out for decimal numbers passed as strings: `Glyph("23383", ...)` means `U+23383`, whereas decimal `23383` is `U+5B57`.

    Bitmaps must contain 16, 32, 48, 64, or 80 hexadecimal digits; any other length or non-hex character raises `ValueError`.

You can also build a glyph from a flat sequence of `0` and `1` pixels with `from_data`, or parse a full `codepoint:bitmap` line from a `.hex` file with `parse`:

``` python
glyph = Glyph.from_data("0041", [0] * 128)  # 8x16 = 128 pixels
glyph = Glyph.parse("0041:0000000018242442427E424242420000")
```

!!! note
    `Glyph.parse` defaults to `extended=True` and accepts all five widths. Pass `extended=False` if you want to reject anything outside standard 8- and 16-pixel Unifont widths.

## Inspecting a glyph

`Glyph` attributes expose metadata about both the character and its bitmap:

| Attribute | Description | Example |
| --- | --- | --- |
| `code_point` | Normalized uppercase hex code point: 4 digits in the BMP, 6 in supplementary planes | `"5B57"`, `"01F600"` |
| `label` | `U+` code point label without extra leading zeroes | `"U+5B57"`, `"U+1F600"` |
| `character` | Python single-character string for the code point | `"字"` |
| `unicode_name` | Official Unicode character name, or `""` when unnamed | `"CJK UNIFIED IDEOGRAPH-5B57"` |
| `hex_str` | Uppercase `.hex` bitmap string | `"0200…0200"` |
| `width` | Width in pixels: `4`, `8`, `12`, `16`, or `20` | `16` |
| `data` | Row-major list of `0` and `1` pixels starting at the top-left corner | `[0, 0, 0, 0, 0, 0, 1, …]` |

`str(glyph)` formats the glyph as a `.hex` file record such as `"5B57:0200…0200"`. Two `Glyph` instances compare equal when they have the same code point and bitmap.

## Updating the bitmap

Reading `glyph.data` allocates a fresh list every time, so mutating that list in place leaves the glyph untouched. Assign the modified list back to `glyph.data` to save your edits, or assign a new bitmap string to `glyph.hex_str`:

``` python
data = glyph.data
data[0] = 1  # Turn on the top-left pixel
glyph.data = data

glyph.hex_str = "00" * 32
```

!!! note
    A pixel sequence assigned to `glyph.data` must have 64 (4×16), 128 (8×16), 192 (12×16), 256 (16×16), or 320 (20×16) elements; any other length raises `ValueError`.

A glyph's `code_point` cannot be changed after creation. Call `glyph.copy()` whenever you need an independent copy that you can edit without affecting the original.

## Previewing in the terminal

`print_glyph` renders a glyph right in your terminal so you can check pixel shapes without exporting image files first.

Terminal rendering uses [Rich](https://rich.readthedocs.io/) and requires ANSI escape sequence support. On Windows, run it inside Windows Terminal or WSL rather than the legacy Win32 console host.

``` python
from unifont_utils import print_glyph

print_glyph(glyph)
```

![print_glyph](../assets/images/print_glyph.svg)

Set `show_hex=True` and `show_bits=True` to print each row's hexadecimal digits and binary bits alongside the drawing:

``` python
print_glyph(glyph, show_hex=True, show_bits=True)
```

![print_glyph with row data](../assets/images/print_glyph_rows.svg)

By default `print_glyph` draws black pixels on a white background (`black_and_white`). Pass `color_scheme` to pick another [color scheme](color_scheme.md); because terminals have no alpha channel, transparent backgrounds simply let the terminal's own background color show through:

``` python
print_glyph(glyph, color_scheme="inverted_black_and_white")
```

![Inverted colors](../assets/images/print_glyph_inverted.svg)

If you want to capture the output or export it as an SVG, pass your own Rich `Console` instance via the `console` keyword argument.

## Working with images

Functions for reading and saving glyph image files live in `unifont_utils.formats`; see [Images and pages](images.md).
