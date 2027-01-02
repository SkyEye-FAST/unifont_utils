# @Author: SkyEye_FAST <skyeyefast@foxmail.com>
# @Copyright: Copyright (C) 2024-2026 SkyEye_FAST
"""Code point and bitmap normalization shared by every module."""

import re
from collections.abc import Iterable
from pathlib import Path
from typing import TypeAlias

FilePath: TypeAlias = str | Path
CodePoint: TypeAlias = str | int
CodePoints: TypeAlias = Iterable[CodePoint]

_HEX_BITMAP = re.compile(r"[0-9A-Fa-f]{32}|[0-9A-Fa-f]{64}")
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


def normalize_hex(hex_str: str) -> str:
    """Return an uppercase 8x16 (32 digits) or 16x16 (64 digits) ``.hex`` bitmap.

    Raises:
        ValueError: If the bitmap has another length or a non-hexadecimal digit.
    """
    if not _HEX_BITMAP.fullmatch(hex_str):
        raise ValueError(f"Invalid .hex bitmap: {hex_str!r}. Expected 32 or 64 hex digits.")
    return hex_str.upper()


__all__ = [
    "CodePoint",
    "CodePoints",
    "FilePath",
    "code_point_value",
    "format_code_point",
    "normalize_code_point",
    "normalize_hex",
]
