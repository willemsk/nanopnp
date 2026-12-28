"""A field's integral and average over the pore's cross-sections, z = z₀, about the axis."""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING

from nanopnp.core.errors import InvalidValueError
from nanopnp.physics.registry import transport_model
from nanopnp.post.fields import field_at, field_values
from nanopnp.post.indicator import axial_indicator, fluid_elements, lumen_indicator
from nanopnp.post.qoi import indicator_currents, term_loads
from nanopnp.post.stage import membrane_band

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.core.typing import GridFunction
    from nanopnp.mesh.adapter import MeshData
    from nanopnp.numerics.measures import Measures
    from nanopnp.physics.interface import ModelSolution
    from nanopnp.post.fields import SolutionFields

__all__ = [
    "SECTION_CURRENTS",
    "SectionCurrents",
    "SectionValues",
    "section_currents",
    "section_values",
]

SECTION_CURRENTS = 9
"""How many sections, evenly inside the membrane's span, a run's section currents read."""

_BAND_SHARE = 0.1
"""A section's band is at most this share of the span wide on each side of it."""

_NM = 1e-9

_GAUSS_POINTS = 4
"""Gauss-Legendre points per stretch: exact for ``f r`` of degree up to 7, a cubic's being 4."""


@dataclass(frozen=True)
class SectionValues:
    """A quantity over each section z = z₀, in SI.

    Parameters
    ----------
    z_nm
        Each section's height.
    area_m2
        The area of each section the quantity's field covers, ``2π ∫ r dr``.
    integral
        ``2π ∫ f r dr`` over that area, in the quantity's unit times m².
    average
        The integral over the area; NaN where the area is zero.
    solids
        Whether the area holds more than the fluid's: a part of the membrane or the protein.
    """

    z_nm: np.ndarray
    area_m2: np.ndarray
    integral: np.ndarray
    average: np.ndarray
    solids: np.ndarray


def section_values(
    fields: SolutionFields, quantity: str, z_nm: Sequence[float] | np.ndarray
) -> SectionValues:
    """Return a quantity's integral and average over each section z = z₀ the field covers.

    Each section is cut at every crossing of the line with an edge between the corners of the
    quantity's cells, and each stretch between two crossings, within one cell, is integrated by
    four Gauss points read by the field's own basis; a stretch whose midpoint the field does not
    cover, such as one through the solid, is left out.
    """
    import numpy as np

    points_m, cells, _ = field_values(fields, quantity)
    corners_nm = np.asarray(points_m, dtype=np.float64)[np.asarray(cells)[:, :3]] / _NM
    starts = corners_nm.reshape(-1, 2)
    ends = corners_nm[:, [1, 2, 0]].reshape(-1, 2)
    heights = np.atleast_1d(np.asarray(z_nm, dtype=np.float64))
    nodes, weights = np.polynomial.legendre.leggauss(_GAUSS_POINTS)
    spans: list[np.ndarray] = []
    for height in heights:
        spans.append(_stretches(starts, ends, height))
    lower = np.concatenate([span[:, 0] for span in spans]) if spans else np.zeros(0)
    upper = np.concatenate([span[:, 1] for span in spans]) if spans else np.zeros(0)
    owner = np.repeat(np.arange(len(heights)), [len(span) for span in spans])
    middle, half = 0.5 * (lower + upper), 0.5 * (upper - lower)
    r_nm = np.concatenate(
        [middle[:, None] + half[:, None] * nodes[None, :], middle[:, None]], axis=1
    )
    z_of = np.repeat(heights[owner][:, None], _GAUSS_POINTS + 1, axis=1)
    read = np.asarray(field_at(fields, quantity, r_nm, z_of), dtype=np.float64)
    kept = np.isfinite(read[:, -1])
    # 2π ∫ f r dr over a stretch: half its length times Σ wₖ f(rₖ) rₖ, r in metres.
    weighted = half[:, None] * _NM * weights[None, :] * r_nm[:, :-1] * _NM
    pieces = 2.0 * np.pi * np.where(kept, np.sum(weighted * read[:, :-1], axis=1), 0.0)
    areas = 2.0 * np.pi * np.where(kept, np.sum(weighted, axis=1), 0.0)
    integral = np.bincount(owner, weights=pieces, minlength=len(heights))
    area = np.bincount(owner, weights=areas, minlength=len(heights))
    with np.errstate(invalid="ignore", divide="ignore"):
        average = np.where(area > 0.0, integral / np.where(area > 0.0, area, 1.0), np.nan)
    solid = kept & ~fields.locate(middle, heights[owner]).inside("fluid")
    solids = np.bincount(owner, weights=solid, minlength=len(heights)) > 0.0
    return SectionValues(heights, area, integral, average, solids)


