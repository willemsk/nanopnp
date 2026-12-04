"""VER-95 (FR-48, NUM-26, NUM-27): unequal reservoirs, the reversal potential and the slope."""

from __future__ import annotations

import logging
import math
from collections.abc import Mapping, Sequence
from typing import Any

import pytest

from nanopnp.api.case import Case
from nanopnp.api.session import Session
from nanopnp.core.constants import thermal_voltage
from nanopnp.materials.electrolyte import Electrolyte

logger = logging.getLogger(__name__)

# VER-17's pore and mesh.
PORE_RADIUS_NM = 2.0
MEMBRANE_THICKNESS_NM = 13.0
RESERVOIR_RADIUS_NM = 50.0
MAXH_NM = RESERVOIR_RADIUS_NM / 12.0
WALL_H_NM = 0.5

# VER-95 (a), (b) and (e).
JUNCTION_TOLERANCE = 1.0e-3
RESIDUAL_RATIO = (2.5, 4.0)
SLOPE_TOLERANCE = 1.0e-6

SALTS = (1.0, 3.0)
DILUTE_SALTS = (0.3, 0.9)

CROSSING_BIASES_V = (-0.03, -0.02, -0.01)
SLOPE_BIAS_V = -0.02
SLOPE_SWEEP_V = (-0.021, -0.02, -0.019)

CLASSICAL_PNP: dict[str, Any] = {
    "physics.model": "pnp",
    "physics.flow": False,
    "physics.variable_density": False,
    "physics.inertia": False,
    "physics.dielectric_gradient_forces": False,
    "numerics.continuation": "none",
    "electrolyte.corrections": {
        name: {"model": "none"}
        for name in ("diffusivity", "mobility", "viscosity", "permittivity", "density")
    }
    | {"steric": {"model": "none"}},
}


def _case(
    salts: tuple[float, float],
    *,
    outputs: Sequence[str],
    bias_V: float = 0.0,
    ground: str = "cis",
) -> Case:
    cis, trans = salts
    return Case.cylinder(
        concentration_M=cis,
        bias_V=bias_V,
        pore_radius_nm=PORE_RADIUS_NM,
        membrane_thickness_nm=MEMBRANE_THICKNESS_NM,
        reservoir_radius_nm=RESERVOIR_RADIUS_NM,
        maxh_nm=MAXH_NM,
        wall_h_nm=WALL_H_NM,
        outputs=outputs,
    ).with_(
        **CLASSICAL_PNP,
        **{
            "electrolyte.trans_concentration_M": trans,
            "boundary_conditions.ground": ground,
        },
    )


def _planck_V(salts: tuple[float, float]) -> tuple[float, float]:
    """Return ``(E_rev, the junction's share)`` of the closed form, in volts."""
    ions = {ion.name: ion for ion in Electrolyte.from_parameter_file().species}
    plus, minus = ions["Na+"].diffusivity_0, ions["Cl-"].diffusivity_0
    transport = (plus - minus) / (plus + minus)
    log_ratio = thermal_voltage() * math.log(salts[1] / salts[0])
    return -(1.0 + transport) * log_ratio, -transport * log_ratio


@pytest.fixture(scope="module")
def session(tmp_path_factory: pytest.TempPathFactory) -> Session:
    return Session(tmp_path_factory.mktemp("store"), write=False)


@pytest.fixture(scope="module")
def searched(session: Session) -> Mapping[str, Any]:
    return session.run(_case(SALTS, outputs=("current", "reversal_potential"))).quantities


def _deviation(quantities: Mapping[str, Any], salts: tuple[float, float]) -> float:
    closed, junction = _planck_V(salts)
    deviation = (float(quantities["reversal_potential_V"]) - closed) / abs(junction)
    logger.info(
        "E_rev at %s M: %.10f V, Planck %.10f V, junction %.10f V, deviation %.3e of the junction",
        salts,
        quantities["reversal_potential_V"],
        closed,
        junction,
        deviation,
    )
    return deviation


def _members(
    session: Session, salts: tuple[float, float], biases_V: Sequence[float], outputs: Sequence[str]
) -> tuple[Mapping[str, Any], list[float]]:
    result = session.sweep(
        _case(salts, outputs=outputs), axis="bias_V", values=list(biases_V), check_meshes=False
    )
    assert result.dataset.summary["counts"] == {"ok": len(biases_V)}
    by_bias = {
        float(row["assignments"]["boundary_conditions.bias_V"]): float(
            row["quantities"]["current_A"]
        )
        for row in result.rows
    }
    return result.dataset.summary, [by_bias[bias] for bias in biases_V]


