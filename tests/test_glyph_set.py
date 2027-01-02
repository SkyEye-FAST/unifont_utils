"""Glyph collections and .hex files."""

import pytest

from unifont_utils import Glyph, GlyphSet


def test_glyph_set_keeps_code_point_order_and_normalized_keys():
    glyphs = GlyphSet([("01F600", "0" * 64), ("0100", "F" * 64), ("41", "0" * 32)])
    assert glyphs.code_points == ["0041", "0100", "01F600"]
    assert [glyph.code_point for glyph in glyphs] == glyphs.code_points
    assert "000041" in glyphs and 0x42 not in glyphs
    assert glyphs.get("42") is None
    with pytest.raises(KeyError, match="U\\+0042 not found"):
        glyphs["42"]


def test_add_update_set_and_remove():
    glyphs = GlyphSet()
    glyphs.add_glyph(Glyph("41", "0" * 32))
    with pytest.raises(ValueError, match="already exists"):
        glyphs.add_glyph(("000041", "F" * 32))

    glyphs.update_glyph(("41", "F" * 32))
    assert glyphs["41"].hex_str == "F" * 32
    with pytest.raises(KeyError):
        glyphs.update_glyph(("42", "F" * 32))

    glyphs.set_glyph(("42", "0" * 32))
    assert glyphs.remove_glyph("42").code_point == "0042"
    with pytest.raises(KeyError):
        glyphs.remove_glyph("42")

    copy = glyphs.copy()
    copy["41"].hex_str = "0" * 32
    assert glyphs["41"].hex_str == "F" * 32
    assert copy != glyphs

    keys = glyphs.code_points
    keys.append("FFFF")
    assert glyphs.code_points == ["0041"]
    glyphs.set_glyph(("0010", "0" * 32))
    assert glyphs.code_points == ["0010", "0041"]
    assert [g.code_point for g in glyphs] == ["0010", "0041"]


def test_hex_file_round_trip_is_sorted(tmp_path):
    path = tmp_path / "font.hex"
    glyphs = GlyphSet([("4A", "0" * 32), ("41", "F" * 64)])
    glyphs.save_hex_file(path)
    assert path.read_text(encoding="utf-8") == f"0041:{'F' * 64}\n004A:{'0' * 32}\n"
    assert GlyphSet.load_hex_file(path) == glyphs


@pytest.mark.parametrize(
    "content", ["0041:" + "0" * 32 + "\n\n0041:" + "F" * 32, "0041:" + "0" * 32 + "\n\n0042:00"]
)
def test_load_hex_file_reports_the_bad_line(tmp_path, content):
    path = tmp_path / "bad.hex"
    path.write_text(content, encoding="utf-8")
    with pytest.raises(ValueError, match="line 3"):
        GlyphSet.load_hex_file(path)
