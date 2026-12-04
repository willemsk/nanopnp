"""VER-100's arithmetic: the mesh-error estimate's orders, limit, verdicts and refusals."""

from __future__ import annotations

import math

import pytest

from nanopnp.core.errors import InvalidValueError
from nanopnp.post.mesh_error import estimate

LIMIT = 2.5
SLOPE = 40.0
# Unequal ratios, as Netgen's unnested meshes give: 1.43 to 1.52 in h.
COUNTS = (1000, 2300, 5000, 11500)


def _h(count: int) -> float:
    return count**-0.5


def _ladder(order: float, counts: tuple[int, ...] = COUNTS, slope: float = SLOPE) -> list[float]:
    return [LIMIT + slope * _h(count) ** order for count in counts]


def _next_value(values: list[float], counts: tuple[int, ...], order: float) -> float:
    # The value on the next mesh that gives the last three meshes the order asked.
    coarse, middle, fine = (_h(count) for count in counts[-3:])
    r21, r32 = coarse / middle, middle / fine
    ratio = r32**order * (r21**order - 1.0) / (r32**order - 1.0)
    return values[-1] + (values[-1] - values[-2]) / ratio


def test_ver100_order_and_limit_are_recovered_at_unequal_ratios() -> None:
    found = estimate(_ladder(3.0), COUNTS, floor=0.0, element_order=2)
    assert found.orders == pytest.approx([3.0, 3.0], abs=1e-8)
    assert found.order == pytest.approx(3.0, abs=1e-8)
    assert found.extrapolated == pytest.approx(LIMIT, abs=1e-8)
    assert found.verdict == "asymptotic"
    assert found.safety_factor == 1.25
    assert found.value == _ladder(3.0)[0]
    assert found.estimate == pytest.approx(abs(found.value - LIMIT), rel=1e-8)
    assert found.bar == pytest.approx(1.25 * found.estimate)


def test_ver100_size_is_the_inverse_square_root_of_the_count() -> None:
    # h = 1/N or N^(-1/3) would read 1.5 or 4.5 where the ladder is third order in N^(-1/2).
    found = estimate(_ladder(3.0), COUNTS, floor=0.0, element_order=2)
    assert found.order == pytest.approx(3.0, abs=1e-8)


def test_ver100_three_meshes_are_not_asymptotic() -> None:
    found = estimate(_ladder(3.0, COUNTS[:3]), COUNTS[:3], floor=0.0, element_order=2)
    assert found.order == pytest.approx(3.0, abs=1e-8)
    assert found.extrapolated == pytest.approx(LIMIT, abs=1e-8)
    assert (found.verdict, found.safety_factor) == ("not-asymptotic", 3.0)
    assert found.bar == pytest.approx(3.0 * found.estimate)


def test_ver100_a_spread_of_orders_is_not_asymptotic() -> None:
    values = _ladder(2.0, COUNTS[:3])
    values.append(_next_value(values, COUNTS, 3.0))
    found = estimate(values, COUNTS, floor=0.0, element_order=2)
    assert found.orders == pytest.approx([2.0, 3.0], abs=1e-8)
    assert found.order == pytest.approx(3.0, abs=1e-8)
    assert found.verdict == "not-asymptotic"


def test_ver100_a_sign_change_reads_no_order() -> None:
    values = [2.0, 2.1, 2.05, 2.07]
    found = estimate(values, COUNTS, floor=0.0, element_order=2)
    assert found.orders == (None, None)
    assert (found.verdict, found.order, found.extrapolated) == ("no-order", None, None)
    assert found.estimate == pytest.approx(0.1)
    assert found.bar == pytest.approx(0.3)


def test_ver100_an_order_under_a_half_reads_no_order() -> None:
    found = estimate(_ladder(0.3), COUNTS, floor=0.0, element_order=2)
    assert found.order == pytest.approx(0.3, abs=1e-8)
    assert (found.verdict, found.extrapolated, found.safety_factor) == ("no-order", None, 3.0)
    assert found.estimate == pytest.approx(abs(found.values[0] - found.values[-1]))


def test_ver100_the_limit_takes_the_order_capped_at_twice_the_element_order() -> None:
    # A steep slope keeps the sixth-order differences well above rounding.
    values = _ladder(6.0, slope=4e5)
    found = estimate(values, COUNTS, floor=0.0, element_order=2)
    assert found.order == pytest.approx(6.0, abs=1e-8)
    middle, fine = _h(COUNTS[2]), _h(COUNTS[3])
    capped = values[3] + (values[3] - values[2]) / ((middle / fine) ** 4.0 - 1.0)
    assert found.extrapolated == pytest.approx(capped, abs=1e-12)
    assert found.extrapolated != pytest.approx(LIMIT, abs=1e-8)
    assert found.verdict == "not-asymptotic"


def test_ver100_a_difference_under_the_floor_gives_its_triples_no_order() -> None:
    values = _ladder(3.0, COUNTS[:3])
    values.append(values[-1] + 1e-9)
    found = estimate(values, COUNTS, floor=1e-6, element_order=2)
    assert found.orders[1] is None
    assert found.orders[0] == pytest.approx(3.0, abs=1e-8)
    assert found.order == pytest.approx(3.0, abs=1e-8)
    assert (found.verdict, found.safety_factor) == ("not-asymptotic", 3.0)


def test_ver100_no_difference_read_is_the_floor_and_no_bar_is_under_it() -> None:
    values = [1.0, 1.0 + 1e-9, 1.0 + 1.5e-9, 1.0 + 1.7e-9]
    found = estimate(values, COUNTS, floor=1e-6, element_order=2)
    assert (found.verdict, found.order, found.extrapolated) == ("floor", None, None)
    assert found.estimate == pytest.approx(1.7e-9)
    assert found.floor == pytest.approx(1e-6 * values[-1])
    assert found.bar == found.floor


def test_ver100_record_holds_every_field() -> None:
    record = estimate(_ladder(3.0), COUNTS, floor=0.0, element_order=2).record()
    assert set(record) == {
        "value",
        "elements",
        "values",
        "orders",
        "order",
        "extrapolated",
        "estimate",
        "safety_factor",
        "floor",
        "bar",
        "verdict",
    }
    assert record["elements"] == list(COUNTS)
    assert all(math.isfinite(value) for value in record["orders"])


@pytest.mark.parametrize(
    ("values", "counts", "words"),
    [
        ([1.0, 2.0], (1000, 2300), "three meshes"),
        ([1.0, 2.0, 3.0], (1000, 2300), "one element count per value"),
        ([1.0, 2.0, 3.0], (1000, 1200, 5000), "under 1.21 times"),
        ([1.0, math.nan, 3.0], (1000, 2300, 5000), "finite"),
    ],
)
def test_ver100_a_ladder_that_reads_no_order_is_refused(
    values: list[float], counts: tuple[int, ...], words: str
) -> None:
    with pytest.raises(InvalidValueError, match=words):
        estimate(values, counts, floor=0.0, element_order=2)
