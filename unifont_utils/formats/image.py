# @Author: SkyEye_FAST <skyeyefast@foxmail.com>
# @Copyright: Copyright (C) 2024-2026 SkyEye_FAST
"""Glyph images."""

from pathlib import Path

from PIL import Image

from unifont_utils.base import CodePoint, FilePath
from unifont_utils.colors import ColorScheme
from unifont_utils.glyph import Glyph

# BMP files have no transparency, so transparent schemes are saved with an opaque background.
_OPAQUE = {
    ColorScheme.TRANSPARENT_AND_BLACK: ColorScheme.BLACK_AND_WHITE,
    ColorScheme.TRANSPARENT_AND_WHITE: ColorScheme.INVERTED_BLACK_AND_WHITE,
}


def load_glyph_image(
    code_point: CodePoint,
    file_path: FilePath,
    color_scheme: str | ColorScheme | None = None,
) -> Glyph:
    """Read a glyph from an 8x16 or 16x16 image.

    Args:
        code_point: Code point of the glyph.
        file_path: Image file to read.
        color_scheme: Colors of the image. Detected from the image when ``None``, taking
            the top-right pixel as background unless the image has transparency.

    Raises:
        ValueError: If the image size or colors are not supported.
    """
    with Image.open(file_path) as source, source.convert("RGBA") as image:
        if image.size not in {(8, 16), (16, 16)}:
            raise ValueError("Glyph images must be 8x16 or 16x16 pixels.")
        pixels = list(image.getdata())
        background = pixels[image.width - 1]
    scheme = ColorScheme.detect(pixels, background) if color_scheme is None else color_scheme
    return Glyph.from_data(code_point, ColorScheme(scheme).to_data(pixels))


def save_glyph_image(
    glyph: Glyph,
    file_path: FilePath,
    color_scheme: str | ColorScheme = ColorScheme.BLACK_AND_WHITE,
    img_format: str | None = None,
) -> None:
    """Save a glyph as an image; the format defaults to the file extension."""
    scheme = ColorScheme(color_scheme)
    if (img_format or Path(file_path).suffix.lstrip(".")).upper() == "BMP":
        scheme = _OPAQUE.get(scheme, scheme)
    with Image.new("RGBA", (glyph.width, 16)) as image:
        image.putdata(scheme.to_rgba(glyph.data))
        image.save(file_path, img_format)


__all__ = ["load_glyph_image", "save_glyph_image"]
