# Font formats

[`GlyphSet`](glyph_set.md#reading-and-writing-hex-files) handles `.hex` files directly, and image exports live in [Images and pages](images.md). Everything else, including `.hex` diagnostics, BDF, GNU hexdraw text, TrueType/OpenType fonts, and auxiliary text tables, is in `unifont_utils.formats`.

## Checking `.hex` files

`check_hex_file` scans an entire `.hex` file and returns a list of problem descriptions, or `[]` when the file is clean. It catches malformed lines, duplicate code points (citing the first line where the code point appeared), and records that fall out of ascending code point order:

``` python
from unifont_utils.formats import check_hex_file

for issue in check_hex_file("unifont.hex"):
    print(issue)  # e.g. "Line 3: U+0041 is out of order."
```

By default only standard 8- and 16-pixel widths pass validation; set `extended=True` to allow 4-, 12-, and 20-pixel glyphs as well.

## BDF bitmap fonts

BDF is the plain-text bitmap font format used by the X Window System. `save_bdf_file` and `to_bdf` output ISO 10646-1 BDF 2.1 fonts using Unifont's 16-pixel vertical cell (14 pixels above the baseline, 2 below):

``` python
from unifont_utils.formats import from_bdf, load_bdf_file, save_bdf_file, to_bdf

save_bdf_file(glyphs, "unifont.bdf", family="Unifont")
text = to_bdf(glyphs)

glyphs = load_bdf_file("unifont.bdf")
fragment = from_bdf(text)
```

When importing BDF data with `load_bdf_file` or `from_bdf`:

- Each glyph's advance width (`DWIDTH`) must be 4, 8, 12, 16, or 20 pixels, and its bounding box (`BBX`) placed at its offsets must fit within the 16-row cell; anything else raises `ValueError` rather than clipping or scaling.
- Per the BDF 2.1 specification, bitmap rows for 4-, 12-, and 20-pixel glyphs are right-padded with zero bits to whole bytes on export and unpacked back on import.
- Unencoded glyphs (`ENCODING -1`) have no Unicode code point and are skipped.
- `load_bdf_file` streams from disk and requires a complete BDF font (`STARTFONT`, `ENDFONT`, and a `CHARS` total matching all character records including unencoded ones), whereas `from_bdf` parses a string and also accepts standalone `STARTCHAR ... ENDCHAR` fragments.

## GNU hexdraw text

GNU `hexdraw` represents set and unset pixels as `#` and `-` so you can edit glyphs in any plain-text editor:

``` text
0041:	--------
	--------
	--------
	--------
	---##---
	…
```

Each entry starts with `codepoint:` followed by 16 tab-indented rows (the first row sharing the line with the code point) and a trailing blank line. All five widths (4, 8, 12, 16, and 20 pixels) round-trip cleanly:

``` python
from pathlib import Path

from unifont_utils.formats import from_hexdraw, to_hexdraw

Path("unifont.txt").write_text(to_hexdraw(glyphs), encoding="utf-8")
glyphs = from_hexdraw(Path("unifont.txt").read_text(encoding="utf-8"))
```

`from_hexdraw` raises `ValueError` if an entry does not have 16 rows, mixes row widths, or contains characters other than `#` and `-`.

## TrueType and OpenType

`save_opentype` builds a TrueType (`ttf`, the default) or CFF OpenType (`otf`) vector font with [fontTools](https://fonttools.readthedocs.io/). Lit pixels become crisp rectangular contours (consecutive rows sharing identical horizontal runs merge into taller rectangles), scaled to a 1024-unit em square at 64 units per pixel, with a 14-pixel ascender and a 2-pixel descender:

``` python
from unifont_utils.formats import read_combining, save_opentype

save_opentype(glyphs, "unifont.ttf")
save_opentype(
    glyphs,
    "unifont.otf",
    family="Unifont Sample",
    font_format="otf",
    combining=read_combining("combining.txt"),
    nonprinting=["00AD", "200B"],
)
```

- Passing a `combining` offset map shifts combining glyph outlines horizontally by their pixel offsets and sets their advance width to `0`.
- Code points listed in `nonprinting` also get an advance width of `0`.
- No GPOS anchors, embedded bitmap strikes, or outline smoothing are generated.

!!! warning
    An OpenType file can hold at most 65,535 glyphs (65,534 alongside `.notdef`). Passing a larger `GlyphSet` raises `ValueError`; slice out a subset first with [`select_range`](operations.md#selecting-subsets) or a similar helper.

## Data tables

GNU Unifont and Unicode ship auxiliary metadata as plain-text tables. `unifont_utils.formats` includes parsers for all three common formats:

| Function | File | Line syntax and comments | Return value |
| --- | --- | --- | --- |
| `read_combining` | GNU Unifont `combining.txt` | `codepoint:offset` per line, `#` comments | `{code_point: int_offset}` |
| `read_blocks` | Unicode `Blocks.txt` | `start..end; name` per line, `#` comments | `[(start, end, name)]` |
| `read_ranges` | `unihexfill` range file | Single code point or `start end` per line, `;` comments | `[(start, end)]` |

Invalid syntax or inverted ranges raise a `ValueError` naming the file and line number.
