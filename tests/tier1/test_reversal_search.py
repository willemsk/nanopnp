"""NUM-27 (FR-48): the reversal potential's search and the slope conductance, on closed forms."""

from __future__ import annotations

from pathlib import Path

import pytest

from nanopnp.core.errors import ComputedValueError
from nanopnp.post.reversal import MAX_SOLVES, STEP_CAP_V, central_slope, find_zero
from nanopnp.sweep.collect import _crossings
from nanopnp.sweep.plan import Point, SweepPlan
from nanopnp.sweep.run import MemberResult

G_S = 2.0e-9
CUBIC_S_V2 = 4.0e-6
ZERO_V = -0.0223
TOLERANCE_V = 1e-8 * 0.025693


def cubic(bias_V: float) -> float:
    shifted = bias_V - ZERO_V
    return G_S * shifted + CUBIC_S_V2 * shifted**3


@pytest.mark.parametrize("start_V", [0.0, 0.01, -0.06, 0.2])
def test_num27_the_search_finds_the_zero_of_a_monotone_cubic(start_V: float) -> None:
    # A wrong sign of the first step or of the secant would walk away from the zero.
    search = find_zero(cubic, start_V, cubic(start_V), tolerance_V=TOLERANCE_V)
    assert abs(search.bias_V - ZERO_V) <= TOLERANCE_V
    assert len(search.biases_V) - 1 <= MAX_SOLVES
    steps = [b - a for a, b in zip(search.biases_V, search.biases_V[1:], strict=False)]
    assert all(abs(step) <= STEP_CAP_V * (1 + 1e-12) for step in steps)
    assert search.currents_A == tuple(cubic(bias) for bias in search.biases_V)


def test_num27_the_search_refuses_a_current_that_falls_with_the_bias() -> None:
    def falling(bias_V: float) -> float:
        return -cubic(bias_V)

    with pytest.raises(ComputedValueError, match="does not rise"):
        find_zero(falling, 0.0, falling(0.0), tolerance_V=TOLERANCE_V)


def test_num27_the_search_refuses_to_end_unconverged() -> None:
    def flat(bias_V: float) -> float:
        # Rising, but so slowly that capped steps never reach the zero within the budget.
        return 1e-12 * (bias_V - 10.0)

    with pytest.raises(ComputedValueError, match="did not converge"):
        find_zero(flat, 0.0, flat(0.0), tolerance_V=TOLERANCE_V)


def test_num27_the_slope_is_the_central_difference_of_a_cubic() -> None:
    # The central difference of a cubic is exact: I'(V) + delta^2 I'''/6.
    step_V = 1e-3
    for bias_V in (-0.02, 0.0, 0.05):
        exact = G_S + 3.0 * CUBIC_S_V2 * (bias_V - ZERO_V) ** 2 + CUBIC_S_V2 * step_V**2
        assert central_slope(cubic, bias_V, step_V) == pytest.approx(exact, rel=1e-12)


def test_num27_a_sweeps_crossing_interpolates_a_line_exactly() -> None:
    # On a straight line I = G (V - V*) the interpolated crossing is V* to round-off,
    # a member exactly on the zero gives it once, not once per pair it ends or starts,
    # and a member that failed leaves its line a note, not a number.
    biases = (-0.03, -0.02, -0.01, 0.01)
    points = tuple(
        Point(index, f"p{index}", (index,), {}, None, 0, f"p{index}")
        for index in range(len(biases))
    )
    plan = SweepPlan(
        name="line",
        base_path=Path("base.yaml"),
        base_hash="0",
        document={},
        points=points,
        crossing=True,
        lines=((0, 1, 2, 3),),
    )

    def member(index: int, status: str = "ok", current_A: float | None = None) -> MemberResult:
        bias = biases[index]
        return MemberResult(
            index=index,
            point_id=f"p{index}",
            assignments={},
            wave=0,
            status=status,
            quantities={
                "bias_V": bias,
                "current_A": G_S * (bias - ZERO_V) if current_A is None else current_A,
            },
        )

    rows = {index: member(index) for index in range(len(biases))}
    produced, notes = _crossings(plan, rows)
    assert notes == []
    [crossing] = produced
    assert crossing["between"] == [0, 1]
    assert crossing["bias_V"] == pytest.approx(ZERO_V, rel=1e-13)

    rows[1] = member(1, current_A=0.0)
    produced, notes = _crossings(plan, rows)
    assert notes == []
    assert [crossing["bias_V"] for crossing in produced] == [biases[1]]

    rows[3] = member(3, status="failed")
    produced, notes = _crossings(plan, rows)
    assert produced == [] and "point 3" in notes[0]
