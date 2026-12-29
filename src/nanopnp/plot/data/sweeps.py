"""A sweep's quantities against its swept value, as curves, lines and rows."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from nanopnp.io.artefact import SWEEP_SCHEMA, Artefact

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

_BIAS = "boundary_conditions.bias_V"
"""The case path of the bias, the axis a sweep's points are placed on as the current reports it."""


@dataclass(frozen=True)
class SweepCurves:
    """A sweep's scalar quantities against its swept axis, ordered by the axis value.

    Parameters
    ----------
    group
        Per point, the values of the sweep's other axes; one curve is drawn per group.
    index
        Per point, its index in the sweep's plan.
    """

    axis: str
    x: np.ndarray
    ok: np.ndarray
    quantities: dict[str, np.ndarray]
    group: tuple[str, ...] = ()
    index: tuple[int, ...] = ()


def _scalars(quantities: Mapping[str, Any]) -> dict[str, float]:
    return {
        key: float(value)
        for key, value in quantities.items()
        if isinstance(value, int | float) and not isinstance(value, bool)
    }


def _axis_value(row: Mapping[str, Any], axis: str) -> float:
    value = row["assignments"].get(axis, row["index"])
    try:
        return float(value)
    except (TypeError, ValueError):
        return float(row["index"])


def sweep_curves(rows: Sequence[Mapping[str, Any]]) -> SweepCurves | None:
    """Return the curves of a sweep's rows, a point that is not ``ok`` kept and flagged."""
    import numpy as np

    if not rows:
        return None
    paths = sorted({path for row in rows for path in row["assignments"]})
    varying = [p for p in paths if len({str(row["assignments"].get(p)) for row in rows}) > 1]
    axis = varying[0] if varying else (paths[0] if paths else "index")
    # Another axis takes several values at one x; a path moved with the axis takes one.
    at_x: dict[str, dict[str, set[str]]] = {p: {} for p in varying[1:]}
    for row in rows:
        x_value = str(row["assignments"].get(axis))
        for p, seen in at_x.items():
            seen.setdefault(x_value, set()).add(str(row["assignments"].get(p)))
    others = [p for p, seen in at_x.items() if any(len(v) > 1 for v in seen.values())]

    def group_of(row: Mapping[str, Any]) -> str:
        return ", ".join(f"{p.rsplit('.', 1)[-1]}={row['assignments'].get(p)}" for p in others)

    ordered = sorted(rows, key=lambda row: (group_of(row), _axis_value(row, axis)))
    names = sorted({k for row in ordered for k in _scalars(row.get("quantities") or {})})
    series = {
        name: np.array(
            [_scalars(row.get("quantities") or {}).get(name, np.nan) for row in ordered],
            dtype=np.float64,
        )
        for name in names
    }
    return SweepCurves(
        axis=axis,
        x=np.array([_axis_value(row, axis) for row in ordered], dtype=np.float64),
        ok=np.array([row["status"] == "ok" for row in ordered], dtype=bool),
        quantities=series,
        group=tuple(group_of(row) for row in ordered),
        index=tuple(int(row["index"]) for row in ordered),
    )


def cis_referenced_bias_V(curves: SweepCurves) -> np.ndarray:
    """Return each point's bias as the current is reported against it, ``φ_trans - φ_cis``.

    A point that recorded no bias, as a failed one, takes its assigned bias, flipped where the
    recorded ones are the assigned ones' negatives (``ground: trans``). Where no point at a
    non-zero bias recorded one, the side of the ground is unknown and such a point is NaN.
    """
    import numpy as np

    recorded = curves.quantities.get("bias_V")
    if recorded is None:
        return curves.x
    both = np.isfinite(recorded) & (curves.x != 0.0)
    if not both.any():
        return np.where(np.isfinite(recorded), recorded, np.where(curves.x == 0.0, 0.0, np.nan))
    flipped = bool(np.median(recorded[both] / curves.x[both]) < 0.0)
    assigned = -curves.x if flipped else curves.x
    return np.where(np.isfinite(recorded), recorded, assigned)


@dataclass(frozen=True)
class SweepLine:
    """One line of a sweep's curves: its points, in the axis's order, and where they stand.

    Parameters
    ----------
    group
        The values of the sweep's other axes the line holds, as :attr:`SweepCurves.group`.
    points
        The line's points, as indices into the curves' arrays.
    x
        Each point's place in SI: over the bias, the bias its current is reported against.
    """

    group: str
    points: np.ndarray
    x: np.ndarray


def sweep_lines(curves: SweepCurves, *, ok_only: bool) -> tuple[SweepLine, ...]:
    """Return a line per value of a sweep's other axes, a point at no finite place left out.

    With ``ok_only``, a point that did not end ``ok`` is left out too. Over the bias, a point
    stands at :func:`cis_referenced_bias_V`, so a point and a run of one physical bias share
    their place.
    """
    import numpy as np

    x = cis_referenced_bias_V(curves) if curves.axis == _BIAS else curves.x
    groups = np.asarray(curves.group, dtype=object)
    found = []
    for group in dict.fromkeys(curves.group):
        kept = (groups == group) & np.isfinite(x)
        if ok_only:
            kept &= curves.ok
        points = np.flatnonzero(kept)
        if len(points):
            found.append(SweepLine(group, points, x[points]))
    return tuple(found)


def sweep_rows(artefact: Artefact) -> list[Mapping[str, Any]] | None:
    """Return the dataset rows of a sweep artefact, or None for another schema."""
    if artefact.schema != SWEEP_SCHEMA:
        return None
    rows = artefact.summary.get("rows")
    return list(rows) if isinstance(rows, list) else None
