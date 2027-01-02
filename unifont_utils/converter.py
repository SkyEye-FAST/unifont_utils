# @Author: SkyEye_FAST <skyeyefast@foxmail.com>
# @Copyright: Copyright (C) 2024-2026 SkyEye_FAST
"""Conversion between ``.hex`` bitmaps and row-major pixel lists."""

from collections.abc import Iterable

_HEX_TO_BITS: dict[str, tuple[int, int, int, int]] = {
    ch: (value >> 3 & 1, value >> 2 & 1, value >> 1 & 1, value & 1)
    for value in range(16)
    for ch in (f"{value:X}", f"{value:x}")
}


class Converter:
    """Convert between ``.hex`` digits and pixels stored as ``0`` or ``1``."""

    @staticmethod
    def to_hex(data: Iterable[int]) -> str:
        """Pack pixels into uppercase hexadecimal digits, four pixels per digit.

        Raises:
            ValueError: If the data is empty or contains values other than ``0`` and ``1``.
        """
        chars: list[str] = []
        for pixel in data:
            if isinstance(pixel, bool) or not isinstance(pixel, int) or pixel not in (0, 1):
                raise ValueError(f"Pixels must be 0 or 1, got {pixel!r}.")
            chars.append("1" if pixel else "0")
        if not chars:
            raise ValueError("Pixel data must not be empty.")
        bits = "".join(chars)
        return f"{int(bits, 2):0{(len(bits) + 3) // 4}X}"

    @staticmethod
    def to_img_data(hex_str: str) -> list[int]:
        """Unpack hexadecimal digits into pixels, most significant bit first.

        Raises:
            ValueError: If ``hex_str`` is empty or contains non-hexadecimal characters.
        """
        if not hex_str:
            raise ValueError("Hexadecimal bitmap must not be empty.")
        result: list[int] = []
        try:
            for ch in hex_str:
                result.extend(_HEX_TO_BITS[ch])
        except KeyError:
            raise ValueError(f"Invalid hexadecimal bitmap: {hex_str!r}.") from None
        return result


__all__ = ["Converter"]
