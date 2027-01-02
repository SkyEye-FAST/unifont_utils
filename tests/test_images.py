"""Glyph and page images."""

import pytest
from PIL import Image

from unifont_utils import ColorScheme, Glyph, GlyphSet
from unifont_utils.formats.image import (
    load_glyph_image,
    save_glyph_image,
    save_glyph_images,
    save_plane_image,
)
from unifont_utils.formats.page import _normalize_page, image_to_hex_page, save_page_image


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
    with pytest.raises(ValueError, match="4x16, 8x16, 12x16, 16x16 or 20x16"):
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


@pytest.mark.parametrize(
    "scheme",
    [ColorScheme.TRANSPARENT_AND_BLACK, ColorScheme.TRANSPARENT_AND_WHITE],
)
def test_bmp_page_images_are_opaque(tmp_path, glyphs, scheme):
    path = tmp_path / "page.bmp"
    save_page_image(glyphs, "4E", path, color_scheme=scheme)
    assert image_to_hex_page(path, "4E") == glyphs


@pytest.mark.parametrize("plane", [-1, 17, True])
def test_save_plane_image_rejects_invalid_plane(tmp_path, glyphs, plane):
    with pytest.raises(ValueError, match="between 0 and 16"):
        save_plane_image(glyphs, tmp_path / "plane.png", plane)


def test_save_glyph_images_validates_scheme_before_mkdir(tmp_path, glyphs):
    target = tmp_path / "out_dir"
    with pytest.raises(ValueError):
        save_glyph_images(glyphs, target, color_scheme="not_a_scheme")
    assert not target.exists()


@pytest.mark.parametrize("page", [True, 1.5, "+4E", "0x4E", 0x1100])
def test_normalize_page_rejects_invalid_values(page):
    with pytest.raises(ValueError, match="between 0x0 and 0x10FF"):
        _normalize_page(page)


def test_page_image_rejects_too_many_colors(tmp_path):
    path = tmp_path / "noisy.png"
    image = Image.new("RGBA", (576, 544), (255, 255, 255, 255))
    image.putpixel((0, 0), (0, 0, 0, 255))
    image.putpixel((1, 0), (255, 0, 0, 255))
    image.putpixel((2, 0), (0, 255, 0, 255))
    image.save(path)
    with pytest.raises(ValueError, match="black and white"):
        image_to_hex_page(path, 0)
    with pytest.raises(ValueError, match="not part of"):
        image_to_hex_page(path, 0, color_scheme=ColorScheme.BLACK_AND_WHITE)


def test_save_plane_image_places_narrow_and_wide_glyphs(tmp_path):
    glyphs = GlyphSet([("0001", "80" + "00" * 15), ("0002", "8001" + "0000" * 15)])
    path = tmp_path / "plane0.png"
    save_plane_image(glyphs, path, 0)
    with Image.open(path) as image:
        assert image.getpixel((16, 0)) == 0
        assert image.getpixel((17, 0)) != 0
        assert image.getpixel((32, 0)) == 0
        assert image.getpixel((47, 0)) == 0


def test_png_round_trip_preserves_top_right_foreground_and_respects_override(tmp_path):
    glyph = Glyph("0150", "01" + "00" * 15)
    path = tmp_path / "0150.png"
    save_glyph_image(glyph, path, ColorScheme.BLACK_AND_WHITE)
    assert load_glyph_image("0150", path) == glyph
    inverted = load_glyph_image("0150", path, ColorScheme.INVERTED_BLACK_AND_WHITE)
    assert inverted != glyph

    plain_path = tmp_path / "plain.png"
    with Image.new("RGBA", (8, 16), (255, 255, 255, 255)) as image:
        image.putpixel((7, 0), (0, 0, 0, 255))
        image.save(plain_path)
    assert load_glyph_image("0150", plain_path) == inverted


def test_invalid_image_sizes_reject_before_convert(tmp_path, monkeypatch):
    class StubImage:
        size = (1024, 1024)

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def convert(self, mode):
            raise AssertionError("convert should not be called for invalid size")

    monkeypatch.setattr(Image, "open", lambda path: StubImage())
    with pytest.raises(ValueError, match="4x16, 8x16, 12x16, 16x16 or 20x16"):
        load_glyph_image("0041", tmp_path / "dummy.png")
    with pytest.raises(ValueError, match="576x544"):
        image_to_hex_page(tmp_path / "dummy.png", 0)


def test_external_bmp_with_top_right_foreground_requires_explicit_scheme(tmp_path):
    bmp_path = tmp_path / "0150.bmp"
    with Image.new("RGB", (8, 16), (255, 255, 255)) as image:
        image.putpixel((7, 0), (0, 0, 0))
        image.save(bmp_path, "BMP")

    expected = Glyph("0150", "01" + "00" * 15)
    assert load_glyph_image("0150", bmp_path) != expected
    assert load_glyph_image("0150", bmp_path, color_scheme="black_and_white") == expected


@pytest.mark.parametrize("width", [4, 8, 12, 16, 20])
def test_glyph_png_round_trip_preserves_extended_widths_and_blanks(tmp_path, width):
    path = tmp_path / f"blank_{width}.png"
    blank = Glyph("0041", "0" * (width * 4))
    save_glyph_image(blank, path)
    loaded = load_glyph_image("0041", path)
    assert loaded == blank and loaded.width == width


def test_plane_and_page_extended_width_rules(tmp_path):
    narrow = GlyphSet([("0001", "9" * 16), ("0002", "801" * 16)])
    plane_path = tmp_path / "plane0.png"
    save_plane_image(narrow, plane_path, 0)
    with Image.open(plane_path) as image:
        assert image.getpixel((16, 0)) == 0
        assert image.getpixel((19, 0)) == 0
        assert image.getpixel((20, 0)) != 0
        assert image.getpixel((32, 0)) == 0
        assert image.getpixel((43, 0)) == 0
        assert image.getpixel((44, 0)) != 0

    plane_path.write_bytes(b"original")
    with pytest.raises(ValueError, match=r"U\+0003.*20"):
        save_plane_image(GlyphSet([("0003", "80001" * 16)]), plane_path, 0)
    assert plane_path.read_bytes() == b"original"

    page_path = tmp_path / "page.png"
    page_path.write_bytes(b"original")
    other_page = GlyphSet([("0100", "9" * 16)])
    save_page_image(other_page, "00", page_path)
    assert page_path.read_bytes() != b"original"

    page_path.write_bytes(b"original")
    for hex_str, width in (("9" * 16, 4), ("801" * 16, 12), ("80001" * 16, 20)):
        with pytest.raises(ValueError, match=rf"U\+0041.*{width}"):
            save_page_image(GlyphSet([("0041", hex_str)]), "00", page_path)
        assert page_path.read_bytes() == b"original"
