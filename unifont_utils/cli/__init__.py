# @Author: SkyEye_FAST <skyeyefast@foxmail.com>
# @Copyright: Copyright (C) 2024-2026 SkyEye_FAST
"""The ``unifont-utils`` command."""

import click

from unifont_utils._version import __version__
from unifont_utils.cli.convert import convert
from unifont_utils.cli.generate import generate
from unifont_utils.cli.hex import hex_group
from unifont_utils.downloader import UnifontDownloader


class _Group(click.Group):
    """Report invalid input and file errors as messages instead of tracebacks."""

    def invoke(self, ctx: click.Context):
        try:
            return super().invoke(ctx)
        except KeyError as exc:
            raise click.ClickException(str(exc.args[0])) from exc
        except (OSError, RuntimeError, ValueError) as exc:
            raise click.ClickException(str(exc)) from exc


@click.group(cls=_Group)
@click.version_option(__version__, prog_name="Unifont Utils")
def cli() -> None:
    """Work with GNU Unifont glyphs, .hex files, images and fonts."""


@cli.command()
@click.option("--version", "-v", help="Unifont version; the latest release when omitted.")
@click.option(
    "--variant",
    "-t",
    type=click.Choice(UnifontDownloader.ALLOWED_VARIANTS, case_sensitive=False),
    default=UnifontDownloader.DEFAULT_VARIANT,
    show_default=True,
    help="Font build to download.",
)
@click.option(
    "--output",
    "-o",
    type=click.Path(dir_okay=False),
    help="Output file. Defaults to ./<variant>-<version>.hex.",
)
@click.option("--force", "-f", is_flag=True, help="Overwrite the output file if it exists.")
@click.option(
    "--timeout",
    default=30,
    show_default=True,
    type=click.FloatRange(min=0, min_open=True),
    help="Network timeout in seconds.",
)
def download(
    version: str | None, variant: str, output: str | None, force: bool, timeout: float
) -> None:
    """Download a .hex file from the official Unifont releases."""
    with click.progressbar(length=0, label="Downloading", show_eta=False) as bar:

        def progress(downloaded: int, total: int | None) -> None:
            if total and bar.length != total:
                bar.length = total
                bar.show_eta = True
            bar.update(downloaded - bar.pos)

        path, resolved_version = UnifontDownloader(timeout).download_hex(
            version, output, force=force, variant=variant, progress_callback=progress
        )
    click.echo(f"Downloaded Unifont {resolved_version} to: {path}")


cli.add_command(hex_group)
cli.add_command(convert)
cli.add_command(generate)

__all__ = ["cli"]
