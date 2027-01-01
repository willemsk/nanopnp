from __future__ import annotations

import pytest

from nanopnp.validation.validated_range import Grid, Line, Verdict, load_range

BIASES_V = (-0.1, -0.05, 0.05, 0.1)


def _line(salt_M: float, **verdicts: Verdict) -> Line:
    """Return a line that passes at every bias but those named, as ``at_2="miss"``."""
    found = [verdicts.get(f"at_{index}", "pass") for index in range(len(BIASES_V))]
    return Line(
        concentration_M=salt_M,
        biases_V=BIASES_V,
        verdicts=tuple(found),
        quantities=("current_A",) * len(BIASES_V),
        differences=tuple(None if verdict == "refused" else 0.01 for verdict in found),
        items=tuple("REV-12.03-1" if verdict == "refused" else None for verdict in found),
    )


# 0.05 M passes throughout, 0.5 M misses at +50 mV, and 3 M was refused at -50 mV.
GRID = Grid(lines=(_line(0.05), _line(0.5, at_2="miss"), _line(3.0, at_1="refused")))


@pytest.mark.parametrize(
    ("salt_M", "bias_V", "inside"),
    [
        pytest.param(0.05, 0.05, True, id="at a passing point"),
        pytest.param(0.05, 0.05 + 1e-12, True, id="at a passing point, rounded"),
        pytest.param(0.05, 0.07, True, id="between biases"),
        pytest.param(0.05, 0.0, True, id="at 0 mV, where nothing was judged"),
        pytest.param(0.2, -0.07, True, id="between salts"),
        pytest.param(0.5, 0.05, False, id="at a miss"),
        pytest.param(0.5, 0.07, False, id="above a miss"),
        pytest.param(0.5, 0.0, False, id="below a miss"),
        pytest.param(0.5, -0.07, True, id="away from a miss at its salt"),
        pytest.param(0.2, 0.07, False, id="at a salt whose upper neighbour misses"),
        pytest.param(1.0, 0.07, False, id="at a salt whose lower neighbour misses"),
        pytest.param(3.0, -0.05, False, id="at a refused solve"),
        # Passed over, its two neighbours would pass and take the refused solve in.
        pytest.param(3.0, -0.07, False, id="below a refused solve between two that pass"),
        pytest.param(3.0, 0.0, False, id="above a refused solve between two that pass"),
        pytest.param(3.0, 0.07, True, id="away from a refused solve at its salt"),
        pytest.param(1.0, -0.07, False, id="at a salt beside a refused solve"),
        pytest.param(0.05, 0.11, False, id="beyond the last bias"),
        pytest.param(0.05, -0.11, False, id="beyond the first bias"),
        pytest.param(0.04, 0.05, False, id="below the first salt"),
        pytest.param(3.1, 0.1, False, id="above the last salt"),
    ],
)
def test_ver158_fr49_a_condition_beside_a_miss_is_not_called_validated(
    salt_M: float, bias_V: float, inside: bool
) -> None:
    assert GRID.covers(salt_M, bias_V) is inside


def test_ver158_a_refused_solve_takes_its_surroundings_out_whether_held_or_not() -> None:
    held = GRID.lines[2]
    unheld = Grid(lines=(*GRID.lines[:2], held.model_copy(update={"items": ()})))
    for bias in (-0.07, -0.05, 0.0):
        assert not GRID.covers(3.0, bias) and not unheld.covers(3.0, bias)


def test_ver158_a_line_whose_verdicts_are_out_of_step_with_its_biases_is_refused() -> None:
    line = GRID.lines[0].model_dump()
    with pytest.raises(ValueError, match="one verdict"):
        Line.model_validate({**line, "verdicts": ("pass",)})
    with pytest.raises(ValueError, match="must rise"):
        Line.model_validate({**line, "biases_V": (0.1, 0.05, -0.05, -0.1)})
    with pytest.raises(ValueError, match="must rise"):
        Grid(lines=(GRID.lines[1], GRID.lines[0]))


def test_ver158_qr05_the_committed_range_covers_the_points_that_pass_and_no_other() -> None:
    found = load_range("clya-as")
    for grid in (found.measured, found.published):
        for line in grid.lines:
            for bias, verdict in zip(line.biases_V, line.verdicts, strict=True):
                assert grid.covers(line.concentration_M, bias) == (verdict == "pass")
