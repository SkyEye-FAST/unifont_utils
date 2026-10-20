# @Author: SkyEye_FAST <skyeyefast@foxmail.com>
# @Copyright: Copyright (C) 2024-2026 SkyEye_FAST
"""``convert`` commands: glyph and page images."""

import click

from unifont_utils.cli._options import (
    color_scheme,
    hex_string,
    image_format,
    input_path,
    output_path,
)
from unifont_utils.colors import ColorScheme
from unifont_utils.formats.image import load_glyph_image, save_glyph_image
from unifont_utils.formats.page import image_to_hex_page, save_page_image
from unifont_utils.glyph import Glyph
from unifont_utils.glyph_set import GlyphSet

page_option = click.option(
    "--page", "-g", required=True, help="Hexadecimal page number, such as 00 or 4E."
)


@click.group()
def convert() -> None:
    """Convert glyphs to and from images."""


@convert.group()
def single() -> None:
    """Convert one glyph between a .hex bitmap and an image."""


@single.command(name="hex2img")
@hex_string
@output_path
@image_format
@color_scheme("Image colors.  [default: black_and_white]")
def single_hex2img(
    hex_str: str, output: str, img_format: str | None, color_scheme: str | None
) -> None:
    """Save a .hex bitmap as an image."""
    scheme = color_scheme or ColorScheme.BLACK_AND_WHITE
    save_glyph_image(Glyph(0, hex_str), output, scheme, img_format)
    click.echo(f"Saved to: {output}")


@single.command(name="img2hex")
@input_path("Input 8x16 or 16x16 image.")
@color_scheme("Image colors; detected from the image when omitted.")
def single_img2hex(path: str, color_scheme: str | None) -> None:
    """Print the .hex bitmap of an image."""
    click.echo(load_glyph_image(0, path, color_scheme).hex_str)


@convert.group()
def page() -> None:
    """Convert 256-code-point pages between .hex files and unihex2bmp images."""


@page.command(name="hex2img")
@input_path()
@page_option
@output_path
@image_format
@color_scheme("Image colors.  [default: black_and_white]")
def page_hex2img(
    path: str, page: str, output: str, img_format: str | None, color_scheme: str | None
) -> None:
    """Draw a page of a .hex file."""
    glyphs = GlyphSet.load_hex_file(path)
    scheme = color_scheme or ColorScheme.BLACK_AND_WHITE
    save_page_image(glyphs, page, output, color_scheme=scheme, img_format=img_format)
    click.echo(f"Saved page {page.upper()} to: {output}")


@page.command(name="img2hex")
@input_path("Input page image.")
@page_option
@output_path
@color_scheme("Image colors; detected from the image when omitted.")
def page_img2hex(path: str, page: str, output: str, color_scheme: str | None) -> None:
    """Read the glyphs of a page image into a .hex file."""
    glyphs = image_to_hex_page(path, page, color_scheme=color_scheme)
    glyphs.save_hex_file(output)
    click.echo(f"Extracted {len(glyphs)} glyphs to: {output}")
