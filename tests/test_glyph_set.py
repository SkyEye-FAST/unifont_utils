"""Glyph collections and .hex files."""

import os

import pytest

from unifont_utils import Glyph, GlyphSet
from unifont_utils._io import atomic_write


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


def test_atomic_write_preserves_target_on_error_and_respects_overwrite(tmp_path):
    target = tmp_path / "font.hex"
    target.write_bytes(b"original\n")

    with pytest.raises(OSError, match="disk full"), atomic_write(target) as file:
        file.write("partial")
        raise OSError("disk full")
    assert target.read_bytes() == b"original\n"
    assert list(tmp_path.glob("*.tmp")) == []

    with pytest.raises(FileExistsError), atomic_write(target, overwrite=False):
        pass
    assert target.read_bytes() == b"original\n"

    new_target = tmp_path / "new.hex"
    with pytest.raises(FileExistsError), atomic_write(new_target, overwrite=False) as file:
        file.write("ours\n")
        new_target.write_text("theirs\n", encoding="utf-8")
    assert new_target.read_text(encoding="utf-8") == "theirs\n"
    assert list(tmp_path.glob("*.tmp")) == []

    link = tmp_path / "link.hex"
    try:
        os.symlink(target, link)
    except OSError:
        return
    with atomic_write(link, overwrite=True) as file:
        file.write("updated\n")
    assert link.is_symlink()
    assert target.read_text(encoding="utf-8") == "updated\n"


def test_range_queries_and_read_only_mapping():
    glyphs = GlyphSet(
        [("0041", "0" * 32), ("FFFF", "0" * 64), ("010000", "F" * 64), ("10FFFF", "0" * 64)]
    )
    assert [g.code_point for g in glyphs.iter_range("FFFF", "010000")] == ["FFFF", "010000"]
    assert glyphs.count_range("FFFF", "010000") == 2
    assert list(glyphs.iter_range("0200", "0300")) == []
    assert glyphs.count_range("0200", "0300") == 0
    assert glyphs.count_range("0041", "0041") == 1
    with pytest.raises(ValueError, match="exceeds end"):
        glyphs.iter_range("010000", "FFFF")
    with pytest.raises(ValueError, match="exceeds end"):
        glyphs.count_range("010000", "FFFF")

    glyphs.add_glyph(("00FF", "0" * 32))
    assert glyphs.count_range("0041", "FFFF") == 3
    glyphs.remove_glyph("00FF")
    assert glyphs.count_range("0041", "FFFF") == 2

    view = glyphs.mapping
    assert "0041" in view
    with pytest.raises(TypeError):
        view["0042"] = Glyph("0042", "0" * 32)
