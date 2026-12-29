"""The console's process: Python typed in the workbench, run beside it with the project open.

The workbench spawns :func:`main` once per project folder. It never imports the workbench, and
it changes the project only as any other script does, through ``nanopnp``.
"""

from __future__ import annotations

import _thread
import ast
import builtins
import codecs
import contextlib
import ctypes
import importlib.util
import io
import os
import queue
import re
import secrets
import signal
import sys
import threading
import traceback
from collections.abc import Callable
from pathlib import Path
from types import FrameType
from typing import TYPE_CHECKING, Literal, cast

from nanopnp.api.project import Project, ProjectError
from nanopnp.gui.processes import end_own_tree, own_group
from nanopnp.io.project import PROJECT_FILENAME

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from multiprocessing.connection import Connection

__all__ = ["PROMPTS", "Prompt", "main", "shell"]

Prompt = Literal["auto", "python"]
"""Which prompt a console asks for: IPython's where it imports, or the plain one, never IPython."""

PROMPTS: tuple[str, ...] = ("auto", "python")
"""Every :data:`Prompt` a console may ask for."""

_READ_BYTES = 65_536

# A terminal's escape sequences: a control sequence, an operating-system command, or a single
# character after the escape. IPython's colours are off, but a library may still write them.
_ESCAPE = re.compile(r"\x1b(?:\[[0-?]*[ -/]*[@-~]|\][^\x07\x1b]*(?:\x07|\x1b\\)|[@-Z\\-_])")
_ESCAPE_OPEN = re.compile(r"\x1b(?:\[[0-?]*[ -/]*|\][^\x07\x1b]*\x1b?)?\Z")

_MARK_END = "\x00\n"

_FIRST = "import nanopnp\n"


class _Sender:
    # The connection's one writer: the pipe's reader and the main thread both send.
    def __init__(self, connection: Connection) -> None:
        self.connection = connection
        self.lock = threading.Lock()

    def __call__(self, *message: object) -> None:
        with self.lock:
            try:
                self.connection.send(message)
            except (OSError, ValueError):
                # The workbench has gone: nothing is left to run for.
                end_own_tree()


def shell(namespace: dict[str, object]) -> Callable[[str], None]:
    """Return IPython's shell over ``namespace``, as a call that runs one source.

    Its colours are off and its history is kept in memory, so its output is plain text and it
    writes no file.

    Raises
    ------
    ImportError
        IPython is not installed.
    """
    from IPython.core.interactiveshell import InteractiveShell
    from traitlets.config import Config

    config = Config()
    config.HistoryManager.hist_file = ":memory:"
    found = InteractiveShell.instance(config=config, colors="nocolor", user_ns=namespace)

    run_cell = cast("Callable[..., object]", found.run_cell)

    def run(source: str) -> None:
        run_cell(source, store_history=True)

    return run


def _plain(namespace: dict[str, object]) -> Callable[[str], None]:
    def run(source: str) -> None:
        try:
            tree = ast.parse(source, "<console>", "exec")
        except SyntaxError as error:
            sys.stderr.write("".join(traceback.format_exception_only(error)))
            return
        last = tree.body[-1] if tree.body else None
        if isinstance(last, ast.Expr):
            tree.body.pop()
        try:
            exec(compile(tree, "<console>", "exec"), namespace)
            if isinstance(last, ast.Expr):
                expression = ast.Expression(last.value)
                value = eval(compile(expression, "<console>", "eval"), namespace)
                if value is not None:
                    sys.stdout.write(f"{value!r}\n")
        except (Exception, KeyboardInterrupt, SystemExit) as error:
            # The traceback starts at the source: this frame is the console's, not the user's.
            frames = None if error.__traceback__ is None else error.__traceback__.tb_next
            traceback.print_exception(type(error), error, frames)

    return run


