"""BDF, hexdraw, OpenType and image exports, checked with independent readers."""

from io import BytesIO

import pytest
from click.testing import CliRunner
from fontTools.ttLib import TTFont
from PIL import Image, ImageFont
from PIL.BdfFontFile import BdfFontFile

from unifont_utils import GlyphSet
from unifont_utils.cli import cli
from unifont_utils.formats.bdf import from_bdf, load_bdf_file, save_bdf_file, to_bdf
from unifont_utils.formats.hexdraw import from_hexdraw, to_hexdraw
from unifont_utils.formats.image import save_glyph_images, save_plane_image
from unifont_utils.formats.opentype import save_opentype


@pytest.fixture()
def glyphs():
    return GlyphSet(
        [
            ("0020", "0" * 32),
            ("0041", "80" + "00" * 15),
            ("0300", "0080" + "0000" * 15),
            ("01F600", "8001" * 16),
        ]
    )


def test_bdf_round_trip(glyphs):
    text = to_bdf(glyphs)
    assert from_bdf(text) == glyphs
    assert "ENCODING 128512\n" in text
    parsed = BdfFontFile(BytesIO(text.encode("ascii")))
    assert parsed.glyph[65][0] == (8, 0)
    assert sum(pixel != 0 for pixel in parsed.glyph[65][3].convert("L").tobytes()) == 1


def test_bdf_places_bounding_boxes_in_the_cell():
    text = (
        "STARTFONT 2.1\nFONT_ASCENT 14\nCHARS 2\n"
        "STARTCHAR A\nENCODING 65\nDWIDTH 8 0\nBBX 3 2 2 9\nBITMAP\nA0\nE0\nENDCHAR\n"
        "STARTCHAR unencoded\nENCODING -1\nDWIDTH 8 0\nBBX 1 1 0 0\nBITMAP\n80\nENDCHAR\n"
        "ENDFONT\n"
    )
    assert str(*from_bdf(text)) == "0041:00000028380000000000000000000000"
    for metrics in (
        "DWIDTH 8 0\nBBX 3 2 -1 9",
        "DWIDTH 8 0\nBBX 3 2 2 13",
        "DWIDTH 9 0\nBBX 3 2 2 9",
    ):
        with pytest.raises(ValueError):
            from_bdf(text.replace("DWIDTH 8 0\nBBX 3 2 2 9", metrics))


@pytest.mark.parametrize("rows", ["A0\n", "A0\nE0\n80\n"])
def test_bdf_rejects_wrong_bitmap_height(rows):
    text = "STARTCHAR A\nENCODING 65\nDWIDTH 8 0\nBBX 3 2 2 9\nBITMAP\n"
    with pytest.raises(ValueError, match="expected 2 bitmap rows"):
        from_bdf(text + rows + "ENDCHAR\nENDFONT\n")


def test_bdf_ignores_blank_lines_and_comments_between_bitmap_rows():
    text = "STARTCHAR A\nENCODING 65\nDWIDTH 8 0\nBBX 3 2 2 9\nBITMAP\n"
    rows = "A0\n\nCOMMENT bottom row follows\nE0\nCOMMENT\tend\nENDCHAR\nENDFONT\n"
    assert str(*from_bdf(text + rows)) == "0041:00000028380000000000000000000000"


def test_import_bdf_preserves_output_on_unterminated_bitmap(glyphs, tmp_path):
    source, output = tmp_path / "input.bdf", tmp_path / "result.hex"
    source.write_text(to_bdf(glyphs).rsplit("ENDCHAR", 1)[0], encoding="utf-8")
    output.write_text("original", encoding="utf-8")

    result = CliRunner().invoke(
        cli, ["convert", "font", "import-bdf", "-p", str(source), "-o", str(output)]
    )
    assert result.exit_code != 0
    assert "Missing ENDCHAR" in result.output
    assert output.read_text(encoding="utf-8") == "original"


