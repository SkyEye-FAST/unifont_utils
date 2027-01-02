# 字形

## `.hex` 格式字符串

在 Unifont 的 `.hex` 文件中，每一行表示一个字形，由 Unicode 码位和十六进制位图字符串组成，中间用冒号分隔。例如，拉丁字母“A”（U+0041）在 `.hex` 文件中这一行写作：

``` text
0041:0000000018242442427E424242420000
```

Unifont 字形的高度固定为 16 像素，官方标准宽度为 8 像素或 16 像素。位图从上到下逐行排列，每个十六进制字符表示横向的 4 个像素，最高位在左。因此，宽 8 像素的字形有 32 个十六进制字符，宽 16 像素的字形有 64 个十六进制字符。

如果逐行展开对应，上面的字符串表示的数据就是下面这样的：

``` text
00 00000000 --------
00 00000000 --------
00 00000000 --------
00 00000000 --------
18 00011000 ---##---
24 00100100 --#--#--
24 00100100 --#--#--
42 01000010 -#----#-
42 01000010 -#----#-
7E 01111110 -######-
42 01000010 -#----#-
42 01000010 -#----#-
42 01000010 -#----#-
42 01000010 -#----#-
00 00000000 --------
00 00000000 --------
```

除了官方标准的 8 像素和 16 像素宽度，Unifont Utils 还支持 4、12 和 20 像素三种扩展字宽，高度同样为 16 像素，分别对应 16、48 和 80 个十六进制字符。

## 创建 `Glyph` 对象

`Glyph` 类用于存储单个字形数据，包括字形的 Unicode 码位与位图。

实例化 `Glyph` 类时，需要传入 Unicode 码位和 `.hex` 位图字符串：

``` python
from unifont_utils import Glyph

hex_string = "020001007FFE400280041FE0004000800100FFFE010001000100010005000200"
glyph = Glyph("5B57", hex_string)
glyph = Glyph(0x5B57, hex_string)
glyph = Glyph(23383, hex_string)
```

也可以使用 `Glyph.init_from_hex(code_point, hex_str)` 方法，它与直接实例化 `Glyph(code_point, hex_str)` 等价。

!!! warning
    码位必须为 `str` 或 `int` 类型，范围在 `U+0000` 至 `U+10FFFF` 之间（不含 `U+D800` 至 `U+DFFF` 代理区），否则会抛出 `ValueError` 异常。

    码位若为 `str` 类型，一律按十六进制解析，大小写不限，不包括前缀 `U+`。**请确保不要把十进制数误作字符串传入**：`Glyph("23383", ...)` 表示 `U+23383`，而不是十进制 23383 对应的 `U+5B57`。

    位图字符串的长度必须为 16、32、48、64 或 80 个字符，且只能包含十六进制字符，否则也会抛出 `ValueError` 异常。

除了直接传入十六进制位图，也可以使用 `from_data` 方法从像素序列创建字形，或使用 `parse` 方法解析 `.hex` 文件中的一整行记录：

``` python
glyph = Glyph.from_data("0041", [0] * 128)  # 8×16，共 128 个像素
glyph = Glyph.parse("0041:0000000018242442427E424242420000")
```

!!! note
    `Glyph.parse` 默认启用 `extended=True`，接受全部五种字宽。如果只允许 8 像素或 16 像素的标准字宽，可以传入 `extended=False`。

## 获取信息

可以使用 `Glyph` 对象的属性查看字符与位图信息：

| 属性 | 说明 | 示例 |
| --- | --- | --- |
| `code_point` | 规范化的码位字符串：基本多文种平面为 4 位，其他平面为 6 位 | `"5B57"`、`"01F600"` |
| `label` | 带 `U+` 前缀的码位，不补多余的前导零 | `"U+5B57"`、`"U+1F600"` |
| `character` | 码位对应的字符 | `"字"` |
| `unicode_name` | Unicode 字符名称，未命名的码位返回空字符串 `""` | `"CJK UNIFIED IDEOGRAPH-5B57"` |
| `hex_str` | 大写的 `.hex` 位图字符串 | `"0200…0200"` |
| `width` | 字形宽度（像素），取值为 `4`、`8`、`12`、`16` 或 `20` | `16` |
| `data` | 从左上角开始逐行排列的像素列表，元素为 `0` 或 `1` | `[0, 0, 0, 0, 0, 0, 1, …]` |

`str(glyph)` 返回该字形在 `.hex` 文件中的单行文本，例如 `"5B57:0200…0200"`。两个码位和位图都相同的 `Glyph` 对象相等。

## 修改位图

`glyph.data` 每次都会返回一个新的列表，直接修改这个列表不会改变字形本身。修改列表后再重新赋给 `glyph.data` 即可更新位图，也可以直接给 `glyph.hex_str` 赋值：

``` python
data = glyph.data
data[0] = 1  # 点亮左上角的像素
glyph.data = data

glyph.hex_str = "00" * 32
```

!!! note
    赋给 `glyph.data` 的像素数量必须为 64（4×16）、128（8×16）、192（12×16）、256（16×16）或 320（20×16），否则会抛出 `ValueError` 异常。

`Glyph` 对象创建后，码位不能修改。如果需要一份独立的副本，可以调用 `glyph.copy()` 方法，修改副本不会影响原字形。

## 在终端中打印字形

可以使用 `print_glyph` 函数在终端中直接打印字形，以便在不保存图片的情况下快速查看字形。

这一功能基于 [Rich](https://rich.readthedocs.io/) 实现，终端需要支持 ANSI 转义序列。在 Windows 系统上，请使用 Windows Terminal 等现代终端，传统的旧版控制台可能无法正常显示色块。

``` python
from unifont_utils import print_glyph

print_glyph(glyph)
```

![print_glyph](../assets/images/print_glyph.svg)

`print_glyph` 还支持在每一行前显示对应的十六进制和二进制数据，可以通过 `show_hex` 和 `show_bits` 参数开启：

``` python
print_glyph(glyph, show_hex=True, show_bits=True)
```

![print_glyph显示每行的数据](../assets/images/print_glyph_rows.svg)

`color_scheme` 参数用于指定显示配色，默认为白底黑字的 `black_and_white`。由于终端没有图片中的透明通道，使用透明背景的配色方案时，背景部分会直接显示终端本身的底色。参见[配色方案](color_scheme.md)。

``` python
print_glyph(glyph, color_scheme="inverted_black_and_white")
```

![反色显示](../assets/images/print_glyph_inverted.svg)

如果需要把输出定向到其他位置（例如录制为 SVG 图片），可以通过 `console` 参数传入一个 Rich 的 `Console` 对象。

## 与图片转换

单字形与图片之间的读写函数位于 `unifont_utils.formats` 模块中，用法请见[图像与码位页](images.md)。
