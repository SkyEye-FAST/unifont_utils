# @Author: SkyEye_FAST <skyeyefast@foxmail.com>
# @Copyright: Copyright (C) 2024-2026 SkyEye_FAST
"""``hex`` commands: query and edit ``.hex`` files."""

from pathlib import Path

import click

from unifont_utils.base import format_code_point
from unifont_utils.cli._options import code_point, hex_string, input_path
from unifont_utils.display import print_glyph
from unifont_utils.glyph_set import GlyphSet


@click.group(name="hex")
def hex_group() -> None:
    """Query and edit .hex files."""


def _edit_output(function):
    """Add the ``--output`` and ``--overwrite`` options of commands that edit a file."""
    function = click.option(
        "--overwrite/--no-overwrite",
        default=False,
        show_default=True,
        help="Overwrite the input file when no --output is given.",
    )(function)
    return click.option(
        "--output",
        "-o",
        type=click.Path(dir_okay=False),
        help="Output file. Defaults to <name>_edited.hex unless --overwrite is given.",
    )(function)


def _save_edit(glyphs: GlyphSet, path: str, output: str | None, overwrite: bool) -> str:
    """Save an edited set and return the path written."""
    source = Path(path)
    target = output or (path if overwrite else str(source.with_name(f"{source.stem}_edited.hex")))
    glyphs.save_hex_file(target)
    return target


@hex_group.command(name="add")
@input_path()
@code_point
@hex_string
@_edit_output
def hex_add(path: str, code_point: str, hex_str: str, output: str | None, overwrite: bool) -> None:
    """Add a glyph."""
    glyphs = GlyphSet.load_hex_file(path)
    glyphs.add_glyph((code_point, hex_str))
    target = _save_edit(glyphs, path, output, overwrite)
    click.echo(f"Added {format_code_point(code_point)} and saved to: {target}")


@hex_group.command(name="replace")
@input_path()
@code_point
@hex_string
@_edit_output
def hex_replace(
    path: str, code_point: str, hex_str: str, output: str | None, overwrite: bool
) -> None:
    """Replace the bitmap of a glyph."""
    glyphs = GlyphSet.load_hex_file(path)
    glyphs.update_glyph((code_point, hex_str))
    target = _save_edit(glyphs, path, output, overwrite)
    click.echo(f"Replaced {format_code_point(code_point)} and saved to: {target}")


@hex_group.command(name="delete")
@input_path()
@code_point
@_edit_output
def hex_delete(path: str, code_point: str, output: str | None, overwrite: bool) -> None:
    """Delete a glyph."""
    glyphs = GlyphSet.load_hex_file(path)
    glyphs.remove_glyph(code_point)
    target = _save_edit(glyphs, path, output, overwrite)
    click.echo(f"Deleted {format_code_point(code_point)} and saved to: {target}")


@hex_group.command(name="view")
@input_path()
@code_point
def hex_view(path: str, code_point: str) -> None:
    """Draw a glyph in the terminal."""
    glyph = GlyphSet.load_hex_file(path)[code_point]
    click.echo(f"{glyph.label} {glyph.unicode_name}\n")
    print_glyph(glyph, show_hex=True, show_bits=True)


@hex_group.command(name="query")
@input_path()
@code_point
@click.option("--pure/--verbose", default=False, help="Print only the .hex bitmap.")
def hex_query(path: str, code_point: str, pure: bool) -> None:
    """Print the .hex bitmap of a glyph."""
    glyph = GlyphSet.load_hex_file(path)[code_point]
    click.echo(glyph.hex_str if pure else f"{glyph.label}: {glyph.hex_str}")
