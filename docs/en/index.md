# Home

Unifont Utils is a Python library and `unifont-utils` command-line tool for working with [GNU Unifont](https://unifoundry.com/unifont/) in Python scripts and terminal workflows.

You can use it to read and write `.hex` font files, inspect, edit, diff, and batch-process glyphs, convert between `.hex` and images, BDF, hexdraw text, or TrueType/OpenType fonts, and download official Unifont releases.

- GitHub repository: <https://github.com/SkyEye-FAST/unifont_utils>
- PyPI package: <https://pypi.org/project/unifont-utils/>

[![Documentation Status](https://readthedocs.org/projects/unifont-utils/badge/?version=latest)](https://unifont-utils.readthedocs.io/latest/en/?badge=latest)
[![CI](https://github.com/SkyEye-FAST/unifont_utils/actions/workflows/ci.yml/badge.svg)](https://github.com/SkyEye-FAST/unifont_utils/actions/workflows/ci.yml)
[![PyPI - Version](https://img.shields.io/pypi/v/unifont_utils)](https://pypi.org/project/unifont-utils/)
[![GitHub Release](https://img.shields.io/github/v/release/SkyEye-FAST/unifont_utils)](https://github.com/SkyEye-FAST/unifont_utils/releases)

Unifont Utils does not try to clone GNU's [Unifoundry Unifont Utilities (UUU)](https://unifoundry.com/unifont/unifont-utilities.html) program for program, though it covers most of the same tasks and adds helpers suited to Python code. Where exact compatibility matters, such as code point placeholder boxes, Braille and Kinya glyph generation, and `unihex2bmp` page grids, the output matches the official GNU tools pixel for pixel.

## Quick start

Load a `.hex` file, inspect a glyph in the terminal, add or replace a code point, and write the result back out:

``` python
from unifont_utils import Glyph, GlyphSet, print_glyph

glyphs = GlyphSet.load_hex_file("unifont.hex")
glyph = glyphs["5B57"]
print(glyph.unicode_name)  # CJK UNIFIED IDEOGRAPH-5B57
print_glyph(glyph)

glyphs.set_glyph(Glyph("E000", "00" * 16))
glyphs.save_hex_file("edited.hex")
```

## Package layout

The library is split into focused modules:

| Module | Contents | Guide |
| --- | --- | --- |
| `unifont_utils` | Core types and terminal display: `Glyph`, `GlyphSet`, `ColorScheme`, pattern classes, `print_glyph`, `print_diff` | [Glyphs](glyph.md), [Glyph sets](glyph_set.md), [Color schemes](color_scheme.md), [Patterns and diffs](patterns.md) |
| `unifont_utils.operations` | Merging, range and Hangul selection, block coverage, set diffs, rotation, and combining circles | [Batch operations](operations.md) |
| `unifont_utils.generators` | Algorithmic generators for code point boxes, Braille, and Kinya glyphs | [Glyph generators](generators.md) |
| `unifont_utils.formats` | Images, `unihex2bmp` pages, BDF, hexdraw text, OpenType fonts, `.hex` diagnostics, and plain-text tables | [Images and pages](images.md), [Font formats](formats.md) |
| `unifont_utils.downloader` | Fetching official `.hex` builds from Unifoundry | [Downloader](downloader.md) |
| `unifont_utils.cli` | The `unifont-utils` CLI | [Command line](cli.md) |

!!! tip
    Interactive terminal editing lives in the separate [UniPie](https://github.com/SkyEye-FAST/unipie) (`unipie`) package. Install `unipie` alongside `unifont-utils` if you want to draw pixels with your keyboard or mouse in the terminal.
