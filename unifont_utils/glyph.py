# @Author: SkyEye_FAST <skyeyefast@foxmail.com>
# @Copyright: Copyright (C) 2024-2027 SkyEye_FAST
"""A single 8x16 or 16x16 GNU Unifont glyph."""

import unicodedata
from collections.abc import Iterable
from typing import Self

from unifont_utils.base import (
    SUPPORTED_WIDTHS,
    SURROGATES,
    CodePoint,
    code_point_value,
    format_code_point,
    normalize_code_point,
    normalize_hex,
)
from unifont_utils.converter import Converter
from unifont_utils.patterns import ReplacePattern, SearchPattern

_SUPPORTED_PIXEL_COUNTS = frozenset(width * 16 for width in SUPPORTED_WIDTHS)


def _pixels_to_hex(data: Iterable[int]) -> str:
    """Validate that ``data`` matches a supported width (4, 8, 12, 16 or 20) by 16 rows."""
    pixels = list(data)
    if len(pixels) not in _SUPPORTED_PIXEL_COUNTS:
        expected = ", ".join(str(count) for count in sorted(_SUPPORTED_PIXEL_COUNTS))
        raise ValueError(f"Expected {expected} pixels, got {len(pixels)}.")
    return Converter.to_hex(pixels)


class Glyph:
    """A code point and its bitmap, stored as a GNU Unifont ``.hex`` string.

    Pixels are exposed row-major from the top-left corner as ``0`` and ``1`` values.
    """

    __slots__ = ("_code_point", "_hex_str")

    def __init__(self, code_point: CodePoint, hex_str: str) -> None:
        """Create a glyph from a code point and a 16-, 32-, 48-, 64- or 80-digit bitmap.

        Raises:
            ValueError: If the code point or bitmap is invalid, or the code point is a surrogate.
        """
        if code_point_value(code_point) in SURROGATES:
            raise ValueError(f"Surrogate {format_code_point(code_point)} cannot have a glyph.")
        self._code_point = normalize_code_point(code_point)
        self.hex_str = hex_str

    @classmethod
    def init_from_hex(cls, code_point: CodePoint, hex_str: str) -> Self:
        """Create a glyph from a code point and a ``.hex`` bitmap."""
        return cls(code_point, hex_str)

    @classmethod
    def from_data(cls, code_point: CodePoint, data: Iterable[int]) -> Self:
        """Create a glyph from 64, 128, 192, 256 or 320 row-major pixels."""
        return cls(code_point, _pixels_to_hex(data))

    @classmethod
    def parse(cls, record: str, *, extended: bool = True) -> Self:
        """Create a glyph from a ``.hex`` file record such as ``0041:0000...``."""
        code_point, _, hex_str = record.strip().partition(":")
        return cls(code_point, normalize_hex(hex_str, extended=extended))

    def __str__(self) -> str:
        """Return the ``.hex`` file record of the glyph."""
        return f"{self._code_point}:{self._hex_str}"

    def __repr__(self) -> str:
        """Return a constructor-style representation."""
        return f"Glyph({self._code_point!r}, {self._hex_str!r})"

    def __eq__(self, other: object) -> bool:
        """Glyphs are equal when their code points and bitmaps are equal."""
        if not isinstance(other, Glyph):
            return NotImplemented
        return self._code_point == other._code_point and self._hex_str == other._hex_str

    __hash__ = None  # type: ignore[assignment]

    @property
    def code_point(self) -> str:
        """Normalized code point: four hexadecimal digits in the BMP, six elsewhere."""
        return self._code_point

    @property
    def hex_str(self) -> str:
        """Bitmap as uppercase ``.hex`` digits."""
        return self._hex_str

    @hex_str.setter
    def hex_str(self, hex_str: str) -> None:
        self._hex_str = normalize_hex(hex_str)

    @property
    def width(self) -> int:
        """Width in pixels: 8 or 16."""
        return len(self._hex_str) // 4

    @property
    def data(self) -> list[int]:
        """New list of row-major pixels; assign a list to replace the bitmap."""
        return Converter.to_img_data(self._hex_str)

    @data.setter
    def data(self, data: Iterable[int]) -> None:
        self.hex_str = _pixels_to_hex(data)

    @property
    def character(self) -> str:
        """Character encoded by the code point."""
        return chr(int(self._code_point, 16))

    @property
    def unicode_name(self) -> str:
        """Unicode character name, or an empty string for unnamed code points."""
        return unicodedata.name(self.character, "")

    @property
    def label(self) -> str:
        """Code point label such as ``U+0041``."""
        return format_code_point(self._code_point)

    def copy(self) -> Self:
        """Return an independent copy of the glyph."""
        return Glyph(self._code_point, self._hex_str)

    def find_matches(self, search_pattern: SearchPattern) -> list[tuple[int, int]]:
        """Return the ``(row, col)`` coordinates where a pattern matches."""
        gw, pw, ph = self.width, search_pattern.width, search_pattern.height
        if pw > gw:
            return []
        active: list[tuple[int, int]] = []
        pattern_data = search_pattern.data
        for y in range(ph):
            mask = 0
            base = y * pw
            for x in range(pw):
                mask = (mask << 1) | pattern_data[base + x]
            if mask:
                active.append((y, mask))
        if not active:
            return [(row, col) for row in range(16 - ph + 1) for col in range(gw - pw + 1)]
        digits = gw // 4
        hex_str = self._hex_str
        g_rows = [int(hex_str[y * digits : (y + 1) * digits], 16) for y in range(16)]
        matches: list[tuple[int, int]] = []
        for row in range(16 - ph + 1):
            for col in range(gw - pw + 1):
                shift = gw - pw - col
                for y, mask in active:
                    if ((g_rows[row + y] >> shift) & mask) != mask:
                        break
                else:
                    matches.append((row, col))
        return matches

    def apply_pattern(self, row: int, col: int, replace_pattern: ReplacePattern) -> None:
        """Write a replacement pattern with its top-left corner at ``(row, col)``.

        Raises:
            ValueError: If the pattern does not fit inside the glyph at that position.
        """
        if not (
            0 <= row <= 16 - replace_pattern.height
            and 0 <= col <= self.width - replace_pattern.width
        ):
            raise ValueError("The pattern is out of bounds.")
        data = self.data
        replace_pattern.apply(data, self.width, row, col)
        self.data = data

    def replace(self, search_pattern: SearchPattern, replace_pattern: ReplacePattern) -> None:
        """Replace every match of a search pattern with a same-sized replacement.

        Raises:
            ValueError: If the two patterns have different dimensions.
        """
        if (search_pattern.width, search_pattern.height) != (
            replace_pattern.width,
            replace_pattern.height,
        ):
            raise ValueError("The two patterns must have the same dimensions.")
        matches = self.find_matches(search_pattern)
        if not matches:
            return
        data = self.data
        for row, col in matches:
            replace_pattern.apply(data, self.width, row, col)
        self.data = data


__all__ = ["Glyph"]
