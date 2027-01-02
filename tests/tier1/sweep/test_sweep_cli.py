"""VER-38 (Tier 1): the sweep dispatch and collection surface (FR-24, IF-02, FR-23)."""

from __future__ import annotations

import json
import multiprocessing
import subprocess
import sys
from dataclasses import replace
from pathlib import Path

import pytest

from nanopnp.cli import build_parser, main
from nanopnp.core.errors import EXIT_OK
from nanopnp.core.hashing import decode_floats
from nanopnp.io.runs import RUN_RECORD_FILENAME, ArtefactRef, RunRecord, StageRecord, write_record
from nanopnp.io.store import Store
from nanopnp.numerics.gates import GateViolationError
from nanopnp.numerics.newton import NewtonDivergenceError
from nanopnp.sweep.collect import (
    DATASET_CSV,
    DATASET_FILENAME,
    collect,
    read_member,
    read_members,
)
from nanopnp.sweep.document import load_sweep, loads_sweep
from nanopnp.sweep.forecast import forecast
from nanopnp.sweep.plan import PLAN_FILENAME, plan_from_document, read_plan, write_plan
from nanopnp.sweep.run import (
    MEMBERS_DIRNAME,
    THREAD_VARIABLES,
    MemberResult,
    pin_threads,
    refusal_by_gate,
)
from tests import REPOSITORY
from tests.tier1.sweep.test_forecast import _plan as small_plan

BASE = """
schema: nanopnp/case/v0.10
name: base
inputs:
  mesh: {{path: {mesh}, format: vol, groups: {{default: interface}}}}
electrolyte:
  species: [{{name: Na+, z: +1}}, {{name: Cl-, z: -1}}]
  concentration_M: 0.1
  parameters: willems2020_nacl
boundary_conditions: {{bias_V: 0.05, ground: cis}}
physics: {{model: epnp-ns, solid_permittivities: {{membrane: 3.2}}}}
numerics: {{continuation: default_ladder}}
outputs: [current]
"""

SWEEP = """
schema: nanopnp/sweep/v0.5
name: probe
base: base.yaml
axes:
  - name: bias
    path: boundary_conditions.bias_V
    values: [-0.05, 0.05]
"""


@pytest.fixture
def planned(tmp_path: Path) -> Path:
    (tmp_path / "base.yaml").write_text(BASE.format(mesh=tmp_path / "pore.vol"), encoding="utf-8")
    (tmp_path / "sweep.yaml").write_text(SWEEP, encoding="utf-8")
    plan = plan_from_document(tmp_path / "sweep.yaml", check_meshes=False)
    return write_plan(plan, tmp_path / "run")


# -- the parser ---------------------------------------------------------------


# FR-25
def test_ver38_no_sweep_flag_changes_a_case_file_field() -> None:
    from nanopnp.io.case import CaseDocument

    fields = set(CaseDocument.model_fields) | {
        "bias_V",
        "concentration_M",
        "temperature_K",
        "model",
        "flow",
        "continuation",
        "stabilisation",
    }
    parser = build_parser()
    actions = [
        action
        for group in parser._subparsers._group_actions
        for sub in group.choices.values()
        if sub.prog.endswith("sweep")
        for nested in sub._subparsers._group_actions
        for parsed in nested.choices.values()
        for action in parsed._actions
    ]
    assert actions, "the sweep subparsers must have been walked"
    for action in actions:
        assert action.dest not in fields, (
            f"'--{action.dest}' names a case-file field; a flag duplicating one would make the "
            "manifest describe one of two disagreeing sources of truth (IF-02)"
        )


# -- the exit-code contract ---------------------------------------------------


# -- the worker initialiser ---------------------------------------------------


# QR-06
def test_ver38_the_thread_pinning_is_set_before_numpy_is_imported() -> None:
    script = (
        "import sys, json;"
        "from nanopnp.sweep.run import pin_threads;"
        "before = 'numpy' in sys.modules;"
        "found = pin_threads();"
        "print(json.dumps({'numpy_before': before, 'set': found}))"
    )
    found = subprocess.run(
        [sys.executable, "-c", script], capture_output=True, text=True, check=True
    )
    payload = json.loads(found.stdout)
    assert payload["numpy_before"] is False, (
        "importing nanopnp.sweep.run must not import numpy, or the initialiser is too late"
    )
    assert payload["set"] == dict.fromkeys(THREAD_VARIABLES, "1")


def test_ver38_a_spawned_worker_inherits_the_pinned_environment() -> None:
    context = multiprocessing.get_context("spawn")
    with context.Pool(processes=1, initializer=pin_threads) as pool:
        found = pool.apply(_environment_of_worker)
    assert found == dict.fromkeys(THREAD_VARIABLES, "1")


