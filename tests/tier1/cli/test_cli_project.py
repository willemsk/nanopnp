"""The commands on a project's items, against the calls they stand on (VER-135, VER-136)."""

from __future__ import annotations

import dataclasses
import json
import shutil
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from nanopnp import Project
from nanopnp.api.results import RunData
from nanopnp.api.solver import Progress, RunEvent, Stage
from nanopnp.api.trust import trust_summary
from nanopnp.cli import main
from nanopnp.cli import project as commands
from nanopnp.cli.reading import trust_lines
from nanopnp.core.errors import EXIT_CANCELLED, EXIT_CASE, EXIT_OK, EXIT_UNEXPECTED, EXIT_USAGE
from nanopnp.core.hashing import decode_floats
from nanopnp.io.manifest import MANIFEST_FILENAME
from nanopnp.sweep.collect import read_dataset
from tests.tier1.api.test_api_study_run import (
    _dies_after_one_point,
    _files,
    _held_in_its_solve,
    _solves_one_point,
    _swept,
    planted,
)
from tests.tier1.api.test_project_preflight import BIAS, SCALE, TUBE, Tube, tube

__all__ = ["planted", "tube"]

STUDY = f"study/{TUBE}"


def _plain(value: object) -> Any:  # noqa: ANN401 - what JSON holds
    return json.loads(json.dumps(value, default=str))


@pytest.fixture
def printed(tube: Tube, capsys: pytest.CaptureFixture[str]) -> Callable[..., dict[str, Any]]:
    def ran(action: str, *arguments: str) -> dict[str, Any]:
        command = ["project", action, str(tube.project.root), *arguments]
        assert main(command) == EXIT_OK
        assert capsys.readouterr().out.strip(), command
        assert main([*command, "--json"]) == EXIT_OK
        found: dict[str, Any] = json.loads(capsys.readouterr().out)
        assert found.pop("project") == str(tube.project.root)
        return found

    return ran


def test_ver135_a_list_keeps_every_item_beside_a_run_whose_files_disagree(
    tube: Tube, printed: Callable[..., dict[str, Any]], capsys: pytest.CaptureFixture[str]
) -> None:
    # One damaged run stopped the whole list, or read as up to date.
    project = tube.project
    first, _ = tube.run()
    project.studies.set_value(TUBE, BIAS, 0.02)
    second, _ = tube.run()
    project.models.set_value("continuum", TUBE, SCALE, 6.0)
    tube.dated(first, 0)
    tube.dated(second, 10)
    _swept(project)
    planned = project.studies.plan_sweep(TUBE)
    planned.write()
    manifest = first / MANIFEST_FILENAME
    manifest.write_text(manifest.read_text("utf-8").replace("poisson", "poissom"), "utf-8")
    broken = project.path("study", "broken")
    broken.write_text(
        project.path("study", TUBE).read_text("utf-8").replace(f"physics/{TUBE}", "physics/gone"),
        "utf-8",
    )
    project = Project.open(project.root)
    assert project.problems()

    found = printed("list")
    models = [f"{kind}/{TUBE}" for kind in ("molecular", "continuum", "physics")]
    assert found["models"] == {
        kind: list(project.items(kind)) for kind in ("molecular", "continuum", "physics")
    }
    assert found["problems"] == [problem.summary() for problem in project.problems()]
    assert found["studies"] == [
        {
            "name": TUBE,
            "models": models,
            "runs": [
                {"run": f"runs/{TUBE}/{second.name}", "state": "solved", "stale": True},
                {"run": f"runs/{TUBE}/{first.name}", "state": "solved", "stale": None},
            ],
            "sweeps": [planned.directory.relative_to(project.root).as_posix()],
        },
        {"name": "broken", "models": models[:2], "runs": [], "sweeps": []},
    ]

    # A study's file that does not read leaves the models each study reads unknown, and no more.
    broken.write_text("models: [", "utf-8")
    assert [study["models"] for study in printed("list")["studies"]] == [None, None]
    assert main(["project", "list", str(project.root)]) == EXIT_OK
    assert "not known whether it is out of date" in capsys.readouterr().out


