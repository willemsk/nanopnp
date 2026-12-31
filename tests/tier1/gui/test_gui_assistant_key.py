"""The key of the assistant's service is written nowhere, and no child of the server has it."""

from __future__ import annotations

import json
import os
import re
import signal
import subprocess
import sys
import threading
from collections.abc import Iterator, Sequence
from contextlib import suppress
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest
from pydantic import SecretStr

from nanopnp import Project
from nanopnp.agent.chat.conversation import CONVERSATIONS_FOLDER
from nanopnp.agent.chat.key import KEY_VARIABLE, STRUCK
from nanopnp.cli import main as command
from nanopnp.gui.workbench import background, server
from nanopnp.gui.workbench.notebooks import READY_S, marimo_installed
from nanopnp_dev.stand_in import Play, StandIn
from tests.gui.gui_server import (
    CLI,
    MODULE,
    READY_WAIT_S,
    SETTLED_WAIT_S,
    STOP_WITHIN_S,
    Served,
    _ended,
    dev_site,
    ended,
    fetched,
    get,
    log_end,
    post,
    require_front_end,
    served_at,
    until,
)
from tests.tier1.api.test_project_preflight import BIAS, TUBE, charged

KEY = "sk-planted/key+0123456789"
VERBOSE = [*CLI[:2], "-vv", "gui"]
LINUX = sys.platform == "linux"
CONSOLE = "import os; print('its environment:', sorted(os.environ.items()))"
READS = (
    *("project", "queue", "log", "problems", "changes", "settings", "store", "history"),
    *("requests", "tree"),
)

pytestmark = pytest.mark.ci


class Watch:
    """Every process below one, each with the command and the environment that it was given."""

    def __init__(self, root: int) -> None:
        self._root = root
        self._seen: dict[int, tuple[str, bytes]] = {}
        self._over = threading.Event()
        self._thread = threading.Thread(target=self._look, daemon=True)
        self._thread.start()

    def close(self) -> None:
        self._over.set()
        self._thread.join()

    def held(self, words: str = "") -> dict[int, bytes]:
        """Return the environments of the processes whose command holds ``words``."""
        return {pid: held for pid, (line, held) in dict(self._seen).items() if words in line}

    def _look(self) -> None:
        # A solve lives for a second or more. Not a wait: it looks until the test ends it.
        while not self._over.wait(0.01):
            parents = {}
            for each in Path("/proc").iterdir():
                if each.name.isdigit():
                    with suppress(OSError, IndexError):
                        parents[int(each.name)] = int(
                            (each / "stat").read_text().rpartition(")")[2].split()[1]
                        )
            below, more = {self._root}, True
            while more:
                more = {pid for pid, parent in parents.items() if parent in below} - below
                below |= more
            for pid in below - {self._root}:
                with suppress(OSError):
                    line = self._line(pid)
                    # Between its fork and its exec a child is still its parent's own picture.
                    if line and line != self._line(parents[pid]):
                        environment = Path(f"/proc/{pid}/environ").read_bytes()
                        if line == self._line(pid) and environment:
                            self._seen[pid] = line, environment

    @staticmethod
    def _line(pid: int) -> str:
        return Path(f"/proc/{pid}/cmdline").read_bytes().replace(b"\0", b" ").decode()


@dataclass
class Bench:
    """A server that was started with the key in its variable or without it, and its output."""

    served: Served
    root: Path
    config: Path
    output: Path
    pid: int
    watch: Watch | None

    def assistant(self, name: str, **values: object) -> Any:  # noqa: ANN401 - a write's answer
        return post(self.served, "assistant", name, {"root": str(self.root), **values})

    def on(self, stand_in: StandIn, format: str = "openai", *, paste: bool = False) -> None:
        state = self.assistant("service", address=stand_in.address, format=format, model="small")
        self.assistant("enable", address=state["address"])
        if paste:
            self.assistant("key", address=state["address"], key=KEY)

    def ask(self, text: str = "Do it.") -> list[dict[str, Any]]:
        self.assistant("send", text=text)
        until(lambda: not get(self.served, "assistant", "state")["running"], "the turn's end")
        return list(get(self.served, "assistant", "conversation")["entries"])

    def console(self) -> str:
        post(self.served, "console", "run", {"root": str(self.root), "source": CONSOLE})

        def printed() -> str:
            lines = get(self.served, "console", "lines")["lines"]
            return "\n".join(line["text"] for line in lines if line["kind"] == "out")

        until(lambda: "its environment:" in printed(), "the console's answer")
        return printed()

    def solve(self) -> None:
        run = {"root": str(self.root), "item": f"study/{TUBE}", "tool": "study:runs"}
        post(self.served, "study", "set", {**run, "action": "run"})
        until(lambda: _ended(self.served), "the study's end", SETTLED_WAIT_S)
        assert len(Project.open(self.root).runs.of(TUBE)) == 1, log_end(self.served)


