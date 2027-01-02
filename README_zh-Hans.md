# Unifont Utils

[![License: GPL v3](https://img.shields.io/badge/License-GPL%20v3-blue.svg)](https://www.gnu.org/licenses/gpl-3.0)

[![CI](https://github.com/SkyEye-FAST/unifont_utils/actions/workflows/ci.yml/badge.svg)](https://github.com/SkyEye-FAST/unifont_utils/actions/workflows/ci.yml)
[![PyPI - Version](https://img.shields.io/pypi/v/unifont_utils)](https://pypi.org/project/unifont-utils/) [![GitHub Release](https://img.shields.io/github/v/release/SkyEye-FAST/unifont_utils)](https://github.com/SkyEye-FAST/unifont_utils/releases)

- **[English](README.md) | [简体中文](README_zh-Hans.md) | [繁體中文](README_zh-Hant.md)**

此项目提供用于处理 GNU Unifont 字体的 Python 库与命令行工具。

> [!NOTE]
> JavaScript 和 TypeScript 请使用 [unifont-utils-js](https://github.com/SkyEye-FAST/unifont-utils-js)。

**完整教程与说明请见 [Read the Docs 上的文档](https://unifont-utils.readthedocs.io/latest/)。**

## 安装

请使用下面的命令从 PyPI 安装 Unifont Utils：

``` shell
pip install unifont-utils
```

## 快速开始

读取 GNU Unifont 的 `.hex` 文件，查看或修改字形并保存：

```python
from unifont_utils import Glyph, GlyphSet, print_glyph

glyphs = GlyphSet.load_hex_file("unifont.hex")
glyph = glyphs["0041"]
print(glyph.hex_str, glyph.width, glyph.unicode_name)
print_glyph(glyph)

glyphs.set_glyph(Glyph("E000", "00" * 16))
glyphs.save_hex_file("edited.hex")
```

本包按功能划分为以下模块：

| 模块 | 内容 |
| --- | --- |
| `unifont_utils` | 核心类与终端打印：`Glyph`、`GlyphSet`、`ColorScheme`、图案类、`print_glyph`、`print_diff` |
| `unifont_utils.operations` | 合并、范围与谚文提取、统计、差异比较、旋转、组合字符圆圈 |
| `unifont_utils.generators` | 与 GNU Unifont 官方程序输出一致的码位方框、盲文与 Kinya 字形生成 |
| `unifont_utils.formats` | 单字形与 `unihex2bmp` 码位页图片、BDF、GNU hexdraw 文本、TrueType/CFF OpenType、`.hex` 检查 |
| `unifont_utils.downloader` | 下载 Unifont 官方发布的 `.hex` 文件 |
| `unifont_utils.cli` | 命令行工具 `unifont-utils` |

```python
from unifont_utils.formats import save_opentype, save_page_image
from unifont_utils.operations import select_range

latin = select_range(glyphs, "0020", "007E")
save_page_image(glyphs, "4E", "page.png")
save_opentype(latin, "latin.otf", font_format="otf")
```

交互式终端字形编辑器已拆分为独立的 **[UniPie](https://github.com/SkyEye-FAST/unipie)**（`unipie`）项目。

## 命令行

```shell
unifont-utils --help
unifont-utils download  # 下载官方最新发布版
unifont-utils hex query --path unifont.hex --code_point 0041 --pure
unifont-utils hex merge base.hex overrides.hex --output merged.hex
unifont-utils hex subset --path merged.hex --start 0020 --end 007E --output latin.hex
unifont-utils convert page hex2img --path unifont.hex --page 4E --output page.png
unifont-utils convert font export --path latin.hex --format otf --output latin.otf
unifont-utils generate filler --range E000 E0FF --output filler.hex
```

`hex` 命令组用于查询、增删改、检查和批量处理 `.hex` 文件。`convert` 命令组处理单字图片、`unihex2bmp` 码位页、BDF、hexdraw 文本与 OpenType 字体。`generate` 命令组按算法生成占位方框、盲文和 Kinya 字形。

## 开发

项目使用 [uv](https://docs.astral.sh/uv/) 管理锁定环境，并使用 Ruff 检查与格式化代码：

```shell
uv sync --locked
uv run --locked pytest
uv run --locked ruff check .
uv run --locked ruff format --check .
```

文档源文件位于 `docs` 目录，简体中文、繁体中文与英文页面分别位于 `docs/zh-Hans`、`docs/zh-Hant` 和 `docs/en`。在本地预览三种语言的文档：

```shell
uv sync --locked --group docs
uv run --locked mkdocs serve
```

## 协议

本项目在 [GPL v3 协议](LICENSE)下发布。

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

## 反馈

遇到的问题和功能建议等可以提出议题（Issue）。

欢迎创建拉取请求（Pull request）。
