# @Author: SkyEye_FAST <skyeyefast@foxmail.com>
# @Copyright: Copyright (C) 2024-2026 SkyEye_FAST
"""GNU hexdraw text: glyphs drawn with ``#`` and ``-`` for editing in a text editor.

Each glyph starts with ``codepoint:`` followed by 16 tab-indented rows, the first on
the same line, and ends with a blank line.
"""

from unifont_utils.glyph import Glyph
from unifont_utils.glyph_set import GlyphSet


def to_hexdraw(glyphs: GlyphSet) -> str:
    """Return the glyphs as hexdraw text."""
    records = []
    for glyph in glyphs:
        pixels = "".join("#" if pixel else "-" for pixel in glyph.data)
        rows = [pixels[y * glyph.width : (y + 1) * glyph.width] for y in range(16)]
        records.append(f"{glyph.code_point}:\t" + "\n\t".join(rows) + "\n\n")
    return "".join(records)


def from_hexdraw(text: str) -> GlyphSet:
    """Parse hexdraw text.

    Raises:
        ValueError: If a glyph does not have exactly 16 rows of 8 or 16 pixels.
    """
    glyphs = GlyphSet()
    code_point = None
    rows: list[str] = []
    for line in text.splitlines():
        if not line.strip():
            continue
        head, _, row = line.partition("\t")
        if head:
            if code_point is not None:
                raise ValueError(f"U+{code_point} has {len(rows)} rows instead of 16.")
            code_point = head.rstrip(":")
        elif code_point is None:
            raise ValueError("Pixel rows must follow a code point.")
        rows.append(row)
        if len(rows) == 16:
            pixels = "".join(rows)
            if len(set(map(len, rows))) != 1 or not set(pixels) <= {"#", "-"}:
                raise ValueError(f"U+{code_point}: rows must be equally wide '#' and '-' pixels.")
            glyphs.add_glyph(Glyph.from_data(code_point, (int(p == "#") for p in pixels)))
            code_point, rows = None, []
    if code_point is not None:
        raise ValueError(f"U+{code_point} has {len(rows)} rows instead of 16.")
    return glyphs


__all__ = ["from_hexdraw", "to_hexdraw"]
