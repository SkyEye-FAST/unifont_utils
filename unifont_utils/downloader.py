# @Author: SkyEye_FAST <skyeyefast@foxmail.com>
# @Copyright: Copyright (C) 2024-2027 SkyEye_FAST
"""Download official GNU Unifont ``.hex`` releases from unifoundry.com."""

import gzip
import io
import math
import re
from collections.abc import Callable
from pathlib import Path

from unifont_utils._io import atomic_write
from unifont_utils._version import __version__
from unifont_utils.base import FilePath
from unifont_utils.glyph import Glyph

ProgressCallback = Callable[[int, int | None], None]
"""Receives the bytes downloaded so far and the total size, or ``None`` when unknown."""


def _version_key(version: str) -> tuple[int, ...]:
    return tuple(map(int, version.split(".")))


class UnifontDownloader:
    """Find and download Unifont releases from version 7.0.0 onwards."""

    BASE_URL = "https://unifoundry.com/pub/unifont/"
    MIN_MAJOR = 7
    DEFAULT_VARIANT = "unifont_all"
    MAX_ARCHIVE_BYTES = 16 * 1024 * 1024
    MAX_DECOMPRESSED_BYTES = 64 * 1024 * 1024
    ALLOWED_VARIANTS = (
        "unifont",
        "unifont_all",
        "unifont_csur",
        "unifont_jp",
        "unifont_jp_sample",
        "unifont_sample",
        "unifont_t",
        "unifont_t_sample",
        "unifont_upper",
        "unifont_upper_sample",
    )
    HEADERS = {
        "User-Agent": f"unifont-utils/{__version__} (+https://github.com/SkyEye-FAST/unifont_utils)"
    }

    def __init__(self, timeout: float = 30) -> None:
        """Create a downloader whose requests time out after ``timeout`` seconds."""
        if (
            isinstance(timeout, bool)
            or not isinstance(timeout, (int, float))
            or not (timeout > 0)
            or math.isinf(timeout)
        ):
            raise ValueError("Timeout must be a positive finite number.")
        self.timeout = timeout

    @classmethod
    def normalize_version(cls, version: str) -> str:
        """Return ``<major>.<minor>.<patch>`` from a version such as ``v17.0.03``.

        Raises:
            ValueError: If the version is malformed or older than 7.0.0.
        """
        match = re.fullmatch(r"[vV]?(\d+\.\d+\.\d+)", version.strip())
        if not match:
            raise ValueError("Invalid version format. Expected <major>.<minor>.<patch>.")
        if _version_key(match[1])[0] < cls.MIN_MAJOR:
            raise ValueError(f"Unifont version must be >= {cls.MIN_MAJOR}.0.0.")
        return match[1]

    @classmethod
    def normalize_variant(cls, variant: str | None) -> str:
        """Return the lowercase variant name; ``None`` selects ``unifont_all``.

        Raises:
            ValueError: If the variant is not one of :attr:`ALLOWED_VARIANTS`.
        """
        normalized = (variant or cls.DEFAULT_VARIANT).strip().lower()
        if normalized not in cls.ALLOWED_VARIANTS:
            allowed = ", ".join(cls.ALLOWED_VARIANTS)
            raise ValueError(f"Invalid variant '{normalized}'. Allowed: {allowed}.")
        return normalized

    @classmethod
    def parse_versions(cls, content: str) -> list[str]:
        """Return the supported versions linked from a release index page, oldest first."""
        versions = set(re.findall(r"unifont-(\d+\.\d+\.\d+)(?=[/\"'])", content))
        return sorted(
            (version for version in versions if _version_key(version)[0] >= cls.MIN_MAJOR),
            key=_version_key,
        )

    def latest_version(self) -> str:
        """Return the latest released version.

        Raises:
            ValueError: If the release index lists no supported version.
        """
        import requests

        response = requests.get(self.BASE_URL, headers=self.HEADERS, timeout=self.timeout)
        response.raise_for_status()
        versions = self.parse_versions(response.text)
        if not versions:
            raise ValueError("Unable to determine the latest Unifont version.")
        return versions[-1]

    def build_download_url(self, version: str, *, variant: str | None = None) -> str:
        """Return the URL of a release's compressed ``.hex`` file."""
        version = self.normalize_version(version)
        variant = self.normalize_variant(variant)
        return f"{self.BASE_URL}unifont-{version}/font-builds/{variant}-{version}.hex.gz"

    def download_hex(
        self,
        version: str | None = None,
        output: FilePath | None = None,
        *,
        force: bool = False,
        variant: str | None = None,
        progress_callback: ProgressCallback | None = None,
    ) -> tuple[Path, str]:
        """Download and decompress a ``.hex`` file.

        The output is written only after the download and decompression succeed.

        Args:
            version: Release version; the latest release when ``None``.
            output: Destination path; ``./<variant>-<version>.hex`` when ``None``.
            force: Overwrite an existing destination.
            variant: Font build variant; ``unifont_all`` when ``None``.
            progress_callback: Called as the archive downloads.

        Returns:
            The destination path and the downloaded version.

        Raises:
            FileExistsError: If the destination exists and ``force`` is false.
        """
        version = self.normalize_version(version) if version else self.latest_version()
        variant = self.normalize_variant(variant)
        output_path = Path(output) if output else Path.cwd() / f"{variant}-{version}.hex"
        if output_path.is_dir():
            raise IsADirectoryError(f"Destination is a directory: {output_path}")
        if (output_path.exists() or output_path.is_symlink()) and not force:
            raise FileExistsError(f"Destination already exists: {output_path}")

        archive = self._download(
            self.build_download_url(version, variant=variant), progress_callback
        )
        content = self._decompress(archive)
        _validate_hex_bytes(content)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with atomic_write(output_path, binary=True, overwrite=force) as file:
            file.write(content)
        return output_path, version

    def _decompress(self, archive: bytes) -> bytes:
        """Decompress a non-empty gzip archive while enforcing size limits."""
        if not archive:
            raise ValueError("Downloaded archive is empty.")
        if len(archive) > self.MAX_ARCHIVE_BYTES:
            raise ValueError(f"Downloaded archive exceeds limit of {self.MAX_ARCHIVE_BYTES} bytes.")
        output = io.BytesIO()
        try:
            with gzip.GzipFile(fileobj=io.BytesIO(archive)) as gz:
                while chunk := gz.read(64 * 1024):
                    if output.tell() + len(chunk) > self.MAX_DECOMPRESSED_BYTES:
                        raise ValueError(
                            "Decompressed .hex file exceeds limit of "
                            f"{self.MAX_DECOMPRESSED_BYTES} bytes."
                        )
                    output.write(chunk)
        except EOFError as exc:
            raise OSError("Truncated gzip archive.") from exc
        content = output.getvalue()
        if not content:
            raise ValueError("Downloaded .hex file is empty.")
        return content

    def _download(self, url: str, progress_callback: ProgressCallback | None = None) -> bytes:
        """Return the body of a URL, reporting progress as it streams."""
        import requests

        with requests.get(url, headers=self.HEADERS, timeout=self.timeout, stream=True) as response:
            response.raise_for_status()
            raw_length = response.headers.get("Content-Length", "").strip()
            total = int(raw_length) if raw_length.isdigit() and int(raw_length) > 0 else None
            if total is not None and total > self.MAX_ARCHIVE_BYTES:
                raise ValueError(
                    f"Downloaded archive exceeds limit of {self.MAX_ARCHIVE_BYTES} bytes."
                )
            buffer = io.BytesIO()
            if progress_callback:
                progress_callback(0, total)
            for chunk in response.iter_content(64 * 1024):
                if buffer.tell() + len(chunk) > self.MAX_ARCHIVE_BYTES:
                    raise ValueError(
                        f"Downloaded archive exceeds limit of {self.MAX_ARCHIVE_BYTES} bytes."
                    )
                buffer.write(chunk)
                if progress_callback:
                    progress_callback(buffer.tell(), total)
            return buffer.getvalue()


def _validate_hex_bytes(content: bytes) -> None:
    """Validate downloaded UTF-8 ``.hex`` bytes before committing them to disk."""
    try:
        text = content.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("Downloaded file is not valid UTF-8 .hex data.") from exc
    seen: set[str] = set()
    for line_number, line in enumerate(io.StringIO(text), 1):
        if not line.strip():
            continue
        try:
            glyph = Glyph.parse(line, extended=False)
        except ValueError as exc:
            raise ValueError(f"Downloaded .hex line {line_number}: {exc}") from exc
        if glyph.code_point in seen:
            raise ValueError(f"Downloaded .hex line {line_number}: duplicate {glyph.label}.")
        seen.add(glyph.code_point)
    if not seen:
        raise ValueError("Downloaded .hex file contains no glyphs.")


__all__ = ["ProgressCallback", "UnifontDownloader"]