def _environment_of_worker() -> dict[str, str]:
    import os

    return {variable: os.environ.get(variable, "") for variable in THREAD_VARIABLES}


# -- the dataset and its export ----------------------------------------------


def _member(index: int, *, ok: bool) -> MemberResult:
    return MemberResult(
        index=index,
        point_id=f"{index:012x}",
        assignments={"boundary_conditions.bias_V": 0.05 * (1 if index else -1)},
        wave=index,
        status="ok" if ok else "failed",
        exit_class=EXIT_OK if ok else 5,
        error=None if ok else "NewtonDivergenceError: the residual grew",
        quantities=(
            {"current_A": 1.5e-11 * (1 if index else -1), "bias_V": 0.05 * (1 if index else -1)}
            if ok
            else None
        ),
        seconds=1.25,
    )


def test_ver38_the_dataset_round_trips_to_identical_values(planned: Path) -> None:
    plan = read_plan(planned)
    members = (_member(0, ok=True), _member(1, ok=True))
    artefact = collect(plan, planned.parent, members=members)
    written = decode_floats(
        json.loads((planned.parent / DATASET_FILENAME).read_text(encoding="utf-8"))
    )
    assert written["rows"] == [member.row() for member in members]
    assert artefact.summary["rows"] == written["rows"]
    assert artefact.parameters == {"name": "probe", "points": 2}
    assert artefact.inputs["plan"] == plan.hash


# QR-06
def test_ver38_a_failed_member_keeps_its_quantities_absent(planned: Path) -> None:
    plan = read_plan(planned)
    artefact = collect(plan, planned.parent, members=(_member(0, ok=True), _member(1, ok=False)))
    rows = list(artefact.summary["rows"])
    assert rows[1]["quantities"] is None
    assert rows[1]["exit_class"] == 5
    assert artefact.summary["counts"] == {"failed": 1, "ok": 1}
    assert artefact.summary["exit_classes"] == {"5": 1}


# QR-12
def test_ver38_a_rows_refusal_is_there_only_where_a_gate_refused_the_member(tmp_path: Path) -> None:
    gate = GateViolationError("packing fraction", "sum", 1.2, (1.5, -0.25))
    record = refusal_by_gate(gate)
    member = replace(_member(1, ok=False), refusal=record)
    held = read_member(member.write(tmp_path))
    assert (
        held.refusal
        == record
        == {
            "gate": "packing fraction",
            "quantity": "sum",
            "value": 1.2,
            "r_nm": 1.5,
            "z_nm": -0.25,
            "text": str(gate),
        }
    )
    both = replace(_member(2, ok=False), refusal=record, start_refusal={**record, "value": 1.1})
    again = read_member(both.write(tmp_path))
    assert again.start_refusal is not None
    assert again.start_refusal["value"] == 1.1
    assert "start_refusal" not in member.row()
    # A solve that does not converge met no gate, so nothing says that one refused it.
    assert refusal_by_gate(NewtonDivergenceError("no convergence")) is None
    assert "refusal" not in _member(1, ok=False).row()


# QR-06
def test_ver38_a_point_no_member_ran_is_a_row_and_not_a_gap(planned: Path) -> None:
    plan = read_plan(planned)
    artefact = collect(plan, planned.parent, members=(_member(0, ok=True),))
    rows = list(artefact.summary["rows"])
    assert len(rows) == 2
    assert rows[1]["status"] == "not_dispatched"
    assert rows[1]["quantities"] is None
    assert rows[1]["exit_class"] is None


def test_ver38_collect_reads_the_member_files_a_job_array_left_behind(
    planned: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["sweep", "run", str(planned), "--index", "1", "--store", str(tmp_path / "s")])
    capsys.readouterr()

    code = main(["sweep", "collect", str(planned), "--csv", "--json"])
    assert code == EXIT_OK
    summary = json.loads(capsys.readouterr().out)
    assert summary["counts"] == {"failed": 1, "not_dispatched": 1}
    rows = {int(row["index"]): row for row in summary["rows"]}
    assert rows[0]["status"] == "not_dispatched"
    assert rows[1]["status"] == "failed"
    assert (planned.parent / DATASET_FILENAME).is_file()
    assert (planned.parent / DATASET_CSV).is_file()


