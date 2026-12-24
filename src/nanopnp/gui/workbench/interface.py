"""What a plugin's Python side receives and may return: its context, and arrays sent as bytes."""

from __future__ import annotations

import hashlib
import json
import math
import shutil
import struct
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, Any, BinaryIO, Literal

from nanopnp.core.errors import InvalidValueError, UnknownNameError
from nanopnp.core.quantities import shown as display_unit
from nanopnp.gui.web import settings
from nanopnp.gui.web.numbers import Style, Units, shown, si_unit, typeset
from nanopnp.gui.workbench.jobs import Job, queue_job

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from pydantic import JsonValue

    from nanopnp.api.project import Project
    from nanopnp.core.quantities import Unit
    from nanopnp.gui.workbench.events import Events
    from nanopnp.gui.workbench.opened import Opened

__all__ = [
    "ARRAYS_MEDIA_TYPE",
    "DTYPES",
    "Arrays",
    "Context",
    "Host",
    "Job",
    "Look",
    "Text",
    "Upload",
]

ARRAYS_MEDIA_TYPE = "application/vnd.nanopnp.arrays"
"""The media type of a read that returns :class:`Arrays`."""

DTYPES: frozenset[str] = frozenset({"float64", "float32", "int64", "int32", "uint32", "uint8"})
"""The dtypes an array may have: each has a typed array in the page."""

_ALIGN = 8


class Upload:
    """A file sent from the user's computer as a part of a write, which the write is handed.

    Its bytes are on the workbench's disk once the write is called; the file is closed, and its
    copy freed, once the write returns, so a write keeps what it needs by :meth:`save`.

    Parameters
    ----------
    name
        The file's name on the user's computer, with no folder.
    size
        Its size in bytes.
    """

    def __init__(self, name: str, size: int, file: BinaryIO) -> None:
        self.name = Path(name).name
        self.size = size
        self._file = file

    @property
    def closed(self) -> bool:
        """Whether the file is closed, as it is once the write returns."""
        return self._file.closed

    def open(self) -> BinaryIO:
        """Return the file to read, from its start.

        Raises
        ------
        InvalidValueError
            If the write has returned, which closed it.
        """
        if self._file.closed:
            raise InvalidValueError(
                f"The file {self.name} sent with a write is closed once the write returns. "
                "Save it during the write."
            )
        self._file.seek(0)
        return self._file

    def save(self, path: Path) -> Path:
        """Write the file's bytes to ``path``, replacing a file there; return ``path``."""
        source = self.open()
        with path.open("wb") as target:
            shutil.copyfileobj(source, target, 1024 * 1024)
        return path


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
    units
        ``natural`` shows a concentration in M and a charge in e, ``si`` in mol m⁻³ and C.
    """

    figures: int = 3
    style: Style = "prefixes"
    positive: Literal["blue", "red"] = "blue"
    units: Units = "natural"

    def unit(self, symbol: str) -> tuple[str, float]:
        """Return the one unit a column, an axis, a bar or a box shows, and its values' factor.

        ``symbol`` is the natural unit, ``M``. A charge has the prefix a, since one unit serves
        every value there; :meth:`text` gives a single number the prefix of its own size.
        """
        found = si_unit(symbol) if self.units == "si" else None
        if found is None:
            return symbol, 1.0
        unit, factor = found
        return ("aC", factor * 1e18) if unit == "C" else (unit, factor)

    def display(self, unit: Unit | None) -> tuple[str, float]:
        """Return the unit a recorded value is shown in, "" for none, and the factor into it."""
        if unit is None:
            return "", 1.0
        symbol, factor = display_unit(unit)
        shown_in, more = self.unit("" if symbol == "1" else symbol)
        return shown_in, factor * more

    def converted(self, value: float, symbol: str) -> float:
        """Return a value of the natural unit ``symbol`` in the unit shown, to 15 figures.

        The fifteen figures drop the last binary digit of the product: 0.07 M is 70 mol m⁻³.
        """
        factor = self.unit(symbol)[1]
        return value if factor == 1.0 else float(f"{value * factor:.15g}")

    def bounds(self, low: float, high: float, symbol: str) -> str:
        """Return two bounds in the unit shown, which is written once: ``0 to 5 M``."""
        ends = (typeset(f"{self.converted(end, symbol):g}") for end in (low, high))
        return f"{' to '.join(ends)} {self.unit(symbol)[0]}".rstrip()

    def text(self, value: float | None, unit: str) -> str:
        """Return a number as the workbench shows it, ``unit`` a symbol after it; "" for none.

        A value that is not finite is shown as "" too: a scene that holds one is refused.
        """
        if value is None or not math.isfinite(value):
            return ""
        return self.words(float(value), unit)

    def words(self, value: object, unit: str | None) -> str:
        """Return any value as the workbench shows it: a number as :meth:`text`, None as unset."""
        return shown(value, unit, figures=self.figures, style=self.style, units=self.units)


@dataclass(frozen=True)
class Host:
    """The workbench's means a plugin's read or write reaches through its context.

    Parameters
    ----------
    opened
        What the server holds open: the project, its queue and the settings.
    plugin
        The plugin whose read or write is called.
    events
        The server's events, on which a stream message and a job's topics go; None where no
        page listens.
    """

    opened: Opened
    plugin: str
    events: Events | None = None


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
        where :meth:`setting`, :meth:`queue` and :meth:`send` are refused.
    tab
        The browser tab that sent the call, an id its page keeps for the tab's life, or the
        empty text where none was sent. A plugin holds what a tab shows by it.
    """

    project: Project | None = None
    topics: list[str] = field(default_factory=list)
    look: Look = field(default_factory=Look)
    steps: list[str] = field(default_factory=list)
    host: Host | None = field(default=None, repr=False, compare=False)
    tab: str = ""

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

    def queue(
        self, label: str, work: Callable[[Job], object], *, item: str = "", tool: str = ""
    ) -> int:
        """Queue ``work`` as a job in the open project's queue; return its entry's number.

        The job waits for a slot under the setting *Solves at once*, then runs ``work(job)`` in
        a thread of its own: :class:`Job` says lines, steps and topics, sends the plugin's
        stream and tells whether the user cancelled it. It is done once ``work`` returns,
        blocked where it raises a refusal, failed where it raises anything else, and dropped
        once cancelled. ``item`` and ``tool`` name what the entry's line opens.

        Raises
        ------
        InvalidValueError
            If the context has no host, or no project is open.
        """
        host = self._host("queue a job")
        project = host.opened.project
        if project is None:
            raise InvalidValueError(
                f"No project is open, so {label} cannot be queued. Open or create a project first."
            )
        queue = host.opened.queues_for(project.root)
        events = host.events

        def changed(topic: str) -> None:
            if events is not None:
                events.publish((topic,))

        entry = queue_job(
            queue,
            label,
            work,
            send=lambda channel, data: self._send(host, channel, data),
            changed=changed,
            item=item,
            tool=tool,
        )
        queue.pump()
        return entry.number

    def send(self, channel: str, data: JsonValue) -> None:
        """Send ``data`` on the plugin's ``channel``, ``<plugin>:<name>``, to every open page.

        A page hears it through ``server.stream(channel, listener)``. The data is JSON of at
        most 1 MB; a page too slow to read its events misses stream messages, never a change.

        Raises
        ------
        InvalidValueError
            If the context has no host, the channel is not the plugin's, or the data is not
            JSON or is over 1 MB.
        """
        self._send(self._host("send a stream message"), channel, data)

    @staticmethod
    def _send(host: Host, channel: str, data: JsonValue) -> None:
        if host.events is None:
            raise InvalidValueError(
                "No page listens to this workbench's events, so nothing can be sent on "
                f"{channel}. Send it from a read or a write of the running workbench."
            )
        host.events.send(host.plugin, channel, data)

    def _host(self, doing: str) -> Host:
        if self.host is None:
            raise InvalidValueError(
                f"This context is not the workbench's, so it cannot {doing}. Call it from a "
                "plugin's read or write in the workbench."
            )
        return self.host


