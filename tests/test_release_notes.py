import importlib.util
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = REPO_ROOT / "scripts" / "release_notes.py"
SPEC = importlib.util.spec_from_file_location("release_notes", MODULE_PATH)
assert SPEC is not None and SPEC.loader is not None
release_notes = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = release_notes
SPEC.loader.exec_module(release_notes)


def test_extract_release_notes() -> None:
    changelog = (REPO_ROOT / "CHANGELOG.md").read_text(encoding="utf-8")

    notes_080 = release_notes.extract_release_notes(changelog, "0.8.0")
    assert "unifont_utils.operations" in notes_080
    assert "## [0.8.0]" not in notes_080
    assert notes_080.endswith("\n")

    notes_090 = release_notes.extract_release_notes(changelog, "0.9.0")
    assert "Support for Python 3.15" in notes_090
    assert "unifont_utils.operations" not in notes_090

    notes_091 = release_notes.extract_release_notes(changelog, "v0.9.1")
    assert "SURROGATES" in notes_091
    assert "Support for Python 3.15" not in notes_091

    with pytest.raises(ValueError, match="not found"):
        release_notes.extract_release_notes(changelog, "9.9.9")

    with pytest.raises(ValueError, match="empty"):
        release_notes.extract_release_notes(
            "## [1.0.0] - 2027-01-02\n\n## [0.9.1]\n- init\n", "1.0.0"
        )
