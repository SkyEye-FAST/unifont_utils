"""Selection, statistics, transformations and the hex batch commands."""

import json

import pytest
from click.testing import CliRunner

from unifont_utils import Glyph, GlyphSet
from unifont_utils.cli import cli
from unifont_utils.formats.hex import check_hex_file
from unifont_utils.formats.tables import read_blocks, read_ranges
from unifont_utils.operations import (
    add_combining_circles,
    column_hex,
    coverage,
    diff_glyph_sets,
    merge_glyph_sets,
    page_counts,
    rotate_glyph,
    select_hangul,
    select_range,
)


def test_merge_later_sets_win_without_sharing_glyphs():
    first = GlyphSet([("0041", "0" * 32), ("01F600", "F" * 64)])
    second = GlyphSet([("0041", "F" * 32)])
    merged = merge_glyph_sets(first, second)
    assert merged == GlyphSet([("0041", "F" * 32), ("01F600", "F" * 64)])
    merged["41"].hex_str = "0" * 32
    assert second["41"].hex_str == "F" * 32


def test_selection_and_statistics():
    glyphs = GlyphSet(
        [("0041", "0" * 32), ("00FF", "0" * 32), ("0100", "F" * 64), ("10FFFF", "F" * 64)]
    )
    assert select_range(glyphs, "00FF", "0100").code_points == ["00FF", "0100"]
    subset = select_range(glyphs, "00FF", "00FF")
    subset["00FF"].hex_str = "F" * 32
    assert glyphs["00FF"].hex_str == "0" * 32
    assert page_counts(glyphs) == {0: 2, 1: 1, 0x10FF: 1}
    report = coverage(glyphs, [(0, 0xFF, "First"), (0x10FFFE, 0x10FFFF, "Last")])
    assert [(block["defined"], block["total"]) for block in report] == [(2, 256), (1, 2)]

    changed = GlyphSet([("00FF", "F" * 32), ("0100", "F" * 64), ("0101", "0" * 32)])
    assert diff_glyph_sets(glyphs, changed) == {
        "added": ["0101"],
        "removed": ["0041", "10FFFF"],
        "changed": ["00FF"],
    }
    with pytest.raises(ValueError, match="exceeds end"):
        select_range(glyphs, "0100", "00FF")
    with pytest.raises(ValueError, match="exceeds end"):
        coverage(glyphs, [("0100", "00FF", "Reversed")])


def test_hangul_selections_have_official_sizes():
    syllables = GlyphSet((code, "0" * 64) for code in range(0xAC00, 0xD7A4))
    assert select_hangul(syllables).code_points[:2] == ["AC00", "AC1C"]
    assert len(select_hangul(syllables)) == 399
    assert len(select_hangul(syllables, ksx=True)) == 2350


def test_rotation_centers_narrow_glyphs():
    glyph = Glyph("0041", "80" + "00" * 15)
    centered = rotate_glyph(glyph, 0)
    assert centered.hex_str == "0800" + "0000" * 15
    rotated = rotate_glyph(glyph)
    assert rotated.data.index(1) == 4 * 16 + 15
    assert rotate_glyph(rotated, 1) == rotate_glyph(centered, 2)
    assert rotate_glyph(rotated, 2) == rotate_glyph(centered, 3)
    assert rotate_glyph(rotated, -1) == centered
    assert list(page_counts(GlyphSet([("0200", "0" * 32), ("0001", "0" * 32)]))) == [0, 2]
    assert rotate_glyph(Glyph("0041", "9" * 16), 0).width == 16
    assert rotate_glyph(Glyph("0041", "801" * 16), 1).width == 16
    with pytest.raises(ValueError, match=r"U\+0041.*20"):
        rotate_glyph(Glyph("0041", "80001" * 16))


def test_column_hex_and_circles_extended_widths():
    assert len(column_hex(Glyph("0041", "9" * 16))) == 16
    assert len(column_hex(Glyph("0041", "801" * 16))) == 48
    assert len(column_hex(Glyph("0041", "80001" * 16))) == 80

    mixed = GlyphSet([("0041", "9" * 16), ("0300", "0" * 32)])
    circled = add_combining_circles(mixed, {"0300": -8})
    assert circled["0041"].hex_str == "9" * 16
    with pytest.raises(ValueError, match=r"U\+0041.*4"):
        add_combining_circles(mixed, {"0041": -4})


