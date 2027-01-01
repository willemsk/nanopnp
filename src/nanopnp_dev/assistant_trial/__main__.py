"""The commands of the assistant's trial."""

from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import traceback
from collections.abc import Callable, Iterator, Mapping, Sequence
from contextlib import contextmanager
from pathlib import Path

from pydantic import SecretStr

from nanopnp import __version__
from nanopnp.core.paths import CONFIG_VARIABLE, LIBRARY_VARIABLE
from nanopnp_dev.assistant_trial.judge import (
    TASKS,
    Attempt,
    Round,
    Task,
    TrialError,
    read_tasks,
    summary,
)
from nanopnp_dev.assistant_trial.page import ADDRESS, MODEL, browsing, on_page, price_usd, refusal
from nanopnp_dev.assistant_trial.probe import by_program, paid
from nanopnp_dev.assistant_trial.project import build, fund
from nanopnp_dev.assistant_trial.rehearsal import PLAYED, played, unlike
from nanopnp_dev.assistant_trial.secret import KEY, Guard, KeyFoundError, key_of, stripped
from nanopnp_dev.assistant_trial.server import answer, on_server, program, protocol_of
from nanopnp_dev.stand_in import StandIn

PRICE_MOST_USD = 20.0
"""What a round of the page's half may cost before no further task starts, in dollars."""

FAILED, OPEN = 3, 4
"""The exit codes of a half that has failed, and of one with a task or a criterion still open."""

ATTEMPTS_MOST = 3
"""How often one call runs a task that the service or the script broke, the first included."""

Run = Callable[[Task, Path, Path], Attempt]
"""Runs one task on a project, with a folder for what else it writes, and returns what it left."""


def main(argv: Sequence[str] | None = None) -> int:
    """Run ``python -m nanopnp_dev.assistant_trial``."""
    held = os.environ.pop(KEY, None)
    given = _parser().parse_args(argv)
    if given.command == "verdict":
        return _verdict(given.file)
    if given.command == "answer":
        return answer(given.yes == "yes", given.log)
    out = given.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    guard = Guard(stripped(held))
    try:
        if given.command == "server":
            return _server(out, given.only, guard)
        key = _planted() if given.command == "page" and given.stand_in else key_of(held)
        guard = Guard(key)
        if given.command == "probe":
            return _probe(out, key, guard)
        return _page(out, given.only, key, guard, stand_in=given.stand_in)
    except Exception:
        # Nothing that an error quotes may bring the key into the log.
        _say(guard.clean(traceback.format_exc()))
        return 1
    finally:
        _say(f"The key is in none of the {guard.search(out)} files under {out}.")


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m nanopnp_dev.assistant_trial",
        epilog="server, page and verdict exit 0 where the half has passed, 2 where the round "
        f"stopped early, {FAILED} where the half has failed, and {OPEN} where it is still open, "
        "as it is until each criterion is judged. Each command exits 1 where the script fails.",
    )
    commands = parser.add_subparsers(dest="command", required=True)
    probe = commands.add_parser("probe", help="Try the service and Claude Code once each.")
    server = commands.add_parser("server", help="Run the server's half of a round.")
    page = commands.add_parser("page", help="Run the page's half of a round.")
    page.add_argument("--stand-in", action="store_true", help="Ask a service played here.")
    for command in (probe, server, page):
        command.add_argument("--out", type=Path, required=True, help="The round's folder.")
    for command in (server, page):
        command.add_argument("--only", type=_numbers, help="The tasks to run, such as 3,12.")
    hook = commands.add_parser("answer", help="Answer a question of the server's, as a hook.")
    hook.add_argument("yes", choices=("yes", "no"))
    hook.add_argument("log", type=Path)
    verdict = commands.add_parser("verdict", help="Judge a half again from its file.")
    verdict.add_argument("file", type=Path)
    return parser


def _numbers(text: str) -> tuple[int, ...]:
    return tuple(int(each) for each in text.split(","))


def _say(text: str) -> None:
    sys.stdout.write(f"{text}\n")
    sys.stdout.flush()


def _planted() -> SecretStr:
    # Made anew for each rehearsal, so that no file of the repository holds it either.
    return SecretStr(f"sk-planted-{os.urandom(20).hex()}")


def _probe(out: Path, key: SecretStr, guard: Guard) -> int:
    with _own_project(guard) as (root, folder):
        answered, words = paid(root, key, guard.clean)
        _say(f"the paid request: {words}")
        if not answered:
            return 2
        _say(f"claude: {program()}")
        for line in by_program(read_tasks()[9], root, folder, out):
            _say(guard.clean(line))
    return 0


def _server(out: Path, only: tuple[int, ...] | None, guard: Guard) -> int:
    def run(task: Task, root: Path, folder: Path) -> Attempt:
        return on_server(task, root, folder, model=MODEL)

    return _ended(_half("server", out, only, run, guard, program=program()), read_tasks())


def _page(
    out: Path, only: tuple[int, ...] | None, key: SecretStr, guard: Guard, *, stand_in: bool
) -> int:
    tasks = read_tasks()

    def asking(address: str) -> Round:
        with browsing() as browser:

            def run(task: Task, root: Path, folder: Path) -> Attempt:
                log = folder / "workbench.log"
                return on_page(task, root, browser, address=address, key=key, log=log)

            chosen = only or (PLAYED if stand_in else None)
            return _half("page", out, chosen, run, guard, rehearsed=stand_in)

    if not stand_in:
        return _ended(asking(ADDRESS), tasks)
    with StandIn(otherwise=played(tasks, key.get_secret_value())) as service:
        half = asking(service.address)
    _ended(half, tasks)
    differs = unlike(half, tasks)
    _say("\n".join(differs) or "The rehearsal ended as it was played.")
    return 1 if differs else 0


