# @Author: SkyEye_FAST <skyeyefast@foxmail.com>
# @Copyright: Copyright (C) 2024-2026 SkyEye_FAST
"""TrueType and CFF OpenType fonts that draw every pixel as a square outline."""

from collections.abc import Mapping

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.ttGlyphPen import TTGlyphPen

from unifont_utils.base import CodePoint, CodePoints, FilePath, normalize_code_point
from unifont_utils.glyph import Glyph
from unifont_utils.glyph_set import GlyphSet

PIXEL = 64
"""Font units per pixel; 16 pixels make the 1024-unit em square."""


def _emit_rect(
    pen,
    left_px: int,
    right_px: int,
    top_row: int,
    bottom_row: int,
    x_offset: int,
    *,
    clockwise: bool,
) -> None:
    left, right = (left_px + x_offset) * PIXEL, (right_px + x_offset) * PIXEL
    bottom, top = (14 - bottom_row) * PIXEL, (14 - top_row) * PIXEL
    points = [(left, bottom), (left, top), (right, top), (right, bottom)]
    if not clockwise:
        points.reverse()
    pen.moveTo(points[0])
    for point in points[1:]:
        pen.lineTo(point)
    pen.closePath()


def _draw(pen, glyph: Glyph, x_offset: int, *, clockwise: bool) -> int:
    """Draw maximal vertical runs of identical horizontal pixel spans; return LSB."""
    data, width = glyph.data, glyph.width
    leftmost = None
    active: dict[tuple[int, int], int] = {}
    for y in range(16):
        row_runs: set[tuple[int, int]] = set()
        x = 0
        row_offset = y * width
        while x < width:
            if not data[row_offset + x]:
                x += 1
                continue
            start = x
            while x < width and data[row_offset + x]:
                x += 1
            leftmost = start if leftmost is None else min(leftmost, start)
            row_runs.add((start, x))
        for span in [span for span in active if span not in row_runs]:
            _emit_rect(pen, span[0], span[1], active.pop(span), y, x_offset, clockwise=clockwise)
        for span in sorted(row_runs):
            active.setdefault(span, y)
    for span, start_y in sorted(active.items()):
        _emit_rect(pen, span[0], span[1], start_y, 16, x_offset, clockwise=clockwise)
    return 0 if leftmost is None else (leftmost + x_offset) * PIXEL


def save_opentype(
    glyphs: GlyphSet,
    file_path: FilePath,
    *,
    family: str = "Unifont",
    font_format: str = "ttf",
    combining: Mapping[CodePoint, int] | None = None,
    nonprinting: CodePoints = (),
) -> None:
    """Save the glyphs as a TrueType (``ttf``) or CFF OpenType (``otf``) font.

    Combining glyphs are shifted by their pixel offsets from GNU Unifont's
    ``combining.txt``. Combining and nonprinting glyphs have zero advance width. No
    anchors, bitmap strikes or smoothing are generated.

    Raises:
        ValueError: If the format is unknown or there are more than 65534 glyphs, the
            OpenType limit minus the ``.notdef`` glyph.
    """
    if font_format not in {"ttf", "otf"}:
        raise ValueError("The font format must be ttf or otf.")
    if len(glyphs) > 0xFFFE:
        raise ValueError("OpenType fonts hold at most 65534 glyphs; select a subset first.")
    is_ttf = font_format == "ttf"
    offsets = {normalize_code_point(code): offset for code, offset in (combining or {}).items()}
    zero_width = {normalize_code_point(code) for code in nonprinting} | offsets.keys()

    names = {".notdef": Glyph(0, "0" * 32)} | {f"uni{g.code_point}": g for g in glyphs}
    outlines = {}
    metrics = {}
    for name, glyph in names.items():
        notdef = name == ".notdef"
        advance = 0 if not notdef and glyph.code_point in zero_width else glyph.width * PIXEL
        offset = 0 if notdef else offsets.get(glyph.code_point, 0)
        pen = TTGlyphPen(None) if is_ttf else T2CharStringPen(advance, None)
        left_side_bearing = _draw(pen, glyph, offset, clockwise=is_ttf)
        outlines[name] = pen.glyph() if is_ttf else pen.getCharString()
        metrics[name] = (advance, left_side_bearing)

    ascii_stem = "".join(char for char in family if char.isascii() and char.isalnum())[:54]
    cff_family = (
        "".join(char for char in family if char.isascii() and char.isprintable()).strip()
        or ascii_stem
        or "Unifont"
    )
    ps_name = (ascii_stem or "Unifont") + "-Regular"
    builder = FontBuilder(16 * PIXEL, isTTF=is_ttf)
    builder.setupGlyphOrder(list(names))
    builder.setupCharacterMap({int(g.code_point, 16): f"uni{g.code_point}" for g in glyphs})
    if is_ttf:
        builder.setupGlyf(outlines)
    else:
        font_info = {"FullName": cff_family, "FamilyName": cff_family, "Weight": "Regular"}
        builder.setupCFF(ps_name, font_info, outlines, {})
    builder.setupHorizontalMetrics(metrics)
    builder.setupHorizontalHeader(ascent=14 * PIXEL, descent=-2 * PIXEL)
    builder.setupNameTable(
        {
            "familyName": family,
            "styleName": "Regular",
            "psName": ps_name,
            "fullName": f"{family} Regular",
            "version": "Version 1.000",
            "uniqueFontIdentifier": f"{ps_name};1.000",
        }
    )
    builder.setupOS2(
        sTypoAscender=14 * PIXEL,
        sTypoDescender=-2 * PIXEL,
        sTypoLineGap=0,
        usWinAscent=14 * PIXEL,
        usWinDescent=2 * PIXEL,
    )
    builder.setupPost()
    builder.save(str(file_path))


__all__ = ["save_opentype"]
