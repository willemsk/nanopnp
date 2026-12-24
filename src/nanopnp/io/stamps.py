"""What was read of a file, kept while the file's time, size and inode stand."""

from __future__ import annotations

import threading
from collections.abc import Callable, Hashable
from pathlib import Path

__all__ = ["KEPT_FILES", "KEPT_RUNS", "Stamped", "stamp_of"]

KEPT_FILES = 4096
"""The most files whose reading :class:`Stamped` keeps."""

KEPT_RUNS = 32_768
"""The most runs or sweep points whose short records are kept, more than a large project holds.

A list read whole each time keeps nothing once it is longer than this.
"""


class Stamped[T]:
    """What a reader made of each path, kept while the path's stamp stands.

    ``stamp`` gives a path's stamp, None where it is not there: by default a file's time, size and
    inode. Above ``most`` paths, the one read longest ago is dropped.
    """

    def __init__(
        self, stamp: Callable[[Path], Hashable] | None = None, most: int = KEPT_FILES
    ) -> None:
        self._stamp = stamp_of if stamp is None else stamp
        self._most = most
        self._lock = threading.Lock()
        self._kept: dict[Path, tuple[Hashable, T]] = {}

    def __call__(self, path: Path, read: Callable[[Path], T]) -> T:
        """Return what ``read`` makes of ``path``, read only where its stamp changed."""
        # Taken before the path is read: one written meanwhile is read again.
        stamp = self._stamp(path)
        with self._lock:
            found = self._kept.get(path)
        if found is not None and found[0] == stamp:
            return found[1]
        made = read(path)
        with self._lock:
            self._kept.pop(path, None)
            if stamp is not None:
                self._kept[path] = (stamp, made)
            while len(self._kept) > self._most:
                del self._kept[next(iter(self._kept))]
        return made


def stamp_of(path: Path) -> tuple[int, int, int] | None:
    """Return a file's time, size and inode, or None where no file stands."""
    try:
        stat = path.stat()
    except OSError:
        return None
    return stat.st_mtime_ns, stat.st_size, stat.st_ino
