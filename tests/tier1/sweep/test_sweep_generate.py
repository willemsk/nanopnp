"""VER-123: an axis made by a recipe, by a seeded sample or from a CSV of points."""

from __future__ import annotations

from pathlib import Path

import pytest

from nanopnp.io.case import CaseValidationError
from nanopnp.sweep.document import Axis, SweepDocument, loads_sweep
from nanopnp.sweep.plan import SweepPlan, plan_from_document
from tests.tier1.sweep.test_sweep_plan import BASE

BIAS = "boundary_conditions.bias_V"
SALT = "electrolyte.concentration_M"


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


# -- the plan's record --------------------------------------------------------


def test_ver123_an_axis_of_a_listed_form_keeps_its_record_and_so_its_plans_hash() -> None:
    document: SweepDocument = loads_sweep(
        _text(
            f"  - {{name: bias, path: {BIAS}, values: [0.05, 0.1]}}\n"
            f"  - {{name: salt, assignments: [{{{SALT}: 0.1}}]}}\n"
        )
    )
    axes = document.summary()["axes"]
    assert isinstance(axes, list)
    assert [set(axis) for axis in axes] == [{"name", "paths", "length", "origin"}] * 2
