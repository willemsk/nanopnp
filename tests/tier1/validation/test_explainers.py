"""VER-132: an explainer's data are the states its study declares, each under its own switches."""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import Any

import pytest
import yaml

from nanopnp.core.errors import InvalidValueError
from nanopnp.io.case import CASE_SCHEMA, CaseValidationError
from nanopnp.io.case_paths import value_at
from nanopnp.pipeline.case import load_case, resolve
from nanopnp.sweep.plan import build_plan
from nanopnp.validation.explainers import (
    STUDY_SCHEMA,
    Compiled,
    State,
    compiled,
    load_study,
    pinned,
)

SET = "willems2020_nacl"
MOBILITY = "electrolyte.corrections.mobility.concentration"
PERMITTIVITY = "electrolyte.corrections.permittivity.concentration"
VISCOSITY = "electrolyte.corrections.viscosity.concentration"
FLOW = "physics.flow"
MIGRATION = "physics.migration"
FORCE = "physics.dielectric_gradient_forces"
LOG = "numerics.log_variables"
BIAS = "boundary_conditions.bias_V"
ADVECTION = "Advection"

BASE: dict[str, Any] = {
    "schema": CASE_SCHEMA,
    "name": "small-pore",
    "geometry": {
        "pore": {"shape": "cylinder", "radius_nm": 1.5},
        "membrane": {"thickness_nm": 2.8},
        "reservoir": {"radius_nm": 12.0},
    },
    "electrolyte": {
        "species": [{"name": "Na+", "z": 1}, {"name": "Cl-", "z": -1}],
        "concentration_M": 0.15,
        "parameters": SET,
        "corrections": {
            **{
                name: {"model": SET}
                for name in ("diffusivity", "mobility", "viscosity", "permittivity", "density")
            },
            "steric": {"model": "borukhov"},
        },
    },
    "boundary_conditions": {"bias_V": 0.1},
    "physics": {"model": "epnp-ns", "solid_permittivities": {"membrane": 3.2}},
    "numerics": {"continuation": "none", "mesh": {"size_scale": 30.0}},
    "outputs": ["current", "transport_numbers"],
}

STUDY: dict[str, Any] = {
    "schema": STUDY_SCHEMA,
    "name": "small",
    "base": "small.case.yaml",
    "switches": [MIGRATION, PERMITTIVITY, VISCOSITY, FLOW, {"term": ADVECTION}],
    "axes": [{"path": BIAS, "values": [0.1, -0.1]}],
    "states": [{"when": {FLOW: False}, "set": {LOG: True}, "why": "It solves more states."}],
    "claims": [
        {
            "when": {MIGRATION: False},
            "depends_on": [PERMITTIVITY],
            "sample": 2,
            "why": "Nothing pulls an ion.",
        }
    ],
    "budget": 20,
    "confirm": ["presets", "each switch off"],
    "presets": {"full": "all", "classical": {"corrections": "none"}},
    "mesh_check": {"set": {"numerics.mesh.size_scale": 20.0}, "of": ["presets"]},
    "fields": ["concentrations", "potential", "velocity"],
    "page": ["equations", "currents", "shares", "maps"],
}


def _written(folder: Path, base: Mapping[str, Any] = BASE, **study: object) -> Path:
    (folder / "small.case.yaml").write_text(yaml.safe_dump(dict(base)), encoding="utf-8")
    path = folder / "small.yaml"
    path.write_text(yaml.safe_dump({**STUDY, **study}), encoding="utf-8")
    return path


def _compiled(folder: Path, base: Mapping[str, Any] = BASE, **study: object) -> Compiled:
    return compiled(load_study(_written(folder, base, **study)))


def _off(state: State) -> frozenset[str]:
    return frozenset(key for key, on in state.settings.items() if not on)