def test_ver23_a_trans_grounded_pair_is_oriented_by_the_biases_its_members_recorded() -> None:
    from types import SimpleNamespace

    from nanopnp.sweep.collect import _rectification

    def member(index: int, bias_V: float, current_A: float) -> MemberResult:
        return MemberResult(
            index=index,
            point_id=f"p{index}",
            assignments={"boundary_conditions.bias_V": -bias_V},
            wave=0,
            status="ok",
            quantities={"bias_V": bias_V, "current_A": current_A},
        )

    rows = {0: member(0, -0.1, -1.0e-9), 1: member(1, 0.1, 3.0e-9)}
    produced, notes = _rectification(SimpleNamespace(pairs=((0, 1),)), rows)  # type: ignore[arg-type]
    assert notes == []
    assert produced == [
        {
            "forward": 1,
            "reverse": 0,
            "forward_id": "p1",
            "reverse_id": "p0",
            "bias_V": 0.1,
            "rectification": pytest.approx(3.0),
        }
    ]


def test_ver133_currents_that_nothing_drives_or_that_cancel_give_no_rectification() -> None:
    # A ratio of two round-offs, or of two unresolved totals, reads as a rectifying pore.
    from types import SimpleNamespace

    from nanopnp.sweep.collect import _rectification

    def member(index: int, bias_V: float, **recorded: object) -> MemberResult:
        return MemberResult(
            index=index,
            point_id=f"p{index}",
            assignments={"boundary_conditions.bias_V": bias_V},
            wave=0,
            status="ok",
            quantities={"bias_V": bias_V, **recorded},
        )

    def of(plus: dict[str, object], minus: dict[str, object]) -> tuple[list[object], list[str]]:
        rows = {0: member(0, 0.15, **plus), 1: member(1, -0.15, **minus)}
        produced, notes = _rectification(SimpleNamespace(pairs=((0, 1),)), rows)  # type: ignore[arg-type]
        return [each["rectification"] for each in produced], notes

    def carried(cation_A: float, anion_A: float, checked: bool = True) -> dict[str, object]:
        return {
            "current_A": cation_A + anion_A,
            "currents_A": {"Na+": cation_A, "Cl-": anion_A},
            "routes_checked": checked,
        }

    driven, back = carried(2.0e-10, 1.0e-10), carried(-1.0e-10, -0.5e-10)
    assert of(driven, back) == ([pytest.approx(2.0)], [])
    ratios, (note,) = of(carried(2e-28, 1e-28, checked=False), carried(-1e-27, 0.0, checked=False))
    assert ratios == []
    assert "nothing drives an ion there, so its currents are round-off" in note
    for pair in (
        (carried(1.0e-10, -1.0e-10 * (1.0 - 1.0e-6)), back),
        (driven, carried(-1.0e-10, 1.0e-10 * (1.0 - 1.0e-6))),
    ):
        ratios, (note,) = of(*pair)
        assert ratios == []
        assert "too small to resolve" in note


# -- importing a CSV of points ------------------------------------------------