def test_ver135_a_get_gives_the_values_and_the_variables_that_the_calls_give(
    tube: Tube, printed: Callable[..., dict[str, Any]], capsys: pytest.CaptureFixture[str]
) -> None:
    project = tube.project
    project.studies.set_value(TUBE, BIAS, 0.02)
    shown = [
        {**dataclasses.asdict(value), "value": value.value}
        for value in project.studies.values(TUBE)
    ]
    assert printed("get", STUDY) == {"item": STUDY, "values": _plain(shown), "variables": {}}
    [bias] = printed("get", STUDY, BIAS)["values"]
    assert (bias["value"], bias["model"], bias["unit"]) == (0.02, 0.05, "volt")
    # A value that no model exposes and the study does not set is still the one it runs with.
    [radius] = printed("get", STUDY, "geometry.reservoir.radius_nm")["values"]
    assert (radius["value"], radius["kind"], radius["unit"]) == (30.0, "continuum", "nanometer")
    [physics] = printed("get", STUDY, "models.physics")["values"]
    assert physics["value"] == TUBE

    item = f"continuum/{TUBE}"
    changes = [change.summary() for change in project.changes("continuum", TUBE)]
    assert printed("get", item) == {"item": item, "changes": _plain(changes)}
    [backend] = printed("get", item, "numerics.mesh.backend")["changes"]
    assert backend["value"] == "netgen"
    # A linked fork reads what it does not set from its source, and not from the default.
    project.models.fork("continuum", TUBE, "mine")
    [scale] = printed("get", "continuum/mine", SCALE)["changes"]
    assert scale["value"] == 5.0
    # A correction that no file sets is off, whatever its validated default is.
    steric = "electrolyte.corrections.steric.model"
    [off] = printed("get", f"physics/{TUBE}", steric)["changes"]
    assert off["value"] == "none"
    assert main(["project", "get", str(project.root), item, BIAS]) == EXIT_CASE
    assert "belongs to the physics model" in capsys.readouterr().err

    root = str(project.root)
    assert main(["project", "set", root, STUDY, "variables.v", "0.04", "--unit", "volt"]) == EXIT_OK
    assert "variables.v" in capsys.readouterr().out
    held = {"v": {"value": 0.04, "unit": "volt"}}
    assert printed("get", STUDY)["variables"] == held
    assert printed("get", STUDY, "variables.v") == {
        "item": STUDY,
        "values": [],
        "variables": held,
    }


def test_ver135_a_a_forecast_gives_the_calls_answer_and_writes_no_file(
    tube: Tube, printed: Callable[..., dict[str, Any]]
) -> None:
    studies = tube.project.studies
    run, _ = tube.run()
    studies.set_value(TUBE, BIAS, 0.02)
    _swept(tube.project)
    before = _files(tube.project.root)

    found, preflight = printed("forecast", TUBE), studies.preflight(TUBE)
    assert preflight.timed is not None
    expected = {
        "study": TUBE,
        **{key: list(getattr(preflight, key)) for key in ("builds", "reuses", "own", "outputs")},
        "timed": {"seconds": preflight.timed[0], "run": f"runs/{TUBE}/{run.name}"},
    }
    assert found == expected
    # The name as `project list` prints it.
    assert printed("forecast", STUDY) == expected

    planned = studies.plan_sweep(TUBE)
    assert printed("forecast", TUBE, "--sweep") == expected | {
        "points": 3,
        "forecast": _plain(planned.forecast().summary()),
        "estimate": _plain(dataclasses.asdict(studies.sweep_estimate(TUBE, planned))),
    }
    ladder = printed("forecast", TUBE, "--mesh-check")
    assert ladder == expected | {
        "points": 4,
        "forecast": _plain(studies.plan_mesh_check(TUBE).forecast().summary()),
        "estimate": None,
    }
    assert _files(tube.project.root) == before


@pytest.mark.parametrize(
    ("item", "path", "value", "made"),
    [
        (STUDY, BIAS, "2e-2", lambda p: p.studies.set_value(TUBE, BIAS, 0.02)),
        (
            STUDY,
            "outputs",
            "[current]",
            lambda p: p.studies.set_value(TUBE, "outputs", ["current"]),
        ),
        (STUDY, "outputs", "--reset", lambda p: p.studies.set_value(TUBE, "outputs", None)),
        (
            STUDY,
            "variables.v",
            "--expression=2*0.01",
            lambda p: p.studies.set_variable(TUBE, "v", expression="2*0.01"),
        ),
        (
            f"continuum/{TUBE}",
            SCALE,
            "6.0",
            lambda p: p.models.set_value("continuum", TUBE, SCALE, 6.0),
        ),
        (
            f"physics/{TUBE}",
            "physics.flow",
            "--reset",
            lambda p: p.models.set_values("physics", TUBE, {}, resets=("physics.flow",)),
        ),
    ],
)
def test_ver135_b_set_leaves_the_file_that_the_librarys_call_leaves(
    tube: Tube, tmp_path: Path, item: str, path: str, value: str, made: Callable[[Project], None]
) -> None:
    copied = tmp_path / "copy"
    shutil.copytree(tube.project.root, copied)
    before = {file: file.read_bytes() for file in tube.project.root.rglob("*.yaml")}
    made(Project.open(copied))
    assert main(["project", "set", str(tube.project.root), item, path, value]) == EXIT_OK
    after = {file: file.read_bytes() for file in tube.project.root.rglob("*.yaml")}
    assert after != before
    assert after == {
        file: (copied / file.relative_to(tube.project.root)).read_bytes() for file in after
    }


