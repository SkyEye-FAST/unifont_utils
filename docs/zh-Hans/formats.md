# 字体格式

`.hex` 文件本身由 [`GlyphSet`](glyph_set.md#读写-hex-文件) 读写，图片与码位页相关函数见[图像与码位页](images.md)。其余格式转换、文件检查与纯文本数据表读取均位于 `unifont_utils.formats` 模块。

## `.hex` 文件检查

`check_hex_file` 用于检查整份 `.hex` 文件并返回所有问题的列表，文件无误时返回空列表。它会报告格式错误的行、重复的码位（含首次出现的行号），以及未按码位升序排列的行：

``` python
from unifont_utils.formats import check_hex_file

for issue in check_hex_file("unifont.hex"):
    print(issue)  # 例如 "Line 3: U+0041 is out of order."
```

默认情况下只允许 8 和 16 像素标准字宽。如果文件中含有 4、12 或 20 像素宽的字形，请传入 `extended=True`。

## BDF 位图字体

BDF 是 X Window System 使用的纯文本位图字体格式。`save_bdf_file` 和 `to_bdf` 用于生成 ISO 10646-1 编码的 BDF 2.1 字体，字形高度固定为 16 像素（基线以上 14 像素、基线以下 2 像素）：

``` python
from unifont_utils.formats import from_bdf, load_bdf_file, save_bdf_file, to_bdf

save_bdf_file(glyphs, "unifont.bdf", family="Unifont")
text = to_bdf(glyphs)

glyphs = load_bdf_file("unifont.bdf")
fragment = from_bdf(text)
```

读取 BDF 时（`load_bdf_file` 或 `from_bdf`），按以下规则还原字形：

- 字形的前进宽度（`DWIDTH`）必须为 4、8、12、16 或 20 像素，且边界框（`BBX`）按偏移放入后不能超出 16 行单元格，否则会抛出 `ValueError` 异常，不会裁剪或缩放。
- 按照 BDF 2.1 规范，4、12 和 20 像素宽的位图行在 BDF 文件中向右补零至整字节，读取时会自动去除填充位。
- `ENCODING -1` 的未编码字形没有对应码位，读取时会自动跳过。
- `load_bdf_file` 要求文件结构完整（必须包含 `STARTFONT`、`ENDFONT`，且 `CHARS` 数量与含未编码字形在内的总记录数一致）。`from_bdf` 则同时支持完整 BDF 文本和单独的字形片段。

## GNU hexdraw 文本

hexdraw 文本用 `#` 和 `-` 画出每个字形，便于直接在文本编辑器里查看和修改：

``` text
0041:	--------
	--------
	--------
	--------
	---##---
	…
```

每个字形以 `码位:` 开头，后接 16 行以制表符缩进的像素（第一行与码位在同一行），字形之间用空行分隔。五种字宽（4、8、12、16 和 20 像素）均支持读写：

``` python
from pathlib import Path

from unifont_utils.formats import from_hexdraw, to_hexdraw

Path("unifont.txt").write_text(to_hexdraw(glyphs), encoding="utf-8")
glyphs = from_hexdraw(Path("unifont.txt").read_text(encoding="utf-8"))
```

如果字形不足或超过 16 行、各行宽度不一致，或者包含 `#` 和 `-` 以外的字符，`from_hexdraw` 会抛出 `ValueError` 异常。

## TrueType 与 OpenType

`save_opentype` 通过 [fontTools](https://fonttools.readthedocs.io/) 生成 TrueType（`ttf`，默认）或 CFF OpenType（`otf`）矢量字体。每个点亮像素绘制为方形轮廓（相邻行中左右端点相同的连续段会合并为一个纵向矩形），em 为 1024 单位，每像素 64 单位，上伸部 14 像素、下伸部 2 像素：

``` python
from unifont_utils.formats import read_combining, save_opentype

save_opentype(glyphs, "unifont.ttf")
save_opentype(
    glyphs,
    "unifont.otf",
    family="Unifont Sample",
    font_format="otf",
    combining=read_combining("combining.txt"),
    nonprinting=["00AD", "200B"],
)
```

- `combining` 传入组合字符及其水平像素偏移量后，对应轮廓会按偏移平移，且前进宽度设为 `0`。
- `nonprinting` 所列码位的前进宽度同样设为 `0`。
- 导出的字体不生成 GPOS 锚点、内嵌位图或平滑曲线。

!!! warning
    单个 OpenType 字体最多容纳 65535 个字形，扣除必备的 `.notdef` 后最多写入 65534 个字形。字形数量超出上限时会抛出 `ValueError` 异常，请先用 [`select_range`](operations.md#提取子集) 等方法提取子集。

## 数据表

GNU Unifont 和 Unicode 使用纯文本表格记录辅助数据，`unifont_utils.formats` 提供了对应的读取函数：

| 函数 | 适用文件 | 行格式与注释 | 返回值 |
| --- | --- | --- | --- |
| `read_combining` | GNU Unifont 的 `combining.txt` | 每行 `码位:偏移`，`#` 后为注释 | `{码位: 整数偏移}` |
| `read_blocks` | Unicode 的 `Blocks.txt` | 每行 `起始..结束; 名称`，`#` 后为注释 | `[(起始, 结束, 名称)]` |
| `read_ranges` | `unihexfill` 的区间文件 | 每行一个码位或 `起始 结束`，`;` 后为注释 | `[(起始, 结束)]` |

文件内容格式有误时，函数会抛出包含文件名和行号的 `ValueError` 异常。