# VER-132 (a)
def test_ver132_each_combination_points_at_the_state_that_has_its_own_switches(
    tmp_path: Path,
) -> None:
    found = _compiled(tmp_path)
    assert len(found.combinations) == 2
    assert {len(each) for each in found.combinations} == {32}
    for point, numbers in enumerate(found.combinations):
        for number, at in enumerate(numbers):
            off = {key for bit, key in enumerate(found.study.keys) if number >> bit & 1}
            # What the equations say by hand: without the flow nothing reads the viscosity and
            # nothing carries an ion along; without migration only the permittivity is left.
            expected = set(off)
            if FLOW in off:
                expected -= {VISCOSITY, ADVECTION}
            if MIGRATION in off:
                expected &= {MIGRATION, PERMITTIVITY}
            state = found.states[at]
            assert state.point == point
            assert _off(state) == expected
            assert not state.sample
            assert state.overlays == ((0,) if FLOW in expected else ())
            assert state.assignments.get(LOG, False) is (FLOW in expected)
            assert state.assignments[BIAS] == (0.1, -0.1)[point]
    # Migration on: 2 x (2 x 2 with the flow, 1 without). Off: 2. Then the claim's samples.
    assert sum(not state.sample for state in found.states) == 2 * (2 * (4 + 1) + 2)
    samples = [state for state in found.states if state.sample]
    assert len(samples) == 2 * 2
    assert all(MIGRATION in _off(state) and state.claim == 0 for state in samples)
    assert not {state.id for state in samples} & {
        state.id for state in found.states if not state.sample
    }


# VER-132 (a)
def test_ver132_the_sweeps_solve_each_planned_state_once_and_as_it_is_written(
    tmp_path: Path,
) -> None:
    found = _compiled(tmp_path)
    for job in found.jobs():
        solved: list[str] = []
        for sweep in found.sweeps(job):
            plan = build_plan(
                sweep.document(tmp_path / "small.case.yaml", 1), base=sweep.base, check_meshes=False
            )
            for index, point in enumerate(plan.points):
                state = sweep.state(point.assignments)
                case = plan.resolved_members[index]
                for path, value in state.assignments.items():
                    assert value_at(case.document, path) == value
                # The model that is solved has the terms of the state, and no others.
                names = {term.name for term in case.declaration.kernel_terms}
                assert (ADVECTION in names) is (ADVECTION not in _off(state))
                solved.append(state.id)
        assert sorted(solved) == sorted(state.id for state in found.solved(job))
    assert [job.name for job in found.jobs()] == ["small-0", "small-1", "small-mesh-check"]


# VER-132 (a)
def test_ver132_a_state_that_a_check_refuses_before_a_solve_is_never_planned(
    tmp_path: Path,
) -> None:
    found = _compiled(
        tmp_path,
        switches=[FLOW, FORCE],
        states=[{"when": {FLOW: True}, "set": {LOG: True}, "why": "For the test."}],
        claims=[],
    )
    # The force needs the flow, so without the flow it is off, and excludes the log variables.
    assert _off(found.at(0, [FLOW])) == {FLOW, FORCE}
    assert found.at(0, [FLOW]) is found.at(0, [FLOW, FORCE])
    refused = found.at(0)
    assert f"{LOG} excludes {FORCE}" in refused.refused
    planned = [state for job in found.jobs() for state in found.solved(job)]
    assert refused not in planned
    assert found.at(0, [FORCE]) in planned


# VER-132 (a)
def test_ver132_a_study_over_its_budget_is_refused_with_its_count(tmp_path: Path) -> None:
    with pytest.raises(InvalidValueError, match=r"solves 14 states .* budget is 13"):
        _compiled(tmp_path, budget=13)


# VER-132 (a)
def test_ver132_a_switch_that_no_equation_has_is_refused(tmp_path: Path) -> None:
    # willems2020_nacl fits no wall factor for the permittivity, so its switch would do nothing.
    absent = "electrolyte.corrections.permittivity.wall"
    with pytest.raises(InvalidValueError, match=absent):
        _compiled(tmp_path, switches=[*STUDY["switches"], absent])


# VER-132 (a)
def test_ver132_the_pinned_case_holds_no_key_that_makes_a_mesh(tmp_path: Path) -> None:
    base = load_case(_written(tmp_path).parent / "small.case.yaml")
    found = pinned(base, tmp_path / "pore.msh")
    assert (found.geometry, found.structure) == (None, None)
    assert found.numerics.mesh == type(found.numerics.mesh)()
    assert found.physics == base.physics
    assert found.electrolyte == base.electrolyte
    assert resolve(found, base=tmp_path).mesh is not None
    charged = {**BASE, "boundary_conditions": {"bias_V": 0.1, "wall_charge_C_m2": -0.01}}
    charged_base = load_case(_written(tmp_path, charged).parent / "small.case.yaml")
    with pytest.raises(CaseValidationError, match="wall_charge_C_m2"):
        pinned(charged_base, tmp_path / "pore.msh")
