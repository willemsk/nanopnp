"""VER-44: the structural solve hook, its rungs and steps, and the store key it leaves alone."""

from __future__ import annotations

import logging
import weakref
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pytest

from nanopnp import Case, Session
from nanopnp.core.stages import SolveReporting, create, walk_order
from nanopnp.geometry.pore import CylinderPore
from nanopnp.io.case import CASE_SCHEMA
from nanopnp.io.store import Store
from nanopnp.mesh.primitives import mesh_cylinder_pore
from nanopnp.numerics.measures import AXISYMMETRIC
from nanopnp.numerics.newton import DEFAULT_SETTINGS
from nanopnp.physics.interface import ModelSolution
from nanopnp.physics.registry import create as create_model
from nanopnp.pipeline.run import RunResult
from nanopnp.solve.continuation import Rung, default_ladder, electrode_potential, run_ladder

# A cylinder at 5 M, where a charged wall crowds the ions towards the packing limit.
CROWDED_CASE = (
    f"schema: {CASE_SCHEMA}\n"
    """name: crowded
geometry:
  pore: {{shape: cylinder, radius_nm: 2}}
  membrane: {{thickness_nm: 6}}
  reservoir: {{radius_nm: 10}}
electrolyte:
  species: [{{name: Na+, z: +1}}, {{name: Cl-, z: -1}}]
  concentration_M: 5.0
  temperature_K: 298.15
  parameters: willems2020_nacl
  corrections:
    diffusivity:  {{model: none}}
    mobility:     {{model: none}}
    viscosity:    {{model: none}}
    permittivity: {{model: none}}
    density:      {{model: none}}
    steric:       {{model: {steric}}}
boundary_conditions: {{bias_V: {bias_V}, ground: cis, wall_charge_C_m2: {wall_charge_C_m2}}}
physics: {physics}
numerics:
  continuation: {continuation}
  stabilisation: none
  mesh: {{size_scale: 10}}
outputs: [{outputs}]
"""
)


def _crowded(
    folder: Path,
    *,
    wall_charge_C_m2: float,
    steric: str = "none",
    hook: Recorder | None = None,
    electrostatic: bool = False,
) -> RunResult:
    physics = (
        "{model: poisson, flow: false, variable_density: false, inertia: false, "
        if electrostatic
        else "{model: epnp-ns, "
    )
    text = CROWDED_CASE.format(
        steric=steric,
        wall_charge_C_m2=wall_charge_C_m2,
        bias_V=0.0 if electrostatic else 0.02,
        physics=physics + "solid_permittivities: {membrane: 3.2}}",
        continuation="none" if electrostatic else "default_ladder",
        outputs="" if electrostatic else "current",
    )
    path = folder / "crowded.case.yaml"
    path.write_text(text, encoding="utf-8")
    return Session(Store(folder / "store")).run(Case.load(path), on_solve=hook)


def _recorded(result: RunResult) -> dict[str, Any]:
    solver = result.manifest.document()["solver"]
    assert isinstance(solver, dict)
    recorded = solver["run"]
    assert isinstance(recorded, dict)
    return recorded


@dataclass
class Recorder:
    events: list[tuple[str, tuple[object, ...]]] = field(default_factory=list)

    def rung(
        self, name: str, stage: int, index: int, total: int, reporting: bool, tolerance: float
    ) -> None:
        self.events.append(("rung", (name, stage, index, total, reporting, tolerance)))

    def step(
        self,
        iteration: int,
        residual: float,
        update: float,
        damping: float,
        trials: int,
        forced: bool,
    ) -> None:
        self.events.append(("step", (iteration, residual, update, damping, trials, forced)))

    def rung_solved(self, name: str, seconds: float, iterations: int) -> None:
        self.events.append(("solved", (name, seconds, iterations)))

    @property
    def rungs(self) -> list[tuple[object, ...]]:
        return [payload for kind, payload in self.events if kind == "rung"]

    def banded(self) -> list[tuple[tuple[object, ...], list[tuple[object, ...]]]]:
        bands: list[tuple[tuple[object, ...], list[tuple[object, ...]]]] = []
        for kind, payload in self.events:
            if kind == "rung":
                bands.append((payload, []))
            elif kind == "step":
                assert bands, "a Newton step arrived before any rung was announced"
                bands[-1][1].append(payload)
        return bands


def test_fr27_only_the_solve_stage_offers_the_reporting_capability() -> None:
    reporting = {name for name in walk_order() if isinstance(create(name), SolveReporting)}
    assert reporting == {"solve"}


