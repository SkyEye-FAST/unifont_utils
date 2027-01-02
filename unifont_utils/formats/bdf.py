# @Author: SkyEye_FAST <skyeyefast@foxmail.com>
# @Copyright: Copyright (C) 2024-2026 SkyEye_FAST
"""Unicode BDF bitmap fonts with Unifont's 16-pixel cell: 14 pixels ascent, 2 descent."""

import io
import re
from collections.abc import Iterable, Iterator
from pathlib import Path

from unifont_utils._io import atomic_write
from unifont_utils.base import SUPPORTED_WIDTHS, FilePath
from unifont_utils.glyph import Glyph
from unifont_utils.glyph_set import GlyphSet

_HEX_DIGITS = re.compile(r"[0-9A-Fa-f]+")


def _iter_bdf_lines(glyphs: GlyphSet, family: str = "Unifont") -> Iterator[str]:
    """Yield each line of a BDF 2.1 font terminated with a newline."""
    xlfd_family = "".join(char if char.isalnum() else "_" for char in family)
    safe_family = family.replace("\r", " ").replace("\n", " ").replace('"', '""')
    bbox_width = max(16, max((glyph.width for glyph in glyphs), default=16))
    yield from (
        "STARTFONT 2.1\n",
        f"FONT -misc-{xlfd_family}-medium-r-normal--16-160-75-75-c-80-iso10646-1\n",
        "SIZE 16 75 75\n",
        f"FONTBOUNDINGBOX {bbox_width} 16 0 -2\n",
        "STARTPROPERTIES 8\n",
        f'FAMILY_NAME "{safe_family}"\n',
        'WEIGHT_NAME "Medium"\n',
        'SLANT "R"\n',
        'SPACING "C"\n',
        'CHARSET_REGISTRY "ISO10646"\n',
        'CHARSET_ENCODING "1"\n',
        "FONT_ASCENT 14\n",
        "FONT_DESCENT 2\n",
        "ENDPROPERTIES\n",
        f"CHARS {len(glyphs)}\n",
    )
    for glyph in glyphs:
        width, digits = glyph.width, glyph.width // 4
        hex_str = glyph.hex_str
        yield f"STARTCHAR U+{glyph.code_point}\n"
        yield f"ENCODING {int(glyph.code_point, 16)}\n"
        yield f"SWIDTH {width * 1000 // 16} 0\n"
        yield f"DWIDTH {width} 0\n"
        yield f"BBX {width} 16 0 -2\n"
        yield "BITMAP\n"
        pad = "0" if digits % 2 else ""
        for y in range(16):
            yield f"{hex_str[y * digits : (y + 1) * digits]}{pad}\n"
        yield "ENDCHAR\n"
    yield "ENDFONT\n"


def to_bdf(glyphs: GlyphSet, family: str = "Unifont") -> str:
    """Return the glyphs as a BDF 2.1 font encoded in ISO 10646."""
    return "".join(_iter_bdf_lines(glyphs, family))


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
    if advance not in SUPPORTED_WIDTHS or x_offset < 0 or x_offset + width > advance:
        raise ValueError(
            f"BDF format only supports 4, 8, 12, 16 or 20 pixel widths; "
            f"glyph {code} has advance width {advance}."
        )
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


def _parse_bdf_lines(lines: Iterable[str], *, require_complete: bool = False) -> GlyphSet:
    """Parse BDF lines, optionally requiring ``STARTFONT``, ``CHARS`` and ``ENDFONT``."""
    glyphs = GlyphSet()
    ascent = 14
    saw_startfont = False
    declared_chars: int | None = None
    char_count = 0
    saw_endfont = False
    in_char = False
    properties: dict[str, str] = {}
    rows: list[str] | None = None
    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        parts = stripped.split(None, 1)
        key = parts[0]
        value = parts[1] if len(parts) > 1 else ""
        if key == "COMMENT":
            continue
        if saw_endfont:
            raise ValueError(f"Unexpected content after ENDFONT: {key!r}.")
        if rows is not None:
            if key == "ENDCHAR":
                glyph = _cell_glyph(properties, rows, ascent)
                if glyph is not None:
                    glyphs.add_glyph(glyph)
                char_count += 1
                rows = None
                in_char = False
            elif key in {"STARTCHAR", "ENDFONT"}:
                raise ValueError("Missing ENDCHAR after BITMAP.")
            else:
                rows.append(stripped)
        elif require_complete and not saw_startfont and key != "STARTFONT":
            raise ValueError("Missing STARTFONT.")
        elif key == "STARTFONT" and not in_char:
            if saw_startfont:
                raise ValueError("Duplicate STARTFONT.")
            if not value:
                raise ValueError("Missing BDF version after STARTFONT.")
            saw_startfont = True
        elif key == "CHARS" and not in_char:
            if declared_chars is not None:
                raise ValueError("Duplicate CHARS.")
            if len(value.split()) != 1:
                raise ValueError(f"Invalid BDF CHARS: {value!r}.")
            count = int(value)
            if count < 0:
                raise ValueError(f"Invalid BDF CHARS: {value!r}.")
            declared_chars = count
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
            saw_endfont = True
        elif in_char:
            properties[key] = value
    if rows is not None:
        raise ValueError("Missing ENDCHAR after BITMAP.")
    if in_char:
        raise ValueError("Missing ENDCHAR after STARTCHAR.")
    if require_complete:
        if not saw_startfont:
            raise ValueError("Missing STARTFONT.")
        if declared_chars is None:
            raise ValueError("Missing CHARS.")
        if not saw_endfont:
            raise ValueError("Missing ENDFONT.")
    if declared_chars is not None and char_count != declared_chars:
        raise ValueError(f"Expected {declared_chars} glyphs from CHARS, got {char_count}.")
    return glyphs


def from_bdf(text: str) -> GlyphSet:
    """Parse a Unicode BDF font or fragment whose glyphs fit in 8x16 or 16x16 cells.

    Bounding boxes are placed at their offsets; glyphs that do not fit are rejected
    rather than scaled or clipped, and unencoded glyphs are skipped.

    Raises:
        ValueError: If a glyph does not fit in the cell, has invalid properties or
            bitmap rows, has an unclosed STARTCHAR/BITMAP block, or does not match
            a declared ``CHARS`` count.
    """
    return _parse_bdf_lines(io.StringIO(text), require_complete=False)


def load_bdf_file(file_path: FilePath) -> GlyphSet:
    """Load and validate a complete Unicode BDF file.

    Raises:
        ValueError: If the file is missing ``STARTFONT``, ``CHARS`` or ``ENDFONT``,
            has a mismatched glyph count, or contains invalid glyph records.
    """
    with Path(file_path).open(encoding="utf-8") as file:
        return _parse_bdf_lines(file, require_complete=True)


def save_bdf_file(glyphs: GlyphSet, file_path: FilePath, family: str = "Unifont") -> None:
    """Save the glyphs as a BDF file."""
    with atomic_write(file_path, encoding="utf-8", newline="\n") as file:
        file.writelines(_iter_bdf_lines(glyphs, family))


__all__ = ["from_bdf", "load_bdf_file", "save_bdf_file", "to_bdf"]