def _streams() -> int:
    # Descriptors 1 and 2 into one pipe, so that what a library writes past sys.stdout arrives
    # too, and the streams in order. Answers the pipe's end to read.
    read, write = os.pipe()
    os.dup2(write, 1)
    os.dup2(write, 2)
    os.close(write)
    for number, name in ((1, "stdout"), (2, "stderr")):
        stream = io.TextIOWrapper(
            open(number, "wb", closefd=False),  # noqa: SIM115 - the stream lives with the process
            encoding="utf-8",
            errors="backslashreplace",
            line_buffering=True,
        )
        setattr(sys, name, stream)
        setattr(sys, f"__{name}__", stream)
    # A source that asks for input reads the end of a file at once, rather than waiting forever.
    sys.stdin = Path(os.devnull).open(encoding="utf-8")  # noqa: SIM115 - the stream lives with the process
    return read


def _relayed(read: int, mark: str, send: _Sender) -> None:
    # Sends what the pipe holds as text, free of escape sequences; at each of the main thread's
    # marks, the text before it and then the mark's message, so that the message follows it.
    decoder = codecs.getincrementaldecoder("utf-8")(errors="replace")
    held = ""
    while True:
        try:
            chunk = os.read(read, _READ_BYTES)
        except OSError:
            return
        if not chunk:
            return
        held += decoder.decode(chunk)
        while (at := held.find(mark)) >= 0 and (end := held.find(_MARK_END, at)) >= 0:
            if at:
                send("out", _ESCAPE.sub("", held[:at]))
            send(*held[at + len(mark) : end].split(":"))
            held = held[end + len(_MARK_END) :]
        keep = _held_back(held, mark)
        if len(held) > keep:
            send("out", _ESCAPE.sub("", held[: len(held) - keep]))
            held = held[len(held) - keep :]


def _held_back(text: str, mark: str) -> int:
    # How much of the end may begin a mark or an escape sequence: it waits for the next read.
    at = text.find(mark)
    if at >= 0:
        return len(text) - at
    keep = next(
        (
            size
            for size in range(min(len(text), len(mark) - 1), 0, -1)
            if mark.startswith(text[-size:])
        ),
        0,
    )
    escape = _ESCAPE_OPEN.search(text)
    return max(keep, 0 if escape is None else len(text) - escape.start())


class _Turns:
    # Which source runs, by its number counted from 1 as the workbench sent it, and which were
    # interrupted before they began. An interrupt names its source, so that one sent as a source
    # ends never reaches the next.
    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.running = 0
        self.begun = 0
        self.cancelled: set[int] = set()

    def interrupt(self, number: int) -> None:
        with self.lock:
            if number == self.running:
                _thread.interrupt_main()
            elif number > self.begun:
                self.cancelled.add(number)

    def begin(self, number: int) -> bool:
        with self.lock:
            self.begun = number
            if number in self.cancelled:
                self.cancelled.discard(number)
                return False
            self.running = number
            return True

    def end(self) -> None:
        with self.lock:
            self.running = 0

    def raised(self, signum: int, frame: FrameType | None) -> None:
        # The interrupt's handler, in the main thread: one KeyboardInterrupt in the source that
        # runs, and none once it has ended, so that one arriving as a source ends never escapes
        # the loop of sources. No lock: the main thread may hold it as the handler runs.
        if self.running:
            self.running = 0
            raise KeyboardInterrupt


def _listened(connection: Connection, sources: queue.Queue[tuple[int, str]], turns: _Turns) -> None:
    sent = 0
    while True:
        try:
            message = connection.recv()
        except (EOFError, OSError):
            # The workbench closed the connection, or ended: so does the console, with what its
            # sources started.
            end_own_tree()
        if message[0] == "run":
            sent += 1
            sources.put((sent, message[1]))
        elif message[0] == "interrupt":
            turns.interrupt(message[1])


