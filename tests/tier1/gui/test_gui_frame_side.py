"""The frame's Python side on the charged tube, no browser: each project's queue, the kept reads."""

from __future__ import annotations

import asyncio
import importlib.util
import io
import shutil
import threading
from collections.abc import Callable, Mapping
from concurrent.futures import ThreadPoolExecutor
from contextlib import suppress
from pathlib import Path
from typing import Any, cast

import pytest
import yaml

from nanopnp.api.project import Project, ProjectError
from nanopnp.api.solver import Rung, Stage, Started
from nanopnp.core.errors import InvalidValueError, refusal_of
from nanopnp.core.paths import config_root
from nanopnp.gui.run_model import RunModel
from nanopnp.gui.web import builds, theme
from nanopnp.gui.web.continuum import ContinuumModel
from nanopnp.gui.web.fields import FIELDS, term_of
from nanopnp.gui.web.glossary import GLOSSARY
from nanopnp.gui.web.numbers import size_text
from nanopnp.gui.web.queue import Entry, Queue
from nanopnp.gui.web.runs import queue_run
from nanopnp.gui.web.settings import Accent, Settings
from nanopnp.gui.web.study import StudyModel, listed_runs
from nanopnp.gui.web.tree import MarksView
from nanopnp.gui.workbench import frame
from nanopnp.gui.workbench import opened as opened_module
from nanopnp.gui.workbench.events import Events
from nanopnp.gui.workbench.follow import TOPICS_OF
from nanopnp.gui.workbench.frame import FrameSide
from nanopnp.gui.workbench.frame import shown as frame_shown
from nanopnp.gui.workbench.frame.views import ACCENT_HELD
from nanopnp.gui.workbench.history import Holder
from nanopnp.gui.workbench.interface import Context, Upload
from nanopnp.gui.workbench.opened import Opened, pump
from nanopnp.gui.workbench.states import Workbench, boot
from nanopnp.gui.workbench.suites.library import LibrarySide
from nanopnp.gui.workbench.suites.molecular import FETCH_OFF
from nanopnp.io.models import MODEL_KINDS, ModelKind
from nanopnp.io.project import PROJECT_FILENAME, ItemKind
from nanopnp.validation.charged_tube import write_charged_tube
from tests import REPOSITORY
from tests.conftest import write_tube_pdb
from tests.gui.gui_named import Named
from tests.gui.gui_server import run_apart, until
from tests.tier1.structure.test_structure_fetch import databank


def _idle() -> None:
    # An entry's start that runs nothing: the entry stays running until it is set otherwise.
    return None


def _context(opened: Opened) -> Context:
    return Context(project=opened.project)


@pytest.fixture
def opened(tmp_path: Path) -> Opened:
    return Opened(boot("charged-tube", tmp_path / "work"))


