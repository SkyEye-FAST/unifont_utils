# 字体格式

`unifont_utils.formats`负责`.hex`以外的格式。`.hex`文件本身由[`GlyphSet`](glyph_set.md#读写hex文件)读写，图片相关的格式参见[图像与码位页](images.md)。

## `.hex`文件检查

`check_hex_file`检查`.hex`文件，返回所有问题的列表；没有问题时返回空列表。它会报告格式错误的行、重复的码位，以及没有按码位升序排列的行：

``` python
from unifont_utils.formats import check_hex_file

for issue in check_hex_file("unifont.hex"):
    print(issue)  # 例如“Line 3: U+0041 is out of order.”
```

## BDF

BDF是X Window System使用的位图字体格式。`to_bdf`生成BDF 2.1字体，编码为ISO 10646，字形单元与Unifont相同：高16像素，基线以上14像素、以下2像素。

``` python
from unifont_utils.formats import load_bdf_file, save_bdf_file, to_bdf

save_bdf_file(glyphs, "unifont.bdf", family="Unifont")
text = to_bdf(glyphs)
glyphs = load_bdf_file("unifont.bdf")
```

读取BDF时（`load_bdf_file`或`from_bdf`），每个字形的边界框会按其偏移放进4x16、8x16、12x16、16x16或20x16的单元。字宽（`DWIDTH`）必须为4、8、12、16或20，边界框必须能放进单元，否则会抛出`ValueError`，不会缩放或裁剪。4、12和20宽字形的位图行在BDF中向右补零到整字节。`ENCODING -1`的字形没有码位，会被跳过。`load_bdf_file`还会校验文件是否完整（包含`STARTFONT`、`CHARS`及相符的记录总数，以及`ENDFONT`；计数包含未编码字形），而`from_bdf`也接受字形片段。

## GNU hexdraw文本

hexdraw文本用`#`和`-`画出每个字形，便于在文本编辑器中修改：

``` text
0041:	--------
	--------
	--------
	--------
	---##---
	…
```

每个字形以`码位:`开头，后接16行以制表符缩进的像素，第一行与码位在同一行，字形之间空一行。

``` python
from pathlib import Path

from unifont_utils.formats import from_hexdraw, to_hexdraw

Path("unifont.txt").write_text(to_hexdraw(glyphs), encoding="utf-8")
glyphs = from_hexdraw(Path("unifont.txt").read_text(encoding="utf-8"))
```

字形不足或超过16行、各行宽度不一致或包含其他字符时，`from_hexdraw`会抛出`ValueError`。

## TrueType与OpenType

`save_opentype`使用[fontTools](https://fonttools.readthedocs.io/)生成TrueType（`ttf`）或CFF OpenType（`otf`）字体。每个像素绘制为一个方形轮廓，em为1024单位，每像素64单位，上伸部为14像素、下伸部为2像素。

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

- `combining`为组合字符及其水平偏移（像素），这些字形会按偏移移动，且宽度为0。
- `nonprinting`中的码位宽度为0。
- 不生成锚点、位图或平滑处理。
- OpenType字体最多容纳65535个字形，除去`.notdef`后为65534个。字形更多时会抛出`ValueError`，请先用[`select_range`](operations.md#提取)等方法取出子集。

## 数据表

GNU Unifont和Unicode用纯文本表格描述一些数据，`formats`提供了对应的读取函数：

| 函数 | 文件 | 格式 | 返回值 |
| --- | --- | --- | --- |
| `read_combining` | GNU Unifont的`combining.txt` | 每行`码位:偏移`，`#`后为注释 | `{码位: 偏移}` |
| `read_blocks` | Unicode的`Blocks.txt` | 每行`起始..结束; 名称`，`#`后为注释 | `[(起始, 结束, 名称)]` |
| `read_ranges` | `unihexfill`的区间文件 | 每行一个码位或`起始 结束`，`;`后为注释 | `[(起始, 结束)]` |

格式错误时会抛出`ValueError`，错误信息包含文件名和行号。
