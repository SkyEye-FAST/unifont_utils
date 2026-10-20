# 图案与差异

## 图案

处理大量字形时，经常需要把某个部件批量替换成另一个形状。Unifont Utils用两种图案描述查找和替换的内容：

- `SearchPattern`：要查找的图案，像素为`0`或`1`。匹配时只要求图案中的`1`在字形中也为`1`，`0`不参与比较。
- `ReplacePattern`：替换用的图案，像素为`-1`、`0`或`1`。`0`和`1`会写入字形，`-1`表示保持原样。

图案的宽和高都必须在3到16像素之间，像素按行从左上角开始排列。

### 直接创建

传入像素列表和宽度，高度可以省略，由像素数和宽度推算：

``` python
from unifont_utils import ReplacePattern, SearchPattern

search = SearchPattern([1, 1, 1, 1, 0, 1, 1, 1, 1], 3)
replace = ReplacePattern([-1, 0, -1, 0, 1, 0, -1, 0, -1], 3, 3)
```

### 从图片创建

也可以用其他软件绘制图案，再用`from_image`读取。黑色为`1`，白色为`0`，透明为`-1`：

``` python
search = SearchPattern.from_image("search.png")
replace = ReplacePattern.from_image("replace.png")
```

颜色必须完全是黑色`(0, 0, 0, 255)`、白色`(255, 255, 255, 255)`或透明`(0, 0, 0, 0)`，否则会抛出`ValueError`。`SearchPattern`的图片不能有透明像素。

## 查找与替换

`find_matches`返回所有匹配位置左上角的`(row, col)`坐标：

``` python
matches = glyph.find_matches(search)  # 例如[(9, 0)]
```

`replace`把所有匹配位置替换为同样大小的替换图案。匹配位置在替换前一次性找出，替换的结果不会产生新的匹配：

``` python
glyph.replace(search, replace)
```

`apply_pattern`把替换图案写到指定位置，图案超出字形范围时会抛出`ValueError`：

``` python
glyph.apply_pattern(9, 0, replace)
```

!!! tip
    需要逐个确认匹配位置时，可以使用[UniPie](https://github.com/SkyEye-FAST/unipie)的交互式图案替换。

## 差异

`diff_glyphs`逐像素比较两个宽度相同的字形，可以传入`Glyph`对象或`.hex`位图：

``` python
from unifont_utils.operations import diff_glyphs

marks = diff_glyphs(before, after)
```

返回的列表中每个像素对应一个标记：

| 标记 | 含义 |
| --- | --- |
| `0` | 两个字形中都为`0` |
| `1` | 两个字形中都为`1` |
| `+` | 只在第二个字形中为`1`（新增） |
| `-` | 只在第一个字形中为`1`（删除） |

`print_diff`在终端中并排显示修改前、差异和修改后的字形，新增的像素为绿色，删除的像素为红色：

``` python
from unifont_utils import print_diff

print_diff(before, after)
```

下方的差异示例是替换“過”左下方的辵部图案“辶”为“⻎”的结果：

![print_diff](../assets/images/print_diff.svg)

`print_diff`与`print_glyph`一样接受`color_scheme`和`console`参数。比较两个`.hex`文件中增删改的码位，参见[批量操作](operations.md#比较字形集)。
