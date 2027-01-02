# @Author: SkyEye_FAST <skyeyefast@foxmail.com>
# @Copyright: Copyright (C) 2024-2027 SkyEye_FAST
"""``hex`` commands: query, edit and process ``.hex`` files."""

import json
from collections import Counter
from pathlib import Path

import click

from unifont_utils.base import format_code_point, normalize_hex
from unifont_utils.cli._options import (
    code_point,
    extended_widths,
    hex_string,
    input_path,
    output_path,
)
from unifont_utils.formats.hex import check_hex_file
from unifont_utils.formats.tables import read_blocks, read_combining
from unifont_utils.glyph_set import GlyphSet
from unifont_utils.operations import (
    add_combining_circles,
    coverage,
    diff_glyph_sets,
    merge_glyph_sets,
    page_counts,
    rotate_glyph,
    select_hangul,
    select_range,
)


@click.group(name="hex")
def hex_group() -> None:
    """Query, edit and process .hex files."""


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
@extended_widths
@_edit_output
def hex_add(
    path: str, code_point: str, hex_str: str, extended: bool, output: str | None, overwrite: bool
) -> None:
    """Add a glyph."""
    glyphs = GlyphSet.load_hex_file(path, extended=extended)
    glyphs.add_glyph((code_point, normalize_hex(hex_str, extended=extended)))
    target = _save_edit(glyphs, path, output, overwrite)
    click.echo(f"Added {format_code_point(code_point)} and saved to: {target}")


@hex_group.command(name="replace")
@input_path()
@code_point
@hex_string
@extended_widths
@_edit_output
def hex_replace(
    path: str, code_point: str, hex_str: str, extended: bool, output: str | None, overwrite: bool
) -> None:
    """Replace the bitmap of a glyph."""
    glyphs = GlyphSet.load_hex_file(path, extended=extended)
    glyphs.update_glyph((code_point, normalize_hex(hex_str, extended=extended)))
    target = _save_edit(glyphs, path, output, overwrite)
    click.echo(f"Replaced {format_code_point(code_point)} and saved to: {target}")


@hex_group.command(name="delete")
@input_path()
@code_point
@extended_widths
@_edit_output
def hex_delete(
    path: str, code_point: str, extended: bool, output: str | None, overwrite: bool
) -> None:
    """Delete a glyph."""
    glyphs = GlyphSet.load_hex_file(path, extended=extended)
    glyphs.remove_glyph(code_point)
    target = _save_edit(glyphs, path, output, overwrite)
    click.echo(f"Deleted {format_code_point(code_point)} and saved to: {target}")


@hex_group.command(name="view")
@input_path()
@code_point
@extended_widths
def hex_view(path: str, code_point: str, extended: bool) -> None:
    """Draw a glyph in the terminal."""
    from unifont_utils.display import print_glyph

    glyph = GlyphSet.load_hex_file(path, extended=extended)[code_point]
    click.echo(f"{glyph.label} {glyph.unicode_name}\n")
    print_glyph(glyph, show_hex=True, show_bits=True)


@hex_group.command(name="query")
@input_path()
@code_point
@click.option("--pure/--verbose", default=False, help="Print only the .hex bitmap.")
@extended_widths
def hex_query(path: str, code_point: str, pure: bool, extended: bool) -> None:
    """Print the .hex bitmap of a glyph."""
    glyph = GlyphSet.load_hex_file(path, extended=extended)[code_point]
    click.echo(glyph.hex_str if pure else f"{glyph.label}: {glyph.hex_str}")


@hex_group.command(name="check")
@input_path()
@extended_widths
def hex_check(path: str, extended: bool) -> None:
    """Check for malformed, duplicate and unsorted records; exit with 1 if any are found."""
    issues = check_hex_file(path, extended=extended)
    if issues:
        raise click.ClickException("\n".join(issues))
    click.echo("The file is valid and sorted, with no duplicate code points.")


@hex_group.command(name="merge")
@click.argument("paths", nargs=-1, required=True, type=click.Path(exists=True, dir_okay=False))
@extended_widths
@output_path
def hex_merge(paths: tuple[str, ...], extended: bool, output: str) -> None:
    """Merge files in order; glyphs in later files replace earlier ones."""
    sets = [GlyphSet.load_hex_file(path, extended=extended) for path in paths]
    merge_glyph_sets(*sets).save_hex_file(output)


