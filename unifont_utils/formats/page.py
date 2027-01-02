# @Author: SkyEye_FAST <skyeyefast@foxmail.com>
# @Copyright: Copyright (C) 2024-2026 SkyEye_FAST
"""Page images of 256 code points in the grid layout of GNU Unifont's unihex2bmp.

A page image is 576x544 pixels: 18 columns by 17 rows of 32x32 cells. The first row
and column hold labels, and the code point ``page * 256 + offset`` is drawn in column
``offset >> 4`` and row ``offset & 0xF`` of the remaining 16x16 grid, in the middle
of its cell.
"""

import re
import struct
from pathlib import Path

from PIL import Image

from unifont_utils.base import FilePath
from unifont_utils.colors import ColorScheme
from unifont_utils.glyph import Glyph
from unifont_utils.glyph_set import GlyphSet

WIDTH = 18 * 32
HEIGHT = 17 * 32
_HEX_PAGE = re.compile(r"[0-9A-Fa-f]+")

# 8x16 label glyphs from unihex2bmp: the hexadecimal digits, "U" and "+".
_LABELS = (
    "00000000182442424242424224180000",
    "000000000818280808080808083E0000",
    "000000003C4242020C102040407E0000",
    "000000003C4242021C020242423C0000",
    "00000000040C142444447E0404040000",
    "000000007E4040407C020202423C0000",
    "000000001C2040407C424242423C0000",
    "000000007E0202040404080808080000",
    "000000003C4242423C424242423C0000",
    "000000003C4242423E02020204380000",
    "0000000018242442427E424242420000",
    "000000007C4242427C424242427C0000",
    "000000003C42424040404042423C0000",
    "00000000784442424242424244780000",
    "000000007E4040407C404040407E0000",
    "000000007E4040407C40404040400000",
    "000000004242424242424242423C0000",
    "0000000000000808087F080808000000",
)


def _label(index: int) -> list[int]:
    """Return the 32 inverted rows of a label cell, with the glyph in rows 8 to 23."""
    rows = bytes.fromhex(_LABELS[index])
    return [0xFF] * 8 + [~row & 0xFF for row in rows] + [0xFF] * 8


def _normalize_page(page: int | str) -> int:
    if isinstance(page, str):
        value = int(page, 16) if _HEX_PAGE.fullmatch(page) else -1
    elif isinstance(page, int) and not isinstance(page, bool):
        value = page
    else:
        value = -1
    if not 0 <= value <= 0x10FF:
        raise ValueError("The page must be between 0x0 and 0x10FF.")
    return value