def _padding(length: int) -> bytes:
    return b"\0" * (-length % _ALIGN)


def _key(dtype: str, shape: list[int], data: bytes) -> str:
    digest = hashlib.blake2b(f"{dtype} {shape} ".encode(), digest_size=8)
    digest.update(data)
    return digest.hexdigest()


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

    def encode(self, held: frozenset[str] = frozenset()) -> bytes:
        """Return the answer's body.

        A little-endian uint32 length, the JSON head ``{"head", "arrays": [{name, dtype, shape,
        key, offset}]}``, zero padding to 8 bytes, then each array little-endian and C-ordered at
        ``offset`` bytes after the padding, each padded to 8 bytes. ``key`` is a digest of the
        array's dtype, shape and bytes.

        Parameters
        ----------
        held
            The keys of the arrays the caller holds: such an array has a null ``offset`` and no
            bytes.
        """
        import numpy as np

        described: list[dict[str, object]] = []
        blocks: list[bytes] = []
        offset = 0
        for name, given in self.arrays.items():
            array = np.asarray(given)
            if array.dtype.name not in DTYPES:
                raise InvalidValueError(
                    f"The array {name} has dtype {array.dtype.name}. The page reads "
                    f"{', '.join(sorted(DTYPES))}."
                )
            data = np.ascontiguousarray(array, dtype=array.dtype.newbyteorder("<")).tobytes()
            shape = list(array.shape)
            key = _key(array.dtype.name, shape, data)
            left_out = key in held
            described.append(
                {
                    "name": name,
                    "dtype": array.dtype.name,
                    "shape": shape,
                    "key": key,
                    "offset": None if left_out else offset,
                }
            )
            if left_out:
                continue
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
