"""NUM-22's split-preconditioned GMRES against the direct step, on the pore's small 3D mesh."""

from __future__ import annotations

from collections.abc import Callable

import ngsolve as ngs
import pytest

from nanopnp.geometry.pore import CylinderPore
from nanopnp.mesh.primitives import mesh_cylinder_pore, mesh_cylinder_pore_3d
from nanopnp.numerics import iterative
from nanopnp.numerics.iterative import IterativeSolveError, SplitGmres
from nanopnp.numerics.linear import solve_step
from nanopnp.numerics.measures import AXISYMMETRIC, PLANAR_3D
from nanopnp.numerics.newton import DEFAULT_SETTINGS
from nanopnp.physics.registry import create
from nanopnp.physics.spaces import set_boundary_values

SMALL_PORE = CylinderPore(pore_radius_nm=2.0, membrane_thickness_nm=6.0, reservoir_radius_nm=10.0)
BIAS_V = 0.025
# Per-field agreement with the direct step, on Newton's update measure (the plan's D4).
TOLERANCE = 1.0e-8

Step = tuple[ngs.BilinearForm, ngs.GridFunction]


@pytest.fixture(scope="module")
def cold_step() -> Callable[[], Step]:
    mesh = mesh_cylinder_pore_3d(SMALL_PORE, maxh_nm=2.5, wall_h_nm=1.0)
    model = create("pnp", classical=True, concentration_M=1.0)
    bias = mesh.BoundaryCF({"cis": 0.0, "trans": BIAS_V / model.scales.potential_V})

    def build() -> Step:
        state = model.cold_state(mesh)
        set_boundary_values(state.components[0], bias, mesh.Boundaries("cis|trans"))
        form = ngs.BilinearForm(state.space)
        form += model.residual_form(state.space, PLANAR_3D, state=state)
        return form, state

    return build


def _free_residual(form: ngs.BilinearForm, state: ngs.GridFunction) -> float:
    residual = state.vec.CreateVector()
    form.Apply(state.vec, residual)
    ngs.Projector(state.space.FreeDofs(), True).Project(residual)
    return float(ngs.Norm(residual))


def test_num22_the_iterative_step_matches_the_direct_step_on_a_3d_pore(
    cold_step: Callable[[], Step],
) -> None:
    form, direct = cold_step()
    _, split = cold_step()
    start = direct.vec.CreateVector()
    start.data = direct.vec
    before = _free_residual(form, split)

    solve_step(form, direct)
    solve_step(form, split, solver=SplitGmres)

    assert _free_residual(form, split) < 1.0e-3 * before
    starts = ngs.GridFunction(direct.space)
    starts.vec.data = start
    floor = DEFAULT_SETTINGS.field_floor_ratio * max(
        float(ngs.Norm(start)), DEFAULT_SETTINGS.reference_norm
    )
    for s, d, i in zip(starts.components, direct.components, split.components, strict=True):
        difference = i.vec.CreateVector()
        difference.data = i.vec - d.vec
        assert float(ngs.Norm(difference)) / max(float(ngs.Norm(s.vec)), floor) < TOLERANCE


@pytest.mark.parametrize(
    ("constant", "value", "gate"),
    [("MAX_ITERATIONS", 3, "iteration cap"), ("TRUE_RESIDUAL_REDUCTION", 1.0e-30, "true residual")],
)
def test_num22_a_solve_short_of_its_tolerance_raises_naming_its_gate(
    cold_step: Callable[[], Step],
    monkeypatch: pytest.MonkeyPatch,
    constant: str,
    value: float,
    gate: str,
) -> None:
    form, state = cold_step()
    start = list(state.vec.FV().NumPy())
    monkeypatch.setattr(iterative, constant, value)

    with pytest.raises(IterativeSolveError, match=gate):
        solve_step(form, state, solver=SplitGmres)

    assert list(state.vec.FV().NumPy()) == start


def test_num22_a_solve_whose_gmres_breaks_down_converged_is_accepted() -> None:
    # At order 1 without the flow every free unknown is at a vertex, so the coarse solve is exact
    # and GMRES ends on an Arnoldi breakdown before it records a reduced residual.
    pore = CylinderPore(pore_radius_nm=2.0, membrane_thickness_nm=6.0, reservoir_radius_nm=10.0)
    mesh = mesh_cylinder_pore(pore, maxh_nm=2.0, wall_h_nm=0.5)
    model = create(
        "pnp",
        classical=True,
        concentration_M=1.0,
        order=1,
        solid_permittivities={"membrane": 2.0},
    )
    bias = mesh.BoundaryCF({"cis": 0.0, "trans": BIAS_V / model.scales.potential_V})
    states = []
    for solver in ("umfpack", SplitGmres):
        state = model.cold_state(mesh)
        set_boundary_values(state.components[0], bias, mesh.Boundaries("cis|trans"))
        form = ngs.BilinearForm(state.space)
        form += model.residual_form(state.space, AXISYMMETRIC.at_order(1), state=state)
        solve_step(form, state, solver=solver)
        states.append(state)

    direct, split = states
    for d, s in zip(direct.components, split.components, strict=True):
        difference = s.vec.CreateVector()
        difference.data = s.vec - d.vec
        assert float(ngs.Norm(difference)) <= TOLERANCE * float(ngs.Norm(d.vec))
