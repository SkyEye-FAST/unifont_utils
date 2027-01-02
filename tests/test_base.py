"""Code point and bitmap normalization."""

import pytest

from unifont_utils.base import format_code_point, normalize_code_point, normalize_hex


@pytest.mark.parametrize(
    ("code_point", "expected"),
    [(0x41, "0041"), ("41", "0041"), ("000041", "0041"), ("1f600", "01F600"), (0x10FFFF, "10FFFF")],
)
def test_normalize_code_point(code_point, expected):
    assert normalize_code_point(code_point) == expected


@pytest.mark.parametrize(
    "code_point",
    [-1, 0x110000, "", "ZZ", "U+0041", "0x41", "+41", "00_41", " 41 ", True, False, 65.5],
)
def test_normalize_code_point_rejects_invalid_values(code_point):
    with pytest.raises(ValueError, match="Invalid code point"):
        normalize_code_point(code_point)


def test_format_code_point_drops_unneeded_zeroes():
    assert format_code_point("41") == "U+0041"
    assert format_code_point("01F600") == "U+1F600"


def test_normalize_hex():
    assert normalize_hex("a" * 32) == "A" * 32
    assert normalize_hex("0" * 64) == "0" * 64
    for digits in (16, 32, 48, 64, 80):
        assert normalize_hex("a" * digits) == "A" * digits
    for digits in (16, 48, 80):
        with pytest.raises(ValueError, match="Invalid .hex bitmap"):
            normalize_hex("0" * digits, extended=False)
    for invalid in ("", "0" * 33, "G" * 32, "0" * 15, "0" * 17, "0" * 79, "0" * 81):
        with pytest.raises(ValueError, match="Invalid .hex bitmap"):
            normalize_hex(invalid)