def _stretches(starts: np.ndarray, ends: np.ndarray, height: float) -> np.ndarray:
    # The stretches of the line z = height between consecutive crossings of the cells' edges,
    # each (r_low, r_high) in nm.
    import numpy as np

    z_a, z_b = starts[:, 1] - height, ends[:, 1] - height
    crossing = (z_a * z_b <= 0.0) & (z_a != z_b)
    share = z_a[crossing] / (z_a[crossing] - z_b[crossing])
    r_at = starts[crossing, 0] + share * (ends[crossing, 0] - starts[crossing, 0])
    flat = (z_a == 0.0) & (z_b == 0.0)
    found = np.concatenate([r_at, starts[flat, 0], ends[flat, 0]])
    if found.size < 2:
        return np.zeros((0, 2))
    found = np.sort(found)
    span = float(found[-1] - found[0])
    merged = found[np.concatenate([[True], np.diff(found) > 1e-12 * max(span, 1.0)])]
    return np.column_stack([merged[:-1], merged[1:]])


@dataclass(frozen=True)
class SectionCurrents:
    """The current through sections of the pore, by the indicator form.

    Parameters
    ----------
    z_nm
        Each section's height.
    span_nm
        The heights that a section lies between, ``(lower, upper)``: the membrane's two faces.
    currents_A
        Each species' current through each section, by its name.
    total_A
        The total through each section.
    half_nm
        How far each section's band reaches to each side of it.
    equilibrium
        Whether nothing drives a current between equal reservoirs, at zero bias or for want of a
        term that would, so that every species' current is round-off.
    terms_A
        What each term of a species' flux carries through each section, by the species' name and
        the term's, the stabilisation's among them; None where it was not asked for. They add up
        to the species' current, and each is a mean over the section's band: unlike their sum, a
        term's current changes with the height.
    """

    z_nm: np.ndarray
    span_nm: tuple[float, float]
    currents_A: dict[str, np.ndarray]
    total_A: np.ndarray
    half_nm: np.ndarray
    equilibrium: bool = False
    terms_A: dict[str, dict[str, np.ndarray]] | None = None

    def departure(self, recorded: Mapping[str, object]) -> float | None:
        """Return the largest difference from a run's recorded currents, over its largest species'.

        Each section's species currents and its total are compared with ``currents_A`` and
        ``current_A`` of the record's quantities; None at equilibrium, or where the record holds
        no species current.
        """
        import numpy as np

        species = recorded.get("currents_A")
        total = recorded.get("current_A")
        if (
            self.equilibrium
            or not isinstance(species, Mapping)
            or not isinstance(total, int | float)
        ):
            return None
        largest = max((abs(float(value)) for value in species.values()), default=0.0)
        if largest == 0.0:
            return None
        gaps = [np.abs(self.total_A - total)]
        gaps += [
            np.abs(self.currents_A[name] - float(value))
            for name, value in species.items()
            if name in self.currents_A
        ]
        return float(np.max(np.concatenate(gaps))) / largest


def section_currents(
    solution: ModelSolution,
    measures: Measures,
    data: MeshData,
    z_nm: Sequence[float] | np.ndarray,
    *,
    order: int,
    by_term: bool = False,
) -> SectionCurrents:
    """Return the current through each section z = z₀ between the membrane's faces.

    Each section's current is the indicator form's with the indicator's band at the section,
    each side the lesser of a tenth of the membrane's span and the distance to the nearer face:
    only there does a section separate the two electrodes.

    Parameters
    ----------
    by_term
        Whether to give the current of each term of each species' flux too.

    Raises
    ------
    InvalidValueError
        A section at or beyond a face of the membrane.
    SelectionError
        The mesh carries no membrane.
    """
    import numpy as np

    lower, upper = membrane_band(data, fraction=1.0)
    heights = np.atleast_1d(np.asarray(z_nm, dtype=np.float64))
    outside = [float(z) for z in heights if not lower < z < upper]
    if outside:
        raise InvalidValueError(
            f"A current through a section is read between the membrane's faces, {lower:.4g} nm < "
            f"z < {upper:.4g} nm. The section at z = {outside[0]:.4g} nm is not: there it does not "
            "separate the two electrodes.",
            rule=("NUM-24", "NUM-26"),
        )
    half = _half_bands(heights, (lower, upper), upper - lower)
    mesh = solution.space.mesh
    indicators = (
        axial_indicator(mesh, lower_nm=float(z - each), upper_nm=float(z + each), order=order)
        for z, each in zip(heights, half, strict=True)
    )
    return _through(solution, measures, indicators, heights, half, (lower, upper), by_term=by_term)


