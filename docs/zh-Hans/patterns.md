# 图案与差异

## 图案查找与替换

在处理大量字形时，把某个部件批量替换为新形状是很常见的操作。本项目使用 `SearchPattern` 和 `ReplacePattern` 两个类来表示查找和替换所用的图案。

### 准备图案

两种图案都保存从左上角开始、按行排列的像素列表：

- `SearchPattern`：元素只能为 `0` 或 `1`。匹配时只要求图案中为 `1` 的位置在字形中也都是 `1`，图案中为 `0` 的位置不参与比较。
- `ReplacePattern`：元素只能为 `-1`、`0` 或 `1`。其中 `0` 和 `1` 会写入字形，`-1` 表示保持原像素不变。

!!! note
    图案的宽度必须在 3 到 20 像素之间，高度必须在 3 到 16 像素之间，像素总数必须等于 `宽度 × 高度`，否则会抛出 `ValueError` 异常。

#### 直接初始化

直接初始化 `SearchPattern` 和 `ReplacePattern` 时，需要传入像素列表和图案宽度。高度参数可选，省略时由像素总数除以宽度计算：

``` python
from unifont_utils import ReplacePattern, SearchPattern

search = SearchPattern([1, 1, 1, 1, 0, 1, 1, 1, 1], 3)
replace = ReplacePattern([-1, 0, -1, 0, 1, 0, -1, 0, -1], 3, 3)
```

#### 从图片加载

也可以先用画图软件绘制小图片，再使用 `from_image` 方法从图片创建图案对象：

``` python
search = SearchPattern.from_image("search.png")
replace = ReplacePattern.from_image("replace.png")
```

黑色像素表示 `1`，白色像素表示 `0`，透明像素表示 `-1`。

!!! note
    图片中的黑色必须为 `(0, 0, 0, 255)`，白色必须为 `(255, 255, 255, 255)`，透明必须为 `(0, 0, 0, 0)`。如果含有其他颜色，或者在 `SearchPattern` 的图片中出现了透明像素，都会抛出 `ValueError` 异常。

### 查找与替换

准备好图案后，可以使用 `Glyph` 对象的三个方法执行查找和替换。

`find_matches` 方法查找字形中的所有匹配，返回匹配区域左上角的 `(row, col)` 坐标列表。如果图案宽度大于字形宽度，直接返回空列表：

``` python
matches = glyph.find_matches(search)  # 例如 [(9, 0)]
```

`apply_pattern` 方法在指定的左上角坐标处写入 `ReplacePattern`。如果图案超出字形边界，会抛出 `ValueError` 异常：

``` python
glyph.apply_pattern(9, 0, replace)
```

`replace` 方法把所有匹配位置统一替换为同样尺寸的 `ReplacePattern`。所有匹配位置会在替换开始前一次性找出，替换产生的新像素不会引发二次匹配：

``` python
glyph.replace(search, replace)
```

!!! tip
    当同一字形中存在多处匹配、需要逐处确认是否替换时，可以使用 [UniPie](https://github.com/SkyEye-FAST/unipie) 提供的交互式替换工具。

## 比较字形差异

### 获取差异

使用 `unifont_utils.operations` 中的 `diff_glyphs` 函数可以逐像素比较两个宽度相同的字形。传入的参数可以是 `Glyph` 对象，也可以是 `.hex` 位图字符串：

``` python
from unifont_utils.operations import diff_glyphs

marks = diff_glyphs(before, after)
```

两个字形宽度不一致时会抛出 `ValueError` 异常。返回的列表按像素顺序排列，每个标记的含义如下：

- `"0"`：两个字形在该位置都为 `0`。
- `"1"`：两个字形在该位置都为 `1`。
- `"+"`：第一个字形为 `0`，第二个字形为 `1`（新增像素）。
- `"-"`：第一个字形为 `1`，第二个字形为 `0`（删除像素）。

### 打印差异

使用 `print_diff` 函数可以在终端中并排查看修改前、差异和修改后的字形。新增像素显示为绿色，删除像素显示为红色：

``` python
from unifont_utils import print_diff

print_diff(before, after)
```

下方的差异示例是将“過”左下方的辵部图案“辶”替换为“⻎”的结果：

![print_diff](../assets/images/print_diff.svg)

`print_diff` 与 `print_glyph` 一样支持 `color_scheme` 和 `console` 参数。如果要比较两个 `.hex` 文件中增删改了哪些码位，请见[批量操作](operations.md#比较字形集)。
