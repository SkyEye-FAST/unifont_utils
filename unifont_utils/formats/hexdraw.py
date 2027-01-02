# @Author: SkyEye_FAST <skyeyefast@foxmail.com>
# @Copyright: Copyright (C) 2024-2027 SkyEye_FAST
"""GNU hexdraw text: glyphs drawn with ``#`` and ``-`` for editing in a text editor.

Each glyph starts with ``codepoint:`` followed by 16 tab-indented rows, the first on
the same line, and ends with a blank line.
"""

from unifont_utils.base import SUPPORTED_WIDTHS
from unifont_utils.glyph import Glyph
from unifont_utils.glyph_set import GlyphSet

_HEX_TO_DRAW = {
    f"{value:X}": "".join("#" if value & (8 >> bit) else "-" for bit in range(4))
    for value in range(16)
}
_DRAW_TO_BITS = str.maketrans({"#": "1", "-": "0"})


def to_hexdraw(glyphs: GlyphSet) -> str:
    """Return the glyphs as hexdraw text."""
    records = []
    for glyph in glyphs:
        pixels = "".join(_HEX_TO_DRAW[digit] for digit in glyph.hex_str)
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
            if code_point is not None:
                raise ValueError(f"U+{code_point} has {len(rows)} rows instead of 16.")
            continue
        head, sep, row = line.partition("\t")
        if not sep:
            raise ValueError(f"Expected tab-separated hexdraw row: {line!r}.")
        if head:
            if code_point is not None:
                raise ValueError(f"U+{code_point} has {len(rows)} rows instead of 16.")
            if not head.endswith(":"):
                raise ValueError(f"Malformed hexdraw header: {head!r}.")
            code_point = head[:-1]
        elif code_point is None:
            raise ValueError("Pixel rows must follow a code point.")
        rows.append(row)
        if len(rows) == 16:
            pixels = "".join(rows)
            widths = set(map(len, rows))
            if (
                len(widths) != 1
                or next(iter(widths)) not in SUPPORTED_WIDTHS
                or not set(pixels) <= {"#", "-"}
            ):
                raise ValueError(
                    f"U+{code_point}: rows must be 4, 8, 12, 16 or 20 '#' and '-' pixels."
                )
            hex_str = f"{int(pixels.translate(_DRAW_TO_BITS), 2):0{len(pixels) // 4}X}"
            glyphs.add_glyph(Glyph(code_point, hex_str))
            code_point, rows = None, []
    if code_point is not None:
        raise ValueError(f"U+{code_point} has {len(rows)} rows instead of 16.")
    return glyphs


__all__ = ["from_hexdraw", "to_hexdraw"]
