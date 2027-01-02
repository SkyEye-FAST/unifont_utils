# Glyph sets

A `GlyphSet` holds glyphs keyed by normalized code point and always iterates over them in numeric code point order.

## Creating a glyph set

``` python
from unifont_utils import Glyph, GlyphSet

glyphs = GlyphSet()  # Empty set
glyphs = GlyphSet([Glyph("0041", "0" * 32), ("4E00", "0" * 64)])
```

The constructor accepts `Glyph` objects and `(code_point, hex_str)` tuples. A code point that occurs twice raises a `ValueError`.

## Reading and writing `.hex` files

``` python
glyphs = GlyphSet.load_hex_file("unifont.hex")
glyphs.save_hex_file("output.hex")
```

- Blank lines are ignored when reading. By default only standard 8x16 and 16x16 glyphs are accepted; pass `extended=True` to also accept 4x16, 12x16 and 20x16 glyphs. A malformed line or a repeated code point raises a `ValueError` that names the file and line.
- Files are saved sorted by code point, in UTF-8 with `\n` line endings.

To check a file without loading it, use [`check_hex_file`](formats.md#checking-hex-files), which lists every problem instead of stopping at the first one.

## Looking up glyphs

``` python
glyph = glyphs["0041"]  # Or glyphs[0x41], glyphs["41"]
glyph = glyphs.get("0042")  # None when missing
"0041" in glyphs  # True
len(glyphs)
glyphs.code_points  # ["0041", "4E00"]

for glyph in glyphs:
    print(glyph.label)
```

Different spellings of a code point, such as `"41"`, `"0041"`, `"000041"` and `0x41`, are the same key. Looking up a missing code point with `[]` raises a `KeyError`.

`iter_range(start, end)` and `count_range(start, end)` query inclusive code point ranges with binary search over the sorted keys, and `mapping` returns a read-only mapping view of the set.

## Changing glyphs

| Method | Code point exists | Code point missing |
| --- | --- | --- |
| `add_glyph(glyph)` | Raises `ValueError` | Adds |
| `update_glyph(glyph)` | Replaces | Raises `KeyError` |
| `set_glyph(glyph)` | Replaces | Adds |
| `remove_glyph(code_point)` | Removes and returns the glyph | Raises `KeyError` |

All of them accept a `Glyph` or a `(code_point, hex_str)` tuple:

``` python
glyphs.add_glyph(("0042", "0" * 32))
glyphs.update_glyph(Glyph("0042", "F" * 32))
glyphs.set_glyph(("0043", "0" * 32))
removed = glyphs.remove_glyph("0043")
```

A glyph set stores the glyph objects themselves, so changing a glyph taken from a set changes the set. Use `copy()` for an independent copy:

``` python
backup = glyphs.copy()
```

Glyph sets are equal when they contain equal glyphs. For merging, selecting ranges and other operations, see [Batch operations](operations.md).
