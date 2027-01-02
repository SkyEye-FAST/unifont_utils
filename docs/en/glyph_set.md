# Glyph sets

`GlyphSet` manages a collection of glyphs indexed by normalized code point. Iteration and file output always run in ascending numeric code point order.

## Creating a glyph set

Call `GlyphSet()` with no arguments for an empty collection, or pass an iterable of `Glyph` objects and `(code_point, hex_str)` pairs:

``` python
from unifont_utils import Glyph, GlyphSet

empty_set = GlyphSet()
glyphs = GlyphSet([Glyph("0041", "0" * 32), ("4E00", "0" * 64)])
```

!!! note
    If the input contains duplicate code points (including equivalent spellings like `"41"` and `0x41`), `GlyphSet` raises `ValueError` instead of silently overwriting earlier entries.

## Reading and writing `.hex` files

Use `load_hex_file` to read a `.hex` font from disk and `save_hex_file` to write one out:

``` python
glyphs = GlyphSet.load_hex_file("unifont.hex")
glyphs.save_hex_file("output.hex")
```

- `load_hex_file` skips blank lines. By default (`extended=False`), it accepts only standard 8×16 and 16×16 glyphs so truncated lines are caught immediately; pass `extended=True` when reading files that use 4×16, 12×16, or 20×16 widths.
- Malformed lines or duplicate code points raise a `ValueError` that includes the file path and line number.
- `save_hex_file` writes records sorted by code point in UTF-8 with `\n` line endings, committing the target file atomically.

!!! tip
    If you want to audit a `.hex` file without stopping on the first bad line, run [`check_hex_file`](formats.md#checking-hex-files) to collect every issue at once.

## Looking up and iterating over glyphs

`GlyphSet` supports standard Python container operations:

``` python
glyph = glyphs["0041"]  # Also accepts glyphs[0x41] or glyphs["41"]
maybe = glyphs.get("0042")  # Returns None when missing
"0041" in glyphs  # True
len(glyphs)  # Number of glyphs
glyphs.code_points  # Sorted keys, e.g. ["0041", "4E00"]

for glyph in glyphs:
    print(glyph.label)
```

Equivalent code point forms (`"41"`, `"0041"`, `"000041"`, and `0x41`) all normalize to the same key. Indexing with `glyphs[code_point]` raises `KeyError` when the code point is absent.

To loop over or count an inclusive code point interval without scanning the whole font, call `iter_range(start, end)` or `count_range(start, end)`:

``` python
for glyph in glyphs.iter_range("4E00", "9FFF"):
    ...

cjk_count = glyphs.count_range("4E00", "9FFF")
```

`glyphs.mapping` returns a read-only mapping view keyed by normalized code point string.

## Adding, updating, and removing glyphs

Four mutation methods let you pick how existing code points should be handled:

| Method | When code point exists | When code point is missing |
| --- | --- | --- |
| `add_glyph(glyph)` | Raises `ValueError` | Adds the glyph |
| `update_glyph(glyph)` | Replaces the glyph | Raises `KeyError` |
| `set_glyph(glyph)` | Replaces the glyph | Adds the glyph |
| `remove_glyph(code_point)` | Removes and returns the `Glyph` | Raises `KeyError` |

The three write methods accept either a `Glyph` instance or a `(code_point, hex_str)` tuple:

``` python
glyphs.add_glyph(("0042", "0" * 32))
glyphs.update_glyph(Glyph("0042", "F" * 32))
glyphs.set_glyph(("0043", "0" * 32))
removed = glyphs.remove_glyph("0043")
```

!!! warning
    A `GlyphSet` holds direct references to its `Glyph` objects. Mutating a `Glyph` you looked up in the set changes it inside the set as well.

    Call `copy()` when you want an independent clone of the set and every glyph inside it:

    ``` python
    backup = glyphs.copy()
    ```

Two `GlyphSet` instances compare equal when they contain identical glyphs for the same code points. For merging sets, extracting subsets, and comparing two sets, see [Batch operations](operations.md).
