from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import zlib
from collections import Counter
from collections.abc import Mapping, Sequence
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest
import yaml

from nanopnp.api.case import Case
from nanopnp.core.errors import ComputedValueError, InvalidValueError, MissingFileError
from nanopnp.io.case_paths import value_at
from nanopnp.io.defaults import deviations
from nanopnp.io.store import Store
from nanopnp.validation import validated_range as range_module
from nanopnp.validation.validated_range import load_range
from nanopnp_dev import reference_index
from nanopnp_dev.comparison import judge as judge_module
from nanopnp_dev.comparison import marks as marks_module
from nanopnp_dev.comparison import record as record_module
from nanopnp_dev.comparison import solve as solve_module
from nanopnp_dev.comparison import tables as tables_module
from nanopnp_dev.comparison.__main__ import main
from nanopnp_dev.comparison.accepted import ROOM, Accepted, Miss, Ruling, read_accepted
from nanopnp_dev.comparison.cases import CLYA_AS, case
from nanopnp_dev.comparison.judge import (
    Comparison,
    Verdict,
    judge,
    permeability_ratio,
    validated_range,
)
from nanopnp_dev.comparison.marks import Floor, Mark, Marks, make, read_marks, write_marks
from nanopnp_dev.comparison.quantities import (
    AVERAGES,
    FLOWS,
    MARK_OF,
    POTENTIALS,
    RECTIFICATION,
    RULES,
)
from nanopnp_dev.comparison.record import (
    Record,
    Solve,
    gaps,
    markdown,
    moved,
    read_record,
    record_file,
    rejudged,
)
from nanopnp_dev.comparison.sets import (
    HELD,
    KNOWN,
    SETS,
    SHARDS,
    Key,
    Run,
    Settings,
    expected,
)
from nanopnp_dev.comparison.shapes import Point, Shard
from nanopnp_dev.comparison.tables import Tables, read_tables
from nanopnp_dev.reference_index import read_measured, read_published
from tests import REPOSITORY

# Every switch of each model that its case sets away from the validated default.
_ON = ("diffusivity", "mobility", "viscosity")
_OFF = {
    f"electrolyte.corrections.{name}.model": "none"
    for name in (*_ON, "permittivity", "density", "steric")
}
SWITCHES: dict[str, dict[str, object]] = {
    "full": {},
    "classical": {**_OFF, "physics.model": "pnp-ns"},
    "no-concentration": {
        "electrolyte.corrections.diffusivity.concentration": False,
        "electrolyte.corrections.mobility.concentration": False,
        "electrolyte.corrections.viscosity.concentration": False,
        "electrolyte.corrections.permittivity.model": "none",
        "electrolyte.corrections.density.model": "none",
    },
    "no-wall": {
        "electrolyte.corrections.diffusivity.wall": False,
        "electrolyte.corrections.mobility.wall": False,
        "electrolyte.corrections.viscosity.wall": False,
    },
    "no-steric": {"electrolyte.corrections.steric.model": "none"},
}


def test_val07_val16_no_measured_or_published_point_is_left_out_of_the_set() -> None:
    solves = [key for keys in expected("full").values() for key in keys]
    assert len(solves) == len(set(solves)) == 520
    assert Counter(key.model for key in solves) == {
        "full": 422,
        "classical": 56,
        "no-concentration": 14,
        "no-wall": 14,
        "no-steric": 14,
    }
    full = {key.at for key in solves if key.model == "full" and key.trans_M is None}
    assert set(read_measured()) <= full
    published = read_published()
    assert {salt for salt, _ in full} == {salt for salt, _ in published}
    compared = full & set(published)
    assert len(compared & KNOWN) == len(KNOWN) == 27
    assert len(compared - KNOWN) == 193
    # A solve at a bias of neither table would be compared with nothing.
    assert {at for at in full - compared if at[1] != 0.0} <= set(read_measured())


def test_val16_the_marks_are_made_at_the_registered_points_in_both_settings() -> None:
    points = [(salt, bias) for salt in (0.005, 0.05, 0.5, 3.0, 5.0) for bias in (-0.15, 0.0, 0.15)]
    solves = [key for keys in expected("marks").values() for key in keys]
    single = {name: keys for name, keys in expected("marks").items() if "mesh" not in name}
    for settings in ("default", "reference"):
        found = [key.at for keys in single.values() for key in keys if key.settings == settings]
        assert sorted(found) == points
    ladders = {(*key.at, key.mesh) for name in SETS["marks"] for key in expected("marks")[name]}
    for salt in (0.05, 3.0):
        assert {(salt, bias, mesh) for bias in (0.0, 0.15) for mesh in range(3)} <= ladders
    assert len(solves) == 42
    assert {name for names in SETS.values() for name in names} == set(SHARDS)


@pytest.mark.parametrize("model", list(SWITCHES))
def test_val10_val16_each_model_switches_off_what_it_names_and_nothing_else(model: str) -> None:
    runs = [run for runs in SHARDS.values() for run in runs if run.model == model]
    assert runs
    for run in {run.settings: run for run in runs}.values():
        document = case(run)
        found = {deviation.path: deviation.value for deviation in deviations(document)}
        reference = run.settings == "reference"
        assert found == SWITCHES[model] | (
            {"numerics.stabilisation": "willems2020"} if reference else {}
        )
        for path, value in SWITCHES[model].items():
            assert value_at(document, path) == value
        assert document.numerics.elements.model_dump() == {
            "phi": "P2",
            "c": "P2",
            "u": "P1" if reference else "P2",
            "p": "P1",
        }
        assert document.numerics.mesh.wall_h_nm == (0.05 if reference else "auto")
        assert document.numerics.mesh.size_scale == 1.0


def test_val16_a_run_is_solved_on_its_own_salt_and_the_committed_charge() -> None:
    document = case(Run("full", "default", 2.5, (-0.2, -0.1, 0.0, 0.1, 0.2)))
    assert document.electrolyte.concentration_M == 2.5
    assert document.electrolyte.trans_concentration_M is None
    assert document.boundary_conditions.bias_V == 0.0
    assert document.inputs is not None and document.inputs.charge is not None
    assert str(document.inputs.charge.path) == str(CLYA_AS.charge.resolve())
    unequal = case(SHARDS["full-0.005"][-1])
    assert unequal.electrolyte.concentration_M == 1.0
    assert unequal.electrolyte.trans_concentration_M == 0.15
    assert unequal.outputs == ["reversal_potential"]


def test_every_held_solve_is_one_of_the_full_sets_and_names_its_item() -> None:
    solves = {key for keys in expected("full").values() for key in keys}
    assert set(HELD) <= solves
    assert all(item.startswith("REV-") for item in HELD.values())


class _Session:
    """Solves nothing: each row's current is its own bias in pA, and its elements its mesh's."""

    def __init__(self, store: Store) -> None:
        self.store = store

    def sweep(
        self, case: Case, *, axis: str, values: Sequence[float], origin: int, progress: object
    ) -> SimpleNamespace:
        if case.electrolyte.concentration_M == 5.0:
            raise MissingFileError("A file is absent.")
        waves = sorted(range(len(values)), key=lambda index: abs(index - origin))
        return SimpleNamespace(rows=[self._row({axis: values[index]}) for index in waves])

    def mesh_error(
        self, case: Case, *, meshes: int, ratio: float, progress: object
    ) -> SimpleNamespace:
        bias = case.boundary_conditions.bias_V
        scales = [ratio**-index for index in reversed(range(meshes))]
        rows = [self._row({"numerics.mesh.size_scale": scale}, bias, scale) for scale in scales]
        return SimpleNamespace(rows=rows)

    def _row(
        self, assignments: Mapping[str, float], bias_V: float | None = None, scale: float = 1.0
    ) -> dict[str, object]:
        bias = next(iter(assignments.values())) if bias_V is None else bias_V
        return {
            "assignments": assignments,
            "status": "ok",
            "exit_class": 0,
            "error": None,
            "seconds": 1.0,
            "iterations": 6,
            "directory": f"{bias:g} {scale:g}",
            "quantities": {"current_A": 1e-12 * bias, "pore_charge_e": scale},
        }


