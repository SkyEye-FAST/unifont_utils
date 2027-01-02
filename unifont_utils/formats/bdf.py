# @Author: SkyEye_FAST <skyeyefast@foxmail.com>
# @Copyright: Copyright (C) 2024-2026 SkyEye_FAST
"""Unicode BDF bitmap fonts with Unifont's 16-pixel cell: 14 pixels ascent, 2 descent."""

from pathlib import Path

from unifont_utils.base import FilePath
from unifont_utils.glyph import Glyph
from unifont_utils.glyph_set import GlyphSet


def to_bdf(glyphs: GlyphSet, family: str = "Unifont") -> str:
    """Return the glyphs as a BDF 2.1 font encoded in ISO 10646."""
    xlfd_family = "".join(char if char.isalnum() else "_" for char in family)
    lines = [
        "STARTFONT 2.1",
        f"FONT -misc-{xlfd_family}-medium-r-normal--16-160-75-75-c-80-iso10646-1",
        "SIZE 16 75 75",
        "FONTBOUNDINGBOX 16 16 0 -2",
        "STARTPROPERTIES 8",
        f'FAMILY_NAME "{family}"',
        'WEIGHT_NAME "Medium"',
        'SLANT "R"',
        'SPACING "C"',
        'CHARSET_REGISTRY "ISO10646"',
        'CHARSET_ENCODING "1"',
        "FONT_ASCENT 14",
        "FONT_DESCENT 2",
        "ENDPROPERTIES",
        f"CHARS {len(glyphs)}",
    ]
    for glyph in glyphs:
        width, digits = glyph.width, glyph.width // 4
        lines += [
            f"STARTCHAR U+{glyph.code_point}",
            f"ENCODING {int(glyph.code_point, 16)}",
            f"SWIDTH {width * 1000 // 16} 0",
            f"DWIDTH {width} 0",
            f"BBX {width} 16 0 -2",
            "BITMAP",
            *(glyph.hex_str[y * digits : (y + 1) * digits] for y in range(16)),
            "ENDCHAR",
        ]
    lines.append("ENDFONT")
    return "\n".join(lines) + "\n"


def _cell_glyph(properties: dict[str, str], rows: list[str], ascent: int) -> Glyph | None:
    """Place a glyph's bounding box in an 8x16 or 16x16 cell; skip unencoded glyphs."""
    code = int(properties["ENCODING"].split()[-1])
    if code == -1:
        return None
    width, height, x_offset, y_offset = map(int, properties["BBX"].split())
    advance = int(properties["DWIDTH"].split()[0])
    top = ascent - y_offset - height
    if advance not in {8, 16} or x_offset < 0 or x_offset + width > advance:
        raise ValueError(f"Glyph {code} is not 8 or 16 pixels wide.")
    if top < 0 or top + height > 16:
        raise ValueError(f"Glyph {code} does not fit in 16 rows.")
    if len(rows) != height:
        raise ValueError(f"Glyph {code}: expected {height} bitmap rows, got {len(rows)}.")
    data = [0] * (advance * 16)
    for y, row in enumerate(rows):
        bits = int(row, 16)
        for x in range(width):
            data[(top + y) * advance + x_offset + x] = (bits >> (len(row) * 4 - 1 - x)) & 1
    return Glyph.from_data(code, data)


def from_bdf(text: str) -> GlyphSet:
    """Parse a Unicode BDF font whose glyphs fit in 8x16 or 16x16 cells.

    Bounding boxes are placed at their offsets; glyphs that do not fit are rejected
    rather than scaled or clipped, and unencoded glyphs are skipped.

    Raises:
        ValueError: If a glyph does not fit in the cell or its bitmap is incomplete
            or has extra rows.
    """
    glyphs = GlyphSet()
    ascent = 14
    properties: dict[str, str] = {}
    rows: list[str] | None = None
    for line in text.splitlines():
        key, _, value = line.strip().partition(" ")
        if rows is not None:
            if not key or key.split(maxsplit=1)[0] == "COMMENT":
                continue
            if key != "ENDCHAR":
                rows.append(key)
                continue
            glyph = _cell_glyph(properties, rows, ascent)
            if glyph is not None:
                glyphs.add_glyph(glyph)
            rows = None
        elif key == "FONT_ASCENT":
            ascent = int(value)
        elif key == "STARTCHAR":
            properties = {}
        elif key == "BITMAP":
            rows = []
        else:
            properties[key] = value
    if rows is not None:
        raise ValueError("Missing ENDCHAR after BITMAP.")
    return glyphs


def load_bdf_file(file_path: FilePath) -> GlyphSet:
    """Load a Unicode BDF file."""
    return from_bdf(Path(file_path).read_text(encoding="utf-8"))


def save_bdf_file(glyphs: GlyphSet, file_path: FilePath, family: str = "Unifont") -> None:
    """Save the glyphs as a BDF file."""
    Path(file_path).write_text(to_bdf(glyphs, family), encoding="utf-8", newline="\n")


__all__ = ["from_bdf", "load_bdf_file", "save_bdf_file", "to_bdf"]
