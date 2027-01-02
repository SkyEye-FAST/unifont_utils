# 字形生成

`unifont_utils.generators` 模块移植了 GNU Unifont 中按算法生成字形的程序，生成的字形与 GNU Unifont 18.0.01 一致。原版程序以 GPL-2.0-or-later 协议发布，原作者信息见模块说明。

``` python
from unifont_utils.generators import braille_glyphs, code_point_glyph, fill_ranges, kinya_glyphs
```

## 码位方框

`code_point_glyph` 为指定码位生成一个 16×16 的方框字形，内部以反色的十六进制数字标出码位，效果与官方的 `unihexgen` 一致。基本多文种平面的码位分上下两行显示、每行 2 位数字，其他平面的码位分上下两行显示、每行 3 位数字：

``` python
box = code_point_glyph("E000")
```

`fill_ranges` 为一组闭区间内的所有码位批量生成方框字形，效果与 `unihexfill` 一致。传入的区间存在重叠或相邻部分时会自动合并，代理区码位（`U+D800` 至 `U+DFFF`）会自动跳过，其余每个码位只生成一次：

``` python
boxes = fill_ranges([("E000", "E0FF"), ("F0000", "F00FF")])
```

区间列表也可以用 [`read_ranges`](formats.md#数据表) 从 `unihexfill` 格式的文本文件读取。

## 盲文

`braille_glyphs` 生成 `U+2800` 至 `U+28FF` 的全部 256 个 8×16 盲文点字，输出与 `hexbraille` 一致。未凸起的点位也会用单像素小点标出：

``` python
braille = braille_glyphs()
```

## Kinya 音节

`kinya_glyphs` 生成 CSUR 私用区中 `U+F0000` 至 `U+F0E6F` 的全部 3696 个 Kinya 音节字形，输出与 `hexkinya` 一致：

``` python
kinya = kinya_glyphs()
```

命令行中的对应子命令为 `generate filler`、`generate braille` 和 `generate kinya`，参见[命令行工具](cli.md#generate)。
