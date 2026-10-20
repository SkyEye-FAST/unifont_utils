"""Glyph and page images."""

import pytest
from PIL import Image

from unifont_utils import ColorScheme, Glyph, GlyphSet
from unifont_utils.formats.image import load_glyph_image, save_glyph_image
from unifont_utils.formats.page import image_to_hex_page, save_page_image


@pytest.fixture()
def glyphs():
    return GlyphSet(
        [
            Glyph.from_data(0x4E00, [1 if i % 17 == 0 else 0 for i in range(256)]),
            Glyph.from_data(0x4E01, [1 if i % 8 == 0 else 0 for i in range(128)]),
        ]
    )


@pytest.mark.parametrize("scheme", list(ColorScheme))
def test_glyph_image_round_trip(tmp_path, glyphs, scheme):
    glyph = glyphs["4E00"]
    save_glyph_image(glyph, tmp_path / "glyph.png", scheme)
    assert load_glyph_image(0x4E00, tmp_path / "glyph.png") == glyph
    assert load_glyph_image(0x4E00, tmp_path / "glyph.png", scheme) == glyph


def test_bmp_glyph_images_are_opaque(tmp_path, glyphs):
    path = tmp_path / "glyph.bmp"
    save_glyph_image(glyphs["4E01"], path, ColorScheme.TRANSPARENT_AND_WHITE)
    assert load_glyph_image(0x4E01, path, ColorScheme.INVERTED_BLACK_AND_WHITE) == glyphs["4E01"]


def test_glyph_image_size_is_checked(tmp_path):
    Image.new("RGBA", (10, 16)).save(tmp_path / "wide.png")
    with pytest.raises(ValueError, match="8x16 or 16x16"):
        load_glyph_image(0, tmp_path / "wide.png")


@pytest.mark.parametrize("scheme", ["black_and_white", "transparent_and_white"])
def test_page_image_round_trip(tmp_path, glyphs, scheme):
    path = tmp_path / "page.png"
    save_page_image(glyphs, "4E", path, color_scheme=scheme)
    with Image.open(path) as image:
        assert image.size == (576, 544)
    assert image_to_hex_page(path, 0x4E) == glyphs
    assert image_to_hex_page(path, 0x4E, color_scheme=scheme) == glyphs


def test_page_image_size_is_checked(tmp_path):
    Image.new("RGBA", (10, 10)).save(tmp_path / "bad.png")
    with pytest.raises(ValueError, match="576x544"):
        image_to_hex_page(tmp_path / "bad.png", 0)