def test_ver44_the_hook_sees_every_rung_and_the_steps_inside_it(
    cylindrical_pore_case: Path, tmp_path: Path
) -> None:
    hook = Recorder()
    result = Session(Store(tmp_path / "store")).run(Case.load(cylindrical_pore_case), on_solve=hook)

    bands = hook.banded()
    assert bands, "the solve emitted no rung at all"
    assert [rung[2] for rung, _ in bands] == list(range(len(bands)))
    assert {rung[3] for rung, _ in bands} == {len(bands)}
    stages = [rung[1] for rung, _ in bands]
    assert stages == sorted(stages), stages
    # The rung carries its NUM-16 tolerance, so the tests the solver applied are readable here.
    assert {rung[5] for rung, _ in bands} == {DEFAULT_SETTINGS.relative_tolerance}

    assert any(not rung[4] for rung, _ in bands), "every rung claimed to report Newton steps"
    assert any(steps for _, steps in bands), "no rung emitted any Newton step"
    for rung, steps in bands:
        if not rung[4]:
            assert not steps, f"rung {rung[0]!r} took no callback yet reported {len(steps)} steps"

    for _, steps in bands:
        assert [step[0] for step in steps] == list(range(1, len(steps) + 1))
        for _, residual, update, damping, trials, forced in steps:
            assert isinstance(residual, float) and residual >= 0.0
            assert isinstance(update, float) and update >= 0.0
            assert 0.0 < damping <= 1.0
            assert isinstance(trials, int) and trials >= 1
            assert isinstance(forced, bool)

    # The solver's own per-rung record: the last step a rung saw is the residual and iteration
    # count its newton block reports.
    ladder = result.artefacts["solve"].summary["rungs"]
    assert isinstance(ladder, list)
    recorded = {
        str(entry["rung"]): entry["newton"]
        for entry in ladder
        if isinstance(entry, dict) and isinstance(entry.get("newton"), dict)
    }
    banded = {str(rung[0]): (rung[4], steps) for rung, steps in bands}
    assert set(banded) >= set(recorded), (sorted(banded), sorted(recorded))
    for name, (reporting, steps) in banded.items():
        newton = recorded.get(name)
        if not reporting or newton is None:
            continue
        # Zero steps is a rung that converged on entry: the band reads empty, not dropped.
        assert len(steps) == newton["iterations"], (name, len(steps), newton)
        if steps:
            assert steps[-1][1] == float(newton["residual"])


def test_ver44_the_end_of_rung_call_carries_the_manifests_seconds(
    cylindrical_pore_case: Path, tmp_path: Path
) -> None:
    hook = Recorder()
    result = Session(Store(tmp_path / "store")).run(Case.load(cylindrical_pore_case), on_solve=hook)
    solved = [payload for kind, payload in hook.events if kind == "solved"]
    ladder = result.artefacts["solve"].summary["rungs"]
    assert isinstance(ladder, list)
    assert [name for name, _, _ in solved] == [entry["rung"] for entry in ladder]
    assert [seconds for _, seconds, _ in solved] == [entry["seconds"] for entry in ladder]
    assert [iterations for _, _, iterations in solved] == [
        0 if entry["newton"] is None else entry["newton"]["iterations"] for entry in ladder
    ]
    # Each rung is announced, then solved, before the next is announced.
    order = [kind for kind, _ in hook.events if kind in {"rung", "solved"}]
    assert order == ["rung", "solved"] * len(ladder)


def test_ver44_watching_a_run_moves_no_hash_and_a_cached_solve_is_silent(
    cylindrical_pore_case: Path, tmp_path: Path
) -> None:
    store = Store(tmp_path / "store")
    cold = Session(store).run(Case.load(cylindrical_pore_case))
    assert not next(record for record in cold.stages if record.name == "solve").cached

    hook = Recorder()
    warm = Session(store).run(Case.load(cylindrical_pore_case), on_solve=hook)

    assert warm.artefacts["solve"].hash == cold.artefacts["solve"].hash
    assert next(record for record in warm.stages if record.name == "solve").cached
    assert hook.events == [], "a solve served from the store reported rungs it never climbed"

    fresh = Session(Store(tmp_path / "second")).run(
        Case.load(cylindrical_pore_case), on_solve=Recorder()
    )
    assert fresh.artefacts["solve"].hash == cold.artefacts["solve"].hash


def test_ver44_the_hook_is_not_reachable_from_the_stage_key(
    cylindrical_pore_case: Path, tmp_path: Path
) -> None:
    inputs = Session(Store(tmp_path / "store")).inputs(Case.load(cylindrical_pore_case), "solve")
    bare = create("solve", workspace=tmp_path / "bare")
    assert isinstance(bare, SolveReporting)
    watched = bare.with_solve_hook(Recorder())

    assert watched.key(inputs).hash == bare.key(inputs).hash  # type: ignore[attr-defined]