def lumen_currents(
    solution: ModelSolution,
    measures: Measures,
    data: MeshData,
    z_nm: Sequence[float] | np.ndarray,
    *,
    order: int,
    by_term: bool = False,
) -> SectionCurrents:
    """Return the current through each section of the lumen, beyond the membrane's faces too.

    As :func:`section_currents`, with an indicator that steps in the lumen alone, so that a
    section lies anywhere between the ends of the pore's wall. Each band reaches a tenth of the
    membrane's span to each side, or to the nearer end of the wall. ``span_nm`` is the wall's.

    Raises
    ------
    InvalidValueError
        A section at or beyond an end of the pore's wall.
    IndicatorError
        A section that does not separate the two reservoirs.
    SelectionError
        The mesh carries no membrane.
    """
    import numpy as np

    lower, upper = membrane_band(data, fraction=1.0)
    elements = fluid_elements(solution.space.mesh)
    low, high = elements.wall_nm
    heights = np.atleast_1d(np.asarray(z_nm, dtype=np.float64))
    outside = [float(z) for z in heights if not low < z < high]
    if outside:
        raise InvalidValueError(
            f"A section of the pore's lumen lies between the ends of the pore's wall, {low:.4g} nm "
            f"< z < {high:.4g} nm. The section at z = {outside[0]:.4g} nm does not.",
            rule=("NUM-24", "NUM-26"),
        )
    half = _half_bands(heights, (low, high), upper - lower)
    indicators = (
        lumen_indicator(elements, lower_nm=float(z - each), upper_nm=float(z + each), order=order)
        for z, each in zip(heights, half, strict=True)
    )
    return _through(solution, measures, indicators, heights, half, (low, high), by_term=by_term)


def _half_bands(
    heights: np.ndarray, between: tuple[float, float], membrane_nm: float
) -> np.ndarray:
    import numpy as np

    nearer = np.minimum(heights - between[0], between[1] - heights)
    return np.asarray(np.minimum(_BAND_SHARE * membrane_nm, nearer), dtype=np.float64)


def _through(
    solution: ModelSolution,
    measures: Measures,
    indicators: Iterable[GridFunction],
    heights: np.ndarray,
    half_nm: np.ndarray,
    span_nm: tuple[float, float],
    *,
    by_term: bool,
) -> SectionCurrents:
    import numpy as np

    if by_term:
        # One vector a term serves every height, and the terms' sum is the whole flux's integral
        # to round-off, so that no height is integrated again.
        terms = _by_term(solution, measures, indicators)
        currents = {
            name: np.sum([np.zeros(len(heights)), *parts.values()], axis=0)
            for name, parts in terms.items()
        }
    else:
        terms = None
        found: dict[str, list[float]] = {name: [] for name in transport_model(solution).species}
        for indicator in indicators:
            for name, value in indicator_currents(solution, measures, indicator).items():
                found[name].append(value)
        currents = {name: np.asarray(values) for name, values in found.items()}
    total = np.sum(list(currents.values()), axis=0) if currents else np.zeros(len(heights))
    return SectionCurrents(
        heights,
        span_nm,
        currents,
        np.asarray(total, dtype=np.float64),
        half_nm,
        terms_A=terms,
    )


def _by_term(
    solution: ModelSolution, measures: Measures, indicators: Iterable[GridFunction]
) -> dict[str, dict[str, np.ndarray]]:
    import numpy as np

    found: dict[str, dict[str, list[float]]] = {
        name: {} for name in transport_model(solution).species
    }
    loads = None
    for indicator in indicators:
        if loads is None:
            loads = term_loads(solution, measures, indicator.space)
        for name, parts in loads.currents(indicator).items():
            for part, value in parts.items():
                found[name].setdefault(part, []).append(value)
    return {
        name: {part: np.asarray(values) for part, values in parts.items()}
        for name, parts in found.items()
    }