def test_import_bdf_rejects_incomplete_or_non_bdf_files(glyphs, tmp_path):
    full_bdf = to_bdf(glyphs)
    truncated = full_bdf.rsplit("STARTCHAR", 1)[0]
    missing_endfont = full_bdf.removesuffix("ENDFONT\n")
    wrong_count = full_bdf.replace(f"CHARS {len(glyphs)}", f"CHARS {len(glyphs) + 1}")
    output = tmp_path / "result.hex"
    output.write_bytes(b"original\r\n")

    for name, content in (
        ("truncated.bdf", truncated),
        ("no_endfont.bdf", missing_endfont),
        ("wrong_count.bdf", wrong_count),
        ("plain.txt", "hello world\n"),
    ):
        source = tmp_path / name
        source.write_text(content, encoding="utf-8")
        result = CliRunner().invoke(
            cli, ["convert", "font", "import-bdf", "-p", str(source), "-o", str(output)]
        )
        assert result.exit_code != 0, name
        assert output.read_bytes() == b"original\r\n", name


def test_load_and_save_bdf_file_handle_empty_unencoded_and_streaming(glyphs, tmp_path):
    empty_path = tmp_path / "empty.bdf"
    save_bdf_file(GlyphSet(), empty_path)
    assert load_bdf_file(empty_path) == GlyphSet()

    unencoded_path = tmp_path / "unencoded.bdf"
    unencoded_path.write_text(
        "STARTFONT 2.1\nFONT_ASCENT 14\nCHARS 2\n"
        "STARTCHAR A\nENCODING 65\nDWIDTH 8 0\nBBX 3 2 2 9\nBITMAP\nA0\nE0\nENDCHAR\n"
        "STARTCHAR unencoded\nENCODING -1\nDWIDTH 8 0\nBBX 1 1 0 0\nBITMAP\n80\nENDCHAR\n"
        "ENDFONT\n",
        encoding="utf-8",
    )
    assert load_bdf_file(unencoded_path).code_points == ["0041"]

    saved_path = tmp_path / "streamed.bdf"
    save_bdf_file(glyphs, saved_path)
    assert saved_path.read_text(encoding="utf-8") == to_bdf(glyphs)
    assert load_bdf_file(saved_path) == glyphs


def test_load_bdf_file_handles_external_narrow_and_non_bmp_glyphs(tmp_path):
    bdf_text = (
        "STARTFONT 2.1\n"
        "FONT -External-Test-Medium-R-Normal--16-160-75-75-C-80-ISO10646-1\n"
        "SIZE 16 75 75\n"
        "FONTBOUNDINGBOX 16 16 0 -2\n"
        "STARTPROPERTIES 2\n"
        "FONT_ASCENT 14\n"
        "FONT_DESCENT 2\n"
        "ENDPROPERTIES\n"
        "CHARS 2\n"
        "STARTCHAR u0150\n"
        "ENCODING 336\n"
        "SWIDTH 500 0\n"
        "DWIDTH 8 0\n"
        "BBX 8 16 0 -2\n"
        "BITMAP\n"
        "01\n" + "00\n" * 15 + "ENDCHAR\n"
        "STARTCHAR u1F600\n"
        "ENCODING 128512\n"
        "SWIDTH 1000 0\n"
        "DWIDTH 16 0\n"
        "BBX 16 16 0 -2\n"
        "BITMAP\n" + "8001\n" * 16 + "ENDCHAR\n"
        "ENDFONT\n"
    )
    path = tmp_path / "external.bdf"
    path.write_text(bdf_text, encoding="utf-8")
    loaded = load_bdf_file(path)
    assert loaded.code_points == ["0150", "01F600"]
    assert loaded["0150"].hex_str == "01" + "00" * 15
    assert loaded["01F600"].hex_str == "8001" * 16


