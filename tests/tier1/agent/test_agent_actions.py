"""The reading actions of the agent, against the calls and the records they stand on (VER-139)."""

from __future__ import annotations

import hashlib
import json
import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest

from nanopnp import Project
from nanopnp.agent.actions import ACTIONS, perform
from nanopnp.agent.actions.project import SetValue
from nanopnp.api.results import RunData, compare_runs
from nanopnp.cli import main
from nanopnp.core.errors import EXIT_OK
from tests.tier1.api.test_api_study_run import _swept
from tests.tier1.api.test_project_preflight import BIAS, SCALE, TUBE, Tube, charged, tube

__all__ = ["tube"]

STUDY = f"study/{TUBE}"


@dataclass(frozen=True)
class Solved:
    """A project with two runs, a swept study and a model file that its index lacks."""

    root: Path
    runs: tuple[str, str]
    sweep: str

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
    project.studies.set_value(TUBE, BIAS, 0.03)
    project.studies.set_variable(TUBE, "width", value=2.0, unit="nanometer")
    shutil.copy(project.path("physics", TUBE), project.path("physics", "by-hand"))
    names = [run.relative_to(root).as_posix() for run in (first, second)]
    return Solved(root, (names[0], names[1]), planned.directory.relative_to(root).as_posix())


def _read(value: object) -> Any:  # noqa: ANN401 - what JSON holds
    # Without ``default``: an answer holds nothing that JSON cannot write.
    return json.loads(json.dumps(value))


def _answer(solved: Solved, name: str, **arguments: object) -> dict[str, Any]:
    outcome = perform(solved.root, name, arguments)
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


@pytest.mark.parametrize("run", ["../elsewhere", "runs/../../elsewhere", ".", "/"])
def test_ver139_e_a_runs_path_that_leaves_the_project_is_refused(solved: Solved, run: str) -> None:
    shutil.copytree(
        solved.root / solved.runs[0], solved.root.parent / "elsewhere", dirs_exist_ok=True
    )
    given = {"first": solved.runs[0], "second": run}
    outcome = perform(solved.root, "compare_runs", given)
    assert (outcome.status, outcome.payload) == ("refused", None)
    assert "not a folder of the project" in (outcome.message or "")


def test_a_call_that_does_not_read_is_refused_in_words_and_never_raised(solved: Solved) -> None:
    unknown = perform(solved.root, "run_study", {})
    assert (unknown.status, unknown.message) == ("refused", "There is no action run_study.")
    extra = perform(solved.root, "read_item", {"item": STUDY, "given": 1})
    assert (extra.status, extra.message) == (
        "refused",
        "given: Extra inputs are not permitted",
    )
    gone = perform(solved.root, "read_item", {"item": "study/gone"})
    assert gone.status == "refused"
    assert "The project holds no study gone." in (gone.message or "")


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
    outcome = perform(tube.project.root, "set_value", {"item": item, **arguments})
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
