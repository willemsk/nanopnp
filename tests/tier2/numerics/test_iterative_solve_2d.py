"""NUM-22's split-preconditioned GMRES reproduces the direct solve to convergence, in 2D."""

from __future__ import annotations

from collections.abc import Callable

import ngsolve as ngs
import pytest

from nanopnp.geometry.pore import CylinderPore
from nanopnp.mesh.primitives import mesh_cylinder_pore
from nanopnp.numerics.iterative import SplitGmres
from nanopnp.numerics.linear import SpaceSolverBuilder
from nanopnp.numerics.measures import AXISYMMETRIC, Measures
from nanopnp.physics import coupled_model
from nanopnp.physics.coupled_model import CoupledModel
from nanopnp.physics.interface import ModelSolution
from nanopnp.physics.registry import create
from nanopnp.post import qoi
from nanopnp.post.indicator import axial_indicator, lumen_band

# Per-field agreement of the converged states, relative to the direct one (the plan's D4).
TOLERANCE = 1.0e-8

PORE = CylinderPore(pore_radius_nm=2.0, membrane_thickness_nm=13.0, reservoir_radius_nm=50.0)
MEMBRANE_PERMITTIVITY = {"membrane": 2.0}

# GMRES iterations a Newton step may take, against 23 to 44 measured on these solves: a
# wrong-signed Schur approximation still converges inside the 200-iteration cap, so only the
# count catches it.
STEP_ITERATIONS_WITH_FLOW = 60
STEP_ITERATIONS_WITHOUT_FLOW = 40


def _captured(
    measures: Measures | None = None, *, osmotic: float = 0.0
) -> tuple[list[SplitGmres], Callable[..., SplitGmres]]:
    built: list[SplitGmres] = []

    def build(space: object) -> SplitGmres:
        solver = SplitGmres(space, measures, osmotic=osmotic)
        built.append(solver)
        return solver

    return built, build


def _assert_step_iterations(built: list[SplitGmres], bound: int) -> None:
    counts = [count for solver in built for count in solver.iterations]
    assert counts, "the split solver was never called"
    assert max(counts) <= bound, counts


def _access_solve(solver: str | SpaceSolverBuilder) -> tuple[ModelSolution, float]:
    # The access-conductance benchmark's solve at R 50
    # (tests/tier2/post/test_access_conductance.py).
    bias_V = 0.025
    model = create(
        "pnp", classical=True, concentration_M=1.0, solid_permittivities=MEMBRANE_PERMITTIVITY
    )
    mesh = mesh_cylinder_pore(PORE, maxh_nm=PORE.reservoir_radius_nm / 12.0, wall_h_nm=0.5)
    solution = model.solve(
        mesh,
        AXISYMMETRIC,
        potential_values=mesh.BoundaryCF({"cis": 0.0, "trans": bias_V / model.scales.potential_V}),
        solver=solver,
    )
    lower, upper = lumen_band(PORE)
    indicator = axial_indicator(mesh, lower_nm=lower, upper_nm=upper)
    return solution, qoi.extract(solution, AXISYMMETRIC, indicator, bias_V=bias_V).conductance_S


def _charged_model(name: str, *, pressure_constraint: bool = False) -> CoupledModel:
    # pnp-ns is classical by its registration; pnp is told so.
    options = {"pressure_constraint": True} if pressure_constraint else {}
    if name == "pnp":
        options["classical"] = True
    return create(  # type: ignore[no-any-return]
        name, concentration_M=0.15, solid_permittivities=MEMBRANE_PERMITTIVITY, **options
    )


def _charged_solve(
    name: str, solver: str | SpaceSolverBuilder, *, pressure_constraint: bool = False
) -> ModelSolution:
    model = _charged_model(name, pressure_constraint=pressure_constraint)
    mesh = mesh_cylinder_pore(PORE, maxh_nm=PORE.reservoir_radius_nm / 12.0, wall_h_nm=0.25)
    return model.solve(
        mesh,
        AXISYMMETRIC,
        potential_values=mesh.BoundaryCF({"cis": 0.0, "trans": 0.1 / model.scales.potential_V}),
        surface_charge=ngs.CF(-1.0),
        solver=solver,
    )


def _assert_same_solve(direct: ModelSolution, split: ModelSolution) -> None:
    assert split.newton.iterations == direct.newton.iterations
    for d, s in zip(direct.state.components, split.state.components, strict=True):
        difference = s.vec.CreateVector()
        difference.data = s.vec - d.vec
        assert float(ngs.Norm(difference)) <= TOLERANCE * float(ngs.Norm(d.vec))


def test_num22_the_iterative_solve_reproduces_ver17s_direct_solve_in_2d() -> None:
    # The iteration bound catches a preconditioner gone wrong that still converges.
    built, split_builder = _captured()
    direct, direct_S = _access_solve("umfpack")
    split, split_S = _access_solve(split_builder)

    _assert_same_solve(direct, split)
    assert split_S == pytest.approx(direct_S, rel=TOLERANCE)
    _assert_step_iterations(built, STEP_ITERATIONS_WITHOUT_FLOW)


def test_num22_the_iterative_solve_reproduces_a_charged_pores_direct_solve() -> None:
    # The iteration bound catches a preconditioner gone wrong that still converges.
    built, split_builder = _captured()
    _assert_same_solve(_charged_solve("pnp", "umfpack"), _charged_solve("pnp", split_builder))
    _assert_step_iterations(built, STEP_ITERATIONS_WITHOUT_FLOW)


@pytest.mark.parametrize("splits", [False, True], ids=["whole", "split"])
@pytest.mark.parametrize("pressure_constraint", [False, True])
def test_num22_the_split_reproduces_a_five_field_direct_solve(
    pressure_constraint: bool, splits: bool, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The iteration bound catches a wrong-signed Schur approximation that still converges, and a
    # preconditioner that leaves a split pressure's osmotic part to the velocity: 140 to 158.
    monkeypatch.setattr(coupled_model, "SPLIT_PRESSURE", splits)
    model = _charged_model("pnp-ns", pressure_constraint=pressure_constraint)
    assert model.splits_pressure is splits
    built, split = _captured(AXISYMMETRIC, osmotic=model.osmotic_screening)
    direct = _charged_solve("pnp-ns", "umfpack", pressure_constraint=pressure_constraint)
    iterative = _charged_solve("pnp-ns", split, pressure_constraint=pressure_constraint)

    assert len(iterative.state.components) == 5 + pressure_constraint
    _assert_same_solve(direct, iterative)
    _assert_step_iterations(built, STEP_ITERATIONS_WITH_FLOW)
