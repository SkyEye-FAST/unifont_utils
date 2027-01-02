# @Author: SkyEye_FAST <skyeyefast@foxmail.com>
# @Copyright: Copyright (C) 2024-2026 SkyEye_FAST
"""Options shared by several commands."""

import click

from unifont_utils.colors import ColorScheme


def input_path(description: str = "Input .hex file."):
    """Return a required ``--path`` option for an existing file."""
    return click.option(
        "--path",
        "-p",
        required=True,
        type=click.Path(exists=True, dir_okay=False),
        help=description,
    )


def color_scheme(description: str):
    """Return a ``--color_scheme`` option."""
    return click.option(
        "--color_scheme",
        "-c",
        type=click.Choice([scheme.value for scheme in ColorScheme]),
        help=description,
    )


output_path = click.option(
    "--output", "-o", required=True, type=click.Path(dir_okay=False), help="Output file."
)
code_point = click.option("--code_point", "-c", required=True, help="Hexadecimal code point.")
hex_string = click.option("--hex", "-s", "hex_str", required=True, help=".hex bitmap digits.")
image_format = click.option(
    "--format", "-f", "img_format", help="Pillow image format; defaults to the file extension."
)
extended_widths = click.option(
    "--extended",
    is_flag=True,
    default=False,
    help="Allow extended 4-, 12- and 20-pixel glyph widths in .hex files.",
)
