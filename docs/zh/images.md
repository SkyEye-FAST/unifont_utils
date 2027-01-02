# 图像与码位页

图片相关的函数位于`unifont_utils.formats`。配色方案的说明参见[配色方案](color_scheme.md)。

## 单个字形

`save_glyph_image`把字形保存为4x16、8x16、12x16、16x16或20x16的图片，`load_glyph_image`从图片读取字形：

``` python
from unifont_utils.formats import load_glyph_image, save_glyph_image

save_glyph_image(glyph, "5B57.png")
save_glyph_image(glyph, "5B57.png", "transparent_and_white")

glyph = load_glyph_image("5B57", "5B57.png")
glyph = load_glyph_image("5B57", "5B57.png", color_scheme="transparent_and_white")
```

- 图片格式默认由文件扩展名决定，也可以通过`img_format`参数指定Pillow支持的格式名。
- BMP图片没有透明通道，透明背景的配色方案保存为BMP时，会改用不透明的对应方案：`transparent_and_black`改为`black_and_white`，`transparent_and_white`改为`inverted_black_and_white`。
- 读取时省略`color_scheme`会优先使用`save_glyph_image`写入PNG的配色元数据，否则自动检测配色方案。图片尺寸不是4x16、8x16、12x16、16x16或20x16时会抛出`ValueError`。

## 批量导出

`save_glyph_images`把每个字形保存为目录中名为`U+<码位>.<格式>`的图片，例如`U+0041.bmp`：

``` python
from unifont_utils.formats import save_glyph_images

save_glyph_images(glyphs, "images", img_format="PNG")
```

`save_plane_image`把一个Unicode平面画在一张4096x4096的白底黑字图片上，每个码位占一个16x16的格子（支持宽度不超过16像素；20像素字形会抛出`ValueError`）。码位的低8位决定列，再往上的8位决定行，例如U+4E2D位于第0x4E行、第0x2D列：

``` python
from unifont_utils.formats import save_plane_image

save_plane_image(glyphs, "plane0.png", plane=0)
```

## 码位页

码位页图片包含256个连续码位（一页），布局与GNU Unifont的`unihex2bmp`相同：图片为576x544像素，由18列、17行32x32的格子组成。第一行和第一列是标签，其余16x16的格子中，码位`页号 * 256 + offset`位于第`offset >> 4`列、第`offset & 0xF`行。

``` python
from unifont_utils.formats import hex_page_to_image, image_to_hex_page, save_page_image

save_page_image(glyphs, "4E", "page_4E.png")
save_page_image(glyphs, 0x4E, "page_4E.png", color_scheme="transparent_and_white")
image = hex_page_to_image(glyphs, "4E")  # Pillow的Image对象
```

- 页号可以是十六进制字符串或整数，范围为0到0x10FF。
- `black_and_white`生成灰度图片，其他配色方案生成RGBA图片。
- `save_page_image`的格式默认由文件扩展名决定，也可以通过`img_format`指定。

编辑图片后，可以把它读回字形集：

``` python
from unifont_utils.operations import merge_glyph_sets

page = image_to_hex_page("page_4E.png", "4E")
glyphs = merge_glyph_sets(glyphs, page)  # 用图片中的字形覆盖原有字形
```

- 图片尺寸必须为576x544，否则会抛出`ValueError`。
- 空白的格子会被跳过。
- 格子右半部分有像素时，字形宽16像素，否则宽8像素。因此右半部分为空的16像素宽字形会被读成8像素宽。
- 省略`color_scheme`时会自动检测配色方案。

命令行中对应的命令为`convert single`、`convert page`以及`convert font images`、`convert font overview`，参见[命令行工具](cli.md)。