def test_bdf_rejects_unterminated_unencoded_glyph():
    text = (
        "STARTCHAR unencoded\nENCODING -1\nDWIDTH 8 0\nBBX 1 1 0 0\nBITMAP\n80\n"
        "STARTCHAR A\nENCODING 65\nDWIDTH 8 0\nBBX 1 1 0 0\nBITMAP\n80\nENDCHAR\nENDFONT\n"
    )
    with pytest.raises(ValueError, match="Missing ENDCHAR"):
        from_bdf(text)


@pytest.mark.parametrize(
    "text",
    [
        "STARTCHAR A\nENCODING 65\nSTARTCHAR B\nENCODING 66\nENDCHAR\nENDFONT\n",
        "STARTCHAR A\nENCODING 65\nENDCHAR\nENDFONT\n",
        "STARTCHAR A\nENCODING 65\nENDFONT\n",
        "STARTCHAR A\nENCODING 65\n",
        "STARTCHAR A\nDWIDTH 8 0\nBBX 1 1 0 0\nBITMAP\n80\nENDCHAR\nENDFONT\n",
        "STARTCHAR A\nENCODING 65\nBBX 1 1 0 0\nBITMAP\n80\nENDCHAR\nENDFONT\n",
        "STARTCHAR A\nENCODING 65\nDWIDTH 8 0\nBITMAP\n80\nENDCHAR\nENDFONT\n",
        "STARTCHAR A\nENCODING 65\nDWIDTH 8 0\nBBX -1 1 0 0\nBITMAP\n80\nENDCHAR\nENDFONT\n",
        "STARTCHAR A\nENCODING 65 66\nDWIDTH 8 0\nBBX 1 1 0 0\nBITMAP\n80\nENDCHAR\nENDFONT\n",
        "STARTCHAR A\nENCODING 65\nDWIDTH 8 0\nBBX 8 1 0 0\nBITMAP\n0080\nENDCHAR\nENDFONT\n",
        "STARTCHAR A\nENCODING 65\nDWIDTH 8 0\nBBX 3 1 0 0\nBITMAP\nA\nENDCHAR\nENDFONT\n",
        "STARTCHAR A\nENCODING 65\nDWIDTH 8 0\nBBX 3 1 0 0\nBITMAP\n+A\nENDCHAR\nENDFONT\n",
        "STARTCHAR A\nENCODING 65\nDWIDTH 8 0\nBBX 3 1 0 0\nBITMAP\n0xA0\nENDCHAR\nENDFONT\n",
        "STARTCHAR A\nENCODING 65\nDWIDTH 8 0\nBBX 3 1 0 0\nBITMAP\nA0 junk\nENDCHAR\nENDFONT\n",
    ],
)
def test_bdf_rejects_malformed_chars(text):
    with pytest.raises(ValueError):
        from_bdf(text)


def test_bdf_handles_empty_bbox_and_nonstandard_encoding():
    text = "STARTCHAR space\nENCODING -1 65\nDWIDTH 8 0\nBBX 0 0 0 0\nBITMAP\nENDCHAR\nENDFONT\n"
    assert str(*from_bdf(text)) == "0041:" + "0" * 32


def test_hexdraw_round_trip(glyphs):
    text = to_hexdraw(glyphs)
    assert "0041:\t#-------\n\t--------\n" in text
    assert from_hexdraw(text) == glyphs

    mixed = GlyphSet(
        [
            ("0041", "9" * 16),
            ("0042", "81" * 16),
            ("0043", "801" * 16),
            ("0044", "8001" * 16),
            ("0045", "80001" * 16),
        ]
    )
    assert from_hexdraw(to_hexdraw(mixed)) == mixed


@pytest.mark.parametrize(
    "text",
    [
        "0041:\t#-------\n",
        "0041:\tXXXXXXXX\n" + "\t--------\n" * 15,
        "\t--------\n",
        "0041: --------\n",
        "0041\t--------\n",
        "0041:\t--------\n\n\t--------\n",
        "0041:\t" + "-" * 10 + "\n" + "\t" + "-" * 10 + "\n" * 15,
    ],
)
def test_hexdraw_rejects_malformed_glyphs(text):
    with pytest.raises(ValueError):
        from_hexdraw(text)


