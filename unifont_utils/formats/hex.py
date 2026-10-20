# @Author: SkyEye_FAST <skyeyefast@foxmail.com>
# @Copyright: Copyright (C) 2024-2026 SkyEye_FAST
"""Diagnostics for GNU Unifont ``.hex`` files.

Use :meth:`GlyphSet.load_hex_file` and :meth:`GlyphSet.save_hex_file` to read and write them.
"""

from pathlib import Path

from unifont_utils.base import FilePath
from unifont_utils.glyph import Glyph


def check_hex_file(file_path: FilePath) -> list[str]:
    """Report malformed records, duplicate code points and records out of numeric order."""
    issues = []
    first_lines: dict[str, int] = {}
    previous = -1
    with Path(file_path).open(encoding="utf-8") as file:
        for line_number, line in enumerate(file, 1):
            if not line.strip():
                continue
            try:
                code_point = Glyph.parse(line).code_point
            except ValueError as exc:
                issues.append(f"Line {line_number}: {exc}")
                continue
            if code_point in first_lines:
                issues.append(
                    f"Line {line_number}: duplicate U+{code_point} "
                    f"(first at line {first_lines[code_point]})."
                )
            first_lines.setdefault(code_point, line_number)
            value = int(code_point, 16)
            if value < previous:
                issues.append(f"Line {line_number}: U+{code_point} is out of order.")
            previous = value
    return issues


__all__ = ["check_hex_file"]