def _environment(config: Path, key: str | None) -> dict[str, str]:
    environment = {**os.environ, "NANOPNP_CONFIG": str(config)}
    for name in (KEY_VARIABLE, background.DETACHED_VARIABLE):
        environment.pop(name, None)
    return environment if key is None else {**environment, KEY_VARIABLE: key}


@pytest.fixture
def root(tmp_path: Path) -> Path:
    require_front_end()
    return charged(tmp_path).project.root


class Benches:
    """Starts servers as a user does, and ends each."""

    def __init__(self, folder: Path) -> None:
        self._folder = folder
        self._ends: list[Any] = []

    def start(
        self, entry: Sequence[str], root: Path, key: str | None, more: dict[str, str] | None = None
    ) -> Bench:
        config, output = self._folder / "config", self._folder / "output.txt"
        with output.open("w", encoding="utf-8") as written:
            process = subprocess.Popen(
                [sys.executable, *entry],
                stdin=subprocess.PIPE,
                stdout=written,
                stderr=subprocess.STDOUT,
                text=True,
                env={**_environment(config, key), **(more or {})},
            )
        self._ends.append(lambda: _stopped(process))
        watch = self._watched(process.pid)
        ready: list[str] = []

        def told() -> bool:
            lines = output.read_text(encoding="utf-8").splitlines()
            ready.extend(found.group(1) for line in lines if (found := server.READY.match(line)))
            return bool(ready) or process.poll() is not None

        until(told, "the ready line", READY_WAIT_S)
        assert ready, output.read_text(encoding="utf-8")
        return Bench(served_at(ready[0], config), root, config, output, process.pid, watch)

    def detach(self, root: Path, key: str | None) -> Bench:
        config = self._folder / "config"
        arguments = [*CLI, "--detach", "--no-browser", str(root)]
        started = subprocess.run(
            [sys.executable, *arguments],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            env=_environment(config, key),
            timeout=READY_WAIT_S,
            check=False,
        )
        assert started.returncode == 0, started.stdout + started.stderr
        record = json.loads((config / background.RECORD_FILENAME).read_text(encoding="utf-8"))
        self._ends.append(lambda: _stopped_apart(int(record["pid"]), config))
        log = config / "said.txt"
        log.write_text(started.stdout + started.stderr, encoding="utf-8")
        served = served_at(record["url"], config)
        watch = self._watched(int(record["pid"]))
        return Bench(served, root, config, Path(record["log"]), int(record["pid"]), watch)

    def _watched(self, pid: int) -> Watch | None:
        if not LINUX:
            return None
        watch = Watch(pid)
        self._ends.append(watch.close)
        return watch

    def close(self) -> None:
        while self._ends:
            self._ends.pop()()


def _stopped(process: subprocess.Popen[str]) -> None:
    assert process.stdin is not None
    process.stdin.close()
    with suppress(subprocess.TimeoutExpired):
        process.wait(STOP_WITHIN_S)
    ended(process)


def _stopped_apart(pid: int, config: Path) -> None:
    subprocess.run(
        [sys.executable, *CLI, "--stop"],
        env=_environment(config, None),
        capture_output=True,
        timeout=READY_WAIT_S,
        check=False,
    )
    if background.process_alive(pid):
        os.kill(pid, signal.SIGKILL if sys.platform != "win32" else signal.SIGTERM)


@pytest.fixture
def benches(tmp_path: Path) -> Iterator[Benches]:
    held = Benches(tmp_path)
    try:
        yield held
    finally:
        held.close()


@pytest.fixture
def stand_in() -> Iterator[StandIn]:
    with StandIn() as service:
        yield service


def _holding(*folders: Path) -> list[Path]:
    return [
        path
        for folder in folders
        for path in ([folder] if folder.is_file() else sorted(folder.rglob("*")))
        if path.is_file() and KEY.encode() in path.read_bytes()
    ]


def _in_no_answer(bench: Bench) -> None:
    kept = get(bench.served, "assistant", "conversations")["conversations"]
    asked = [("frame", name) for name in READS]
    asked += [("assistant", name) for name in ("state", "conversations", "conversation", "sent")]
    for each in kept:
        asked += [("assistant", f"{name}?id={each['id']}") for name in ("conversation", "sent")]
        sent = get(bench.served, "assistant", f"sent?id={each['id']}")["requests"]
        paths = [f"sent-body?id={each['id']}&request={place}" for place in range(len(sent))]
        asked += [("assistant", path) for path in paths]
    for owner, path in asked:
        status, _, body = fetched(bench.served, "GET", f"/api/read/{owner}/{path}")
        assert status == 200, (owner, path, body)
        assert KEY.encode() not in body, (owner, path)


