"""The command line: editing, images, downloads and error reporting."""

import subprocess
import sys
from pathlib import Path

import pytest
from click.testing import CliRunner

from unifont_utils import GlyphSet, __version__
from unifont_utils.cli import cli
from unifont_utils.downloader import UnifontDownloader

A = "0000000018242442427E424242420000"


@pytest.fixture()
def font(tmp_path: Path) -> Path:
    path = tmp_path / "font.hex"
    GlyphSet([("0041", A), ("4E00", "0" * 64)]).save_hex_file(path)
    return path


def run(*args: str) -> str:
    result = CliRunner().invoke(cli, args)
    assert result.exit_code == 0, result.output
    return result.output


def test_version_and_help():
    assert __version__ in run("--version")
    assert "Error" not in run("hex", "add", "--help")


def test_hex_edit_commands(font: Path):
    edited = font.with_name("font_edited.hex")
    assert "Added U+0042" in run("hex", "add", "-p", str(font), "-c", "42", "-s", A)
    assert "0042" in GlyphSet.load_hex_file(edited)

    run("hex", "replace", "-p", str(font), "-c", "41", "-s", "F" * 32, "--overwrite")
    assert GlyphSet.load_hex_file(font)["41"].hex_str == "F" * 32

    output = font.with_name("deleted.hex")
    run("hex", "delete", "-p", str(font), "-c", "4E00", "-o", str(output))
    assert GlyphSet.load_hex_file(output).code_points == ["0041"]


def test_hex_view_and_query(font: Path):
    assert "U+0041 LATIN CAPITAL LETTER A" in run("hex", "view", "-p", str(font), "-c", "41")
    assert run("hex", "query", "-p", str(font), "-c", "41") == f"U+0041: {A}\n"
    assert run("hex", "query", "-p", str(font), "-c", "41", "--pure") == f"{A}\n"


def test_errors_are_reported_without_traceback(font: Path):
    result = CliRunner().invoke(cli, ["hex", "query", "-p", str(font), "-c", "42"])
    assert (result.exit_code, result.output) == (1, "Error: Glyph U+0042 not found.\n")
    result = CliRunner().invoke(cli, ["hex", "add", "-p", str(font), "-c", "42", "-s", "00"])
    assert result.exit_code == 1 and "Invalid .hex bitmap" in result.output


def test_convert_single(tmp_path: Path):
    image = tmp_path / "a.png"
    run("convert", "single", "hex2img", "-s", A, "-o", str(image), "-c", "transparent_and_white")
    assert run("convert", "single", "img2hex", "-p", str(image)) == f"{A}\n"


def test_convert_page(font: Path, tmp_path: Path):
    image, output = tmp_path / "page.bmp", tmp_path / "page.hex"
    run("convert", "page", "hex2img", "-p", str(font), "-g", "00", "-o", str(image))
    run("convert", "page", "img2hex", "-p", str(image), "-g", "00", "-o", str(output))
    assert GlyphSet.load_hex_file(output).code_points == ["0041"]


def test_download(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    def fake_download_hex(self, version, output, **kwargs):
        kwargs["progress_callback"](10, 10)
        return Path(output), version

    monkeypatch.setattr(UnifontDownloader, "download_hex", fake_download_hex)
    output = tmp_path / "unifont.hex"
    assert f"Downloaded Unifont 17.0.03 to: {output}" in run(
        "download", "-v", "17.0.03", "-o", str(output)
    )


def test_lazy_imports_avoid_heavy_dependencies():
    for statement in (
        "from unifont_utils import Glyph",
        "from unifont_utils.formats import from_bdf",
        "from unifont_utils.cli import cli",
    ):
        script = (
            f"{statement}; import sys; "
            "heavy = ('PIL', 'rich', 'requests', 'fontTools'); "
            "loaded = sorted(m for m in heavy if m in sys.modules); "
            "assert not loaded, loaded"
        )
        proc = subprocess.run(
            [sys.executable, "-c", script],
            capture_output=True,
            text=True,
            check=False,
        )
        assert proc.returncode == 0, f"{statement}: {proc.stderr}"

    import unifont_utils
    import unifont_utils.formats

    assert set(unifont_utils.__all__) <= set(dir(unifont_utils))
    assert set(unifont_utils.formats.__all__) <= set(dir(unifont_utils.formats))
    assert callable(unifont_utils.print_glyph)
    assert callable(unifont_utils.formats.save_opentype)
    with pytest.raises(AttributeError):
        _ = unifont_utils.nonexistent_export
    with pytest.raises(AttributeError):
        _ = unifont_utils.formats.nonexistent_export


def test_cli_extended_width_flows_and_guards(tmp_path: Path):
    mixed_hex = tmp_path / "mixed.hex"
    GlyphSet(
        [
            ("0041", "9" * 16),
            ("0042", "81" * 16),
            ("0043", "801" * 16),
            ("0044", "8001" * 16),
            ("0045", "80001" * 16),
        ]
    ).save_hex_file(mixed_hex)

    runner = CliRunner()
    assert runner.invoke(cli, ["hex", "check", "-p", str(mixed_hex)]).exit_code == 1
    assert runner.invoke(cli, ["hex", "check", "-p", str(mixed_hex), "--extended"]).exit_code == 0

    out_bdf = tmp_path / "mixed.bdf"
    assert (
        runner.invoke(
            cli,
            [
                "convert",
                "font",
                "export",
                "--format",
                "bdf",
                "-p",
                str(mixed_hex),
                "-o",
                str(out_bdf),
            ],
        ).exit_code
        == 1
    )
    assert (
        runner.invoke(
            cli,
            [
                "convert",
                "font",
                "export",
                "--format",
                "bdf",
                "-p",
                str(mixed_hex),
                "-o",
                str(out_bdf),
                "--extended",
            ],
        ).exit_code
        == 0
    )

    out_hex = tmp_path / "back.hex"
    assert (
        runner.invoke(
            cli, ["convert", "font", "import-bdf", "-p", str(out_bdf), "-o", str(out_hex)]
        ).exit_code
        == 0
    )
    assert GlyphSet.load_hex_file(out_hex, extended=True).code_points == [
        "0041",
        "0042",
        "0043",
        "0044",
        "0045",
    ]

    guarded = tmp_path / "guarded.png"
    guarded.write_bytes(b"original")
    assert (
        runner.invoke(
            cli,
            ["convert", "font", "overview", "-p", str(mixed_hex), "-o", str(guarded), "--extended"],
        ).exit_code
        == 1
    )
    assert guarded.read_bytes() == b"original"
    assert (
        runner.invoke(
            cli,
            [
                "convert",
                "page",
                "hex2img",
                "-p",
                str(mixed_hex),
                "-g",
                "00",
                "-o",
                str(guarded),
                "--extended",
            ],
        ).exit_code
        == 1
    )
    assert guarded.read_bytes() == b"original"
