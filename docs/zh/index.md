# 开始

Unifont Utils是一个处理[GNU Unifont](https://unifoundry.com/unifont/)的Python库，也提供同名的命令行工具`unifont-utils`。它可以读写Unifont的`.hex`文件，编辑、比较和批量处理字形，在`.hex`与图片、BDF、TrueType/OpenType等格式之间转换，还能下载官方发布的字体文件。

- GitHub仓库：<https://github.com/SkyEye-FAST/unifont_utils>
- PyPI项目：<https://pypi.org/project/unifont-utils/>

[![Documentation Status](https://readthedocs.org/projects/unifont-utils/badge/?version=latest)](https://unifont-utils.readthedocs.io/zh-cn/latest/?badge=latest)
[![CI](https://github.com/SkyEye-FAST/unifont_utils/actions/workflows/ci.yml/badge.svg)](https://github.com/SkyEye-FAST/unifont_utils/actions/workflows/ci.yml)
![PyPI - Version](https://img.shields.io/pypi/v/unifont_utils)

本项目不以复刻GNU官方的[Unifoundry Unifont Utilities](https://unifoundry.com/unifont/unifont-utilities.html)为目的，但会尽量覆盖其功能。部分功能（例如码位方框、盲文与Kinya字形生成，以及unihex2bmp码位页图片）与官方程序的输出逐像素一致。

## 快速上手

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

| 模块 | 内容 | 文档 |
| --- | --- | --- |
| `unifont_utils` | 核心模型：`Glyph`、`GlyphSet`、`ColorScheme`、图案，以及`print_glyph`、`print_diff` | [字形](glyph.md)、[字形集](glyph_set.md)、[配色方案](color_scheme.md)、[图案与差异](patterns.md) |
| `unifont_utils.operations` | 合并、提取、统计、差异比较、旋转等批量操作 | [批量操作](operations.md) |
| `unifont_utils.generators` | 按算法生成字形 | [字形生成](generators.md) |
| `unifont_utils.formats` | 图片、码位页、BDF、hexdraw文本、OpenType等格式 | [图像与码位页](images.md)、[字体格式](formats.md) |
| `unifont_utils.downloader` | 下载官方发布的`.hex`文件 | [下载器](downloader.md) |
| `unifont_utils.cli` | `unifont-utils`命令 | [命令行工具](cli.md) |

交互式的终端字形编辑器已拆分为独立的[UniPie](https://github.com/SkyEye-FAST/unipie)项目。
