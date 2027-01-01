"""The workbench follows a project's files, no browser: another process's change is named once."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import pytest
import yaml

from nanopnp.api.project import ProjectError
from nanopnp.core.errors import InvalidValueError, Refusal, refusal_of
from nanopnp.gui.web import builds
from nanopnp.gui.web import study as study_logic
from nanopnp.gui.web.continuum import ContinuumModel
from nanopnp.gui.web.study import StudyModel
from nanopnp.gui.web.study import plans as study_plans
from nanopnp.gui.workbench import follow
from nanopnp.gui.workbench.follow import STORE_FOLLOW_S, TOPICS_OF, Follow
from nanopnp.gui.workbench.interface import Context
from nanopnp.gui.workbench.states import SOLVED
from nanopnp.gui.workbench.suites import analysis, continuum, meso, molecular, physics, study
from nanopnp.gui.workbench.suites.analysis import AnalysisSide
from nanopnp.gui.workbench.suites.meso import MesoSide
from nanopnp.io.artefact import SWEEP_SCHEMA
from nanopnp.io.project import PROJECT_FILENAME, ItemKind, read_project
from nanopnp.io.results import RESULTS_FILENAME, Cut, ResultsFile, write_results
from nanopnp.io.store import Store
from nanopnp.post.fields import FIELDS_FILENAME
from tests.gui.gui_named import Named
from tests.gui.gui_server import fixture_project
from tests.tier1.gui.test_gui_history import (
    BIAS,
    EDITS,
    NAME,
    TEMPERATURE,
    Bench,
    Call,
    booted,
)

__all__ = ["booted"]

_BOUND_S = 120.0


@pytest.fixture
def bench(booted: Path, tmp_path: Path) -> Bench:
    # A copy of the booted project, followed from its first catch-up, which takes it as it is.
    shutil.copytree(booted.parent, tmp_path / "copy")
    bench = Bench(tmp_path / "copy" / booted.name)
    assert bench.opened.follow.catch_up(bench.opened) == ()
    return bench


def _elsewhere(root: Path, code: str) -> None:
    # Another process changes the project through the library, as a script or the console does.
    script = f"from nanopnp import Project\nproject = Project.open({str(root)!r})\n{code}\n"
    subprocess.run([sys.executable, "-c", script], check=True, timeout=_BOUND_S)


def _served(bench: Bench, call: Call, during: Callable[[], None] | None = None) -> tuple[str, ...]:
    # A write as the server serves it: the catch-up, the recorded handler, then the settle.
    # Returns what the catch-up named.
    follow = bench.opened.follow
    history = bench.opened.history()
    assert history is not None
    with follow.lock:
        caught = follow.catch_up(bench.opened)
        context = bench.context()
        with history.recording(context, {}):
            call(context)
            if during is not None:
                during()
        follow.settle(bench.opened, context.topics)
    return caught


def _items(bench: Bench, kind: str) -> list[str]:
    listed = bench.frame.project(bench.context())
    assert isinstance(listed, dict)
    return [item["name"] for item in listed["items"][kind]]


def _changed(bench: Bench, item: str) -> dict[str, str]:
    found = bench.frame.changes(bench.context())
    assert isinstance(found, list)
    rows = next((each["changes"] for each in found if each["item"] == item), [])
    return {row["path"]: row["value"] for row in rows}


def test_ver115_c_a_value_another_process_sets_is_named_and_read(bench: Bench) -> None:
    before = _changed(bench, f"study/{NAME}")
    _elsewhere(bench.root, f"project.studies.set_value({NAME!r}, {BIAS!r}, -0.075)")
    caught = bench.opened.follow.catch_up(bench.opened)
    assert set(TOPICS_OF["study"]) <= set(caught)
    after = _changed(bench, f"study/{NAME}")
    assert after.get(BIAS) != before.get(BIAS)
    assert "75" in after[BIAS]
    assert bench.opened.follow.catch_up(bench.opened) == ()


def test_ver115_c_a_model_another_process_adds_and_removes_is_listed_then_gone(
    bench: Bench,
) -> None:
    _elsewhere(bench.root, "project.models.new('continuum', 'spare')")
    caught = bench.opened.follow.catch_up(bench.opened)
    assert set(TOPICS_OF["continuum"]) | set(TOPICS_OF["project"]) <= set(caught)
    assert "spare" in _items(bench, "continuum")
    model = ContinuumModel(bench.project, "spare", bench.opened.bench.queue)
    model._held.refusal = ("region", Refusal("InvalidValueError", "Refused.", (), None, 3))
    assert any(p.item == "continuum/spare" for p in builds.refusals(bench.project))

    _elsewhere(bench.root, "project.models.delete('continuum', 'spare')")
    caught = bench.opened.follow.catch_up(bench.opened)
    assert set(TOPICS_OF["continuum"]) <= set(caught)
    assert "spare" not in _items(bench, "continuum")
    # Its held build is forgotten, as an undo that removes it forgets it.
    assert not any(p.item == "continuum/spare" for p in builds.refusals(bench.project))


def test_ver126_h_a_model_and_a_study_another_program_removed_leave_nothing_held(
    bench: Bench,
) -> None:
    named = Named(bench.opened)
    _elsewhere(
        bench.root,
        f"project.models.new('physics', 'spare')\nproject.studies.clone('{NAME}', 'twin')",
    )
    bench.opened.follow.catch_up(bench.opened)
    items: tuple[tuple[ItemKind, str], ...] = (("physics", "spare"), ("study", "twin"))
    for kind, name in items:
        assert named.fill(bench.root, kind, name)
        bench.project.path(kind, name).unlink()
        bench.opened.follow.catch_up(bench.opened)
        assert named.held(bench.root, kind, name) == set(), name


def test_ver115_d_a_model_another_program_changes_or_removes_during_a_write_is_forgotten(
    bench: Bench,
) -> None:
    # The write's end took the files, so that no catch-up found them: a refused build stayed
    # refused, and a removed model's build stayed held.
    _elsewhere(bench.root, "project.models.new('physics', 'spare')")
    bench.opened.follow.catch_up(bench.opened)
    named = Named(bench.opened)
    assert named.fill(bench.root, "physics", "spare")
    held = builds._Held(refusal=("region", refusal_of(InvalidValueError("no"))))
    builds._MODELS[bench.root, "physics", NAME] = held
    history = bench.opened.history()
    assert history is not None
    other = bench.project.path("physics", NAME)

    def during() -> None:
        _rewrite(other, "")
        bench.project.path("physics", "spare").unlink()

    # The write itself changes a third model of the kind.
    bench.project.models.new("physics", "third")
    bench.opened.follow.catch_up(bench.opened)
    write = bench.set("physics", "electrolyte", "physics/third", field=TEMPERATURE, value=305)
    try:
        assert _served(bench, write, during) == ()
        assert held.refusal is None and builds._MODELS[bench.root, "physics", NAME] is held
        assert named.held(bench.root, "physics", "spare") == set()
        assert history.next_undo() is not None
    finally:
        builds._MODELS.pop((bench.root, "physics", NAME), None)


def test_ver115_d_a_rename_brings_the_models_refusal_along(bench: Bench) -> None:
    # The end of the write forgets what is held of a file it finds changed, and a rename adds one.
    bench.project.models.new("physics", "spare")
    bench.opened.follow.catch_up(bench.opened)
    refusal = ("region", refusal_of(InvalidValueError("no")))
    builds._MODELS[bench.root, "physics", "spare"] = builds._Held(refusal=refusal)
    try:
        rename = bench.frame.rename_model
        _served(bench, lambda c: rename(c, "physics/spare", "again", str(bench.root)))
        assert builds._MODELS[bench.root, "physics", "again"].refusal == refusal
    finally:
        for name in ("spare", "again"):
            builds._MODELS.pop((bench.root, "physics", name), None)


def _rewrite(path: Path, text: str) -> None:
    # A path rewritten, its time moved by 2 s, or added with ``text``.
    if path.is_file():
        path.write_bytes(path.read_bytes() + b"\n")
        moved = path.stat().st_mtime + 2.0
        os.utime(path, (moved, moved))
    elif path.is_dir():
        moved = path.stat().st_mtime + 2.0
        os.utime(path, (moved, moved))
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


PATHS: dict[str, tuple[str, str]] = {
    "project": (PROJECT_FILENAME, ""),
    "results": (RESULTS_FILENAME, ""),
    "physics": (f"models/physics/{NAME}.yaml", ""),
    "plugin": ("plugins/notes/note/first.yaml", "text: a note\n"),
    "sweep-file": (f"sweeps/{NAME}.sweep.yaml", "axes: []\n"),
    "input": ("inputs/measured.csv", "V,I\n0,0\n"),
    "run": (f"runs/{NAME}/elsewhere/run.json", "{}\n"),
    "sweep": ("sweeps/elsewhere/plan.json", "{}\n"),
    "request": ("agent/requests/0123456789abcdef.json", "{}\n"),
}


@pytest.mark.parametrize("under_way", ["inputs/.big.dcd.41.0a1b2c3d.partial", "run"])
def test_ver115_c_a_copy_under_way_is_named_only_once_it_has_its_name(
    bench: Bench, under_way: str
) -> None:
    """A long copy of an input stands under a hidden name until it is whole."""
    kind = "run" if under_way == "run" else "input"
    if kind == "run":
        copy = bench.root / f"runs/{NAME}/.elsewhere.41.0a1b2c3d.partial"
        copy.mkdir(parents=True)
        (copy / "run.json").write_text("{}\n", encoding="utf-8")
    else:
        copy = bench.root / under_way
        copy.write_bytes(b"half a file")
    follow = bench.opened.follow
    named = set(TOPICS_OF[kind])
    assert not named & set(follow.catch_up(bench.opened))
    copy.rename(copy.with_name("elsewhere" if kind == "run" else "big.dcd"))
    assert named <= set(follow.catch_up(bench.opened))


def test_ver145_e_what_says_that_a_request_was_shown_or_answered_is_named_by_nothing(
    bench: Bench,
) -> None:
    # A page's read writes the first, and would bring on the next read for ever.
    folder = bench.root / "agent/requests"
    folder.mkdir(parents=True)
    bench.opened.follow.catch_up(bench.opened)
    for part in ("shown", "answer"):
        (folder / f"0123456789abcdef.{part}.json").write_text("{}\n", encoding="utf-8")
    assert bench.opened.follow.catch_up(bench.opened) == ()


@pytest.mark.parametrize("kind", PATHS)
def test_ver115_c_each_kind_of_path_rewritten_or_added_is_named_with_its_topics(
    bench: Bench, kind: str
) -> None:
    if kind == "results" and not (bench.root / RESULTS_FILENAME).is_file():
        write_results(bench.root, ResultsFile())
        assert bench.opened.follow.catch_up(bench.opened) == tuple(TOPICS_OF["results"])
    place, text = PATHS[kind]
    _rewrite(bench.root / place, text)
    assert set(bench.opened.follow.catch_up(bench.opened)) == set(TOPICS_OF[kind])
    assert bench.opened.follow.catch_up(bench.opened) == ()


@pytest.mark.parametrize("inside", [True, False])
def test_ver123_k_a_linked_csv_written_again_names_studys_topic_wherever_it_lies(
    bench: Bench, tmp_path: Path, inside: bool
) -> None:
    csv = bench.root / "inputs" / "points.csv" if inside else tmp_path / "far.csv"
    csv.parent.mkdir(parents=True, exist_ok=True)
    csv.write_text("boundary_conditions.bias_V\n0.05\n", encoding="utf-8")
    sweep = {
        "schema": SWEEP_SCHEMA,
        "name": NAME,
        "base": f"../studies/{NAME}.yaml",
        "axes": [{"name": "steps", "csv": "../inputs/points.csv" if inside else str(csv)}],
    }
    (bench.root / "sweeps").mkdir(exist_ok=True)
    (bench.root / f"sweeps/{NAME}.sweep.yaml").write_text(yaml.safe_dump(sweep), encoding="utf-8")
    follow = bench.opened.follow
    follow.catch_up(bench.opened)
    assert follow.catch_up(bench.opened) == ()
    _rewrite(csv, "")
    assert set(follow.catch_up(bench.opened)) == set(TOPICS_OF["points"])
    assert TOPICS_OF["sweep-file"][0] in TOPICS_OF["points"]
    # Gone, it is named once more.
    csv.unlink()
    assert set(follow.catch_up(bench.opened)) == set(TOPICS_OF["points"])


@pytest.mark.parametrize("edit", EDITS)
def test_ver115_d_a_served_write_is_named_by_no_later_catch_up(bench: Bench, edit: str) -> None:
    prepare, make = EDITS[edit]
    if prepare is not None:
        prepare(bench)
    _served(bench, make(bench))
    assert bench.opened.follow.catch_up(bench.opened) == ()


def test_ver115_d_a_change_made_before_a_write_is_named_once_by_its_catch_up(
    bench: Bench,
) -> None:
    _elsewhere(bench.root, f"project.studies.set_value({NAME!r}, {BIAS!r}, -0.075)")
    write = bench.set("physics", "electrolyte", f"physics/{NAME}", field=TEMPERATURE, value=310)
    caught = _served(bench, write)
    assert set(TOPICS_OF["study"]) <= set(caught)
    assert bench.opened.follow.catch_up(bench.opened) == ()
    # The step holds the write alone: its undo leaves the value set outside.
    step = bench.opened.history().next_undo()  # type: ignore[union-attr]
    assert step is not None
    assert all("studies" not in path.as_posix() for path in step.files)


def test_ver115_d_a_change_made_while_a_write_runs_is_named_by_the_next_catch_up(
    bench: Bench,
) -> None:
    write = bench.set("physics", "electrolyte", f"physics/{NAME}", field=TEMPERATURE, value=310)
    _served(
        bench, write, during=lambda: _elsewhere(bench.root, "project.models.new('continuum', 'x')")
    )
    caught = bench.opened.follow.catch_up(bench.opened)
    assert set(TOPICS_OF["continuum"]) | set(TOPICS_OF["project"]) <= set(caught)
    assert "x" in bench.project.items("continuum")


def test_ver115_d_a_change_a_write_takes_in_is_named_by_the_next_catch_up(bench: Bench) -> None:
    # The write reads the project again and saves both changes; taken silently, the page would
    # never show the other program's.
    write = bench.set("physics", "electrolyte", f"physics/{NAME}", field=TEMPERATURE, value=310)

    def late(context: Context) -> object:
        _elsewhere(bench.root, "project.models.new('continuum', 'x')")
        return write(context)

    _served(bench, late)
    assert "x" in bench.project.items("continuum")
    caught = bench.opened.follow.catch_up(bench.opened)
    assert set(TOPICS_OF["continuum"]) | set(TOPICS_OF["project"]) <= set(caught)
    assert bench.opened.follow.catch_up(bench.opened) == ()


def test_ver115_c_a_project_file_that_stops_reading_is_a_problem_until_it_reads(
    bench: Bench,
) -> None:
    # The slip was only logged, and the page's next save replaced the file.
    path = bench.root / PROJECT_FILENAME
    good = path.read_bytes()
    path.write_bytes(good + b"open: [\n")
    assert set(TOPICS_OF["project"]) <= set(bench.opened.follow.catch_up(bench.opened))
    problems = bench.frame.problems(bench.context())
    assert isinstance(problems, list)
    assert any(p["item"] is None and PROJECT_FILENAME in p["message"] for p in problems)
    layout = bench.project.window.workspace.model_dump(mode="json")
    with pytest.raises(ProjectError):
        _served(bench, lambda c: bench.frame.save_workspace(c, layout, root=str(bench.root)))
    assert path.read_bytes() == good + b"open: [\n"
    path.write_bytes(good + b"\n")
    assert set(TOPICS_OF["project"]) <= set(bench.opened.follow.catch_up(bench.opened))
    problems = bench.frame.problems(bench.context())
    assert isinstance(problems, list)
    assert all(p["item"] is not None for p in problems)


def test_ver115_e_an_item_another_process_added_stays_in_the_servers_next_index(
    bench: Bench,
) -> None:
    _elsewhere(bench.root, "project.models.new('physics', 'added')")
    bench.opened.follow.catch_up(bench.opened)
    assert "added" in bench.project.items("physics")
    _served(bench, lambda c: bench.frame.new_model(c, "continuum", "spare", root=str(bench.root)))
    index = read_project(bench.root)
    assert "added" in index.names("physics")
    assert "spare" in index.names("continuum")


@pytest.fixture(scope="module")
def solved(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return fixture_project(tmp_path_factory, SOLVED)


def test_ver115_d_a_read_that_writes_the_defaults_and_fields_is_named_by_none(
    solved: Path, tmp_path: Path
) -> None:
    root = tmp_path / "solved"
    shutil.copytree(solved, root)
    (root / RESULTS_FILENAME).unlink(missing_ok=True)
    runs = sorted(path.parent for path in root.glob("runs/*/*/run.json"))
    for run in runs:
        (run / FIELDS_FILENAME).unlink(missing_ok=True)
    bench = Bench(root, SOLVED)
    follow = bench.opened.follow
    assert follow.catch_up(bench.opened) == ()
    analysis = AnalysisSide(bench.opened)
    with follow.reading(bench.opened):
        analysis.tree(Context(project=bench.opened.project))
    assert (root / RESULTS_FILENAME).is_file()
    results = bench.project.results.read()
    group = next(each.id for each in results.plot_groups if each.data == "shown")
    with follow.reading(bench.opened):
        analysis.map(Context(project=bench.opened.project), group)
    assert any((run / FIELDS_FILENAME).is_file() for run in runs)
    assert follow.catch_up(bench.opened) == ()
    assert follow.poll(bench.opened) == ()


@pytest.mark.parametrize("then_written", [False, True])
def test_ver115_d_results_another_process_changes_while_a_read_runs_are_named_after_it(
    solved: Path, tmp_path: Path, then_written: bool
) -> None:
    # Taken as the read's own write, the change was named by no catch-up: the tree of results
    # never showed it. A read that then writes the defaults over it takes the change in.
    root = tmp_path / "solved"
    shutil.copytree(solved, root)
    write_results(root, ResultsFile(defaults_written=not then_written))
    bench = Bench(root, SOLVED)
    follow = bench.opened.follow
    assert follow.catch_up(bench.opened) == ()
    cut = Cut(id="c2", axis="r", at_nm=0.6)
    with follow.reading(bench.opened):
        write_results(root, ResultsFile(cuts=[cut], defaults_written=not then_written))
        assert follow.poll(bench.opened) == ()
        AnalysisSide(bench.opened).tree(Context(project=bench.opened.project))
    held = bench.project.results.read()
    assert held.defaults_written
    assert cut in held.cuts
    assert (len(held.cuts) > 1) == then_written
    assert follow.poll(bench.opened) == tuple(TOPICS_OF["results"])
    assert follow.poll(bench.opened) == ()


def test_ver124_k_a_served_read_looks_at_no_file_it_does_not_write(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A look at every run's record before and after each read took most of a short read's time.
    def refused(_: Path) -> object:
        pytest.fail("the read looked at every followed file")

    monkeypatch.setattr(follow, "_read", refused)
    with bench.opened.follow.reading(bench.opened):
        pass


# -- the store ------------------------------------------------------------------------------------

STORE = ("frame:store",)


class Ticks:
    """A clock a test moves itself."""

    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now


@pytest.fixture(autouse=True)
def _waits_for_the_plan(monkeypatch: pytest.MonkeyPatch) -> None:
    # A read answers without a sweep's plan where it is slow.
    monkeypatch.setattr(study_plans, "WAIT_S", 60.0)


@pytest.fixture
def stored(solved: Path, tmp_path: Path) -> Bench:
    # A copy of the solved project, whose store holds every stage of its study, followed.
    shutil.copytree(solved, tmp_path / "solved")
    bench = Bench(tmp_path / "solved", SOLVED)
    assert bench.opened.follow.catch_up(bench.opened) == ()
    return bench


def _emptied(bench: Bench) -> None:
    # Another object over the project's store, as another program's.
    assert Store(bench.root / "store").evict(keep=frozenset())


def _watched(bench: Bench, on: bool) -> Ticks:
    clock = Ticks()
    opened = bench.opened
    opened.follow = Follow(clock)
    opened.settings = opened.settings.with_user("watch_store_folders", on)
    assert opened.follow.catch_up(opened) == ()
    assert opened.follow.catch_up(opened) == ()
    return clock


def _entries(bench: Bench) -> list[Path]:
    return sorted(
        path for path in (bench.root / "store" / "artefacts").glob("*/*/*") if path.is_dir()
    )


def _aged(folder: Path) -> None:
    # A folder's time moved as a change of it moves it, whatever the file system's step.
    moved = folder.stat().st_mtime + 2.0
    os.utime(folder, (moved, moved))


def test_ver124_f_a_store_another_object_cleaned_is_named_once_and_what_was_kept_of_it_dropped(
    stored: Bench,
) -> None:
    # A forecast kept past the clean-up says that a stage is reused which the run will build.
    opened, side = stored.opened, stored.study
    (name,) = stored.project.items("study")[:1]
    model = StudyModel(stored.project, name)

    def told() -> tuple[tuple[str, ...], dict[str, int]]:
        before = side._shown._preflight(model)
        planned = study_logic.planned(model, 0, opened.cleaned)
        assert not isinstance(before, str) and planned.forecast is not None
        return before.builds, dict(planned.forecast.builds)

    builds, counted = told()
    assert "mesh" not in builds and not counted.get("mesh")
    cleaned = opened.cleaned
    _emptied(stored)
    assert opened.follow.catch_up(opened) == STORE
    assert opened.cleaned == cleaned + 1
    builds, counted = told()
    assert "mesh" in builds and counted["mesh"] > 0
    assert opened.follow.catch_up(opened) == ()


def test_ver124_f_analysis_says_a_solve_removed_after_another_object_cleaned_the_store(
    stored: Bench,
) -> None:
    # A copied run's record names the store it was solved in, which still holds the solve.
    for record in stored.root.glob("runs/*/*/run.json"):
        text = json.loads(record.read_text(encoding="utf-8"))
        assert text["store"]
        text["store"] = str(stored.root / "store")
        record.write_text(json.dumps(text), encoding="utf-8")
    side = AnalysisSide(stored.opened)
    side.tree(stored.context())

    def said() -> list[str]:
        form = side.pane(stored.context(), "analysis/data:shown", "analysis:data")
        return [
            note["title"]
            for section in form["sections"]  # type: ignore[index]
            for note in section["notes"]
        ]

    assert "Solve deleted" not in said()
    stored.opened.follow.catch_up(stored.opened)
    _emptied(stored)
    assert stored.opened.follow.catch_up(stored.opened) == STORE
    assert "Solve deleted" in said()


def test_ver124_f_each_suites_tools_and_scenes_are_read_again_on_the_stores_topic(
    stored: Bench,
) -> None:
    opened = stored.opened
    sides = (
        (stored.molecular, molecular),
        (MesoSide(opened), meso),
        (stored.continuum, continuum),
        (stored.physics, physics),
        (stored.study, study),
        (AnalysisSide(opened), analysis),
    )
    for side, module in sides:
        tools = side.tools(stored.context())
        assert isinstance(tools, list) and tools
        assert all("frame:store" in each["topics"] for each in tools), module.NAME
        assert "frame:store" in module.SCENE_TOPICS, module.NAME
    assert "frame:store" in study.MAP_TOPICS


@pytest.mark.parametrize("watched", [False, True])
def test_ver124_f_the_windows_own_clean_up_is_named_by_no_later_catch_up(
    stored: Bench, watched: bool
) -> None:
    clock = _watched(stored, watched)
    root = str(stored.root)
    held = len(_entries(stored))
    assert _served(stored, lambda c: stored.frame.clean_store(c, everything=True, root=root)) == ()
    assert len(_entries(stored)) < held
    for _ in range(2):
        clock.now += STORE_FOLLOW_S
        assert stored.opened.follow.catch_up(stored.opened) == ()


def test_ver124_f_an_entry_deleted_by_hand_is_named_within_a_pass_and_one_added_is_not(
    stored: Bench,
) -> None:
    clock = _watched(stored, True)
    opened, follow = stored.opened, stored.opened.follow
    entries = _entries(stored)
    entry = entries[0]

    def passed() -> tuple[str, ...]:
        clock.now += STORE_FOLLOW_S
        return follow.catch_up(opened)

    cleaned = opened.cleaned
    added = entry.with_name("f" * 64)
    shutil.copytree(entry, added)
    _aged(entry.parent)
    assert passed() == ()
    shutil.rmtree(added)
    _aged(entry.parent)
    # Before the pass is due, nothing is looked at.
    assert follow.catch_up(opened) == ()
    assert passed() == STORE
    assert opened.cleaned == cleaned + 1
    assert passed() == ()
    shutil.rmtree(entries[-1].parent)
    assert passed() == STORE
    # The mark's clean-up is named by the mark alone.
    assert Store(stored.root / "store").evict(keep=frozenset(each.name for each in entries[1:]))
    assert follow.catch_up(opened) == STORE
    assert passed() == ()
    shutil.rmtree(stored.root / "store" / "artefacts")
    assert passed() == STORE
    assert passed() == ()


def test_ver124_f_an_entry_deleted_by_hand_is_not_named_where_the_setting_is_off(
    stored: Bench,
) -> None:
    clock = _watched(stored, False)
    shutil.rmtree(_entries(stored)[0].parent)
    clock.now += STORE_FOLLOW_S
    assert stored.opened.follow.catch_up(stored.opened) == ()
