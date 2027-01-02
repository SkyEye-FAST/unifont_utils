# 批量操作

`unifont_utils.operations`提供对字形集的批量处理。除非特别说明，这些函数都返回新的字形集或字形，不修改传入的对象。

``` python
from unifont_utils.operations import merge_glyph_sets, select_range
```

## 合并

`merge_glyph_sets`按顺序合并多个字形集，码位相同时后面的字形覆盖前面的，与GNU的`hexmerge`相同：

``` python
merged = merge_glyph_sets(base, overrides)
```

## 提取

`select_range`提取一个闭区间内的字形：

``` python
latin = select_range(glyphs, "0020", "007E")
```

`select_hangul`提取谚文音节（U+AC00至U+D7A3）。默认提取没有收音的399个音节；`ksx=True`时提取KS X 1001中的2350个音节：

``` python
from unifont_utils.operations import select_hangul

no_final = select_hangul(glyphs)
ksx1001 = select_hangul(glyphs, ksx=True)
```

## 统计

`page_counts`统计每个码位页（256个码位）中的字形数，键为页号：

``` python
from unifont_utils.operations import page_counts

page_counts(glyphs)  # {0: 256, 1: 256, ...}
```

`coverage`统计每个区块中的字形数。区块为`(start, end, name)`元组，可以用[`read_blocks`](formats.md#数据表)从Unicode的`Blocks.txt`读取：

``` python
from unifont_utils.formats import read_blocks
from unifont_utils.operations import coverage

for block in coverage(glyphs, read_blocks("Blocks.txt")):
    print(block["name"], block["defined"], block["total"])
```

每个结果是包含`name`、`start`、`end`、`defined`（已有的字形数）和`total`（区块大小）的字典。

## 比较字形集

`diff_glyph_sets`列出两个字形集之间新增、删除和修改的码位：

``` python
from unifont_utils.operations import diff_glyph_sets

diff_glyph_sets(before, after)
# {"added": ["E000"], "removed": [], "changed": ["0041"]}
```

逐像素比较两个字形的`diff_glyphs`参见[图案与差异](patterns.md#差异)。

## 变换

`rotate_glyph`把字形顺时针旋转90度的整数倍，结果总是16x16。宽度小于16像素的字形（4、8或12）会先在16像素宽的格子中居中，20像素字形会抛出`ValueError`；`quarter_turns=0`时只居中，不旋转：

``` python
from unifont_utils.operations import rotate_glyph

rotated = rotate_glyph(glyph)  # 顺时针90度
upside_down = rotate_glyph(glyph, 2)
counterclockwise = rotate_glyph(glyph, -1)
```

`add_combining_circles`在组合字符上画出GNU Unifont使用的虚线圆圈。`offsets`为组合字符及其水平偏移（像素），格式与GNU Unifont的`combining.txt`相同，可以用[`read_combining`](formats.md#数据表)读取；`nonprinting`中的码位不画圆圈：

``` python
from unifont_utils.formats import read_combining
from unifont_utils.operations import add_combining_circles

circled = add_combining_circles(glyphs, read_combining("combining.txt"), nonprinting=["034F"])
```

`column_hex`按列输出字形，用于显示控制器，与GNU的`unihexpose`相同：先输出上8行、再输出下8行，每列一个字节，最上面的像素为最高位。结果不是按行排列的`.hex`位图：

``` python
from unifont_utils.operations import column_hex

column_hex(glyph)
```
