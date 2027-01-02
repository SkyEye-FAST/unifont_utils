# @Author: SkyEye_FAST <skyeyefast@foxmail.com>
# @Copyright: Copyright (C) 2024-2027 SkyEye_FAST
"""Two-color schemes used to render glyph pixels as images and decode them back."""

from collections.abc import Iterable
from enum import StrEnum
from typing import Self

RGBA = tuple[int, int, int, int]

WHITE: RGBA = (255, 255, 255, 255)
BLACK: RGBA = (0, 0, 0, 255)
TRANSPARENT: RGBA = (0, 0, 0, 0)


class ColorScheme(StrEnum):
    """Background (pixel ``0``) and foreground (pixel ``1``) colors of a glyph image."""

    BLACK_AND_WHITE = "black_and_white"
    INVERTED_BLACK_AND_WHITE = "inverted_black_and_white"
    TRANSPARENT_AND_BLACK = "transparent_and_black"
    TRANSPARENT_AND_WHITE = "transparent_and_white"

    @property
    def background(self) -> RGBA:
        """Color of unset pixels."""
        return _COLORS[self][0]

    @property
    def foreground(self) -> RGBA:
        """Color of set pixels."""
        return _COLORS[self][1]

    @property
    def opaque(self) -> Self:
        """Opaque counterpart for formats without transparency, such as BMP."""
        return _OPAQUE.get(self, self)

    @classmethod
    def detect(cls, pixels: Iterable[RGBA], background: RGBA) -> Self:
        """Detect the scheme of an image, assuming ``background`` is a background pixel.

        Transparency always marks the background. Images with a single color decode to
        blank glyphs whichever matching scheme is returned.

        Raises:
            ValueError: If the image uses colors that no scheme covers.
        """
        colors = set(pixels)
        if TRANSPARENT in colors:
            background = TRANSPARENT
        for scheme in cls:
            if scheme.background == background and colors <= {background, scheme.foreground}:
                return scheme
        raise ValueError("Images must use black and white, or transparency and one of them.")

    def to_rgba(self, data: Iterable[int]) -> list[RGBA]:
        """Return the color of every pixel."""
        return [self.foreground if pixel else self.background for pixel in data]

    def to_data(self, pixels: Iterable[RGBA]) -> list[int]:
        """Return ``1`` for foreground and ``0`` for background pixels.

        Raises:
            ValueError: If a pixel uses neither color of the scheme.
        """
        values = {self.background: 0, self.foreground: 1}
        try:
            return [values[pixel] for pixel in pixels]
        except KeyError as exc:
            raise ValueError(f"Pixel {exc.args[0]} is not part of {self.value}.") from exc


_COLORS: dict[ColorScheme, tuple[RGBA, RGBA]] = {
    ColorScheme.BLACK_AND_WHITE: (WHITE, BLACK),
    ColorScheme.INVERTED_BLACK_AND_WHITE: (BLACK, WHITE),
    ColorScheme.TRANSPARENT_AND_BLACK: (TRANSPARENT, BLACK),
    ColorScheme.TRANSPARENT_AND_WHITE: (TRANSPARENT, WHITE),
}

_OPAQUE: dict[ColorScheme, ColorScheme] = {
    ColorScheme.TRANSPARENT_AND_BLACK: ColorScheme.BLACK_AND_WHITE,
    ColorScheme.TRANSPARENT_AND_WHITE: ColorScheme.INVERTED_BLACK_AND_WHITE,
}

__all__ = ["BLACK", "RGBA", "TRANSPARENT", "WHITE", "ColorScheme"]