def test_column_hex_puts_the_top_pixel_in_the_high_bit():
    glyph = Glyph(0, "80" + "00" * 7 + "40" + "00" * 7)
    assert column_hex(glyph) == "80" + "00" * 7 + "0080" + "00" * 6
    assert column_hex(Glyph(0, "0001" + "0000" * 15)) == "00" * 15 + "80" + "00" * 16


def test_combining_circles_match_unifont():
    glyphs = GlyphSet(
        [("0300", "0" * 32), ("0301", "0" * 64), ("0302", "0" * 64), ("034F", "0" * 32)]
    )
    offsets = {"0300": -8, "0301": -8, "0302": -16, "034F": -8}
    result = add_combining_circles(glyphs, offsets, nonprinting=["034F"])
    assert result["0300"].hex_str == "00000000000024004200240000000000"
    assert result["0301"].hex_str[24:44] == "24000000420000002400"
    assert result["0302"].hex_str[24:44] == "02400000042000000240"
    assert result["034F"].hex_str == "0" * 32
    assert glyphs["0300"].hex_str == "0" * 32


def test_check_hex_file_reports_every_problem(tmp_path):
    path = tmp_path / "bad.hex"
    lines = ["0042:" + "0" * 32, "invalid", "0041:" + "F" * 32, "0041:" + "0" * 32, "0043:"]
    path.write_text("\n".join(lines), encoding="utf-8")
    issues = check_hex_file(path)
    assert [issue.split(":")[0] for issue in issues] == ["Line 2", "Line 3", "Line 4", "Line 5"]
    assert "out of order" in issues[1] and "duplicate" in issues[2]


def test_tables_reject_invalid_and_reversed_ranges(tmp_path):
    blocks = tmp_path / "blocks.txt"
    blocks.write_text("00FF..0000; Reversed\n", encoding="utf-8")
    with pytest.raises(ValueError, match="line 1"):
        read_blocks(blocks)
    blocks.write_text("ZZZZ..00FF; Bad\n", encoding="utf-8")
    with pytest.raises(ValueError, match="line 1"):
        read_blocks(blocks)

    ranges = tmp_path / "ranges.txt"
    ranges.write_text("00FF 0000\n", encoding="utf-8")
    with pytest.raises(ValueError, match="line 1"):
        read_ranges(ranges)
    ranges.write_text("110000\n", encoding="utf-8")
    with pytest.raises(ValueError, match="line 1"):
        read_ranges(ranges)


def test_hex_batch_commands(tmp_path):
    def run(*args):
        result = CliRunner().invoke(cli, ["hex", *map(str, args)])
        assert result.exit_code == 0, result.output
        return result.output

    first, second, merged = tmp_path / "first.hex", tmp_path / "second.hex", tmp_path / "all.hex"
    GlyphSet([("0041", "0" * 32), ("0300", "0" * 32)]).save_hex_file(first)
    GlyphSet([("0041", "F" * 32), ("AC00", "0" * 64)]).save_hex_file(second)
    run("merge", first, second, "-o", merged)
    assert "valid" in run("check", "-p", merged)

    blocks, combining = tmp_path / "Blocks.txt", tmp_path / "combining.txt"
    blocks.write_text("0000..007F; Basic Latin # note\nAC00..D7AF; Hangul\n", encoding="utf-8")
    combining.write_text("0300:-8\n", encoding="utf-8")
    report = json.loads(run("stats", "-p", merged, "--blocks", blocks))
    assert report["glyphs"] == 3
    assert report["widths"] == {"8": 2, "16": 1}
    assert [block["defined"] for block in report["blocks"]] == [1, 1]

    output = tmp_path / "output.hex"
    run("subset", "-p", merged, "--start", "0000", "--end", "00FF", "-o", output)
    assert json.loads(run("diff", merged, output)) == {
        "added": [],
        "removed": ["0300", "AC00"],
        "changed": [],
    }
    run("circles", "-p", merged, "--combining", combining, "-o", output)
    assert GlyphSet.load_hex_file(output)["0300"].hex_str != "0" * 32
    run("hangul", "-p", merged, "-o", output)
    assert GlyphSet.load_hex_file(output).code_points == ["AC00"]
    run("rotate", "-p", merged, "-o", output)
    assert {glyph.width for glyph in GlyphSet.load_hex_file(output)} == {16}

    result = CliRunner().invoke(cli, ["hex", "check", "-p", str(blocks)])
    assert result.exit_code == 1 and "Line 1" in result.output
