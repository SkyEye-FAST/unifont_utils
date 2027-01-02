# @Author: SkyEye_FAST <skyeyefast@foxmail.com>
# @Copyright: Copyright (C) 2024-2026 SkyEye_FAST
"""Algorithmically generated glyphs, matching the GNU Unifont generator programs.

The generators are ports of GNU Unifont programs released under GPL-2.0-or-later:
unihexgen and unihexfill by Paul Hardy, hexbraille by Roman Czyborra and hexkinya by
Andrew Miller.
"""

from collections.abc import Iterable

from unifont_utils.base import (
    SURROGATES,
    CodePoint,
    code_point_value,
    format_code_point,
    normalize_code_point,
)
from unifont_utils.glyph import Glyph
from unifont_utils.glyph_set import GlyphSet

# 4x5 hexadecimal digit patterns, one hexadecimal digit per row.
_DIGITS = tuple(
    tuple(int(ch, 16) for ch in pattern)
    for pattern in (
        "69996",
        "26227",
        "F1F8F",
        "E171E",
        "99F11",
        "F8F1F",
        "68E96",
        "F1244",
        "69696",
        "69716",
        "F9F99",
        "E9E9E",
        "78887",
        "E999E",
        "F8E8F",
        "F8E88",
    )
)

_KINYA_INITIALS = (
    "7E41494949",
    "7E41414141",
    "7E01090909",
    "7E01010101",
    "414B5D6941",
    "4345495161",
    "3E087F0808",
    "08087F0808",
    "2555555525",
    "3945454539",
    "494949413F",
    "414141413F",
    "090909017F",
    "010101017F",
    "41417F4141",
    "7E0101017F",
    "7E4141417F",
    "2315091121",
    "7F010F0101",
    "01097F0101",
    "0204081020",
)
_KINYA_VOWELS = (
    "007F400000",
    "003F402000",
    "0000407F00",
    "0020403F00",
    "007F010000",
    "007E010200",
    "0000017F00",
    "0002017E00",
)


def code_point_glyph(code_point: CodePoint) -> Glyph:
    """Return a 16x16 box showing the code point in inverse hexadecimal digits."""
    code = normalize_code_point(code_point)
    wide = len(code) == 6
    rows = [0] + [0xFFFF if wide else 0x7FFE] * 14 + [0]
    shifts = (11, 6, 1) if wide else (9, 3)
    for position, digit in enumerate(code):
        top = 2 if position < len(shifts) else 9
        for y, value in enumerate(_DIGITS[int(digit, 16)]):
            rows[top + y] ^= value << shifts[position % len(shifts)]
    return Glyph(code, "".join(f"{row:04X}" for row in rows))


def fill_ranges(ranges: Iterable[tuple[CodePoint, CodePoint]]) -> GlyphSet:
    """Return code point boxes for inclusive ranges, skipping surrogates.

    Overlapping ranges are combined.
    """
    intervals: list[tuple[int, int]] = []
    for start, end in ranges:
        first, last = code_point_value(start), code_point_value(end)
        if first > last:
            raise ValueError(
                f"Range start {format_code_point(first)} exceeds end {format_code_point(last)}."
            )
        intervals.append((first, last))
    intervals.sort()
    merged: list[tuple[int, int]] = []
    for start, end in intervals:
        if merged and start <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    result = GlyphSet()
    for start, end in merged:
        for code in range(start, end + 1):
            if code not in SURROGATES:
                result.add_glyph(code_point_glyph(code))
    return result


def braille_glyphs() -> GlyphSet:
    """Return the 256 Braille patterns U+2800..U+28FF, including empty-dot markers."""
    result = GlyphSet()
    for pattern in range(256):
        rows = [0] * 16
        for y, left, right in ((3, 0, 3), (6, 1, 4), (9, 2, 5), (12, 6, 7)):
            left_dot = pattern & (1 << left)
            right_dot = pattern & (1 << right)
            rows[y] = (0x30 if left_dot else 0x20) | (0x06 if right_dot else 0x02)
            rows[y + 1] = (0x30 if left_dot else 0) | (0x06 if right_dot else 0)
        result.add_glyph((0x2800 + pattern, "".join(f"{row:02X}" for row in rows)))
    return result


def kinya_glyphs() -> GlyphSet:
    """Return the 3696 Kinya syllables of the CSUR, U+F0000..U+F0E6F."""
    finals = [initial + "00" for initial in _KINYA_INITIALS] + ["0" * 12]
    finals[18] = "404078407F00"
    result = GlyphSet()
    for initial_index, initial in enumerate(_KINYA_INITIALS):
        for vowel_index, vowel in enumerate(_KINYA_VOWELS):
            for final_index, final in enumerate(finals):
                code = 0xF0000 + initial_index * 176 + vowel_index * 22 + final_index
                result.add_glyph((code, initial + vowel + final))
    return result


__all__ = ["braille_glyphs", "code_point_glyph", "fill_ranges", "kinya_glyphs"]
