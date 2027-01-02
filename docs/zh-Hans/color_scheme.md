# 配色方案

Unifont 位图可能会以不同的配色保存为图片。例如 GNU 官方位图的配色是“白色为 `0`，黑色为 `1`”，而 Minecraft 使用的配色是“透明为 `0`，白色为 `1`”。

本项目通过 `ColorScheme` 枚举内置了四种常用配色方案：

| 配色方案名 | 枚举成员 | 前景色（`1`） | 背景色（`0`） | 示例图片 |
| --- | --- | --- | --- | --- |
| `black_and_white` | `BLACK_AND_WHITE` | 黑色 | 白色 | ![black_and_white](../assets/images/black_and_white.png) |
| `inverted_black_and_white` | `INVERTED_BLACK_AND_WHITE` | 白色 | 黑色 | ![inverted_black_and_white](../assets/images/inverted_black_and_white.png) |
| `transparent_and_white` | `TRANSPARENT_AND_WHITE` | 白色 | 透明 | ![transparent_and_white](../assets/images/transparent_and_white.png) |
| `transparent_and_black` | `TRANSPARENT_AND_BLACK` | 黑色 | 透明 | ![transparent_and_black](../assets/images/transparent_and_black.png) |

## `ColorScheme` 类

一般而言，库中所有可以指定配色方案的地方，都可以传入名称字符串或 `ColorScheme` 枚举成员。

``` python
from unifont_utils import ColorScheme

scheme = ColorScheme("transparent_and_white")
scheme is ColorScheme.TRANSPARENT_AND_WHITE  # True
scheme.background  # (0, 0, 0, 0)
scheme.foreground  # (255, 255, 255, 255)
scheme.opaque  # ColorScheme.INVERTED_BLACK_AND_WHITE
```

颜色均使用 RGBA 四元组表示：白色为 `(255, 255, 255, 255)`，黑色为 `(0, 0, 0, 255)`，透明为 `(0, 0, 0, 0)`。`opaque` 属性返回对应的不透明配色方案，供 BMP 等不支持透明通道的图片格式使用。

## 自动检测

读取图片时如果不指定 `color_scheme`，会优先读取 [`save_glyph_image`](images.md#单个字形图片) 写入 PNG 文件的配色元数据。没有元数据时，按以下规则自动检测：

- 图片中含有透明像素时，透明视为背景色。
- 图片中没有透明像素时，以右上角像素的颜色作为背景色。

如果显式传入了 `color_scheme` 参数，则始终以传入的参数为准，优先于 PNG 元数据。

!!! note
    图片中如果出现白、黑、透明以外的颜色，或者同一张图片中同时包含这三种颜色，都会抛出 `ValueError` 异常。只有单一颜色的图片始终会被读取为空白字形。

也可以直接调用 `ColorScheme.detect` 方法，传入像素列表和一个已知属于背景的像素颜色：

``` python
from unifont_utils.colors import BLACK, WHITE

ColorScheme.detect([WHITE, BLACK, WHITE], background=WHITE)  # BLACK_AND_WHITE
```

## 像素转换

`to_rgba` 方法把 `0` 和 `1` 组成的像素列表转换为 RGBA 颜色列表，`to_data` 方法则把颜色列表转换回 `0` 和 `1`。遇到不属于该配色方案的颜色时，`to_data` 会抛出 `ValueError` 异常。

``` python
colors = ColorScheme.BLACK_AND_WHITE.to_rgba([0, 1])  # [WHITE, BLACK]
ColorScheme.BLACK_AND_WHITE.to_data(colors)  # [0, 1]
```
