"""Glyphs, pixel conversion, patterns and color schemes."""

import pytest
from PIL import Image

from unifont_utils import ColorScheme, Converter, Glyph, ReplacePattern, SearchPattern
from unifont_utils.colors import BLACK, TRANSPARENT, WHITE


def test_converter_round_trips_pixels():
    data = [1 if i % 3 == 0 else 0 for i in range(256)]
    assert Converter.to_hex([1, 0, 1, 0, 1, 0, 1, 0]) == "AA"
    assert Converter.to_img_data(Converter.to_hex(data)) == data
    for invalid in ([], [0, 2], [10, 10, 10, 10], [-1, 0, 0, 0], ["0", "1", "0", "1"], [True, 0]):
        with pytest.raises(ValueError):
            Converter.to_hex(invalid)
    for invalid_hex in ("", "-80", "0x80", " 80 ", "8_0"):
        with pytest.raises(ValueError):
            Converter.to_img_data(invalid_hex)


def test_glyph_exposes_bitmap_as_hex_and_pixels():
    glyph = Glyph("41", "80" + "00" * 15)
    assert (glyph.code_point, glyph.width, glyph.label) == ("0041", 8, "U+0041")
    assert glyph.data == [1] + [0] * 127
    assert (glyph.character, glyph.unicode_name) == ("A", "LATIN CAPITAL LETTER A")
    assert Glyph(0xE000, "0" * 64).unicode_name == ""

    data = glyph.data
    data[0] = 0
    assert glyph.data[0] == 1  # data is a copy
    glyph.data = data
    assert glyph.hex_str == "0" * 32
    with pytest.raises(ValueError):
        glyph.data = [0] * 8

    assert Glyph.from_data("0041", (0 for _ in range(128))).width == 8
    assert Glyph.from_data("4E00", (0 for _ in range(256))).width == 16
    glyph.hex_str = "F" * 32
    for bad_len in (63, 65, 127, 129, 191, 193, 255, 257, 319, 321):
        with pytest.raises(ValueError, match="Expected"):
            Glyph.from_data("0041", (0 for _ in range(bad_len)))
        with pytest.raises(ValueError, match="Expected"):
            glyph.data = (0 for _ in range(bad_len))
        assert glyph.hex_str == "F" * 32


@pytest.mark.parametrize("width", [4, 8, 12, 16, 20])
def test_glyph_supports_all_extended_widths(width):
    count = width * 16
    hex_digits = width * 4
    blank = Glyph.from_data("0041", (0 for _ in range(count)))
    assert (blank.width, len(blank.hex_str)) == (width, hex_digits)
    assert blank.data == [0] * count

    full = Glyph.from_data("0041", (1 for _ in range(count)))
    assert full.hex_str == "F" * hex_digits

    corners = [0] * count
    corners[0] = 1
    corners[width - 1] = 1
    corners[count - width] = 1
    corners[count - 1] = 1
    corner_glyph = Glyph.from_data("0041", corners)
    assert Glyph.parse(str(corner_glyph)).data == corners

    alt = [1 if (y + x) % 2 == 0 else 0 for y in range(16) for x in range(width)]
    alt_glyph = Glyph.from_data("0041", alt)
    assert alt_glyph.data == alt
    if width >= 4:
        pat = SearchPattern([1, 0, 1, 0, 1, 0, 1, 0, 1], 3)
        expected = [
            (r, c)
            for r in range(14)
            for c in range(width - 2)
            if pat.matches(alt_glyph.data, width, r, c)
        ]
        assert alt_glyph.find_matches(pat) == expected


def test_glyph_records_and_equality():
    glyph = Glyph.parse("01f600:" + "f" * 64 + "\n")
    assert str(glyph) == "01F600:" + "F" * 64
    assert glyph == Glyph.from_data(0x1F600, [1] * 256)
    copy = glyph.copy()
    copy.hex_str = "0" * 64
    assert copy != glyph
    assert glyph.hex_str == "F" * 64
    with pytest.raises(ValueError):
        Glyph.parse("0041")


