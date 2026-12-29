"""The QA agent's bounds without a browser: its guard, its driver's checks and its two homes."""

from __future__ import annotations

import importlib
import inspect
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Iterator
from pathlib import Path
from subprocess import CompletedProcess
from types import SimpleNamespace
from typing import Any

import pytest
import yaml

from nanopnp.gui.workbench.background import process_started
from nanopnp.gui.workbench.opened import Opened
from nanopnp.gui.workbench.states import SOLVED, STATES, Workbench
from nanopnp.gui.workbench.suites import analysis, console
from tests import REPOSITORY

TOOL = REPOSITORY / "tools" / "qa-agent"
RUNS = "uv run --frozen tools/qa-agent/qa.py"
HOMES = ("claude", "antigravity")
AGENTS = {
    "claude": REPOSITORY / ".claude" / "agents" / "np-qa.md",
    "antigravity": REPOSITORY / ".agents" / "agents" / "np-qa" / "agent.md",
}
posix = pytest.mark.skipif(os.name == "nt", reason="the QA agent runs on Linux and macOS")


@pytest.fixture
def tool(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Iterator[SimpleNamespace]:
    names = ("guard", "qa", "session")
    monkeypatch.syspath_prepend(str(TOOL))
    monkeypatch.setenv("NANOPNP_FEEDBACK", str(tmp_path / "feedback"))
    yield SimpleNamespace(**{name: importlib.import_module(name) for name in names})
    for name in names:
        sys.modules.pop(name, None)


def _payload(home: str, name: str, **call: object) -> dict[str, Any]:
    if home == "claude":
        agent = {"agent_type": "np-qa", "cwd": str(REPOSITORY)}
        return {"tool_name": name, "tool_input": call, **agent}
    return {"toolCall": {"name": name, "args": call}, "cwd": str(REPOSITORY)}


def _shell(home: str, command: str, **more: object) -> dict[str, Any]:
    if home == "claude":
        return _payload(home, "Bash", command=command, **more)
    return _payload(home, "run_command", CommandLine=command, **more)


# What a home does with an answer: "deny", "approve" without a prompt, or "pass" to its own rules.
def _read(answer: dict[str, Any]) -> str:
    said = answer.get("hookSpecificOutput", answer)
    word = said.get("permissionDecision", said.get("decision"))
    known = {"deny": "deny", "auto_approve": "approve", None: "pass"}
    if word == "allow":
        return "approve" if "hookSpecificOutput" in answer else "pass"
    return known[word]


@posix
@pytest.mark.parametrize("home", HOMES)
def test_the_guard_refuses_a_write_and_any_command_but_the_driver_alone(
    tool: SimpleNamespace, home: str
) -> None:
    def decided(payload: dict[str, Any]) -> str:
        return _read(tool.guard.decide(home, payload))

    for command in (
        f"{RUNS} begin",
        f"{RUNS} click qa-20261221-143000 03 'role=tab[name=/^Problems/]' --double",
        f"{RUNS} file qa-20261221-143000 03 1,2 --tag ux --text 'a; $(b) `c` && d > e'",
    ):
        assert decided(_shell(home, command)) == "approve", command
    for command in (
        "git status",
        f"{RUNS}",
        f"{RUNS} _hold",
        f"{RUNS} begin; rm -r src",
        f"{RUNS} begin && id",
        f"{RUNS} begin | tee src/x",
        f"{RUNS} begin > src/x",
        f"{RUNS} begin\nid",
        f"{RUNS} begin 'a\nid'",
        f"{RUNS} begin 'a'b",
        f"{RUNS} begin $(id)",
        f"{RUNS} begin `id`",
        f'{RUNS} begin "$HOME"',
        f"{RUNS} begin ~",
        f"{RUNS} begin &",
        f"PATH=/tmp {RUNS} begin",
        f"cd /tmp; {RUNS} begin",
        "uv run tools/qa-agent/qa.py begin",
        "uv run --frozen tools/qa-agent/qa.pyc begin",
        "uv run --frozen --with x tools/qa-agent/qa.py begin",
    ):
        assert decided(_shell(home, command)) == "deny", command
    for name in ("Write", "Edit", "NotebookEdit", "Agent", "WebFetch", "write_file", "edit_file"):
        assert decided(_payload(home, name, file_path="x", Path="x")) == "deny", name
    assert decided(_payload(home, "call_mcp_tool", ServerName="x", ToolName="y")) == "deny"
    assert decided(_payload(home, "mcp__x__y")) == "deny"
    # Another folder's file of the same name is not the driver.
    elsewhere = {**_shell(home, f"{RUNS} begin"), "cwd": "/"}
    assert decided(elsewhere) == "deny"
    # Reading is left to the home's own rules, and so is a wish to leave its sandbox.
    reading = _payload(home, "Read" if home == "claude" else "read_file")
    assert decided(reading) == "pass"
    unsandboxed = {"dangerouslyDisableSandbox": True, "BypassSandbox": True}
    assert decided(_shell(home, f"{RUNS} begin", **unsandboxed)) == "pass"


# The hook's command as each home's own file gives it.
def _hook(home: str) -> str:
    if home == "claude":
        settings = (REPOSITORY / ".claude" / "settings.json").read_text(encoding="utf-8")
        listed = json.loads(settings)["hooks"]["PreToolUse"]
        groups = [each for each in listed if "qa-agent" in each["hooks"][0]["command"]]
        # Windows without Git Bash refuses the call of any session whose hook fails otherwise.
        assert groups[0]["hooks"][0]["onFailure"] == "continue"
    else:
        listed = json.loads((AGENTS[home].parent / "hooks.json").read_text(encoding="utf-8"))
        assert _header(AGENTS[home])["hooks"] == ["hooks.json"]
        assert listed["np-qa-guard"]["enabled"] is True
        groups = listed["np-qa-guard"]["PreToolUse"]
    assert [group["matcher"] for group in groups] == ["*"], "a tool goes unguarded"
    return str(groups[0]["hooks"][0]["command"])


def _header(path: Path) -> dict[str, Any]:
    return dict(yaml.safe_load(path.read_text(encoding="utf-8").split("---\n")[1]))


# The payload is a file, not a pipe. gmsh.initialize() puts SIGPIPE back to its default for the rest
# of the process, so after a mesh test a write to a shell that exited unread would kill the worker.
def _run(home: str, root: Path, payload: str, **environment: str) -> CompletedProcess[str]:
    with tempfile.TemporaryFile("w+", encoding="utf-8") as given:
        given.write(payload)
        given.seek(0)
        return subprocess.run(
            ["/bin/sh", "-c", _hook(home)],
            cwd=root,
            env={**os.environ, "CLAUDE_PROJECT_DIR": str(root), **environment},
            stdin=given,
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )


# Whether a home refuses the call, by the answer it reads.
def _refused(home: str, root: Path, payload: str, **environment: str) -> bool:
    done = _run(home, root, payload, **environment)
    assert done.returncode == 0, f"the home would let the call through: {done}"
    return _read(json.loads(done.stdout)) == "deny"


# A repository whose guard is the given source, with the wrapper's deadline cut to one second.
def _with_guard(root: Path, source: str) -> Path:
    subprocess.run(["git", "init", "--quiet", str(root)], check=True)
    folder = root / "tools" / "qa-agent"
    folder.mkdir(parents=True)
    wrapper = (TOOL / "guard.sh").read_text(encoding="utf-8")
    assert "deadline_s=15\n" in wrapper
    (folder / "guard.sh").write_text(wrapper.replace("deadline_s=15\n", "deadline_s=1\n"))
    (folder / "guard.py").write_text(source, encoding="utf-8")
    return root


@posix
@pytest.mark.records
@pytest.mark.parametrize("home", HOMES)
def test_a_guard_that_fails_in_any_way_refuses_the_call_in_each_home(
    tmp_path: Path, home: str
) -> None:
    feedback = {"NANOPNP_FEEDBACK": str(tmp_path / "feedback")}
    driver = json.dumps(_shell(home, f"{RUNS} begin"))
    assert not _refused(home, REPOSITORY, driver, **feedback)
    # The push gate and CI set this, and uv refuses it beside --frozen.
    assert not _refused(home, REPOSITORY, driver, UV_LOCKED="1", **feedback)
    assert _refused(home, REPOSITORY, json.dumps(_shell(home, "id")), **feedback)
    # A payload that is not whole, and one that names no tool.
    assert _refused(home, REPOSITORY, driver[:-1], **feedback)
    assert _refused(home, REPOSITORY, '{"agent_type": "np-qa"}', **feedback)
    # The feedback root cannot be written, so no mark can be left.
    (tmp_path / "file").write_text("x")
    assert _refused(home, REPOSITORY, driver, NANOPNP_FEEDBACK=str(tmp_path / "file" / "x"))
    # No uv on the path: only the shell and what the wrapper itself calls.
    tools = tmp_path / "bin"
    tools.mkdir()
    for name in ("sh", "git", "dirname", "sleep", "cat"):
        (tools / name).symlink_to(str(shutil.which(name)))
    assert _refused(home, REPOSITORY, driver, PATH=str(tools), **feedback)
    for name, source in {
        "silent": "",
        "words": "print('allow')",
        "raises": "raise RuntimeError",
        "answers, then fails": "print('{}', flush=True); raise RuntimeError",
        "hangs": "import threading; threading.Event().wait()",
    }.items():
        broken = _with_guard(tmp_path / name, source)
        assert _refused(home, broken, driver, **feedback), name


@posix
@pytest.mark.records
def test_a_missing_or_broken_guard_never_holds_up_another_agent_or_session(tmp_path: Path) -> None:
    broken = _with_guard(tmp_path / "broken", "raise RuntimeError")
    empty = tmp_path / "empty"
    empty.mkdir()
    conflicted = _with_guard(tmp_path / "conflicted", "")
    (conflicted / "tools" / "qa-agent" / "guard.sh").write_text("<<<<<<< HEAD\nif (\n")
    # A session's own call, another agent's, and one whose text quotes the agent's payload.
    quoting = {"content": '{"agent_type":"np-qa"} {"agent_type": "np-qa"}'}
    for call in (
        {"tool_name": "Write", "tool_input": quoting},
        {"tool_name": "Write", "tool_input": {}, "agent_type": "np-builder"},
    ):
        for payload in (json.dumps(call), json.dumps(call, separators=(",", ":"))):
            done = _run("claude", broken, payload)
            assert (done.returncode, done.stdout) == (0, "")
            # An exit of 2 would refuse the call, and with it every call of every session.
            assert _run("claude", empty, payload).returncode == 1
            assert _run("claude", conflicted, payload).returncode == 1


@posix
@pytest.mark.records
def test_antigravity_refuses_the_call_where_the_wrapper_is_missing(tmp_path: Path) -> None:
    subprocess.run(["git", "init", "--quiet", str(tmp_path)], check=True)
    call = json.dumps(_shell("antigravity", f"{RUNS} begin"))
    assert _refused("antigravity", tmp_path, call)


@posix
def test_the_driver_does_nothing_for_a_command_the_guard_did_not_vet(
    tool: SimpleNamespace, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = tmp_path / "feedback"
    assert tool.qa.main(["begin", "03"]) == 1
    assert "did not vet" in capsys.readouterr().out
    assert not root.exists(), "an unvetted command wrote something"
    # A vetted command runs once, and only as it was vetted.
    vetted = shlex.split(f"{RUNS} finish qa-20261221-143000")[4:]
    tool.guard.decide("claude", _shell("claude", f"{RUNS} finish qa-20261221-143000"))
    assert tool.qa.main(["finish", "qa-20261221-143001"]) == 1
    assert "did not vet" in capsys.readouterr().out
    assert tool.qa.main(vetted) == 1
    assert "No run qa-20261221-143000" in capsys.readouterr().out
    assert tool.qa.main(vetted) == 1
    assert "did not vet" in capsys.readouterr().out
    # A mark too old to be this command's is none.
    tool.guard.decide("claude", _shell("claude", f"{RUNS} finish qa-20261221-143000"))
    mark = tool.guard.mark(vetted)
    then = mark.stat().st_mtime - 2 * tool.qa.MARK_LASTS_S
    os.utime(mark, (then, then))
    assert tool.qa.main(vetted) == 1
    assert "did not vet" in capsys.readouterr().out


def _git(root: Path, *arguments: str) -> None:
    who = ("-c", "user.name=t", "-c", "user.email=t@example.org", "-c", "commit.gpgsign=false")
    subprocess.run(["git", "-C", str(root), *who, *arguments], check=True, capture_output=True)


def test_the_fingerprint_names_each_path_whose_content_changed_during_a_run(
    tool: SimpleNamespace, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tmp_path / "repository"
    root.mkdir()
    _git(root, "init", "--quiet")
    for name in ("kept", "dirty", "gone"):
        (root / name).write_text("first")
    (root / ".gitignore").write_text("ignored\n")
    _git(root, "add", ".")
    _git(root, "commit", "--quiet", "--message", "first")
    monkeypatch.setattr(tool.qa, "REPOSITORY", root)
    (root / "dirty").write_text("second")
    (root / "new one").write_text("first")
    before = tool.qa.tree()
    (root / "ignored").write_text("x")
    assert tool.qa.changed(before, tool.qa.tree()) == []
    # A file already changed, or untracked, before the run keeps its status when it changes again.
    (root / "dirty").write_text("third")
    (root / "new one").write_text("second")
    (root / "gone").unlink()
    (root / ".claude").mkdir()
    (root / ".claude" / "settings.local.json").write_text("{}")
    assert tool.qa.changed(before, tool.qa.tree()) == [
        ".claude/settings.local.json",
        "dirty",
        "gone",
        "new one",
    ]
    _git(root, "commit", "--quiet", "--all", "--message", "second")
    assert "HEAD" in tool.qa.changed(before, tool.qa.tree())


def _opened(tool: SimpleNamespace, tree: dict[str, str]) -> Path:
    folder = tool.guard.feedback() / "qa-20261221-143000"
    walked = ["01-open-and-orient", "03-region-and-mesh"]
    for name in walked:
        (folder / name).mkdir(parents=True)
    about = {"branch": "b", "started": "now", "scenarios": walked, "tree": tree}
    tool.qa.write(folder / "run.json", about)
    return Path(folder)


def _grade(tool: SimpleNamespace, scenario: str, functional: str, look: str) -> str:
    options = ["--functional", functional, "--physical", "PASS", "--look", look]
    arguments = ["grade", "qa-20261221-143000", scenario, *options, "--note", "a note"]
    parsed = tool.qa.parser().parse_args(arguments)
    return str(parsed.does(parsed))


def _finish(tool: SimpleNamespace) -> dict[str, Any]:
    parsed = tool.qa.parser().parse_args(["finish", "qa-20261221-143000"])
    parsed.does(parsed)
    folder = tool.guard.feedback() / "qa-20261221-143000"
    return dict(tool.qa.load(folder / "summary.json"))


def test_a_run_never_passes_with_a_changed_tree_a_logged_error_or_a_scenario_not_graded(
    tool: SimpleNamespace, monkeypatch: pytest.MonkeyPatch
) -> None:
    same = {"HEAD": "0" * 40}
    monkeypatch.setattr(tool.qa, "tree", lambda: same)
    folder = _opened(tool, same)
    assert _grade(tool, "01", "PASS", "WARN").endswith("WARN")
    ungraded = _finish(tool)
    assert ungraded["status"] == "NOT GRADED"
    assert [each["status"] for each in ungraded["scenarios"]] == ["WARN", "NOT GRADED"]
    (folder / "summary.json").unlink()
    tool.qa.write(folder / "03-region-and-mesh" / "problems.json", ["500 from /api/x"])
    with pytest.raises(tool.qa.RefusedError, match="500 from /api/x"):
        _grade(tool, "03", "PASS", "PASS")
    assert _grade(tool, "03", "FAIL", "PASS").endswith("FAIL")
    assert _finish(tool)["status"] == "FAIL"
    (folder / "summary.json").unlink()
    (folder / "03-region-and-mesh" / "problems.json").unlink()
    _grade(tool, "03", "PASS", "PASS")
    assert _finish(tool)["status"] == "WARN"
    # An error that comes after the grade, as when the workbench dies before `stop`.
    (folder / "summary.json").unlink()
    tool.qa.write(folder / "03-region-and-mesh" / "problems.json", ["page error: late"])
    assert _finish(tool)["scenarios"][1]["functional"] == "FAIL"
    (folder / "03-region-and-mesh" / "problems.json").unlink()
    (folder / "summary.json").unlink()
    monkeypatch.setattr(tool.qa, "tree", lambda: {**same, "src/x.py": "?? 1"})
    changed = _finish(tool)
    assert (changed["status"], changed["tree_changes"]) == ("FAIL", ["src/x.py"])
    assert "`src/x.py`" in (folder / "SUMMARY.md").read_text(encoding="utf-8")


def test_a_server_error_or_a_logged_error_is_a_problem_and_a_refusal_is_not(
    tool: SimpleNamespace, tmp_path: Path
) -> None:
    page = SimpleNamespace(set_default_timeout=lambda _: None, on=lambda *_: None)
    session = tool.session.Session(tmp_path, page)
    for status in (200, 422, 500):
        url = "http://127.0.0.1:1/api/write/x?token=secret"
        session._response(SimpleNamespace(status=status, url=url))
    for text in ("Failed to load resource: the server responded 422", "x is undefined"):
        session._console(SimpleNamespace(type="error", text=text))
    session._console(SimpleNamespace(type="warning", text="slow"))
    assert tool.qa.problems(tmp_path) == [
        "500 from /api/write/x",
        "console error: x is undefined",
    ]


def test_a_workbench_that_died_is_a_problem_once_and_one_that_was_quit_is_not(
    tool: SimpleNamespace, tmp_path: Path
) -> None:
    page = SimpleNamespace(set_default_timeout=lambda _: None, on=lambda *_: None)
    for exit_code, told in ((None, []), (0, []), (-9, ["the workbench ended by itself, exit -9"])):
        folder = tmp_path / str(exit_code)
        folder.mkdir()
        server = SimpleNamespace(poll=lambda code=exit_code: code)
        session = tool.session.Session(folder, page, server)
        session.ended()
        session.ended()
        assert tool.qa.problems(folder) == told


def test_every_write_that_runs_code_is_one_the_agents_browser_refuses(
    tool: SimpleNamespace,
) -> None:
    def refused(plugin: str, name: str) -> bool:
        return tool.session.CODE.search(f"http://127.0.0.1:1/api/write/{plugin}/{name}") is not None

    opened = Opened(Workbench(""))
    assert all(refused(console.NAME, name) for name in console.ConsoleSide(opened).writes())
    assert "notebook" in analysis.AnalysisSide(opened).writes()
    assert refused("analysis", "notebook")
    assert not refused("analysis", "set")


def test_a_folder_whose_filling_was_cut_off_is_never_taken_for_a_whole_one(
    tool: SimpleNamespace, tmp_path: Path
) -> None:
    def cut_off(made: Path) -> None:
        made.mkdir()
        (made / "half").write_text("x")
        raise tool.qa.RefusedError("cut off")

    def filled(made: Path) -> None:
        made.mkdir()
        (made / "all").write_text("x")

    with pytest.raises(tool.qa.RefusedError):
        tool.qa.whole(tmp_path / "project", cut_off)
    assert not (tmp_path / "project").exists()
    tool.qa.whole(tmp_path / "project", filled)
    assert sorted(path.name for path in tmp_path.rglob("*")) == ["all", "project"]


@posix
def test_a_session_that_never_came_up_is_ended_and_another_program_under_its_id_is_not(
    tool: SimpleNamespace, tmp_path: Path
) -> None:
    waits = [sys.executable, "-c", "import sys; sys.stdin.read()"]
    with subprocess.Popen(waits, stdin=subprocess.PIPE, start_new_session=True) as holder:
        kept = tmp_path / "holder.json"
        started = process_started(holder.pid)
        tool.qa.write(kept, {"pid": holder.pid, "started": "another"})
        assert tool.qa.end(tmp_path) is False
        assert holder.poll() is None, "a process that is not the session's was ended"
        tool.qa.write(kept, {"pid": holder.pid, "started": started})
        assert tool.qa.end(tmp_path) is True
        assert holder.wait(10) != 0
    assert not kept.exists()


@pytest.mark.records
def test_every_page_verb_of_the_driver_is_one_the_session_answers_with_the_same_arguments(
    tool: SimpleNamespace,
) -> None:
    verbs = next(
        action.choices for action in tool.qa.parser()._actions if isinstance(action.choices, dict)
    )
    pages = {
        name: {action.dest for action in one._actions} - {"help", "run", "scenario"}
        for name, one in verbs.items()
        if one.get_default("does") is tool.qa.page
    }
    assert len(pages) >= 15
    for name, given in pages.items():
        inspect.signature(getattr(tool.session.Session, name)).bind(None, **dict.fromkeys(given))
    told = (TOOL / "agent.md").read_text(encoding="utf-8")
    assert [name for name in verbs if f"`{name}" not in told] == []


@pytest.mark.records
def test_both_homes_hold_the_agent_without_a_writing_tool_and_point_to_one_source() -> None:
    claude, antigravity = (_header(AGENTS[home]) for home in HOMES)
    assert claude["tools"] == "Read, Grep, Glob, Bash"
    assert antigravity["tools"] == ["read_file", "run_command", "send_message"]
    assert (claude["name"], claude["description"]) == (
        antigravity["name"],
        antigravity["description"],
    )
    pointers = {
        "agent.md": list(AGENTS.values()),
        "run.md": [REPOSITORY / home / "skills/np-qa/SKILL.md" for home in (".claude", ".agents")],
        "triage.md": [
            REPOSITORY / home / "skills/np-triage/SKILL.md" for home in (".claude", ".agents")
        ],
    }
    for source, homes in pointers.items():
        assert (TOOL / source).is_file()
        for home in homes:
            said = home.read_text(encoding="utf-8")
            assert f"Read `tools/qa-agent/{source}` in full" in said, home


@pytest.mark.records
def test_each_scenario_opens_a_fixture_state_or_an_example_case_that_exists() -> None:
    found = sorted((TOOL / "scenarios").glob("*.md"))
    assert [path.name[:2] for path in found] == ["01", "02", "03", "04", "05", "06"]
    for path in found:
        header = _header(path)
        assert header["title"]
        if "case" in header:
            assert (REPOSITORY / header["case"]).is_file(), path.name
        else:
            assert set(header["states"]) <= {*STATES, SOLVED}, path.name
