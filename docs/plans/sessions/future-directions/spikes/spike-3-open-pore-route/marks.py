"""The measures and marks of Spike 3: landscapes, steps, blockades, L1 to L3 and the crossovers."""

from __future__ import annotations

import math
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from itertools import combinations, pairwise

from blocked_pore import CONDITIONS, HALF_LENGTH_NM, PORE_RADIUS_NM, Condition

from nanopnp.core.constants import BOLTZMANN, REFERENCE_TEMPERATURE_K

# The corrections file's 298.15 K; 1 pN nm is 1e-21 J.
KT_PN_NM = BOLTZMANN * REFERENCE_TEMPERATURE_K * 1e21

HOLDS, UNDECIDED, FAILS = "holds", "undecided", "fails"

# The brief's marks and bands, in kT and as fractions of the current (*Marks*).
FLAT_KT = 1.0
STEP_READ_KT = 0.5
BAND_KT = 0.1
SMALL_BLOCKADE = 0.02
SMALL_BLOCKADE_MARK = 0.004
BLOCKADE_FRACTION = 0.2
BLOCKADE_BAND = 0.001
BLOCKADE_BAND_FRACTION = 0.1


def landscape(positions_nm: Sequence[float], forces_pN: Sequence[float]) -> list[float]:
    """Return ``-int F dz`` from the first position, by the trapezoidal rule, in ``kT``."""
    total, curve = 0.0, [0.0]
    for (z0, f0), (z1, f1) in pairwise(zip(positions_nm, forces_pN, strict=True)):
        total -= 0.5 * (f0 + f1) * (z1 - z0) / KT_PN_NM
        curve.append(total)
    return curve


def worst(states: Iterable[str]) -> str:
    """Return the state of a ratio from those of its measures: one failure decides it."""
    found = set(states)
    if FAILS in found:
        return FAILS
    return UNDECIDED if UNDECIDED in found else HOLDS


def _against(value: float, mark: float, band: float) -> str:
    if abs(value - mark) <= band:
        return UNDECIDED
    return FAILS if value > mark else HOLDS


@dataclass(frozen=True)
class LandscapeMark:
    """L1 at one ratio and condition."""

    condition: Condition
    size_kT: float
    difference_kT: float
    at_nm: float
    mark_kT: float
    state: str


def mark_landscapes(
    positions_nm: Sequence[float],
    reference: Mapping[Condition, Sequence[float]],
    route: Mapping[Condition, Sequence[float]],
) -> tuple[list[LandscapeMark], bool]:
    """Return L1 of each condition's landscapes, and whether the ratio leaves it untested."""
    sizes = {each: max(abs(u) for u in curve) for each, curve in reference.items()}
    untested = all(size <= FLAT_KT for size in sizes.values())
    marks = []
    for condition, curve in reference.items():
        apart = [abs(a - b) for a, b in zip(route[condition], curve, strict=True)]
        difference = max(apart)
        mark = min(1.0, max(0.5, 0.5 * sizes[condition]))
        marks.append(
            LandscapeMark(
                condition=condition,
                size_kT=sizes[condition],
                difference_kT=difference,
                at_nm=positions_nm[apart.index(difference)],
                mark_kT=mark,
                state=HOLDS if untested else _against(difference, mark, BAND_KT),
            )
        )
    return marks, untested


@dataclass(frozen=True)
class StepMark:
    """One reading of L2: a step's sign, or the order of two."""

    reading: str
    reference_kT: float
    route_kT: float
    state: str


def _sign_state(reference_kT: float, route_kT: float) -> str:
    if abs(route_kT) <= BAND_KT:
        return UNDECIDED
    return HOLDS if math.copysign(1.0, route_kT) == math.copysign(1.0, reference_kT) else FAILS


def mark_steps(
    reference: Mapping[Condition, float], route: Mapping[Condition, float]
) -> list[StepMark]:
    """Return L2's readings: each sign, then each order within the charges and the biases."""
    marks = [
        StepMark(f"sign at {each.label}", step, route[each], _sign_state(step, route[each]))
        for each, step in reference.items()
        if abs(step) > STEP_READ_KT
    ]
    charges = [each for each in reference if each.bias_V == 0.05]
    biases = [each for each in reference if each.charge_e == -4.0]
    for members in (charges, biases):
        for first, second in combinations(members, 2):
            apart = reference[first] - reference[second]
            if abs(apart) > STEP_READ_KT:
                found = route[first] - route[second]
                reading = f"{first.label} over {second.label}"
                marks.append(StepMark(reading, apart, found, _sign_state(apart, found)))
    return marks


@dataclass(frozen=True)
class BlockadeMark:
    """L3 at one ratio, condition and position."""

    condition: Condition
    z_nm: float
    reference: float
    route: float
    mark: float
    state: str

    @property
    def difference(self) -> float:
        return abs(self.route - self.reference)


