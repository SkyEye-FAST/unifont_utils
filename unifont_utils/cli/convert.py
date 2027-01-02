# @Author: SkyEye_FAST <skyeyefast@foxmail.com>
# @Copyright: Copyright (C) 2024-2026 SkyEye_FAST
"""``convert`` commands: images, pages and other font formats."""

from pathlib import Path

import click

from unifont_utils._io import atomic_write
from unifont_utils.cli._options import (
    color_scheme,
    extended_widths,
    hex_string,
    image_format,
    input_path,
    output_path,
)
from unifont_utils.colors import ColorScheme
from unifont_utils.glyph import Glyph
from unifont_utils.glyph_set import GlyphSet
from unifont_utils.operations import column_hex

page_option = click.option(
    "--page", "-g", required=True, help="Hexadecimal page number, such as 00 or 4E."
)


@click.group()
def convert() -> None:
    """Convert glyphs to and from images and other font formats."""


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
    from unifont_utils.formats.image import save_glyph_image

    scheme = color_scheme or ColorScheme.BLACK_AND_WHITE
    save_glyph_image(Glyph(0, hex_str), output, scheme, img_format)
    click.echo(f"Saved to: {output}")


@single.command(name="img2hex")
@input_path("Input 4x16, 8x16, 12x16, 16x16 or 20x16 image.")
@color_scheme("Image colors; detected from the image when omitted.")
def single_img2hex(path: str, color_scheme: str | None) -> None:
    """Print the .hex bitmap of an image."""
    from unifont_utils.formats.image import load_glyph_image

    click.echo(load_glyph_image(0, path, color_scheme).hex_str)


@convert.group()
def page() -> None:
    """Convert 256-code-point pages between .hex files and unihex2bmp images."""


@page.command(name="hex2img")
@input_path()
@page_option
@extended_widths
@output_path
@image_format
@color_scheme("Image colors.  [default: black_and_white]")
def page_hex2img(
    path: str,
    page: str,
    extended: bool,
    output: str,
    img_format: str | None,
    color_scheme: str | None,
) -> None:
    """Draw a page of a .hex file (target page glyphs must be 8 or 16 pixels wide)."""
    from unifont_utils.formats.page import save_page_image

    glyphs = GlyphSet.load_hex_file(path, extended=extended)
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
    from unifont_utils.formats.page import image_to_hex_page

    glyphs = image_to_hex_page(path, page, color_scheme=color_scheme)
    glyphs.save_hex_file(output)
    click.echo(f"Extracted {len(glyphs)} glyphs to: {output}")


@convert.group()
def font() -> None:
    """Convert .hex files to and from other font, text and image formats."""


@font.command(name="images")
@input_path()
@click.option("--directory", "-d", required=True, type=click.Path(file_okay=False))
@click.option(
    "--format",
    "-f",
    "img_format",
    type=click.Choice(["BMP", "PNG"], case_sensitive=False),
    default="BMP",
    show_default=True,
)
@extended_widths
def font_images(path: str, directory: str, img_format: str, extended: bool) -> None:
    """Save every glyph as U+<code point> image in a directory."""
    from unifont_utils.formats.image import save_glyph_images

    save_glyph_images(GlyphSet.load_hex_file(path, extended=extended), directory, img_format)


@font.command(name="overview")
@input_path()
@output_path
@click.option("--plane", type=click.IntRange(0, 16), default=0, show_default=True)
@extended_widths
def font_overview(path: str, output: str, plane: int, extended: bool) -> None:
    """Draw a whole Unicode plane in a 4096x4096 image (widths up to 16 pixels)."""
    from unifont_utils.formats.image import save_plane_image

    save_plane_image(GlyphSet.load_hex_file(path, extended=extended), output, plane)


@font.command(name="columns")
@input_path()
@extended_widths
@output_path
def font_columns(path: str, extended: bool, output: str) -> None:
    """Save glyphs column by column for display controllers, as GNU unihexpose does."""
    glyphs = GlyphSet.load_hex_file(path, extended=extended)
    with atomic_write(output, encoding="utf-8", newline="\n") as file:
        file.writelines(f"{g.code_point}:{column_hex(g)}\n" for g in glyphs)


@font.command(name="hex2text")
@input_path()
@extended_widths
@output_path
def font_hex2text(path: str, extended: bool, output: str) -> None:
    """Convert a .hex file to GNU hexdraw text."""
    from unifont_utils.formats.hexdraw import to_hexdraw

    text = to_hexdraw(GlyphSet.load_hex_file(path, extended=extended))
    with atomic_write(output, encoding="utf-8", newline="\n") as file:
        file.write(text)


@font.command(name="text2hex")
@input_path("Input GNU hexdraw text file.")
@output_path
def font_text2hex(path: str, output: str) -> None:
    """Convert GNU hexdraw text to a .hex file."""
    from unifont_utils.formats.hexdraw import from_hexdraw

    from_hexdraw(Path(path).read_text(encoding="utf-8")).save_hex_file(output)


@font.command(name="import-bdf")
@input_path("Input BDF font.")
@output_path
def font_import_bdf(path: str, output: str) -> None:
    """Convert a BDF font with 4-, 8-, 12-, 16- or 20-pixel wide glyphs to a .hex file."""
    from unifont_utils.formats.bdf import load_bdf_file

    load_bdf_file(path).save_hex_file(output)


@font.command(name="export")
@input_path()
@output_path
@click.option("--format", "font_format", required=True, type=click.Choice(["bdf", "ttf", "otf"]))
@click.option("--family", default="Unifont", show_default=True, help="Font family name.")
@click.option(
    "--combining",
    type=click.Path(exists=True, dir_okay=False),
    help="TTF/OTF: GNU Unifont combining.txt, for offsets and zero advance widths.",
)
@click.option(
    "--nonprinting",
    type=click.Path(exists=True, dir_okay=False),
    help="TTF/OTF: .hex file of nonprinting glyphs, for zero advance widths.",
)
@extended_widths
def font_export(
    path: str,
    output: str,
    font_format: str,
    family: str,
    combining: str | None,
    nonprinting: str | None,
    extended: bool,
) -> None:
    """Convert a .hex file to BDF, TrueType or CFF OpenType."""
    glyphs = GlyphSet.load_hex_file(path, extended=extended)
    if font_format == "bdf":
        from unifont_utils.formats.bdf import save_bdf_file

        save_bdf_file(glyphs, output, family)
        return
    from unifont_utils.formats.opentype import save_opentype
    from unifont_utils.formats.tables import read_combining

    save_opentype(
        glyphs,
        output,
        family=family,
        font_format=font_format,
        combining=read_combining(combining) if combining else None,
        nonprinting=(
            GlyphSet.load_hex_file(nonprinting, extended=extended).code_points
            if nonprinting
            else ()
        ),
    )
