"""The QA agent's driver: ``uv run --frozen tools/qa-agent/qa.py <verb>``, its one shell command.

A run is a folder ``qa-<YYYYMMDD-HHMMSS>/`` under the feedback root, with a folder per scenario.
``begin`` opens it and records the working tree, ``serve`` starts a scenario's workbench with
Comment Mode and a browser of its own (``session.py``), the page's verbs act in that browser,
``grade`` records a scenario's grades, and ``finish`` stops what is left, compares the working tree
with the start and writes ``summary.json`` and ``SUMMARY.md``.

Every verb first takes the mark the agent's guard left for its arguments (``guard.py``), so a home
that skipped the guard cannot use the driver.
"""

from __future__ import annotations

import argparse
import contextlib
import hashlib
import json
import math
import os
import re
import shutil
import signal
import subprocess
import sys
import time
import zipfile
from collections.abc import Callable, Sequence
from datetime import datetime
from multiprocessing import AuthenticationError
from multiprocessing.connection import Client, Connection
from pathlib import Path
from typing import Any, NoReturn

import guard
import yaml

REPOSITORY = guard.REPOSITORY
SCENARIOS = guard.HERE / "scenarios"
FRONT_END = REPOSITORY / "src" / "nanopnp" / "gui" / "workbench" / "static" / "index.html"
WHEELS = REPOSITORY / "tools" / "comment-mode" / "dist"
CLI = "import sys; from nanopnp.cli import main; sys.exit(main(sys.argv[1:]))"

SCHEMA = "nanopnp/qa/v1"
"""The schema ``summary.json`` declares."""

RUN = re.compile(r"qa-\d{8}-\d{6}")
"""A run's id and its folder's name."""

MARK_LASTS_S = 3600.0
"""How long the driver still takes a mark: a user may answer a prompt for the command late."""

READY_WITHIN_S = 240.0
"""How long a scenario's workbench and browser may take to be ready: a state may be solved first."""

TIERS = {
    "functional": ("PASS", "FAIL"),
    "physical": ("PASS", "FAIL"),
    "look": ("PASS", "WARN"),
}
"""The rubric's tiers and the grades each takes."""


class RefusedError(Exception):
    """A verb that cannot be done, and why, in words for the agent."""


def write(path: Path, value: object) -> None:
    """Write a JSON file."""
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def load(path: Path) -> Any:  # noqa: ANN401 - whatever JSON the file holds
    """Read a JSON file."""
    return json.loads(path.read_text(encoding="utf-8"))


def take_mark(arguments: Sequence[str]) -> None:
    """Take the guard's mark for these arguments, or refuse: the guard did not vet them."""
    made = guard.mark(arguments)
    try:
        age = time.time() - made.stat().st_mtime
        made.unlink()
    except FileNotFoundError:
        age = math.inf
    if age > MARK_LASTS_S:
        raise RefusedError(
            "The QA agent's guard did not vet this command, so nothing is done: its hook did not "
            "run. Only the agent np-qa runs the driver. Do not go on without the guard."
        )


# --- the working tree


def git(*arguments: str) -> bytes:
    """Return what a git command prints, run in the repository without taking its locks."""
    command = ["git", "--no-optional-locks", "-C", str(REPOSITORY), *arguments]
    return subprocess.run(command, check=True, capture_output=True).stdout


def tree() -> dict[str, str]:
    """Return the working tree's fingerprint: the commit, and each changed path with its content.

    It names every path that differs from the commit or is untracked, so two fingerprints that
    differ say which paths did. What git ignores, the feedback root among it, is outside it, but
    for the developer's own Claude Code settings, which could loosen a later session's permissions.
    """
    found = {"HEAD": git("rev-parse", "HEAD").decode().strip()}
    listed = git("status", "--porcelain", "-z", "--untracked-files=all", "--no-renames")
    entries = {each[3:]: each[:2] for each in listed.decode().split("\0") if each}
    entries[".claude/settings.local.json"] = "  "
    for name, status in entries.items():
        path = REPOSITORY / name
        if path.is_symlink():
            content = str(path.readlink()).encode()
        else:
            content = path.read_bytes() if path.is_file() else b"absent"
        found[name] = f"{status} {hashlib.sha256(content).hexdigest()}"
    return found


