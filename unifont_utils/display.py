# @Author: SkyEye_FAST <skyeyefast@foxmail.com>
# @Copyright: Copyright (C) 2024-2026 SkyEye_FAST
"""Draw glyphs and glyph differences in the terminal with Rich."""

from rich.console import Console
from rich.table import Table
from rich.text import Text

from unifont_utils.colors import TRANSPARENT, WHITE, ColorScheme
from unifont_utils.glyph import Glyph
from unifont_utils.operations import diff_glyphs


def _style(color: tuple[int, int, int, int]) -> str:
    if color == TRANSPARENT:
        return ""
    return "on white" if color == WHITE else "on black"


def _rows(marks: list[str], width: int, styles: dict[str, str]) -> list[Text]:
    rows = []
    for y in range(16):
        row = Text()
        for mark in marks[y * width : (y + 1) * width]:
            row.append("  ", style=styles[mark])
        rows.append(row)
    return rows


def print_glyph(
    glyph: Glyph,
    *,
    color_scheme: str | ColorScheme = ColorScheme.BLACK_AND_WHITE,
    show_hex: bool = False,
    show_bits: bool = False,
    console: Console | None = None,
) -> None:
    """Print a glyph, optionally preceded by the ``.hex`` digits or bits of each row.

    Output goes to ``console``, or to a new Rich console writing to standard output.
    """
    scheme = ColorScheme(color_scheme)
    styles = {"0": _style(scheme.background), "1": _style(scheme.foreground)}
    bits = "".join(map(str, glyph.data))
    digits = glyph.width // 4
    console = console or Console()
    for y, row in enumerate(_rows(list(bits), glyph.width, styles)):
        prefix = []
        if show_hex:
            prefix.append(glyph.hex_str[y * digits : (y + 1) * digits])
        if show_bits:
            prefix.append(bits[y * glyph.width : (y + 1) * glyph.width])
        console.print(Text("\t".join([*prefix, ""])) + row if prefix else row)


def print_diff(
    glyph_a: Glyph | str,
    glyph_b: Glyph | str,
    *,
    color_scheme: str | ColorScheme = ColorScheme.BLACK_AND_WHITE,
    console: Console | None = None,
) -> None:
    """Print two same-sized glyphs side by side with added and removed pixels highlighted.

    Output goes to ``console``, or to a new Rich console writing to standard output.
    """
    scheme = ColorScheme(color_scheme)
    styles = {
        "0": _style(scheme.background),
        "1": _style(scheme.foreground),
        "+": "on green",
        "-": "on red",
    }
    marks = diff_glyphs(glyph_a, glyph_b)
    width = len(marks) // 16
    before = ["1" if mark in "-1" else "0" for mark in marks]
    after = ["1" if mark in "+1" else "0" for mark in marks]

    table = Table()
    for title in ("Before", "Diff", "After"):
        table.add_column(title)
    for row in zip(*(_rows(data, width, styles) for data in (before, marks, after)), strict=True):
        table.add_row(*row)
    (console or Console()).print(table)


__all__ = ["print_diff", "print_glyph"]
