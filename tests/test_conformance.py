"""Results shared with the JavaScript library unifont-utils-js."""

import json
from pathlib import Path

import pytest

from unifont_utils import Glyph, GlyphSet
from unifont_utils.base import normalize_hex
from unifont_utils.formats import to_bdf
from unifont_utils.operations import coverage

DATA = json.loads((Path(__file__).parent / "fixtures/conformance.json").read_text("utf-8"))


@pytest.mark.parametrize("case", DATA["codePoints"], ids=lambda case: case["input"])
def test_code_points(case):
    if case["key"] is None:
        with pytest.raises(ValueError, match=r"Invalid code point|Surrogate"):
            Glyph(case["input"], "0" * 32)
    else:
        assert Glyph(case["input"], "0" * 32).code_point == case["key"]


def test_bitmaps():
    for case in DATA["bitmaps"]:
        glyph = Glyph(0, case["hexValue"])
        pixels = [list(divmod(i, glyph.width)) for i, pixel in enumerate(glyph.data) if pixel]
        assert (glyph.width, pixels) == (case["width"], case["pixels"])
    for hex_str in DATA["invalidBitmaps"]:
        with pytest.raises(ValueError, match="Invalid .hex bitmap"):
            normalize_hex(hex_str)


def test_bdf():
    case = DATA["bdf"]
    glyphs = GlyphSet(Glyph.parse(record) for record in case["records"])
    assert to_bdf(glyphs, case["familyName"]) == case["text"]


def test_surrogates_remain_valid_bounds():
    glyphs = GlyphSet([("D7FF", "0" * 32), ("E000", "0" * 32)])
    assert len(list(glyphs.iter_range("D800", "E000"))) == 1
    assert coverage(glyphs, [("D800", "DB7F", "High Surrogates")])[0]["defined"] == 0
