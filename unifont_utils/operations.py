# @Author: SkyEye_FAST <skyeyefast@foxmail.com>
# @Copyright: Copyright (C) 2024-2027 SkyEye_FAST
"""Comparison, selection, statistics and bitmap transformations of glyphs."""

from collections import Counter
from collections.abc import Iterable, Mapping

from unifont_utils.base import (
    STANDARD_WIDTHS,
    CodePoint,
    CodePoints,
    code_point_value,
    format_code_point,
    normalize_code_point,
)
from unifont_utils.glyph import Glyph
from unifont_utils.glyph_set import GlyphSet, _sort_key


def diff_glyphs(glyph_a: Glyph | str, glyph_b: Glyph | str) -> list[str]:
    """Compare two same-sized glyphs or ``.hex`` bitmaps pixel by pixel.

    Returns:
        One mark per pixel: ``+`` added, ``-`` removed, ``1`` kept and ``0`` unset in both.

    Raises:
        ValueError: If the glyphs have different widths.
    """
    a, b = (glyph if isinstance(glyph, Glyph) else Glyph(0, glyph) for glyph in (glyph_a, glyph_b))
    if a.width != b.width:
        raise ValueError("The two glyphs must have the same size.")
    marks = {(0, 0): "0", (0, 1): "+", (1, 0): "-", (1, 1): "1"}
    return [marks[pair] for pair in zip(a.data, b.data, strict=True)]


def diff_glyph_sets(before: GlyphSet, after: GlyphSet) -> dict[str, list[str]]:
    """Return the code points added, removed and changed between two sets."""
    b, a = before.mapping, after.mapping
    return {
        "added": sorted(a.keys() - b.keys(), key=_sort_key),
        "removed": sorted(b.keys() - a.keys(), key=_sort_key),
        "changed": sorted(
            (code for code in b.keys() & a.keys() if b[code].hex_str != a[code].hex_str),
            key=_sort_key,
        ),
    }


def merge_glyph_sets(*glyph_sets: GlyphSet) -> GlyphSet:
    """Merge sets into a new set; later sets override earlier ones, as in GNU hexmerge."""
    result = GlyphSet()
    for glyphs in glyph_sets:
        for glyph in glyphs:
            result.set_glyph(glyph.copy())
    return result


def select_range(glyphs: GlyphSet, start: CodePoint, end: CodePoint) -> GlyphSet:
    """Copy the glyphs of an inclusive code point range."""
    return GlyphSet(glyph.copy() for glyph in glyphs.iter_range(start, end))


def select_hangul(glyphs: GlyphSet, *, ksx: bool = False) -> GlyphSet:
    """Copy Hangul syllables without a final consonant, or the 2350 KS X 1001 syllables."""
    result = GlyphSet()
    for glyph in select_range(glyphs, "AC00", "D7A3"):
        if ksx:
            # Other syllables encode as eight-byte KS X 1001 Annex 3 sequences.
            selected = len(glyph.character.encode("euc_kr")) == 2
        else:
            selected = (code_point_value(glyph.code_point) - 0xAC00) % 28 == 0
        if selected:
            result.add_glyph(glyph)
    return result


def page_counts(glyphs: GlyphSet) -> dict[int, int]:
    """Count glyphs in each 256-code-point page."""
    counts = Counter(int(code, 16) >> 8 for code in glyphs.mapping)
    return dict(sorted(counts.items()))


def coverage(
    glyphs: GlyphSet, blocks: Iterable[tuple[CodePoint, CodePoint, str]]
) -> list[dict[str, str | int]]:
    """Count glyphs in each inclusive ``(start, end, name)`` block."""
    result: list[dict[str, str | int]] = []
    for start, end, name in blocks:
        first, last = code_point_value(start), code_point_value(end)
        if first > last:
            raise ValueError(
                f"Range start {format_code_point(first)} exceeds end {format_code_point(last)}."
            )
        defined = glyphs.count_range(first, last)
        result.append(
            {
                "name": name,
                "start": first,
                "end": last,
                "defined": defined,
                "total": last - first + 1,
            }
        )
    return result


def rotate_glyph(glyph: Glyph, quarter_turns: int = 1) -> Glyph:
    """Return a 16x16 copy rotated clockwise; narrower glyphs are centered first."""
    if glyph.width > 16:
        raise ValueError(
            f"Rotation only supports widths up to 16 pixels; "
            f"{glyph.label} is {glyph.width} pixels wide."
        )
    padding = [0] * ((16 - glyph.width) // 2)
    source = glyph.data
    data = [
        pixel
        for y in range(16)
        for pixel in padding + source[y * glyph.width : (y + 1) * glyph.width] + padding
    ]
    turns = quarter_turns % 4
    if turns == 1:
        data = [data[(15 - x) * 16 + y] for y in range(16) for x in range(16)]
    elif turns == 2:
        data = data[::-1]
    elif turns == 3:
        data = [data[x * 16 + (15 - y)] for y in range(16) for x in range(16)]
    return Glyph.from_data(glyph.code_point, data)


def add_combining_circles(
    glyphs: GlyphSet, offsets: Mapping[CodePoint, int], nonprinting: CodePoints = ()
) -> GlyphSet:
    """Copy a set and draw GNU Unifont's dashed circle onto its combining glyphs.

    Args:
        glyphs: Source glyphs.
        offsets: Combining code points and their horizontal pixel offsets, as listed in
            GNU Unifont's ``combining.txt``.
        nonprinting: Code points that never receive a circle.
    """
    circled = {normalize_code_point(code): offset for code, offset in offsets.items()}
    for code in [*nonprinting, "01107F", "01D1A0"]:
        circled.pop(normalize_code_point(code), None)
    result = glyphs.copy()
    for glyph in result:
        if glyph.code_point not in circled:
            continue
        if glyph.width not in STANDARD_WIDTHS:
            raise ValueError(
                f"Combining circles only support 8- or 16-pixel widths; "
                f"{glyph.label} is {glyph.width} pixels wide."
            )
        shift = 0 if glyph.width == 8 else 8 if circled[glyph.code_point] >= -8 else 4
        digits = glyph.width // 4
        rows = [int(glyph.hex_str[y * digits : (y + 1) * digits], 16) for y in range(16)]
        for y, pattern in ((6, 0x24), (8, 0x42), (10, 0x24)):
            rows[y] |= pattern << shift
        glyph.hex_str = "".join(f"{row:0{digits}X}" for row in rows)
    return result


def column_hex(glyph: Glyph) -> str:
    """Serialize a glyph column by column for display controllers, as GNU unihexpose does.

    The top eight rows are written first, then the bottom eight. Each column byte holds
    the top pixel in its most significant bit. The result is not a row-major ``.hex``
    bitmap.
    """
    data = glyph.data
    return "".join(
        f"{sum(data[(top + y) * glyph.width + x] << (7 - y) for y in range(8)):02X}"
        for top in (0, 8)
        for x in range(glyph.width)
    )


__all__ = [
    "add_combining_circles",
    "column_hex",
    "coverage",
    "diff_glyph_sets",
    "diff_glyphs",
    "merge_glyph_sets",
    "page_counts",
    "rotate_glyph",
    "select_hangul",
    "select_range",
]
