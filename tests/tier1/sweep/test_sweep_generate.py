"""VER-123: an axis made by a recipe, by a seeded sample or from a CSV of points."""

from __future__ import annotations

import math
import re
from pathlib import Path
from typing import Any, cast

import pytest

from nanopnp.core.hashing import file_hash
from nanopnp.io.case import CaseValidationError
from nanopnp.sweep.collect import collect
from nanopnp.sweep.document import Axis, SweepDocument, linked_files, load_sweep, loads_sweep
from nanopnp.sweep.generate import Range, Sample, sampled
from nanopnp.sweep.plan import (
    SweepPlan,
    SweepPlanError,
    build_plan,
    plan_from_document,
    read_plan,
    write_plan,
)
from tests.tier1.sweep.test_sweep_plan import BASE

BIAS = "boundary_conditions.bias_V"
SALT = "electrolyte.concentration_M"
TRANS = "electrolyte.trans_concentration_M"


@pytest.fixture
def base(tmp_path: Path) -> Path:
    return _base(tmp_path, "[current]")


def _base(folder: Path, outputs: str) -> Path:
    path = folder / "base.yaml"
    path.write_text(BASE.format(mesh=folder / "pore.vol", outputs=outputs), encoding="utf-8")
    return path


def _text(axes: str) -> str:
    return f"schema: nanopnp/sweep/v0.5\nname: probe\nbase: base.yaml\naxes:\n{axes}"


def _plan(base: Path, axes: str) -> SweepPlan:
    source = base.parent / "made.sweep.yaml"
    source.write_text(_text(axes), encoding="utf-8")
    return plan_from_document(source, check_meshes=False)


def _axis(form: str, *, path: str = BIAS) -> Axis:
    return loads_sweep(_text(f"  - {{name: bias, path: {path}, {form}}}\n")).axes[0]


def _values(axis: Axis) -> list[object]:
    return [value for point in axis.points() for value in point.values()]


# -- generated steps ----------------------------------------------------------

LINEAR = "generate: {kind: linear, start: -0.15, stop: 0.15, count: 7}"
LOG = "generate: {kind: log, start: 0.01, stop: 1, count: 5}"
SYMMETRIC = "generate: {kind: symmetric, max: 0.15, count: 3}"
WITH_ZERO = "generate: {kind: symmetric, max: 0.15, count: 3, zero: true}"


@pytest.mark.parametrize(
    ("form", "expected"),
    [
        (LINEAR, [-0.15, -0.1, -0.05, 0.0, 0.05, 0.1, 0.15]),
        (LOG, [0.01, 0.0316227766017, 0.1, 0.316227766017, 1.0]),
        (SYMMETRIC, [-0.15, -0.1, -0.05, 0.05, 0.1, 0.15]),
        (WITH_ZERO, [-0.15, -0.1, -0.05, 0.0, 0.05, 0.1, 0.15]),
    ],
)
def test_ver123_a_recipe_gives_its_values_exactly_and_not_to_a_last_digit(
    form: str, expected: list[float]
) -> None:
    assert _values(_axis(form)) == expected


@pytest.mark.parametrize("form", [LINEAR, SYMMETRIC])
def test_ver123_generated_biases_pair_exactly_for_a_rectification(
    tmp_path: Path, form: str
) -> None:
    base = _base(tmp_path, "[current, rectification]")
    plan = _plan(base, f"  - {{name: bias, path: {BIAS}, {form}}}\n")
    biases = [
        sorted(float(plan.points[index].assignments[BIAS]) for index in pair) for pair in plan.pairs
    ]
    assert sorted(biases) == [[-0.15, 0.15], [-0.1, 0.1], [-0.05, 0.05]]


@pytest.mark.parametrize(
    ("form", "path", "value"),
    [(LINEAR, BIAS, 0.0), (SYMMETRIC, BIAS, 0.05), (LOG, SALT, 0.01)],
)
def test_ver123_a_generated_axis_roots_at_its_value_nearest_zero(
    form: str, path: str, value: float
) -> None:
    axis = _axis(form, path=path)
    assert _values(axis)[axis.origin] == value


def test_ver123_a_worked_out_origin_is_never_written_as_a_declared_one() -> None:
    undeclared = _axis(LINEAR)
    assert undeclared.origin == 3
    assert "origin" not in undeclared.written()
    first = _axis(f"{LINEAR}, origin: 0")
    assert first.origin == 0
    assert first.written()["origin"] == 0
    last = _axis(f"{LINEAR}, origin: 6")
    assert last.origin == 6
    assert last.written()["origin"] == 6
    assert Axis.model_validate(undeclared.written()) == undeclared


