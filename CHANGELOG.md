# Changelog

## [Unreleased]

## [0.9.1] - 2027-01-02

### Added

- Traditional Chinese (`zh-Hant`) documentation (`docs/zh-Hant/`) and `README_zh-Hant.md`.
- `SURROGATES` constant in `unifont_utils.base`.

### Changed

- `Glyph` raises `ValueError` for surrogates (`U+D800`–`U+DFFF`), including those read from `.hex`, BDF, hexdraw and page image files. `fill_ranges` skips surrogates.
- Migrate the Simplified Chinese documentation locale from `zh` to `zh-Hans` (`docs/zh-Hans/`, `README_zh-Hans.md`) and rewrite the Simplified Chinese and English documentation.
- Omit GitHub alert blocks from the PyPI package description at build time.

## [0.9.0] - 2027-01-02

### Added

- Support for Python 3.15 (Python 3.11–3.15 test matrix and locked dependencies updated to Pillow 13.0, fontTools 4.69, Rich 15.0 and Ruff 0.17).
- Extended glyph widths of 4, 12 and 20 pixels (height 16) in `Glyph`, `normalize_hex`, `patterns`, `hexdraw`, single-glyph images, BDF (with byte-aligned rows and adaptive `FONTBOUNDINGBOX`), OpenType (TTF/CFF OTF), terminal display, `column_hex`, `GlyphSet.load_hex_file(..., extended=True)`, `check_hex_file(..., extended=True)` and CLI `--extended`.
- `GlyphSet.iter_range`, `GlyphSet.count_range` (binary search on sorted keys) and the read-only `GlyphSet.mapping` view.
- `ColorScheme.opaque` property and PNG color-scheme metadata (`unifont-utils:color_scheme`) written by `save_glyph_image` and honored by `load_glyph_image` when `color_scheme` is omitted.
- `STANDARD_WIDTHS` and `SUPPORTED_WIDTHS` constants in `unifont_utils.base`.

### Changed

- `Glyph`, `Glyph.from_data`, `Glyph.parse` and `normalize_hex` now accept 4-, 8-, 12-, 16- and 20-pixel widths (16/32/48/64/80 hex digits; 64/128/192/256/320 pixels). To avoid ambiguity with truncated `.hex` files, `GlyphSet.load_hex_file`, `check_hex_file`, `UnifontDownloader` and CLI `.hex` commands remain restricted to 8- and 16-pixel widths by default unless `extended=True` / `--extended` is passed.
- Fixed-cell operations explicitly reject unsupported widths before writing output: page images require 8 or 16 pixels on the target page, plane overviews and `rotate_glyph` accept up to 16 pixels (rejecting 20), and `add_combining_circles` requires 8 or 16 pixels for glyphs receiving a circle.
- `Pattern` supports widths from 3 to 20 pixels and heights from 3 to 16 pixels.
- `ColorScheme` now inherits from `enum.StrEnum`.
- Atomic file commits (`os.replace` with symlink/mode preservation when overwriting; `os.link` with exclusive-create fallback when overwriting is forbidden) for `.hex`, `.bdf`, downloaded files and CLI text outputs.
- Stream BDF files line by line in `load_bdf_file` and `save_bdf_file`, merge identical consecutive horizontal pixel runs in OpenType export, optimize plane overview rendering, bitmask pattern matching, `diff_glyph_sets`, `page_counts`, `rotate_glyph` and `fill_ranges`, and defer heavy imports (`PIL`, `requests`, `rich`, `fontTools`) for faster startup.

### Fixed

