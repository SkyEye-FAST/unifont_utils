# Images and pages

Because bitmap font work often happens in an image editor, `unifont_utils.formats` includes helpers for converting single glyphs, full Unicode planes, and 256-code-point pages to and from images. See [Color schemes](color_scheme.md) for foreground and background color mappings.

## Single-glyph images

`save_glyph_image` writes a single `Glyph` to an image file, and `load_glyph_image` reads an image back into a `Glyph`. All five supported glyph sizes (4×16, 8×16, 12×16, 16×16, and 20×16) work out of the box:

``` python
from unifont_utils.formats import load_glyph_image, save_glyph_image

save_glyph_image(glyph, "5B57.png")
save_glyph_image(glyph, "5B57.png", color_scheme="transparent_and_white")

glyph = load_glyph_image("5B57", "5B57.png")
glyph = load_glyph_image("5B57", "5B57.png", color_scheme="transparent_and_white")
```

- Output format follows the file extension unless you override it with a Pillow format name via `img_format`.
- When `color_scheme` is omitted during loading, `load_glyph_image` uses the PNG metadata written by `save_glyph_image` if present, and falls back to [automatic detection rules](color_scheme.md#automatic-detection) otherwise.
- Images with dimensions outside the five supported sizes raise `ValueError`.

!!! warning
    BMP files cannot store alpha transparency. Saving a transparent color scheme to BMP automatically switches to its opaque counterpart: `transparent_and_black` becomes `black_and_white`, and `transparent_and_white` becomes `inverted_black_and_white`.

## Bulk exports and plane overviews

`save_glyph_images` exports every glyph in a `GlyphSet` as `U+<code point>.<format>` (such as `U+0041.bmp`) inside a target directory, creating the directory if needed:

``` python
from unifont_utils.formats import save_glyph_images

save_glyph_images(glyphs, "images", img_format="PNG")
```

`save_plane_image` renders all 65,536 code points of a single Unicode plane (`0` through `16`, defaulting to `0`) into one 4096×4096 black-on-white image:

``` python
from unifont_utils.formats import save_plane_image

save_plane_image(glyphs, "plane0.png", plane=0)
```

Each code point occupies a 16×16 cell: the low eight bits of the code point pick the column and the next eight bits pick the row (for instance, `U+4E2D` sits at row `0x4E`, column `0x2D`). Glyphs narrower than 16 pixels align to the left edge of their cell; any 20-pixel glyph in the requested plane raises `ValueError` because it would overflow into the next cell.

## Page images

A page image packs 256 consecutive code points into the exact grid layout used by GNU Unifont's `unihex2bmp`: a 576×544 image divided into 18 columns by 17 rows of 32×32 cells. The top row and leftmost column display hexadecimal headers, and the remaining 16×16 grid places `page * 256 + offset` at column `offset >> 4`, row `offset & 0xF`.

### Rendering a page

`hex_page_to_image` returns an in-memory Pillow `Image`, while `save_page_image` writes directly to disk:

``` python
from unifont_utils.formats import hex_page_to_image, save_page_image

save_page_image(glyphs, "4E", "page_4E.png")
save_page_image(glyphs, 0x4E, "page_4E.png", color_scheme="transparent_and_white")
image = hex_page_to_image(glyphs, "4E")
```

- `page` accepts either a hexadecimal string or an integer from `0` to `0x10FF`.
- `black_and_white` produces an 8-bit grayscale (`"L"`) image; the other three schemes produce `"RGBA"` images (switching to opaque counterparts when saving BMP files).
- Page grids only support standard 8- and 16-pixel widths. If any glyph on the requested page is 4, 12, or 20 pixels wide, rendering raises `ValueError`.

### Reading an edited page back

After editing a page image, call `image_to_hex_page` to read its non-blank cells into a `GlyphSet`, then merge that page back into your base font:

``` python
from unifont_utils.formats import image_to_hex_page
from unifont_utils.operations import merge_glyph_sets

page = image_to_hex_page("page_4E.png", "4E")
glyphs = merge_glyph_sets(glyphs, page)  # Overwrite changed code points
```

- Input images must measure 576×544 pixels or `image_to_hex_page` raises `ValueError`.
- Empty cells are skipped. Omitting `color_scheme` detects the colors from the image.
- Width is inferred from the right half of each 16×16 glyph area: a cell with any set pixel in its right eight columns becomes a 16-pixel glyph, and everything else becomes an 8-pixel glyph. As a result, a 16-pixel glyph whose right half happens to be completely blank will read back as 8 pixels wide.

From the terminal, use `convert single`, `convert page`, `convert font images`, and `convert font overview`; see [Command line](cli.md#convert).
