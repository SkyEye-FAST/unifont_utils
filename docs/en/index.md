# Home

Unifont Utils is a Python library for working with [GNU Unifont](https://unifoundry.com/unifont/), with a command-line tool of the same name, `unifont-utils`. It reads and writes Unifont `.hex` files; edits, compares and batch-processes glyphs; converts between `.hex` and images, BDF and TrueType/OpenType; and downloads official releases.

- GitHub repository: <https://github.com/SkyEye-FAST/unifont_utils>
- PyPI project: <https://pypi.org/project/unifont-utils/>

[![Documentation Status](https://readthedocs.org/projects/unifont-utils/badge/?version=latest)](https://unifont-utils.readthedocs.io/en/latest/?badge=latest)
[![CI](https://github.com/SkyEye-FAST/unifont_utils/actions/workflows/ci.yml/badge.svg)](https://github.com/SkyEye-FAST/unifont_utils/actions/workflows/ci.yml)
![PyPI - Version](https://img.shields.io/pypi/v/unifont_utils)

The project does not aim to replicate GNU's [Unifoundry Unifont Utilities](https://unifoundry.com/unifont/unifont-utilities.html), but it covers much of their functionality. Some features, such as the code point box, Braille and Kinya generators and unihex2bmp page images, match the output of the GNU programs pixel for pixel.

## Quick start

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

| Module | Contents | Guide |
| --- | --- | --- |
| `unifont_utils` | Core model: `Glyph`, `GlyphSet`, `ColorScheme`, patterns, `print_glyph` and `print_diff` | [Glyphs](glyph.md), [Glyph sets](glyph_set.md), [Color schemes](color_scheme.md), [Patterns and diffs](patterns.md) |
| `unifont_utils.operations` | Merging, selection, statistics, diffs, rotation and other batch operations | [Batch operations](operations.md) |
| `unifont_utils.generators` | Glyphs drawn by algorithm | [Glyph generators](generators.md) |
| `unifont_utils.formats` | Images, pages, BDF, hexdraw text, OpenType and other formats | [Images and pages](images.md), [Font formats](formats.md) |
| `unifont_utils.downloader` | Downloading official `.hex` releases | [Downloader](downloader.md) |
| `unifont_utils.cli` | The `unifont-utils` command | [Command line](cli.md) |

The interactive terminal glyph editor is the separate [UniPie](https://github.com/SkyEye-FAST/unipie) project.
