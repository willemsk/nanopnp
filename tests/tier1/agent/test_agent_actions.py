"""The reading actions of the agent, against the calls and the records they stand on (VER-139)."""

from __future__ import annotations

import dataclasses
import hashlib
import json
import shutil
from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest

from nanopnp import Project
from nanopnp.agent.actions import ACTIONS, Outcome, perform
from nanopnp.agent.actions.project import SetValue
from nanopnp.agent.solves import ServerSolves
from nanopnp.api.project import ResultsFile
from nanopnp.api.results import RunData, compare_runs
from nanopnp.api.trust import trust_summary
from nanopnp.cli import main
from nanopnp.core.errors import EXIT_OK
from nanopnp.core.plugins import WORKBENCH_PLUGINS
from nanopnp.io.runs import read_record
from nanopnp.sweep.collect import read_dataset
from tests.tier1.api.test_api_study_run import _swept
from tests.tier1.api.test_project_preflight import BIAS, SCALE, TUBE, Tube, charged, tube
from tests.tier1.gui.test_plugin_items import KIND, PLUGIN

__all__ = ["tube"]

STUDY = f"study/{TUBE}"


@dataclass(frozen=True)
class Solved:
    """A project with two runs, a sweep, one that waits, and a model file that its index lacks."""

    root: Path
    runs: tuple[str, str]
    sweep: str
    waiting: str

    @property
    def project(self) -> Project:
        return Project.open(self.root, index=False)

    def arguments(self) -> dict[str, dict[str, Any]]:
        """Return arguments for each reading action."""
        first, second = self.runs
        return {
            "list_project": {},
            "read_item": {"item": STUDY},
            "forecast_study": {"study": TUBE, "what": "sweep"},
            "compare_runs": {"first": first, "second": second},
            "read_run": {"run": first},
            "read_sweep": {"sweep": self.sweep},
            "read_schema": {},
            "read_storage": {},
            "read_model_use": {"kind": "molecular", "name": TUBE},
            "read_library": {},
            "read_library_differences": {"kind": "physics", "name": TUBE, "other": "warm"},
            "read_results": {},
            "read_script": {"group": "potential"},
            "read_window": {},
            "list_plugin_items": {},
            "read_plugin_item": {"kind": KIND, "name": "first"},
            "read_inputs": {},
            "read_solves": {},
        }


@pytest.fixture(scope="module")
def solved(tmp_path_factory: pytest.TempPathFactory) -> Solved:
    tube = charged(tmp_path_factory.mktemp("agent"))
    project, root = tube.project, tube.project.root
    first, _ = tube.run()
    project.studies.set_value(TUBE, BIAS, 0.02)
    second, _ = tube.run()
    tube.dated(first, 0)
    tube.dated(second, 10)
    _swept(project)
    planned = project.studies.plan_sweep(TUBE)
    planned.run()
    # A second sweep that has not run, and a study that is deleted while its run is kept.
    waiting = project.studies.plan_mesh_check(TUBE)
    waiting.write()
    project.studies.clone(TUBE, "gone")
    project.session().run(project.studies.case("gone"))
    project.studies.delete("gone")
    assert project.results.defaults()
    project.models.fork("physics", TUBE, "warm", {"electrolyte.temperature_K": 310.0})
    project.window.save_setting("probe.setting", 1)
    with WORKBENCH_PLUGINS.scoped():
        WORKBENCH_PLUGINS.register(PLUGIN.name, PLUGIN)
        project.plugin_items.new(KIND, "first")
    project.studies.set_value(TUBE, BIAS, 0.03)
    project.studies.set_variable(TUBE, "width", value=2.0, unit="nanometer")
    shutil.copy(project.path("physics", TUBE), project.path("physics", "by-hand"))
    names = [run.relative_to(root).as_posix() for run in (first, second)]
    sweeps = [each.directory.relative_to(root).as_posix() for each in (planned, waiting)]
    return Solved(root, (names[0], names[1]), sweeps[0], sweeps[1])


