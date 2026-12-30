"""VER-100: the mesh-error estimate's order and bar on known quantities; FR-46's command."""

from __future__ import annotations

import logging
import math
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any

import ngsolve as ngs
import pytest
import sympy as sp
from scipy.special import i0, i1

from nanopnp.api.case import Case
from nanopnp.api.results import RunData
from nanopnp.api.session import Session
from nanopnp.api.trust import trust_summary
from nanopnp.cli import main
from nanopnp.core.scaling import REFERENCE_DIFFUSIVITY_M2_S
from nanopnp.io.case import Nonlinear
from nanopnp.io.vocabulary import POTENTIAL, VELOCITY
from nanopnp.materials.electrolyte import Electrolyte
from nanopnp.mesh.primitives import AnnulusGeometry, CoupledBoundaries, CylinderGeometry
from nanopnp.numerics.measures import AXISYMMETRIC
from nanopnp.numerics.newton import NewtonSettings
from nanopnp.physics.coupled_model import CoupledModel
from nanopnp.physics.registry import create
from nanopnp.post import qoi
from nanopnp.post.mesh_error import FLOOR_TIMES_RTOL, MeshErrorEstimate, estimate
from nanopnp.sweep.collect import read_dataset
from nanopnp_dev.mms import AXIAL, RADIAL, ManufacturedSolution
from tests.tier2.api import test_reversal_potential as reversal
from tests.tier2.materials import test_mms as mms
from tests.tier2.physics import test_electroosmosis as electroosmosis

logger = logging.getLogger(__name__)

Ledger = Callable[[str, str, str, float, float], None]

ELEMENT_ORDER = 2
ORDER_BAND = (2.8, 4.5)
ESTIMATE_BAND = (0.8, 1.25)
# The default floor: ten times numerics.nonlinear.rtol's default.
DEFAULT_FLOOR = FLOOR_TIMES_RTOL * Nonlinear().rtol
TIGHT = NewtonSettings(relative_tolerance=1e-10)
LADDER_NM = tuple(0.2 * 1.5**-k for k in range(4))

# VER-14's thin regime
FLOW_DEBYE_NM = 0.2

# The Gouy-Chapman layer between coaxial electrodes: VER-100 (c).
INNER_NM, OUTER_NM, HEIGHT_NM = 2.0, 5.0, 3.0
LAYER_CONCENTRATION_M = 1.0
WALL_POTENTIAL = -2.0
ELECTRODE_POTENTIAL = 1.0
LAYER_BOUNDARIES = CoupledBoundaries(potential="wall|bulk|cis|trans", concentration="cis|trans")

# VER-17's pore through the case path: VER-100 (d).
PORE_CONCENTRATION_M = 1.0
PORE_BIAS_V = 0.025
PORE_ORDER_BAND = (1.2, 2.8)
# The reference mesh: a wall of 0.0148 nm, which a grading of 0.1 moves by 5.0e-6 of the current.
REFERENCE_MAXH_NM = 1.233
REFERENCE_WALL_H_NM = 0.0148
SAME_RUN = 1e-12


def _sizes(elements: tuple[int, ...]) -> tuple[float, ...]:
    return tuple(count**-0.5 for count in elements)


def _error_order(values: tuple[float, ...], elements: tuple[int, ...], exact: float) -> float:
    sizes = _sizes(elements)
    first, last = abs(values[0] - exact), abs(values[-1] - exact)
    return math.log(first / last) / math.log(sizes[0] / sizes[-1])


def _log(mark: str, found: MeshErrorEstimate, exact: float) -> None:
    logger.info(
        "%s: elements %s, orders %s, verdict %s, estimate/true %.4f, true/bar %.3f",
        mark,
        found.elements,
        found.orders,
        found.verdict,
        found.estimate / abs(found.value - exact),
        abs(found.value - exact) / found.bar,
    )


def _assert_orders(found: MeshErrorEstimate, mark: str, ledger: Ledger) -> None:
    orders = [order for order in found.orders if order is not None]
    assert orders, f"{mark}: no order read: {found}"
    ledger("VER-100", f"{mark} order", "order", min(orders), ORDER_BAND[0])
    assert all(ORDER_BAND[0] <= order <= ORDER_BAND[1] for order in orders), found.orders


