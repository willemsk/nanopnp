"""The Python console of the bottom panel: a process of its own per project, and its lines kept."""

from __future__ import annotations

import contextlib
import logging
import multiprocessing
import threading
from collections import deque
from pathlib import Path
from typing import TYPE_CHECKING, Literal

from nanopnp.api.processes import end_tree
from nanopnp.core.errors import InvalidValueError
from nanopnp.gui.workbench import console_worker

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from multiprocessing.connection import Connection
    from multiprocessing.context import SpawnProcess

    from pydantic import JsonValue

    from nanopnp.gui.workbench.console_worker import Prompt
    from nanopnp.gui.workbench.events import Events

__all__ = [
    "CHANNEL",
    "LINES_KEPT",
    "MESSAGE_MOST_BYTES",
    "PLUGIN",
    "SOURCE_MOST_BYTES",
    "STOP_S",
    "Console",
    "Consoles",
    "Line",
]

logger = logging.getLogger(__name__)

PLUGIN = "console"
"""The plugin the console's reads, writes and stream belong to."""

CHANNEL = f"{PLUGIN}:output"
"""The stream the console's lines are sent on, as ``{root, lines, state}``."""

SOURCE_MOST_BYTES = 65_536
"""The most a source sent to the console may be, encoded in UTF-8."""

LINES_KEPT = 5_000
"""How many lines a console keeps; the oldest go first."""

MESSAGE_MOST_BYTES = 65_536
"""The most text, encoded in UTF-8, one message on :data:`CHANNEL` holds."""

STOP_S = 5.0
"""How long a console's process ended is given before it is killed, in seconds."""

# The longest line kept, in characters: at most four bytes each, a line fits in one message.
_LINE_CHARACTERS = MESSAGE_MOST_BYTES // 4

# What a line adds to its message besides its text, its number and kind and the keys: counted,
# so that many short or empty lines still make a message the stream takes.
_LINE_FRAME_BYTES = 64

LineKind = Literal["in", "out", "note"]

Line = dict[str, "int | str"]
"""One line of the console: ``{n, kind, text}``, ``n`` counting from 1 over the console's life."""


