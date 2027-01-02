# 批量操作

`unifont_utils.operations` 模块提供针对字形集和字形的批量处理函数。除非另有说明，这些函数都会返回新的 `GlyphSet` 或 `Glyph` 对象，不会修改传入的原对象。

``` python
from unifont_utils.operations import merge_glyph_sets, select_range
```

## 合并字形集

`merge_glyph_sets` 按参数顺序合并多个字形集。同一个码位出现在多个字形集中时，后面的字形会覆盖前面的字形，行为与 GNU 的 `hexmerge` 相同：

``` python
merged = merge_glyph_sets(base, overrides)
```

## 提取子集

`select_range` 用于提取闭区间内的字形，返回新的 `GlyphSet`：

``` python
latin = select_range(glyphs, "0020", "007E")
```

`select_hangul` 用于从谚文音节范围（`U+AC00` 至 `U+D7A3`）提取常用子集。默认提取全部 399 个无收音（终声）音节，传入 `ksx=True` 时则提取 KS X 1001 标准收录的 2350 个音节：

``` python
from unifont_utils.operations import select_hangul

no_final = select_hangul(glyphs)
ksx1001 = select_hangul(glyphs, ksx=True)
```

## 统计

`page_counts` 按每页 256 个码位统计各页的字形数量，返回以整数页号为键的字典：

``` python
from unifont_utils.operations import page_counts

page_counts(glyphs)  # {0: 256, 1: 256, ...}
```

`coverage` 统计各个区块中的已定义字形数。区块参数为 `(start, end, name)` 元组序列，可以直接配合 [`read_blocks`](formats.md#数据表) 读取 Unicode 的 `Blocks.txt` 文件：

``` python
from unifont_utils.formats import read_blocks
from unifont_utils.operations import coverage

for block in coverage(glyphs, read_blocks("Blocks.txt")):
    print(block["name"], block["defined"], block["total"])
```

返回列表中的每一项都是字典，包含 `name`、`start`、`end`、`defined`（已有字形数）和 `total`（区块总码位数）。

## 比较字形集

`diff_glyph_sets` 比较两个字形集，列出新增、删除和位图发生变化的码位：

``` python
from unifont_utils.operations import diff_glyph_sets

diff_glyph_sets(before, after)
# {"added": ["E000"], "removed": [], "changed": ["0041"]}
```

逐像素比较两个字形的 `diff_glyphs` 函数，请见[图案与差异](patterns.md#比较字形差异)。

## 变换与列输出

### 旋转字形

`rotate_glyph` 把字形顺时针旋转 90 度的整数倍，结果固定为 16×16 像素。宽度小于 16 像素的字形（4、8 或 12 像素）会先在 16 像素宽的格子中水平居中，传入 `quarter_turns=0` 时只居中而不旋转。20 像素宽的字形无法放入 16×16 格子，会抛出 `ValueError` 异常：

``` python
from unifont_utils.operations import rotate_glyph

rotated = rotate_glyph(glyph)  # 顺时针 90 度
upside_down = rotate_glyph(glyph, 2)  # 180 度
counterclockwise = rotate_glyph(glyph, -1)  # 逆时针 90 度
```

### 组合字符虚线圆圈

`add_combining_circles` 在组合字符上叠加 GNU Unifont 使用的虚线圆圈。`offsets` 为组合字符码位到水平像素偏移量的映射，可用 [`read_combining`](formats.md#数据表) 从 GNU Unifont 的 `combining.txt` 读取。列在 `nonprinting` 中的码位（以及 `U+1107F` 和 `U+1D1A0`）不会绘制圆圈：

``` python
from unifont_utils.formats import read_combining
from unifont_utils.operations import add_combining_circles

circled = add_combining_circles(glyphs, read_combining("combining.txt"), nonprinting=["034F"])
```

需要画圆圈的组合字符宽度必须为 8 或 16 像素，遇到其他扩展宽度时会抛出 `ValueError` 异常。

### 按列输出

`column_hex` 按列序列化字形，供点阵显示控制器使用，输出格式与 GNU 的 `unihexpose` 一致：先按列输出上 8 行，再按列输出下 8 行，每半列占 1 个字节，最上面的像素位于最高位：

``` python
from unifont_utils.operations import column_hex

column_hex(glyph)
```

!!! note
    `column_hex` 返回的字符串按列排列，不能直接当作常规按行排列的 `.hex` 位图字符串传给 `Glyph`。
