"""Unifont Utils: read, edit, convert and generate GNU Unifont glyphs.

The core model is exported here. Feature modules are imported separately:
:mod:`unifont_utils.operations`, :mod:`unifont_utils.generators`,
:mod:`unifont_utils.formats` and :mod:`unifont_utils.downloader`.
"""

from importlib import import_module
from typing import TYPE_CHECKING, Any

from unifont_utils._version import __version__
from unifont_utils.colors import ColorScheme
from unifont_utils.converter import Converter
from unifont_utils.glyph import Glyph
from unifont_utils.glyph_set import GlyphSet
from unifont_utils.patterns import Pattern, ReplacePattern, SearchPattern

if TYPE_CHECKING:
    from unifont_utils.display import print_diff, print_glyph
    from unifont_utils.downloader import UnifontDownloader

_LAZY_EXPORTS: dict[str, tuple[str, str]] = {
    "UnifontDownloader": ("unifont_utils.downloader", "UnifontDownloader"),
    "print_diff": ("unifont_utils.display", "print_diff"),
    "print_glyph": ("unifont_utils.display", "print_glyph"),
}

__author__ = "SkyEye_FAST"
__copyright__ = "Copyright (C) 2024-2027 SkyEye_FAST"
__license__ = "GPL-3.0-or-later"
__maintainer__ = "SkyEye_FAST"
__email__ = "skyeyefast@foxmail.com"

__all__ = [
    "ColorScheme",
    "Converter",
    "Glyph",
    "GlyphSet",
    "Pattern",
    "ReplacePattern",
    "SearchPattern",
    "UnifontDownloader",
    "__version__",
    "print_diff",
    "print_glyph",
]


def __getattr__(name: str) -> Any:
    target = _LAZY_EXPORTS.get(name)
    if target is None:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    module_name, attr_name = target
    value = getattr(import_module(module_name), attr_name)
    globals()[name] = value
    return value


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(__all__))
