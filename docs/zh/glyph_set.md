# 字形集

`GlyphSet`以规范化的码位为键保存一组字形，并总是按码位的数值顺序遍历。

## 创建字形集

``` python
from unifont_utils import Glyph, GlyphSet

glyphs = GlyphSet()  # 空字形集
glyphs = GlyphSet([Glyph("0041", "0" * 32), ("4E00", "0" * 64)])
```

构造函数接受`Glyph`对象，也接受`(code_point, hex_str)`形式的元组。同一码位出现两次时会抛出`ValueError`。

## 读写`.hex`文件

``` python
glyphs = GlyphSet.load_hex_file("unifont.hex")
glyphs.save_hex_file("output.hex")
```

- 读取时忽略空行。默认只接受标准的8x16和16x16字形，传入`extended=True`时也接受4x16、12x16和20x16字形。某一行格式错误或码位重复时，会抛出`ValueError`，错误信息包含文件名和行号。
- 保存时按码位排序，使用UTF-8编码和`\n`换行。

如果只想检查文件而不加载，可以使用[`check_hex_file`](formats.md#hex文件检查)，它会列出所有问题而不是在第一个错误处停止。

## 查询字形

``` python
glyph = glyphs["0041"]  # 也可以写作glyphs[0x41]、glyphs["41"]
glyph = glyphs.get("0042")  # 不存在时返回None
"0041" in glyphs  # True
len(glyphs)
glyphs.code_points  # ["0041", "4E00"]

for glyph in glyphs:
    print(glyph.label)
```

码位的不同写法（如`"41"`、`"0041"`、`"000041"`和`0x41`）表示同一个键。用`[]`取不存在的码位时会抛出`KeyError`。

`iter_range(start, end)`和`count_range(start, end)`基于有序键做二分查找，用于遍历或统计闭区间内的字形；`mapping`属性返回字形集的只读映射视图。

## 修改字形

| 方法 | 码位已存在时 | 码位不存在时 |
| --- | --- | --- |
| `add_glyph(glyph)` | 抛出`ValueError` | 添加 |
| `update_glyph(glyph)` | 替换 | 抛出`KeyError` |
| `set_glyph(glyph)` | 替换 | 添加 |
| `remove_glyph(code_point)` | 删除并返回该字形 | 抛出`KeyError` |

这些方法都接受`Glyph`对象或`(code_point, hex_str)`元组：

``` python
glyphs.add_glyph(("0042", "0" * 32))
glyphs.update_glyph(Glyph("0042", "F" * 32))
glyphs.set_glyph(("0043", "0" * 32))
removed = glyphs.remove_glyph("0043")
```

字形集保存的是字形对象本身，修改从字形集中取出的字形会直接影响字形集。需要独立的副本时，使用`copy()`：

``` python
backup = glyphs.copy()
```

两个字形集包含的字形完全相同时相等。合并、按范围提取等操作参见[批量操作](operations.md)。
