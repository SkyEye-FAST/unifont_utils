# 字形生成

`unifont_utils.generators`移植了GNU Unifont中按算法生成字形的程序，输出与GNU Unifont 18.0.01一致。这些程序以GPL-2.0-or-later发布，作者见模块说明。

``` python
from unifont_utils.generators import braille_glyphs, code_point_glyph, fill_ranges, kinya_glyphs
```

## 码位方框

`code_point_glyph`生成一个16x16的方框，以反色的十六进制数字显示码位，与`unihexgen`相同。基本多文种平面的码位显示为上下两行，每行两位；其他平面的码位显示为两行，每行三位：

``` python
box = code_point_glyph("E000")
```

`fill_ranges`为若干闭区间中的每个码位生成方框，重叠的区间只生成一次，与`unihexfill`相同：

``` python
boxes = fill_ranges([("E000", "E0FF"), ("F0000", "F00FF")])
```

区间也可以用[`read_ranges`](formats.md#数据表)从`unihexfill`格式的文件读取。

## 盲文

`braille_glyphs`生成U+2800至U+28FF的256个盲文点字，与`hexbraille`相同。未凸起的点也会以小点标出：

``` python
braille = braille_glyphs()
```

## Kinya

`kinya_glyphs`生成CSUR中U+F0000至U+F0E6F的3696个Kinya音节，与`hexkinya`相同：

``` python
kinya = kinya_glyphs()
```

命令行中对应的命令为`generate filler`、`generate braille`和`generate kinya`，参见[命令行工具](cli.md#generate)。