def _assert_bar_holds(found: MeshErrorEstimate, exact: float, mark: str, ledger: Ledger) -> None:
    ratio = abs(found.value - exact) / found.bar
    ledger("VER-100", f"{mark} error over bar", "error", ratio, 1.0)
    assert ratio <= 1.0, f"{mark}: the true error is {ratio:.3f} of the bar"


def _assert_estimate_in_band(found: MeshErrorEstimate, exact: float) -> None:
    share = found.estimate / abs(found.value - exact)
    assert ESTIMATE_BAND[0] <= share <= ESTIMATE_BAND[1], share


# VER-14
@pytest.fixture(scope="module")
def flow_ladder() -> tuple[tuple[float, ...], tuple[int, ...]]:
    values: list[float] = []
    elements: list[int] = []
    for maxh_nm in LADDER_NM:
        mesh = CylinderGeometry(
            radius_nm=electroosmosis.RADIUS_NM, length_nm=electroosmosis.LENGTH_NM
        ).generate(maxh_nm=maxh_nm, wall_h_nm=maxh_nm / 4.0)
        space = ngs.VectorH1(mesh, order=2, dirichlet="wall", dirichletx="axis|end")
        velocity, _ = electroosmosis.stokes_flow(mesh, AXISYMMETRIC, FLOW_DEBYE_NM, space)
        values.append(ngs.Integrate(velocity[1] * ngs.x, mesh, order=8))
        elements.append(mesh.ne)
    return tuple(values), tuple(elements)


def _exact_flow_rate() -> float:
    radius, debye = electroosmosis.RADIUS_NM, FLOW_DEBYE_NM
    ratio = radius / debye
    return (
        electroosmosis.FIELD
        * electroosmosis.ZETA
        * electroosmosis.LENGTH_NM
        * (radius * debye * i1(ratio) / i0(ratio) - radius**2 / 2.0)
    )


def test_ver100_a_flow_rate_is_asymptotic_and_its_bar_holds(
    flow_ladder: tuple[tuple[float, ...], tuple[int, ...]], ledger: Ledger
) -> None:
    values, elements = flow_ladder
    exact = _exact_flow_rate()
    found = estimate(values, elements, floor=1e-10, element_order=ELEMENT_ORDER)
    _log("(a)", found, exact)
    _assert_orders(found, "(a)", ledger)
    assert found.verdict == "asymptotic"
    _assert_estimate_in_band(found, exact)
    _assert_bar_holds(found, exact, "(a)", ledger)


# VER-18
@pytest.fixture(scope="module")
def manufactured_ladder() -> tuple[tuple[float, ...], tuple[int, ...], float]:
    manufactured = ManufacturedSolution.polynomial(mms._model())
    model = manufactured.model
    assert isinstance(model, CoupledModel)
    exact = manufactured.coefficient_functions()
    sources = manufactured.source_functions(mms.AXISYMMETRIC)
    values: list[float] = []
    elements: list[int] = []
    for maxh_nm in mms.MESH_SIZES_NM:
        mesh = CylinderGeometry(radius_nm=mms.RADIUS_NM, length_nm=mms.LENGTH_NM).generate(
            maxh_nm=maxh_nm
        )
        solution = model.solve(
            mesh,
            mms.AXISYMMETRIC,
            boundaries=mms.BOUNDARIES,
            potential_values=exact[POTENTIAL],
            concentration_values={species: exact[f"c_{species}"] for species in model.species},
            velocity_values=exact[VELOCITY],
            sources=sources,
            settings=TIGHT,
        )
        values.append(ngs.Integrate(solution.component(VELOCITY)[1] * ngs.x, mesh, order=8))
        elements.append(mesh.ne)
    assert manufactured.velocity is not None
    integral = sp.integrate(
        manufactured.velocity[1] * RADIAL,
        (RADIAL, 0, mms.RADIUS_NM),
        (AXIAL, 0, mms.LENGTH_NM),
    )
    return tuple(values), tuple(elements), float(integral)


def test_ver100_b_three_meshes_take_the_factor_three_and_the_floor_reads_none(
    manufactured_ladder: tuple[tuple[float, ...], tuple[int, ...], float], ledger: Ledger
) -> None:
    values, elements, exact = manufactured_ladder
    found = estimate(values, elements, floor=FLOOR_TIMES_RTOL * 1e-10, element_order=2)
    _log("(b)", found, exact)
    _assert_orders(found, "(b)", ledger)
    assert found.safety_factor == 3.0
    _assert_bar_holds(found, exact, "(b)", ledger)

    floored = estimate(values, elements, floor=DEFAULT_FLOOR, element_order=ELEMENT_ORDER)
    _log("(b) floored", floored, exact)
    assert floored.verdict == "floor"
    assert abs(floored.value - exact) <= floored.bar