class Console:
    """The console of the project at ``root``: its process, spawned at the first source sent.

    The process runs IPython's shell where IPython imports, else a plain prompt; ``prompt`` set to
    ``"python"`` never imports IPython. Each batch of lines is sent on :data:`CHANNEL` through
    ``events``, where it is not None.
    """

    def __init__(self, root: Path, events: Events | None, *, prompt: Prompt = "auto") -> None:
        self.root = root
        self.events = events
        self.prompt: Prompt = prompt
        self._lock = threading.Lock()
        self._lines: deque[Line] = deque(maxlen=LINES_KEPT)
        self._count = 0
        self._partial = ""
        self._process: SpawnProcess | None = None
        self._connection: Connection | None = None
        self._named: str | None = None
        self._running = False
        self._sent = 0

    # -- what the page reads ------------------------------------------------------------------

    def state(self) -> dict[str, JsonValue]:
        """Return whether a process is up, which prompt it runs, and whether a source runs."""
        with self._lock:
            return self._state()

    def _state(self) -> dict[str, JsonValue]:
        return {
            "started": self._process is not None,
            "prompt": self._named,
            "running": self._running,
        }

    def lines(self, after: int = 0) -> list[Line]:
        """Return the lines kept whose number is greater than ``after``, oldest first."""
        with self._lock:
            return [line for line in self._lines if int(line["n"]) > after]

    @property
    def pid(self) -> int | None:
        """The process's id, or None before the first source and after an end."""
        process = self._process
        return None if process is None else process.pid

    # -- what the page asks -------------------------------------------------------------------

    def run(self, source: str) -> int:
        """Send ``source`` to the process, spawned first where none runs; return its line's number.

        Raises
        ------
        InvalidValueError
            The source is longer than :data:`SOURCE_MOST_BYTES`, or another source runs.
        """
        size = len(source.encode("utf-8"))
        if size > SOURCE_MOST_BYTES:
            raise InvalidValueError(
                f"The code is {size:,} bytes long. The limit is {SOURCE_MOST_BYTES:,}. Save it as "
                "a file and run it with exec(open(path).read())."
            )
        with self._lock:
            if self._running:
                raise InvalidValueError(
                    "Code is still running. Wait until it ends, or interrupt it."
                )
            if self._connection is None:
                self._spawn()
            connection = self._connection
            assert connection is not None
            self._running = True
            self._sent += 1
            sent = self._add("in", source)
            # Sent before the source goes, so that no line or state of its run comes before it.
            self._send([sent], self._state())
        try:
            connection.send(("run", source))
        except (OSError, ValueError):
            self._ended("The console has stopped. Run the code again to restart it.")
        return int(sent["n"])

    def interrupt(self) -> None:
        """Raise :class:`KeyboardInterrupt` in the source that runs, at Python's next step."""
        with self._lock:
            connection = self._connection if self._running else None
            number = self._sent
        if connection is not None:
            with contextlib.suppress(OSError, ValueError):
                connection.send(("interrupt", number))

    def restart(self) -> None:
        """End the process, every name set in it with it; the next source starts another."""
        self.end()
        with self._lock:
            self._send(
                [self._add("note", "Console restarted. Earlier variables are cleared.")],
                self._state(),
            )

    def forget(self) -> None:
        """End the process and drop every line kept: another project was made in the folder."""
        self.end()
        with self._lock:
            if not self._lines:
                return
            self._lines.clear()
            # The count goes on, so that a page that shows the earlier lines takes the next ones.
            said = "A new project was created in this folder. Earlier variables are cleared."
            self._send([self._add("note", said)], self._state())

    def end(self) -> None:
        """End the process and every process it started, each within :data:`STOP_S`."""
        with self._lock:
            process, connection = self._process, self._connection
            self._process = self._connection = None
            self._named = None
            self._running = False
            self._sent = 0
            self._partial = ""
        # The process first: on Windows what it started is found only while it runs, and it exits
        # by itself once its connection closes.
        if process is not None:
            _end(process)
        if connection is not None:
            connection.close()

    # -- the process --------------------------------------------------------------------------

    def _spawn(self) -> None:
        # Spawned, as the solver's process is, and not daemonic: a source may start processes.
        context = multiprocessing.get_context("spawn")
        ours, theirs = context.Pipe(duplex=True)
        process = context.Process(
            target=console_worker.main,
            args=(str(self.root), theirs, self.prompt),
            name=f"nanopnp-console-{self.root.name}",
            daemon=False,
        )
        process.start()
        theirs.close()
        self._process, self._connection = process, ours
        threading.Thread(
            target=self._listen, args=(ours,), name="nanopnp-console-reader", daemon=True
        ).start()

    def _listen(self, connection: Connection) -> None:
        # Each message, and those that follow it at once, sent to the pages as one batch.
        while True:
            try:
                messages = [connection.recv()]
                while connection.poll(0):
                    messages.append(connection.recv())
            except (EOFError, OSError):
                self._gone(connection)
                return
            with self._lock:
                if connection is not self._connection:
                    return
                batch = [line for message in messages for line in self._taken(message)]
                try:
                    self._send(batch, self._state())
                except Exception:
                    # The lines stay kept, and a page reads them again: the reader goes on.
                    logger.exception("The console's lines were not sent.")

    def _taken(self, message: tuple[str, ...]) -> list[Line]:
        if message[0] == "ready":
            self._named = message[1]
            return []
        if message[0] == "out":
            return self._out(message[1])
        if message[0] == "done":
            self._running = False
            if self._partial:
                text, self._partial = self._partial, ""
                return [self._add("out", text)]
        return []

    def _out(self, text: str) -> list[Line]:
        # A line is kept once it ends; what follows its last end waits for the next text, or for
        # the source's end. A line too long for a message is cut into several.
        pieces = (self._partial + text.replace("\r\n", "\n")).split("\n")
        self._partial = pieces.pop()
        while len(self._partial) > _LINE_CHARACTERS:
            pieces.append(self._partial[:_LINE_CHARACTERS])
            self._partial = self._partial[_LINE_CHARACTERS:]
        added: list[Line] = []
        for piece in pieces:
            left = piece
            while len(left) > _LINE_CHARACTERS:
                added.append(self._add("out", left[:_LINE_CHARACTERS]))
                left = left[_LINE_CHARACTERS:]
            added.append(self._add("out", left))
        return added

    def _add(self, kind: LineKind, text: str) -> Line:
        self._count += 1
        line: Line = {"n": self._count, "kind": kind, "text": text}
        self._lines.append(line)
        return line

    def _gone(self, connection: Connection) -> None:
        with self._lock:
            if connection is not self._connection:
                return
        self._ended("The console has stopped. It restarts when you run code again.")

    def _ended(self, said: str) -> None:
        self.end()
        with self._lock:
            self._send([self._add("note", said)], self._state())

    def _send(self, batch: list[Line], state: dict[str, JsonValue]) -> None:
        # Called under the lock, so that the pages hear each state in the order it was taken.
        events = self.events
        if events is None:
            return
        root = str(self.root)
        for lines in _batches(batch):
            events.send(PLUGIN, CHANNEL, {"root": root, "lines": lines, "state": state})


def _batches(lines: list[Line]) -> list[list[JsonValue]]:
    # Lines in messages of at most MESSAGE_MOST_BYTES of text and framing; an empty batch still
    # sends the state.
    found: list[list[JsonValue]] = [[]]
    size = 0
    for line in lines:
        text = len(str(line["text"]).encode("utf-8")) + _LINE_FRAME_BYTES
        if found[-1] and size + text > MESSAGE_MOST_BYTES:
            found.append([])
            size = 0
        found[-1].append(dict(line))
        size += text
    return found


def _end(process: SpawnProcess) -> None:
    pid = process.pid
    end_tree(process, STOP_S)
    with contextlib.suppress(ValueError):
        process.close()
    logger.debug("A console's process ended: process %s", pid)


class Consoles:
    """The workbench's consoles, one per project folder, each ended with the workbench."""

    def __init__(self, *, prompt: Prompt = "auto") -> None:
        self.prompt: Prompt = prompt
        self._lock = threading.Lock()
        self._held: dict[Path, Console] = {}

    def of(self, root: Path, events: Events | None) -> Console:
        """Return the console of the project at ``root``, made at the first call."""
        with self._lock:
            found = self._held.get(root)
            if found is None:
                found = self._held[root] = Console(root, events, prompt=self.prompt)
            found.events = events
            return found

    def forget(self, root: Path) -> None:
        """End the console of the project at ``root``, where one is held, and drop its lines."""
        with self._lock:
            held = self._held.get(root)
        if held is not None:
            held.forget()

    def stop(self) -> None:
        """End every console's process, and what each started, each within :data:`STOP_S`."""
        with self._lock:
            held = list(self._held.values())
        for each in held:
            each.end()