@hex_group.command(name="subset")
@input_path()
@click.option("--start", required=True, help="First code point of the range.")
@click.option("--end", required=True, help="Last code point of the range.")
@extended_widths
@output_path
def hex_subset(path: str, start: str, end: str, extended: bool, output: str) -> None:
    """Extract an inclusive code point range."""
    select_range(GlyphSet.load_hex_file(path, extended=extended), start, end).save_hex_file(output)


@hex_group.command(name="stats")
@input_path()
@click.option(
    "--blocks",
    type=click.Path(exists=True, dir_okay=False),
    help="Unicode Blocks.txt, to report the glyphs defined in each block.",
)
@extended_widths
def hex_stats(path: str, blocks: str | None, extended: bool) -> None:
    """Print glyph counts by width, by page and optionally by block as JSON."""
    glyphs = GlyphSet.load_hex_file(path, extended=extended)
    report: dict[str, object] = {
        "glyphs": len(glyphs),
        "widths": dict(sorted(Counter(glyph.width for glyph in glyphs).items())),
        "pages": {f"{page:04X}": count for page, count in page_counts(glyphs).items()},
    }
    if blocks:
        report["blocks"] = coverage(glyphs, read_blocks(blocks))
    click.echo(json.dumps(report, ensure_ascii=False, indent=2))


@hex_group.command(name="diff")
@click.argument("before", type=click.Path(exists=True, dir_okay=False))
@click.argument("after", type=click.Path(exists=True, dir_okay=False))
@extended_widths
def hex_diff(before: str, after: str, extended: bool) -> None:
    """Print the code points added, removed and changed between two files as JSON."""
    changes = diff_glyph_sets(
        GlyphSet.load_hex_file(before, extended=extended),
        GlyphSet.load_hex_file(after, extended=extended),
    )
    click.echo(json.dumps(changes, indent=2))


@hex_group.command(name="rotate")
@input_path()
@click.option(
    "--turns",
    "-n",
    type=int,
    default=1,
    show_default=True,
    help="Clockwise quarter turns; 0 only centers glyphs up to 16 pixels wide in 16x16 cells.",
)
@extended_widths
@output_path
def hex_rotate(path: str, turns: int, extended: bool, output: str) -> None:
    """Rotate every glyph (widths up to 16 pixels)."""
    glyphs = GlyphSet.load_hex_file(path, extended=extended)
    GlyphSet(rotate_glyph(glyph, turns) for glyph in glyphs).save_hex_file(output)


@hex_group.command(name="circles")
@input_path()
@click.option(
    "--combining",
    required=True,
    type=click.Path(exists=True, dir_okay=False),
    help="GNU Unifont combining.txt listing combining code points and offsets.",
)
@click.option(
    "--nonprinting",
    type=click.Path(exists=True, dir_okay=False),
    help=".hex file of nonprinting glyphs that get no circle.",
)
@extended_widths
@output_path
def hex_circles(
    path: str, combining: str, nonprinting: str | None, extended: bool, output: str
) -> None:
    """Draw dashed circles on combining glyphs (8 or 16 pixels wide), as GNU Unifont does."""
    excluded = (
        GlyphSet.load_hex_file(nonprinting, extended=extended).code_points if nonprinting else []
    )
    glyphs = GlyphSet.load_hex_file(path, extended=extended)
    add_combining_circles(glyphs, read_combining(combining), excluded).save_hex_file(output)


@hex_group.command(name="hangul")
@input_path()
@click.option(
    "--kind", type=click.Choice(["no-final", "ksx1001"]), default="no-final", show_default=True
)
@extended_widths
@output_path
def hex_hangul(path: str, kind: str, extended: bool, output: str) -> None:
    """Extract Hangul syllables without a final consonant, or the KS X 1001 syllables."""
    glyphs = GlyphSet.load_hex_file(path, extended=extended)
    select_hangul(glyphs, ksx=kind == "ksx1001").save_hex_file(output)