def changed(before: dict[str, str], after: dict[str, str]) -> list[str]:
    """Return the paths, and ``HEAD``, whose fingerprint is another than it was."""
    return sorted(
        name for name in before.keys() | after.keys() if before.get(name) != after.get(name)
    )


# --- the runs and the scenarios


def scenarios() -> dict[str, dict[str, Any]]:
    """Return each scenario's front matter by its id, in order."""
    found = {}
    for path in sorted(SCENARIOS.glob("*.md")):
        header = path.read_text(encoding="utf-8").split("---\n")[1]
        found[path.stem] = yaml.safe_load(header)
    return found


def scenario_id(named: str) -> str:
    """Return a scenario's id from its id or its number, or refuse."""
    found = [each for each in scenarios() if named in (each, each[:2])]
    if not found:
        raise RefusedError(f"No scenario {named}; they are {', '.join(scenarios())}.")
    return found[0]


def run_folder(run: str) -> Path:
    """Return an open run's folder, or refuse."""
    folder = guard.feedback() / run
    if RUN.fullmatch(run) is None or not (folder / "run.json").is_file():
        raise RefusedError(f"No run {run} under {guard.feedback()}; `begin` opens one.")
    if (folder / "summary.json").is_file():
        raise RefusedError(f"The run {run} is finished; `begin` opens another.")
    return folder


def begin(options: argparse.Namespace) -> str:
    """Open a run: its folder, what it will walk, and the working tree as it is now."""
    root = guard.feedback()
    if root.is_relative_to(REPOSITORY):
        ignored = ["git", "-C", str(REPOSITORY), "check-ignore", "-q", str(root / "qa")]
        if subprocess.run(ignored, check=False).returncode != 0:
            raise RefusedError(f"Git does not ignore the feedback root {root}; name another.")
    if not FRONT_END.is_file() or not list(WHEELS.glob("*.whl")):
        raise RefusedError(
            "The workbench or Comment Mode is not built. Stop, and ask for `uv run just web`."
        )
    walked = [scenario_id(each) for each in options.scenarios or scenarios()]
    run = f"qa-{datetime.now().astimezone():%Y%m%d-%H%M%S}"
    folder = root / run
    folder.mkdir(parents=True)
    branch = git("rev-parse", "--abbrev-ref", "HEAD").decode().strip()
    write(
        folder / "run.json",
        {
            "run": run,
            "branch": branch,
            "started": datetime.now().astimezone().isoformat(timespec="seconds"),
            "scenarios": walked,
            "tree": tree(),
        },
    )
    texts = "\n".join(f"  {SCENARIOS / each}.md" for each in walked)
    return f"run: {run}\nfolder: {folder}\nRead and walk, in order:\n{texts}"


def at(options: argparse.Namespace) -> Path:
    """Return the folder of a run's scenario, or refuse."""
    run, scenario = run_folder(options.run), scenario_id(options.scenario)
    if scenario not in load(run / "run.json")["scenarios"]:
        raise RefusedError(f"The run {options.run} does not walk {scenario}.")
    return run / scenario


# --- a scenario's workbench and browser


def reach(folder: Path) -> Connection:
    """Return a line to a scenario's session, or refuse: none answers."""
    try:
        there = load(folder / "session.json")
        return Client(("127.0.0.1", there["port"]), authkey=bytes.fromhex(there["key"]))
    except (OSError, EOFError, AuthenticationError) as error:
        raise RefusedError(f"{folder.name} is not being served; `serve` starts it.") from error


