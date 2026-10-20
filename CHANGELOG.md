# Changelog

## [0.8.0] - 2026-10-20

### Added

- `unifont_utils.operations`: merge sets (later sets win, as in GNU hexmerge), select
  ranges and Hangul syllables (no final consonant, or KS X 1001), count glyphs by page
  and block, diff glyph sets, rotate glyphs, draw combining circles and serialize
  glyphs column by column (unihexpose).
- `unifont_utils.generators`: code point boxes (unihexgen/unihexfill), Braille
  (hexbraille) and Kinya (hexkinya) glyphs, matching GNU Unifont 18.0.01.
- `unifont_utils.formats`: BDF and GNU hexdraw text interchange, TrueType and CFF
  OpenType export with combining offsets and zero-width nonprinting glyphs (fontTools
  is a new dependency), per-glyph images, plane overviews and `.hex` file checks.
- Commands: `hex check/merge/subset/stats/diff/rotate/circles/hangul`,
  `convert font export/import-bdf/hex2text/text2hex/columns/images/overview` and
  `generate filler/braille/kinya`.
- `unifont_t`, `unifont_t_sample` and `unifont_csur` download variants.
- `print_glyph` and `print_diff` accept a Rich `console` to print to.
- Chinese and English documentation, moved from the former `unifont_utils_doc`
  repository into `docs/` and rewritten for the current API.

### Changed

- Reorganize the package into the core model (`Glyph`, `GlyphSet`, `ColorScheme`,
  patterns), feature modules (`operations`, `generators`, `formats`, `downloader`,
  `display`) and the `unifont_utils.cli` command package. Only the core model,
  `print_glyph`, `print_diff` and `UnifontDownloader` are exported from
  `unifont_utils`; page conversion moved to `unifont_utils.formats` and `diff_glyphs`
  to `unifont_utils.operations`.
- A `Glyph` always has an 8x16 or 16x16 bitmap; create one with `Glyph(code_point,
  hex_str)`, `Glyph.from_data` or `Glyph.parse`. `str(glyph)` is its `.hex` record.
- Glyph images are read and written with `formats.load_glyph_image` and
  `formats.save_glyph_image` instead of `Glyph.load_img`, `Glyph.init_from_img` and
  `Glyph.save_img`. Glyphs no longer store a color scheme; pass it when rendering.
- `ColorScheme` is an enum of the four schemes. Leaving the scheme out when reading an
  image detects it, replacing the `color_auto_detect` and `--auto_detect` switches.
- `GlyphSet` iterates in code point order without `sort_glyphs`, compares by content,
  accepts glyphs in its constructor and adds `get`, `set_glyph` and `copy`. Equivalent
  code point spellings share one key, and `.hex` records must have a complete bitmap.
- `Converter.to_img_data` takes only the `.hex` digits; the size follows their length.
- `print_glyph` is a function, and both it and `print_diff` take a `color_scheme`.
- Command options have one spelling each (`--path`, `--code_point`, `--hex`,
  `--format`, `--color_scheme`), errors are reported without tracebacks, and
  `--version` replaces the `info` command.
- Downloads are decompressed in memory and written only after they succeed.
- Remove redundant type checks, read-only wrappers and duplicated tests.

### Removed

- `Validator`; use `unifont_utils.base.normalize_code_point`, `format_code_point` and
  `normalize_hex`.
- `Glyph.update_data_at_index`, `Glyph.auto_detect_color_scheme`, `Glyph + Glyph`,
  `GlyphSet.get_glyph` (use `glyphs[code_point]`), `GlyphSet.glyphs`,
  `GlyphSet.init_glyphs`, `GlyphSet.get_glyphs`, `GlyphSet.save_unicode_page` (use
  `formats.save_page_image`) and the `GlyphSet` item assignment, deletion and `+`
  operators.
- The Textual editor, now the independent UniPie project, with the `edit` command,
  `GlyphEditor`, `GlyphReplacer` and the Textual dependency.

## [Unreleased]
