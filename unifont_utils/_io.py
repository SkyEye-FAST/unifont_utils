# @Author: SkyEye_FAST <skyeyefast@foxmail.com>
# @Copyright: Copyright (C) 2024-2027 SkyEye_FAST
"""Atomic file writes with optional exclusive (no-overwrite) commit semantics."""

import os
import stat
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import IO, Any

from unifont_utils.base import FilePath


@contextmanager
def atomic_write(
    file_path: FilePath,
    *,
    binary: bool = False,
    overwrite: bool = True,
    encoding: str = "utf-8",
    newline: str | None = "\n",
) -> Iterator[IO[Any]]:
    """Open a temporary file in the destination directory and commit on success.

    When ``overwrite`` is true, the target is replaced atomically with
    :func:`os.replace` while following symlinks and preserving file mode.
    When ``overwrite`` is false, commit uses :func:`os.link` (or exclusive
    creation as a fallback) so concurrent creation of the target raises
    :class:`FileExistsError` instead of overwriting it.
    """
    target = Path(file_path)
    if target.is_dir():
        raise IsADirectoryError(f"Destination is a directory: {target}")
    if not overwrite and (target.exists() or target.is_symlink()):
        raise FileExistsError(f"Destination already exists: {target}")

    real_target = Path(os.path.realpath(target)) if overwrite and target.is_symlink() else target
    existing_mode: int | None = None
    if overwrite and real_target.exists():
        existing_mode = stat.S_IMODE(real_target.stat().st_mode)

    fd, raw_tmp = tempfile.mkstemp(
        prefix=f".{real_target.name}.",
        suffix=".tmp",
        dir=real_target.parent,
    )
    tmp_path = Path(raw_tmp)
    file: IO[Any] | None = None
    committed = False
    try:
        mode = "wb" if binary else "w"
        file = os.fdopen(
            fd,
            mode,
            encoding=None if binary else encoding,
            newline=None if binary else newline,
        )
        fd = -1
        yield file
        file.flush()
        file.close()
        file = None

        if existing_mode is not None:
            os.chmod(tmp_path, existing_mode)

        if overwrite:
            os.replace(tmp_path, real_target)
            committed = True
        else:
            try:
                os.link(tmp_path, real_target)
            except FileExistsError:
                raise
            except OSError:
                data = tmp_path.read_bytes()
                exclusive: IO[bytes] | None = None
                created_target = False
                try:
                    exclusive = real_target.open("xb")
                    created_target = True
                    exclusive.write(data)
                    exclusive.flush()
                    exclusive.close()
                    exclusive = None
                except BaseException:
                    if exclusive is not None:
                        exclusive.close()
                    if created_target:
                        real_target.unlink(missing_ok=True)
                    raise
            committed = True
    finally:
        if file is not None:
            file.close()
        elif fd >= 0:
            os.close(fd)
        if not committed or not overwrite:
            tmp_path.unlink(missing_ok=True)


__all__ = ["atomic_write"]
