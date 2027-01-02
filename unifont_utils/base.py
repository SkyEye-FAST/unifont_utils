# @Author: SkyEye_FAST <skyeyefast@foxmail.com>
# @Copyright: Copyright (C) 2024-2027 SkyEye_FAST
"""Code point and bitmap normalization shared by every module."""

import re
from collections.abc import Iterable
from pathlib import Path
from typing import TypeAlias

FilePath: TypeAlias = str | Path
CodePoint: TypeAlias = str | int
CodePoints: TypeAlias = Iterable[CodePoint]

STANDARD_WIDTHS: tuple[int, ...] = (8, 16)
SUPPORTED_WIDTHS: tuple[int, ...] = (4, 8, 12, 16, 20)

SURROGATES = range(0xD800, 0xE000)
"""Surrogate code points, which have no glyph."""

_STANDARD_HEX_LENGTHS = frozenset(width * 4 for width in STANDARD_WIDTHS)
_SUPPORTED_HEX_LENGTHS = frozenset(width * 4 for width in SUPPORTED_WIDTHS)
_HEX_DIGITS = re.compile(r"[0-9A-Fa-f]+")
_HEX_CODE_POINT = re.compile(r"[0-9A-Fa-f]+")


def code_point_value(code_point: CodePoint) -> int:
    """Return the integer value of a hexadecimal string or integer code point.

    Raises:
        ValueError: If the value is not a code point between U+0000 and U+10FFFF.
    """
    if isinstance(code_point, str):
        value = int(code_point, 16) if _HEX_CODE_POINT.fullmatch(code_point) else -1
    elif isinstance(code_point, int) and not isinstance(code_point, bool):
        value = code_point
    else:
        value = -1
    if not 0 <= value <= 0x10FFFF:
        raise ValueError(f"Invalid code point: {code_point!r}.")
    return value


def normalize_code_point(code_point: CodePoint) -> str:
    """Return the GNU Unifont key: four digits in the BMP, six digits elsewhere."""
    value = code_point_value(code_point)
    return f"{value:04X}" if value <= 0xFFFF else f"{value:06X}"


def format_code_point(code_point: CodePoint) -> str:
    """Return a ``U+`` label without unnecessary leading zeroes, e.g. ``U+1F600``."""
    return f"U+{code_point_value(code_point):04X}"


def normalize_hex(hex_str: str, *, extended: bool = True) -> str:
    """Return an uppercase ``.hex`` bitmap of a supported width (height 16).

    When ``extended`` is true, widths 4, 8, 12, 16 and 20 (16, 32, 48, 64 or 80 hex
    digits) are accepted. When false, only standard widths 8 and 16 (32 or 64 digits)
    are accepted.

    Raises:
        ValueError: If the bitmap has another length or a non-hexadecimal digit.
    """
    lengths = _SUPPORTED_HEX_LENGTHS if extended else _STANDARD_HEX_LENGTHS
    if len(hex_str) not in lengths or not _HEX_DIGITS.fullmatch(hex_str):
        expected = ", ".join(str(length) for length in sorted(lengths))
        raise ValueError(f"Invalid .hex bitmap: {hex_str!r}. Expected {expected} hex digits.")
    return hex_str.upper()


__all__ = [
    "CodePoint",
    "CodePoints",
    "FilePath",
    "STANDARD_WIDTHS",
    "SUPPORTED_WIDTHS",
    "SURROGATES",
    "code_point_value",
    "format_code_point",
    "normalize_code_point",
    "normalize_hex",
]
