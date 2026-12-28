"""The reversal potential by a search over the bias, and the slope conductance."""

from __future__ import annotations

import logging
import math
from collections.abc import Callable
from dataclasses import dataclass
from typing import TYPE_CHECKING

from nanopnp.core.errors import ComputedValueError, InvalidValueError
from nanopnp.physics.registry import transport_model
from nanopnp.post.qoi import extract, indicator_currents, total_current, unresolved

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from collections.abc import Mapping

    from nanopnp.core.hashing import Canonicalisable
    from nanopnp.physics.interface import ModelSolution
    from nanopnp.post.outputs import Extraction

__all__ = [
    "FIRST_STEP_V",
    "MAX_SOLVES",
    "SLOPE_STEP_V",
    "SOLVING_OUTPUTS",
    "STEP_CAP_V",
    "BiasSolver",
    "Search",
    "central_slope",
    "find_zero",
    "reversal_potential",
    "slope_conductance",
]

logger = logging.getLogger(__name__)

# The search's steps and budget, and the slope's step: SPECIFICATION.md §6.7.
FIRST_STEP_V = 0.01

STEP_CAP_V = 0.025

MAX_SOLVES = 20

SLOPE_STEP_V = 1e-3

SOLVING_OUTPUTS = frozenset({"reversal_potential", "slope_conductance"})
"""The outputs that solve the run's last rung again, at other biases."""


@dataclass(frozen=True)
class Search:
    """The biases a search solved at, in volts, and the current at each, in amperes."""

    biases_V: tuple[float, ...]
    currents_A: tuple[float, ...]

    @property
    def bias_V(self) -> float:
        """The last iterate, the zero the search ended on."""
        return self.biases_V[-1]

    def summary(self) -> dict[str, Canonicalisable]:
        """Return the iterates and the count of solves, for the record."""
        return {
            "biases_V": list(self.biases_V),
            "currents_A": list(self.currents_A),
            "solves": len(self.biases_V) - 1,
        }


def _iterates(biases: list[float], currents: list[float]) -> str:
    return ", ".join(
        f"{bias:+.6e} V: {value:+.6e} A" for bias, value in zip(biases, currents, strict=True)
    )


def find_zero(
    current: Callable[[float], float],
    start_V: float,
    start_A: float,
    *,
    tolerance_V: float,
    first_step_V: float = FIRST_STEP_V,
    cap_V: float = STEP_CAP_V,
    max_solves: int = MAX_SOLVES,
) -> Search:
    """Return the search for the bias at which a current that rises with the bias vanishes.

    The first step goes against the current's sign; then the secant, each step capped at
    ``cap_V``, until a sign change brackets the zero, and regula falsi with the Illinois halving
    after. The search ends on the solve that follows a step within ``tolerance_V``.

    Raises
    ------
    ComputedValueError
        If the current does not rise with the bias, or ``max_solves`` solves end unconverged.
    """
    if not (tolerance_V > 0.0 and first_step_V > 0.0 and cap_V > 0.0):
        raise InvalidValueError(
            f"The search's tolerance ({tolerance_V} V), first step ({first_step_V} V) and cap "
            f"({cap_V} V) must be positive."
        )
    biases = [start_V]
    currents = [start_A]
    if start_A == 0.0:
        return Search(tuple(biases), tuple(currents))

    def solve(bias: float) -> float:
        if not len(biases) <= max_solves:
            raise ComputedValueError(
                f"The reversal potential's search did not converge to {tolerance_V:.3e} V in "
                f"{max_solves} solves. Its iterates: {_iterates(biases, currents)}."
            )
        value = current(bias)
        biases.append(bias)
        currents.append(value)
        return value

    previous_V, previous_A = start_V, start_A
    bias = start_V - math.copysign(first_step_V, start_A)
    value = solve(bias)
    retained: tuple[float, float] | None = None
    while value != 0.0:
        slope = (value - previous_A) / (bias - previous_V)
        if not slope > 0.0:
            raise ComputedValueError(
                "The current does not rise with the bias, so the reversal potential's search "
                f"has no zero to follow. Its iterates: {_iterates(biases, currents)}."
            )
        if value * previous_A < 0.0:
            retained = (previous_V, previous_A)
        elif retained is not None:
            # Illinois: a retained end kept twice is halved, so the bracket shrinks from both sides.
            retained = (retained[0], 0.5 * retained[1])
        if retained is None:
            step = max(-cap_V, min(cap_V, -value / slope))
        else:
            far_V, far_A = retained
            step = -value * (bias - far_V) / (value - far_A)
        previous_V, previous_A = bias, value
        bias += step
        value = solve(bias)
        if abs(step) <= tolerance_V:
            break
    return Search(tuple(biases), tuple(currents))


