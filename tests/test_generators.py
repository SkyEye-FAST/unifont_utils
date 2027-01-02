"""Generated glyphs, checked against the output of the GNU Unifont programs."""

import pytest
from click.testing import CliRunner

from unifont_utils import GlyphSet
from unifont_utils.cli import cli
from unifont_utils.generators import braille_glyphs, code_point_glyph, fill_ranges, kinya_glyphs


def test_code_point_boxes():
    assert code_point_glyph(0).hex_str == (
        "00007FFE73CE6DB66DB66DB673CE7FFE7FFE73CE6DB66DB66DB673CE7FFE0000"
    )
    assert code_point_glyph("10FFFF").hex_str == (
        "0000FFFFEE61CDAFEDA3EDAFC66FFFFFFFFF8421BDEF8C63BDEFBDEFFFFF0000"
    )
    glyphs = fill_ranges([("FFFF", "010000"), ("010000", "010001")])
    assert glyphs.code_points == ["FFFF", "010000", "010001"]
    merged = fill_ranges([("0045", "0046"), ("0041", "0043"), ("0042", "0044")])
    assert merged.code_points == ["0041", "0042", "0043", "0044", "0045", "0046"]
    with pytest.raises(ValueError, match="exceeds end"):
        fill_ranges([("0041", "0042"), ("010001", "FFFF")])
    assert fill_ranges([("D7FF", "E000")]).code_points == ["D7FF", "E000"]


def test_braille():
    glyphs = braille_glyphs()
    assert len(glyphs) == 256
    assert glyphs["2800"].hex_str == "00000022000022000022000022000000"
    assert glyphs["2801"].hex_str == "00000032300022000022000022000000"
    assert glyphs["28FF"].hex_str == "00000036360036360036360036360000"


def test_kinya():
    glyphs = kinya_glyphs()
    assert len(glyphs) == 3696
    assert glyphs["0F0000"].hex_str == "7E41494949007F4000007E4149494900"
    assert glyphs["0F0E6F"].hex_str == "02040810200002017E00000000000000"


def test_generate_commands(tmp_path):
    ranges, output = tmp_path / "ranges.txt", tmp_path / "output.hex"
    ranges.write_text("; comment\nFFFF 010000\n10FFFF ; last code point\n", encoding="utf-8")
    for args, count in (
        (["filler", "-r", "40", "42", "--file", ranges], 6),
        (["braille"], 256),
        (["kinya"], 3696),
    ):
        result = CliRunner().invoke(cli, ["generate", *map(str, args), "-o", str(output)])
        assert result.exit_code == 0, result.output
        assert len(GlyphSet.load_hex_file(output)) == count

    result = CliRunner().invoke(cli, ["generate", "filler", "-o", str(output)])
    assert result.exit_code == 2 and "--range" in result.output