def test_patterns_validate_dimensions_and_values():
    assert SearchPattern([1] * 12, 3).height == 4
    for args in (([1] * 8, 2, 4), ([1] * 10, 3, 3), ([0] * 63, 21), ([1] * 9, 0)):
        with pytest.raises(ValueError):
            SearchPattern(*args)
    assert SearchPattern([1] * 60, 20).height == 3
    with pytest.raises(ValueError):
        SearchPattern([-1] * 9, 3)
    assert ReplacePattern([-1] * 9, 3).data == [-1] * 9


def test_find_replace_and_apply_patterns():
    glyph = Glyph.from_data(
        0x43, [1 if y < 3 and x < 3 else 0 for y in range(16) for x in range(8)]
    )
    search = SearchPattern([1] * 9, 3)
    assert glyph.find_matches(search) == [(0, 0)]

    glyph.replace(search, ReplacePattern([0, -1, 0] * 3, 3))
    assert glyph.data[:3] == [0, 1, 0]
    with pytest.raises(ValueError, match="same dimensions"):
        glyph.replace(search, ReplacePattern([0] * 12, 3))

    glyph.apply_pattern(13, 5, ReplacePattern([1] * 9, 3))
    assert glyph.data[-1] == 1
    with pytest.raises(ValueError, match="out of bounds"):
        glyph.apply_pattern(14, 0, ReplacePattern([1] * 9, 3))

    assert glyph.find_matches(SearchPattern([1] * 81, 9)) == []
    assert len(glyph.find_matches(SearchPattern([0] * 9, 3))) == 14 * 6
    original_hex = glyph.hex_str
    glyph.replace(SearchPattern([1] * 16, 4), ReplacePattern([0] * 16, 4))
    assert glyph.hex_str == original_hex

    wide = Glyph.from_data(
        0x4E00, [1 if (y % 4 == 0 and x % 3 == 0) else 0 for y in range(16) for x in range(16)]
    )
    pat = SearchPattern([1, 0, 0, 1, 0, 0, 0, 0, 0], 3)
    expected = [
        (r, c) for r in range(14) for c in range(14) if pat.matches(wide.data, wide.width, r, c)
    ]
    assert wide.find_matches(pat) == expected


def test_color_scheme_detects_and_decodes_pixels():
    assert ColorScheme("black_and_white") is ColorScheme.BLACK_AND_WHITE
    assert ColorScheme.detect([WHITE, BLACK], WHITE) is ColorScheme.BLACK_AND_WHITE
    assert ColorScheme.detect([WHITE, BLACK], BLACK) is ColorScheme.INVERTED_BLACK_AND_WHITE
    assert ColorScheme.detect([WHITE, TRANSPARENT], WHITE) is ColorScheme.TRANSPARENT_AND_WHITE
    with pytest.raises(ValueError):
        ColorScheme.detect([WHITE, (255, 0, 0, 255)], WHITE)

    scheme = ColorScheme.TRANSPARENT_AND_BLACK
    assert scheme.to_data(scheme.to_rgba([0, 1])) == [0, 1]
    with pytest.raises(ValueError, match="not part of"):
        scheme.to_data([WHITE])


def test_pattern_from_image(tmp_path, monkeypatch):
    image = Image.new("RGBA", (3, 3), TRANSPARENT)
    image.putpixel((0, 0), BLACK)
    image.putpixel((1, 0), WHITE)
    image.save(tmp_path / "pattern.png")
    assert ReplacePattern.from_image(tmp_path / "pattern.png").data == [1, 0] + [-1] * 7
    with pytest.raises(ValueError):
        SearchPattern.from_image(tmp_path / "pattern.png")

    class OversizedImage:
        size = (1024, 1024)

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def convert(self, mode):
            raise AssertionError("convert should not be called for invalid size")

    monkeypatch.setattr(Image, "open", lambda path: OversizedImage())
    with pytest.raises(ValueError, match="between 3 and 16"):
        ReplacePattern.from_image(tmp_path / "pattern.png")
