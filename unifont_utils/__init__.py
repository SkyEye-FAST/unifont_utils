"""Unifont Utils: read, edit, convert and generate GNU Unifont glyphs.

The core model is exported here. Feature modules are imported separately:
:mod:`unifont_utils.operations`, :mod:`unifont_utils.generators`,
:mod:`unifont_utils.formats` and :mod:`unifont_utils.downloader`.
"""

from unifont_utils._version import __version__
from unifont_utils.colors import ColorScheme
from unifont_utils.converter import Converter
from unifont_utils.display import print_diff, print_glyph
from unifont_utils.downloader import UnifontDownloader
from unifont_utils.glyph import Glyph
from unifont_utils.glyph_set import GlyphSet
from unifont_utils.patterns import Pattern, ReplacePattern, SearchPattern

__author__ = "SkyEye_FAST"
__copyright__ = "Copyright (C) 2024-2026 SkyEye_FAST"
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
