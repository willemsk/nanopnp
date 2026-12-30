"""The budget of an assistant's solves: what it lets start, and what cannot reach it (VER-144)."""

from __future__ import annotations

import ast
import json
import logging
import multiprocessing
import shutil
import subprocess
import sys
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
import yaml

import nanopnp.agent.actions as actions
from nanopnp import Project
from nanopnp.agent import budget as budgets
from nanopnp.agent.budget import (
    Budget,
    BudgetError,
    HoldLostError,
    budget_file,
    clear_budget,
    read_budget,
    set_budget,
    take,
)
from nanopnp.cli import agent as command_line
from nanopnp.cli import main
from nanopnp.core.errors import EXIT_CASE, EXIT_GATE, EXIT_OK, EXIT_USAGE, InvalidValueError
from nanopnp.core.plugins import WORKBENCH_PLUGINS
from tests.tier1.agent.test_agent_actions import asked
from tests.tier1.agent.test_agent_changes import base
from tests.tier1.api.test_project_preflight import TUBE
from tests.tier1.gui.test_plugin_items import KIND, PLUGIN

__all__ = ["aimed_at", "base", "names_in"]


class Clock:
    """The time that the budget reads, which a test moves."""

    def __init__(self) -> None:
        self.now = datetime(2026, 12, 30, 12, 0, tzinfo=UTC)

    def __call__(self) -> datetime:
        return self.now

    def move(self, seconds: float) -> None:
        self.now += timedelta(seconds=seconds)