# PHY-06, NUM-17, FR-25
def test_ver160_point_ions_past_the_packing_limit_are_recorded_and_warned_of_once(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    # Without the record, a result whose ions overlap reads as one whose ions do not.
    def measured(name: str, wall_charge_C_m2: float) -> tuple[dict[str, Any], list[str]]:
        caplog.clear()
        folder = tmp_path / name
        folder.mkdir()
        recorded = _recorded(_crowded(folder, wall_charge_C_m2=wall_charge_C_m2))
        said = [
            entry.getMessage()
            for entry in caplog.records
            if "packing fraction" in entry.getMessage()
        ]
        return recorded["packing_fraction"], said

    with caplog.at_level(logging.WARNING, logger="nanopnp"):
        past, warned = measured("past", -0.2)
        below, silent = measured("below", -0.1)

    assert past["maximum"] == pytest.approx(1.68, abs=0.01)
    assert past["r_nm"] == pytest.approx(2.0, abs=1e-3), "the crowding is at the wall"
    assert abs(past["z_nm"]) <= 3.0
    assert past["limit"] is None
    [message] = warned
    assert f"{past['maximum']:.4g}" in message
    assert f"z = {past['z_nm']:.6g} nm" in message

    assert 0.95 < below["maximum"] < 1.0
    assert silent == []


# NUM-18, PHY-06
def test_ver160_an_added_rung_reports_as_the_others_do(tmp_path: Path) -> None:
    # A rung that the ladder adds and no one announces would put its steps in the band below it.
    hook = Recorder()
    result = _crowded(tmp_path, wall_charge_C_m2=-0.1, steric="borukhov", hook=hook)
    recorded = _recorded(result)
    assert "packing_fraction" not in recorded

    bands = hook.banded()
    names = [str(rung[0]) for rung, _ in bands]
    assert names[-3:] == ["9-salt-1.581M", "9-salt-2.812M", "9-salt-5M"]
    assert [rung[2] for rung, _ in bands] == list(range(len(bands)))
    totals = [rung[3] for rung, _ in bands]
    assert totals == [len(bands) - 1] * (len(bands) - 2) + [len(bands)] * 2

    assert names == [entry["rung"] for entry in recorded["rungs"]]
    for (rung, steps), entry in zip(bands, recorded["rungs"], strict=True):
        if rung[4]:
            assert len(steps) == entry["newton"]["iterations"], rung[0]
    assert all(steps for _, steps in bands[-3:])


# PHY-06
def test_ver160_a_model_the_limit_holds_and_one_without_ions_record_no_packing(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    # The electrostatic model has no concentrations to measure, and must not be asked for them.
    with caplog.at_level(logging.WARNING, logger="nanopnp"):
        steric = _crowded(tmp_path, wall_charge_C_m2=0.0, steric="borukhov")
        electrostatic = _crowded(tmp_path, wall_charge_C_m2=-0.01, electrostatic=True)
    assert "packing_fraction" not in _recorded(steric)
    assert "packing_fraction" not in _recorded(electrostatic)
    assert "packing fraction" not in caplog.text


def test_num18_a_rungs_solution_is_released_before_the_next_rung_solves(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A name left on the last solution keeps its factorised matrix, and doubles the memory."""
    pore = CylinderPore(pore_radius_nm=2.0, membrane_thickness_nm=4.0, reservoir_radius_nm=6.0)
    mesh = mesh_cylinder_pore(pore, maxh_nm=3.0)
    model = create_model("pnp", concentration_M=0.05)
    solve: Callable[..., ModelSolution] = type(model).solve
    solutions: list[weakref.ref[ModelSolution]] = []
    alive: list[int] = []

    def watched(*arguments: object, **options: object) -> ModelSolution:
        alive.append(sum(each() is not None for each in solutions))
        solution = solve(*arguments, **options)
        solutions.append(weakref.ref(solution))
        return solution

    monkeypatch.setattr(type(model), "solve", watched)
    rungs = [
        Rung(
            name=str(index),
            stage=5,
            model=model,
            mesh=mesh,
            measures=AXISYMMETRIC,
            solve_kwargs={
                "potential_values": electrode_potential(
                    mesh, ground="cis", bias_V=0.01 * index, ratio=None, thermal_V=0.0257
                )
            },
        )
        for index in range(1, 4)
    ]
    run_ladder(rungs)
    assert alive == [0, 0, 0]

    # A rung that is split carries one state to the rung added before it, and no solution.
    solutions.clear()
    alive.clear()
    split = run_ladder(
        default_ladder(
            mesh,
            concentration_M=3.0,
            bias_V=0.01,
            surface_charge_C_m2=-0.02,
            solid_permittivities={"membrane": 3.2},
            charge_steps=1,
            concentration_steps=1,
        )
    )
    assert [record.name for record in split.rungs[-2:]] == ["9-salt-0.3873M", "9-salt-3M"]
    assert alive == [0] * sum(record.stage >= 3 for record in split.rungs)
