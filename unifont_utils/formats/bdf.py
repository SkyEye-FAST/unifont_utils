# @Author: SkyEye_FAST <skyeyefast@foxmail.com>
# @Copyright: Copyright (C) 2024-2026 SkyEye_FAST
"""Unicode BDF bitmap fonts with Unifont's 16-pixel cell: 14 pixels ascent, 2 descent."""

import re
from pathlib import Path

from unifont_utils.base import FilePath
from unifont_utils.glyph import Glyph
from unifont_utils.glyph_set import GlyphSet

_HEX_DIGITS = re.compile(r"[0-9A-Fa-f]+")


def to_bdf(glyphs: GlyphSet, family: str = "Unifont") -> str:
    """Return the glyphs as a BDF 2.1 font encoded in ISO 10646."""
    xlfd_family = "".join(char if char.isalnum() else "_" for char in family)
    safe_family = family.replace("\r", " ").replace("\n", " ").replace('"', '""')
    lines = [
        "STARTFONT 2.1",
        f"FONT -misc-{xlfd_family}-medium-r-normal--16-160-75-75-c-80-iso10646-1",
        "SIZE 16 75 75",
        "FONTBOUNDINGBOX 16 16 0 -2",
        "STARTPROPERTIES 8",
        f'FAMILY_NAME "{safe_family}"',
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
    for key in ("ENCODING", "BBX", "DWIDTH"):
        if key not in properties:
            raise ValueError(f"Glyph is missing required BDF property {key}.")
    encoding_parts = properties["ENCODING"].split()
    if len(encoding_parts) == 1:
        code = int(encoding_parts[0])
    elif len(encoding_parts) == 2 and encoding_parts[0] == "-1":
        code = int(encoding_parts[1])
    else:
        raise ValueError(f"Invalid BDF ENCODING: {properties['ENCODING']!r}.")
    if code == -1:
        return None
    bbx_parts = properties["BBX"].split()
    if len(bbx_parts) != 4:
        raise ValueError(f"Glyph {code}: invalid BDF BBX: {properties['BBX']!r}.")
    width, height, x_offset, y_offset = map(int, bbx_parts)
    if width < 0 or height < 0:
        raise ValueError(f"Glyph {code}: negative BBX dimensions.")
    dwidth_parts = properties["DWIDTH"].split()
    if len(dwidth_parts) != 2:
        raise ValueError(f"Glyph {code}: invalid BDF DWIDTH: {properties['DWIDTH']!r}.")
    advance, _ = map(int, dwidth_parts)
    top = ascent - y_offset - height
    if advance not in {8, 16} or x_offset < 0 or x_offset + width > advance:
        raise ValueError(f"Glyph {code} is not 8 or 16 pixels wide.")
    if top < 0 or top + height > 16:
        raise ValueError(f"Glyph {code} does not fit in 16 rows.")
    if len(rows) != height:
        raise ValueError(f"Glyph {code}: expected {height} bitmap rows, got {len(rows)}.")
    expected_digits = ((width + 7) // 8) * 2
    shift_base = expected_digits * 4 - width
    mask = (1 << width) - 1
    dest_shift = advance - x_offset - width
    cell_rows = [0] * 16
    for y, row in enumerate(rows):
        if len(row) != expected_digits or not _HEX_DIGITS.fullmatch(row):
            raise ValueError(f"Glyph {code}: invalid bitmap row {row!r}.")
        cell_rows[top + y] = ((int(row, 16) >> shift_base) & mask) << dest_shift
    row_digits = advance // 4
    return Glyph(code, "".join(f"{row:0{row_digits}X}" for row in cell_rows))


def from_bdf(text: str) -> GlyphSet:
    """Parse a Unicode BDF font whose glyphs fit in 8x16 or 16x16 cells.

    Bounding boxes are placed at their offsets; glyphs that do not fit are rejected
    rather than scaled or clipped, and unencoded glyphs are skipped.

    Raises:
        ValueError: If a glyph does not fit in the cell, has invalid properties or
            bitmap rows, or has an unclosed STARTCHAR/BITMAP block.
    """
    glyphs = GlyphSet()
    ascent = 14
    in_char = False
    properties: dict[str, str] = {}
    rows: list[str] | None = None
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        parts = stripped.split(None, 1)
        key = parts[0]
        value = parts[1] if len(parts) > 1 else ""
        if key == "COMMENT":
            continue
        if rows is not None:
            if key == "ENDCHAR":
                glyph = _cell_glyph(properties, rows, ascent)
                if glyph is not None:
                    glyphs.add_glyph(glyph)
                rows = None
                in_char = False
            elif key in {"STARTCHAR", "ENDFONT"}:
                raise ValueError("Missing ENDCHAR after BITMAP.")
            else:
                rows.append(stripped)
        elif key == "FONT_ASCENT" and not in_char:
            ascent = int(value)
        elif key == "STARTCHAR":
            if in_char:
                raise ValueError("Missing ENDCHAR before STARTCHAR.")
            in_char = True
            properties = {}
        elif key == "BITMAP":
            if not in_char:
                raise ValueError("Unexpected BITMAP outside STARTCHAR.")
            rows = []
        elif key == "ENDCHAR":
            raise ValueError("Unexpected ENDCHAR without BITMAP.")
        elif key == "ENDFONT":
            if in_char:
                raise ValueError("Missing ENDCHAR before ENDFONT.")
        elif in_char:
            properties[key] = value
    if rows is not None:
        raise ValueError("Missing ENDCHAR after BITMAP.")
    if in_char:
        raise ValueError("Missing ENDCHAR after STARTCHAR.")
    return glyphs


def load_bdf_file(file_path: FilePath) -> GlyphSet:
    """Load a Unicode BDF file."""
    return from_bdf(Path(file_path).read_text(encoding="utf-8"))


def save_bdf_file(glyphs: GlyphSet, file_path: FilePath, family: str = "Unifont") -> None:
    """Save the glyphs as a BDF file."""
    Path(file_path).write_text(to_bdf(glyphs, family), encoding="utf-8", newline="\n")


__all__ = ["from_bdf", "load_bdf_file", "save_bdf_file", "to_bdf"]
