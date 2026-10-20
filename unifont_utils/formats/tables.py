# @Author: SkyEye_FAST <skyeyefast@foxmail.com>
# @Copyright: Copyright (C) 2024-2026 SkyEye_FAST
"""Readers for the plain-text tables used alongside Unifont fonts."""

from collections.abc import Iterator
from pathlib import Path

from unifont_utils.base import FilePath, normalize_code_point


def _records(file_path: FilePath, comment: str) -> Iterator[tuple[int, str]]:
    """Yield line numbers and the non-empty content of each line before a comment."""
    with Path(file_path).open(encoding="utf-8") as file:
        for line_number, line in enumerate(file, 1):
            content = line.split(comment, 1)[0].strip()
            if content:
                yield line_number, content


def read_combining(file_path: FilePath) -> dict[str, int]:
    """Read GNU Unifont ``combining.txt``: ``codepoint:offset`` records, offsets in pixels."""
    offsets = {}
    for line_number, content in _records(file_path, "#"):
        code_point, _, offset = content.partition(":")
        try:
            offsets[normalize_code_point(code_point.strip())] = int(offset)
        except ValueError as exc:
            raise ValueError(f"{file_path}, line {line_number}: {exc}") from exc
    return offsets


def read_blocks(file_path: FilePath) -> list[tuple[str, str, str]]:
    """Read Unicode ``Blocks.txt``: ``start..end; name`` records."""
    blocks = []
    for line_number, content in _records(file_path, "#"):
        bounds, _, name = content.partition(";")
        start, dots, end = bounds.partition("..")
        if not dots or not name.strip():
            raise ValueError(f"{file_path}, line {line_number}: expected 'start..end; name'.")
        blocks.append((start.strip(), end.strip(), name.strip()))
    return blocks


def read_ranges(file_path: FilePath) -> list[tuple[str, str]]:
    """Read GNU unihexfill ranges: a code point or ``start end`` per line, ``;`` comments."""
    ranges = []
    for line_number, content in _records(file_path, ";"):
        bounds = content.split()
        if len(bounds) > 2:
            raise ValueError(f"{file_path}, line {line_number}: expected one or two code points.")
        ranges.append((bounds[0], bounds[-1]))
    return ranges


__all__ = ["read_blocks", "read_combining", "read_ranges"]