- Reject incomplete or mismatched BDF bitmaps and missing `ENDCHAR` before overwriting `.hex` output (#1), validate complete BDF structure (`STARTFONT`, `CHARS`, `ENDFONT`, glyph count including `ENCODING -1`) in `load_bdf_file`, and reject malformed BDF properties, negative `BBX` dimensions and invalid bitmap rows.
- Validate downloaded archives and `.hex` records with compressed/decompressed size limits before committing, prevent concurrent overwrites when `force=False`, validate positive finite `timeout`, reject directory destinations before downloading and handle invalid `Content-Length` headers.
- Reject exact pixel-count mismatches (such as 125–127 or 253–255 pixels) in `Glyph.from_data` and `Glyph.data`, reject non-hex/prefixed/boolean/float inputs in `code_point_value`, `Converter` and `_normalize_page`, reject `width=0` in `Pattern`, and reject reversed ranges (`start > end`) in `select_range`, `coverage`, `fill_ranges`, `read_blocks` and `read_ranges`.
- Preserve opaque colors when saving transparent page color schemes as BMP, check image dimensions before converting to RGBA, separate ASCII CFF font names from Unicode `name` table entries in `save_opentype` (fixing non-ASCII family names in CFF OTF), and replace Pillow 14 deprecated `Image.getdata()` calls.

### Removed

- Support for EOL Python 3.10 (`requires-python` is now `>=3.11,<4.0`).

## [0.8.0] - 2026-10-20

### Added

- `unifont_utils.operations`: merge sets (later sets win, as in GNU hexmerge), select ranges and Hangul syllables (no final consonant, or KS X 1001), count glyphs by page and block, diff glyph sets, rotate glyphs, draw combining circles and serialize glyphs column by column (unihexpose).
- `unifont_utils.generators`: code point boxes (unihexgen/unihexfill), Braille (hexbraille) and Kinya (hexkinya) glyphs, matching GNU Unifont 18.0.01.
- `unifont_utils.formats`: BDF and GNU hexdraw text interchange, TrueType and CFF OpenType export with combining offsets and zero-width nonprinting glyphs (fontTools is a new dependency), per-glyph images, plane overviews and `.hex` file checks.
- Commands: `hex check/merge/subset/stats/diff/rotate/circles/hangul`, `convert font export/import-bdf/hex2text/text2hex/columns/images/overview` and `generate filler/braille/kinya`.
- `unifont_t`, `unifont_t_sample` and `unifont_csur` download variants.
- `print_glyph` and `print_diff` accept a Rich `console` to print to.
- Chinese and English documentation, moved from the former `unifont_utils_doc` repository into `docs/` and rewritten for the current API.

### Changed

- Reorganize the package into the core model (`Glyph`, `GlyphSet`, `ColorScheme`, patterns), feature modules (`operations`, `generators`, `formats`, `downloader`, `display`) and the `unifont_utils.cli` command package. Only the core model, `print_glyph`, `print_diff` and `UnifontDownloader` are exported from `unifont_utils`; page conversion moved to `unifont_utils.formats` and `diff_glyphs` to `unifont_utils.operations`.
- A `Glyph` always has an 8x16 or 16x16 bitmap; create one with `Glyph(code_point, hex_str)`, `Glyph.from_data` or `Glyph.parse`. `str(glyph)` is its `.hex` record.
- Glyph images are read and written with `formats.load_glyph_image` and `formats.save_glyph_image` instead of `Glyph.load_img`, `Glyph.init_from_img` and `Glyph.save_img`. Glyphs no longer store a color scheme; pass it when rendering.
- `ColorScheme` is an enum of the four schemes. Leaving the scheme out when reading an image detects it, replacing the `color_auto_detect` and `--auto_detect` switches.
- `GlyphSet` iterates in code point order without `sort_glyphs`, compares by content, accepts glyphs in its constructor and adds `get`, `set_glyph` and `copy`. Equivalent code point spellings share one key, and `.hex` records must have a complete bitmap.
- `Converter.to_img_data` takes only the `.hex` digits; the size follows their length.
- `print_glyph` is a function, and both it and `print_diff` take a `color_scheme`.
- Command options have one spelling each (`--path`, `--code_point`, `--hex`, `--format`, `--color_scheme`), errors are reported without tracebacks, and `--version` replaces the `info` command.
- Downloads are decompressed in memory and written only after they succeed.
- Remove redundant type checks, read-only wrappers and duplicated tests.

### Removed

- `Validator`; use `unifont_utils.base.normalize_code_point`, `format_code_point` and `normalize_hex`.
- `Glyph.update_data_at_index`, `Glyph.auto_detect_color_scheme`, `Glyph + Glyph`, `GlyphSet.get_glyph` (use `glyphs[code_point]`), `GlyphSet.glyphs`, `GlyphSet.init_glyphs`, `GlyphSet.get_glyphs`, `GlyphSet.save_unicode_page` (use `formats.save_page_image`) and the `GlyphSet` item assignment, deletion and `+` operators.
- The Textual editor, now the independent UniPie project, with the `edit` command, `GlyphEditor`, `GlyphReplacer` and the Textual dependency.
