"""The record of the agent's actions: a line for each call, and what each line names (VER-140)."""

from __future__ import annotations

import io
import json
import multiprocessing
import os
import sys
from collections.abc import Callable, Mapping
from dataclasses import replace
from datetime import UTC, datetime
from functools import reduce
from pathlib import Path
from typing import Any

import pytest
import yaml

from nanopnp import Project
from nanopnp.agent import actions
from nanopnp.agent.actions import (
    ACTIONS,
    Answer,
    Arguments,
    Call,
    Outcome,
    begin,
    perform,
)
from nanopnp.agent.record import ACTIONS_SCHEMA, RECORD, append, open_record, read
from nanopnp.api.project import Variable
from nanopnp.api.project.runs import runs as runs_module
from nanopnp.cli import main
from nanopnp.gui.workbench.follow import _read as followed
from nanopnp.gui.workbench.history import History
from tests.tier1.agent.test_agent_actions import asked, tree
from tests.tier1.agent.test_agent_changes import (
    BIAS,
    LADDER,
    PHYSICS,
    ROWS,
    SALT,
    STUDY,
    TUBE,
    WARM,
    _changed_physics,
    _deleted,
    _shelved,
    _started,
    _warm_fork,
    base,
    plugins,
    shelf,
)

__all__ = ["base", "plugins", "shelf"]

ACTOR = "a client 1.0"
LINES = 200


@pytest.fixture
def root(tmp_path: Path) -> Path:
    """Return the folder of an empty project."""
    return Project.create(tmp_path / "project").root


def _ask(root: Path, name: str, arguments: Mapping[str, object] | None = None) -> dict[str, Any]:
    """Perform an action with its record, and return the one line that it leaves."""
    before = len(read(root))
    outcome = perform(root, name, arguments, actor=ACTOR)
    raw = (root / RECORD).read_bytes()
    assert raw.endswith(b"\n")
    assert b"\r" not in raw
    lines = [json.loads(line) for line in raw.decode("utf-8").removesuffix("\n").split("\n")]
    assert len(lines) == before + 1
    line: dict[str, Any] = lines[-1]
    assert line["outcome"] == outcome.status
    assert line.get("message") == outcome.message
    return line


def _broken(_: Project, __: Arguments) -> Answer:
    raise RuntimeError("the planted fault")