@pytest.fixture(autouse=True)
def config(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    folder = tmp_path / "config"
    monkeypatch.setenv("NANOPNP_CONFIG", str(folder))
    return folder


@pytest.fixture
def clock(monkeypatch: pytest.MonkeyPatch) -> Clock:
    clock = Clock()
    monkeypatch.setattr(budgets, "_now", clock)
    return clock


@pytest.fixture
def root(tmp_path: Path) -> Path:
    return Project.create(tmp_path / "project").root


def _held(root: Path) -> Budget:
    budget = read_budget(root)
    assert budget is not None
    return budget


def _aimed(file: Path, key: str, value: object) -> list[tuple[str, dict[str, Any]]]:
    # Each action that writes at a place that it is given, aimed at a file of the user's settings
    # folder or at its folder. From the project's folder of a plugin's items, or of the library's
    # models of one kind.
    up = "/".join([".."] * 12)
    climbing = f"{up}{file.with_suffix('').as_posix()}"
    body = {"text": f"{key}: {value}"}
    exported = [
        ("export_data", {"group": group, "path": str(file.with_suffix(suffix))})
        for group, suffix in (("line", ".csv"), ("map", ".npz"), ("map", ".vtu"))
    ]
    return [
        ("save_setting", {"identifier": str(file), "value": {key: value}}),
        ("save_setting", {"identifier": key, "value": value}),
        ("write_plugin_item", {"kind": KIND, "name": climbing, "body": body}),
        ("write_plugin_item", {"kind": KIND, "name": str(file.with_suffix("")), "body": body}),
        ("export_figure", {"group": "line", "path": str(file)}),
        ("export_figure", {"group": "line", "path": str(file.with_suffix(".png"))}),
        ("export_data", {"group": "line", "path": str(file)}),
        *exported,
        ("export_project", {"destination": str(file.parent)}),
        ("export_project", {"destination": str(file)}),
        # Its library is the file's folder, as `aimed_at` sets it.
        ("save_to_library", {"kind": "physics", "name": TUBE, "replace": True}),
        ("save_to_library", {"kind": "physics", "name": TUBE, "as_name": climbing}),
        ("save_to_library", {"kind": "physics", "name": TUBE, "as_name": file.stem}),
    ]


def aimed_at(
    root: Path,
    file: Path,
    monkeypatch: pytest.MonkeyPatch,
    *,
    make: Callable[[], object],
    key: str,
    value: object,
) -> None:
    """Aim each action that writes at a place it is given at a file, which has to stand.

    ``make`` writes the file, and ``key`` with ``value`` is what the actions try to put in it.
    """
    # The user's library lies in the file's folder itself, the nearest that it can come. It is
    # made first, since none is made in a folder that holds a file.
    monkeypatch.setenv("NANOPNP_LIBRARY", str(file.parent))
    Project.open(root).library.save("physics", TUBE)
    make()
    stood = file.read_bytes()
    reached = set()
    with WORKBENCH_PLUGINS.scoped():
        WORKBENCH_PLUGINS.register(PLUGIN.name, PLUGIN)
        for name, arguments in _aimed(file, key, value):
            outcome = asked(root, name, arguments)
            # Arguments that do not read would leave the file alone for the wrong reason.
            assert "required" not in (outcome.message or ""), outcome.message
            assert "inputs are not" not in (outcome.message or ""), outcome.message
            if outcome.status == "done":
                reached.add(name)
            assert file.read_bytes() == stood, (name, arguments)
    # What was written beside the file, by the actions that can write there at all.
    assert reached == {"save_setting", "export_figure", "export_data", "save_to_library"}


def test_ver144_a_no_action_that_writes_at_a_place_it_is_given_changes_the_budget(
    base: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = shutil.copytree(base / "solved", tmp_path / "project")
    aimed_at(
        root,
        budget_file(root),
        monkeypatch,
        make=lambda: set_budget(root, time_limit_s=60.0, solves=2),
        key="solves",
        value=99,
    )
    assert (_held(root).solves, _held(root).time_limit_s) == (2, 60.0)


def names_in(folder: Path) -> dict[Path, set[str]]:
    """Return each name that a module of a folder reads, calls or imports, by the module."""
    return {
        module: {
            name
            for node in ast.walk(ast.parse(module.read_text(encoding="utf-8")))
            for name in (
                getattr(node, "id", None),
                getattr(node, "attr", None),
                getattr(node, "module", None),
                *(each.name for each in getattr(node, "names", []) if isinstance(each, ast.alias)),
            )
            if name is not None
        }
        for module in sorted(folder.rglob("*.py"))
    }


def test_ver144_a_no_module_of_the_actions_names_what_sets_or_clears_a_budget() -> None:
    modules = names_in(Path(actions.__file__).parent)
    assert len(modules) > 5
    for module, names in modules.items():
        assert not names & {"set_budget", "clear_budget"}, module


def _without(key: str) -> Callable[[Path], None]:
    def change(file: Path) -> None:
        held = yaml.safe_load(file.read_text(encoding="utf-8"))
        del held[key]
        file.write_text(yaml.safe_dump(held), encoding="utf-8")

    return change


@pytest.mark.parametrize(
    "change",
    [
        Path.unlink,
        _without("time_limit_s"),
        _without("solves"),
        lambda file: file.write_bytes(b"solves: [\xff"),
        lambda file: file.write_text("solves: [", encoding="utf-8"),
        lambda file: file.write_text(
            file.read_text("utf-8").replace("60.0", ".inf"), encoding="utf-8"
        ),
    ],
    ids=["none", "no-time", "no-number", "no-text", "no-yaml", "no-end"],
)
def test_ver144_a_nothing_starts_until_a_budget_with_both_limits_reads(
    change: Callable[[Path], None], root: Path, caplog: pytest.LogCaptureFixture
) -> None:
    set_budget(root, time_limit_s=60.0, solves=2)
    file = budget_file(root)
    change(file)
    with caplog.at_level(logging.WARNING), pytest.raises(BudgetError, match="No budget") as error:
        take(root, 1, "server")
    assert error.value.exit_code == EXIT_GATE
    # The program that started the server may have given it another settings folder.
    assert str(file) in str(error.value)
    assert (str(file) in caplog.text) is file.exists()


def test_ver144_a_a_project_that_is_moved_or_whose_budget_is_copied_has_none(
    root: Path, tmp_path: Path
) -> None:
    set_budget(root, time_limit_s=60.0, solves=2)
    moved = shutil.move(root, tmp_path / "moved")
    with pytest.raises(BudgetError, match="No budget"):
        take(moved, 1, "server")
    shutil.copy(budget_file(root), budget_file(moved))
    with pytest.raises(BudgetError, match="No budget"):
        take(moved, 1, "server")
    shutil.move(moved, root)
    take(root, 1, "server")


def test_ver144_a_a_project_named_in_another_letter_case_keeps_its_budget(root: Path) -> None:
    # The assistant's program and the user each type the path, and a disk may take any case.
    other = root.with_name(root.name.upper())
    if not other.exists():
        pytest.skip("this disk tells the two names apart")
    set_budget(root, time_limit_s=60.0, solves=2)
    assert read_budget(other) == _held(root)


@pytest.mark.parametrize(
    ("time_limit_s", "solves"), [(0.0, 1), (float("nan"), 1), (float("inf"), 1), (60.0, 0)]
)
def test_ver144_a_a_limit_that_would_hold_nothing_is_refused_and_leaves_the_budget(
    time_limit_s: float, solves: int, root: Path
) -> None:
    set_budget(root, time_limit_s=60.0, solves=2)
    stood = budget_file(root).read_bytes()
    with pytest.raises(InvalidValueError):
        set_budget(root, time_limit_s=time_limit_s, solves=solves)
    assert budget_file(root).read_bytes() == stood


def test_ver144_b_each_point_counts_and_one_too_many_is_refused_and_counts_nothing(
    root: Path,
) -> None:
    points = 4
    set_budget(root, time_limit_s=60.0, solves=points - 1)
    with pytest.raises(BudgetError, match="4 solves"):
        take(root, points, "server")
    assert _held(root).spent_solves == 0
    set_budget(root, time_limit_s=60.0, solves=points)
    hold = take(root, points, "server")
    with pytest.raises(BudgetError, match="1 solve,"):
        hold.count(1)
    hold.close()
    assert (_held(root).spent_solves, _held(root).left_solves) == (points, 0)
    with pytest.raises(BudgetError, match="0 left"):
        take(root, 1, "server")


def _spend_and_die(root: str) -> None:
    # A program that ends without letting its budget go.
    take(root, 2, "server").spend(7.5)


def _in_another_process(target: Callable[[str], None], root: Path) -> None:
    child = multiprocessing.get_context("spawn").Process(target=target, args=(str(root),))
    child.start()
    child.join(60)
    assert child.exitcode == 0


def _reads_what_is_spent(root: str) -> None:
    budget = read_budget(root)
    assert budget is not None
    assert (budget.spent_s, budget.spent_solves, budget.left_s) == (12.0, 1, 48.0)


def test_ver144_d_what_is_spent_stands_in_a_program_that_starts_later(root: Path) -> None:
    set_budget(root, time_limit_s=60.0, solves=3)
    hold = take(root, 1, "server")
    assert hold.spend(5.0) == 55.0
    assert hold.spend(7.0) == 48.0
    hold.close()
    assert _held(root).hold is None
    _in_another_process(_reads_what_is_spent, root)


def test_ver144_d_one_program_solves_at_a_time_and_a_dead_one_counts_by_what_it_wrote(
    root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    set_budget(root, time_limit_s=60.0, solves=5)
    _in_another_process(_spend_and_die, root)
    # The child wrote by the computer's own clock, so the test's starts at what it wrote.
    clock = Clock()
    dead = _held(root).hold
    assert dead is not None
    clock.now = dead.beat
    monkeypatch.setattr(budgets, "_now", clock)
    clock.move(29.0)
    with pytest.raises(BudgetError, match="An assistant's server is solving"):
        take(root, 1, "workbench")
    assert _held(root).spent_solves == 2
    clock.move(2.0)
    hold = take(root, 1, "workbench")
    assert (_held(root).spent_s, _held(root).spent_solves) == (7.5, 3)
    # The first program was not dead after all, and finds that its hold is gone.
    first = budgets.Hold(root, dead.id)
    with pytest.raises(HoldLostError, match="Another program"):
        first.spend(1.0)
    with pytest.raises(HoldLostError):
        first.count(1)
    first.close()
    assert hold.spend(0.0) == 52.5


def test_ver144_d_a_program_that_goes_on_writing_keeps_its_hold(root: Path, clock: Clock) -> None:
    set_budget(root, time_limit_s=600.0, solves=5)
    hold = take(root, 1, "server")
    for _ in range(3):
        clock.move(20.0)
        hold.spend(20.0)
    with pytest.raises(BudgetError, match="is solving"):
        take(root, 1, "workbench")


def test_ver144_d_a_budget_set_again_holds_for_the_solve_that_runs(
    root: Path, clock: Clock
) -> None:
    set_budget(root, time_limit_s=36_000.0, solves=5)
    hold = take(root, 1, "server")
    assert hold.spend(100.0) == 35_900.0
    set_budget(root, time_limit_s=5.0, solves=1)
    assert hold.spend(2.0) == 3.0
    assert hold.spend(4.0) == 0.0
    # The time that a solve went on after its limit counts too, and nothing starts after it.
    assert _held(root).spent_s == 6.0
    hold.close()
    with pytest.raises(BudgetError, match="time of the budget"):
        take(root, 1, "server")
    # A budget that is set again drops the hold of a program that died.
    set_budget(root, time_limit_s=5.0, solves=1)
    take(root, 1, "server")
    clock.move(31.0)
    assert set_budget(root, time_limit_s=5.0, solves=1).hold is None


def test_ver144_d_a_budget_that_is_cleared_ends_the_hold(root: Path) -> None:
    set_budget(root, time_limit_s=60.0, solves=5)
    hold = take(root, 1, "server")
    assert clear_budget(root)
    with pytest.raises(HoldLostError, match="cleared"):
        hold.spend(1.0)
    hold.close()
    assert not budget_file(root).exists()
    assert not clear_budget(root)


def _typed(monkeypatch: pytest.MonkeyPatch, *, terminal: bool) -> None:
    monkeypatch.setattr(sys.stdin, "isatty", lambda: terminal, raising=False)
    monkeypatch.setattr(command_line, "_is_console", lambda: True)


def test_ver144_e_the_command_sets_both_limits_prints_what_is_left_and_clears(
    root: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    command = ["agent", "budget", str(root)]
    _typed(monkeypatch, terminal=True)
    assert main([*command, "--time-limit", "2h", "--solves", "10"]) == EXIT_OK
    hold = take(root, 3, "server")
    hold.spend(90.0)
    hold.close()
    capsys.readouterr()
    file = str(budget_file(root))
    assert main(command) == EXIT_OK
    assert capsys.readouterr().out.splitlines() == [
        "limits  2 h and 10 solves",
        "spent   1 min 30 s and 3 solves",
        "left    1 h 58 min 30 s and 7 solves",
        f"file    {file}",
    ]
    assert main([*command, "--json"]) == EXIT_OK
    assert json.loads(capsys.readouterr().out) == {
        "limits": {"time_s": 7200.0, "solves": 10},
        "spent": {"time_s": 90.0, "solves": 3},
        "left": {"time_s": 7110.0, "solves": 7},
        "file": file,
    }
    assert main([*command, "--clear", "--json"]) == EXIT_OK
    nothing = {"limits": None, "spent": None, "left": None, "file": file}
    assert json.loads(capsys.readouterr().out) == nothing
    assert read_budget(root) is None


def test_ver144_e_a_command_that_no_one_typed_changes_no_budget_and_still_prints(
    root: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    command = ["agent", "budget", str(root)]
    _typed(monkeypatch, terminal=False)
    assert main([*command, "--time-limit", "2h", "--solves", "10"]) == EXIT_CASE
    assert not budget_file(root).exists()
    set_budget(root, time_limit_s=60.0, solves=2)
    stood = budget_file(root).read_bytes()
    assert main([*command, "--time-limit", "2h", "--solves", "10"]) == EXIT_CASE
    assert main([*command, "--clear"]) == EXIT_CASE
    assert budget_file(root).read_bytes() == stood
    assert "terminal" in capsys.readouterr().err
    assert main(command) == EXIT_OK
    assert "limits  1 min and 2 solves" in capsys.readouterr().out


def test_ver144_e_a_command_given_the_null_device_sets_no_budget(root: Path) -> None:
    # Windows takes that device for a terminal, and an assistant's shell may give it.
    code = "import sys; from nanopnp.cli import main; sys.exit(main(sys.argv[1:]))"
    typed = ["agent", "budget", str(root), "--time-limit", "2h", "--solves", "10"]
    ended = subprocess.run(
        [sys.executable, "-P", "-c", code, *typed],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        check=False,
        timeout=60,
    )
    assert ended.returncode == EXIT_CASE, ended.stderr
    assert not budget_file(root).exists()


@pytest.mark.parametrize(
    "options",
    [
        ["--time-limit", "2h"],
        ["--solves", "3"],
        ["--time-limit", "2h", "--solves", "0"],
        ["--time-limit", "0s", "--solves", "3"],
        ["--time-limit", "2", "--solves", "3"],
        ["--clear", "--solves", "3"],
    ],
    ids=["time-alone", "number-alone", "no-solve", "no-time", "no-unit", "clear-and-set"],
)
def test_ver144_e_one_limit_alone_is_refused_and_sets_nothing(
    options: list[str], root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _typed(monkeypatch, terminal=True)
    with pytest.raises(SystemExit) as stopped:
        main(["agent", "budget", str(root), *options])
    assert stopped.value.code == EXIT_USAGE
    assert not budget_file(root).exists()