def test_ver95_reversal_potential_is_plancks_junction_plus_the_electrodes_term(
    searched: Mapping[str, Any],
) -> None:
    closed, junction = _planck_V(SALTS)
    deviation = _deviation(searched, SALTS)
    logger.info("the search: %s", searched["reversal_search"])
    assert searched["electrode_offset_V"] == pytest.approx(
        thermal_voltage() * math.log(SALTS[1] / SALTS[0]), rel=1e-12
    )
    assert abs(deviation) <= JUNCTION_TOLERANCE, (
        f"E_rev {searched['reversal_potential_V']:.10f} V is {deviation:.3e} of the junction's "
        f"{junction:.6e} V from Planck's {closed:.10f} V"
    )
    agreement = searched["route_agreement"]
    assert "scale_A" in agreement, "the zero-bias route check is relative to the species current"


def test_ver95_the_residual_from_planck_shrinks_with_the_double_layer(
    session: Session, searched: Mapping[str, Any]
) -> None:
    dilute = session.run(_case(DILUTE_SALTS, outputs=("current", "reversal_potential")))
    ratio = _deviation(dilute.quantities, DILUTE_SALTS) / _deviation(searched, SALTS)
    logger.info("the deviations' ratio, %s M over %s M: %.4f", DILUTE_SALTS, SALTS, ratio)
    assert RESIDUAL_RATIO[0] <= ratio <= RESIDUAL_RATIO[1]


def test_ver95_ground_on_trans_moves_no_reversal_potential(
    session: Session, searched: Mapping[str, Any]
) -> None:
    trans = session.run(
        _case(SALTS, outputs=("current", "reversal_potential"), ground="trans")
    ).quantities
    tolerance = float(searched["reversal_search"]["tolerance_V"])
    difference = float(trans["reversal_potential_V"]) - float(searched["reversal_potential_V"])
    logger.info("E_rev under ground: trans minus under cis: %.3e V", difference)
    assert abs(difference) <= 2.0 * tolerance


def test_ver95_a_sweeps_crossing_is_the_searched_reversal_potential(
    session: Session, searched: Mapping[str, Any]
) -> None:
    summary, currents = _members(
        session, SALTS, CROSSING_BIASES_V, ("current", "reversal_crossing")
    )
    (crossing,) = summary["reversal"]
    first, second = crossing["between"]
    biases = CROSSING_BIASES_V
    slope = (currents[second] - currents[first]) / (biases[second] - biases[first])
    bound = abs(currents[0] - 2.0 * currents[1] + currents[2]) / (8.0 * abs(slope))
    tolerance = float(searched["reversal_search"]["tolerance_V"])
    difference = float(crossing["bias_V"]) - float(searched["reversal_potential_V"])
    logger.info(
        "crossing %.10f V, %.3e V from the search; interpolation's bound %.3e V",
        crossing["bias_V"],
        difference,
        bound,
    )
    assert abs(difference) <= 2.0 * bound + tolerance


@pytest.fixture(scope="module")
def swept_slope_S(session: Session) -> float:
    _, currents = _members(session, SALTS, SLOPE_SWEEP_V, ("current",))
    return (currents[2] - currents[0]) / (SLOPE_SWEEP_V[2] - SLOPE_SWEEP_V[0])


@pytest.mark.parametrize(("bias_V", "ground"), [(SLOPE_BIAS_V, "cis"), (-SLOPE_BIAS_V, "trans")])
def test_ver95_slope_conductance_is_the_central_difference_of_a_sweep(
    session: Session, swept_slope_S: float, bias_V: float, ground: str
) -> None:
    run = session.run(
        _case(SALTS, outputs=("current", "slope_conductance"), bias_V=bias_V, ground=ground)
    ).quantities
    swept = swept_slope_S
    logger.info(
        "G_d under ground %s: %.12e S; the sweep's %.12e S",
        ground,
        run["slope_conductance_S"],
        swept,
    )
    assert run["conductance_S"] is None, (
        "the chord conductance is undefined where reservoirs differ"
    )
    assert float(run["slope_conductance_S"]) == pytest.approx(swept, rel=SLOPE_TOLERANCE)
