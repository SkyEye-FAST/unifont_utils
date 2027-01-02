"""Terminal drawing and pixel differences."""

import pytest

from unifont_utils import Glyph, print_diff, print_glyph
from unifont_utils.operations import diff_glyphs


def test_diff_glyphs_marks_every_pixel():
    before, after = "C0" + "00" * 15, "A0" + "00" * 15
    assert diff_glyphs(Glyph(0, before), after)[:4] == ["1", "-", "+", "0"]
    with pytest.raises(ValueError, match="same size"):
        diff_glyphs(before, "0" * 64)


def test_print_glyph_and_diff(capsys):
    glyph = Glyph(0x41, "0000000018242442427E424242420000")
    print_glyph(glyph, show_hex=True, show_bits=True)
    lines = capsys.readouterr().out.splitlines()
    assert len(lines) == 16
    assert lines[4].split() == ["18", "00011000"]

    print_diff(glyph, "0" * 32, color_scheme="transparent_and_white")
    assert "Diff" in capsys.readouterr().out

    for width in (4, 12, 20):
        ext = Glyph(0x41, "0" * (width * 4))
        print_glyph(ext, show_hex=True, show_bits=True)
        lines = capsys.readouterr().out.splitlines()
        assert len(lines) == 16
        print_diff(ext, ext)
        assert "Diff" in capsys.readouterr().out