@pytest.mark.parametrize("font_format", ["ttf", "otf"])
def test_opentype_metrics_and_rendering(glyphs, tmp_path, font_format):
    path = tmp_path / f"font.{font_format}"
    save_opentype(
        glyphs,
        path,
        family="Test Pixel",
        font_format=font_format,
        combining={"0300": -8},
        nonprinting=["0020"],
    )
    with TTFont(path) as font:
        assert font.getBestCmap() == {int(code, 16): f"uni{code}" for code in glyphs.code_points}
        metrics = font["hmtx"].metrics
        assert metrics["uni0041"] == (512, 0)
        assert metrics["uni01F600"][0] == 1024
        assert metrics["uni0300"] == metrics["uni0020"] == (0, 0)
    mask = ImageFont.truetype(str(path), 16).getmask("A")
    assert sum(mask) == 255  # one source pixel renders as one filled pixel


def test_opentype_rejects_too_many_glyphs(tmp_path):
    glyphs = GlyphSet((code, "0" * 32) for code in range(0x10000, 0x1FFFF))
    with pytest.raises(ValueError, match="65534"):
        save_opentype(glyphs, tmp_path / "font.otf", font_format="otf")


@pytest.mark.parametrize("font_format", ["ttf", "otf"])
def test_opentype_supports_unicode_family_names(glyphs, tmp_path, font_format):
    path = tmp_path / f"cjk.{font_format}"
    save_opentype(glyphs, path, family="我的字库", font_format=font_format)
    with TTFont(path) as font:
        assert font["name"].getDebugName(1) == "我的字库"
        assert font["name"].getDebugName(4) == "我的字库 Regular"
        assert font.getBestCmap() == {int(code, 16): f"uni{code}" for code in glyphs.code_points}
        assert font["hmtx"].metrics["uni0041"] == (512, 0)
        assert font["hmtx"].metrics["uni01F600"][0] == 1024


@pytest.mark.parametrize("font_format", ["ttf", "otf"])
def test_opentype_merges_identical_consecutive_runs(tmp_path, font_format):
    glyphs = GlyphSet(
        [
            ("0041", "8001" * 16),
            ("0042", "F0F0" * 4 + "0F0F" * 4 + "F0F0" * 4 + "FFFF" * 4),
        ]
    )
    path = tmp_path / f"merged.{font_format}"
    save_opentype(glyphs, path, font_format=font_format)
    with TTFont(path) as font:
        if font_format == "ttf":
            assert font["glyf"]["uni0041"].numberOfContours == 2
        else:
            from fontTools.pens.recordingPen import RecordingPen

            pen = RecordingPen()
            font.getGlyphSet()["uni0041"].draw(pen)
            assert sum(op == "closePath" for op, _ in pen.value) == 2
        assert font["hmtx"].metrics["uni0041"] == (1024, 0)
    mask = ImageFont.truetype(str(path), 16).getmask("A")
    assert mask.size == (16, 16)
    assert sum(pixel > 0 for pixel in mask) == 32


