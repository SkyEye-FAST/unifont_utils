# @Author: SkyEye_FAST <skyeyefast@foxmail.com>
# @Copyright: Copyright (C) 2024-2026 SkyEye_FAST
"""Glyph images: one image per glyph, or a whole Unicode plane in one image."""

import struct
from pathlib import Path

from PIL import Image
from PIL.PngImagePlugin import PngInfo

from unifont_utils.base import SUPPORTED_WIDTHS, CodePoint, FilePath
from unifont_utils.colors import ColorScheme
from unifont_utils.glyph import Glyph
from unifont_utils.glyph_set import GlyphSet

_PNG_SCHEME_KEY = "unifont-utils:color_scheme"
_SUPPORTED_IMAGE_SIZES = frozenset((width, 16) for width in SUPPORTED_WIDTHS)


def load_glyph_image(
    code_point: CodePoint,
    file_path: FilePath,
    color_scheme: str | ColorScheme | None = None,
) -> Glyph:
    """Read a glyph from an 8x16 or 16x16 image.

    Args:
        code_point: Code point of the glyph.
        file_path: Image file to read.
        color_scheme: Colors of the image. When ``None``, PNG color-scheme metadata
            written by :func:`save_glyph_image` is used if present; otherwise the
            scheme is detected, taking the top-right pixel as background unless the
            image has transparency.

    Raises:
        ValueError: If the image size or colors are not supported.
    """
    with Image.open(file_path) as source:
        if source.size not in _SUPPORTED_IMAGE_SIZES:
            raise ValueError("Glyph images must be 4x16, 8x16, 12x16, 16x16 or 20x16 pixels.")
        meta_scheme = source.info.get(_PNG_SCHEME_KEY)
        with source.convert("RGBA") as image:
            pixels = list(struct.iter_unpack("4B", image.tobytes()))
            background = pixels[image.width - 1]
    if color_scheme is not None:
        resolved = ColorScheme(color_scheme)
    elif isinstance(meta_scheme, str) and meta_scheme in ColorScheme._value2member_map_:
        resolved = ColorScheme(meta_scheme)
    else:
        resolved = ColorScheme.detect(pixels, background)
    return Glyph.from_data(code_point, resolved.to_data(pixels))


def save_glyph_image(
    glyph: Glyph,
    file_path: FilePath,
    color_scheme: str | ColorScheme = ColorScheme.BLACK_AND_WHITE,
    img_format: str | None = None,
) -> None:
    """Save a glyph as an image; the format defaults to the file extension."""
    scheme = ColorScheme(color_scheme)
    resolved_format = (img_format or Path(file_path).suffix.lstrip(".")).upper()
    if resolved_format == "BMP":
        scheme = scheme.opaque
    with Image.new("RGBA", (glyph.width, 16)) as image:
        image.putdata(scheme.to_rgba(glyph.data))
        if resolved_format == "PNG":
            pnginfo = PngInfo()
            pnginfo.add_text(_PNG_SCHEME_KEY, scheme.value)
            image.save(file_path, img_format, pnginfo=pnginfo)
        else:
            image.save(file_path, img_format)


def save_glyph_images(
    glyphs: GlyphSet,
    directory: FilePath,
    img_format: str = "BMP",
    color_scheme: str | ColorScheme = ColorScheme.BLACK_AND_WHITE,
) -> None:
    """Save every glyph as ``U+<code point>.<format>`` in a directory."""
    scheme = ColorScheme(color_scheme)
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    for glyph in glyphs:
        path = directory / f"U+{glyph.code_point}.{img_format.lower()}"
        save_glyph_image(glyph, path, scheme, img_format)


_INVERT = bytes(range(255, -1, -1))


def save_plane_image(glyphs: GlyphSet, file_path: FilePath, plane: int = 0) -> None:
    """Save a 4096x4096 black-on-white image of a plane, a 16x16 cell per code point."""
    if isinstance(plane, bool) or not isinstance(plane, int) or not 0 <= plane <= 16:
        raise ValueError("The plane must be between 0 and 16.")
    plane_start = plane << 16
    plane_glyphs = list(glyphs.iter_range(plane_start, plane_start | 0xFFFF))
    for glyph in plane_glyphs:
        if glyph.width > 16:
            raise ValueError(
                f"Plane overview only supports widths up to 16 pixels; "
                f"{glyph.label} is {glyph.width} pixels wide."
            )
    buf = bytearray(b"\xff" * (4096 * 512))
    for glyph in plane_glyphs:
        code = int(glyph.code_point, 16)
        row_base = (code >> 8 & 0xFF) * 16
        col_byte = (code & 0xFF) * 2
        if glyph.width in {8, 16}:
            raw = bytes.fromhex(glyph.hex_str).translate(_INVERT)
            row_bytes = glyph.width // 8
            for y in range(16):
                pos = (row_base + y) * 512 + col_byte
                buf[pos : pos + row_bytes] = raw[y * row_bytes : (y + 1) * row_bytes]
        else:
            digits = glyph.width // 4
            shift = 16 - glyph.width
            hex_str = glyph.hex_str
            for y in range(16):
                row_val = int(hex_str[y * digits : (y + 1) * digits], 16)
                inverted = (~(row_val << shift)) & 0xFFFF
                pos = (row_base + y) * 512 + col_byte
                buf[pos] = inverted >> 8
                buf[pos + 1] = inverted & 0xFF
    with Image.frombytes("1", (4096, 4096), bytes(buf)) as image:
        image.save(file_path)


__all__ = ["load_glyph_image", "save_glyph_image", "save_glyph_images", "save_plane_image"]
