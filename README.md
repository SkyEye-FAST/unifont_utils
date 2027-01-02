# Unifont Utils

[![License: GPL v3](https://img.shields.io/badge/License-GPL%20v3-blue.svg)](https://www.gnu.org/licenses/gpl-3.0)

[![CI](https://github.com/SkyEye-FAST/unifont_utils/actions/workflows/ci.yml/badge.svg)](https://github.com/SkyEye-FAST/unifont_utils/actions/workflows/ci.yml)
[![PyPI - Version](https://img.shields.io/pypi/v/unifont_utils)](https://pypi.org/project/unifont-utils/) [![GitHub Release](https://img.shields.io/github/v/release/SkyEye-FAST/unifont_utils)](https://github.com/SkyEye-FAST/unifont_utils/releases)

- **[English](README.md) | [简体中文](README_zh-Hans.md) | [繁體中文](README_zh-Hant.md)**

This project provides a Python library and CLI for working with GNU Unifont.

> [!NOTE]
> For JavaScript and TypeScript, use [unifont-utils-js](https://github.com/SkyEye-FAST/unifont-utils-js).

**See the documentation on [Read the Docs](https://unifont-utils.readthedocs.io/latest/en/) for the full guide.**

## Installation

Install the package from PyPI with `pip`:

``` shell
pip install unifont-utils
```

## Quick start

Load a GNU Unifont `.hex` file, inspect or edit a glyph, and save the result:

```python
from unifont_utils import Glyph, GlyphSet, print_glyph

glyphs = GlyphSet.load_hex_file("unifont.hex")
glyph = glyphs["0041"]
print(glyph.hex_str, glyph.width, glyph.unicode_name)
print_glyph(glyph)

glyphs.set_glyph(Glyph("E000", "00" * 16))
glyphs.save_hex_file("edited.hex")
```

The package is split into focused modules:

| Module | Contents |
| --- | --- |
| `unifont_utils` | Core types and terminal display: `Glyph`, `GlyphSet`, `ColorScheme`, patterns, `print_glyph`, `print_diff` |
| `unifont_utils.operations` | Merging, range and Hangul selection, statistics, set diffs, rotation, combining circles |
| `unifont_utils.generators` | Code point boxes, Braille, and Kinya glyphs matching the official GNU Unifont generators |
| `unifont_utils.formats` | Glyph and `unihex2bmp` page images, BDF, GNU hexdraw text, TrueType/CFF OpenType, `.hex` checks |
| `unifont_utils.downloader` | Downloading official Unifont `.hex` releases |
| `unifont_utils.cli` | The `unifont-utils` CLI |

```python
from unifont_utils.formats import save_opentype, save_page_image
from unifont_utils.operations import select_range

latin = select_range(glyphs, "0020", "007E")
save_page_image(glyphs, "4E", "page.png")
save_opentype(latin, "latin.otf", font_format="otf")
```

Interactive terminal glyph editing lives in the separate **[UniPie](https://github.com/SkyEye-FAST/unipie)** (`unipie`) project.

## Command line

```shell
unifont-utils --help
unifont-utils download  # Latest official release
unifont-utils hex query --path unifont.hex --code_point 0041 --pure
unifont-utils hex merge base.hex overrides.hex --output merged.hex
unifont-utils hex subset --path merged.hex --start 0020 --end 007E --output latin.hex
unifont-utils convert page hex2img --path unifont.hex --page 4E --output page.png
unifont-utils convert font export --path latin.hex --format otf --output latin.otf
unifont-utils generate filler --range E000 E0FF --output filler.hex
```

`hex` queries, edits, validates, and batch-processes `.hex` files. `convert` handles single-glyph and `unihex2bmp` page images, BDF, hexdraw text, and OpenType fonts. `generate` builds algorithmic placeholder, Braille, and Kinya glyphs.

## Development

The repository uses [uv](https://docs.astral.sh/uv/) for locked environments and Ruff for linting and formatting:

```shell
uv sync --locked
uv run --locked pytest
uv run --locked ruff check .
uv run --locked ruff format --check .
```

Documentation sources live in `docs/`: Simplified Chinese in `docs/zh-Hans`, Traditional Chinese in `docs/zh-Hant`, and English in `docs/en`. To preview all three editions locally:

```shell
uv sync --locked --group docs
uv run --locked mkdocs serve
```

## License

The project is released under the [GPL v3 License](LICENSE).

``` text
    Unifont Utils
    Copyright (C) 2024-2027 SkyEye_FAST

    This program is free software: you can redistribute it and/or modify
    it under the terms of the GNU General Public License as published by
    the Free Software Foundation, either version 3 of the License, or
    (at your option) any later version.

    This program is distributed in the hope that it will be useful,
    but WITHOUT ANY WARRANTY; without even the implied warranty of
    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
    GNU General Public License for more details.

    You should have received a copy of the GNU General Public License
    along with this program.  If not, see <https://www.gnu.org/licenses/>.
```

## Feedback

Feel free to open an issue for bug reports or feature suggestions.

Pull requests are welcome.