def inside_lumen(ratio: float, z_nm: float) -> bool:
    """Return whether the whole sphere lies inside the lumen."""
    return abs(z_nm) + ratio * PORE_RADIUS_NM <= HALF_LENGTH_NM + 1e-9


def mark_blockade(
    condition: Condition, z_nm: float, reference: float, route: float
) -> BlockadeMark:
    """Return L3 at one position."""
    mark = BLOCKADE_FRACTION * reference if reference > SMALL_BLOCKADE else SMALL_BLOCKADE_MARK
    band = max(BLOCKADE_BAND, BLOCKADE_BAND_FRACTION * mark)
    state = _against(abs(route - reference), mark, band)
    return BlockadeMark(condition, z_nm, reference, route, mark, state)


@dataclass(frozen=True)
class Crossover:
    """The largest ratio at which a route holds, as a range; None is no crossover."""

    lower: float | None
    upper: float | None

    def __str__(self) -> str:
        def named(value: float | None) -> str:
            return "none" if value is None else f"{value:g}"

        if self.lower == self.upper:
            return named(self.lower)
        return f"{named(self.lower)} to {named(self.upper)}"


def crossover(states: Mapping[float, str]) -> Crossover:
    """Return the crossover of the judged ratios' states; the others are left out of ``states``."""

    def largest(holding: set[str]) -> float | None:
        reached = None
        for ratio in sorted(states):
            if states[ratio] not in holding:
                break
            reached = ratio
        return reached

    return Crossover(lower=largest({HOLDS}), upper=largest({HOLDS, UNDECIDED}))


def check_the_marks() -> dict[str, bool]:
    """Return what the marks say of made-up landscapes, steps and blockades: no solve enters."""
    positions = [-14.0, 0.0, 14.0]
    first, second, third, fourth, fifth = CONDITIONS
    made = {first: 1.0, second: -3.0, third: -6.0, fourth: -1.5, fifth: -5.8}
    curves = {each: [0.0, 0.5 * step, step] for each, step in made.items()}
    nothing = {each: [0.0, 0.0, 0.0] for each in made}
    near = {each: [0.0, 0.5 * step, step + 0.95] for each, step in made.items()}
    same, _ = mark_landscapes(positions, curves, curves)
    none, untested = mark_landscapes(positions, curves, nothing)
    close, _ = mark_landscapes(positions, curves, near)
    flat = {each: [0.0, 0.1, 0.2] for each in made}
    _, flat_untested = mark_landscapes(positions, flat, nothing)
    reversed_steps = {each: -step for each, step in made.items()}
    ordered = [mark.state for mark in mark_steps(made, made)]
    ok, no, maybe = HOLDS, FAILS, UNDECIDED
    return {
        "a route equal to the reference holds": worst(each.state for each in same) == ok
        and worst(ordered) == ok,
        "six orders and five signs are read": len(ordered) == 11,
        "a route of no force fails on a tested ratio": worst(each.state for each in none) == no
        and not untested,
        "a flat ratio holds, untested": flat_untested,
        "0.95 kT against a mark of 1 kT is undecided": close[2].state == maybe,
        "1.05 kT against a mark of 1 kT is undecided": _against(1.05, 1.0, BAND_KT) == maybe,
        "1.11 kT against a mark of 1 kT fails": _against(1.11, 1.0, BAND_KT) == no,
        "a step of the wrong sign fails": worst(
            each.state for each in mark_steps(made, reversed_steps)
        )
        == no,
        "L3 takes a fifth of 0.1": mark_blockade(first, 0.0, 0.1, 0.117).state == ok
        and mark_blockade(first, 0.0, 0.1, 0.119).state == maybe
        and mark_blockade(first, 0.0, 0.1, 0.123).state == no,
        "L3 takes 0.004 of 0.01": mark_blockade(first, 0.0, 0.01, 0.0125).state == ok
        and mark_blockade(first, 0.0, 0.01, 0.0145).state == maybe
        and mark_blockade(first, 0.0, 0.01, 0.0155).state == no,
        "a route that fails first has no crossover": str(crossover({0.1: no, 0.2: ok})) == "none",
        "an undecided ratio makes a range": str(crossover({0.1: ok, 0.2: maybe, 0.3: ok, 0.5: no}))
        == "0.1 to 0.3",
        "a ratio not judged is passed over": str(crossover({0.1: ok, 0.3: ok, 0.5: no})) == "0.3",
        "27 positions hold the whole sphere": sum(
            inside_lumen(ratio, z)
            for ratio in (0.1, 0.2, 0.3, 0.5, 0.7)
            for z in (0.0, 2.0, -2.0, 4.0, -4.0, 5.5, -5.5, 6.5, -6.5, 7.5, -7.5, 10.0, -10.0)
        )
        == 27,
    }