@pytest.mark.parametrize(
    ("arguments", "code"),
    [
        ([BIAS, "abc"], EXIT_CASE),
        (["geometry.reservoir.radius_nm", "[1.0]"], EXIT_CASE),
        # The study sets no bias of its own. The library's reset would take the model's away.
        ([BIAS, "--reset"], EXIT_CASE),
        ([BIAS, ""], EXIT_USAGE),
        ([BIAS, "null"], EXIT_USAGE),
        ([BIAS, "~"], EXIT_USAGE),
        ([BIAS], EXIT_USAGE),
        ([BIAS, "0.02", "--reset"], EXIT_USAGE),
        ([BIAS, "0.02", "--unit", "volt"], EXIT_USAGE),
        (["variables.v", ""], EXIT_USAGE),
        (["variables.v", "word"], EXIT_USAGE),
        (["variables.v", "1.0", "--expression", "2.0"], EXIT_USAGE),
    ],
)
def test_ver135_b_a_refused_set_leaves_every_file_as_it_was(
    tube: Tube, arguments: list[str], code: int, capsys: pytest.CaptureFixture[str]
) -> None:
    # The library takes nothing as a removal, so a script's empty variable deleted the value while
    # the command said that it was set.
    before = _files(tube.project.root)
    command = ["project", "set", str(tube.project.root), STUDY, *arguments]
    if code == EXIT_USAGE:
        with pytest.raises(SystemExit) as refused:
            main(command)
        assert refused.value.code == EXIT_USAGE
    else:
        assert main(command) == code
        # The file that the edit was staged in is gone once the refusal is read.
        assert ".staged" not in capsys.readouterr().err
    held = {path: at for path, at in _files(tube.project.root).items() if path.is_file()}
    assert held == {path: at for path, at in before.items() if path in held}
    assert held.keys() == {path for path in before if path.is_file()}


def test_ver135_b_a_change_names_the_problems_that_it_gives_the_project(
    tube: Tube, capsys: pytest.CaptureFixture[str]
) -> None:
    # A model's value with no default, reset, leaves its studies refused. The command said nothing.
    item, path = f"continuum/{TUBE}", "inputs.profile.path"
    [held] = [each for each in tube.project.changes("continuum", TUBE) if each.path == path]
    broken = tube.project.path("study", "broken")
    broken.write_text("models: [", encoding="utf-8")
    project = Project.open(tube.project.root)
    [stood] = project.problems()
    command = ["project", "set", str(project.root), item, path]

    assert main([*command, "--reset"]) == EXIT_OK
    [made] = [each for each in project.problems() if each != stood]
    assert made.item == STUDY
    # What stood before is not of this change's making.
    assert capsys.readouterr().out == (
        f"reset {path} of {item}\nproblem   {STUDY}: {made.message}\n"
    )
    # A change that mends the study names none.
    assert main([*command, str(held.value), "--json"]) == EXIT_OK
    assert json.loads(capsys.readouterr().out)["problems"] == []
    assert main([*command, "--reset", "--json"]) == EXIT_OK
    assert json.loads(capsys.readouterr().out)["problems"] == [made.summary()]


@pytest.fixture
def limited(monkeypatch: pytest.MonkeyPatch) -> Callable[[type[RunEvent]], None]:
    # Passes a time limit of 1 s once the command has seen an event of the kind given.
    def limit(kind: type[RunEvent]) -> None:
        now = [1000.0]

        class Passing(commands._Watched):
            def __call__(self, event: RunEvent) -> None:
                super().__call__(event)
                if isinstance(event, kind):
                    now[0] += 2.0

        monkeypatch.setattr(commands, "_Watched", Passing)
        monkeypatch.setattr(commands, "_clock", lambda: now[0])

    return limit


def test_ver135_d_a_run_at_its_limit_exits_130_and_names_the_stage_it_was_in(
    tube: Tube,
    planted: Callable[..., None],
    limited: Callable[[type[RunEvent]], None],
    capsys: pytest.CaptureFixture[str],
) -> None:
    planted(_held_in_its_solve)
    limited(Stage)
    command = ["project", "run", str(tube.project.root), TUBE, "--time-limit", "1s", "--json"]
    assert main(command) == EXIT_CANCELLED
    said = capsys.readouterr()
    assert "time limit of 1 s" in said.err and "in the stage solve" in said.err
    found = json.loads(said.out)
    assert (found["state"], found["limit_reached"]) == ("cancelled", True)
    assert found["directory"] is None and found["record"] is None and found["trust"] is None
    assert tube.project.runs.of(TUBE) == ()


