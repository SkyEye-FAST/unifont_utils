# @Author: SkyEye_FAST <skyeyefast@foxmail.com>
# @Copyright: Copyright (C) 2024-2026 SkyEye_FAST
"""Build the PyPI description from the README without GitHub alerts, which PyPI does not render."""

import re
from pathlib import Path

from hatchling.metadata.plugin.interface import MetadataHookInterface


class ReadmeHook(MetadataHookInterface):
    """Set the ``readme`` metadata field."""

    def update(self, metadata: dict) -> None:
        """Remove alert blocks such as ``> [!NOTE]`` and the blank line after them."""
        text = (Path(self.root) / "README.md").read_text(encoding="utf-8")
        text = re.sub(r"^> \[!\w+\]\n(?:>.*\n)+\n", "", text, flags=re.MULTILINE)
        metadata["readme"] = {"content-type": "text/markdown", "text": text}