# The layer between coaxial electrodes
def _layer_potential_at(height_nm: float, debye_nm: float) -> float:
    t = math.tanh(WALL_POTENTIAL / 4.0) * math.exp(-height_nm / debye_nm)
    return 2.0 * math.log((1.0 + t) / (1.0 - t))


def _layer_potential(debye_nm: float) -> ngs.CoefficientFunction:
    t = math.tanh(WALL_POTENTIAL / 4.0) * ngs.exp(-ngs.y / debye_nm)
    return 2.0 * ngs.log((1.0 + t) / (1.0 - t))


def _exact_layer_current(model: CoupledModel) -> float:
    debye = model.scales.debye_length_nm
    top = _layer_potential_at(HEIGHT_NM, debye)
    total = 0.0
    for ion in model.electrolyte.species:
        z = ion.valence
        integral = HEIGHT_NM + 2.0 * debye * (
            math.exp(-z * WALL_POTENTIAL / 2.0) - math.exp(-z * top / 2.0)
        )
        total += z**2 * (ion.diffusivity_0 / REFERENCE_DIFFUSIVITY_M2_S) * integral
    dimensionless = 2.0 * math.pi * ELECTRODE_POTENTIAL / math.log(INNER_NM / OUTER_NM) * total
    return dimensionless * model.scales.current_A


@pytest.fixture(scope="module")
def layer_ladder() -> tuple[tuple[float, ...], tuple[int, ...], float]:
    model = create(
        "pnp",
        electrolyte=Electrolyte.from_parameter_file(),
        classical=True,
        concentration_M=LAYER_CONCENTRATION_M,
        fluid="electrolyte",
    )
    assert isinstance(model, CoupledModel)
    debye = model.scales.debye_length_nm
    psi = _layer_potential(debye)
    potential = psi + ELECTRODE_POTENTIAL * ngs.log(ngs.x / OUTER_NM) / math.log(
        INNER_NM / OUTER_NM
    )
    concentrations = {ion.name: ngs.exp(-ion.valence * psi) for ion in model.electrolyte.species}
    values: list[float] = []
    elements: list[int] = []
    for maxh_nm in LADDER_NM:
        mesh = AnnulusGeometry(
            inner_radius_nm=INNER_NM, outer_radius_nm=OUTER_NM, height_nm=HEIGHT_NM
        ).generate(maxh_nm=maxh_nm)
        solution = model.solve(
            mesh,
            AXISYMMETRIC,
            boundaries=LAYER_BOUNDARIES,
            potential_values=potential,
            concentration_values=concentrations,
            settings=TIGHT,
        )
        currents = qoi.reaction_flux_currents(solution, "cis", measures=AXISYMMETRIC)
        values.append(qoi.total_current(currents))
        elements.append(mesh.ne)
    return tuple(values), tuple(elements), _exact_layer_current(model)


def test_ver100_c_a_current_converges_at_fourth_order_and_its_bar_holds(
    layer_ladder: tuple[tuple[float, ...], tuple[int, ...], float], ledger: Ledger
) -> None:
    values, elements, exact = layer_ladder
    found = estimate(values, elements, floor=FLOOR_TIMES_RTOL * 1e-10, element_order=2)
    _log("(c)", found, exact)
    _assert_orders(found, "(c)", ledger)
    true_order = _error_order(values, elements, exact)
    logger.info("(c): the true error's order %.3f, the current %.6e A", true_order, exact)
    assert 3.5 <= true_order <= 4.5, true_order
    _assert_estimate_in_band(found, exact)
    _assert_bar_holds(found, exact, "(c)", ledger)

    floored = estimate(values, elements, floor=DEFAULT_FLOOR, element_order=ELEMENT_ORDER)
    _log("(c) floored", floored, exact)
    assert sum(order is not None for order in floored.orders) == 1, floored.orders
    assert floored.safety_factor == 3.0
    assert abs(floored.value - exact) <= floored.bar