@pytest.fixture(autouse=True)
def shelf(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    # The user's library, which stands nowhere yet, and a plugin that adds a kind of item.
    monkeypatch.setenv("NANOPNP_LIBRARY", str(tmp_path / "shelf"))
    with WORKBENCH_PLUGINS.scoped():
        WORKBENCH_PLUGINS.register(PLUGIN.name, PLUGIN)
        yield


def asked(
    root: Path, name: str, arguments: Mapping[str, object] | None = None, *, record: bool = False
) -> Outcome:
    """Perform an action, by default with no line of the record, so that two trees compare."""
    return perform(root, name, arguments, actor="a test", record=record, solves=ServerSolves())


def _read(value: object) -> Any:  # noqa: ANN401 - what JSON holds
    # Without ``default``: an answer holds nothing that JSON cannot write.
    return json.loads(json.dumps(value))


def _answer(solved: Solved, name: str, /, **arguments: object) -> dict[str, Any]:
    outcome = asked(solved.root, name, arguments)
    assert outcome.status == "done", outcome.message
    assert isinstance(outcome.payload, dict)
    found: dict[str, Any] = _read(outcome.payload)
    return found


def tree(root: Path) -> dict[str, str]:
    """Return the digest of every file below a folder by its path there."""
    return {
        path.relative_to(root).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in root.rglob("*")
        if path.is_file()
    }


def test_ver139_d_a_read_leaves_every_file_of_the_project_as_it_was(solved: Solved) -> None:
    given = solved.arguments()
    assert given.keys() == {name for name, action in ACTIONS.items() if action.kind == "read"}
    before = tree(solved.root)
    for name, arguments in given.items():
        assert _answer(solved, name, **arguments), name
        assert tree(solved.root) == before, name


@pytest.mark.parametrize(
    ("command", "name", "arguments"),
    [
        (["list"], "list_project", {}),
        (["get", STUDY], "read_item", {"item": STUDY}),
        (["get", STUDY, BIAS], "read_item", {"item": STUDY, "path": BIAS}),
        (["get", f"continuum/{TUBE}"], "read_item", {"item": f"continuum/{TUBE}"}),
        (["forecast", TUBE], "forecast_study", {"study": TUBE}),
        (["forecast", TUBE, "--sweep"], "forecast_study", {"study": TUBE, "what": "sweep"}),
        (
            ["forecast", STUDY, "--mesh-check"],
            "forecast_study",
            {"study": TUBE, "what": "mesh-check"},
        ),
    ],
)
def test_ver139_d_a_command_prints_its_actions_answer(
    solved: Solved,
    capsys: pytest.CaptureFixture[str],
    command: list[str],
    name: str,
    arguments: dict[str, str],
) -> None:
    action, *rest = command
    assert main(["project", action, str(solved.root), *rest, "--json"]) == EXIT_OK
    assert json.loads(capsys.readouterr().out) == _answer(solved, name, **arguments)


def test_ver139_c_a_comparison_holds_each_number_of_the_librarys_inside_a_project_and_out(
    solved: Solved, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    first, second = solved.runs
    found = _answer(solved, "compare_runs", first=first, second=second)
    assert (found["left"], found["right"]) == (first, second)
    library = compare_runs(
        RunData.open(solved.root / first), RunData.open(solved.root / second), split_lists=True
    )
    rows = {row["name"]: row for row in found["quantities"]}
    assert rows.keys() == {row.key for row in library.quantities}
    for row in library.quantities:
        shown = (rows[row.key][key] for key in ("left", "right", "relative_difference"))
        assert tuple(shown) == (_read(row.first), _read(row.second), row.share), row.key
    assert any(row.share for row in library.quantities)
    assert {"path": BIAS, "left": 0.05, "right": 0.02} in found["case"]

    apart = [
        shutil.copytree(solved.root / run, tmp_path / side)
        for side, run in (("one", first), ("two", second))
    ]
    assert main(["inspect", *map(str, apart), "--json"]) == EXIT_OK
    printed = json.loads(capsys.readouterr().out)
    assert (printed.pop("left"), printed.pop("right")) == tuple(map(str, apart))
    assert printed == {key: found[key] for key in found.keys() - {"left", "right"}}


def test_ver139_c_a_runs_reading_holds_each_number_of_its_record_and_its_trust(
    solved: Solved,
) -> None:
    for run in solved.runs:
        found, folder = _answer(solved, "read_run", run=run), solved.root / run
        record = read_record(folder).document()
        assert found["record"] == _read(record)
        assert any(isinstance(value, float) and value for value in record["quantities"].values())
        summary = trust_summary(RunData.open(folder), sweeps=solved.root / "sweeps")
        assert found["trust"] == _read(summary.document())
        assert (found["run"], found["state"]) == (run, "solved")


def test_ver139_c_a_sweeps_reading_holds_its_dataset_and_a_waiting_ones_points(
    solved: Solved,
) -> None:
    found = _answer(solved, "read_sweep", sweep=solved.sweep)
    dataset = _read(dict(read_dataset(solved.root / solved.sweep).summary))
    assert found["dataset"] == dataset
    assert [point["quantities"] for point in found["points"]] == [
        row["quantities"] for row in dataset["rows"]
    ]
    assert [point["status"] for point in found["points"]] == ["ok"] * 3
    assert all((solved.root / point["run"]).is_dir() for point in found["points"])

    waiting = _answer(solved, "read_sweep", sweep=solved.waiting)
    assert waiting["dataset"] is None
    assert [point["status"] for point in waiting["points"]] == ["not_run"] * 4


def test_ver139_c_a_listing_names_the_run_of_the_study_as_it_is_now(tube: Tube) -> None:
    # An assistant would give an old current as that of a study whose own value has changed since.
    project, salt = tube.project, "electrolyte.concentration_M"
    run, _ = tube.run()
    project.studies.clone(TUBE, "none-yet")

    def listed(study: str = TUBE) -> tuple[str | None, list[bool | None]]:
        outcome = asked(project.root, "list_project", {})
        [held] = [each for each in _read(outcome.payload)["studies"] if each["name"] == study]
        return held["standing"], [each["stale"] for each in held["runs"]]

    named = run.relative_to(project.root).as_posix()
    assert listed() == (named, [False])
    assert listed("none-yet") == (None, [])
    project.studies.set_value(TUBE, salt, 0.3)
    assert listed() == (None, [False])
    project.studies.set_value(TUBE, salt, None)
    assert listed() == (named, [False])
    file = project.path("study", TUBE)
    file.write_text(file.read_text("utf-8").replace(f"physics/{TUBE}", "physics/gone"), "utf-8")
    assert listed()[0] is None


def test_ver139_a_reading_says_what_each_change_would_act_on(solved: Solved) -> None:
    project = solved.project
    storage = _answer(solved, "read_storage")
    assert storage["store"] == _read(dataclasses.asdict(project.storage.usage()))
    [gone] = storage["deleted"]
    assert (gone["study"], len(gone["runs"])) == ("gone", 1)
    assert storage["deleted_bytes"] == project.storage.deleted_bytes() > 0
    assert set(storage["unused_models"]) == {"physics/by-hand", "physics/warm"}

    use = _answer(solved, "read_model_use", kind="physics", name=TUBE)
    assert (use["studies"], use["used_by"]["forks"]) == ([TUBE], ["warm"])
    assert use["impact"] == project.models.impact("physics", TUBE).summary()

    given = solved.arguments()["read_library_differences"]
    [row] = _answer(solved, "read_library_differences", **given)["differences"]
    assert (row["path"], row["there"]) == ("electrolyte.temperature_K", 310.0)
    shelves = {model["source"] for model in _answer(solved, "read_library")["models"]}
    assert shelves == {"project", "presets"}

    results = _answer(solved, "read_results")
    assert ResultsFile.model_validate(results["results"]) == project.results.read()
    assert _answer(solved, "read_script", group="potential")["script"].startswith('"""')
    assert _answer(solved, "read_window")["settings"] == {"probe.setting": 1}
    assert _answer(solved, "list_plugin_items")["items"] == {KIND: ["first"]}
    note = _answer(solved, "read_plugin_item", kind=KIND, name="first")
    assert note["body"] == {"name": "first", "count": 1, "text": "Hello"}

    assert _answer(solved, "read_schema", path=SCALE)["unit"] == "dimensionless"
    wrong = asked(solved.root, "read_schema", {"path": "boundary_conditions.bias"})
    assert wrong.status == "refused"
    assert "bias_V" in (wrong.message or "")


@pytest.mark.parametrize("run", ["../elsewhere", "runs/../../elsewhere", ".", "/"])
def test_ver139_e_a_runs_path_that_leaves_the_project_is_refused(solved: Solved, run: str) -> None:
    shutil.copytree(
        solved.root / solved.runs[0], solved.root.parent / "elsewhere", dirs_exist_ok=True
    )
    given = {"first": solved.runs[0], "second": run}
    outcome = asked(solved.root, "compare_runs", given)
    assert (outcome.status, outcome.payload) == ("refused", None)
    assert "not a folder of the project" in (outcome.message or "")


VARIABLE = "variables.width"


@pytest.mark.parametrize(
    ("item", "arguments", "words"),
    [
        (STUDY, {"path": BIAS}, "Give one of a value, expression and reset."),
        (STUDY, {"path": BIAS, "value": 0.02, "reset": True}, "Give one of"),
        (STUDY, {"path": VARIABLE, "value": 1.0, "expression": "2"}, "Give one of"),
        (STUDY, {"path": "variables", "reset": True}, "Name the variable"),
        (STUDY, {"path": "variables.", "value": 1.0}, "Name the variable"),
        # Each of these reached the library's call as a removal of the value that stood.
        (STUDY, {"path": BIAS, "expression": "2*0.01"}, "define a variable of a study"),
        (STUDY, {"path": BIAS, "value": None}, "reads as nothing"),
        (STUDY, {"path": VARIABLE, "value": None}, "reads as nothing"),
        (STUDY, {"path": VARIABLE, "value": "word"}, "takes a number"),
        (STUDY, {"path": VARIABLE, "value": True}, "takes a number"),
        (STUDY, {"path": VARIABLE, "reset": True, "unit": "volt"}, "Leave out unit"),
        (f"physics/{TUBE}", {"path": VARIABLE, "value": 1.0}, "A study alone defines variables"),
    ],
)
def test_ver139_e_a_set_that_reads_as_a_removal_is_refused_and_leaves_the_file(
    tube: Tube, item: str, arguments: dict[str, Any], words: str
) -> None:
    tube.project.studies.set_value(TUBE, BIAS, 0.02)
    tube.project.studies.set_variable(TUBE, "width", value=2.0)
    before = tree(tube.project.root)
    outcome = asked(tube.project.root, "set_value", {"item": item, **arguments})
    assert (outcome.status, outcome.payload) == ("refused", None)
    assert words in (outcome.message or "")
    assert tree(tube.project.root) == before


@pytest.mark.parametrize(
    ("item", "path", "given", "typed", "before"),
    [
        (STUDY, BIAS, {"value": 0.03}, ["0.03"], 0.02),
        (STUDY, BIAS, {"reset": True}, ["--reset"], 0.02),
        (STUDY, "geometry.reservoir.radius_nm", {"value": 31.0}, ["31.0"], None),
        (STUDY, "models.physics", {"value": "other"}, ["other"], TUBE),
        (
            STUDY,
            VARIABLE,
            {"expression": "2*3", "unit": "dimensionless"},
            ["--expression", "2*3", "--unit", "dimensionless"],
            {"value": 2.0, "unit": "nanometer"},
        ),
        (STUDY, "variables.new", {"value": 4, "unit": "volt"}, ["4", "--unit", "volt"], None),
        (f"continuum/{TUBE}", SCALE, {"value": 6.0}, ["6.0"], 5.0),
        # The file sets the value that is also the default, which no list of changes names.
        (f"physics/{TUBE}", "physics.flow", {"value": False}, ["false"], True),
        (f"physics/{TUBE}", "physics.flow", {"reset": True}, ["--reset"], True),
    ],
)
def test_ver139_e_ver140_b_a_set_writes_what_the_command_writes_and_holds_what_stood(
    tube: Tube,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    item: str,
    path: str,
    given: dict[str, Any],
    typed: list[str],
    before: object,
) -> None:
    project = tube.project
    project.studies.set_value(TUBE, BIAS, 0.02)
    project.studies.set_variable(TUBE, "width", value=2.0, unit="nanometer")
    project.models.set_value("physics", TUBE, "physics.flow", True)
    project.models.fork("physics", TUBE, "other")
    copied = shutil.copytree(project.root, tmp_path / "copy")
    assert main(["project", "set", str(copied), item, path, *typed, "--json"]) == EXIT_OK
    printed = json.loads(capsys.readouterr().out)

    answer = ACTIONS["set_value"].run(
        Project.open(project.root), SetValue(item=item, path=path, **given)
    )
    assert (answer.item, answer.before) == (item, {path: before})
    assert printed.pop("project") == str(copied)
    found = _read(answer.payload)
    assert found.pop("project") == str(project.root)
    assert found == printed
    assert tree(project.root) == tree(copied)