def test_ver123_a_listed_axis_is_written_as_a_file_writes_it() -> None:
    assert _axis("values: [0.05, 0.1], origin: 1").written() == {
        "name": "bias",
        "path": BIAS,
        "values": [0.05, 0.1],
        "origin": 1,
    }


@pytest.mark.parametrize(
    "form",
    [
        "generate: {kind: linear, start: 0.1, stop: 0.2, count: 1}",
        "generate: {kind: log, start: 0, stop: 1, count: 5}",
        "generate: {kind: log, start: 1, stop: 0, count: 5}",
        "generate: {kind: log, start: -0.1, stop: 0.1, count: 5}",
        f"{LINEAR}, values: [0.05]",
    ],
)
def test_ver123_a_recipe_that_gives_no_axis_is_refused_by_its_name(form: str) -> None:
    with pytest.raises(CaseValidationError, match="The axis 'bias'"):
        _axis(form)


# -- a seeded sample ----------------------------------------------------------

METHODS = ("latin_hypercube", "sobol")


def _sample(method: str, *, count: int = 8, seed: int = 7) -> str:
    return (
        f"  - name: draw\n    sample:\n      method: {method}\n      count: {count}\n"
        f"      seed: {seed}\n      ranges:\n"
        f"        {BIAS}: {{min: -0.15, max: 0.15}}\n"
        f"        {SALT}: {{min: 0.01, max: 1, scale: log}}\n"
    )


def _units(axis: Axis) -> tuple[list[float], list[float]]:
    # Each value's place in its range, 0 to 1, the second by ratio.
    points = axis.points()
    bias = [(float(point[BIAS]) + 0.15) / 0.3 for point in points]
    salt = [math.log(float(point[SALT]) / 0.01) / math.log(100.0) for point in points]
    return bias, salt


@pytest.mark.parametrize("method", METHODS)
def test_ver123_a_sample_is_planned_again_identically_from_its_seed(
    base: Path, method: str
) -> None:
    first = _plan(base, _sample(method))
    second = _plan(base, _sample(method))
    assert [point.assignments for point in first.points] == [
        point.assignments for point in second.points
    ]
    assert first.hash == second.hash
    assert _plan(base, _sample(method, seed=8)).hash != first.hash


