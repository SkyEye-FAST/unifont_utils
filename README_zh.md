# Unifont Utils

[![License: GPL v3](https://img.shields.io/badge/License-GPL%20v3-blue.svg)](https://www.gnu.org/licenses/gpl-3.0)

[![CI](https://github.com/SkyEye-FAST/unifont_utils/actions/workflows/ci.yml/badge.svg)](https://github.com/SkyEye-FAST/unifont_utils/actions/workflows/ci.yml)
![PyPI - Version](https://img.shields.io/pypi/v/unifont_utils) ![GitHub Release](https://img.shields.io/github/v/release/SkyEye-FAST/unifont_utils)

- **[English](README.md) | [中文](README_zh.md)**

此项目提供一系列用于处理GNU Unifont字体的工具。

**更多信息请见[Read the Docs上的文档](https://unifont-utils.readthedocs.io/zh-cn/latest/)。**

## 安装

请使用下面的命令从PyPI安装Unifont Utils：

``` shell
pip install unifont-utils
```

## 快速开始

读取GNU Unifont的`.hex`文件，编辑字形后保存：

```python
from unifont_utils import Glyph, GlyphSet, print_glyph

glyphs = GlyphSet.load_hex_file("unifont.hex")
glyph = glyphs["0041"]
print(glyph.hex_str, glyph.width, glyph.unicode_name)
print_glyph(glyph)

glyphs.set_glyph(Glyph("E000", "00" * 16))
glyphs.save_hex_file("edited.hex")
```

本包按层次组织：

| 模块 | 内容 |
| --- | --- |
| `unifont_utils` | 核心模型：`Glyph`、`GlyphSet`、`ColorScheme`、图案、`print_glyph`、`print_diff` |
| `unifont_utils.operations` | 合并、范围与谚文提取、统计、差异比较、旋转、组合字符圆圈 |
| `unifont_utils.generators` | 与GNU Unifont程序一致的码位方框、盲文与Kinya字形 |
| `unifont_utils.formats` | 字形与码位页图像、BDF、GNU hexdraw文本、TrueType/CFF OpenType、`.hex`检查 |
| `unifont_utils.downloader` | 下载Unifont官方版本 |
| `unifont_utils.cli` | `unifont-utils`命令 |

```python
from unifont_utils.formats import save_opentype, save_page_image
from unifont_utils.operations import select_range

latin = select_range(glyphs, "0020", "007E")
save_page_image(glyphs, "4E", "page.png")
save_opentype(latin, "latin.otf", font_format="otf")
```

交互式终端编辑由独立的**UniPie**（`unipie`）项目提供。

## 命令行

```shell
unifont-utils --help
unifont-utils download  # 官网最新版本
unifont-utils hex query --path unifont.hex --code_point 0041 --pure
unifont-utils hex merge base.hex overrides.hex --output merged.hex
unifont-utils hex subset --path merged.hex --start 0020 --end 007E --output latin.hex
unifont-utils convert page hex2img --path unifont.hex --page 4E --output page.png
unifont-utils convert font export --path latin.hex --format otf --output latin.otf
unifont-utils generate filler --range E000 E0FF --output filler.hex
```

`hex`命令组用于查询、编辑、检查和批量处理`.hex`文件；`convert`命令组处理图像、unihex2bmp码位页、BDF、hexdraw文本与OpenType字体；`generate`命令组按算法生成字形。

## 开发

项目使用[uv](https://docs.astral.sh/uv/)管理锁定环境，并使用Ruff检查与格式化代码：

```shell
uv sync --locked
uv run --locked pytest
uv run --locked ruff check .
uv run --locked ruff format --check .
```

文档位于`docs`目录，中文和英文页面分别在`docs/zh`与`docs/en`中。在本地预览两种语言的文档：

```shell
uv sync --locked --group docs
uv run --locked mkdocs serve
```

## 协议

本项目在[GPL v3协议](LICENSE)下发布。

``` text
    Unifont Utils
    Copyright (C) 2024-2026 SkyEye_FAST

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