def test_bdf_and_opentype_support_all_extended_widths(tmp_path):
    mixed = GlyphSet(
        [
            ("0041", "9" * 16),
            ("0042", "81" * 16),
            ("0043", "801" * 16),
            ("0044", "8001" * 16),
            ("0045", "80001" * 16),
            ("0300", "0" * 32),
            ("0020", "0" * 32),
        ]
    )
    bdf_text = to_bdf(mixed)
    assert "FONTBOUNDINGBOX 20 16 0 -2\n" in bdf_text
    assert "\nBITMAP\n90\n" in bdf_text
    assert "\nBITMAP\n81\n" in bdf_text
    assert "\nBITMAP\n8010\n" in bdf_text
    assert "\nBITMAP\n8001\n" in bdf_text
    assert "\nBITMAP\n800010\n" in bdf_text

    bdf_path = tmp_path / "mixed.bdf"
    save_bdf_file(mixed, bdf_path)
    assert load_bdf_file(bdf_path) == mixed

    empty_ext = (
        "STARTFONT 2.1\nFONT_ASCENT 14\nCHARS 2\n"
        "STARTCHAR A\nENCODING 65\nDWIDTH 4 0\nBBX 0 0 0 0\nBITMAP\nENDCHAR\n"
        "STARTCHAR B\nENCODING 66\nDWIDTH 20 0\nBBX 0 0 0 0\nBITMAP\nENDCHAR\n"
        "ENDFONT\n"
    )
    empty_path = tmp_path / "empty_ext.bdf"
    empty_path.write_text(empty_ext, encoding="utf-8")
    loaded = load_bdf_file(empty_path)
    assert (loaded["0041"].width, loaded["0042"].width) == (4, 20)

    for font_format in ("ttf", "otf"):
        font_path = tmp_path / f"mixed.{font_format}"
        save_opentype(
            mixed,
            font_path,
            font_format=font_format,
            combining={"0300": -8},
            nonprinting=["0020"],
        )
        with TTFont(font_path) as font:
            metrics = font["hmtx"].metrics
            assert metrics["uni0041"][0] == 256
            assert metrics["uni0042"][0] == 512
            assert metrics["uni0043"][0] == 768
            assert metrics["uni0044"][0] == 1024
            assert metrics["uni0045"][0] == 1280
            assert metrics["uni0300"][0] == 0
            assert metrics["uni0020"][0] == 0
        mask = ImageFont.truetype(str(font_path), 16).getmask("E")
        assert mask.size == (20, 16)
        assert mask.getpixel((0, 0)) > 0
        assert mask.getpixel((19, 0)) > 0


def test_image_exports_keep_code_point_positions(tmp_path):
    glyphs = GlyphSet([("0001", "80" + "00" * 15), ("010002", "0001" + "0000" * 15)])
    save_glyph_images(glyphs, tmp_path / "glyphs", "PNG")
    with Image.open(tmp_path / "glyphs" / "U+0001.png") as image:
        assert image.size == (8, 16)
    save_plane_image(glyphs, tmp_path / "plane.png", 1)
    with Image.open(tmp_path / "plane.png") as image:
        assert image.getpixel((2 * 16 + 15, 0)) == 0
        assert image.getpixel((1 * 16, 0)) != 0


def test_convert_font_commands(glyphs, tmp_path):
    def run(*args):
        result = CliRunner().invoke(cli, ["convert", "font", *map(str, args)])
        assert result.exit_code == 0, result.output

    source, result = tmp_path / "font.hex", tmp_path / "result.hex"
    glyphs.save_hex_file(source)
    run("export", "--format", "bdf", "-p", source, "-o", tmp_path / "font.bdf")
    run("import-bdf", "-p", tmp_path / "font.bdf", "-o", result)
    assert GlyphSet.load_hex_file(result) == glyphs
    run("hex2text", "-p", source, "-o", tmp_path / "font.txt")
    run("text2hex", "-p", tmp_path / "font.txt", "-o", result)
    assert GlyphSet.load_hex_file(result) == glyphs

    combining = tmp_path / "combining.txt"
    combining.write_text("0300:-8\n", encoding="utf-8")
    run(
        "export",
        "--format",
        "otf",
        "-p",
        source,
        "-o",
        tmp_path / "font.otf",
        "--combining",
        combining,
    )
    with TTFont(tmp_path / "font.otf") as font:
        assert font["hmtx"].metrics["uni0300"][0] == 0

    run("columns", "-p", source, "-o", tmp_path / "columns.txt")
    assert (tmp_path / "columns.txt").read_text(encoding="utf-8").startswith("0020:" + "00" * 16)
    run("images", "-p", source, "-d", tmp_path / "images")
    assert len(list((tmp_path / "images").glob("U+*.bmp"))) == 4
    run("overview", "-p", source, "-o", tmp_path / "plane.png")
    assert (tmp_path / "plane.png").exists()
