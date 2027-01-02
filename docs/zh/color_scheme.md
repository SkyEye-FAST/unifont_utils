# 配色方案

Unifont的位图可能以不同的颜色保存为图片。例如GNU官方的位图使用“白色为`0`，黑色为`1`”，而Minecraft使用“透明为`0`，白色为`1`”。`ColorScheme`枚举列出了支持的四种配色方案：

| 配色方案 | 枚举成员 | 前景色（`1`） | 背景色（`0`） | 示例 |
| --- | --- | --- | --- | --- |
| `black_and_white` | `BLACK_AND_WHITE` | 黑色 | 白色 | ![black_and_white](../assets/images/black_and_white.png) |
| `inverted_black_and_white` | `INVERTED_BLACK_AND_WHITE` | 白色 | 黑色 | ![inverted_black_and_white](../assets/images/inverted_black_and_white.png) |
| `transparent_and_white` | `TRANSPARENT_AND_WHITE` | 白色 | 透明 | ![transparent_and_white](../assets/images/transparent_and_white.png) |
| `transparent_and_black` | `TRANSPARENT_AND_BLACK` | 黑色 | 透明 | ![transparent_and_black](../assets/images/transparent_and_black.png) |

所有接受配色方案的函数都可以传入名称字符串或枚举成员：

``` python
from unifont_utils import ColorScheme

scheme = ColorScheme("transparent_and_white")
scheme is ColorScheme.TRANSPARENT_AND_WHITE  # True
scheme.background  # (0, 0, 0, 0)
scheme.foreground  # (255, 255, 255, 255)
```

颜色均为RGBA元组：白色为`(255, 255, 255, 255)`，黑色为`(0, 0, 0, 255)`，透明为`(0, 0, 0, 0)`。

## 自动检测

读取图片时如果不指定配色方案，会优先使用`save_glyph_image`写入PNG的配色元数据；没有元数据时会自动检测，规则如下：

- 图片中有透明像素时，透明为背景；
- 否则以右上角的像素为背景。

显式传入`color_scheme`时总是优先于元数据。

图片中出现上述三种颜色以外的颜色，或同时出现黑、白和透明时，会抛出`ValueError`。只有一种颜色的图片总是被识别为空白字形。

也可以直接调用检测方法，传入像素和一个已知为背景的像素：

``` python
from unifont_utils.colors import BLACK, WHITE

ColorScheme.detect([WHITE, BLACK, WHITE], background=WHITE)  # BLACK_AND_WHITE
```

## 像素转换

`to_rgba`把`0`、`1`像素转换为颜色，`to_data`把颜色转换回像素。`to_data`遇到不属于该配色方案的颜色时会抛出`ValueError`。

``` python
colors = ColorScheme.BLACK_AND_WHITE.to_rgba([0, 1])  # [WHITE, BLACK]
ColorScheme.BLACK_AND_WHITE.to_data(colors)  # [0, 1]
```