def _marked(mark: str, message: str, turns: _Turns) -> None:
    # Everything written so far, then the mark of ``message``, so that the message follows it
    # all. An interrupt that arrives as a source ends is taken here, and the mark still written.
    written = False
    while not written:
        try:
            turns.end()
            for stream in (sys.stdout, sys.stderr):
                stream.flush()
            _flush_c()
            os.write(1, f"{mark}{message}{_MARK_END}".encode())
            written = True
        except KeyboardInterrupt:
            continue


def _flush_c() -> None:
    # What a compiled library printed through C's stdio, buffered whole into a pipe: before the
    # mark, so that it is said in its source.
    with contextlib.suppress(OSError, AttributeError):
        library = ctypes.CDLL("ucrtbase") if sys.platform == "win32" else ctypes.CDLL(None)
        library.fflush(None)


class _Reloaded:
    # The console's ``project`` reads the project file again before a source where it changed,
    # so that a write of the console never puts back an index another program changed since.
    def __init__(self, root: str) -> None:
        self.path = Path(root) / PROJECT_FILENAME
        self.stamp = self._stamp()

    def _stamp(self) -> tuple[int, int] | None:
        try:
            stat = self.path.stat()
        except OSError:
            return None
        return stat.st_mtime_ns, stat.st_size

    def __call__(self, namespace: dict[str, object]) -> None:
        stamp = self._stamp()
        if stamp == self.stamp:
            return
        self.stamp = stamp
        project = namespace.get("project")
        if isinstance(project, Project):
            try:
                project.reload()
            except ProjectError as error:
                sys.stderr.write(f"The project file changed and does not read: {error}\n")


def _namespace(root: str) -> dict[str, object]:
    # The user's names, set as a first source typed would set them: the package is the user's
    # import, not one of this module's, which sits below it.
    namespace: dict[str, object] = {"__name__": "__console__", "__builtins__": builtins}
    exec(_FIRST, namespace)
    try:
        namespace["project"] = Project.open(root)
    except Exception as error:
        sys.stderr.write(f"The project did not open, so `project` is not set: {error}\n")
    return namespace


def main(root: str, connection: Connection, prompt: Prompt) -> None:
    """Run each source the connection sends in the project at ``root``, until it closes.

    Sends ``("ready", <prompt>)`` once, then ``("out", <text>)`` for what the sources write and
    ``("done",)`` after each source, once all it wrote is sent. Takes ``("run", <source>)`` and
    ``("interrupt", <k>)``, which raises :class:`KeyboardInterrupt` in the ``k``-th source sent,
    counted from 1, where it runs or is still to run.
    """
    os.chdir(root)
    # A group of its own, so that the workbench ends it whole, with what its sources start.
    own_group()
    # Figures are drawn to no window: the console shows text alone.
    os.environ["MPLBACKEND"] = "Agg"
    send = _Sender(connection)
    read = _streams()
    # A mark no source writes by chance: the main thread's messages, in order with the output.
    mark = f"\x00nanopnp-console-{secrets.token_hex(8)}:"
    threading.Thread(target=_relayed, args=(read, mark, send), daemon=True).start()
    sources: queue.Queue[tuple[int, str]] = queue.Queue()
    turns = _Turns()
    threading.Thread(target=_listened, args=(connection, sources, turns), daemon=True).start()

    reloaded = _Reloaded(root)
    namespace = _namespace(root)
    run, name = _plain(namespace), "python"
    if prompt != "python" and importlib.util.find_spec("IPython") is not None:
        run, name = shell(namespace), "ipython"
    signal.signal(signal.SIGINT, turns.raised)
    _marked(mark, f"ready:{name}", turns)
    while True:
        try:
            number, source = sources.get()
        except KeyboardInterrupt:
            continue
        try:
            reloaded(namespace)
            if turns.begin(number):
                run(source)
                turns.end()
            else:
                # Interrupted before it began: said as an interrupt that ended it at once.
                sys.stderr.write("KeyboardInterrupt\n")
        except KeyboardInterrupt as error:
            sys.stderr.write("".join(traceback.format_exception_only(error)))
        finally:
            _marked(mark, "done", turns)