# VER-17's pore through Session.mesh_error and the command
def _pore(*, maxh_nm: float = reversal.MAXH_NM, wall_h_nm: float = reversal.WALL_H_NM) -> Case:
    return Case.cylinder(
        concentration_M=PORE_CONCENTRATION_M,
        bias_V=PORE_BIAS_V,
        pore_radius_nm=reversal.PORE_RADIUS_NM,
        membrane_thickness_nm=reversal.MEMBRANE_THICKNESS_NM,
        reservoir_radius_nm=reversal.RESERVOIR_RADIUS_NM,
        maxh_nm=maxh_nm,
        wall_h_nm=wall_h_nm,
        outputs=("current",),
    ).with_(**reversal.CLASSICAL_PNP)


def _current(session: Session, case: Case) -> float:
    return float(session.run(case).quantities["current_A"])


@pytest.fixture(scope="module")
def pore_store(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return tmp_path_factory.mktemp("pore-store")


@pytest.fixture(scope="module")
def pore_estimate(pore_store: Path) -> Mapping[str, Any]:
    result = Session(pore_store).mesh_error(_pore())
    entries = result.dataset.summary["mesh_error"]
    assert isinstance(entries, list), result.dataset.summary.get("mesh_error_notes")
    current = [entry for entry in entries if entry["quantity"] == "current_A"]
    assert len(current) == 1, entries
    return dict(current[0])


@pytest.mark.ci
def test_ver100_d_a_pores_current_reports_its_own_mesh_and_its_bar_holds(
    pore_estimate: Mapping[str, Any], tmp_path: Path, ledger: Ledger
) -> None:
    found = pore_estimate
    reference = _current(
        Session(tmp_path / "reference", write=False),
        _pore(maxh_nm=REFERENCE_MAXH_NM, wall_h_nm=REFERENCE_WALL_H_NM),
    )
    lone = _current(Session(tmp_path / "lone", write=False), _pore())
    true_error = abs(found["value"] - reference)
    logger.info(
        "(d): elements %s, orders %s, verdict %s, estimate/true %.4f, true/bar %.3f, "
        "the reference %.6e A",
        found["elements"],
        found["orders"],
        found["verdict"],
        found["estimate"] / true_error,
        true_error / found["bar"],
        reference,
    )
    assert found["value"] == pytest.approx(lone, rel=SAME_RUN, abs=0.0)
    orders = [order for order in found["orders"] if order is not None]
    assert orders, found
    ledger("VER-100", "(d) order", "order", min(orders), PORE_ORDER_BAND[0])
    assert all(PORE_ORDER_BAND[0] <= order <= PORE_ORDER_BAND[1] for order in orders), orders
    ledger("VER-100", "(d) error over bar", "error", true_error / found["bar"], 1.0)
    assert true_error <= found["bar"], (true_error, found["bar"])


@pytest.mark.ci
def test_fr46_the_mesh_error_command_prints_the_table(
    pore_estimate: Mapping[str, Any],
    pore_store: Path,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    path = _pore().dump(tmp_path / "pore.case.yaml")
    assert main(["mesh-error", str(path), "--store", str(pore_store)]) == 0
    lines = capsys.readouterr().out.splitlines()
    heading = lines.index("mesh error")
    assert any(
        "current_A" in line.split() and pore_estimate["verdict"] in line.split()
        for line in lines[heading:]
    ), lines[heading:]


@pytest.mark.ci
def test_ver136_c_the_cases_own_run_and_the_ladders_first_point_read_one_mesh_error(
    pore_estimate: Mapping[str, Any], pore_store: Path
) -> None:
    # Were the two solves keyed apart, a run would never read the estimate made for it.
    (ladder,) = (pore_store / "sweeps").iterdir()
    dataset = read_dataset(ladder).summary
    entries = dataset["mesh_error"]
    assert pore_estimate in entries
    own = RunData.open(Session(pore_store).run(_pore()).directory)
    first = dataset["rows"][entries[0]["line"][0]]
    solve = own.record.artefacts["solve"]
    assert solve is not None and first["solution"] == solve.hash
    for run in (own, RunData.open(first["directory"])):
        summary = trust_summary(run, sweeps=ladder.parent)
        mesh = next(entry for entry in summary.entries if entry.name == "mesh_error")
        assert mesh.values == {"sweeps": [{"sweep": ladder.name, "entries": entries}]}
