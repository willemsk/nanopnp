"""What a plugin's Python side receives and may return: its context, and arrays sent as bytes."""

from __future__ import annotations

import json
import struct
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

from nanopnp.core.errors import InvalidValueError

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.project import Project

__all__ = ["ARRAYS_MEDIA_TYPE", "DTYPES", "Arrays", "Context"]

ARRAYS_MEDIA_TYPE = "application/vnd.nanopnp.arrays"
"""The media type of a read that returns :class:`Arrays`."""

DTYPES: frozenset[str] = frozenset({"float64", "float32", "int64", "int32", "uint32", "uint8"})
"""The dtypes an array may have: each has a typed array in the page."""

_ALIGN = 8


@dataclass(frozen=True)
class Context:
    """What a read or a write of a plugin is called with.

    Parameters
    ----------
    project
        The project the workbench has open, or None.
    topics
        The topics a write named by :meth:`changed`, in order; the server sends them in one
        ``changed`` event once the write returns.
    """

    project: Project | None = None
    topics: list[str] = field(default_factory=list)

    def changed(self, topic: str) -> None:
        """Name a topic the write changed, which every page listening on it reads again."""
        if topic not in self.topics:
            self.topics.append(topic)


def _padding(length: int) -> bytes:
    return b"\0" * (-length % _ALIGN)


@dataclass(frozen=True)
class Arrays:
    """A read's value as named arrays and a head of JSON beside them.

    Parameters
    ----------
    head
        What the page reads besides the arrays, as JSON.
    arrays
        Each array by name; a dtype outside :data:`DTYPES` is refused when it is sent.
    """

    head: Mapping[str, object]
    arrays: Mapping[str, Any]

    def encode(self) -> bytes:
        """Return the answer's body.

        A little-endian uint32 length, the JSON head ``{"head", "arrays": [{name, dtype, shape,
        offset}]}``, zero padding to 8 bytes, then each array little-endian and C-ordered at
        ``offset`` bytes after the padding, each padded to 8 bytes.
        """
        import numpy as np

        described: list[dict[str, object]] = []
        blocks: list[bytes] = []
        offset = 0
        for name, given in self.arrays.items():
            array = np.asarray(given)
            if array.dtype.name not in DTYPES:
                raise InvalidValueError(
                    f"The array {name!r} has dtype {array.dtype.name}; the page reads "
                    f"{', '.join(sorted(DTYPES))}."
                )
            data = np.ascontiguousarray(array, dtype=array.dtype.newbyteorder("<")).tobytes()
            described.append(
                {
                    "name": name,
                    "dtype": array.dtype.name,
                    "shape": list(array.shape),
                    "offset": offset,
                }
            )
            blocks += [data, _padding(len(data))]
            offset += len(data) + len(blocks[-1])
        # As a JSON answer is: a non-finite number in the head is the read's failure, not bare NaN.
        head = json.dumps({"head": self.head, "arrays": described}, allow_nan=False).encode()
        lead = struct.pack("<I", len(head)) + head
        return b"".join([lead, _padding(len(lead)), *blocks])