def central_slope(current: Callable[[float], float], bias_V: float, step_V: float) -> float:
    """Return ``(I(V + step) - I(V - step)) / (2 step)``, in siemens."""
    if not step_V > 0.0:
        raise InvalidValueError(f"The slope's step is {step_V} V. It must be positive.")
    return (current(bias_V + step_V) - current(bias_V - step_V)) / (2.0 * step_V)


@dataclass(frozen=True)
class BiasSolver:
    """The run's last rung solved again at another cis-referenced bias, warm from a state.

    Parameters
    ----------
    solve
        Takes the cis-referenced bias in volts and the state to start from.
    tolerance_V
        The search's tolerance: the case's Newton ``rtol`` times ``thermal_V``.
    reservoir_ratio
        ``c_trans / c_cis``; None for equal reservoirs.
    """

    solve: Callable[[float, ModelSolution], ModelSolution]
    tolerance_V: float
    thermal_V: float
    reservoir_ratio: float | None


class _Currents:
    """Each bias's current, solved warm from the last state, the last solution kept."""

    def __init__(self, extraction: Extraction) -> None:
        solver = extraction.solve_at
        if solver is None or extraction.indicator is None:
            raise ComputedValueError(
                "Stage 11 has no solver for another bias, so the reversal potential and the "
                "slope conductance cannot be taken."
            )
        self.extraction = extraction
        self.solver = solver
        self.indicator = extraction.indicator
        self.last: ModelSolution = extraction.solution
        self.last_V = extraction.bias_V
        self.resolved = True

    def __call__(self, bias_V: float) -> float:
        self.last = self.solver.solve(bias_V, self.last)
        self.last_V = bias_V
        carried = indicator_currents(self.last, self.extraction.measures, self.indicator)
        value = total_current(carried)
        self.resolved = self.resolved and not unresolved(carried)
        logger.info("current at %+.6e V: %+.6e A", bias_V, value)
        return value

    def checked(self) -> None:
        """Check the last solve's two routes, as stage 11 checks the run's own."""
        extract(
            self.last,
            self.extraction.measures,
            self.indicator,
            bias_V=self.last_V,
            equal_reservoirs=self.solver.reservoir_ratio is None,
        )


def reversal_potential(extraction: Extraction) -> Mapping[str, Canonicalisable]:
    """Return the cis-referenced bias at which the current vanishes, and its search."""
    currents = _Currents(extraction)
    solver = currents.solver
    if solver.reservoir_ratio is None:
        raise ComputedValueError(
            "The reversal potential is taken where the reservoirs differ. This run sets no "
            "electrolyte.trans_concentration_M.",
            case_paths=("electrolyte.trans_concentration_M",),
        )
    search = find_zero(
        currents,
        extraction.bias_V,
        extraction.quantities.current_A,
        tolerance_V=solver.tolerance_V,
    )
    currents.checked()
    return {
        "reversal_potential_V": search.bias_V,
        "electrode_offset_V": solver.thermal_V * math.log(solver.reservoir_ratio),
        "reversal_search": {**search.summary(), "tolerance_V": solver.tolerance_V},
    }


def slope_conductance(extraction: Extraction) -> Mapping[str, Canonicalisable]:
    """Return ``G_d``, the central slope of the current at the run's cis-referenced bias.

    Between equal reservoirs it is None, with nothing solved, where no term drives a current, and
    None without migration where either side's total is not resolved.
    """
    currents = _Currents(extraction)
    model = transport_model(extraction.solution)
    equal = currents.solver.reservoir_ratio is None
    if equal and model.undriven:
        return {"slope_conductance_S": None, "slope_step_V": SLOPE_STEP_V}
    start = extraction.solution

    def side(bias_V: float) -> float:
        # Each side warm from the run's own state, not from the other side's.
        currents.last = start
        value = currents(bias_V)
        currents.checked()
        return value

    slope = central_slope(side, extraction.bias_V, SLOPE_STEP_V)
    noise = equal and not model.migration and not currents.resolved
    return {
        "slope_conductance_S": None if noise else slope,
        "slope_step_V": SLOPE_STEP_V,
    }