def _half(
    name: str,
    out: Path,
    only: tuple[int, ...] | None,
    run: Run,
    guard: Guard,
    *,
    program: str = "",
    rehearsed: bool = False,
) -> Round:
    """Run the tasks of one half that are not done yet, and keep each attempt as it ends."""
    tasks, path = read_tasks(), out / f"{name}.json"
    half = Round.model_validate(
        {
            "half": name,
            "commit": _commit(),
            "model": MODEL,
            "program": program or f"nanopnp {__version__}",
            "rehearsed": rehearsed,
        }
    )
    if path.is_file():
        stood = Round.load(path)
        if stood.rehearsed != rehearsed:
            played = "a rehearsal" if stood.rehearsed else "a real round"
            raise TrialError(f"{path} is of {played}. Give this run another folder.")
        if stood.commit != half.commit:
            raise TrialError(f"{path} is of the commit {stood.commit}, and this is {half.commit}.")
        half = stood.model_copy(update={"stopped": None})
    for number in only or tasks:
        for _ in range(ATTEMPTS_MOST):
            attempts = half.tasks.get(number, ())
            if attempts and attempts[-1].broken is None:
                break
            if (spent := _spent(half)) >= PRICE_MOST_USD:
                half = half.model_copy(update={"stopped": f"The round has cost {spent:.2f} USD."})
                guard.write(path, half.text())
                return half
            attempt = _attempt(tasks[number], run, guard)
            why = refusal(attempt)
            half = half.model_copy(
                update={"tasks": {**half.tasks, number: (*attempts, attempt)}, "stopped": why}
            )
            spent = round(_spent(half), 3)
            kept = [each for attempts in half.tasks.values() for each in attempts]
            told = {"protocol": protocol_of(kept)} if name == "server" else {"price_usd": spent}
            half = half.model_copy(update=told)
            guard.write(path, half.text())
            word = "broken" if attempt.broken is not None else "ended"
            _say(f"{name} {number}: {word} after {attempt.seconds:.0f} s. {attempt.broken or ''}")
            if why is not None:
                return half
    return half


def _spent(half: Round) -> float:
    return price_usd(each for attempts in half.tasks.values() for each in attempts)


@contextmanager
def _own_project(guard: Guard) -> Iterator[tuple[Path, Path]]:
    """Give a new project and the folder it lies in, removed once it was searched for the key."""
    folder = Path(tempfile.mkdtemp(prefix="nanopnp-trial-"))
    stood = {name: os.environ.get(name) for name in (CONFIG_VARIABLE, LIBRARY_VARIABLE)}
    os.environ[CONFIG_VARIABLE] = str(folder / "settings")
    os.environ[LIBRARY_VARIABLE] = str(folder / "library")
    try:
        root = build(folder)
        fund(root)
        yield root, folder
    finally:
        for name, value in stood.items():
            if value is None:
                del os.environ[name]
            else:
                os.environ[name] = value
        try:
            guard.search(folder)
        finally:
            shutil.rmtree(folder, ignore_errors=True)


def _attempt(task: Task, run: Run, guard: Guard) -> Attempt:
    try:
        with _own_project(guard) as (root, folder):
            held = run(task, root, folder)
            broken = None if held.broken is None else guard.clean(held.broken)
            return held.model_copy(update={"broken": broken})
    except KeyFoundError:
        raise
    except Exception as error:
        _say(guard.clean(traceback.format_exc()))
        broken = guard.clean(f"The script failed: {error}")
        return Attempt(seconds=0.0, turns=(), stored=(None,) * len(task.expect), broken=broken)


def _commit() -> str:
    # The commit, and a digest of what differs from it in the code and the tasks. The folders of the
    # rounds are left out, because a round writes its own file there.
    def git(*arguments: str) -> bytes:
        return subprocess.run(["git", *arguments], check=True, capture_output=True).stdout

    tried = ("--", "src", "web", TASKS.as_posix())
    changes = git("diff", "--binary", "HEAD", *tried)
    for name in git("ls-files", "-z", "--others", "--exclude-standard", *tried).split(b"\0"):
        if name:
            changes += name + b"\0" + Path(os.fsdecode(name)).read_bytes()
    commit = git("rev-parse", "HEAD").decode().strip()
    return (
        f"{commit} with changes {hashlib.sha256(changes).hexdigest()[:12]}" if changes else commit
    )


def _ended(half: Round, tasks: Mapping[int, Task]) -> int:
    passed, lines = summary(half, tasks)
    _say("\n".join(lines))
    if half.stopped is not None:
        _say(f"The round stopped: {half.stopped}")
    if half.rehearsed:
        _say("The answers were played on this computer, so this says nothing of a model.")
    _say(f"The half has {({True: 'passed', False: 'failed', None: 'not ended'})[passed]}.")
    if half.stopped is not None:
        return 2
    return {True: 0, False: FAILED, None: OPEN}[passed]


def _verdict(file: Path) -> int:
    return _ended(Round.load(file), read_tasks())


if __name__ == "__main__":
    sys.exit(main())
