# @Author: SkyEye_FAST <skyeyefast@foxmail.com>
# @Copyright: Copyright (C) 2024-2027 SkyEye_FAST
"""Search and replacement patterns for glyph bitmaps."""

import struct
from dataclasses import dataclass
from typing import Self

from unifont_utils.base import SUPPORTED_WIDTHS, FilePath
from unifont_utils.colors import BLACK, TRANSPARENT, WHITE

_MAX_PATTERN_WIDTH = max(SUPPORTED_WIDTHS)


@dataclass
class Pattern:
    """Row-major pixel pattern, 3 to 16 pixels in each dimension.

    The height defaults to the number of complete rows in ``data``.
    """

    data: list[int]
    width: int
    height: int = 0

    _VALUES = frozenset({-1, 0, 1})

    def __post_init__(self) -> None:
        """Validate the dimensions and pixel values."""
        if not 3 <= self.width <= _MAX_PATTERN_WIDTH:
            raise ValueError(
                f"Pattern width must be between 3 and {_MAX_PATTERN_WIDTH} "
                "and height between 3 and 16 pixels."
            )
        self.height = self.height or len(self.data) // self.width
        if not 3 <= self.height <= 16:
            raise ValueError(
                f"Pattern width must be between 3 and {_MAX_PATTERN_WIDTH} "
                "and height between 3 and 16 pixels."
            )
        if len(self.data) != self.width * self.height:
            raise ValueError("Pattern data must contain exactly width * height pixels.")
        if not set(self.data) <= self._VALUES:
            raise ValueError(f"Pattern pixels must be one of {sorted(self._VALUES)}.")

    @classmethod
    def from_image(cls, path: FilePath) -> Self:
        """Read black (``1``), white (``0``) and transparent (``-1``) pixels from an image."""
        from PIL import Image

        values = {BLACK: 1, WHITE: 0, TRANSPARENT: -1}
        with Image.open(path) as source:
            width, height = source.size
            if not (3 <= width <= _MAX_PATTERN_WIDTH and 3 <= height <= 16):
                raise ValueError(
                    f"Pattern width must be between 3 and {_MAX_PATTERN_WIDTH} "
                    "and height between 3 and 16 pixels."
                )
            with source.convert("RGBA") as image:
                try:
                    data = [values[pixel] for pixel in struct.iter_unpack("4B", image.tobytes())]
                except KeyError as exc:
                    raise ValueError(f"Invalid pattern pixel: {exc.args[0]}.") from exc
                return cls(data, width, height)


@dataclass
class SearchPattern(Pattern):
    """Pattern whose set pixels must all be set in a glyph to match."""

    _VALUES = frozenset({0, 1})

    def matches(self, data: list[int], width: int, row: int, col: int) -> bool:
        """Return whether the pattern matches glyph pixels at ``(row, col)``."""
        return all(
            data[(row + y) * width + col + x]
            for y in range(self.height)
            for x in range(self.width)
            if self.data[y * self.width + x]
        )


@dataclass
class ReplacePattern(Pattern):
    """Pattern that writes ``0`` and ``1`` pixels and leaves ``-1`` pixels unchanged."""

    def apply(self, data: list[int], width: int, row: int, col: int) -> None:
        """Write the pattern into glyph pixels at ``(row, col)``."""
        for y in range(self.height):
            for x in range(self.width):
                pixel = self.data[y * self.width + x]
                if pixel != -1:
                    data[(row + y) * width + col + x] = pixel


__all__ = ["Pattern", "ReplacePattern", "SearchPattern"]
