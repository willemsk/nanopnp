"""What a plugin's Python side receives and may return: its context, and arrays sent as bytes."""

from __future__ import annotations

import json
import math
import struct
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any, Literal

from nanopnp.core.errors import InvalidValueError, UnknownNameError
from nanopnp.gui.web import settings
from nanopnp.gui.web.numbers import Style, shown

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from pydantic import JsonValue

    from nanopnp.api.project import Project
    from nanopnp.gui.workbench.opened import Opened

__all__ = ["ARRAYS_MEDIA_TYPE", "DTYPES", "Arrays", "Context", "Host", "Look", "Text"]

ARRAYS_MEDIA_TYPE = "application/vnd.nanopnp.arrays"
"""The media type of a read that returns :class:`Arrays`."""

DTYPES: frozenset[str] = frozenset({"float64", "float32", "int64", "int32", "uint32", "uint8"})
"""The dtypes an array may have: each has a typed array in the page."""

_ALIGN = 8


@dataclass(frozen=True)
class Look:
    """How the user has numbers and charges shown: the settings a scene's texts and colours follow.

    Parameters
    ----------
    figures
        The significant figures a number is shown with.
    style
        ``prefixes`` writes a unit's prefix, ``powers`` a power of ten.
    positive
        The colour a positive charge takes, ``blue`` or ``red``; a negative one takes the other.
    """

    figures: int = 3
    style: Style = "prefixes"
    positive: Literal["blue", "red"] = "blue"

    def text(self, value: float | None, unit: str) -> str:
        """Return a number as the workbench shows it, ``unit`` a symbol after it; "" for none.

        A value that is not finite is shown as "" too: a scene that holds one is refused.
        """
        if value is None or not math.isfinite(value):
            return ""
        return shown(float(value), unit, figures=self.figures, style=self.style)


@dataclass(frozen=True)
class Host:
    """The workbench's means a plugin's read or write reaches through its context.

    Parameters
    ----------
    opened
        What the server holds open: the project, its queue and the settings.
    plugin
        The plugin whose read or write is called.
    """

    opened: Opened
    plugin: str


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
    look
        The user's figures, number style and charge colours, which a scene's texts follow.
    steps
        The names a write gave the undo step it makes, by :meth:`named`, in order; the history
        takes the last.
    host
        The workbench's means, which the server hands each call; None outside the workbench,
        where :meth:`setting` is refused.
    """

    project: Project | None = None
    topics: list[str] = field(default_factory=list)
    look: Look = field(default_factory=Look)
    steps: list[str] = field(default_factory=list)
    host: Host | None = field(default=None, repr=False, compare=False)

    def changed(self, topic: str) -> None:
        """Name a topic the write changed, which every page listening on it reads again."""
        if topic not in self.topics:
            self.topics.append(topic)

    def named(self, words: str) -> None:
        """Name the undo step the write makes, as the *Edit* menu and the undo's notice say it."""
        self.steps.append(words)

    def setting(self, name: str) -> JsonValue:
        """Return a setting's value: the project's, the user's or its default.

        ``name`` is one of the calling plugin's settings, or any setting by its identifier,
        such as ``<plugin>.<name>`` or ``theme``.

        Raises
        ------
        InvalidValueError
            If the context has no host, as outside the workbench.
        UnknownNameError
            If no setting has the name.
        """
        host = self._host("read a setting")
        own = f"{host.plugin}.{name}"
        identifier = own if own in settings.SETTINGS else name
        if identifier not in settings.SETTINGS:
            raise UnknownNameError(
                f"No setting is named {name}, of {host.plugin} or of the workbench."
            )
        return host.opened.settings.value(identifier)

    def _host(self, doing: str) -> Host:
        if self.host is None:
            raise InvalidValueError(
                f"This context is not the workbench's, so it cannot {doing}. Call it from a "
                "plugin's read or write in the workbench."
            )
        return self.host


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


@dataclass(frozen=True)
class Text:
    """A read's value as a text sent as it is, as a structure's file, with its media type."""

    text: str
    media_type: str = "text/plain"
