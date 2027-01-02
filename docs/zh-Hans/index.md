# 开始

Unifont Utils 是一款与 [GNU Unifont](https://unifoundry.com/unifont/) 相关的 Python 库，同时提供同名的命令行工具 `unifont-utils`，便于在 Python 工作流与终端中处理 Unifont 字库。

它可以读写 Unifont 的 `.hex` 文件，查看或修改字形，完成比较与批量处理，也可以直接下载官方发布的字库文件。同时支持在 `.hex` 与图片、BDF 之间转换，并支持 hexdraw 文本与 TrueType/OpenType 字体。

- GitHub 仓库：<https://github.com/SkyEye-FAST/unifont_utils>
- PyPI 项目：<https://pypi.org/project/unifont-utils/>

[![Documentation Status](https://readthedocs.org/projects/unifont-utils/badge/?version=latest)](https://unifont-utils.readthedocs.io/latest/?badge=latest)
[![CI](https://github.com/SkyEye-FAST/unifont_utils/actions/workflows/ci.yml/badge.svg)](https://github.com/SkyEye-FAST/unifont_utils/actions/workflows/ci.yml)
[![PyPI - Version](https://img.shields.io/pypi/v/unifont_utils)](https://pypi.org/project/unifont-utils/)
[![GitHub Release](https://img.shields.io/github/v/release/SkyEye-FAST/unifont_utils)](https://github.com/SkyEye-FAST/unifont_utils/releases)

本项目不以还原 GNU 官方的 [Unifoundry Unifont Utilities (UUU)](https://unifoundry.com/unifont/unifont-utilities.html) 为目的，但尽可能覆盖了其中的常用功能，并提供更多额外工具。其中码位方框、盲文与 Kinya 字形生成，以及兼容 `unihex2bmp` 的码位页图片等功能，输出均与官方程序逐像素一致。

## 快速上手

读取 `.hex` 文件，查看字形信息，写入新字形并保存：

``` python
from unifont_utils import Glyph, GlyphSet, print_glyph

glyphs = GlyphSet.load_hex_file("unifont.hex")
glyph = glyphs["5B57"]
print(glyph.unicode_name)  # CJK UNIFIED IDEOGRAPH-5B57
print_glyph(glyph)

glyphs.set_glyph(Glyph("E000", "00" * 16))
glyphs.save_hex_file("edited.hex")
```

## 模块结构

Unifont Utils 按功能划分为以下几个模块：

| 模块 | 内容 | 文档 |
| --- | --- | --- |
| `unifont_utils` | 核心类与终端打印：`Glyph`、`GlyphSet`、`ColorScheme`、图案类、`print_glyph`、`print_diff` | [字形](glyph.md)、[字形集](glyph_set.md)、[配色方案](color_scheme.md)、[图案与差异](patterns.md) |
| `unifont_utils.operations` | 合并、范围与谚文提取、统计、差异比较、旋转、组合字符圆圈等批量操作 | [批量操作](operations.md) |
| `unifont_utils.generators` | 按规则生成码位方框、盲文与 Kinya 字形 | [字形生成](generators.md) |
| `unifont_utils.formats` | 图片、码位页、BDF、hexdraw 文本、OpenType 字体、`.hex` 文件检查与数据表读取 | [图像与码位页](images.md)、[字体格式](formats.md) |
| `unifont_utils.downloader` | 下载官方发布的 `.hex` 文件 | [下载器](downloader.md) |
| `unifont_utils.cli` | 命令行工具 `unifont-utils` | [命令行工具](cli.md) |

!!! tip
    交互式终端字形编辑器已拆分为独立的 [UniPie](https://github.com/SkyEye-FAST/unipie)（`unipie`）项目。如果需要在终端中直接用键盘或鼠标编辑字形，可以安装 `unipie` 配合使用。