def call(folder: Path, verb: str, **values: object) -> str:
    """Send a verb to a scenario's session and return its answer, or refuse with its words."""
    with reach(folder) as line:
        try:
            line.send_bytes(json.dumps({"verb": verb, **values}).encode())
            answer = json.loads(line.recv_bytes())
        except (OSError, EOFError) as error:
            log = folder / "session.log"
            raise RefusedError(f"{folder.name} ended before it answered; see {log}.") from error
    if not answer["ok"]:
        raise RefusedError(answer["text"])
    return str(answer["text"])


def end(folder: Path) -> bool:
    """End what is left of a scenario's session, and return whether anything was.

    It reaches a session that never came up, or that no longer answers; its workbench and its
    browser end with it.
    """
    from nanopnp.gui.workbench.background import process_alive, process_started

    kept = folder / "holder.json"
    holder = load(kept) if kept.is_file() else {"pid": 0, "started": None}
    pid = int(holder["pid"])

    def runs() -> bool:
        return pid > 0 and process_alive(pid) and process_started(pid) == holder["started"]

    left = runs() or (folder / "session.json").is_file()
    for how in ("SIGTERM", "SIGKILL"):
        if runs():
            with contextlib.suppress(ProcessLookupError):  # it ended meanwhile
                os.killpg(pid, getattr(signal, how))  # it leads its own group
        deadline = time.monotonic() + 15
        while runs() and time.monotonic() < deadline:
            time.sleep(0.1)
    for name in ("session.json", "holder.json"):
        (folder / name).unlink(missing_ok=True)
    return left


def whole(target: Path, fill: Callable[[Path], object]) -> Path:
    """Fill a folder that is missing, and give it its name only once it is whole."""
    if not target.is_dir():
        part = target.with_name(f"{target.name}.part")
        shutil.rmtree(part, ignore_errors=True)
        part.mkdir()
        fill(part / target.name)  # a project is named after its folder
        (part / target.name).replace(target)
        part.rmdir()
    return target


def comment_mode(folder: Path) -> Path:
    """Return the run's copy of Comment Mode, unpacked from the wheel ``just web`` built."""
    # It runs beside the environment, never installed into it (ADR-004's NOTE on the front end).
    newest = max(WHEELS.glob("*.whl"), key=lambda each: each.stat().st_mtime)
    with zipfile.ZipFile(newest) as wheel:
        return whole(folder / "comment-mode", wheel.extractall)


def environment(folder: Path) -> dict[str, str]:
    """Return a scenario's process environment, whose every folder is inside the scenario's own."""
    made = dict(os.environ)
    for name in ("config", "store", "tmp"):
        (folder / name).mkdir(parents=True, exist_ok=True)
    temporary = str(folder / "tmp")
    made |= {"TMPDIR": temporary, "TEMP": temporary, "TMP": temporary}
    made |= {"NANOPNP_CONFIG": str(folder / "config"), "NANOPNP_STORE": str(folder / "store")}
    return made


