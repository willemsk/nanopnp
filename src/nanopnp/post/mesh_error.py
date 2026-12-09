"""A quantity's mesh-error estimate from a ladder of finer meshes: its order and its error bar."""

from __future__ import annotations

import itertools
import math
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Literal

from nanopnp.core.errors import InvalidValueError, listed
from nanopnp.core.hashing import Canonicalisable

__all__ = [
    "ASYMPTOTIC_FACTOR",
    "ASYMPTOTIC_SPREAD",
    "CAUTIOUS_FACTOR",
    "FLOOR_TIMES_RTOL",
    "MIN_GROWTH",
    "MIN_ORDER",
    "MeshErrorEstimate",
    "Verdict",
    "estimate",
]

# The two safety factors of Roache's grid convergence index (SPECIFICATION.md §6.8).
ASYMPTOTIC_FACTOR = 1.25

CAUTIOUS_FACTOR = 3.0

# An order under this reads no convergence; the asymptotic band runs from it to twice the
# element order plus the spread (SPECIFICATION.md §6.8).
MIN_ORDER = 0.5

ASYMPTOTIC_SPREAD = 0.5

# The least growth of the element count between neighbours, a tenth in h (SPECIFICATION.md §6.8).
MIN_GROWTH = 1.21

# The floor under which a difference is not read, in units of numerics.nonlinear.rtol (§6.8).
FLOOR_TIMES_RTOL = 10.0

# brentq's bracket on the observed order, wide of any order a functional shows.
_ORDER_BRACKET = (0.01, 30.0)

Verdict = Literal["asymptotic", "not-asymptotic", "no-order", "floor"]


@dataclass(frozen=True)
class MeshErrorEstimate:
    """The estimate of one quantity on one ladder, of its coarsest mesh's value.

    Parameters
    ----------
    orders
        One observed order per three neighbouring meshes, coarse to fine; ``None`` where those
        three give none.
    order
        The order of the finest three whose two differences are read, uncapped.
    extrapolated
        Richardson's limit from those three, at the order capped at twice the element order;
        ``None`` where they give no usable order.
    estimate
        The estimate of the error, ``δ``.
    floor
        The absolute floor: no difference under it is read and no bar is under it.
    """

    value: float
    elements: tuple[int, ...]
    values: tuple[float, ...]
    orders: tuple[float | None, ...]
    order: float | None
    extrapolated: float | None
    estimate: float
    safety_factor: float
    floor: float
    bar: float
    verdict: Verdict

    def record(self) -> dict[str, Canonicalisable]:
        """Return the estimate as the mapping a dataset holds."""
        return {
            "value": self.value,
            "elements": list(self.elements),
            "values": list(self.values),
            "orders": list(self.orders),
            "order": self.order,
            "extrapolated": self.extrapolated,
            "estimate": self.estimate,
            "safety_factor": self.safety_factor,
            "floor": self.floor,
            "bar": self.bar,
            "verdict": self.verdict,
        }