@pytest.mark.parametrize("method", METHODS)
def test_ver123_a_sample_fills_each_range_as_its_method_says(method: str) -> None:
    axis = loads_sweep(_text(_sample(method))).axes[0]
    parts = 8 if method == "latin_hypercube" else 2
    for units in _units(axis):
        assert all(0.0 <= unit <= 1.0 for unit in units)
        held = [sum(1 for unit in units if int(unit * parts) == part) for part in range(parts)]
        assert held == [8 // parts] * parts


@pytest.mark.parametrize(
    ("method", "expected"),
    [
        (
            "latin_hypercube",
            [
                (0.090160560987, 0.0297476770751),
                (0.030648666193, 0.367779424028),
                (-0.129700475016, 0.260267209656),
                (-0.006621930583, 0.0431009535303),
            ],
        ),
        (
            "sobol",
            [
                (0.045128055476, 0.683314006649),
                (-0.104190739151, 0.0994806620427),
                (-0.057822761033, 0.132907322254),
                (0.092857871577, 0.0161634718934),
            ],
        ),
    ],
)
def test_ver123_a_seed_gives_the_recorded_points_whatever_the_sampling_library(
    method: str, expected: list[tuple[float, float]]
) -> None:
    # Recorded from SciPy 1.18.1: another library's points for one seed are another sample.
    axis = loads_sweep(_text(_sample(method, count=4))).axes[0]
    assert [(point[BIAS], point[SALT]) for point in axis.points()] == expected


def test_ver123_an_unbalanced_sobol_count_plans_with_a_warning(base: Path) -> None:
    def said(count: int) -> list[str]:
        plan = _plan(base, _sample("sobol", count=count))
        return [line for line in plan.warnings if "power of 2" in line]

    assert said(8) == []
    (line,) = said(6)
    assert "'draw'" in line


def test_ver123_a_sample_without_its_seed_is_refused() -> None:
    text = _text(_sample("sobol").replace("      seed: 7\n", ""))
    with pytest.raises(CaseValidationError, match="seed"):
        loads_sweep(text)


@pytest.mark.parametrize("method", METHODS)
def test_ver123_the_plan_and_the_dataset_record_what_draws_the_sample_again(
    base: Path, tmp_path: Path, method: str
) -> None:
    axes = _sample(method).replace(BIAS, "swapped").replace(SALT, BIAS).replace("swapped", SALT)
    axes = axes.replace("min: -0.15, max: 0.15", "min: 0.1, max: 0.2")
    plan = read_plan(write_plan(_plan(base, axes), tmp_path / "run"))
    recorded = {
        "method": method,
        "count": 8,
        "seed": 7,
        "ranges": [
            {"path": SALT, "min": 0.1, "max": 0.2, "scale": "linear"},
            {"path": BIAS, "min": 0.01, "max": 1.0, "scale": "log"},
        ],
    }
    (axis,) = cast("list[dict[str, Any]]", plan.document["axes"])
    assert axis["sample"] == recorded
    dataset = collect(plan, tmp_path / "run", members=())
    assert dataset.summary["sample"] == [{"axis": "draw", **recorded}]
    # The record alone, its ranges in their order, gives the points back.
    again = Sample(
        method=axis["sample"]["method"],
        count=axis["sample"]["count"],
        seed=axis["sample"]["seed"],
        ranges={
            each["path"]: Range(min=each["min"], max=each["max"], scale=each["scale"])
            for each in axis["sample"]["ranges"]
        },
    )
    assert list(sampled(again)) == [dict(point.assignments) for point in plan.points]


@pytest.mark.parametrize("method", METHODS)
def test_ver123_every_sampled_point_is_a_root_in_the_first_wave(base: Path, method: str) -> None:
    plan = _plan(base, _sample(method))
    assert [(point.parent, point.wave) for point in plan.points] == [(None, 0)] * 8
    (line,) = [line for line in plan.warnings if "climb" in line]
    assert "'draw'" in line
    assert "8 members" in line


def test_ver123_a_crossed_axis_chains_inside_each_sampled_point(base: Path) -> None:
    membrane = "physics.solid_permittivities.membrane"
    crossed = f"  - {{name: membrane, path: {membrane}, values: [2.0, 3.2, 4.0]}}\n"
    plan = _plan(base, _sample("sobol") + crossed)
    assert len(plan.points) == 24
    for point in plan.points:
        assert point.wave == point.coordinates[1]
        if point.coordinates[1] == 0:
            assert point.parent is None
            continue
        assert point.parent is not None
        parent = plan.points[point.parent]
        assert parent.coordinates == (point.coordinates[0], point.coordinates[1] - 1)


def test_ver123_a_sample_crossed_with_another_barrier_counts_every_member_that_climbs(
    base: Path,
) -> None:
    grounded = "  - {name: ground, path: boundary_conditions.ground, values: [cis, trans]}\n"
    plan = _plan(base, _sample("sobol") + grounded)
    assert [point.parent for point in plan.points] == [None] * 16
    (sample,) = [line for line in plan.warnings if "climb" in line]
    assert "'draw'" in sample and "16 members" in sample
    (barrier,) = [line for line in plan.warnings if "solved from scratch" in line]
    assert "'ground'" in barrier and "16 points" in barrier


def test_ver123_a_sampled_axis_that_declares_an_origin_is_refused() -> None:
    with pytest.raises(CaseValidationError, match="The axis 'draw'"):
        loads_sweep(_text(_sample("sobol") + "    origin: 0\n"))


# -- a CSV of points ----------------------------------------------------------

CSV = f"{BIAS},{SALT}\n0.05,0.1\n1e-1,0.3\n,\n-0.05,1\n"
ROWS = (
    f"  - name: points\n    assignments:\n"
    f"      - {{{BIAS}: 0.05, {SALT}: 0.1}}\n"
    f"      - {{{BIAS}: 0.1, {SALT}: 0.3}}\n"
    f"      - {{{BIAS}: -0.05, {SALT}: 1}}\n"
)
LINKED = "  - {name: points, csv: points.csv}\n"


def _identities(plan: SweepPlan) -> list[str]:
    return [point.point_id for point in plan.points]


def test_ver123_a_linked_csv_plans_to_the_points_its_rows_would_give(base: Path) -> None:
    table = base.parent / "points.csv"
    # As a spreadsheet saves it, with a byte-order mark.
    table.write_text(CSV, encoding="utf-8-sig")
    linked = _plan(base, LINKED)
    assert _identities(linked) == _identities(_plan(base, ROWS))
    assert _identities(_plan(base, f"  - {{name: points, csv: {table}}}\n")) == _identities(linked)
    (axis,) = cast("list[dict[str, Any]]", linked.document["axes"])
    assert axis["csv"] == {"file": "points.csv", "sha256": file_hash(table)}
    table.write_text(CSV.replace("0.3", "0.4"), encoding="utf-8")
    assert _plan(base, LINKED).hash != linked.hash


def test_ver123_a_planned_member_is_built_with_its_csv_gone(base: Path, tmp_path: Path) -> None:
    (base.parent / "pore.vol").write_text("mesh", encoding="utf-8")
    table = base.parent / "points.csv"
    table.write_text(CSV, encoding="utf-8")
    plan = read_plan(write_plan(_plan(base, LINKED), tmp_path / "run"))
    table.unlink()
    assert plan.case(1).boundary_conditions.bias_V == plan.points[1].assignments[BIAS]


@pytest.mark.parametrize(
    ("text", "named"),
    [
        (None, "points.csv is not there"),
        (f"{BIAS},{SALT}\n0.05,0.1\n0.1,\n", f"row 3, column {SALT}"),
        # An optional field would take a spreadsheet's error as unset.
        (f"{BIAS},{TRANS}\n0.05,null\n0.1,#N/A\n", f"#N/A in row 3, column {TRANS}"),
        (f"{BIAS},{SALT}\n0.05,0.1,7\n", "row 2"),
        (f"{BIAS},{BIAS}\n0.05,0.1\n", BIAS),
        (f"{BIAS},models.continuum\n0.05,a.yaml\n", "models.continuum"),
    ],
)
def test_ver123_a_csv_that_is_no_table_of_points_is_refused_by_its_place(
    base: Path, text: str | None, named: str
) -> None:
    if text is not None:
        (base.parent / "points.csv").write_text(text, encoding="utf-8")
    with pytest.raises(CaseValidationError, match=re.escape(named)) as refused:
        _plan(base, LINKED)
    assert "points.csv" in str(refused.value)


def test_ver123_a_sweep_whose_csv_is_gone_loads_unread_and_is_never_planned(base: Path) -> None:
    source = base.parent / "made.sweep.yaml"
    source.write_text(_text(LINKED), encoding="utf-8")
    document = load_sweep(source, read_linked=False)
    (axis,) = document.axes
    assert axis.unread
    assert axis.csv == "points.csv"
    assert axis.points() == ()
    assert axis.written() == {"name": "points", "csv": "points.csv"}
    with pytest.raises(SweepPlanError, match="points") as refused:
        build_plan(document, source=source, check_meshes=False)
    assert "points.csv" in str(refused.value)
    assert linked_files(source) == ((base.parent / "points.csv").resolve(),)


def test_ver123_an_imported_csv_is_read_no_more_and_plans_the_same(base: Path) -> None:
    table = base.parent / "points.csv"
    table.write_text(CSV, encoding="utf-8")
    source = base.parent / "made.sweep.yaml"
    linked = _plan(base, "  - {name: points, csv: points.csv, origin: 1}\n")
    imported = load_sweep(source).imported()
    table.unlink()
    assert imported.axes[0].csv is None
    assert imported.axes[0].origin == 1
    plan = build_plan(imported, source=source, check_meshes=False)
    assert _identities(plan) == _identities(linked)


# -- the plan's record --------------------------------------------------------


def test_ver123_an_axis_of_a_listed_form_keeps_its_record_and_so_its_plans_hash(
    base: Path, tmp_path: Path
) -> None:
    document: SweepDocument = loads_sweep(
        _text(
            f"  - {{name: bias, path: {BIAS}, values: [0.05, 0.1]}}\n"
            f"  - {{name: salt, assignments: [{{{SALT}: 0.1}}]}}\n"
        )
    )
    axes = document.summary()["axes"]
    assert isinstance(axes, list)
    assert [set(axis) for axis in axes] == [{"name", "paths", "length", "origin"}] * 2
    plan = _plan(base, f"  - {{name: bias, path: {BIAS}, values: [0.05, 0.1]}}\n")
    assert "sample" not in collect(plan, tmp_path / "run", members=()).summary
