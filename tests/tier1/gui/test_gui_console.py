"""The console's process: its prompts, its limits, its end, and its changes followed (VER-115)."""

from __future__ import annotations

import contextlib
import http.client
import json
import shutil
import subprocess
import sys
import threading
import time
from collections.abc import Iterator
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

import pytest

from nanopnp.core.errors import InvalidValueError
from nanopnp.gui.workbench.console import (
    LINES_KEPT,
    MESSAGE_MOST_BYTES,
    SOURCE_MOST_BYTES,
    STOP_S,
    Console,
    Line,
)
from nanopnp.gui.workbench.events import Events
from nanopnp.gui.workbench.follow import TOPICS_OF
from tests import REPOSITORY
from tests.gui.gui_server import _start, _stop, require_front_end, until
from tests.tier1.gui.test_gui_history import BIAS, NAME, Bench, booted

__all__ = ["booted"]

psutil = pytest.importorskip("psutil")

_RAN_S = 60.0

_STUDY = f"study/{NAME}"

# A source that starts a process of its own and prints both ids.
_STARTS = (
    "import os, stat, subprocess, sys\n"
    "waits = 'import threading; threading.Event().wait()'\n"
    "child = subprocess.Popen([sys.executable, '-c', waits])\n"
    "print('ids', os.getpid(), child.pid)\n"
)
# The same, which then prints whether its input is a pipe, as the server's is, and sets a study's
# value.
_STARTS_AND_SETS = (
    f"{_STARTS}"
    "try:\n"
    "    print('piped', stat.S_ISFIFO(os.fstat(0).st_mode))\n"
    "except OSError:\n"
    "    print('piped', False)\n"
    f"project.studies.set_value({NAME!r}, {BIAS!r}, -0.075)\n"
)


# A workbench whose console runs the source named last in the folder named first; the line of its
# two ids goes to the file named second.
_HOLDER = """
import sys
import threading
from pathlib import Path

from nanopnp.gui.workbench.console import Console

console = Console(Path(sys.argv[1]), None, prompt="python")
console.run(sys.argv[3])
while not (said := [line["text"] for line in console.lines() if line["text"][:4] == "ids "]):
    threading.Event().wait(0.05)
Path(sys.argv[2]).write_text(said[0] + chr(10), encoding="utf-8")
threading.Event().wait()
"""


# A line printed through C's stdio, as a compiled library prints.
_PUTS = (
    "import ctypes, sys\n"
    "c = ctypes.CDLL('ucrtbase') if sys.platform == 'win32' else ctypes.CDLL(None)\n"
    "_ = c.puts(b'from C')"
)


class _Heard(Events):
    # The server's events, keeping each stream message the console sends.
    def __init__(self) -> None:
        super().__init__()
        self.lock = threading.Lock()
        self.heard: list[dict[str, Any]] = []

    def send(self, plugin: str, channel: str, data: Any) -> None:  # noqa: ANN401
        super().send(plugin, channel, data)
        with self.lock:
            self.heard.append(data)

    def messages(self) -> list[dict[str, Any]]:
        with self.lock:
            return list(self.heard)