@pytest.mark.parametrize("format", ["openai", "anthropic"])
@pytest.mark.parametrize("given", ["variable", "pasted"])
def test_ver148_a_key_is_in_no_file_no_line_and_no_answer(
    given: str, format: str, benches: Benches, root: Path, tmp_path: Path
) -> None:
    pasted = given == "pasted"
    entry = [*VERBOSE, "--no-browser", "--port", "0", str(root)]
    bench = benches.start(entry, root, None if pasted else KEY)
    call = ("set_value", {"item": f"study/{TUBE}", "path": BIAS, "value": KEY})
    plays = (
        Play("Good."),
        Play(status=401, error=f"Incorrect API key provided: {KEY}."),
        Play(status=500, error=f"The key {KEY} broke this."),
        Play(f"Your key is {KEY}.", calls=(call,), thinking=f"It is {KEY}."),
        Play(f"It was {KEY}."),
        Play(broken=True),
    )
    with StandIn(plays) as stand_in:
        bench.on(stand_in, format, paste=pasted)
        assert get(bench.served, "assistant", "state")["key"] == given
        said = [bench.ask() for _ in range(5)][-1]
        assert len(stand_in.asked) == len(plays)
        sent = {each.headers.get("authorization") for each in stand_in.asked}
        assert sent == {f"Bearer {KEY}"}
        # What the service sent did arrive, with the key struck out.
        assert STRUCK in json.dumps(said, ensure_ascii=False)
        words = {"root": str(root), "text": f"Is {KEY} right?"}
        status, _, body = fetched(bench.served, "POST", "/api/write/assistant/send", words)
        assert status == 422 and KEY.encode() not in body
    # Nothing listens at the address by now.
    assert bench.ask()[-1]["reason"] == "unreached"
    _in_no_answer(bench)
    assert list((bench.config / CONVERSATIONS_FOLDER).glob("*/*.json"))
    copy = Project.open(root).export(tmp_path / "copy", store=True)
    benches.close()
    assert _holding(root, bench.config, copy, bench.output) == []


def _free_of_the_key(watch: Watch) -> None:
    for pid, held in watch.held().items():
        assert KEY.encode() not in held, watch._seen[pid][0]


def test_ver148_no_process_that_the_server_starts_has_the_key(
    benches: Benches, root: Path, tmp_path: Path, stand_in: StandIn
) -> None:
    told, script = tmp_path / "browser.txt", tmp_path / "browser.sh"
    script.write_text(f'#!/bin/sh\nenv > "{told}.part"\nmv "{told}.part" "{told}"\n')
    script.chmod(0o755)
    more = {} if sys.platform == "win32" else {"BROWSER": f"{script} %s"}
    entry = [*CLI, "--port", "0", *(["--no-browser"] if not more else []), str(root)]
    bench = benches.start(entry, root, KEY, more)
    assert "its environment:" in (printed := bench.console())
    assert "NANOPNP_CONFIG" in printed and KEY not in printed and KEY_VARIABLE not in printed
    if more:
        until(told.is_file, "the browser")
        assert "NANOPNP_CONFIG" in (browser := told.read_text(encoding="utf-8"))
        assert KEY not in browser
    # The variable did reach the server, which sends it.
    bench.on(stand_in)
    stand_in.play(Play("Good."))
    bench.ask()
    assert stand_in.asked[0].headers["authorization"] == f"Bearer {KEY}"
    if bench.watch is None:
        return

    def started(words: str, before: dict[int, bytes]) -> dict[int, bytes]:
        assert bench.watch is not None
        return {pid: held for pid, held in bench.watch.held(words).items() if pid not in before}

    before = bench.watch.held()
    bench.solve()
    solving = started("spawn_main", before)
    assert solving and all(KEY.encode() not in held for held in solving.values())

    # The picture of the deployed charge is drawn by a process that answers one request.
    given = {"root": str(root), "item": f"continuum/{TUBE}", "tool": "meso:charge"}
    post(bench.served, "meso", "set", {**given, "action": "build"})
    until(lambda: _ended(bench.served), "the charge's end", SETTLED_WAIT_S)
    before = bench.watch.held()
    post(bench.served, "meso", "set", {**given, "field": "look.layer", "value": "deployed"})
    until(lambda: started("spawn_main", before), "the process that draws")
    drawing = started("spawn_main", before)
    assert all(KEY.encode() not in held for held in drawing.values())

    if marimo_installed():
        get(bench.served, "analysis", "tree")
        group = Project.open(root).results.read().plot_groups[0].id
        opened = post(bench.served, "analysis", "notebook", {"root": str(root), "group": group})
        address = f"notebook_address?root={root}&file={opened['file']}"
        until(
            lambda: get(bench.served, "analysis", address)["address"],
            "the notebook's address",
            READY_S,
        )
        launcher = bench.watch.held("notebook_launcher")
        # The launcher is given Marimo's command, so both hold it.
        server_too = bench.watch.held("marimo -q edit")
        marimo = {pid: held for pid, held in server_too.items() if pid not in launcher}
        assert launcher and all(KEY.encode() not in held for held in launcher.values())
        assert marimo and all(KEY.encode() not in held for held in marimo.values())
    _free_of_the_key(bench.watch)