def test_ver110_d_each_project_keeps_its_queue_and_solves_at_once_caps_them_together(
    opened: Opened, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A switch that carried one queue over every project, a pump that ticked the open project's
    # alone, or a cap counted per queue would lose or overrun a project's builds.
    first = opened.bench.queue
    root = opened.bench.project.root if opened.bench.project is not None else None
    for label in ("a1", "a2"):
        first.add(label, start=_idle)
    second = Project.create(tmp_path / "second")
    opened.switch(second)
    other = opened.bench.queue
    assert other is not first
    for label in ("b1", "b2"):
        other.add(label, start=_idle)
    other.say("said in the second project")
    assert root is not None
    opened.switch(Project.open(root))
    assert opened.bench.queue is first
    assert opened.queues[second.root] is other
    assert "said in the second project" not in first.log
    assert "said in the second project" in other.log

    opened.settings = opened.settings.with_user("solves_at_once", 3)
    monkeypatch.setattr(opened_module, "PUMP_S", 0.01)
    ticks = 0
    tick = opened.tick

    def counted(limit: int) -> None:
        nonlocal ticks
        ticks += 1
        tick(limit)

    monkeypatch.setattr(opened, "tick", counted)

    async def three() -> None:
        task = asyncio.create_task(pump(opened, Events()))
        while ticks < 3:
            await asyncio.sleep(0.005)
        task.cancel()
        with suppress(asyncio.CancelledError):
            await task

    run_apart(three)
    assert first.running() == 2 and other.running() == 1, "both ticked, three running in all"
    assert first.limit + other.running() == 3 and other.limit + first.running() == 3


def test_ver110_d_a_thread_adding_entries_while_the_queue_ticks_raises_nothing(
    opened: Opened,
) -> None:
    # Writes add entries and hold builds in worker threads while the pump ticks on the loop: an
    # iteration over the queue or the builds held must not see them change under it.
    project = opened.project
    assert project is not None
    queue = opened.bench.queue
    failures: list[BaseException] = []
    names = [f"held-{index}" for index in range(200)]

    def add() -> None:
        try:
            for name in names:
                model = ContinuumModel(project, name, queue)
                builds._MODELS.setdefault((project.root, "continuum", name), builds._Held())
                queue.add(name, start=_idle, poll=model.poll)
        except BaseException as error:
            failures.append(error)

    thread = threading.Thread(target=add)
    thread.start()
    try:
        for _ in range(200):
            queue.limit = 4
            queue.tick()
            builds.refusals(project)
    finally:
        thread.join()
        for name in names:
            builds.move_held(project.root, "continuum", name, None)
    assert failures == []
    assert len(queue.entries) >= 200


def test_ver124_l_reads_of_one_answer_at_once_work_it_out_once(
    opened: Opened, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A page's start asks for the marks three times at once, and each read every run's record.
    worked: list[int] = []
    asked: list[int] = []
    stamps = frame_shown._stamps

    def stamped(project: Project) -> object:
        asked.append(1)
        return stamps(project)

    def slow(*_: object) -> MarksView:
        # Until each read has looked for a kept answer.
        until(lambda: len(asked) == 3, "every read asking")
        worked.append(1)
        return MarksView(models={}, studies={})

    monkeypatch.setattr(frame_shown, "_stamps", stamped)
    monkeypatch.setattr(frame_shown, "marks", slow)
    side = FrameSide(opened, _idle, Events())
    with ThreadPoolExecutor(3) as pool:
        found = list(pool.map(lambda _: side.marks(_context(opened)), range(3)))
    assert found == [{"models": {}, "studies": {}}] * 3
    assert worked == [1]


def test_ver124_q_the_item_shown_leaves_the_problems_as_they_were_and_an_items_name_does_not(
    opened: Opened,
) -> None:
    project = opened.project
    assert project is not None
    items = project.items("study")
    project.window.open_item(f"study/{items[0]}")
    before = frame_shown._stamps(project)
    file = project.root / PROJECT_FILENAME
    was = file.read_bytes()
    project.window.open_item(f"physics/{project.items('physics')[0]}")
    assert file.read_bytes() != was
    assert frame_shown._stamps(project) == before
    file.write_text(file.read_text("utf-8").replace("name: ", "name: other ", 1), "utf-8")
    assert frame_shown._stamps(project) != before, "the rest of the file counts"
    file.write_text("name: [", "utf-8")
    assert frame_shown._stamps(project) != before


def test_ver110_e_one_write_walks_the_problems_once_and_lists_the_changes_once(
    opened: Opened, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The frame reads project, problems and changes after each write: each walked the problems
    # and listed the changes again, three walks of every item where one serves.
    calls = {"problems": 0, "changes": 0}

    def counting(name: str, work: Callable[..., object]) -> Callable[..., object]:
        def counted(*args: object, **kwargs: object) -> object:
            calls[name] += 1
            return work(*args, **kwargs)

        return counted

    monkeypatch.setattr(frame_shown, "_problems", counting("problems", frame_shown._problems))
    monkeypatch.setattr(
        frame_shown, "listed_changes", counting("changes", frame_shown.listed_changes)
    )
    now = [0.0]
    monkeypatch.setattr(frame_shown, "_clock", lambda: now[0])
    events = Events()
    side = FrameSide(opened, _idle, events)
    project = opened.project
    assert project is not None

    def write_then_read() -> None:
        context = _context(opened)
        side.open_item(context, f"study/{project.items('study')[0]}", str(project.root))
        events.publish(context.topics)
        for read in (side.project, side.problems, side.changes):
            read(_context(opened))

    write_then_read()
    assert calls == {"problems": 1, "changes": 1}
    for read in (side.project, side.problems, side.changes):
        read(_context(opened))
    assert calls == {"problems": 1, "changes": 1}, "no event and no file changed: kept"
    write_then_read()
    assert calls == {"problems": 2, "changes": 2}, "worked out again after the next write"
    path = project.path("physics", project.items("physics")[0])
    path.write_text(path.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    side.problems(_context(opened))
    assert calls["problems"] == 3, "a file changed with no event is read again"
    # A file the stamps do not cover, such as a structure under `inputs/` replaced before a page
    # reload, is read again once the kept answer is a few seconds old.
    now[0] += frame_shown._KEPT_S / 2
    side.problems(_context(opened))
    assert calls["problems"] == 3, "kept within its window"
    now[0] += frame_shown._KEPT_S
    side.problems(_context(opened))
    assert calls["problems"] == 4, "no event and no file changed: worked out again after its window"


def test_ver110_f_cleared_runs_stay_in_runs_a_retry_queues_anew_and_a_run_names_its_rung(
    opened: Opened,
) -> None:
    # Clear finished that dropped the entries would lose a failed run from Study's Runs; a retry
    # that restarted the failed entry would lose its record; a bar with no rung shows no progress.
    project = opened.project
    assert project is not None
    study = project.items("study")[0]
    queue: Queue = opened.bench.queue
    queue.limit = 0
    side = FrameSide(opened, _idle)
    failed = queue_run(queue, project, study)
    queue.set(failed, "failed", "refused")

    side._settings.clear_finished(_context(opened))
    shown = side.queue(_context(opened))
    assert isinstance(shown, dict)
    assert all(row["number"] != failed.number for row in shown["entries"])
    listed = listed_runs(StudyModel(project, study, queue), queue)
    assert any(row.entry is not None and row.entry.number == failed.number for row in listed), (
        "Runs keeps the failed run"
    )

    before = len(queue.entries)
    side.retry(_context(opened), failed.number)
    again: Entry = queue.entries[-1]
    assert len(queue.entries) == before + 1 and again is not failed
    assert (again.label, again.status, again.study, again.counted) == (
        failed.label,
        "waiting",
        study,
        True,
    )
    assert failed.status == "failed"

    run = RunModel()
    run.consume(
        [
            Started(case="case.yaml", store=None),
            Stage(name="solve", index=8, total=10),
            Rung(name="bias", stage=8, index=6, total=20, reporting=True, tolerance=1e-8),
        ]
    )
    again.run = run
    again.status = "running"
    shown = side.queue(_context(opened))
    assert isinstance(shown, dict)
    row = next(row for row in shown["entries"] if row["number"] == again.number)
    assert row["steps"] == {"done": 7, "of": 20}
    # Its line selects the study with its runs.
    assert (row["item"], row["tool"]) == (f"study/{study}", "study:runs")
    assert "continuation step 7 of 20" in row["progress"]
    again.status = "failed"


@pytest.fixture
def configured(opened: Opened, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> FrameSide:
    monkeypatch.setenv("NANOPNP_CONFIG", str(tmp_path / "config"))
    opened.reload_settings()
    return FrameSide(opened, stop=lambda: None)


def _theme(side: FrameSide) -> dict[str, Any] | None:
    found = side._shown.chosen_theme(_context(side.opened))
    return None if found is None else dict(cast("dict[str, Any]", found))


def test_ver102_x_a_duplicated_theme_is_chosen_listed_as_the_users_and_reads_its_own_rule(
    configured: FrameSide,
) -> None:
    context = _context(configured.opened)
    assert _theme(configured) is None, "the system's choice reads no theme"
    name = configured._settings.duplicate_theme(context, "dark")
    chosen = _theme(configured)
    listed = {
        each["id"]: each
        for each in cast("list[dict[str, Any]]", configured.listed_settings(context))
    }
    assert name == "dark-copy"
    assert configured.opened.settings.theme == "dark-copy"
    assert listed["theme"]["choices"]["dark-copy"] == "dark-copy (yours)"
    assert chosen is not None
    assert (chosen["base"], chosen["editable"]) == ("dark", True)
    assert chosen["css"].startswith(':root[data-user-theme="dark-copy"][data-theme]{')
    dark = theme.shipped()["dark"].colours
    assert {each["token"]: each["value"] for each in chosen["colours"]} == dark


def test_ver102_x_a_colour_set_stands_in_the_theme_file_and_its_rule(
    configured: FrameSide,
) -> None:
    context = _context(configured.opened)
    name = configured._settings.duplicate_theme(context, "light")
    configured._settings.theme_colour(context, name, "accent", "#123456")
    written = yaml.safe_load((config_root() / "themes" / f"{name}.yaml").read_text())
    chosen = _theme(configured)
    assert written["colours"]["accent"] == "#123456"
    assert chosen is not None
    assert "--accent:#123456;" in chosen["css"]


def test_ver102_x_a_shipped_theme_reads_no_rule_and_takes_no_colour(
    configured: FrameSide,
) -> None:
    context = _context(configured.opened)
    configured.setting(context, "theme", "light")
    chosen = _theme(configured)
    assert chosen is not None
    assert (chosen["editable"], chosen["css"]) == (False, "")
    with pytest.raises(InvalidValueError, match="not a theme of your own"):
        configured._settings.theme_colour(context, "light", "accent", "#123456")


def test_ver102_x_a_colour_not_rrggbb_or_not_a_token_is_refused(configured: FrameSide) -> None:
    context = _context(configured.opened)
    name = configured._settings.duplicate_theme(context, "light")
    with pytest.raises(InvalidValueError, match="#rrggbb"):
        configured._settings.theme_colour(context, name, "accent", "blue")
    with pytest.raises(InvalidValueError, match="not a colour of a theme"):
        configured._settings.theme_colour(context, name, "no-such-token", "#123456")


def test_ver102_x_a_deleted_theme_reads_none_and_refuses_its_colours(
    configured: FrameSide,
) -> None:
    context = _context(configured.opened)
    name = configured._settings.duplicate_theme(context, "dark")
    (config_root() / "themes" / f"{name}.yaml").unlink()
    assert configured.opened.reload_settings().theme == name
    assert _theme(configured) is None
    with pytest.raises(InvalidValueError, match="not a theme of your own"):
        configured._settings.theme_colour(context, name, "accent", "#123456")


AMBER_TOKENS = ("accent", "accent-ink", "focus", "sel", "warn")


def _own_theme(name: str, colours: dict[str, str]) -> None:
    folder = config_root() / "themes"
    folder.mkdir(parents=True, exist_ok=True)
    written = {"schema": theme.THEME_SCHEMA, "name": name, "base": "light", "colours": colours}
    (folder / f"{name}.yaml").write_text(yaml.safe_dump(written))


@pytest.mark.parametrize("source", ["light", "dark"])
def test_ver102_x_a_copy_of_a_shipped_theme_takes_the_accent_that_is_shown(
    configured: FrameSide, source: str
) -> None:
    context = _context(configured.opened)
    configured.setting(context, "accent", "amber")
    name = configured._settings.duplicate_theme(context, source)
    written = yaml.safe_load((config_root() / "themes" / f"{name}.yaml").read_text())
    amber = theme.shipped("amber")[source].colours
    violet = theme.shipped()[source].colours
    for token in AMBER_TOKENS:
        assert written["colours"][token] == amber[token]
    # The copy is told from the violet theme by its accent, not only by a token both set alike.
    assert written["colours"]["accent"] != violet["accent"]


@pytest.mark.parametrize(
    ("colours", "held", "accent"),
    [({"accent": "#1d7536"}, True, "violet"), ({"bg": "#eeeeee"}, False, "amber")],
)
def test_ver102_x_a_theme_that_sets_its_accent_holds_the_setting_and_leaves_the_rest_violet(
    configured: FrameSide, colours: dict[str, str], held: bool, accent: Accent
) -> None:
    context = _context(configured.opened)
    configured.setting(context, "accent", "amber")
    _own_theme("mine", colours)
    configured.setting(context, "theme", "mine")
    chosen = _theme(configured)
    assert chosen is not None
    assert chosen["accent"] == accent
    drawn = {each["token"]: each["value"] for each in chosen["colours"]}
    base = theme.shipped(accent)["light"].colours
    for token in AMBER_TOKENS:
        assert drawn[token] == colours.get(token, base[token])
    listed = {
        each["id"]: each
        for each in cast("list[dict[str, Any]]", configured.listed_settings(context))
    }
    assert listed["accent"]["held"] == (ACCENT_HELD if held else None)
    if held:
        with pytest.raises(InvalidValueError, match="Set by your theme"):
            configured.setting(context, "accent", "violet")
    else:
        configured.setting(context, "accent", "violet")
        assert configured.opened.settings.accent == "violet"


def _root(side: FrameSide) -> str:
    project = side.opened.project
    assert project is not None
    return str(project.root)


def test_ver102_w_a_setting_written_is_listed_as_the_users_and_no_other_is(
    configured: FrameSide,
) -> None:
    # *Modified only* lists what the read does not call the default's.
    context = _context(configured.opened)
    configured.setting(context, "density", "compact")
    listed = cast("list[dict[str, Any]]", configured.listed_settings(context))
    changed = {each["id"]: (each["value"], each["source"]) for each in listed}
    assert {id for id, (_, source) in changed.items() if source != "default"} == {"density"}
    assert changed["density"] == ("compact", "user")
    assert "frame:settings" in context.topics


def test_ver125_f_a_change_of_the_units_is_named_to_every_form_and_view(
    configured: FrameSide,
) -> None:
    # A box left in M after the switch would hold the old number beside the new messages.
    context, other = _context(configured.opened), _context(configured.opened)
    configured.setting(context, "units", "si")
    configured.setting(other, "density", "compact")
    assert {"frame:numbers", "frame:problems", "frame:changes"} <= set(context.topics)
    assert "frame:numbers" not in other.topics


def test_ver102_d_a_value_the_opening_walk_refuses_is_among_the_problems(tmp_path: Path) -> None:
    refused = Opened(boot("refused", tmp_path / "work"))
    listed = FrameSide(refused, stop=lambda: None).problems(_context(refused))
    (problem,) = cast("list[dict[str, Any]]", listed)
    assert problem["path"] == "geometry.reservoir.radius_nm"
    assert "wide" in problem["message"]


def test_ver102_m_a_folder_lists_its_files_and_its_folders_apart(
    opened: Opened, tmp_path: Path
) -> None:
    folder = tmp_path / "listed"
    (folder / "inner").mkdir(parents=True)
    for name in ("a.pdb", "b.txt", ".hidden"):
        (folder / name).write_text("text\n", encoding="utf-8")
    found = FrameSide(opened, stop=lambda: None)._shown.folders(_context(opened), str(folder))
    listed = cast("dict[str, Any]", found)
    assert (listed["path"], listed["parent"]) == (str(folder.resolve()), str(tmp_path.resolve()))
    assert (listed["files"], listed["folders"]) == (["a.pdb", "b.txt"], ["inner"])


def test_ver102_r_a_models_writes_answer_the_item_the_tree_selects_and_one_in_use_is_kept(
    configured: FrameSide,
) -> None:
    context, project = _context(configured.opened), configured.opened.project
    assert project is not None
    root, kept = str(project.root), "physics/charged-tube"
    assert configured.new_model(context, "continuum", "entered", root) == {
        "select": "continuum/entered"
    }
    assert configured.clone_model(context, kept, "spare", root) == {"select": "physics/spare"}
    renamed = configured.rename_model(context, "continuum/charged-tube", "renamed", root)
    assert renamed == {"select": "continuum/renamed"}
    assert set(project.items("continuum")) == {"entered", "renamed"}
    study = yaml.safe_load(project.path("study", "charged-tube").read_text(encoding="utf-8"))
    assert Path(study["models"]["continuum"]).stem == "renamed"
    with pytest.raises(ProjectError, match="is used by the study charged-tube"):
        configured.delete_model(context, kept, root, check=True)
    assert project.path("physics", "charged-tube").is_file()
    spare = project.path("physics", "spare")
    configured.delete_model(context, "physics/spare", root, check=True)
    assert spare.is_file(), "asked alone, the deletion deletes nothing"
    configured.delete_model(context, "physics/spare", root)
    assert not spare.exists()


@pytest.mark.parametrize("kind", MODEL_KINDS)
def test_ver126_h_nothing_held_of_a_model_shows_on_another_of_its_name(
    opened: Opened, kind: ModelKind
) -> None:
    # A look, a pick, a dismissed warning or a tick held by name stood on the next model of it.
    side, named, project = FrameSide(opened, stop=lambda: None), Named(opened), opened.project
    assert project is not None
    root, at = project.root, str(project.root)

    before = named.fill(root, kind, "first")
    assert before, "each kind has a value held by its name"
    side.new_model(_context(opened), kind, "first", at)
    assert named.held(root, kind, "first") == set(), "made"
    named.fill(root, kind, "second")
    side.clone_model(_context(opened), f"{kind}/first", "second", at)
    assert named.held(root, kind, "second") == set(), "cloned"

    assert named.fill(root, kind, "first") == before
    # Held of an earlier model that another program deleted: the rename leaves none of it.
    named.fill(root, kind, "third")
    named.fill(root, kind, "first")
    side.rename_model(_context(opened), f"{kind}/first", "third", at)
    assert named.held(root, kind, "first") == set(), "renamed"
    assert named.held(root, kind, "third") == before, "carried to the new name"
    side.delete_model(_context(opened), f"{kind}/third", at)
    assert named.held(root, kind, "third") == set(), "deleted"


def test_ver126_h_nothing_held_of_a_study_shows_on_another_of_its_name(opened: Opened) -> None:
    side, named, project = FrameSide(opened, stop=lambda: None), Named(opened), opened.project
    assert project is not None
    at = str(project.root)
    models = [project.items(kind)[0] for kind in MODEL_KINDS]
    queue = opened.bench.queue
    entry = Entry(0, "again to report", status="failed", study="again", counted=True)
    entry.item = "study/again"
    queue.entries.append(entry)
    for made in (
        lambda name: side.new_study(_context(opened), name, *models, at),
        lambda name: side.clone_study(_context(opened), "again", name, at),
    ):
        name = "twin" if "again" in project.items("study") else "again"
        assert named.fill(project.root, "study", name)
        made(name)
        assert named.held(project.root, "study", name) == set()
    model = StudyModel(project, "again", queue)
    assert listed_runs(model, queue) == [], "a run of an earlier study of the name"


def test_gui_a_run_that_ends_while_the_queue_is_read_is_shown_in_one_state(
    opened: Opened, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    # Each part of a line asked the entry anew: a run said to run held the result of a done one.
    queue = opened.bench.queue
    entry = queue.add("again run", "running", run=RunModel())
    entry.study = "again"
    real = frame_shown._progress

    def ends(shown: Entry) -> str:
        found = real(shown)
        if not entry.ended:
            assert entry.run is not None
            entry.run.directory = tmp_path
            queue.set(entry, "done")
        return found

    side = FrameSide(opened, stop=lambda: None)
    with monkeypatch.context() as patched:
        patched.setattr(frame_shown, "_progress", ends)
        shown = side.queue(_context(opened))
    assert isinstance(shown, dict)
    assert entry.ended
    row = next(row for row in shown["entries"] if row["number"] == entry.number)
    assert (row["status"], row["result"]) == ("running", "")
    assert "1 running" in shown["status"]


def test_ver126_h_nothing_held_of_an_item_shows_on_a_first_studys(tmp_path: Path) -> None:
    # A project emptied of its models keeps what was held of them, by the names it may use again.
    opened = Opened(Workbench("", project=Project.create(tmp_path / "project")))
    side, named, project = FrameSide(opened, stop=lambda: None), Named(opened), opened.project
    assert project is not None
    made = {"molecular": "clya-2wcd", "continuum": "clya-2wcd", "physics": "epnp-ns-nacl"}
    items: dict[ItemKind, str] = {**dict.fromkeys(MODEL_KINDS, ""), "study": "clya-2wcd"}
    for kind in items:
        items[kind] = made.get(kind, "clya-2wcd")
        assert named.fill(project.root, kind, items[kind])
    context = _context(opened)
    answer = side.first_study(context, example=True, root=str(project.root))
    shown = {"select": "molecular/clya-2wcd", "tool": "molecular:prepare", "study": "clya-2wcd"}
    assert answer == shown
    assert {kind: project.items(kind) for kind in items} == {k: (v,) for k, v in items.items()}
    for kind, name in items.items():
        assert named.held(project.root, kind, name) == set(), kind
    assert {"frame:project", *TOPICS_OF["study"], *TOPICS_OF["input"]} <= set(context.topics)


def test_ver126_p_a_project_made_where_an_earlier_one_was_keeps_nothing_held_for_it(
    opened: Opened, tmp_path: Path
) -> None:
    # The server holds values by the folder: a project made in one that was emptied showed the
    # looks, the queue, the undo steps and the built stages of the project that stood there.
    side, named, project = FrameSide(opened, stop=lambda: None), Named(opened), opened.project
    assert project is not None
    root, case = project.root, write_charged_tube(tmp_path / "case")
    items: list[ItemKind] = [*MODEL_KINDS, "study"]
    before = {kind: project.items(kind) for kind in items}
    queue, history = opened.bench.queue, opened.history()
    assert history is not None
    with history.recording(None):
        side.new_model(_context(opened), "continuum", "spare", str(root))
    assert history.next_undo() is not None
    other = Project.create(tmp_path / "other")
    for held in (root, other.root):
        for kind in items:
            assert named.fill(held, kind, "charged-tube")
        named.fill_results(held)
    assert named.of_folder(root) == named.of_folder(other.root) != set()
    queue.add("charged-tube run", start=_idle).study = "charged-tube"
    # A plugin's tool holds its drafts by the folder too, and may tell of them by its holder alone.
    drafts: dict[Path, dict[str, object]] = {root: {"a": 1, "a:text": "x"}, other.root: {"a": 2}}

    def hold(folder: Path, values: Mapping[str, object | None]) -> None:
        kept = {**drafts.get(folder, {}), **values}
        drafts[folder] = {key: value for key, value in kept.items() if value is not None}

    opened.hold(
        "probe:draft", Holder("Draft", "probe/note", lambda folder: drafts.get(folder, {}), hold)
    )
    opened.consoles.of(root, None)._add("out", "said in the earlier project")
    opened.later(("study", str(root), "charged-tube"), 0.0, lambda: ("late",))
    opened.later(("study", str(other.root), "charged-tube"), 0.0, lambda: ("other",))

    # A page tells the new project from the one it shows by a mark: one only opened has none.
    marks = [side.project(_context(opened)).get("made")]
    opened.switch(other)
    marks.append(side.project(_context(opened)).get("made"))
    shutil.rmtree(root)
    cleaned = opened.cleaned
    side._projects.new_project(_context(opened), str(root), case=str(case))
    marks.append(side.project(_context(opened)).get("made"))
    assert marks[:2] == [None, None]
    assert marks[2]

    made = opened.project
    assert made is not None and made.root == root
    assert {kind: made.items(kind) for kind in items} == before
    assert named.of_folder(root) == set()
    assert named.of_folder(other.root), "another project keeps what is held for it"
    assert drafts == {root: {}, other.root: {"a": 2}}
    assert opened.bench.queue is not queue
    assert not opened.bench.queue.entries
    assert queue.entries[-1].word == "stopped"
    now = opened.history()
    assert now is not None
    assert now.next_undo() is None
    assert opened.run_due() == ("other",)
    # A page takes the lines past the last it shows, so the count goes on.
    lines = opened.consoles.of(root, None).lines()
    assert [(line["n"], line["kind"]) for line in lines] == [(2, "note")]
    assert opened.cleaned > cleaned, "what a run would build is asked of the empty store"


def test_ver126_p_a_project_waits_for_the_solves_of_the_earlier_one_of_its_folder(
    opened: Opened, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A solve holds its project's paths until it ends, so one asked to stop and not yet ended
    # could write its stages and its record into the project made next.
    monkeypatch.setattr(opened_module, "PUMP_S", 0.001)
    side, project, queue = FrameSide(opened, _idle), opened.project, opened.bench.queue
    assert project is not None
    root, asked, made = project.root, [], []
    entry = queue.add("charged-tube run", start=_idle, cancel=lambda: asked.append(True))
    queue.pump()

    def poll() -> None:
        made.append(root.exists())
        if len(made) == 3:
            queue.set(entry, "failed", "dropped")

    entry.poll = poll
    with pytest.raises(ProjectError, match="is not empty"):
        side._projects.new_project(_context(opened), str(root))
    assert (asked, entry.status) == ([], "running"), "a project that stands keeps its solves"
    shutil.rmtree(root)
    side._projects.new_project(_context(opened), str(root))
    assert (asked, made) == ([True], [False] * 3)

    # One that does not end refuses the project, and nothing is made beside it.
    monkeypatch.setattr(opened_module, "VACATE_S", 0.0)
    opened.bench.queue.add("a job", start=_idle)
    opened.bench.queue.pump()
    shutil.rmtree(root)
    with pytest.raises(InvalidValueError, match="is still stopping"):
        side._projects.new_project(_context(opened), str(root))
    assert not root.exists()


def test_ver126_p_a_project_another_program_made_keeps_nothing_held_for_the_earlier_one(
    opened: Opened, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Opened, it showed the looks, the queue and the undo steps of the project that stood there,
    # and what that one was solving wrote on into it.
    monkeypatch.setattr(opened_module, "PUMP_S", 0.001)
    side, named, project = FrameSide(opened, _idle), Named(opened), opened.project
    assert project is not None and project.identity
    root, asked, polled = project.root, [], []
    queue = opened.bench.queue
    entry = queue.add("charged-tube run", start=_idle, cancel=lambda: asked.append(True))
    queue.pump()

    def poll() -> None:
        polled.append(True)
        if len(polled) == 3:
            queue.set(entry, "failed", "dropped")

    def filled() -> set[str]:
        for kind in (*MODEL_KINDS, "study"):
            assert named.fill(root, kind, "charged-tube")
        return named.of_folder(root)

    entry.poll = poll
    held = filled()
    # The same project opened again keeps what is held for it.
    side._projects.open_project(_context(opened), str(root))
    assert (named.of_folder(root), asked, opened.bench.queue) == (held, [], queue)
    shutil.rmtree(root)
    made = Project.create(root)
    side._projects.open_project(_context(opened), str(root))
    assert (asked, len(polled), entry.status) == ([True], 3, "failed")
    assert named.of_folder(root) == set() and not opened.bench.queue.entries
    assert opened.project is not None and opened.project.identity == made.identity

    # One whose earlier solve does not end is not opened, in words that fit an opening.
    monkeypatch.setattr(opened_module, "VACATE_S", 0.0)
    opened.bench.queue.add("a job", start=_idle)
    opened.bench.queue.pump()
    shutil.rmtree(root)
    Project.create(root)
    with pytest.raises(InvalidValueError, match="no project can be created or opened there"):
        side._projects.open_project(_context(opened), str(root))

    # A file without an identity, as an earlier build wrote, is taken for the project held.
    path = root / PROJECT_FILENAME
    body = yaml.safe_load(path.read_text(encoding="utf-8"))
    del body["identity"]
    path.write_text(yaml.safe_dump(body), encoding="utf-8")
    held = filled()
    side._projects.open_project(_context(opened), str(root))
    assert named.of_folder(root) == held and opened.bench.queue.entries


@pytest.mark.parametrize("walk", ["move", "dismiss"])
def test_ver126_p_a_rename_or_a_values_change_walks_the_builds_as_a_read_adds_one(
    monkeypatch: pytest.MonkeyPatch, walk: str
) -> None:
    # The walk of the live table ended with an error where a read held a new model meanwhile.
    table: dict[tuple[Path, str, str], builds._Held] = {}

    class Root(type(Path())):  # type: ignore[misc]
        # A folder that another thread's read holds a new model of as each key is compared.
        __hash__ = Path.__hash__

        def __eq__(self, other: object) -> bool:
            table[Path("other"), "continuum", f"added-{len(table)}"] = builds._Held()
            return super().__eq__(other)

    root = Root("held")
    refusal = ("region", refusal_of(InvalidValueError("no")))
    for count in range(3):
        table[root, "continuum", f"held-{count}"] = builds._Held(refusal=refusal)
    monkeypatch.setattr(builds, "_MODELS", table)
    if walk == "move":
        builds.move_held(root, "continuum", "held-0", "moved")
    else:
        builds.dismiss_held(root, "continuum", "held-0")
    found = {name: held.refusal for (_, _, name), held in list(table.items())}
    assert len(found) > 3
    assert ("moved" in found, found.get("held-0")) == (walk == "move", None)


def test_ver126_p_a_write_of_the_queue_names_the_project_whose_queue_its_page_shows(
    opened: Opened,
) -> None:
    # A tab that heard of no other project cancelled, dropped, cleared and retried the entries of
    # the queue held now by the numbers of the one that it shows.
    side, project, queue = FrameSide(opened, _idle), opened.project, opened.bench.queue
    assert project is not None
    waiting = queue.add("waits", start=_idle)
    failed = queue.add("failed", "failed")
    again: list[bool] = []
    failed.again = lambda: again.append(True)
    writes: list[Callable[[str], object]] = [
        lambda root: side.drop(_context(opened), waiting.number, root),
        lambda root: side.retry(_context(opened), failed.number, root),
        lambda root: side._settings.cancel_all(_context(opened), root),
        lambda root: side._settings.clear_finished(_context(opened), root),
    ]
    for write in writes:
        with pytest.raises(InvalidValueError, match="shows another project"):
            write(str(project.root.parent))
    assert (waiting.status, failed.cleared, again) == ("waiting", False, [])
    for write in writes:
        write(str(project.root))
    assert (waiting.word, failed.cleared, again) == ("stopped", True, [True])


def test_ver126_g_a_first_study_is_made_of_one_structure_sent_named_or_fetched(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A file refused, or a fetch switched off, once left its copy among the inputs.
    opened = Opened(Workbench("", project=Project.create(tmp_path / "project")))
    side, project = FrameSide(opened, stop=lambda: None), opened.project
    assert project is not None
    root = str(project.root)

    def refusal(words: str, **values: object) -> None:
        with pytest.raises(InvalidValueError, match=words):
            side.first_study(_context(opened), root=root, **cast(Any, values))
        assert not any((project.root / "inputs").glob("*"))
        assert project.items("study") == ()

    text = write_tube_pdb(tmp_path / "tube.pdb").read_bytes()
    refusal("needs one structure")
    refusal("needs one structure", example=True, path=str(tmp_path / "tube.pdb"))
    refusal("sent as a part of the write", file="tube.pdb")
    refusal("gives no outline", file=Upload("pore.pqr", len(text), io.BytesIO(text)))
    with databank(monkeypatch) as bank:
        opened.settings = Settings().with_user("fetch_structures", False)
        refusal(FETCH_OFF, pdb_id="2wcd")
        assert bank.asked == []
        opened.settings = Settings().with_user("fetch_structures", True)
        refusal("no entry 0XXX", pdb_id="0XXX")
    side.first_study(
        _context(opened), file=Upload("tube.pdb", len(text), io.BytesIO(text)), root=root
    )
    assert project.items("study") == ("tube",)
    assert (project.root / "inputs" / "tube.pdb").read_bytes() == text


def test_ver120_m_a_fork_for_a_study_is_named_in_that_study_alone(configured: FrameSide) -> None:
    context, project = _context(configured.opened), configured.opened.project
    assert project is not None
    project.studies.clone("charged-tube", "second")

    def named() -> dict[tuple[str, str], str]:
        tree = cast("dict[str, Any]", configured.tree(context))
        return {
            (study["name"], kind): model["item"]
            for study in tree["studies"]
            for kind, model in study["models"].items()
        }

    before = named()
    made = configured.fork_for_study(context, "charged-tube", "physics", root=str(project.root))
    fork = "physics/charged-tube-charged-tube"
    assert made == {"select": fork}
    assert named() == before | {("charged-tube", "physics"): fork}
    marks = cast("dict[str, Any]", configured.marks(context))["models"]
    assert marks[fork]["studies"] == ["charged-tube"]


def test_ver120_i_a_model_picked_in_the_library_opens_in_its_suite_by_the_frames_command(
    configured: FrameSide,
) -> None:
    context, project = _context(configured.opened), configured.opened.project
    assert project is not None
    library = LibrarySide(configured.opened)
    picked = library.pick(context, str(project.root), "project/physics/charged-tube")
    node = cast("dict[str, Any]", picked)["select"]
    form = cast("dict[str, Any]", library.form(context, node))
    actions = {each["label"]: each for part in form["sections"] for each in part["actions"]}
    opens = actions["Open in Physics"]
    assert (opens["command"], opens["args"]) == (
        "app:show-item",
        {"item": "physics/charged-tube"},
    )


def _store(side: FrameSide) -> dict[str, Any]:
    found = side.store(_context(side.opened))
    assert found is not None
    return dict(cast("dict[str, Any]", found))


def test_ver102_y_the_store_reads_none_with_no_project(tmp_path: Path) -> None:
    side = FrameSide(Opened(boot("empty", tmp_path / "work")), stop=lambda: None)
    assert side.store(_context(side.opened)) is None


def test_ver102_y_the_store_reads_its_usage_as_the_library_does(configured: FrameSide) -> None:
    project = configured.opened.project
    assert project is not None
    usage = project.storage.usage(configured.opened.bench.held)
    found = _store(configured)
    assert usage.entries > 0, "the charged tube's walk stores its stages"
    assert (found["entries"], found["total_bytes"], found["kept_bytes"]) == (
        usage.entries,
        usage.total_bytes,
        usage.kept_bytes,
    )
    assert found["total"] == size_text(usage.total_bytes)
    assert found["unused"] == size_text(usage.total_bytes - usage.kept_bytes)


def test_ver102_y_removing_the_unused_results_keeps_what_the_window_holds(
    configured: FrameSide,
) -> None:
    context = _context(configured.opened)
    before = _store(configured)
    said = configured.clean_store(context, everything=False, root=_root(configured))
    after = _store(configured)
    assert after["kept_bytes"] == before["kept_bytes"]
    assert after["total_bytes"] == after["kept_bytes"]
    assert configured.opened.bench.queue.log[-1] == said
    assert {"frame:log", "frame:store"} <= set(context.topics)


def test_ver102_y_removing_every_result_empties_the_store_and_makes_no_step(
    configured: FrameSide,
) -> None:
    context = _context(configured.opened)
    before = _store(configured)
    history = configured.history(context)
    said = configured.clean_store(context, everything=True, root=_root(configured))
    after = _store(configured)
    assert (after["entries"], after["total_bytes"]) == (0, 0)
    assert str(said).startswith(f"deleted {before['entries']} stored results, ")
    assert (frame.NAME, "store-clean") in frame.UNRECORDED
    assert configured.history(context) == history


# -- VER-142 (c): the terms that labels name ------------------------------------------------------


def _anchors_of(page: str) -> tuple[Path, set[str]]:
    # The file of a page of the site, and its headings' anchors, as the links' own check reads them.
    path = REPOSITORY / ".claude" / "scripts" / "links.py"
    spec = importlib.util.spec_from_file_location("links_of_the_site", path)
    assert spec is not None and spec.loader is not None
    links = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(links)
    file = REPOSITORY / "docs" / f"{page.partition('#')[0].strip('/')}.md"
    return file, links._anchors(file) if file.is_file() else set()


def test_ver142_c_each_term_a_label_names_is_listed_and_its_page_is_a_heading_of_the_guide() -> (
    None
):
    # A term that the glossary lacks leaves the label's box empty, and a heading renamed sends the
    # reader to the page's top, each with no error on screen.
    entries = {term.id: term for term in GLOSSARY}
    named = {path: term_of(path) for path in FIELDS if term_of(path) is not None}
    assert named["geometry.contour.isolevel"] == "isolevel"
    assert {path: each for path, each in named.items() if each not in entries} == {}
    assert [each for each in named.values() if each and not entries[each].page] == []
    pages = {term.page for term in GLOSSARY if term.page}
    wrong = []
    for page in pages:
        file, anchors = _anchors_of(page)
        anchor = page.partition("#")[2]
        if not file.is_file() or (anchor and anchor not in anchors):
            wrong.append(page)
    assert wrong == []