def _render(glyphs: GlyphSet, page: int) -> Image.Image:
    """Render a page as unihex2bmp does: set bits are white, cleared bits are black."""
    bitmap = [bytearray(b"\xff" * (WIDTH // 8)) for _ in range(HEIGHT)]
    labels = [_label(index) for index in range(len(_LABELS))]

    # Title "U+" followed by the four page digits.
    title = [16, 17, *(page >> shift & 0xF for shift in (12, 8, 4, 0))]
    for y in range(32):
        for byte, label in enumerate(title, 1):
            bitmap[y][byte] = labels[label][y]

    # Column labels: the last two page digits and the column digit, shifted right by 4.
    high, low = labels[page >> 4 & 0xF], labels[page & 0xF]
    for column in range(16):
        digit = labels[column]
        for y in range(32):
            first = (column + 2) * 4
            bitmap[y][first : first + 4] = bytes(
                (
                    high[y] >> 4 | 0xF0,
                    (high[y] << 4 | low[y] >> 4) & 0xFF,
                    (low[y] << 4 | digit[y] >> 4) & 0xFF,
                    (digit[y] << 4 | 0x0F) & 0xFF,
                )
            )

    # Row labels in the first column.
    for row in range(16):
        for y in range(32):
            bitmap[32 * (row + 1) - 1 + y][6] = labels[row][y]

    # Vertical grid lines, with the gaps that unihex2bmp leaves in each cell.
    for y in range(32, HEIGHT):
        if y % 32 not in {7, 14, 22}:
            for column in range(1, 18):
                bitmap[y][column * 4 + 3] &= 0xFE

    # Horizontal grid lines.
    for y in range(31, HEIGHT, 32):
        for column in range(2, 18):
            bitmap[y][column * 4 : column * 4 + 4] = b"\x00\x81\x81\x00"
    bitmap[31][7] = 0xFE

    for offset in range(256):
        glyph = glyphs.get((page << 8) + offset)
        if glyph is None:
            continue
        top = 32 * ((offset & 0xF) + 1) - 1
        first = ((offset >> 4) + 2) * 4
        row_bytes = glyph.width // 8
        rows = bytes.fromhex(glyph.hex_str)
        for y in range(16):
            cell = bytearray(b"\xff\xff\xff\xfe")
            for byte in range(row_bytes):
                cell[1 + byte] = ~rows[y * row_bytes + byte] & 0xFF
            bitmap[top + 8 + y][first : first + 4] = cell
        for y in (8, 14, 15, 23):
            bitmap[top + y][first + 3] |= 1

    image = Image.frombytes("1", (WIDTH, HEIGHT), b"".join(bitmap))
    return image.convert("L")


def hex_page_to_image(
    glyphs: GlyphSet,
    page: int | str,
    *,
    color_scheme: str | ColorScheme = ColorScheme.BLACK_AND_WHITE,
) -> Image.Image:
    """Render a page; a hexadecimal string page such as ``"4E"`` is also accepted.

    Black and white pages are grayscale images; other color schemes produce RGBA.
    """
    scheme = ColorScheme(color_scheme)
    mask = _render(glyphs, _normalize_page(page))
    if scheme is ColorScheme.BLACK_AND_WHITE:
        return mask
    with mask:
        fg, bg = scheme.foreground, scheme.background
        return Image.merge("RGBA", [mask.point([fg[i]] + [bg[i]] * 255) for i in range(4)])


def save_page_image(
    glyphs: GlyphSet,
    page: int | str,
    output: FilePath,
    *,
    color_scheme: str | ColorScheme = ColorScheme.BLACK_AND_WHITE,
    img_format: str | None = None,
) -> Path:
    """Render and save a page; the format defaults to the file extension."""
    scheme = ColorScheme(color_scheme)
    if (img_format or Path(output).suffix.lstrip(".")).upper() == "BMP":
        scheme = scheme.opaque
    with hex_page_to_image(glyphs, page, color_scheme=scheme) as image:
        image.save(output, img_format)
    return Path(output)


def image_to_hex_page(
    img_path: FilePath,
    page: int | str,
    *,
    color_scheme: str | ColorScheme | None = None,
) -> GlyphSet:
    """Read the non-blank glyphs of a page image.

    A glyph is 16 pixels wide when its right half has a set pixel, otherwise 8.

    Args:
        img_path: Page image in the unihex2bmp layout.
        page: Page shown in the image.
        color_scheme: Colors of the image; detected from the image when ``None``.

    Raises:
        ValueError: If the image is not 576x544 or its colors are not supported.
    """
    page = _normalize_page(page)
    with Image.open(img_path) as source, source.convert("RGBA") as image:
        if image.size != (WIDTH, HEIGHT):
            raise ValueError(f"Page images must be {WIDTH}x{HEIGHT} pixels.")
        pixels = list(struct.iter_unpack("4B", image.tobytes()))
    scheme = ColorScheme.detect(pixels, pixels[WIDTH - 1]) if color_scheme is None else color_scheme
    bits = ColorScheme(scheme).to_data(pixels)

    glyphs = GlyphSet()
    for offset in range(256):
        top = 32 * ((offset & 0xF) + 1) - 1 + 8
        left = ((offset >> 4) + 2) * 32 + 8
        starts = [(top + y) * WIDTH + left for y in range(16)]
        rows = [bits[start : start + 16] for start in starts]
        if not any(map(any, rows)):
            continue
        width = 16 if any(any(row[8:]) for row in rows) else 8
        data = [pixel for row in rows for pixel in row[:width]]
        glyphs.add_glyph(Glyph.from_data((page << 8) + offset, data))
    return glyphs


__all__ = ["hex_page_to_image", "image_to_hex_page", "save_page_image"]
