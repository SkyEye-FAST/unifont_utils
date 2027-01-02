# @Author: SkyEye_FAST <skyeyefast@foxmail.com>
# @Copyright: Copyright (C) 2024-2027 SkyEye_FAST
"""Font, text and image formats other than ``.hex``, which :class:`GlyphSet` reads itself."""

from importlib import import_module
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from unifont_utils.formats.bdf import from_bdf, load_bdf_file, save_bdf_file, to_bdf
    from unifont_utils.formats.hex import check_hex_file
    from unifont_utils.formats.hexdraw import from_hexdraw, to_hexdraw
    from unifont_utils.formats.image import (
        load_glyph_image,
        save_glyph_image,
        save_glyph_images,
        save_plane_image,
    )
    from unifont_utils.formats.opentype import save_opentype
    from unifont_utils.formats.page import hex_page_to_image, image_to_hex_page, save_page_image
    from unifont_utils.formats.tables import read_blocks, read_combining, read_ranges

_LAZY_EXPORTS: dict[str, tuple[str, str]] = {
    "check_hex_file": ("unifont_utils.formats.hex", "check_hex_file"),
    "from_bdf": ("unifont_utils.formats.bdf", "from_bdf"),
    "from_hexdraw": ("unifont_utils.formats.hexdraw", "from_hexdraw"),
    "hex_page_to_image": ("unifont_utils.formats.page", "hex_page_to_image"),
    "image_to_hex_page": ("unifont_utils.formats.page", "image_to_hex_page"),
    "load_bdf_file": ("unifont_utils.formats.bdf", "load_bdf_file"),
    "load_glyph_image": ("unifont_utils.formats.image", "load_glyph_image"),
    "read_blocks": ("unifont_utils.formats.tables", "read_blocks"),
    "read_combining": ("unifont_utils.formats.tables", "read_combining"),
    "read_ranges": ("unifont_utils.formats.tables", "read_ranges"),
    "save_bdf_file": ("unifont_utils.formats.bdf", "save_bdf_file"),
    "save_glyph_image": ("unifont_utils.formats.image", "save_glyph_image"),
    "save_glyph_images": ("unifont_utils.formats.image", "save_glyph_images"),
    "save_opentype": ("unifont_utils.formats.opentype", "save_opentype"),
    "save_page_image": ("unifont_utils.formats.page", "save_page_image"),
    "save_plane_image": ("unifont_utils.formats.image", "save_plane_image"),
    "to_bdf": ("unifont_utils.formats.bdf", "to_bdf"),
    "to_hexdraw": ("unifont_utils.formats.hexdraw", "to_hexdraw"),
}

__all__ = [
    "check_hex_file",
    "from_bdf",
    "from_hexdraw",
    "hex_page_to_image",
    "image_to_hex_page",
    "load_bdf_file",
    "load_glyph_image",
    "read_blocks",
    "read_combining",
    "read_ranges",
    "save_bdf_file",
    "save_glyph_image",
    "save_glyph_images",
    "save_opentype",
    "save_page_image",
    "save_plane_image",
    "to_bdf",
    "to_hexdraw",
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
