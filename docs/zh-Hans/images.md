# 图像与码位页

由于制作和修改字形往往需要直接编辑图片，`unifont_utils.formats` 模块提供了一组在字形与图片之间转换的函数。其中涉及的颜色规则请见[配色方案](color_scheme.md)。

## 单个字形图片

`save_glyph_image` 用于把单个 `Glyph` 保存为图片，`load_glyph_image` 则从图片中读取字形。五种支持的字宽（4×16、8×16、12×16、16×16 和 20×16）都可以直接读写：

``` python
from unifont_utils.formats import load_glyph_image, save_glyph_image

save_glyph_image(glyph, "5B57.png")
save_glyph_image(glyph, "5B57.png", color_scheme="transparent_and_white")

glyph = load_glyph_image("5B57", "5B57.png")
glyph = load_glyph_image("5B57", "5B57.png", color_scheme="transparent_and_white")
```

- 输出格式默认根据文件扩展名推断，也可以通过 `img_format` 参数指定 Pillow 支持的格式名称。
- 读取图片时如果省略 `color_scheme`，会优先读取 `save_glyph_image` 写入 PNG 文件的配色元数据。没有元数据时按[自动检测规则](color_scheme.md#自动检测)判断配色。
- 图片尺寸不属于上述五种规格之一时，会抛出 `ValueError` 异常。

!!! warning
    BMP 格式不能保存透明度信息。选用透明背景的配色方案并保存为 BMP 时，会自动改用对应的不透明方案：`transparent_and_black` 改为 `black_and_white`，`transparent_and_white` 改为 `inverted_black_and_white`。

## 批量导出与平面总览图

`save_glyph_images` 会把字形集中的每个字形分别保存为目录里的 `U+<码位>.<格式>` 图片（如 `U+0041.bmp`），目标目录不存在时会自动创建：

``` python
from unifont_utils.formats import save_glyph_images

save_glyph_images(glyphs, "images", img_format="PNG")
```

`save_plane_image` 会把一整个 Unicode 平面（平面号 `0` 至 `16`，默认为 `0`）画在一张 4096×4096 的白底黑字图片上：

``` python
from unifont_utils.formats import save_plane_image

save_plane_image(glyphs, "plane0.png", plane=0)
```

图片中每个码位占一个 16×16 的格子。码位的低 8 位决定列号，往上的 8 位决定行号，例如 `U+4E2D` 位于第 `0x4E` 行、第 `0x2D` 列。平面总览图支持宽度不超过 16 像素的字形（较窄的字形靠左绘制），目标平面中若含有 20 像素宽的字形则会抛出 `ValueError` 异常。

## 码位页图片

码位页图片用于按页（每页连续 256 个码位）与 `.hex` 数据互相转换，网格布局与 GNU Unifont 的 `unihex2bmp` 一致。整张图片固定为 576×544 像素，由 18 列、17 行共 306 个 32×32 像素的单元格组成：第一行和第一列是十六进制行列标签，其余 16×16 个单元格中，码位 `页号 × 256 + offset` 位于第 `offset >> 4` 列、第 `offset & 0xF` 行。

### 渲染码位页图片

`hex_page_to_image` 返回 Pillow 的 `Image` 对象，便于在内存中继续处理。`save_page_image` 则直接保存为图片文件：

``` python
from unifont_utils.formats import hex_page_to_image, save_page_image

save_page_image(glyphs, "4E", "page_4E.png")
save_page_image(glyphs, 0x4E, "page_4E.png", color_scheme="transparent_and_white")
image = hex_page_to_image(glyphs, "4E")
```

- `page` 参数可以是十六进制字符串或整数，取值范围为 `0` 至 `0x10FF`。
- `black_and_white` 方案生成灰度图片（`"L"` 模式），其他配色方案生成 `"RGBA"` 图片。保存为 BMP 时同样会自动转为不透明方案。
- 码位页格式只支持标准的 8 像素和 16 像素字宽。如果目标页内含有 4、12 或 20 像素宽的字形，会抛出 `ValueError` 异常。

### 从码位页图片读取字形

编辑完码位页图片后，可以使用 `image_to_hex_page` 将非空白字形读取为新的 `GlyphSet`，再合并回原字形集：

``` python
from unifont_utils.formats import image_to_hex_page
from unifont_utils.operations import merge_glyph_sets

page = image_to_hex_page("page_4E.png", "4E")
glyphs = merge_glyph_sets(glyphs, page)  # 用图片中的字形覆盖原有字形
```

- 图片尺寸必须为 576×544 像素，否则会抛出 `ValueError` 异常。
- 空白单元格会自动跳过。省略 `color_scheme` 时自动检测配色方案。
- 单元格右半部分（后 8 列）含有点亮像素时，字形按 16 像素宽读取，否则按 8 像素宽读取。因此，右半部分全空的 16 像素宽字形读回后会被识别为 8 像素宽。

命令行中的对应子命令为 `convert single`、`convert page`、`convert font images` 与 `convert font overview`，参见[命令行工具](cli.md#convert)。