def test_ver135_e_a_sweep_at_its_limit_names_the_points_that_it_keeps(
    tube: Tube,
    planted: Callable[..., None],
    limited: Callable[[type[RunEvent]], None],
    capsys: pytest.CaptureFixture[str],
) -> None:
    planted(_solves_one_point)
    limited(Progress)
    _swept(tube.project)
    command = ["project", "run", str(tube.project.root), TUBE, "--sweep", "--time-limit", "1s"]
    assert main(command) == EXIT_CANCELLED
    said = capsys.readouterr()
    [folder] = tube.project.runs.sweeps(TUBE)
    assert said.out == ""
    assert "1 of 3 points finished" in said.err and str(folder / "dataset.json") in said.err


def test_ver135_e_a_sweep_whose_process_dies_names_the_points_that_it_keeps(
    tube: Tube, planted: Callable[..., None], capsys: pytest.CaptureFixture[str]
) -> None:
    planted(_dies_after_one_point)
    _swept(tube.project)
    assert main(["project", "run", str(tube.project.root), TUBE, "--sweep"]) == EXIT_UNEXPECTED
    said = capsys.readouterr()
    [folder] = tube.project.runs.sweeps(TUBE)
    assert said.out == ""
    assert "1 of 3 points finished" in said.err and str(folder / "dataset.json") in said.err


def test_ver135_c_a_refused_run_prints_its_refusal_and_exits_with_its_code(
    tube: Tube, capsys: pytest.CaptureFixture[str]
) -> None:
    command = ["project", "run", str(tube.project.root), TUBE, "--sweep", "--json"]
    assert main(command) == EXIT_CASE
    said = capsys.readouterr()
    assert "has no sweep" in said.err
    assert json.loads(said.out)["state"] == "failed"


@pytest.mark.parametrize("limit", ["5", "0s", "-1s", "infh", "1 day"])
def test_ver135_d_a_time_limit_that_is_no_time_is_refused(tube: Tube, limit: str) -> None:
    with pytest.raises(SystemExit) as refused:
        main(["project", "run", str(tube.project.root), TUBE, f"--time-limit={limit}"])
    assert refused.value.code == EXIT_USAGE


def test_ver135_d_a_time_limit_is_read_in_its_unit() -> None:
    assert [commands._time_limit(each).seconds for each in ("90s", "1.5 min", "2h")] == [
        90.0,
        90.0,
        7200.0,
    ]


@pytest.mark.ci
def test_ver135_e_a_studys_sweep_from_the_command_gives_the_rows_of_its_dataset(
    tube: Tube, capsys: pytest.CaptureFixture[str]
) -> None:
    _swept(tube.project)
    command = ["project", "run", str(tube.project.root), TUBE, "--sweep", "--json"]
    assert main([*command, "--time-limit", "1h", "--progress"]) == EXIT_OK
    said = capsys.readouterr()
    found = json.loads(said.out)
    [folder] = tube.project.runs.sweeps(TUBE)
    assert (found["state"], found["directory"]) == ("finished", str(folder))
    assert found["dataset"]["rows"] == _plain(read_dataset(folder).summary["rows"])
    assert [row["status"] for row in found["dataset"]["rows"]] == ["ok"] * 3
    assert "point 3 of 3: ok" in said.err


def test_ver136_d_every_reading_of_a_run_ends_with_its_trust_summary(
    tube: Tube, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # Numbers with no word on how far to trust them read as numbers that nothing qualifies.
    root = tube.project.root

    def told(*arguments: str) -> str:
        assert main(list(arguments)) == EXIT_OK
        return capsys.readouterr().out

    def ends_with_its_summary(text: str, directory: Path) -> None:
        lines = trust_lines(trust_summary(RunData.open(directory)))
        assert len(lines) == 7
        assert text.splitlines()[-7:] == lines

    text = told("project", "run", str(root), TUBE)
    [run] = tube.project.runs.of(TUBE)
    ends_with_its_summary(text, run)
    ends_with_its_summary(told("inspect", str(run)), run)
    summary = _plain(trust_summary(RunData.open(run)).document())
    assert json.loads(told("inspect", str(run), "--section", "trust", "--json")) == {
        "trust": summary
    }
    assert told("inspect", str(run), "--section", "trust").splitlines() == trust_lines(
        trust_summary(RunData.open(run))
    )
    # The record as written, with nothing of the reading in it.
    written = decode_floats(json.loads((run / MANIFEST_FILENAME).read_text("utf-8")))
    assert json.loads(told("inspect", str(run), "--json")) == written

    found = json.loads(told("project", "run", str(root), TUBE, "--json"))
    assert (found["directory"], found["trust"]) == (str(run), summary)

    case, elsewhere = str(tube.project.path("study", TUBE)), tmp_path / "elsewhere"
    alone = ["run", case, "--store", str(tmp_path / "store"), "--run-dir", str(elsewhere)]
    ends_with_its_summary(told(*alone), elsewhere)
    assert set(json.loads(told(*alone, "--json"))["trust"]) == set(summary)