@pytest.mark.parametrize("name", ["marks-default", "marks-mesh-3"])
def test_ver158_a_row_is_filed_under_the_bias_and_mesh_that_it_was_solved_at(
    name: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    read: list[str] = []

    def lowest(directory: str, store: Store) -> list[float]:
        read.append(directory)
        return [-3.0, -2.0, -1.0]

    monkeypatch.setattr(solve_module, "Session", _Session)
    monkeypatch.setattr(solve_module, "_lowest", lowest)
    path = solve_module.solve(name, tmp_path)
    shard = Shard.model_validate(json.loads(path.read_text(encoding="utf-8")))
    points = {point.key: point for point in (row.point() for row in shard.rows)}
    assert set(points) == set(expected("marks")[name])
    for key, point in points.items():
        if key.concentration_M == 5.0:
            assert point.outcome == "failed" and not point.values
            continue
        assert point.values["current_A"] == 1e-12 * key.bias_V
        assert point.values["pore_charge_e"] == pytest.approx(1.25**-key.mesh, abs=1e-12)
        assert (POTENTIALS[0] in point.values) == (key.bias_V == 0.0)
    assert read and all(directory.startswith("0 ") for directory in read)


def test_ver158_a_solve_that_cannot_be_read_back_loses_no_other_solve(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def lowest(directory: str, store: Store) -> list[float]:
        raise OSError("No space left on device")

    monkeypatch.setattr(solve_module, "Session", _Session)
    monkeypatch.setattr(solve_module, "_lowest", lowest)
    path = solve_module.solve("marks-reference-low", tmp_path)
    shard = Shard.model_validate(json.loads(path.read_text(encoding="utf-8")))
    points = {point.key: point for point in (row.point() for row in shard.rows)}
    assert set(points) == set(expected("marks")["marks-reference-low"])
    for key, point in points.items():
        assert point.outcome == ("solved" if key.bias_V else "failed")


# --- the marks, on two results written by hand -------------------------------------------------

SALTS_M = (0.005, 0.05, 0.5, 3.0, 5.0)
# How far the reference's settings move each result, and each ladder's second and third rung.
MOVED = {"current_A": 0.004, "transport_number": 0.003, "eof_m3_s": 0.01}
RUNGS = (0.0, 2.0, 1.0)


def _by_hand(key: Key) -> Point:
    """Return a solve of the marks' set whose every part is known.

    A ladder's rungs rise and then fall, so the estimate reads no order, and its bar is three
    times the largest step, six units. A unit is 1e-4 of the value at 0.05 M and 2e-4 at 3 M.
    """
    unit = RUNGS[key.mesh] * (1e-4 if key.concentration_M == 0.05 else 2e-4)
    other = key.settings == "reference"
    values = {
        "pore_charge_e": 60.0 * (1.02 if other else 1.0 + unit),
        "pore_wall_charge_e": 40.0 * (1.0 + unit),
        # Under a fifth of 50 e at 3 M, where its bar is 0.2 e.
        "pore_bulk_charge_e": 1.9 + 0.2 / 6.0 * RUNGS[key.mesh] + (0.1 if other else 0.0)
        if key.concentration_M == 3.0
        else 20.0 * (1.03 if other else 1.0 + unit),
        "cation_mean_M": 0.4 * (1.005 if other else 1.0 + unit),
        "anion_mean_M": 0.2 * (1.0 + unit),
    }
    if key.bias_V == 0.0:
        # The last is under a fifth of 25.7 mV.
        values |= {
            "potential_below_V": -0.05 * (1.01 if other else 1.0 + 3.0 * unit),
            "potential_between_V": -0.03 * (1.0 + unit),
            "potential_above_V": -0.002 - (0.0001 if other else 1e-6 * RUNGS[key.mesh]),
        }
    else:
        gain = 1.0 + (MOVED["current_A"] if other and key.bias_V > 0.0 else unit)
        values |= {
            "current_A": 1e-9 * key.bias_V * gain,
            "conductance_S": 1e-9 * gain,
            "transport_number": 0.6 + (MOVED["transport_number"] if other else unit),
            "eof_m3_s": 1e-18 * key.bias_V * (1.0 + (MOVED["eof_m3_s"] if other else unit)),
        }
    return Point(**key._asdict(), outcome="solved", elements=8000 * 2**key.mesh, values=values)


def _results(*without: Key) -> dict[Key, Point]:
    keys = [key for keys in expected("marks").values() for key in keys]
    found = {key: _by_hand(key) for key in keys}
    for key in without:
        found[key] = Point(**key._asdict(), outcome="refused", reason="packing")
    return found


def _made(points: dict[Key, Point]) -> dict[str, Mark]:
    return make(points, rtol=1e-6, element_order=2)[0]


def _three(settings: Settings, *salts_M: float) -> list[Key]:
    return [Key("full", settings, salt, bias) for salt in salts_M for bias in (-0.15, 0.0, 0.15)]


def test_ver158_a_mark_is_the_sum_of_its_five_parts() -> None:
    marks = _made(_results())
    # 3 M's ladder has the larger bar, six units of 2e-4.
    bar = 6.0 * 2e-4
    current = marks["current_A"]
    assert (current.difference, current.bar) == pytest.approx((0.004, bar), abs=1e-12)
    assert current.mark == pytest.approx(0.004 + bar, abs=1e-12)
    flow = marks["eof_m3_s"]
    assert flow.mark == pytest.approx(0.01 + bar + 4.5e-4, abs=1e-12)
    mean = marks["cation_mean_M"]
    assert mean.mark == pytest.approx(0.005 + bar + 0.007, abs=1e-12)
    assert all(
        mark.sum
        == pytest.approx(
            mark.difference
            + mark.bar_times * mark.bar
            + mark.rounding
            + mark.versions
            + mark.continuity,
            abs=1e-15,
        )
        for mark in marks.values()
    )


def test_ver158_the_rectification_counts_the_bar_of_the_current_twice() -> None:
    ratio = _made(_results())[RECTIFICATION]
    assert ratio.mark == pytest.approx(0.004 + 2.0 * 6.0 * 2e-4, abs=1e-12)


def test_ver158_the_transport_numbers_bar_is_not_divided_by_its_value() -> None:
    number = _made(_results())["transport_number"]
    assert number.bar == pytest.approx(6.0 * 2e-4, abs=1e-12)
    assert number.mark == pytest.approx(0.003 + 6.0 * 2e-4, abs=1e-12)


def test_ver158_no_mark_passes_the_fixed_one() -> None:
    points = _results()
    for key in _three("reference", 0.5):
        if key.bias_V:
            points[key].values["eof_m3_s"] *= 1.2
    flow = _made(points)["eof_m3_s"]
    assert flow.sum > 0.2 and flow.mark == flow.ceiling == 0.05


def test_ver158_a_small_charge_moves_the_floor_and_no_relative_part() -> None:
    bulk = _made(_results())["pore_bulk_charge_e"]
    assert bulk.floor is not None
    # Relative, 0.1 e and 0.2 e of 1.9 e would be 5 % and 11 %.
    assert (bulk.difference, bulk.bar) == pytest.approx((0.03, 6.0 * 1e-4), abs=1e-12)
    assert (bulk.floor.difference, bulk.floor.bar) == pytest.approx((0.1, 0.2), abs=1e-12)
    share = (0.004 + 6.0 * 2e-4) * 50.0
    assert bulk.floor.share == pytest.approx(share, abs=1e-12)
    assert bulk.floor.floor == pytest.approx(0.1 + 0.2, abs=1e-12)
    assert bulk.floor.floor > share
    assert bulk.allowed(1.9) == bulk.floor.floor
    assert bulk.allowed(-50.0) == pytest.approx(50.0 * bulk.mark, abs=1e-12)


def test_ver158_the_potentials_bar_is_that_of_the_compared_minima_at_zero_bias() -> None:
    potential = _made(_results())["potential_V"]
    assert potential.bar == pytest.approx(6.0 * 3.0 * 2e-4, abs=1e-12)
    assert potential.floor is not None
    assert potential.floor.difference == pytest.approx(1e-4, abs=1e-12)
    assert potential.floor.bar == pytest.approx(6e-6, abs=1e-12)
    assert potential.floor.floor == pytest.approx(max(25.7e-3 * 0.0052, 1.06e-4), abs=1e-12)


@pytest.mark.parametrize("settings", ["default", "reference"])
def test_ver158_a_point_that_one_setting_refuses_gives_no_part(settings: Settings) -> None:
    points = _results()
    far = Key("full", "reference", 5.0, 0.15)
    points[far].values["current_A"] *= 1.01
    assert _made(points)["current_A"].difference > 0.01
    points[far._replace(settings=settings)] = Point(
        **far._replace(settings=settings)._asdict(), outcome="refused", reason="packing"
    )
    marks, both = make(points, rtol=1e-6, element_order=2)
    assert both == 14
    assert marks["current_A"].difference == pytest.approx(0.004, abs=1e-12)
    assert marks[RECTIFICATION].compared == 4


def test_ver158_the_fixed_marks_hold_where_fewer_than_eight_points_remain() -> None:
    refused = _three("reference", 3.0, 5.0)
    marks, both = make(
        _results(*refused, Key("full", "reference", 0.5, 0.0)), rtol=1e-6, element_order=2
    )
    assert both == 8 and marks["current_A"].mark < 0.02
    marks, both = make(
        _results(*refused, *_three("reference", 0.5)[:2]), rtol=1e-6, element_order=2
    )
    assert both == 7
    assert {name: mark.mark for name, mark in marks.items()} == {
        "current_A": 0.02,
        "rectification": 0.02,
        "transport_number": 0.01,
        "eof_m3_s": 0.05,
        "cation_mean_M": 0.10,
        "anion_mean_M": 0.10,
        "potential_V": 0.10,
        "pore_charge_e": 0.10,
        "pore_wall_charge_e": 0.10,
        "pore_bulk_charge_e": 0.10,
    }
    floors = {name: mark.floor.floor for name, mark in marks.items() if mark.floor is not None}
    assert floors.pop("potential_V") == 0.5e-3
    assert set(floors.values()) == {1.0}


def test_ver158_a_refused_rung_leaves_the_other_ladders_bar_and_two_leave_none() -> None:
    rung = Key("full", "default", 3.0, 0.15, mesh=2)
    assert _made(_results(rung))["current_A"].bar == pytest.approx(6.0 * 1e-4, abs=1e-12)
    with pytest.raises(ComputedValueError, match="No ladder"):
        _made(_results(rung, rung._replace(concentration_M=0.05)))


# --- the files of the shards -------------------------------------------------------------------


def _quantities(values: Mapping[str, float]) -> dict[str, object]:
    given: dict[str, object] = {
        name: value
        for name, value in values.items()
        if name not in POTENTIALS and not name.endswith("_mean_M")
    }
    if "cation_mean_M" in values:
        given["pore_concentrations_M"] = {
            "Na+": values["cation_mean_M"],
            "Cl-": values["anion_mean_M"],
        }
    if POTENTIALS[0] in values:
        given["lowest_potentials_V"] = [values[name] for name in POTENTIALS]
    return given


def _row(point: Point, **changed: object) -> dict[str, object]:
    refused = {"gate": "packing", "quantity": "Phi", "value": 1.2, "r_nm": 2.0, "z_nm": 0.4}
    ok = point.outcome == "solved"
    return {
        **point.key._asdict(),
        "status": "ok" if ok else "failed",
        "exit_class": 0 if ok else 4,
        "error": None if ok else "PackingError: refused",
        "refusal": None if ok else refused,
        "seconds": 1.0,
        "iterations": 6,
        "warm_start": None,
        "quantities": _quantities(point.values),
        "elements": point.elements,
    } | changed


def _write(
    folder: Path,
    name: str,
    points: Mapping[Key, Point],
    *,
    changed: Mapping[Key, Mapping[str, object] | None] | None = None,
    **document: object,
) -> Path:
    """Write a set's shards to a folder; a key changed to ``None`` has no row."""
    edits = changed or {}
    for shard, keys in expected(name).items():
        rows = [
            _row(points[key], **(edits.get(key) or {}))
            for key in keys
            if not (key in edits and edits[key] is None)
        ]
        written = {
            "schema": "nanopnp/comparison-shard/v0.11",
            "shard": shard,
            "commit": "abc",
            "machine": {},
            "size_scale": 1.0,
            "rtol": 1e-6,
            "element_order": 2,
            "seconds": 1.0,
            "rows": rows,
        } | document
        (folder / f"{shard}.json").write_text(json.dumps(written), encoding="utf-8")
    return folder


def _make(folder: Path) -> tuple[int, Path]:
    out = folder / "marks.yaml"
    return main(["marks", "--from", str(folder), "--out", str(out)]), out


def test_ver158_the_marks_are_made_without_a_published_table(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def refuse(*_: object, **__: object) -> None:
        raise AssertionError("The marks read a published table.")

    for name in ("read", "read_index", "read_table", "read_published", "read_measured"):
        monkeypatch.setattr(reference_index, name, refuse)
    monkeypatch.setattr(tables_module, "read", refuse)
    monkeypatch.setattr(tables_module, "read_published", refuse)
    monkeypatch.setattr(tables_module, "read_measured", refuse)
    points = _results()
    code, out = _make(_write(tmp_path, "marks", points))
    assert code == 0
    marks = read_marks(out)
    assert marks.marks == _made(points) and not marks.fixed and marks.both == 15
    held = {point.key: point for point in marks.points}
    assert make(held, rtol=marks.rtol, element_order=marks.element_order)[0] == marks.marks


_LOST = Key("full", "reference", 0.5, 0.15)


@pytest.mark.parametrize(
    "changed",
    [
        pytest.param({_LOST: None}, id="a row left out"),
        pytest.param(
            {_LOST: {"status": "failed", "exit_class": 1, "error": "killed"}}, id="a failure"
        ),
        pytest.param(
            {_LOST: {"status": "cancelled", "exit_class": 130, "error": "cancelled"}},
            id="a cancelled solve",
        ),
    ],
)
def test_ver158_a_lost_solve_is_not_taken_for_a_refusal(
    changed: dict[Key, dict[str, object] | None], tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    code, out = _make(_write(tmp_path, "marks", _results(), changed=changed))
    assert code == 1 and not out.exists()
    assert "0.5 M and +150 mV, in the reference's settings" in caplog.text


def test_ver158_a_lost_file_is_not_taken_for_refusals(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    _write(tmp_path, "marks", _results())
    (tmp_path / "marks-reference-high.json").unlink()
    code, out = _make(tmp_path)
    assert code == 1 and not out.exists()
    assert "marks-reference-high.json" in caplog.text


def test_ver158_a_solve_that_did_not_converge_is_refused_as_a_gates_is(tmp_path: Path) -> None:
    stalled = {"status": "failed", "exit_class": 5, "error": "NewtonError: stalled"}
    code, out = _make(_write(tmp_path, "marks", _results(), changed={_LOST: stalled}))
    assert code == 0 and read_marks(out).both == 14


def test_ver158_a_trial_on_a_coarse_mesh_makes_no_marks(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    code, out = _make(_write(tmp_path, "marks", _results(), size_scale=4.0))
    assert code == 1 and not out.exists() and "coarse" in caplog.text


# --- the verdicts, on results made from the committed tables ------------------------------------

RULED = "RUL-0.0-1"
ITEM = "REV-12.03-1"


@pytest.fixture(scope="module")
def tables() -> Tables:
    return read_tables()


def _mark(name: str, mark: float, floor: float | None = None) -> Mark:
    made = (
        None
        if floor is None
        else Floor(share=floor, difference=0.0, bar=0.0, ceiling=floor, floor=floor)
    )
    rule = RULES[name]
    return Mark(
        kind=rule.kind,
        compared=1,
        difference=mark,
        bar=0.0,
        bar_times=rule.bar_times,
        rounding=0.0,
        versions=0.0,
        continuity=0.0,
        sum=mark,
        ceiling=mark,
        mark=mark,
        floor=made,
    )


# The rectification's is under the currents', so that one of its two currents can move it alone.
MARKS = Marks(
    schema="nanopnp/comparison-marks/v0.11",
    pore="clya-as",
    commits={},
    rtol=1e-6,
    element_order=2,
    both=15,
    fixed=False,
    marks={
        "current_A": _mark("current_A", 0.01),
        "rectification": _mark("rectification", 0.002),
        "transport_number": _mark("transport_number", 0.004),
        "eof_m3_s": _mark("eof_m3_s", 0.02),
        "cation_mean_M": _mark("cation_mean_M", 0.03),
        "anion_mean_M": _mark("anion_mean_M", 0.03),
        "potential_V": _mark("potential_V", 0.02, 0.3e-3),
        "pore_charge_e": _mark("pore_charge_e", 0.02, 0.5),
        "pore_wall_charge_e": _mark("pore_wall_charge_e", 0.02, 0.5),
        "pore_bulk_charge_e": _mark("pore_bulk_charge_e", 0.02, 0.5),
    },
    points=(),
)


def _as_published(name: str, tables: Tables) -> dict[Key, Point]:
    """Return a set's solves, each one the published or the measured value itself."""
    found = {}
    for key in (key for keys in expected(name).values() for key in keys):
        if key.trans_M is not None:
            values = {"reversal_potential_V": 0.06, "electrode_offset_V": -0.0485}
        else:
            flows = tables.flows[key.model].get(key.at)
            if flows is None:
                flows = {"current_A": tables.measured.get(key.at, {}).get("measured_A", 0.0)}
            values = {**flows, **(tables.averages.get(key.at, {}) if key.model == "full" else {})}
        found[key] = Point(**key._asdict(), outcome="solved", values=values)
    return found


@pytest.fixture(scope="module")
def published(tables: Tables) -> dict[Key, Point]:
    return _as_published("full", tables)


def _full(salt_M: float, bias_V: float) -> Key:
    return Key("full", "default", salt_M, bias_V)


def _compared(
    points: Mapping[Key, Point],
    tables: Tables,
    *,
    held: Mapping[Key, str] | None = None,
    accepted: Accepted | None = None,
    marks: Marks = MARKS,
) -> Comparison:
    """Return the comparison of the full set, where a key with no point is missing."""
    return Comparison(
        set="full",
        commit="abc",
        points=tuple(points.values()),
        verdicts=tuple(
            judge("full", points, marks, tables, held=held or {}, accepted=accepted or Accepted())
        ),
    )


def _moved(points: Mapping[Key, Point], key: Key, name: str, value: float) -> dict[Key, Point]:
    moved = points[key].model_copy(update={"values": {**points[key].values, name: value}})
    return {**points, key: moved}


def _refused(points: Mapping[Key, Point], key: Key) -> dict[Key, Point]:
    return {**points, key: Point(**key._asdict(), outcome="refused", reason="packing")}


def _found(compared: Comparison, table: str, key: Key) -> dict[str, Verdict]:
    return {
        one.quantity: one
        for one in compared.verdicts
        if (one.table, one.model, one.at) == (table, key.model, key.at)
    }


def test_ver158_results_equal_to_the_published_ones_pass_at_every_judged_point(
    published: dict[Key, Point], tables: Tables
) -> None:
    compared = _compared(published, tables)
    assert compared.failures() == []
    judged = [one for one in compared.verdicts if one.verdict == "pass"]
    points = Counter(one.table for one in judged if one.quantity in {"current_A", "excess"})
    assert points["VAL-16"] == 193 and points["VAL-10"] == 56
    assert sum(one.quantity == "cation_mean_M" for one in judged) == 5 * 17 + 2 * 13 + 14 * 5
    assert sum(one.quantity == POTENTIALS[0] for one in judged) == 21
    measured = [one for one in compared.verdicts if one.table == "measured"]
    currents = [one for one in measured if one.quantity == "current_A"]
    assert sum(one.verdict != "shown" for one in currents) == 300
    assert {one.bias_V for one in currents if one.verdict == "shown"} == {0.0}
    ratios = [one for one in measured if one.quantity == RECTIFICATION]
    assert len(ratios) == 150 and {one.verdict for one in ratios} == {"shown"}


@pytest.mark.parametrize(
    ("name", "bias_V"),
    [(name, 0.1) for name in (*FLOWS, *AVERAGES)] + [(name, 0.0) for name in POTENTIALS],
)
def test_ver158_each_quantity_moved_by_twice_its_mark_misses_and_by_half_passes(
    name: str, bias_V: float, published: dict[Key, Point], tables: Tables
) -> None:
    key = _full(0.15, bias_V)
    value = published[key].values[name]
    mark = MARKS.marks[MARK_OF[name]]
    step = mark.allowed(value) * (abs(value) if mark.kind == "relative" else 1.0)
    table = "VAL-16" if name in FLOWS else "VAL-17"
    for times, verdict in ((2.0, "miss"), (0.5, "pass"), (-2.0, "miss")):
        compared = _compared(_moved(published, key, name, value + times * step), tables)
        found = _found(compared, table, key)
        assert found.pop(name).verdict == verdict
        # A current moves the rectification with it, and nothing else of its solve.
        assert {one.verdict for at, one in found.items() if at != RECTIFICATION} == {"pass"}
        assert any(name in words for words in compared.failures()) == (verdict == "miss")


def test_ver158_a_rectification_is_judged_only_between_two_new_currents(
    published: dict[Key, Point], tables: Tables
) -> None:
    # Each current moves by 0.4 %, within its own mark and twice the rectification's.
    for salt, bias, verdict in ((1.0, 0.05, "miss"), (3.0, 0.01, "shown"), (3.0, 0.05, "shown")):
        key = _full(salt, bias)
        current = published[key].values["current_A"]
        compared = _compared(_moved(published, key, "current_A", 1.004 * current), tables)
        found = _found(compared, "VAL-16", key)[RECTIFICATION]
        assert found.verdict == verdict
        assert found.difference == pytest.approx(0.004, abs=1e-12)
        assert bool(compared.failures()) == (verdict == "miss")


def test_ver158_a_known_point_and_a_current_at_zero_bias_give_no_verdict(
    published: dict[Key, Point], tables: Tables
) -> None:
    known, zero = _full(0.05, 0.01), _full(1.0, 0.0)
    assert known.at in KNOWN
    moved = _moved(published, known, "current_A", 2.0 * published[known].values["current_A"])
    compared = _compared(_moved(moved, zero, "current_A", 1e-9), tables)
    assert compared.failures() == []
    assert _found(compared, "VAL-16", known)["current_A"].verdict == "shown"
    assert _found(compared, "measured", zero)["current_A"].verdict == "shown"


def test_ver158_a_shown_flow_beyond_its_mark_takes_its_point_out_of_the_range_alone(
    published: dict[Key, Point], tables: Tables
) -> None:
    key, name = _full(0.05, 0.05), "transport_number"
    assert key.at in KNOWN
    value, mark = published[key].values[name], MARKS.marks[name].mark

    def moved_by(times: float) -> tuple[str, str, bool]:
        compared = _compared(_moved(published, key, name, value + times * mark), tables)
        assert compared.failures() == []
        grid = validated_range(compared, CLYA_AS).published
        line = next(line for line in grid.lines if line.concentration_M == 0.05)
        verdict = line.verdicts[line.biases_V.index(0.05)]
        return _found(compared, "VAL-16", key)[name].verdict, verdict, grid.covers(0.05, 0.05)

    assert moved_by(2.0) == ("shown", "miss", False)
    assert moved_by(0.5) == ("shown", "pass", True)

    # A shown rectification takes out both of its points, one of them with nothing else judged.
    key = _full(3.0, 0.01)
    current = published[key].values["current_A"]

    def at_10_mv(times: float) -> dict[float, str]:
        compared = _compared(_moved(published, key, "current_A", times * current), tables)
        lines = validated_range(compared, CLYA_AS).published.lines
        line = next(line for line in lines if line.concentration_M == 3.0)
        found = zip(line.biases_V, line.verdicts, strict=True)
        return {bias: verdict for bias, verdict in found if abs(bias) == 0.01}

    assert at_10_mv(1.0) == {-0.01: "pass"}
    assert at_10_mv(1.004) == {-0.01: "miss", 0.01: "miss"}


def test_ver158_val07_a_measured_current_that_misses_fails_nothing_and_narrows_the_range(
    published: dict[Key, Point], tables: Tables
) -> None:
    # A bias that the published table does not hold, so that nothing else is judged there.
    key = _full(0.5, 0.015)
    row = tables.measured[key.at]
    allowed = max(2.0 * row["sd_A"], 0.05 * abs(row["measured_A"]))
    drawn = {}
    for times in (2.0, 0.5):
        value = row["measured_A"] + times * allowed
        compared = _compared(_moved(published, key, "current_A", value), tables)
        assert compared.failures() == []
        drawn[times] = (
            _found(compared, "measured", key)["current_A"].verdict,
            validated_range(compared, CLYA_AS).measured.covers(0.5, 0.015),
        )
    assert drawn == {2.0: ("miss", False), 0.5: ("pass", True)}


def test_ver158_val08_a_measured_rectification_carries_its_two_currents_spread(
    published: dict[Key, Point], tables: Tables
) -> None:
    key = _full(0.15, 0.1)
    by_hand = {
        key.at: {"measured_A": 220e-12, "sd_A": 11e-12},
        (0.15, -0.1): {"measured_A": -200e-12, "sd_A": 24e-12},
    }
    given = Tables(tables.flows, tables.averages, {**tables.measured, **by_hand})
    points = _moved(published, key, "current_A", 231e-12)
    points = _moved(points, key._replace(bias_V=-0.1), "current_A", -200e-12)
    found = _found(_compared(points, given), "measured", key)[RECTIFICATION]
    assert found.verdict == "shown"
    # 1.1 sqrt(0.05^2 + 0.12^2) = 1.1 x 0.13
    assert found.sd == pytest.approx(0.143, abs=1e-12)
    assert found.ours == pytest.approx(1.155, abs=1e-12)
    assert found.difference == pytest.approx(0.05, abs=1e-12)


def test_ver158_val10_the_classical_excess_passes_within_its_limit_and_with_its_sign(
    published: dict[Key, Point], tables: Tables
) -> None:
    key = Key("classical", "default", 0.005, 0.15)
    full = published[key._replace(model="full")].values["current_A"]
    excess = published[key].values["current_A"] / full - 1.0
    limit = 2.0 * 0.01 * (1.0 + excess)

    def verdict(ours: float, marks: Marks = MARKS) -> str:
        points = _moved(published, key, "current_A", full * (1.0 + ours))
        return _found(_compared(points, tables, marks=marks), "VAL-10", key)["excess"].verdict

    assert verdict(excess + 0.99 * limit) == verdict(excess - 0.99 * limit) == "pass"
    assert verdict(excess + 1.01 * limit) == verdict(excess - 1.01 * limit) == "miss"
    # A limit wide enough to reach past zero still asks for the paper's sign.
    wide = MARKS.model_copy(update={"marks": {**MARKS.marks, "current_A": _mark("current_A", 0.5)}})
    assert verdict(0.1 * excess, wide) == "pass" and verdict(-0.1 * excess, wide) == "miss"


@pytest.mark.parametrize(
    "key", [_full(3.0, 0.15), _full(0.5, 0.015), Key("classical", "default", 3.0, 0.15)]
)
def test_ver158_a_refused_solve_fails_unless_an_item_holds_it(
    key: Key, published: dict[Key, Point], tables: Tables
) -> None:
    points = _refused(published, key)
    compared = _compared(points, tables)
    assert compared.failures() and all(words.startswith("refused") for words in compared.failures())
    # What divides by a full current is refused with it, and is held with it.
    held = _compared(points, tables, held={key: ITEM})
    assert held.failures() == []
    assert {one.item for one in held.verdicts if one.verdict == "held"} == {ITEM}
    lost = {at: point for at, point in points.items() if at != key}
    missing = _compared(lost, tables, held={key: ITEM}).failures()
    assert missing and all(words.startswith("missing") for words in missing)


def _accepting(key: Key, quantity: str, difference: float) -> Accepted:
    miss = Miss(
        model=key.model,
        concentration_M=key.concentration_M,
        bias_V=key.bias_V,
        quantity=quantity,
        difference=difference,
    )
    return Accepted(rulings=(Ruling(ruling=RULED, cause="Not tested.", misses=(miss,)),))


def test_ver158_an_accepted_miss_passes_at_its_size_and_a_larger_or_another_one_fails(
    published: dict[Key, Point], tables: Tables
) -> None:
    # A transport number, whose difference and mark are absolute, so that the sizes are exact.
    key, name = _full(0.15, 0.1), "transport_number"
    value, mark = published[key].values[name], MARKS.marks[name].mark
    listed = _accepting(key, name, 2.0 * mark)

    def found(at: Key, times: float, accepted: Accepted = listed) -> tuple[str, int]:
        moved = _moved(published, at, name, published[at].values[name] + times * mark)
        compared = _compared(moved, tables, accepted=accepted)
        return _found(compared, "VAL-16", at)[name].verdict, len(compared.failures())

    assert found(key, 2.0) == found(key, 1.5) == ("accepted", 0)
    assert found(key, 2.0 + 0.5 * ROOM) == ("accepted", 0)
    assert found(key, 2.0 + 2.0 * ROOM) == ("miss", 1)
    assert found(key, -2.0) == ("miss", 1)
    assert found(key, 0.5) == ("pass", 0)
    # The list names one quantity at one point.
    assert found(_full(0.15, -0.1), 2.0) == ("miss", 1)
    assert found(key, 2.0, _accepting(key, "eof_m3_s", 1.0)) == ("miss", 1)

    # The point stays out of the range, and no open item is named for it.
    compared = _compared(_moved(published, key, name, value + 2.0 * mark), tables, accepted=listed)
    grid = validated_range(compared, CLYA_AS).published
    assert not grid.covers(0.15, 0.1)
    line = next(line for line in grid.lines if line.concentration_M == 0.15)
    at = line.biases_V.index(0.1)
    assert (line.verdicts[at], line.quantities[at], line.items) == ("miss", name, ())
    text = markdown(compared, MARKS, tables, accepted=listed)
    assert (
        f"Misses that {RULED} accepts, which fail nothing: 1." in text
        and "Likely cause: Not tested." in text
    )


def test_ver158_a_measured_current_that_misses_stays_a_miss_whatever_is_accepted(
    published: dict[Key, Point], tables: Tables
) -> None:
    key = _full(0.5, 0.015)
    points = _moved(published, key, "current_A", 1.5 * tables.measured[key.at]["measured_A"])
    compared = _compared(points, tables, accepted=_accepting(key, "current_A", 0.5))
    assert _found(compared, "measured", key)["current_A"].verdict == "miss"


def test_ver158_a_refused_ablation_is_shown_and_fails_nothing(
    published: dict[Key, Point], tables: Tables
) -> None:
    key = Key("no-steric", "default", 3.0, 0.15)
    compared = _compared(_refused(published, key), tables)
    assert compared.failures() == []
    assert {one.verdict for one in _found(compared, "ablation", key).values()} == {"refused"}


@pytest.mark.parametrize("held", [{}, {_full(3.0, 0.15): ITEM}])
def test_ver158_a_refused_solve_is_out_of_both_ranges_whether_held_or_not(
    held: dict[Key, str], published: dict[Key, Point], tables: Tables
) -> None:
    # Measured currents equal to the published ones, so that only the refusal is out.
    full = tables.flows["full"]
    near = {
        at: row | ({"measured_A": full[at]["current_A"]} if at in full else {})
        for at, row in tables.measured.items()
    }
    given = Tables(tables.flows, tables.averages, near)
    key = _full(3.0, 0.15)
    found = validated_range(_compared(_refused(published, key), given, held=held), CLYA_AS)
    for grid in (found.measured, found.published):
        assert not grid.covers(3.0, 0.15) and not grid.covers(3.0, 0.149)
        assert not grid.covers(2.9, 0.149)
        assert grid.covers(3.0, 0.1) and grid.covers(1.0, 0.149)
    line = found.published.lines[-2]
    assert line.concentration_M == 4.0
    line = next(line for line in found.published.lines if line.concentration_M == 3.0)
    at = line.biases_V.index(0.15)
    assert (line.verdicts[at], line.differences[at]) == ("refused", None)
    assert (line.items[at] if line.items else None) == held.get(key)


def test_ver158_a_rectification_that_misses_takes_both_of_its_points_out(
    published: dict[Key, Point], tables: Tables
) -> None:
    key = _full(1.0, 0.1)
    current = published[key].values["current_A"]
    compared = _compared(_moved(published, key, "current_A", 1.004 * current), tables)
    grid = validated_range(compared, CLYA_AS).published
    line = next(line for line in grid.lines if line.concentration_M == 1.0)
    for bias in (-0.1, 0.1):
        at = line.biases_V.index(bias)
        assert (line.verdicts[at], line.quantities[at]) == ("miss", RECTIFICATION)
    assert line.verdicts[line.biases_V.index(0.125)] == "pass"


def test_ver158_val09_the_reversal_potential_is_read_without_the_electrodes_part() -> None:
    assert permeability_ratio(11.5e-3, 1.0, 0.15) == pytest.approx(1.85, abs=0.005)
    # A membrane that lets cations alone through stands at V_T ln(c_cis/c_trans).
    assert permeability_ratio(0.0, 1.0, 0.15) == pytest.approx(1.0, abs=1e-12)


def _judged(folder: Path, name: str = "nightly") -> int:
    return main(["judge", name, "--from", str(folder), "--marks", str(folder / "marks.yaml")])


def test_ver158_a_lost_row_file_or_error_fails_the_set_and_a_listed_item_holds_none_of_them(
    tmp_path: Path, tables: Tables, monkeypatch: pytest.MonkeyPatch
) -> None:
    points = _as_published("nightly", tables)
    write_marks(MARKS, tmp_path / "marks.yaml")
    assert _judged(_write(tmp_path, "nightly", points)) == 0
    key = _full(1.0, 0.15)
    monkeypatch.setattr(judge_module, "HELD", {key: ITEM})
    stalled = {"status": "failed", "exit_class": 5, "error": "NewtonError: stalled"}
    assert _judged(_write(tmp_path, "nightly", points, changed={key: stalled})) == 0
    failed = {"status": "failed", "exit_class": 1, "error": "MemoryError: killed"}
    assert _judged(_write(tmp_path, "nightly", points, changed={key: None})) == 1
    assert _judged(_write(tmp_path, "nightly", points, changed={key: failed})) == 1
    (tmp_path / "nightly.json").unlink()
    assert _judged(tmp_path) == 1


def test_ver158_a_gates_refusal_of_a_value_that_is_not_finite_is_judged_as_any_other(
    tmp_path: Path, tables: Tables, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A shard's file holds null for such a value.
    points = _as_published("nightly", tables)
    write_marks(MARKS, tmp_path / "marks.yaml")
    key = _full(1.0, 0.15)
    gate = {"gate": "packing", "quantity": "Phi", "value": None, "r_nm": None, "z_nm": None}
    lost = {"status": "failed", "exit_class": 4, "error": "PackingError", "refusal": gate}
    _write(tmp_path, "nightly", points, changed={key: lost})
    assert _judged(tmp_path) == 1
    found = json.loads((tmp_path / "comparison.json").read_text(encoding="utf-8"))
    reasons = [point["reason"] for point in found["points"] if point["outcome"] == "refused"]
    assert reasons == ["packing: Phi = not finite"]
    monkeypatch.setattr(judge_module, "HELD", {key: ITEM})
    assert _judged(tmp_path) == 0


def test_ver158_nothing_is_judged_before_the_marks_are_committed(
    tmp_path: Path, tables: Tables, caplog: pytest.LogCaptureFixture
) -> None:
    assert _judged(_write(tmp_path, "nightly", _as_published("nightly", tables))) == 1
    assert "marks.yaml is absent" in caplog.text


def test_ver158_a_changed_reference_file_is_refused(tmp_path: Path) -> None:
    folder = tmp_path / "files"
    shutil.copytree(reference_index.FOLDER, folder)
    assert read_tables(folder).measured
    for name in ("currents-pnp-ns.csv", "pore-wall-integrals.csv", "radial-potential.csv"):
        whole = (folder / name).read_bytes()
        (folder / name).write_bytes(whole[:-3] + b"7" + whole[-2:])
        with pytest.raises(InvalidValueError, match="SHA-256"):
            read_tables(folder)
        (folder / name).write_bytes(whole)


# --- the committed files' form, on results made from the tables ---------------------------------


def test_ver158_the_committed_marks_are_what_their_own_points_give() -> None:
    marks = read_marks(marks_module.marks_file(CLYA_AS))
    points = {point.key: point for point in marks.points}
    assert set(points) == {key for keys in expected("marks").values() for key in keys}
    again, both = make(points, rtol=marks.rtol, element_order=marks.element_order)
    assert (both, both < marks_module.LEAST_POINTS) == (marks.both, marks.fixed)
    assert set(again) == set(marks.marks) == set(RULES)
    for name, mark in marks.marks.items():
        made, kept = again[name].model_dump(), mark.model_dump()
        assert made.pop("kind") == kept.pop("kind")
        floors = made.pop("floor") or {}, kept.pop("floor") or {}
        assert floors[0] == pytest.approx(floors[1], rel=1e-12), name
        assert made == pytest.approx(kept, rel=1e-12), name
    # Every shard was solved on one commit, and no mark passes the fixed one.
    assert set(marks.commits) == set(SETS["marks"]) and len(set(marks.commits.values())) == 1
    assert all(mark.mark <= RULES[name].ceiling for name, mark in marks.marks.items())


def test_ver158_val16_val17_the_committed_record_passes_and_a_moved_current_fails(
    tables: Tables,
) -> None:
    marks, record = read_marks(marks_module.marks_file(CLYA_AS)), read_record(record_file(CLYA_AS))
    assert set(record.points()) == {key for keys in expected("full").values() for key in keys}
    assert rejudged(record, marks, tables) == []
    points = record.points()

    def compared(points: Mapping[Key, Point]) -> Comparison:
        verdicts = judge("full", points, marks, tables)
        return Comparison(
            set="full",
            commit=record.commit,
            points=tuple(points.values()),
            verdicts=tuple(verdicts),
        )

    whole = compared(points)
    assert whole.failures() == []
    assert validated_range(whole, CLYA_AS) == load_range(CLYA_AS.name)
    # The list holds the record's own misses at their own sizes, and no other.
    found = {
        ((one.model, *one.at, one.quantity), float(f"{one.difference:.4g}"), one.item)
        for one in whole.verdicts
        if one.verdict == "accepted"
    }
    listed = {
        (miss.place, miss.difference, ruling.ruling)
        for ruling in read_accepted().rulings
        for miss in ruling.misses
    }
    assert found == listed
    assert set(record.accepted) == {ruling for _, _, ruling in listed}

    nightly = expected("nightly")["nightly"]
    key = next(key for key in nightly if key.bias_V > 0.0)
    current = points[key].values["current_A"] * (1.0 + 2.0 * marks.marks["current_A"].mark)
    failures = compared(_moved(points, key, "current_A", current)).failures()
    assert any("current_A" in words for words in failures)


@pytest.fixture
def committed(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Return a folder that the record's files and the marks are written to and read from."""
    for module in (marks_module, record_module, range_module):
        monkeypatch.setattr(module, "VALIDATION_DIR", tmp_path)
    monkeypatch.setattr(record_module, "_FOLDER", tmp_path)
    write_marks(MARKS, marks_module.marks_file(CLYA_AS))
    return tmp_path


def test_ver158_the_record_judged_again_gives_its_own_verdicts_and_range(
    committed: Path,
    published: dict[Key, Point],
    tables: Tables,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    held, missed = _full(5.0, 0.2), _full(0.5, 0.015)
    points = _refused(published, held)
    measured = tables.measured[missed.at]["measured_A"]
    points = _moved(points, missed, "current_A", 1.5 * measured)
    monkeypatch.setattr(judge_module, "HELD", {held: ITEM})
    shards = committed / "shards"
    shards.mkdir()
    _write(shards, "full", points)
    assert main(["record", "--from", str(shards)]) == 0

    record = read_record(record_file(CLYA_AS))
    assert rejudged(record, MARKS, tables) == []
    solves = {solve.key: solve for solve in record.solves}
    assert solves[held].verdicts["VAL-16"]["current_A"] == ("held", None)
    assert solves[missed].verdicts["measured"]["current_A"] == ("miss", 0.5)
    drawn = load_range(CLYA_AS.name)
    assert drawn == validated_range(_compared(record.points(), tables, held={held: ITEM}), CLYA_AS)
    assert not drawn.measured.covers(0.5, 0.015) and not drawn.published.covers(5.0, 0.199)
    line = drawn.published.lines[-1]
    assert line.items[line.biases_V.index(0.2)] == ITEM
    assert (drawn.species, drawn.temperature_K, drawn.commit) == (("Na+", "Cl-"), 298.15, "abc")

    # A value changed by hand no longer gives the verdict beside it.
    at = record.solves.index(solves[_full(1.0, 0.1)])
    edited = record.solves[at].model_copy(
        update={"values": {**record.solves[at].values, "current_A": 1e-9}}
    )
    changed = record.model_copy(
        update={"solves": (*record.solves[:at], edited, *record.solves[at + 1 :])}
    )
    assert edited.key.words() in rejudged(changed, MARKS, tables)

    # The source download has room for the files within 0.1 MB, compressed.
    names = ("clya-as-comparison.json", "clya-as-comparison.svg", "clya-as.yaml")
    sizes = {name: len(zlib.compress((committed / name).read_bytes(), 6)) for name in names}
    assert sum(sizes.values()) < 90_000, sizes


def _record_of(points: Mapping[Key, Point]) -> Record:
    return Record(
        schema="nanopnp/comparison-record/v0.11",
        pore=CLYA_AS.name,
        commit="abc",
        machine={},
        inputs={},
        seconds={},
        solves=tuple(Solve(**point.model_dump(), verdicts={}) for point in points.values()),
    )


def test_ver158_a_result_that_moves_between_two_records_is_named_and_rounding_is_not(
    published: dict[Key, Point],
) -> None:
    # A change to the solver that moved a result within its mark would pass the comparison.
    key, lost, never = _full(0.5, 0.15), _full(1.0, 0.1), _full(5.0, 0.2)
    rest, unequal = _full(1.0, 0.0), Key("full", "default", 1.0, 0.0, 0.15)
    points = _moved(published, key, "current_A", 1.2345678e-10)
    points = _moved(points, key, "transport_number", 0.99999999)
    points = _moved(points, rest, "current_A", 1e-17)
    points = _moved(points, unequal, "current_A", 1e-12)
    earlier = _record_of(_refused(points, never))
    assert moved(earlier, earlier) == []

    # One unit of the eighth digit, across a power of ten too; the current at rest; and a solve
    # that the earlier record refused.
    still = _moved(points, key, "current_A", 1.2345679e-10)
    still = _moved(still, key, "transport_number", 1.0)
    still = _moved(still, rest, "current_A", -4e-16)
    assert moved(_record_of(still), earlier) == []
    assert moved(_record_of(_refused(points, never)), earlier) == []

    named = moved(_record_of(_moved(points, key, "current_A", 1.2345680e-10)), earlier)
    assert named == [f"{key.words()}: current_A 1.2345678e-10 before, 1.234568e-10"]
    named = moved(_record_of(_moved(points, unequal, "current_A", 1.1e-12)), earlier)
    assert [unequal.words() in words for words in named] == [True]
    named = moved(_record_of(_refused(points, lost)), earlier)
    assert named == [f"{lost.words()}: refused now, packing"]
    without = {one: point for one, point in points.items() if one != lost}
    assert moved(_record_of(without), earlier) == [f"{lost.words()}: no such solve now"]
    values = {name: value for name, value in points[key].values.items() if name != "current_A"}
    emptied = points | {key: points[key].model_copy(update={"values": values})}
    named = moved(_record_of(emptied), earlier)
    assert named == [f"{key.words()}: current_A 1.2345678e-10 before, none now"]


def test_ver158_the_command_names_what_moved_since_the_committed_record(
    committed: Path, published: dict[Key, Point], capsys: pytest.CaptureFixture[str]
) -> None:
    # Read after it is written, the committed record would be compared with itself.
    key = _full(0.5, 0.15)
    shards = committed / "shards"
    shards.mkdir()
    _write(shards, "full", published)
    assert main(["record", "--from", str(shards)]) == 0
    assert "moved" not in capsys.readouterr().out
    _write(shards, "full", _moved(published, key, "transport_number", 0.5))
    assert main(["record", "--from", str(shards)]) == 0
    said = capsys.readouterr().out
    assert f"moved: {key.words()}: transport_number" in said
    assert "results moved since the last record: 1\n" in said

    # A record of an earlier schema is replaced, and nothing is said to have stayed.
    path = record_file(CLYA_AS)
    path.write_text('{"schema": "nanopnp/comparison-record/v0.10"}', encoding="utf-8")
    assert main(["record", "--from", str(shards)]) == 0
    assert "moved" not in capsys.readouterr().out
    assert read_record(path).points()[key].values["transport_number"] == 0.5


def test_ver158_no_record_is_written_where_a_solve_is_missing(
    committed: Path, published: dict[Key, Point]
) -> None:
    shards = committed / "shards"
    shards.mkdir()
    _write(shards, "full", published, changed={_full(1.0, 0.1): None})
    assert main(["record", "--from", str(shards)]) == 1
    assert sorted(path.name for path in committed.iterdir()) == ["clya-as-marks.yaml", "shards"]


def test_ver158_a_gap_is_set_beside_every_models_own_at_the_same_point(
    published: dict[Key, Point], tables: Tables
) -> None:
    at = (0.5, 0.15)
    shifts = {"full": 1.03, "classical": 1.03, "no-wall": 1.0}
    points = dict(published)
    for model, factor in shifts.items():
        key = Key(model, "default", *at)  # type: ignore[arg-type]
        value = factor * published[key].values["current_A"]
        points = _moved(points, key, "current_A", value)
    reference = Key("full", "reference", *at)
    paper = tables.flows["full"][at]["current_A"]
    marks = MARKS.model_copy(
        update={
            "points": (
                Point(**reference._asdict(), outcome="solved", values={"current_A": 1.01 * paper}),
            )
        }
    )
    found = next(
        gap
        for gap in gaps("current_A", points, marks, tables)
        if (gap.concentration_M, gap.bias_V) == at
    )
    assert found.gaps == pytest.approx(
        {
            "full": 0.03,
            "in the reference's settings": 0.01,
            "classical": 0.03,
            "no-concentration": 0.0,
            "no-wall": 0.0,
            "no-steric": 0.0,
        },
        abs=1e-12,
    )
    text = markdown(_compared(points, tables), marks, tables)
    assert "| 0.5 | +150 mV | 3 % | 1 % | 3 % | 0 % | 0 % | 0 % |" in text
    assert "miss: current_A of the full model at 1 M" not in text


# --- the jobs of ci.yml ------------------------------------------------------------------------

MODES = ("pr", "draft", "main", "full", "nightly", "comparison")


@pytest.fixture(scope="module")
def workflow() -> dict[str, dict[str, Any]]:
    path = REPOSITORY / ".github" / "workflows" / "ci.yml"
    return yaml.safe_load(path.read_text(encoding="utf-8"))["jobs"]


def _mode(workflow: dict[str, dict[str, Any]], folder: Path, **event: str) -> dict[str, str]:
    # What the job `changes` gives on an event, by running its own step.
    [script] = [step["run"] for step in workflow["changes"]["steps"] if step.get("id") == "mode"]
    given = folder / "output"
    given.write_text("", encoding="utf-8")
    unset = dict.fromkeys(("EVENT", "FULL", "EARLY", "COMPARISON", "DRAFT", "REF"), "")
    subprocess.run(
        ["bash", "-e", "-o", "pipefail", "-c", script],
        env={**os.environ, **unset, **event, "GITHUB_OUTPUT": str(given)},
        capture_output=True,
        timeout=60,
        check=True,
    )
    return dict(line.split("=", 1) for line in given.read_text(encoding="utf-8").splitlines())


def _runs(condition: str, mode: str) -> bool:
    # A job's condition in a mode, on a dispatch that is not an early one.
    python = (
        condition.replace("needs.changes.outputs.mode", repr(mode))
        .replace("github.event_name", "'workflow_dispatch'")
        .replace("!inputs.early", "True")
        .replace("always()", "True")
        .replace("&&", "and")
        .replace("||", "or")
    )
    assert re.fullmatch(r"(?:'[a-z_]+'|True|and|or|==|!=|[()\s])+", python), condition
    return bool(eval(" ".join(python.split())))


@pytest.mark.skipif(sys.platform == "win32", reason="the step runs on ubuntu, in its bash")
def test_ver158_each_set_that_ci_runs_is_the_tools_own(
    workflow: dict[str, dict[str, Any]], tmp_path: Path
) -> None:
    for name, shards in SETS.items():
        given = _mode(workflow, tmp_path, EVENT="workflow_dispatch", COMPARISON=name)
        assert (given["mode"], given["set"]) == ("comparison", name)
        assert json.loads(given["shards"]) == list(shards), name
    night = _mode(workflow, tmp_path, EVENT="schedule", REF="refs/heads/main")
    assert (night["mode"], night["set"]) == ("nightly", "nightly")
    assert json.loads(night["shards"]) == list(SETS["nightly"])
    # A release's call, a close's dispatch and a pull request solve none of it.
    for mode, event in {
        "full": {"EVENT": "push", "FULL": "true", "REF": "refs/tags/v0.11.0"},
        "main": {"EVENT": "workflow_dispatch", "COMPARISON": "none"},
        "pr": {"EVENT": "pull_request", "DRAFT": "false"},
    }.items():
        assert _mode(workflow, tmp_path, **event) == {"mode": mode, "set": "", "shards": "[]"}


def test_ver158_the_comparison_can_fail_a_night_and_runs_in_its_two_modes_alone(
    workflow: dict[str, dict[str, Any]],
) -> None:
    solving, verdict = workflow["comparison"], workflow["comparison-verdict"]
    for job in (solving, verdict):
        assert [mode for mode in MODES if _runs(job["if"], mode)] == ["nightly", "comparison"]
        assert "continue-on-error" not in job
    # A failed shard's missing file is judged, so the verdict does not wait on a success.
    assert "always()" in verdict["if"]
    assert "comparison" in verdict["needs"]
    assert {"comparison", "comparison-verdict"} <= set(workflow["nightly-issue"]["needs"])
    # And such a dispatch runs nothing else: the other jobs' conditions leave its mode out.
    others = [
        name
        for name in ("lint", "docs", "tests", "platforms", "full-matrix", "nightly", "tier3")
        if _runs(workflow[name]["if"], "comparison")
    ]
    assert others == []
