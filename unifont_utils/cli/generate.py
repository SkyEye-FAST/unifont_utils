# @Author: SkyEye_FAST <skyeyefast@foxmail.com>
# @Copyright: Copyright (C) 2024-2027 SkyEye_FAST
"""``generate`` commands: glyphs drawn by algorithm."""

import click

from unifont_utils.cli._options import output_path
from unifont_utils.formats.tables import read_ranges
from unifont_utils.generators import braille_glyphs, fill_ranges, kinya_glyphs


@click.group()
def generate() -> None:
    """Generate code point boxes, Braille and Kinya glyphs."""


@generate.command(name="filler")
@click.option(
    "--range",
    "-r",
    "ranges",
    nargs=2,
    multiple=True,
    metavar="START END",
    help="Inclusive code point range; repeat for more ranges.",
)
@click.option(
    "--file",
    "ranges_file",
    type=click.Path(exists=True, dir_okay=False),
    help="GNU unihexfill range file.",
)
@output_path
def generate_filler(
    ranges: tuple[tuple[str, str], ...], ranges_file: str | None, output: str
) -> None:
    """Generate boxes showing each code point, as GNU unihexfill does."""
    all_ranges = [*ranges, *(read_ranges(ranges_file) if ranges_file else [])]
    if not all_ranges:
        raise click.UsageError("Give at least one --range or a --file.")
    fill_ranges(all_ranges).save_hex_file(output)


@generate.command(name="braille")
@output_path
def generate_braille(output: str) -> None:
    """Generate the Braille patterns U+2800..U+28FF, as GNU hexbraille does."""
    braille_glyphs().save_hex_file(output)


@generate.command(name="kinya")
@output_path
def generate_kinya(output: str) -> None:
    """Generate the 3696 CSUR Kinya syllables, as GNU hexkinya does."""
    kinya_glyphs().save_hex_file(output)