@pytest.fixture(autouse=True)
def _ipython_apart(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    # IPython's folder in the test's own, so that no console writes the user's.
    monkeypatch.setenv("IPYTHONDIR", str(tmp_path / "ipython"))
    # C's stdio buffered as in a workbench started by hand, not unbuffered as a runner may ask.
    monkeypatch.delenv("PYTHONUNBUFFERED", raising=False)


@pytest.fixture
def bench(booted: Path, tmp_path: Path) -> Bench:
    shutil.copytree(booted.parent, tmp_path / "copy")
    bench = Bench(tmp_path / "copy" / booted.name)
    assert bench.opened.follow.catch_up(bench.opened) == ()
    return bench


@pytest.fixture
def heard() -> _Heard:
    return _Heard()


def _console(bench: Bench, heard: _Heard, **given: Any) -> Iterator[Console]:  # noqa: ANN401
    console = Console(bench.root, heard, **given)
    try:
        yield console
    finally:
        console.end()


@pytest.fixture
def plain(bench: Bench, heard: _Heard) -> Iterator[Console]:
    yield from _console(bench, heard, prompt="python")


@pytest.fixture
def ipython(bench: Bench, heard: _Heard) -> Iterator[Console]:
    pytest.importorskip("IPython")
    yield from _console(bench, heard)


def _ran(console: Console, source: str) -> list[str]:
    # The source's output, once the console says it is done.
    number = console.run(source)
    until(lambda: not console.state()["running"], f"the console ran {source!r}", _RAN_S)
    return [str(line["text"]) for line in console.lines(number) if line["kind"] == "out"]


def _changed(bench: Bench, item: str) -> dict[str, str]:
    found = bench.frame.changes(bench.context())
    assert isinstance(found, list)
    rows = next((each["changes"] for each in found if each["item"] == item), [])
    return {row["path"]: row["value"] for row in rows}


def test_ver115_f_the_plain_prompt_sends_output_in_order_before_done_and_its_change_is_followed(
    bench: Bench, heard: _Heard, plain: Console
) -> None:
    source = (
        "print('first')\nimport sys\nprint('second', file=sys.stderr)\nraise ValueError('third')"
    )
    out = _ran(plain, source)
    assert out[:3] == ["first", "second", "Traceback (most recent call last):"]
    assert out[-1] == "ValueError: third"
    # Every line arrived in a message no later than the one that says the source is done.
    texts: list[str] = []
    for message in heard.messages():
        texts += [str(line["text"]) for line in message["lines"]]
        if not message["state"]["running"]:
            break
    assert texts[-len(out) :] == out

    # The last expression's value; the next source runs; IPython was never imported.
    assert _ran(plain, "1 + 1") == ["2"]
    assert _ran(plain, "import sys\n'IPython' in sys.modules") == ["False"]
    assert plain.state()["prompt"] == "python"

    before = _changed(bench, _STUDY).get(BIAS)
    _ran(plain, f"project.studies.set_value({NAME!r}, {BIAS!r}, -0.075)")
    assert set(TOPICS_OF["study"]) <= set(bench.opened.follow.catch_up(bench.opened))
    after = _changed(bench, _STUDY)[BIAS]
    assert after != before and "75" in after


def test_ver115_g_ipythons_prompt_sends_plain_text_and_names_itself(ipython: Console) -> None:
    assert _ran(ipython, "1 + 1") == ["Out[1]: 2"]
    assert any("per loop" in line for line in _ran(ipython, "%timeit -n1 -r1 1"))
    raised = _ran(ipython, "print('\\x1b[31mred\\x1b[0m')\nraise ValueError('blue')")
    assert raised[0] == "red" and raised[-1] == "ValueError: blue"
    assert not any("\x1b" in str(line["text"]) for line in ipython.lines())
    assert ipython.state()["prompt"] == "ipython"


def test_ver115_h_an_interrupt_ends_a_loop_a_restart_forgets_and_descriptor_1_arrives(
    ipython: Console,
) -> None:
    ipython.run("x = 1\nprint('looping')\nwhile True:\n    pass")
    until(lambda: any(line["text"] == "looping" for line in ipython.lines()), "the loop", _RAN_S)
    ipython.interrupt()
    until(lambda: not ipython.state()["running"], "the loop interrupted", _RAN_S)
    assert any("KeyboardInterrupt" in str(line["text"]) for line in ipython.lines())
    assert _ran(ipython, "x") == ["Out[2]: 1"]

    ipython.restart()
    assert ipython.state() == {"started": False, "prompt": None, "running": False}
    assert _ran(ipython, "'x' in dir()") == ["Out[1]: False"]
    assert _ran(ipython, "import os\n_ = os.write(1, b'raw\\n')") == ["raw"]
    # C's stdio buffers a pipe whole: what a compiled library printed is still said in its source.
    assert _ran(ipython, _PUTS) == ["from C"]


def test_ver115_h_an_interrupt_sent_before_the_loop_begins_still_ends_it(plain: Console) -> None:
    # Sent at once, the interrupt may reach the process before the source begins.
    plain.run("while True:\n    pass")
    plain.interrupt()
    until(lambda: not plain.state()["running"], "the loop interrupted", _RAN_S)
    assert _ran(plain, "1") == ["1"]


def test_ver115_i_the_consoles_limits_refuse_trim_and_cut(heard: _Heard, plain: Console) -> None:
    with pytest.raises(InvalidValueError, match="The limit is"):
        plain.run("#" * (SOURCE_MOST_BYTES + 1))
    plain.run("while True:\n    pass")
    with pytest.raises(InvalidValueError, match="still running"):
        plain.run("1")
    plain.interrupt()
    until(lambda: not plain.state()["running"], "the loop interrupted", _RAN_S)

    # One line of 140,000 bytes, cut into lines a message holds.
    assert "".join(_ran(plain, "print('é' * 70_000)")) == "é" * 70_000
    _ran(plain, f"for i in range({LINES_KEPT + 100}):\n    print(i)")
    kept: list[Line] = plain.lines()
    assert len(kept) == LINES_KEPT and kept[-1]["text"] == str(LINES_KEPT + 99)
    # Many empty lines, whose framing alone would pass the stream's bound in one message.
    _ran(plain, "import sys\n_ = sys.stdout.write('\\n' * 70_000)")
    assert _ran(plain, "1") == ["1"]
    for message in heard.messages():
        text = sum(len(str(line["text"]).encode("utf-8")) for line in message["lines"])
        assert text <= MESSAGE_MOST_BYTES


# -- served ----------------------------------------------------------------------------------


def _alive(pid: int) -> bool:
    try:
        return psutil.Process(pid).status() != psutil.STATUS_ZOMBIE
    except psutil.NoSuchProcess:
        return False


def _events(stream: http.client.HTTPResponse) -> Iterator[tuple[str, dict[str, Any]]]:
    # The stream's keep-alive comments come within any read's timeout: the wait has its own.
    deadline = time.monotonic() + _RAN_S
    kind = ""
    while time.monotonic() < deadline:
        line = stream.readline().decode("utf-8").strip()
        if line.startswith("event:"):
            kind = line.removeprefix("event:").strip()
        elif line.startswith("data:"):
            yield kind, json.loads(line.removeprefix("data:"))
    pytest.fail(f"the events awaited did not come within {_RAN_S} s")


def test_ver115_j_a_served_consoles_source_streams_is_followed_once_and_ends_with_the_server(
    tmp_path: Path,
) -> None:
    require_front_end()
    ids: list[int] = []
    process, found = _start("--state", NAME, config=tmp_path / "config")
    try:
        address = urlsplit(found.group(1))
        assert address.port is not None
        port = address.port

        def ask(method: str, path: str, values: dict[str, object] | None = None) -> Any:  # noqa: ANN401
            connection = http.client.HTTPConnection("127.0.0.1", port, timeout=60)
            headers = {"Cookie": cookie, "Content-Type": "application/json"}
            body = None if values is None else json.dumps(values)
            connection.request(method, path, body=body, headers=headers)
            answer = connection.getresponse()
            read = json.loads(answer.read())
            connection.close()
            assert answer.status == 200, read
            return read["value"]

        host = http.client.HTTPConnection("127.0.0.1", port, timeout=60)
        host.request("GET", f"/?{address.query}")
        cookie = (host.getresponse().getheader("Set-Cookie") or "").split(";")[0]
        host.close()
        root = ask("GET", "/api/read/frame/project")["root"]

        listening = http.client.HTTPConnection("127.0.0.1", port, timeout=60)
        listening.request("GET", "/api/events", headers={"Cookie": cookie})
        stream = listening.getresponse()
        assert stream.readline().startswith(b":")
        ask("POST", "/api/write/console/run", {"root": root, "source": _STARTS_AND_SETS})

        lines: list[dict[str, Any]] = []
        study: list[int] = []
        done = False
        for kind, data in _events(stream):
            if kind == "stream" and data["channel"] == "console:output":
                lines += data["data"]["lines"]
                done = done or (bool(lines) and not data["data"]["state"]["running"])
            elif kind == "changed" and "study:study" in data["topics"]:
                assert set(TOPICS_OF["study"]) <= set(data["topics"])
                study.append(len(lines))
            if done and study:
                break
        listening.close()
        # The source's lines came first, then one event of the study's topics.
        assert lines[0]["kind"] == "in" and study == [study[0]] and study[0] >= 1
        said = next(str(line["text"]) for line in lines if str(line["text"]).startswith("ids "))
        ids += [int(each) for each in said.split()[1:]]
        # A child that holds the server's own input could take its end, and on Windows most likely
        # never starts.
        assert "piped False" in [line["text"] for line in lines]

        changes = ask("GET", "/api/read/frame/changes")
        rows = next(each["changes"] for each in changes if each["item"] == _STUDY)
        assert any(row["path"] == BIAS and "75" in row["value"] for row in rows)
        assert ask("GET", "/api/read/frame/history") == {"undo": None, "redo": None}
        assert len(ids) == 2 and all(_alive(pid) for pid in ids)
    finally:
        _stop(process)
    # The console's process and the one its source started.
    until(lambda: not any(_alive(pid) for pid in ids), "the console's processes ended", STOP_S)


def test_ver115_j_a_console_whose_workbench_dies_ends_with_what_its_source_started(
    tmp_path: Path,
) -> None:
    # The console's connection closes as its workbench dies. A console that only exits then leaves
    # what its source started running for good.
    said = tmp_path / "ids"
    holder = subprocess.Popen(
        [sys.executable, "-c", _HOLDER, str(tmp_path), str(said), _STARTS], cwd=REPOSITORY
    )
    ids: list[int] = []
    try:
        until(
            lambda: said.is_file() and said.read_text(encoding="utf-8").endswith("\n"),
            "the console's start",
            _RAN_S,
        )
        ids += [int(each) for each in said.read_text(encoding="utf-8").split()[1:]]
        assert len(ids) == 2 and all(_alive(pid) for pid in ids)
        # Killed outright, as a closed terminal or a supervisor ends a workbench: no clean-up runs.
        holder.kill()
        holder.wait(_RAN_S)
        until(lambda: not any(_alive(pid) for pid in ids), "the console's processes ended", _RAN_S)
    finally:
        holder.kill()
        holder.wait(_RAN_S)
        for pid in ids:
            with contextlib.suppress(psutil.NoSuchProcess):
                psutil.Process(pid).kill()