def test_ver123_import_writes_the_csv_rows_and_keeps_what_the_sweep_declared(
    planned: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    source = tmp_path / "linked.yaml"
    text = SWEEP.replace("    values: [-0.05, 0.05]\n", "") + (
        "    generate: {kind: linear, start: -0.05, stop: 0.05, count: 3}\n"
        "    origin: 0\n"
        "  - {name: salt, csv: salt.csv}\n"
    )
    source.write_text(text, encoding="utf-8")
    (tmp_path / "salt.csv").write_text("electrolyte.concentration_M\n0.1\n0.3\n", encoding="utf-8")
    linked = plan_from_document(source, check_meshes=False)

    out = tmp_path / "copies" / "imported.yaml"
    assert main(["sweep", "import", str(source), "--out", str(out)]) == EXIT_OK
    capsys.readouterr()
    assert main(["sweep", "import", str(source)]) == EXIT_OK
    printed = loads_sweep(capsys.readouterr().out)
    assert main(["sweep", "import", str(source), "--out", str(source)]) != EXIT_OK
    assert source.read_text(encoding="utf-8") == text

    (tmp_path / "salt.csv").unlink()
    written = load_sweep(out)
    for document in (written, printed):
        assert [axis.csv for axis in document.axes] == [None, None]
        assert document.axes[0].written()["origin"] == 0
    # The copy lies in another folder and still names its base case.
    plan = plan_from_document(out, check_meshes=False)
    assert [point.point_id for point in plan.points] == [point.point_id for point in linked.points]


# -- what a plan says of itself -----------------------------------------------


def test_ver123_plan_prints_each_axis_and_an_estimate_from_its_own_folders_members(
    cylindrical_pore_case: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sweep = tmp_path / "axes.yaml"
    sweep.write_text(
        SWEEP.replace("base.yaml", str(cylindrical_pore_case)).replace(
            "values: [-0.05, 0.05]", "generate: {kind: symmetric, max: 0.05, count: 1}"
        )
        + "  - {name: salt, csv: salt.csv, origin: 1}\n"
        "  - {name: slab, sample: {method: sobol, count: 2, seed: 7, "
        "ranges: {physics.solid_permittivities.membrane: {min: 2, max: 4}}}}\n",
        encoding="utf-8",
    )
    (tmp_path / "salt.csv").write_text("electrolyte.concentration_M\n0.1\n0.3\n", encoding="utf-8")
    folder = tmp_path / "phase1"
    command = ["sweep", "plan", str(sweep), "--no-mesh-check", "--store", str(tmp_path / "s")]
    command += ["--directory", str(folder)]
    assert main(command) == EXIT_OK
    said = capsys.readouterr().out
    assert "axis     bias: 2 value(s), mirrored steps, origin 0.05\n" in said
    assert "axis     salt: 2 value(s), rows of salt.csv, origin 0.3\n" in said
    assert "axis     slab: 2 value(s), Sobol sample, seed 7, each from scratch\n" in said
    assert "estimate No estimate yet: run the study once.\n" in said
    assert "sweep run --wave 0" in said

    plan = read_plan(folder / PLAN_FILENAME)
    stages = {
        name for point in forecast(plan, store=Store(tmp_path / "s")).points for name in point
    }
    run = tmp_path / "run-of-0"
    run.mkdir()
    recorded = [
        StageRecord(stage=name, number=1, schema="s", hash=name, cached=False, seconds=60.0)
        for name in sorted(stages)
    ]
    write_record(
        run,
        RunRecord(
            case="c",
            manifest="m",
            directory=str(run),
            store=None,
            stages=tuple(recorded),
            artefacts={"solve": ArtefactRef(schema="s", hash="h")},
            quantities={},
            field_norms={},
            files=(),
            threads=1,
        ),
    )
    replace(_member(0, ok=True), directory=str(run)).write(folder / MEMBERS_DIRNAME)
    assert main(command) == EXIT_OK
    said = capsys.readouterr().out
    assert " at 1 worker, from 1 earlier solve of this base case. Points that start" in said
    assert "         the longest point takes about " in said
    assert main([*command, "--json"]) == EXIT_OK
    payload = json.loads(capsys.readouterr().out)
    assert [axis["form"] for axis in payload["axes"]] == ["generate", "csv", "sample"]
    assert payload["workers"] == 1
    assert payload["meshes"] == {"checked": 0, "left": 0}
    assert payload["estimate"]["solves"] == 1


def test_ver162_plan_says_how_many_meshes_it_left_unchecked(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # A plan that said nothing would read as one whose every mesh had passed.
    case = REPOSITORY / "examples" / "06-pdb-to-mesh" / "deposited.case.yaml"
    sweep = tmp_path / "sizes.yaml"
    sweep.write_text(SWEEP.replace("base.yaml", str(case)), encoding="utf-8")
    command = ["sweep", "plan", str(sweep), "--store", str(tmp_path / "s")]
    assert main(command) == EXIT_OK
    assert "meshes   0 checked, 1 left to its first point\n" in capsys.readouterr().out
    assert main([*command, "--json"]) == EXIT_OK
    payload = json.loads(capsys.readouterr().out)
    assert payload["meshes"] == {"checked": 0, "left": 1}


# -- the cluster script and the runs folder -----------------------------------


@pytest.mark.parametrize(
    ("scheduler", "names"),
    [
        ("slurm", ["submit.sh", "submit.member.sbatch", "submit.collect.sbatch"]),
        ("shell", ["run.sh"]),
    ],
)
def test_ver123_script_writes_its_files_beside_the_plan_with_no_carriage_return(
    planned: Path,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    scheduler: str,
    names: list[str],
) -> None:
    command = ["sweep", "script", str(planned), "--scheduler", scheduler, "--workdir"]
    assert main([*command, str(tmp_path), "--store", str(tmp_path / "s"), "--json"]) == EXIT_OK
    written = [Path(path) for path in json.loads(capsys.readouterr().out)["scripts"]]
    assert written == [planned.parent / name for name in names]
    for path in written:
        assert b"\r" not in path.read_bytes()
    assert str(tmp_path / "s") in written[-1].read_text(encoding="utf-8")


def test_ver123_run_keeps_a_members_run_folder_where_runs_says(tmp_path: Path) -> None:
    path = write_plan(small_plan(tmp_path / "study"), tmp_path / "run")
    runs, store = tmp_path / "project-runs", tmp_path / "s"
    command = ["sweep", "run", str(path), "--index", "0", "--store", str(store)]
    assert main([*command, "--runs", str(runs)]) == EXIT_OK
    (member,) = read_members(path.parent)
    assert member.directory is not None
    assert Path(member.directory).is_relative_to(runs)
    assert (Path(member.directory) / RUN_RECORD_FILENAME).is_file()
    assert not (store / "runs").exists()
