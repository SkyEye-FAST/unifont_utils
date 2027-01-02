# Images and pages

The image functions are in `unifont_utils.formats`. For colors, see [Color schemes](color_scheme.md).

## Single glyphs

`save_glyph_image` saves a glyph as a 4x16, 8x16, 12x16, 16x16 or 20x16 image, and `load_glyph_image` reads one back:

``` python
from unifont_utils.formats import load_glyph_image, save_glyph_image

save_glyph_image(glyph, "5B57.png")
save_glyph_image(glyph, "5B57.png", "transparent_and_white")

glyph = load_glyph_image("5B57", "5B57.png")
glyph = load_glyph_image("5B57", "5B57.png", color_scheme="transparent_and_white")
```

- The image format follows the file extension by default; `img_format` selects any format Pillow supports.
- BMP images have no transparency, so transparent schemes are saved with their opaque counterparts: `transparent_and_black` as `black_and_white` and `transparent_and_white` as `inverted_black_and_white`.
- Without `color_scheme`, reading uses PNG metadata written by `save_glyph_image` if present, otherwise detects the scheme. Images whose size is not 4x16, 8x16, 12x16, 16x16 or 20x16 raise a `ValueError`.

## Exporting many glyphs

`save_glyph_images` saves every glyph as `U+<code point>.<format>` in a directory, such as `U+0041.bmp`:

``` python
from unifont_utils.formats import save_glyph_images

save_glyph_images(glyphs, "images", img_format="PNG")
```

`save_plane_image` draws a whole Unicode plane, black on white, in one 4096x4096 image with a 16x16 cell per code point (widths up to 16 pixels; 20-pixel glyphs raise a `ValueError`). The low eight bits of the code point select the column and the next eight bits the row; U+4E2D, for example, is in row 0x4E and column 0x2D:

``` python
from unifont_utils.formats import save_plane_image

save_plane_image(glyphs, "plane0.png", plane=0)
```

## Pages

A page image shows 256 consecutive code points (one page) in the layout of GNU Unifont's `unihex2bmp`: 576x544 pixels, made of 18 columns and 17 rows of 32x32 cells. The first row and column hold labels. In the remaining 16x16 grid, the code point `page * 256 + offset` is in column `offset >> 4` and row `offset & 0xF`.

``` python
from unifont_utils.formats import hex_page_to_image, image_to_hex_page, save_page_image

save_page_image(glyphs, "4E", "page_4E.png")
save_page_image(glyphs, 0x4E, "page_4E.png", color_scheme="transparent_and_white")
image = hex_page_to_image(glyphs, "4E")  # A Pillow Image
```

- The page is a hexadecimal string or an integer from 0 to 0x10FF.
- `black_and_white` produces grayscale images; other schemes produce RGBA.
- The format of `save_page_image` follows the file extension by default; `img_format` overrides it.

After editing the image, read it back into a glyph set:

``` python
from unifont_utils.operations import merge_glyph_sets

page = image_to_hex_page("page_4E.png", "4E")
glyphs = merge_glyph_sets(glyphs, page)  # Glyphs from the image replace the originals
```

- The image must be 576x544; otherwise a `ValueError` is raised.
- Blank cells are skipped.
- A glyph is 16 pixels wide when the right half of its cell has a set pixel, and 8 pixels wide otherwise, so a 16-pixel glyph with an empty right half reads as 8 pixels wide.
- Without `color_scheme`, the scheme is detected.

On the command line, use `convert single`, `convert page`, `convert font images` and `convert font overview`; see [Command line](cli.md).
