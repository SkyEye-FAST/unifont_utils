# @Author: SkyEye_FAST <skyeyefast@foxmail.com>
# @Copyright: Copyright (C) 2024-2026 SkyEye_FAST
"""Conversion between ``.hex`` bitmaps and row-major pixel lists."""

from collections.abc import Iterable


class Converter:
    """Convert between ``.hex`` digits and pixels stored as ``0`` or ``1``."""

    @staticmethod
    def to_hex(data: Iterable[int]) -> str:
        """Pack pixels into uppercase hexadecimal digits, four pixels per digit.

        Raises:
            ValueError: If the data is empty or contains values other than ``0`` and ``1``.
        """
        bits = "".join(map(str, data))
        return f"{int(bits, 2):0{(len(bits) + 3) // 4}X}"

    @staticmethod
    def to_img_data(hex_str: str) -> list[int]:
        """Unpack hexadecimal digits into pixels, most significant bit first."""
        value = int(hex_str, 16)
        size = len(hex_str) * 4
        return [(value >> shift) & 1 for shift in range(size - 1, -1, -1)]


__all__ = ["Converter"]
