"""Extract a version's section from CHANGELOG.md for GitHub release notes."""

from __future__ import annotations

import argparse
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def extract_release_notes(changelog: str, version: str) -> str:
    """Return the markdown body for ``version`` from a Keep-a-Changelog file.

    Args:
        changelog: Full contents of ``CHANGELOG.md``.
        version: Package version or tag name (with or without a leading ``v``).

    Returns:
        The trimmed markdown section for ``version`` with a trailing newline.

    Raises:
        ValueError: If ``version`` is empty, missing from the changelog, or empty.
    """
    normalized = version.strip().removeprefix("v")
    if not normalized:
        raise ValueError("Version must not be empty.")
    heading = re.compile(rf"^##\s+\[{re.escape(normalized)}\](?:\s*-\s*.*)?\s*$")
    lines = changelog.splitlines()
    start: int | None = None
    for index, line in enumerate(lines):
        if heading.match(line):
            start = index + 1
            break
    if start is None:
        raise ValueError(f"Changelog section for version {normalized!r} was not found.")
    body_lines: list[str] = []
    for line in lines[start:]:
        if line.startswith("## "):
            break
        body_lines.append(line)
    notes = "\n".join(body_lines).strip()
    if not notes:
        raise ValueError(f"Changelog section for version {normalized!r} is empty.")
    return f"{notes}\n"


def main() -> None:
    """CLI entry point for extracting release notes from CHANGELOG.md."""
    parser = argparse.ArgumentParser(
        description="Extract a version's release notes from CHANGELOG.md."
    )
    parser.add_argument("version", help="Package version or tag (for example 0.9.1 or v0.9.1)")
    parser.add_argument(
        "--changelog",
        type=Path,
        default=REPO_ROOT / "CHANGELOG.md",
        help="Path to CHANGELOG.md",
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="Optional output file path (defaults to stdout)",
    )
    args = parser.parse_args()
    changelog = args.changelog.read_text(encoding="utf-8")
    notes = extract_release_notes(changelog, args.version)
    if args.output is not None:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(notes, encoding="utf-8")
    else:
        print(notes, end="")


if __name__ == "__main__":
    main()