def nanopnp(folder: Path, *arguments: str) -> str:
    """Run the command line in a scenario's environment and return what it prints, or refuse."""
    done = subprocess.run(
        [sys.executable, "-c", CLI, *arguments],
        cwd=REPOSITORY,
        env=environment(folder),
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    if done.returncode != 0:
        said = (done.stderr or done.stdout)[-2000:]
        raise RefusedError(f"nanopnp {' '.join(arguments)} ended {done.returncode}: {said}")
    return done.stdout


def serve(options: argparse.Namespace) -> str:
    """Start a scenario's workbench and its browser, and return once the page is ready."""
    from nanopnp.gui.workbench.background import process_started

    folder = at(options)
    about = scenarios()[folder.name]
    folder.mkdir(exist_ok=True)
    session = folder / "session.json"
    try:
        reach(folder).close()
    except RefusedError:
        end(folder)  # one that was killed, or whose `serve` was cut off before it was ready
    else:
        raise RefusedError(f"{folder.name} is being served already; `stop` it first.")
    if "case" in about:
        case = str(REPOSITORY / about["case"])
        project = whole(
            folder / "project", lambda made: nanopnp(folder, "project", "import", case, str(made))
        )
        target = [str(project)]
    else:
        state = options.state or about["states"][0]
        if state not in about["states"]:
            raise RefusedError(f"{folder.name} opens {', '.join(about['states'])}, not {state}.")
        target = ["--state", state]
    site = comment_mode(folder.parent)
    log = folder / "session.log"
    with log.open("ab") as out:
        holder = subprocess.Popen(
            [sys.executable, str(guard.HERE / "session.py"), str(folder), str(site), *target],
            cwd=REPOSITORY,
            stdin=subprocess.DEVNULL,
            stdout=out,
            stderr=out,
            start_new_session=True,
        )
    started = {"pid": holder.pid, "started": process_started(holder.pid)}
    write(folder / "holder.json", started)
    deadline = time.monotonic() + READY_WITHIN_S
    while not session.is_file():
        if holder.poll() is not None or time.monotonic() > deadline:
            end(folder)
            tail = log.read_text(encoding="utf-8", errors="replace")[-2000:]
            raise RefusedError(f"{folder.name} did not start; {log} ends: {tail}")
        time.sleep(0.1)
    return f"{folder.name} is ready on {' '.join(target)}.\n{call(folder, 'look')}"


def stop(options: argparse.Namespace) -> str:
    """Stop a scenario's browser and workbench, and wait until both have ended."""
    folder = at(options)
    try:
        said = call(folder, "stop")
    except RefusedError:
        if not end(folder):
            raise
        return "stopped; it no longer answered"
    deadline = time.monotonic() + 30
    while (folder / "session.json").is_file() and time.monotonic() < deadline:
        time.sleep(0.1)
    end(folder)
    return said


def page(options: argparse.Namespace) -> str:
    """Act in the scenario's page, or read it: every verb ``session.py`` answers."""
    values = {
        name: value
        for name, value in vars(options).items()
        if name not in {"run", "scenario", "verb", "does"}
    }
    return call(at(options), options.verb, **values)


# --- the record of the runs


def recorded(project: Path) -> list[tuple[Path, dict[str, Any]]]:
    """Return a project's runs, oldest first: each one's folder and its record."""
    from nanopnp.core.hashing import decode_floats

    found = sorted(project.glob("runs/*/*/run.json"), key=lambda each: each.stat().st_mtime)
    return [(each.parent, decode_floats(load(each))) for each in found]


def projects(folder: Path) -> list[Path]:
    """Return the projects a scenario has: its own, or the one its served state made."""
    return [each.parent for each in sorted(folder.rglob("nanopnp-project.yaml"))]


def record(options: argparse.Namespace) -> str:
    """Return what each run of the scenario's project recorded, in SI, to hold the screen to."""
    runs = [
        {"run": str(where), "quantities": found["quantities"]}
        for project in projects(at(options))
        for where, found in recorded(project)
    ]
    return json.dumps(runs, indent=1) if runs else "The scenario's project holds no run yet."


def reproduce(options: argparse.Namespace) -> str:
    """Run the newest run's resolved case with the command line, and compare what both recorded."""
    folder = at(options)
    runs = [each for project in projects(folder) for each in recorded(project)]
    if not runs:
        raise RefusedError("The scenario's project holds no run to reproduce yet.")
    where, found = runs[-1]
    made = folder / f"reproduced-{datetime.now().astimezone():%H%M%S}"
    store = str(made / "store")
    arguments = ("run", str(where / "case.yaml"), "--store", store, "--run-dir", str(made))
    again = json.loads(nanopnp(folder, *arguments, "--json"))["quantities"]
    lines = []
    for name in ("bias_V", "current_A", "conductance_S"):
        first, second = found["quantities"][name], again[name]
        apart = abs(first - second) / abs(first) if first else abs(second)
        lines.append(f"{name}: recorded {first!r}, reproduced {second!r}, {apart:.1e} apart")
    return f"{where / 'case.yaml'} in a store of its own:\n" + "\n".join(lines)


# --- the grades and the report


def problems(folder: Path) -> list[str]:
    """Return what the page logged or failed in a scenario: errors and 5xx answers."""
    kept = folder / "problems.json"
    return load(kept) if kept.is_file() else []


def grade(options: argparse.Namespace) -> str:
    """Record a scenario's grade in each tier, and what the agent has to say of it."""
    folder = at(options)
    if not folder.is_dir():
        raise RefusedError(f"{folder.name} was never served, so it has no grade.")
    if options.functional == "PASS" and problems(folder):
        raise RefusedError(
            "The page logged an error or a request failed, so the functional tier is FAIL:\n"
            + "\n".join(problems(folder))
        )
    grades = {tier: getattr(options, tier) for tier in TIERS}
    write(folder / "grade.json", {**grades, "notes": options.note})
    return f"{folder.name}: {status(grades)}"


def status(grades: dict[str, str]) -> str:
    """Return a scenario's status from its tiers: any FAIL fails it, and a look's WARN warns."""
    given = set(grades.values())
    return "FAIL" if "FAIL" in given else "WARN" if "WARN" in given else "PASS"


def finish(options: argparse.Namespace) -> str:
    """Stop what is still served, compare the working tree, and write the run's report."""
    folder = run_folder(options.run)
    about = load(folder / "run.json")
    walked = []
    for name in about["scenarios"]:
        there = folder / name
        with contextlib.suppress(RefusedError):  # it is not being served
            stop(argparse.Namespace(run=options.run, scenario=name))
        graded = load(there / "grade.json") if (there / "grade.json").is_file() else None
        if graded and graded["functional"] == "PASS" and problems(there):
            late = "The page failed after this was graded, so the functional tier is FAIL."
            graded |= {"functional": "FAIL", "notes": [*graded["notes"], late]}
        grades = {tier: graded[tier] if graded else None for tier in TIERS}
        walked.append(
            {
                "scenario": name,
                "title": scenarios()[name]["title"],
                "status": status({tier: graded[tier] for tier in TIERS})
                if graded
                else "NOT GRADED",
                **grades,
                "notes": graded["notes"] if graded else [],
                "problems": problems(there),
                "bundles": load(there / "bundles.json")
                if (there / "bundles.json").is_file()
                else [],
            }
        )
    different = changed(about["tree"], tree())
    each = {one["status"] for one in walked}
    overall = next(
        (name for name in ("FAIL", "NOT GRADED", "WARN") if name in each),
        "PASS",
    )
    summary = {
        "schema": SCHEMA,
        "run": options.run,
        "branch": about["branch"],
        "commit": about["tree"]["HEAD"],
        "started": about["started"],
        "finished": datetime.now().astimezone().isoformat(timespec="seconds"),
        "status": "FAIL" if different else overall,
        "tree_unchanged": not different,
        "tree_changes": different,
        "scenarios": walked,
    }
    write(folder / "summary.json", summary)
    (folder / "SUMMARY.md").write_text(report(summary), encoding="utf-8")
    return f"{summary['status']}\n{folder / 'SUMMARY.md'}\n\n{report(summary)}"


def report(summary: dict[str, Any]) -> str:
    """Return the run's report in Markdown."""
    lines = [
        f"# QA run {summary['run']}: {summary['status']}",
        "",
        f"Branch `{summary['branch']}` at `{summary['commit'][:12]}`, {summary['started']} to "
        f"{summary['finished']}.",
        "",
    ]
    if summary["tree_unchanged"]:
        lines.append("The working tree is as it was before the run.")
    else:
        lines.append("**The working tree changed during the run, which fails it:**")
        lines += ["", *(f"- `{each}`" for each in summary["tree_changes"])]
    lines += ["", "| Scenario | Status | Functional | Physical | Look |", "|---|---|---|---|---|"]
    for each in summary["scenarios"]:
        grades = " | ".join(each[tier] or "none" for tier in TIERS)
        lines.append(f"| {each['scenario']} | {each['status']} | {grades} |")
    for each in summary["scenarios"]:
        found = [
            *each["notes"],
            *(f"The page: {one}" for one in each["problems"]),
            *(
                f"{'Checkpoint' if one['checkpoint'] else 'Filed (' + one['tag'] + ')'}: "
                f"{one['text']} [the bundle](../{one['session']}/REPORT.md)"
                for one in each["bundles"]
            ),
        ]
        if found:
            lines += ["", f"## {each['scenario']}: {each['title']}", ""]
            lines += [f"- {one}" for one in found]
    return "\n".join(lines) + "\n"


# --- the command line


class Parser(argparse.ArgumentParser):
    """A parser whose refusal is one line, as every other refusal of the driver is."""

    def error(self, message: str) -> NoReturn:
        """Refuse the arguments."""
        raise RefusedError(f"{message}. The verbs are in tools/qa-agent/agent.md.")


def parser() -> argparse.ArgumentParser:
    """Return the driver's verbs and their arguments."""
    made = Parser(prog="qa.py", description=__doc__, allow_abbrev=False)
    verbs = made.add_subparsers(dest="verb", required=True, parser_class=Parser)

    def verb(name: str, does: Callable[[argparse.Namespace], str], *of: str) -> Parser:
        one = verbs.add_parser(name, help=(does.__doc__ or "").splitlines()[0], allow_abbrev=False)
        one.set_defaults(does=does)
        for each in of:
            one.add_argument(each)
        return one

    verb("begin", begin).add_argument("scenarios", nargs="*")
    verb("serve", serve, "run", "scenario").add_argument("--state")
    verb("stop", stop, "run", "scenario")
    verb("record", record, "run", "scenario")
    verb("reproduce", reproduce, "run", "scenario")
    graded = verb("grade", grade, "run", "scenario")
    for tier, grades in TIERS.items():
        graded.add_argument(f"--{tier}", choices=grades, required=True)
    graded.add_argument("--note", action="append", default=[])
    verb("finish", finish, "run")

    here = ("run", "scenario")
    verb("look", page, *here).add_argument("--of")
    verb("read", page, *here).add_argument("--of")
    clicked = verb("click", page, *here, "target")
    clicked.add_argument("--button", choices=("left", "right"), default="left")
    clicked.add_argument("--double", action="store_true")
    verb("hover", page, *here, "target")
    verb("drag", page, *here, "start", "end")
    verb("wheel", page, *here, "target", "delta")
    verb("press", page, *here, "keys")
    verb("type", page, *here, "text")
    verb("fill", page, *here, "target", "text")
    verb("select", page, *here, "target", "value")
    waited = verb("wait", page, *here, "target")
    waited.add_argument("--gone", action="store_true")
    waited.add_argument("--seconds", type=float, default=60.0)
    verb("state", page, *here).add_argument("path", nargs="?", default="")
    verb("probe", page, *here, "view").add_argument("path", nargs="?", default="")
    verb("resize", page, *here, "width", "height")
    verb("reload", page, *here)
    filed = verb("file", page, *here, "target")
    filed.add_argument("--to", help="the other corner of a region")
    filed.add_argument("--view", action="store_true", help="pin the whole view under the point")
    kind = filed.add_mutually_exclusive_group(required=True)
    kind.add_argument("--tag", choices=("bug", "physics", "ux", "polish"))
    kind.add_argument("--checkpoint", action="store_true", help="a place shown, not a finding")
    filed.add_argument("--text", required=True)
    return made


def main(arguments: Sequence[str]) -> int:
    """Do one verb and print its answer; a refusal is printed too, and exits 1."""
    try:
        take_mark(arguments)
        options = parser().parse_args(arguments)
        print(options.does(options))
    except RefusedError as refused:
        print(f"Refused: {refused}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
