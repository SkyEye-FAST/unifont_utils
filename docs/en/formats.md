# Font formats

`unifont_utils.formats` handles formats other than `.hex`. [`GlyphSet`](glyph_set.md#reading-and-writing-hex-files) reads and writes `.hex` files itself, and image formats are covered in [Images and pages](images.md).

## Checking `.hex` files

`check_hex_file` checks a `.hex` file and returns a list of every problem, or an empty list. It reports malformed lines, repeated code points and lines out of ascending code point order:

``` python
from unifont_utils.formats import check_hex_file

for issue in check_hex_file("unifont.hex"):
    print(issue)  # For example "Line 3: U+0041 is out of order."
```

## BDF

BDF is the bitmap font format of the X Window System. `to_bdf` produces a BDF 2.1 font encoded in ISO 10646 with Unifont's cell: 16 pixels high, 14 above the baseline and 2 below.

``` python
from unifont_utils.formats import load_bdf_file, save_bdf_file, to_bdf

save_bdf_file(glyphs, "unifont.bdf", family="Unifont")
text = to_bdf(glyphs)
glyphs = load_bdf_file("unifont.bdf")
```

When reading BDF with `load_bdf_file` or `from_bdf`, each glyph's bounding box is placed in a 4x16, 8x16, 12x16, 16x16 or 20x16 cell at its offsets. The advance width (`DWIDTH`) must be 4, 8, 12, 16 or 20 and the bounding box must fit in the cell; otherwise a `ValueError` is raised instead of scaling or clipping. Rows for 4-, 12- and 20-pixel widths are right-padded to whole bytes in BDF. Glyphs with `ENCODING -1` have no code point and are skipped. `load_bdf_file` also checks that the file is complete (`STARTFONT`, `CHARS` matching the total glyph records including unencoded ones, and `ENDFONT`), while `from_bdf` accepts fragments as well.

## GNU hexdraw text

hexdraw text draws every glyph with `#` and `-` for editing in a text editor:

``` text
0041:	--------
	--------
	--------
	--------
	---##---
	…
```

Each glyph starts with `codepoint:` followed by 16 tab-indented rows of pixels, the first on the same line, and glyphs are separated by a blank line.

``` python
from pathlib import Path

from unifont_utils.formats import from_hexdraw, to_hexdraw

Path("unifont.txt").write_text(to_hexdraw(glyphs), encoding="utf-8")
glyphs = from_hexdraw(Path("unifont.txt").read_text(encoding="utf-8"))
```

`from_hexdraw` raises a `ValueError` for glyphs with other than 16 rows, rows of different widths or other characters.

## TrueType and OpenType

`save_opentype` uses [fontTools](https://fonttools.readthedocs.io/) to produce a TrueType (`ttf`) or CFF OpenType (`otf`) font. Every pixel is drawn as a square outline, with 1024 units per em, 64 units per pixel, a 14-pixel ascender and a 2-pixel descender.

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

- `combining` maps combining code points to horizontal offsets in pixels; those glyphs are shifted by their offsets and have zero advance width.
- Code points in `nonprinting` have zero advance width.
- No anchors, bitmap strikes or smoothing are generated.
- OpenType fonts hold at most 65535 glyphs, 65534 besides `.notdef`. Larger sets raise a `ValueError`; select a subset first, for example with [`select_range`](operations.md#selecting).

## Data tables

GNU Unifont and Unicode describe some data in plain-text tables, which `formats` can read:

| Function | File | Format | Result |
| --- | --- | --- | --- |
| `read_combining` | GNU Unifont `combining.txt` | `codepoint:offset` per line, `#` comments | `{code point: offset}` |
| `read_blocks` | Unicode `Blocks.txt` | `start..end; name` per line, `#` comments | `[(start, end, name)]` |
| `read_ranges` | `unihexfill` range file | A code point or `start end` per line, `;` comments | `[(start, end)]` |

Malformed lines raise a `ValueError` that names the file and line.