@pytest.mark.parametrize("way", ["detach", "dev", "module"])
def test_ver148_no_process_has_the_key_whichever_way_the_server_was_started(
    way: str, benches: Benches, root: Path, tmp_path: Path
) -> None:
    if way == "detach":
        bench = benches.detach(root, KEY)
    elif way == "dev":
        # From the source tree it would watch, and build into, the checkout's own front end.
        more = {"PYTHONPATH": str(dev_site(tmp_path / "site"))}
        entry = [*CLI, "--dev", "--no-browser", str(root)]
        bench = benches.start(entry, root, KEY, more)
        assert KEY_VARIABLE in (said := bench.output.read_text(encoding="utf-8"))
        assert "is dropped" in said
    else:
        entry = [*MODULE, "--no-browser", "--port", "0", "--project", str(root)]
        bench = benches.start(entry, root, KEY)
    with StandIn() as service:
        bench.on(service)
        expected = None if way == "dev" else "variable"
        assert get(bench.served, "assistant", "state")["key"] == expected
    printed = bench.console()
    assert KEY not in printed and KEY_VARIABLE not in printed
    if way != "module":  # which walks its study as it starts
        bench.solve()
    if bench.watch is not None:
        assert bench.watch.held("spawn_main")
        _free_of_the_key(bench.watch)
    benches.close()
    assert _holding(root, bench.config, bench.output) == []


def test_ver148_the_key_goes_from_the_command_to_the_one_child_that_is_the_server(
    root: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("NANOPNP_CONFIG", str(tmp_path / "config"))
    monkeypatch.setenv(KEY_VARIABLE, KEY)
    given: list[dict[str, str]] = []

    class Child:
        def __init__(self, *_: object, env: dict[str, str], **__: object) -> None:
            # The program's own environment is without it before any process starts.
            assert KEY_VARIABLE not in os.environ
            given.append(env)

        def poll(self) -> int:
            return 1

    monkeypatch.setattr(background.subprocess, "Popen", Child)
    assert command(["gui", "--detach", "--no-browser", str(root)]) != 0
    (environment,) = given
    assert environment[KEY_VARIABLE] == KEY
    assert KEY_VARIABLE not in os.environ
    given.clear()
    with pytest.raises(background.ServerStartError) as failed:
        background.start([], re.compile("never").match, SecretStr(KEY))
    assert KEY not in str(failed.value)
    with pytest.raises(background.ServerStartError):
        background.start([], re.compile("never").match)
    assert KEY_VARIABLE not in given[1]


def test_ver148_a_key_goes_to_its_own_address_until_it_is_forgotten(
    benches: Benches, root: Path, stand_in: StandIn
) -> None:
    bench = benches.start([*CLI, "--no-browser", "--port", "0", str(root)], root, KEY)
    own = "sk-pasted-9876543210-abcdef"
    bench.on(stand_in)
    address = get(bench.served, "assistant", "state")["address"]
    status, _, body = fetched(
        bench.served,
        "POST",
        "/api/write/assistant/key",
        {"root": str(root), "address": address, "key": f"{own}\n{own}"},
    )
    assert status == 422 and own.encode() not in body
    bench.assistant("key", address=address, key=own)
    stand_in.play(Play("One."), Play("Two."), Play("Three."))
    bench.ask()
    with StandIn([Play("Other.")]) as other:
        bench.on(other)
        bench.ask()
        # The one pasted for the first address stays there, and the variable's goes to any.
        assert other.asked[0].headers["authorization"] == f"Bearer {KEY}"
    bench.on(stand_in)
    bench.ask()
    bench.assistant("forget-key")
    assert get(bench.served, "assistant", "state")["key"] is None
    bench.ask()
    sent = [each.headers.get("authorization") for each in stand_in.asked]
    assert sent == [f"Bearer {own}", f"Bearer {own}", None]
    benches.close()
    assert own not in bench.output.read_text(encoding="utf-8")


def test_ver148_a_background_server_that_runs_already_does_not_get_the_key_and_the_command_says_so(
    benches: Benches, root: Path
) -> None:
    bench = benches.detach(root, None)
    again = subprocess.run(
        [sys.executable, *CLI, "--no-browser"],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        env=_environment(bench.config, KEY),
        timeout=READY_WAIT_S,
        check=False,
    )
    assert again.returncode == 0, again.stderr
    assert "does not reach it" in again.stderr
    assert KEY not in again.stdout + again.stderr