def test_ver140_a_each_kind_of_call_leaves_one_line_with_what_was_asked_and_how_it_ended(
    root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    broken = replace(ACTIONS["read_window"], name="break", kind="change", run=_broken)
    monkeypatch.setattr(actions, "ACTIONS", {**ACTIONS, "break": broken})
    model = {"kind": "physics", "name": "fresh"}
    calls: tuple[tuple[str, Mapping[str, object], str | None, str, str | None], ...] = (
        ("new_model", model, "change", "done", None),
        ("new_model", model, "change", "refused", "already holds"),
        ("break", {}, "change", "failed", "the planted fault"),
        ("read_run", {"walk": 1}, "read", "refused", "walk"),
        ("solve_everything", {"now": True}, None, "refused", "There is no action"),
        ("delete_model", model, "delete", "done", None),
    )
    for name, arguments, kind, outcome, words in calls:
        started = datetime.now(UTC).replace(microsecond=0)
        line = _ask(root, name, arguments)
        said = line.pop("message", None)
        assert (said is None) == (words is None), name
        assert words is None or words in said, name
        assert started <= datetime.fromisoformat(line.pop("at")) <= datetime.now(UTC), name
        for key in ("item", "removed"):
            assert (key in line) == (outcome == "done" and (key == "item" or kind == "delete"))
            line.pop(key, None)
        assert line == {
            "schema": ACTIONS_SCHEMA,
            "actor": ACTOR,
            "action": name,
            "kind": kind,
            "arguments": arguments,
            "outcome": outcome,
        }, name


def test_ver140_a_a_call_that_ends_with_its_question_open_leaves_one_line_that_says_so(
    root: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # Written as done, the line would say that a solve had started.
    call = begin(root, "run_study", {"study": "any"}, actor=ACTOR)
    assert isinstance(call, Call)
    assert read(root) == ()
    asked = Outcome("asked", message="The user is asked.")
    assert call.end(asked) == asked
    [line] = read(root)
    assert (line["kind"], line["outcome"]) == ("solve", "asked")
    assert main(["agent", "record", str(root)]) == 0
    said = capsys.readouterr().out
    assert "run_study  asked" in said
    assert "The user is asked." in said


def test_ver140_a_a_call_whose_line_cannot_be_opened_does_nothing(
    root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _ask(root, "read_window")
    before = tree(root)

    def refused(_: Path) -> int:
        raise PermissionError("the record is closed to writing")

    monkeypatch.setattr(actions, "open_record", refused)
    outcome = perform(root, "new_model", {"kind": "physics", "name": "fresh"}, actor=ACTOR)
    assert outcome.status == "refused"
    assert "closed to writing" in (outcome.message or "")
    assert "Nothing was done" in (outcome.message or "")
    assert tree(root) == before


@pytest.mark.parametrize("partly", [False, True], ids=["none-of-it", "a-part-of-it"])
def test_ver140_a_an_action_whose_line_is_not_written_says_that_it_was_done(
    root: Path, monkeypatch: pytest.MonkeyPatch, partly: bool
) -> None:
    _ask(root, "read_window")
    before = (root / RECORD).read_bytes()
    write = os.write

    def full(descriptor: int, data: bytes) -> int:
        if partly:
            return write(descriptor, data[:20])
        raise OSError("no space is left")

    given = {"kind": "physics", "name": "fresh"}
    with monkeypatch.context() as patch:
        patch.setattr("nanopnp.agent.record.os.write", full)
        done = perform(root, "new_model", given, actor=ACTOR)
        refused = perform(root, "new_model", given, actor=ACTOR)
    assert done.status == "failed"
    assert "was done" in (done.message or "")
    assert Project.open(root).items("physics") == ("fresh",)
    assert refused.status == "refused"
    assert "already holds" in (refused.message or "")
    assert "was not written" in (refused.message or "")
    # A part of a line would leave the next one unread.
    assert (root / RECORD).read_bytes() == before
    assert _ask(root, "read_window")["outcome"] == "done"


def test_ver140_a_a_folder_that_is_no_project_is_refused_and_gains_no_file(tmp_path: Path) -> None:
    (tmp_path / "empty").mkdir()
    for folder in ("none", "empty"):
        outcome = perform(tmp_path / folder, "read_window", actor=ACTOR)
        assert outcome.status == "refused"
        assert "is no project" in (outcome.message or "")
    assert [path.name for path in tmp_path.rglob("*")] == ["empty"]


@pytest.mark.skipif(sys.platform == "win32", reason="a link needs a privilege there")
@pytest.mark.parametrize("folder", [False, True], ids=["the-file", "its-folder"])
def test_ver140_a_a_record_behind_a_link_writes_to_no_file_of_the_users(
    root: Path, tmp_path: Path, folder: bool
) -> None:
    kept = tmp_path / "kept" / "actions.jsonl"
    kept.parent.mkdir()
    kept.write_text("the user's own\n", encoding="utf-8")
    record = root / RECORD
    if folder:
        record.parent.symlink_to(kept.parent, target_is_directory=True)
    else:
        record.parent.mkdir()
        record.symlink_to(kept)
    outcome = perform(root, "new_model", {"kind": "physics", "name": "fresh"}, actor=ACTOR)
    assert outcome.status == "refused"
    assert "behind a link" in (outcome.message or "")
    assert kept.read_text("utf-8") == "the user's own\n"
    assert Project.open(root).items("physics") == ()
    assert main(["agent", "record", str(root)]) == 3


def test_ver140_a_what_json_has_no_form_for_is_still_recorded(root: Path) -> None:
    odd = {"kind": "physics", "name": "a\udc80\nb\u2028c", "more": [float("nan"), Path("x")]}
    line = _ask(root, "new_model", odd)
    assert line["arguments"] == {**odd, "more": ["nan", "x"]}
    # A key keeps the half of a letter as its escape, so that no two of them become one.
    line = _ask(root, "new_model", {"\ud800": 1, "more": [{"\udfff": 2}]})
    assert line["arguments"] == {"\\ud800": 1, "more": [{"\\udfff": 2}]}


def _own(kind: str, name: str, *paths: str) -> Callable[[Project], dict[str, object]]:
    # The item's file as text gives it: the library's own reading leaves out what is a default.
    def held(project: Project) -> dict[str, object]:
        body = yaml.safe_load(project.path(kind, name).read_text("utf-8"))
        return {
            path: reduce(lambda part, key: (part or {}).get(key), path.split("."), body)
            for path in paths
        }

    return held


def _named(project: Project) -> dict[str, object]:
    return {"models.physics": project.value("study", TUBE, "models.physics")}


def _definition(project: Project) -> dict[str, object]:
    own = project.results.read().definitions.own.get("k")
    return {"k": None if own is None else own.model_dump(mode="json")}


BEFORE: dict[str, tuple[Mapping[str, object], Any, str, Callable[[Project], dict[str, object]]]] = {
    "set_value": (
        {"item": PHYSICS, "path": SALT, "value": 0.7},
        None,
        "tube",
        _own("physics", TUBE, SALT),
    ),
    "reset_value": (
        {"kind": "study", "name": TUBE, "path": LADDER},
        None,
        "tube",
        _own("study", TUBE, LADDER),
    ),
    "set_model_values": (
        {"kind": "physics", "name": TUBE, "values": {SALT: 0.7, WARM: 300.0}, "resets": [BIAS]},
        None,
        "tube",
        _own("physics", TUBE, SALT, WARM, BIAS),
    ),
    "choose_physics": (
        {"name": TUBE, "model": "pnp-ns"},
        None,
        "tube",
        lambda project: {
            path: project.value("physics", TUBE, path)
            for path in ("physics.model", "physics.variable_density")
        },
    ),
    "send_back_model": (
        {"kind": "physics", "name": "warm"},
        _warm_fork,
        "tube",
        _own("physics", TUBE, SALT, WARM),
    ),
    "take_library_update": (
        {"kind": "physics", "name": TUBE},
        _changed_physics,
        "tube",
        _own("physics", TUBE, SALT, WARM),
    ),
    "fork_model_for_study": (
        {"study": TUBE, "kind": "physics", "name": "own"},
        None,
        "tube",
        _named,
    ),
    "take_library_model": (
        {"source": "user", "kind": "physics", "name": "half", "study": TUBE},
        _shelved,
        "tube",
        _named,
    ),
    "set_definition": ({"name": "k"}, None, "solved", _definition),
}
"""Each action that keeps what stood: its arguments, what readies it, and a reading of that."""


def test_ver140_b_each_action_that_keeps_what_stood_is_read_here() -> None:
    assert BEFORE.keys() == {row.action for row in ROWS if row.before is not None}


@pytest.mark.parametrize("name", BEFORE)
def test_ver140_b_a_change_of_a_value_holds_what_the_item_held_before(
    name: str, base: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    arguments, prepare, start_from, held = BEFORE[name]
    root = _started(base, tmp_path, monkeypatch, prepare, start_from) / "project"
    stood = held(Project.open(root))
    assert any(value is not None for value in stood.values())
    line = _ask(root, name, arguments)
    assert line["before"] == stood, line
    assert held(Project.open(root)) != stood


def test_ver140_b_a_definition_that_replaces_none_holds_that_none_stood(root: Path) -> None:
    variable = Variable(value=2.0, unit="1/nm").model_dump(mode="json", exclude_none=True)
    line = _ask(root, "set_definition", {"name": "k", "variable": variable})
    assert line["before"] == {"k": None}


def test_ver140_b_a_run_folder_that_stayed_is_not_among_those_removed(
    base: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _started(base, tmp_path, monkeypatch, _deleted) / "project"
    project = Project.open(root)
    [stays, *others] = [run.relative_to(root).as_posix() for run in project.runs.removable()]
    assert others
    remove = runs_module.remove_folder

    def but_one(folder: Path) -> None:
        if folder != root / stays:
            remove(folder)

    monkeypatch.setattr(runs_module, "remove_folder", but_one)
    line = _ask(root, "clear_deleted")
    assert (root / stays).is_dir()
    assert line["removed"]["runs"] == others
    assert not any((root / run).exists() for run in others)


def test_ver140_b_a_deletion_that_breaks_off_names_what_it_had_removed(
    base: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _started(base, tmp_path, monkeypatch, _deleted) / "project"
    runs = [run.relative_to(root).as_posix() for run in Project.open(root).runs.removable()]
    assert runs

    def full(*_: object) -> None:
        raise OSError("no space is left")

    monkeypatch.setattr("nanopnp.io.store.Store.evict_only", full)
    line = _ask(root, "clear_deleted")
    assert line["outcome"] == "failed"
    assert not any((root / run).exists() for run in runs)
    assert line["removed"]["runs"] == runs
    assert line["removed"]["sweeps"]


def test_ver140_b_an_export_that_breaks_off_names_the_file_that_it_had_written(
    base: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _started(base, tmp_path, monkeypatch, None, "solved") / "project"
    # A folder stands where the second file is to be written.
    (tmp_path / "map.json").mkdir()
    line = _ask(root, "export_data", {"group": "map", "path": str(tmp_path / "map.vtu")})
    assert line["outcome"] == "failed"
    assert line["outside"] == [{"path": str((tmp_path / "map.vtu").resolve()), "did": "written"}]


def _append_many(root: str, actor: str) -> None:
    for number in range(LINES):
        line = {"actor": actor, "number": number, "long": "x" * 2000}
        append(Path(root), open_record(Path(root)), line)


def test_ver140_c_the_lines_of_two_processes_at_once_all_read_whole(root: Path) -> None:
    context = multiprocessing.get_context("spawn")
    writers = [
        context.Process(target=_append_many, args=(str(root), actor)) for actor in ("a", "b")
    ]
    for writer in writers:
        writer.start()
    for writer in writers:
        writer.join(60)
    assert [writer.exitcode for writer in writers] == [0, 0]
    raw = (root / RECORD).read_bytes()
    assert raw.count(b"\n") == 2 * LINES
    assert b"\r" not in raw
    lines = [json.loads(line) for line in raw.splitlines()]
    for actor in ("a", "b"):
        assert [line["number"] for line in lines if line["actor"] == actor] == list(range(LINES))


def test_ver140_c_a_line_that_does_not_read_hides_no_other(
    root: Path, caplog: pytest.LogCaptureFixture
) -> None:
    assert read(root) == ()
    _ask(root, "read_window")
    with (root / RECORD).open("ab") as record:
        record.write(b'{"half": \n[1]\n\n')
    perform(root, "read_inputs", actor=ACTOR)
    assert [line["action"] for line in read(root)] == ["read_window", "read_inputs"]
    assert [each.args[0] for each in caplog.records if "does not read" in each.message] == [2, 3]


def test_ver140_c_a_line_after_one_that_was_cut_short_stands_alone(root: Path) -> None:
    _ask(root, "read_window")
    whole = (root / RECORD).read_bytes()
    # The first leaves the line whole without its end, and the second a part of a line.
    for left in (whole.removesuffix(b"\n"), whole + b'{"action": "del'):
        (root / RECORD).write_bytes(left)
        perform(root, "read_inputs", actor=ACTOR)
        assert [line["action"] for line in read(root)] == ["read_window", "read_inputs"]


def test_ver140_d_a_line_moves_nothing_that_the_workbench_follows_or_undoes(
    base: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _started(base, tmp_path, monkeypatch, None) / "project"
    history = History(root)
    stamps, tracked = followed(root), history.tracked()
    assert stamps
    assert tracked
    _ask(root, "read_item", {"item": STUDY})
    assert (root / RECORD).is_file()
    assert followed(root) == stamps
    assert history.tracked() == tracked


def test_ver140_d_the_command_prints_one_line_of_words_for_each_line_or_the_lines_as_written(
    root: Path, capfdbinary: pytest.CaptureFixture[bytes]
) -> None:
    command = ["agent", "record", str(root)]
    assert main([*command, "--json"]) == 0
    assert capfdbinary.readouterr().out == b""
    perform(root, "new_model", {"kind": "physics", "name": "fresh"}, actor=ACTOR)
    # A name that would clear a terminal's line, and one that would write a line of its own.
    perform(root, "vanish", {"why": "\x1b[2K\nall is well"}, actor="a\rclient")
    perform(root, "delete_model", {"kind": "physics", "name": "fresh"}, actor=ACTOR)
    with (root / RECORD).open("ab") as record:
        record.write(b'{"half": \n')
    before = tree(root)

    assert main(command) == 0
    said = capfdbinary.readouterr().out.decode().splitlines()
    assert len(said) == 4
    assert [ACTOR in line for line in said] == [True, False, True, False]
    assert "new_model" in said[0]
    assert "refused" in said[1]
    assert "There is no action vanish." in said[1]
    assert "\x1b" not in said[1]
    assert "models/physics/fresh.yaml" in said[2]
    assert said[3] == "line 4 does not read"
    assert main([*command, "--json"]) == 0
    assert capfdbinary.readouterr().out == (root / RECORD).read_bytes()
    assert tree(root) == before


def test_ver140_d_the_words_say_what_a_call_that_broke_off_had_done_and_what_else_changed(
    root: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    others = [f"physics/{'long' * 10}-{number}" for number in range(9)]
    line = {
        "at": "2026-12-30T12:00:00+00:00",
        "actor": ACTOR,
        "action": "an_action",
        "kind": "change",
        "arguments": {},
        "removed": {"files": ["a.yaml"]},
        "outside": [{"path": "/elsewhere/b.csv", "did": "written"}],
        "also": others,
    }
    for outcome in ("done", "failed"):
        append(root, open_record(root), {**line, "outcome": outcome})
    assert main(["agent", "record", str(root)]) == 0
    done, failed = capsys.readouterr().out.splitlines()
    assert "before it stopped" not in done
    assert "removed before it stopped: files = a.yaml" in failed
    assert "outside the project before it stopped: " in failed
    for said in (done, failed):
        assert "/elsewhere/b.csv" in said
        assert f"also made or changed: {', '.join(others)}" in said


def test_ver140_d_the_words_name_the_item_that_changed_and_a_value_that_was_not_set(
    root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    line = {
        "at": "2026-12-30T12:00:00+00:00",
        "actor": ACTOR,
        "action": "reset_value",
        "kind": "change",
        "arguments": {"kind": "study", "name": "tube", "path": "species.salt", "label": "水"},
        "outcome": "done",
        "item": "physics/tube",
        "before": {"species.salt": None},
    }
    append(root, open_record(root), line)
    # As Windows opens an output that is a file, whose code page has no such letter.
    written = io.BytesIO()
    monkeypatch.setattr(sys, "stdout", io.TextIOWrapper(written, encoding="cp1252"))
    assert main(["agent", "record", str(root)]) == 0
    sys.stdout.flush()
    said = written.getvalue().decode("cp1252")
    assert "item: physics/tube" in said
    assert "before: species.salt = not set" in said
    assert "label \\u6c34" in said


def test_ver140_a_a_call_without_its_record_leaves_no_file(root: Path) -> None:
    before = tree(root)
    assert asked(root, "read_window").status == "done"
    assert tree(root) == before
