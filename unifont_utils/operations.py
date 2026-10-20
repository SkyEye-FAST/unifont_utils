# @Author: SkyEye_FAST <skyeyefast@foxmail.com>
# @Copyright: Copyright (C) 2024-2026 SkyEye_FAST
"""Comparison, selection, statistics and bitmap transformations of glyphs."""

from unifont_utils.glyph import Glyph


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


__all__ = ["diff_glyphs"]
