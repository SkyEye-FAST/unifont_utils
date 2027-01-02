# 字形

## `.hex`格式

GNU Unifont的`.hex`文件中，每行是一个字形，由码位和十六进制位图组成，中间以冒号分隔。例如拉丁字母“A”（U+0041）：

``` text
0041:0000000018242442427E424242420000
```

字形高16像素，宽8或16像素。位图从上到下逐行排列，每个十六进制数字表示4个像素，最高位在左；宽8像素的字形有32个数字，宽16像素的字形有64个数字。上面的位图展开后是这样的：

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

## 创建`Glyph`

`Glyph`对象保存一个码位及其位图。码位可以是十六进制字符串（大小写均可，不带“U+”前缀）或整数；位图高16像素，支持宽4、8、12、16或20像素（对应16、32、48、64或80个十六进制数字；GNU Unifont的标准宽度为8和16）：

``` python
from unifont_utils import Glyph

glyph = Glyph("5B57", "020001007FFE400280041FE0004000800100FFFE010001000100010005000200")
glyph = Glyph(0x5B57, "020001007FFE400280041FE0004000800100FFFE010001000100010005000200")
```

!!! warning
    字符串形式的码位总是按十六进制解析，`Glyph("23383", ...)`表示U+23383而不是十进制的23383。

码位超出U+0000至U+10FFFF，或位图长度、字符不合法时，会抛出`ValueError`。

还可以从像素列表或`.hex`文件中的一行创建字形：

``` python
glyph = Glyph.from_data("0041", [0] * 128)  # 8x16，128个像素
glyph = Glyph.parse("0041:0000000018242442427E424242420000")
```

`Glyph.init_from_hex(code_point, hex_str)`与`Glyph(code_point, hex_str)`等价。

## 读取信息

| 属性 | 说明 | 示例 |
| --- | --- | --- |
| `code_point` | 规范化的码位：基本多文种平面用4位数字，其他平面用6位 | `"5B57"`、`"01F600"` |
| `label` | 带“U+”的码位，不补多余的0 | `"U+5B57"`、`"U+1F600"` |
| `character` | 码位对应的字符 | `"字"` |
| `unicode_name` | Unicode字符名；未命名的码位为空字符串 | `"CJK UNIFIED IDEOGRAPH-5B57"` |
| `hex_str` | 大写的`.hex`位图 | `"0200…0200"` |
| `width` | 宽度，8或16 | `16` |
| `data` | 从左上角开始逐行排列的像素列表，元素为`0`或`1` | `[0, 0, 0, 0, 0, 0, 1, …]` |

`str(glyph)`返回该字形在`.hex`文件中的一行，例如`"5B57:0200…0200"`。两个码位和位图都相同的字形相等。

## 修改位图

`data`每次返回新的列表，修改列表不会影响字形。修改后再赋值回去即可更新位图；也可以直接给`hex_str`赋值：

``` python
data = glyph.data
data[0] = 1  # 点亮左上角的像素
glyph.data = data

glyph.hex_str = "00" * 32
```

像素数必须是128（8x16）或256（16x16），否则会抛出`ValueError`。

`copy()`返回一个独立的副本，修改副本不影响原字形。码位创建后不能修改。

## 在终端中显示

`print_glyph`使用[Rich](https://rich.readthedocs.io/)在终端中绘制字形。终端需要支持ANSI转义序列，在Windows上请使用Windows Terminal等现代终端。

``` python
from unifont_utils import print_glyph

print_glyph(glyph)
```

![print_glyph](../assets/images/print_glyph.svg)

`show_hex`和`show_bits`参数会在每行前显示该行的十六进制数字和二进制位：

``` python
print_glyph(glyph, show_hex=True, show_bits=True)
```

![print_glyph显示每行的数据](../assets/images/print_glyph_rows.svg)

`color_scheme`参数指定显示的颜色，默认为白底黑字的`black_and_white`。透明在终端中显示为终端本身的背景色。参见[配色方案](color_scheme.md)。

``` python
print_glyph(glyph, color_scheme="inverted_black_and_white")
```

![反色显示](../assets/images/print_glyph_inverted.svg)

如果需要把输出写到其他地方（例如录制为SVG），可以通过`console`参数传入一个Rich的`Console`。

## 图片

字形与图片之间的转换由`unifont_utils.formats`提供，参见[图像与码位页](images.md)。
