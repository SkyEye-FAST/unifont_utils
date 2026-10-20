# Changelog

## [Unreleased]

- Extract the Textual editor into the independent UniPie project. Remove the
  `edit` CLI group, `GlyphEditor` / `GlyphReplacer` exports, and Textual dependency.
  Use UniPie for interactive editing; the core Python API and noninteractive CLI
  continue to handle glyphs, conversion, downloads, and `.hex` operations.
