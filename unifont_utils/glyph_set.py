# @Author: SkyEye_FAST <skyeyefast@foxmail.com>
# @Copyright: Copyright (C) 2024-2026 SkyEye_FAST
"""Collections of glyphs and the GNU Unifont ``.hex`` file format."""

from bisect import bisect_left, bisect_right
from collections.abc import Iterable, Iterator, Mapping
from pathlib import Path
from types import MappingProxyType
from typing import Self

from unifont_utils._io import atomic_write
from unifont_utils.base import (
    CodePoint,
    FilePath,
    code_point_value,
    format_code_point,
    normalize_code_point,
)
from unifont_utils.glyph import Glyph

GlyphLike = Glyph | tuple[CodePoint, str]
"""A glyph, or a ``(code_point, hex_str)`` pair describing one."""


def _sort_key(code_point: str) -> tuple[int, str]:
    # Normalized keys have four digits in the BMP and six elsewhere, so this is numeric order.
    return len(code_point), code_point


def _as_glyph(glyph: GlyphLike) -> Glyph:
    return glyph if isinstance(glyph, Glyph) else Glyph(*glyph)


class GlyphSet:
    """Glyphs keyed by normalized code point and iterated in code point order."""

    def __init__(self, glyphs: Iterable[GlyphLike] = ()) -> None:
        """Create a set from glyphs or ``(code_point, hex_str)`` pairs.

        Raises:
            ValueError: If a code point occurs more than once.
        """
        self._glyphs: dict[str, Glyph] = {}
        self._sorted_keys: list[str] | None = None
        for glyph in glyphs:
            self.add_glyph(glyph)

    def _ordered_keys(self) -> list[str]:
        if self._sorted_keys is None:
            self._sorted_keys = sorted(self._glyphs, key=_sort_key)
        return self._sorted_keys

    def __repr__(self) -> str:
        """Return a short description of the set."""
        return f"<GlyphSet with {len(self)} glyphs>"

    def __len__(self) -> int:
        """Return the number of glyphs."""
        return len(self._glyphs)

    def __iter__(self) -> Iterator[Glyph]:
        """Iterate over glyphs in code point order."""
        return (self._glyphs[code_point] for code_point in self._ordered_keys())

    def __contains__(self, code_point: CodePoint) -> bool:
        """Return whether a glyph exists for a code point."""
        return normalize_code_point(code_point) in self._glyphs

    def __getitem__(self, code_point: CodePoint) -> Glyph:
        """Return the glyph of a code point.

        Raises:
            KeyError: If the set has no glyph for the code point.
        """
        glyph = self.get(code_point)
        if glyph is None:
            raise KeyError(f"Glyph {format_code_point(code_point)} not found.")
        return glyph

    def __eq__(self, other: object) -> bool:
        """Sets are equal when they contain equal glyphs."""
        if not isinstance(other, GlyphSet):
            return NotImplemented
        return self._glyphs == other._glyphs

    @property
    def code_points(self) -> list[str]:
        """Normalized code points in numeric order."""
        return list(self._ordered_keys())

    @property
    def mapping(self) -> Mapping[str, Glyph]:
        """Read-only view of glyphs keyed by normalized code point."""
        return MappingProxyType(self._glyphs)

    def _range_bounds(self, start: CodePoint, end: CodePoint) -> tuple[list[str], int, int]:
        first, last = code_point_value(start), code_point_value(end)
        if first > last:
            raise ValueError(
                f"Range start {format_code_point(first)} exceeds end {format_code_point(last)}."
            )
        keys = self._ordered_keys()
        first_key = normalize_code_point(first)
        last_key = normalize_code_point(last)
        lo = bisect_left(keys, _sort_key(first_key), key=_sort_key)
        hi = bisect_right(keys, _sort_key(last_key), key=_sort_key)
        return keys, lo, hi

    def iter_range(self, start: CodePoint, end: CodePoint) -> Iterator[Glyph]:
        """Iterate over glyphs in an inclusive code point range in numeric order.

        Raises:
            ValueError: If ``start`` or ``end`` is invalid or ``start > end``.
        """
        keys, lo, hi = self._range_bounds(start, end)
        return (self._glyphs[code] for code in keys[lo:hi])

    def count_range(self, start: CodePoint, end: CodePoint) -> int:
        """Count glyphs in an inclusive code point range.

        Raises:
            ValueError: If ``start`` or ``end`` is invalid or ``start > end``.
        """
        _, lo, hi = self._range_bounds(start, end)
        return hi - lo

    def get(self, code_point: CodePoint, default: Glyph | None = None) -> Glyph | None:
        """Return the glyph of a code point, or ``default`` when it is missing."""
        return self._glyphs.get(normalize_code_point(code_point), default)

    def add_glyph(self, glyph: GlyphLike) -> None:
        """Add a glyph.

        Raises:
            ValueError: If the set already has a glyph for the code point.
        """
        glyph = _as_glyph(glyph)
        if glyph.code_point in self._glyphs:
            raise ValueError(f"Glyph {glyph.label} already exists.")
        self._glyphs[glyph.code_point] = glyph
        self._sorted_keys = None

    def update_glyph(self, glyph: GlyphLike) -> None:
        """Replace an existing glyph.

        Raises:
            KeyError: If the set has no glyph for the code point.
        """
        glyph = _as_glyph(glyph)
        if glyph.code_point not in self._glyphs:
            raise KeyError(f"Glyph {glyph.label} not found.")
        self._glyphs[glyph.code_point] = glyph

    def set_glyph(self, glyph: GlyphLike) -> None:
        """Add a glyph, replacing any glyph that has the same code point."""
        glyph = _as_glyph(glyph)
        if glyph.code_point not in self._glyphs:
            self._sorted_keys = None
        self._glyphs[glyph.code_point] = glyph

    def remove_glyph(self, code_point: CodePoint) -> Glyph:
        """Remove and return the glyph of a code point.

        Raises:
            KeyError: If the set has no glyph for the code point.
        """
        glyph = self[code_point]
        del self._glyphs[glyph.code_point]
        self._sorted_keys = None
        return glyph

    def copy(self) -> Self:
        """Return a set of independent glyph copies."""
        return GlyphSet(glyph.copy() for glyph in self)

    @classmethod
    def load_hex_file(cls, file_path: FilePath, *, extended: bool = False) -> Self:
        """Load a UTF-8 ``.hex`` file of ``codepoint:bitmap`` records; blank lines are ignored.

        By default only 8x16 and 16x16 glyphs are accepted. Pass ``extended=True`` to
        accept 4x16, 12x16 and 20x16 glyphs as well.

        Raises:
            ValueError: If a record is malformed or repeats a code point.
        """
        glyphs = cls()
        with Path(file_path).open(encoding="utf-8") as file:
            for line_number, line in enumerate(file, 1):
                if not line.strip():
                    continue
                try:
                    glyphs.add_glyph(Glyph.parse(line, extended=extended))
                except ValueError as exc:
                    raise ValueError(f"{file_path}, line {line_number}: {exc}") from exc
        return glyphs

    def save_hex_file(self, file_path: FilePath) -> None:
        """Save the glyphs as a ``.hex`` file sorted by code point."""
        with atomic_write(file_path, encoding="utf-8", newline="\n") as file:
            file.writelines(f"{glyph}\n" for glyph in self)


__all__ = ["GlyphLike", "GlyphSet"]