def estimate(
    values: Sequence[float],
    elements: Sequence[int],
    *,
    floor: float,
    element_order: int,
) -> MeshErrorEstimate:
    """Estimate the mesh error of a ladder's coarsest value, the meshes given coarse to fine.

    Parameters
    ----------
    values
        The quantity on each mesh.
    elements
        Each mesh's element count, from which its size is ``N^(-1/2)``.
    floor
        The floor relative to the finest value, ten times ``numerics.nonlinear.rtol``.
    element_order
        The largest polynomial order of the elements.

    Raises
    ------
    InvalidValueError
        Fewer than three meshes, values and counts of unlike lengths, a value that is not
        finite, or a count under 1.21 times the one before.
    """
    found = tuple(float(value) for value in values)
    counts = tuple(int(count) for count in elements)
    if len(found) != len(counts):
        raise InvalidValueError(
            f"The ladder has {len(found)} values and {len(counts)} counts. A mesh-error ladder "
            "needs one element count per value."
        )
    if len(found) < 3:
        raise InvalidValueError(
            f"The ladder has {len(found)} meshes. A mesh-error ladder needs three meshes or "
            "more to read an order."
        )
    if not all(math.isfinite(value) for value in found):
        raise InvalidValueError(
            f"The ladder's values are {listed(found)}. A mesh-error ladder's values must be finite."
        )
    if not (math.isfinite(floor) and floor >= 0.0):
        raise InvalidValueError(f"The floor is {floor}. It must be finite and not negative.")
    if element_order < 1:
        raise InvalidValueError(f"The element order is {element_order}. It must be 1 or more.")
    if counts[0] < 1:
        raise InvalidValueError(f"An element count is {counts[0]}. It must be positive.")
    for coarse, fine in itertools.pairwise(counts):
        if fine < MIN_GROWTH * coarse:
            raise InvalidValueError(
                f"The element count grows from {coarse} to {fine}, under {MIN_GROWTH} times. "
                "A tenth in h is the least step whose difference reads an order."
            )

    sizes = tuple(count**-0.5 for count in counts)
    absolute_floor = floor * abs(found[-1])
    differences = tuple(fine - coarse for coarse, fine in itertools.pairwise(found))
    read = tuple(diff != 0.0 and abs(diff) >= absolute_floor for diff in differences)
    orders = tuple(
        _order(differences[k], differences[k + 1], sizes[k : k + 3])
        if read[k] and read[k + 1] and differences[k] * differences[k + 1] > 0.0
        else None
        for k in range(len(found) - 2)
    )
    first = found[0]
    spread = max(abs(first - value) for value in found[1:])

    readable = [k for k in range(len(orders)) if read[k] and read[k + 1]]
    order: float | None = None
    extrapolated: float | None = None
    if not any(read):
        verdict: Verdict = "floor"
        delta, factor = spread, CAUTIOUS_FACTOR
    else:
        finest = readable[-1] if readable else None
        order = None if finest is None else orders[finest]
        if finest is None or order is None or order < MIN_ORDER:
            verdict, delta, factor = "no-order", spread, CAUTIOUS_FACTOR
        else:
            capped = min(order, 2.0 * element_order)
            coarse, middle, fine = sizes[finest : finest + 3]
            extrapolated = found[finest + 2] + differences[finest + 1] / (
                (middle / fine) ** capped - 1.0
            )
            delta = max(abs(first - extrapolated), spread)
            upper = 2.0 * element_order + ASYMPTOTIC_SPREAD
            measured = [p for p in orders if p is not None]
            asymptotic = (
                len(orders) >= 2
                and len(measured) == len(orders)
                and all(MIN_ORDER <= p <= upper for p in measured)
                and max(measured) - min(measured) <= ASYMPTOTIC_SPREAD
            )
            verdict = "asymptotic" if asymptotic else "not-asymptotic"
            factor = ASYMPTOTIC_FACTOR if asymptotic else CAUTIOUS_FACTOR
    return MeshErrorEstimate(
        value=first,
        elements=counts,
        values=found,
        orders=orders,
        order=order,
        extrapolated=extrapolated,
        estimate=delta,
        safety_factor=factor,
        floor=absolute_floor,
        bar=max(factor * delta, absolute_floor),
        verdict=verdict,
    )


def _order(coarse_step: float, fine_step: float, sizes: Sequence[float]) -> float | None:
    from scipy.optimize import brentq

    coarse, middle, fine = sizes
    ratio_coarse, ratio_fine = coarse / middle, middle / fine
    target = math.log(coarse_step / fine_step)

    def residual(p: float) -> float:
        return (
            p * math.log(ratio_fine)
            + math.log(ratio_coarse**p - 1.0)
            - math.log(ratio_fine**p - 1.0)
            - target
        )

    low, high = _ORDER_BRACKET
    if residual(low) * residual(high) > 0.0:
        return None
    return float(brentq(residual, low, high, xtol=1e-12, rtol=1e-12))
