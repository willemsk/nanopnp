"""VER-138: the classical model's water stands still at 0 mV between equal reservoirs."""

from __future__ import annotations

import logging
import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np
import pytest

from nanopnp.api.results import RunData
from nanopnp.core.constants import GAS_CONSTANT
from nanopnp_dev.rest import (
    CIS_CONCENTRATION_M,
    FALL,
    FLOW_MARK,
    SETTLED,
    SPEED_MARK,
    TRANS_CONCENTRATION_M,
    TRANS_PRESSURE_MARK,
    PoreMesh,
    Row,
    osmotic_pressure_Pa,
    pore_meshes,
    solve_row,
)

if TYPE_CHECKING:
    from nanopnp.post.fields import SolutionFields

pytestmark = pytest.mark.ci

logger = logging.getLogger(__name__)

COARSEST, MIDDLE, FINEST = 0, 1, -1

REST_V, DRIVEN_V = 0.0, 0.01

# The bath's temperature in both of the harness's cases: examples/03-iv-sweep/charged.case.yaml.
TEMPERATURE_K = 298.15


@dataclass(frozen=True)
class Solved:
    row: Row
    fields: SolutionFields


Solve = Callable[..., Solved]


@pytest.fixture(scope="module")
def solve(tmp_path_factory: pytest.TempPathFactory) -> Solve:
    meshes: dict[str, list[PoreMesh]] = {}
    held: dict[tuple[str, str, int, float], Solved] = {}

    def solved(
        candidate: str = "shipped",
        bias_V: float = REST_V,
        *,
        pore: str = "cylinder",
        level: int = FINEST,
    ) -> Solved:
        key = (pore, candidate, level, bias_V)
        if key not in held:
            drawn = "clya" if pore == "clya" else "cylinder"
            if drawn not in meshes:
                meshes[drawn] = pore_meshes(drawn, tmp_path_factory.mktemp(f"rest-{drawn}"))
            # A store of its own for each: two candidates can share a solve's key.
            store: Path = tmp_path_factory.mktemp("rest-row")
            result, row = solve_row(pore, candidate, meshes[drawn][level], bias_V, store)
            fields = RunData.open(result.directory).fields()
            assert fields is not None
            logger.info("VER-138 %s", row.model_dump_json())
            held[key] = Solved(row, fields)
        return held[key]

    return solved


def _fell(coarse: float, fine: float, driven: float) -> bool:
    return abs(fine) < SETTLED * abs(driven) or abs(coarse) >= FALL * abs(fine)


# (a)
def test_ver138_the_fastest_water_at_rest_is_a_hundredth_of_the_slowest_drive(
    solve: Solve,
) -> None:
    rest, driven = solve().row, solve(bias_V=DRIVEN_V).row
    assert driven.speed_m_s > 0.0
    assert rest.speed_m_s <= SPEED_MARK * driven.speed_m_s


# (a)
def test_ver138_the_flow_rate_at_rest_is_a_thousandth_of_the_slowest_drive(solve: Solve) -> None:
    rest, driven = solve().row, solve(bias_V=DRIVEN_V).row
    assert abs(rest.flow_m3_s) <= FLOW_MARK * abs(driven.flow_m3_s)


# (a)
@pytest.mark.parametrize("quantity", ["speed_m_s", "flow_m3_s"])
def test_ver138_the_water_at_rest_falls_with_the_mesh(solve: Solve, quantity: str) -> None:
    coarse, fine, driven = (
        float(getattr(each.row, quantity))
        for each in (solve(level=COARSEST), solve(), solve(bias_V=DRIVEN_V))
    )
    assert _fell(coarse, fine, driven)


# (c)
def test_ver138_the_exported_pressure_at_rest_is_the_ions_osmotic_pressure(solve: Solve) -> None:
    fields = solve().fields
    expected = osmotic_pressure_Pa(fields, TEMPERATURE_K)
    largest = float(np.abs(expected).max())
    assert largest > 0.0
    _points, _cells, values = fields.fluid
    assert float(np.abs(values["p_Pa"] - expected).max()) <= 1e-2 * largest


# (a), with the unknown and the orders that a case may choose instead
def test_ver138_third_order_ions_leave_the_water_at_rest_too(solve: Solve) -> None:
    # On the finest mesh the two solves would take twice the logarithms' time, and pass sooner.
    rest, driven = (solve("split-third", bias_V, level=MIDDLE).row for bias_V in (REST_V, DRIVEN_V))
    assert rest.speed_m_s <= SPEED_MARK * driven.speed_m_s
    assert abs(rest.flow_m3_s) <= FLOW_MARK * abs(driven.flow_m3_s)


# (d), FR-48
def test_ver138_the_ions_part_does_not_enter_the_open_boundary(solve: Solve) -> None:
    row = solve(pore="unequal").row
    # Two monovalent ions, each at its reservoir's concentration, given in mol/L.
    step_mol_m3 = 2.0 * 1e3 * (TRANS_CONCENTRATION_M - CIS_CONCENTRATION_M)
    assert row.trans_pressure_Pa is not None
    assert abs(row.trans_pressure_Pa) <= (
        TRANS_PRESSURE_MARK * GAS_CONSTANT * TEMPERATURE_K * step_mol_m3
    )


# (d)
def test_ver138_the_split_moves_no_water_between_unequal_reservoirs(solve: Solve) -> None:
    split, whole = solve(pore="unequal").fields, solve("baseline", pore="unequal").fields
    points, _cells, values = split.fluid
    others, _cells, reference = whole.fluid
    np.testing.assert_array_equal(points, others)
    change = np.hypot(*(values["u_m_s"] - reference["u_m_s"]).T)
    assert float(change.max()) <= SPEED_MARK * solve(bias_V=DRIVEN_V).row.speed_m_s


# (d)
def test_ver138_the_split_moves_no_flow_rate_between_unequal_reservoirs(solve: Solve) -> None:
    split, whole = solve(pore="unequal").row, solve("baseline", pore="unequal").row
    driven = solve(bias_V=DRIVEN_V).row
    assert abs(split.flow_m3_s - whole.flow_m3_s) <= FLOW_MARK * abs(driven.flow_m3_s)


# (b)
@pytest.mark.slow
@pytest.mark.skipif(not sys.platform.startswith("linux"), reason="two solves of ClyA, on Linux")
def test_ver138_the_water_at_rest_stands_still_in_clya(solve: Solve) -> None:
    rest, driven = solve(pore="clya").row, solve(bias_V=DRIVEN_V, pore="clya").row
    assert rest.speed_m_s <= SPEED_MARK * driven.speed_m_s
    assert abs(rest.flow_m3_s) <= FLOW_MARK * abs(driven.flow_m3_s)
