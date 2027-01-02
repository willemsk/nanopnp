"""A map's conditioned contour, what is measured on it and the gate that judges it (FR-08)."""

from __future__ import annotations

import math
import re
from collections.abc import Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING

from shapely.geometry import LinearRing, Polygon
from shapely.validation import explain_validity

from nanopnp.core.hashing import Canonicalisable
from nanopnp.core.stages import CancelToken, Progress
from nanopnp.density.radii import KERNEL_RADII, ResolvedRadii, resolve_radii
from nanopnp.geometry.contour.outline import (
    ContourGateError,
    _at,
    assemble_region,
    canonical,
    close_and_open,
    enforce_spacing,
    exterior,
    extract_loops,
    innermost_crossings,
    mid_planes,
    resample,
    simplify,
    splined,
    taubin,
)
from nanopnp.geometry.probe import probe_radius_profile
from nanopnp.geometry.profile import feature_sizes, signed_area
from nanopnp.io.case import Contour, Density
from nanopnp.structure.ensemble import AlignedEnsemble
from nanopnp.structure.protonated import RadiusEdit, residue_radius_scales
from nanopnp.symmetry.reduce import ReducedMap

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

CLOSING_SPACINGS = 2.0

RESAMPLE_SPACINGS = 0.5

SPLINE_SPACINGS = 1.25
"""A spline's samples, in grid spacings.

The feature-size criterion measures two edges either side of a vertex. On 2WCD, samples at 1.05 and
1.08 spacings failed it or only just met it; at 1.25 the loop has 0.117 nm against 0.1 nm [measured
at h = 0.05 nm].
"""

BAND_HIGH_NM = 1.5

FEATURE_FACTOR = 2.0


@dataclass(frozen=True)
class ConditionedContour:
    """The conditioned loop, and what conditioning did to it."""

    loop: np.ndarray
    raw_loops: tuple[np.ndarray, ...]
    record: dict[str, Canonicalisable]


def condition(
    mean: np.ndarray,
    r_nm: np.ndarray,
    z_nm: np.ndarray,
    *,
    spacing_nm: float,
    isolevel: float,
    smoothing: str,
    simplify_tol_nm: float,
    spline: bool = False,
) -> ConditionedContour:
    """Run the conditioning steps on a stage-3 mean.

    Parameters
    ----------
    spline
        Sample a spline through the smoothed points, in place of the simplification.

    Raises
    ------
    ContourGateError
        From extraction, the morphology or simplification.
    """
    import numpy as np

    loops = extract_loops(mean, r_nm, z_nm, isolevel)
    if not loops:
        raise ContourGateError(
            criterion="loop topology",
            measured=f"the map has no closed contour at isolevel {isolevel}",
            threshold="one closed loop",
            where=f"over the whole grid, whose largest value is {float(np.max(mean)):.4g}",
            numbers={"isolevel": isolevel, "largest": float(np.max(mean))},
            case_paths=("geometry.contour.isolevel",),
        )
    steps: dict[str, Canonicalisable] = {}

    def record(step: str, points: np.ndarray) -> None:
        steps[step] = {"vertices": len(points), "area_nm2": abs(signed_area(points))}

    region = assemble_region(loops)
    steps["contour"] = {
        "loops": len(loops),
        "vertices": sum(len(loop) for loop in loops),
        "area_nm2": float(region.area),
    }
    body, morphology = close_and_open(region, CLOSING_SPACINGS * spacing_nm)
    points = exterior(body)
    record("morphology", points)
    if smoothing == "taubin":
        points = resample(points, RESAMPLE_SPACINGS * spacing_nm)
        record("resampled", points)
        points = taubin(points)
        record("taubin", points)
    if spline:
        points = splined(points, SPLINE_SPACINGS * spacing_nm)
        record("spline", points)
    else:
        points = simplify(points, simplify_tol_nm)
        record("simplified", points)
    points, removed = enforce_spacing(points, spacing_nm)
    record("spacing", points)
    loop = canonical(points)
    return ConditionedContour(
        loop=loop,
        raw_loops=tuple(loops),
        record={
            "steps": steps,
            "holes_filled": morphology["holes_filled"],
            "spacing_removed": removed,
        },
    )


_LOCATION = re.compile(r"\[(-?[0-9.eE+-]+) (-?[0-9.eE+-]+)\]")


@dataclass(frozen=True)
class ContourMeasurement:
    """Every geometric criterion measured on one loop, and which of them it fails."""

    record: dict[str, Canonicalisable]
    failures: tuple[ContourGateError, ...]

    @property
    def passed(self) -> bool:
        """Whether the loop meets every criterion."""
        return not self.failures


def measure(
    loop: np.ndarray,
    *,
    spacing_nm: float,
    planes_nm: np.ndarray,
    probe_nm: np.ndarray,
) -> ContourMeasurement:
    """Measure the loop against every criterion, refusing nothing."""
    import numpy as np

    points = np.asarray(loop, dtype=np.float64)
    h_c = spacing_nm
    record: dict[str, Canonicalisable] = {"h_c_nm": h_c}
    failures: list[ContourGateError] = []

    polygon = Polygon(points) if len(points) >= 3 else None
    if polygon is None or not LinearRing(points).is_simple or not polygon.is_valid:
        reason = "fewer than three vertices" if polygon is None else explain_validity(polygon)
        found = _LOCATION.search(reason)
        location = (float(found.group(1)), float(found.group(2))) if found else None
        where = _at(*location) if location is not None else "over the loop"
        failures.append(
            ContourGateError(
                criterion="validity and simplicity",
                measured=f"the loop is not simple ({reason})",
                threshold="a simple ring",
                where=where,
                location_nm=location,
                numbers={
                    "vertices": len(points),
                    **({} if location is None else {"r_nm": location[0], "z_nm": location[1]}),
                },
                case_paths=("geometry.contour.isolevel",),
            )
        )
        if polygon is None:
            return ContourMeasurement(record=record, failures=tuple(failures))

    nearest = int(np.argmin(points[:, 0]))
    axis_r = float(points[nearest, 0])
    record["axis_clearance"] = {
        "value_nm": axis_r,
        "threshold_nm": h_c,
        "r_nm": axis_r,
        "z_nm": float(points[nearest, 1]),
    }
    if not axis_r >= h_c:
        failures.append(
            ContourGateError(
                criterion="loop topology",
                measured=f"the loop comes within {axis_r:.4g} nm of the axis",
                threshold=f"a clearance of h_c = {h_c} nm",
                where=_at(axis_r, float(points[nearest, 1])),
                location_nm=(axis_r, float(points[nearest, 1])),
                numbers={
                    "clearance_nm": axis_r,
                    "h_c_nm": h_c,
                    "r_nm": axis_r,
                    "z_nm": float(points[nearest, 1]),
                },
                case_paths=("geometry.contour.isolevel",),
            )
        )

    lengths = np.linalg.norm(np.roll(points, -1, axis=0) - points, axis=1)
    edge = int(np.argmin(lengths))
    middle = 0.5 * (points[edge] + points[(edge + 1) % len(points)])
    record["vertex_spacing"] = {
        "value_nm": float(lengths[edge]),
        "threshold_nm": h_c,
        "r_nm": float(middle[0]),
        "z_nm": float(middle[1]),
    }
    if not lengths[edge] >= h_c:
        failures.append(
            ContourGateError(
                criterion="minimum vertex spacing",
                measured=f"an edge is {float(lengths[edge]):.4g} nm long",
                threshold=f"an edge of at least h_c = {h_c} nm",
                where=_at(float(middle[0]), float(middle[1])),
                location_nm=(float(middle[0]), float(middle[1])),
                numbers={
                    "length_nm": float(lengths[edge]),
                    "h_c_nm": h_c,
                    "r_nm": float(middle[0]),
                    "z_nm": float(middle[1]),
                },
                case_paths=("geometry.contour.isolevel",),
            )
        )

    sizes = feature_sizes(points)
    pinch = int(np.argmin(sizes))
    record["feature_size"] = {
        "value_nm": float(sizes[pinch]),
        "threshold_nm": FEATURE_FACTOR * h_c,
        "r_nm": float(points[pinch, 0]),
        "z_nm": float(points[pinch, 1]),
    }
    if not sizes[pinch] > FEATURE_FACTOR * h_c:
        failures.append(
            ContourGateError(
                criterion="minimum local feature size",
                measured=f"{float(sizes[pinch]):.4g} nm",
                threshold=(
                    f"a feature size above {FEATURE_FACTOR:g} h_c = {FEATURE_FACTOR * h_c:.4g} nm"
                ),
                where=_at(float(points[pinch, 0]), float(points[pinch, 1])),
                location_nm=(float(points[pinch, 0]), float(points[pinch, 1])),
                numbers={
                    "size_nm": float(sizes[pinch]),
                    "factor": FEATURE_FACTOR,
                    "h_c_nm": h_c,
                    "bound_nm": FEATURE_FACTOR * h_c,
                    "r_nm": float(points[pinch, 0]),
                    "z_nm": float(points[pinch, 1]),
                },
                case_paths=("geometry.contour.isolevel",),
            )
        )

    planes = np.asarray(planes_nm, dtype=np.float64)
    probe = np.asarray(probe_nm, dtype=np.float64)
    lumen = innermost_crossings([points], planes)
    margin = lumen - probe
    record["radius_profile"] = {
        "z_nm": planes.tolist(),
        "probe_nm": probe.tolist(),
        "lumen_nm": lumen.tolist(),
    }
    measured = np.isfinite(margin)
    if not np.any(measured):
        failures.append(
            ContourGateError(
                criterion="radius profile",
                measured="no mid-plane between z nodes crosses the loop",
                threshold="at least one plane",
                where="over the loop's z extent",
                numbers={
                    "planes": len(planes),
                    "loop_low_z_nm": float(points[:, 1].min()),
                    "loop_high_z_nm": float(points[:, 1].max()),
                },
                case_paths=("geometry.contour.isolevel",),
            )
        )
        return ContourMeasurement(record=record, failures=tuple(failures))
    low = int(np.nanargmin(np.where(measured, margin, np.nan)))
    high = int(np.nanargmax(np.where(measured, margin, np.nan)))
    constriction = int(np.nanargmin(np.where(measured, lumen, np.nan)))
    record["band"] = {
        "low": {"value_nm": float(margin[low]), "threshold_nm": -h_c, "z_nm": float(planes[low])},
        "high": {
            "value_nm": float(margin[high]),
            "threshold_nm": BAND_HIGH_NM,
            "z_nm": float(planes[high]),
        },
    }
    record["constriction"] = {
        "r_nm": float(lumen[constriction]),
        "z_nm": float(planes[constriction]),
    }
    if not margin[low] >= -h_c:
        failures.append(
            ContourGateError(
                criterion="radius profile",
                measured=(
                    f"the lumen lies {float(-margin[low]):.4g} nm inside the probe radius "
                    f"{float(probe[low]):.4f} nm"
                ),
                threshold=f"r_c - R_p >= -h_c = {-h_c} nm",
                where=_at(float(lumen[low]), float(planes[low])),
                location_nm=(float(lumen[low]), float(planes[low])),
                numbers={
                    "inside_nm": float(-margin[low]),
                    "probe_nm": float(probe[low]),
                    "h_c_nm": h_c,
                    "r_nm": float(lumen[low]),
                    "z_nm": float(planes[low]),
                },
                case_paths=("geometry.contour.isolevel",),
            )
        )
    if not margin[high] <= BAND_HIGH_NM:
        failures.append(
            ContourGateError(
                criterion="radius profile",
                measured=(
                    f"the lumen lies {float(margin[high]):.4g} nm outside the probe radius "
                    f"{float(probe[high]):.4f} nm"
                ),
                threshold=f"r_c - R_p <= {BAND_HIGH_NM} nm",
                where=_at(float(lumen[high]), float(planes[high])),
                location_nm=(float(lumen[high]), float(planes[high])),
                numbers={
                    "outside_nm": float(margin[high]),
                    "probe_nm": float(probe[high]),
                    "bound_nm": BAND_HIGH_NM,
                    "r_nm": float(lumen[high]),
                    "z_nm": float(planes[high]),
                },
                case_paths=("geometry.contour.isolevel",),
            )
        )
    return ContourMeasurement(record=record, failures=tuple(failures))


def gate(
    loop: np.ndarray,
    *,
    spacing_nm: float,
    planes_nm: np.ndarray,
    probe_nm: np.ndarray,
) -> dict[str, Canonicalisable]:
    """Measure the loop against every criterion and raise at the first that fails.

    Raises
    ------
    ContourGateError
        At the first criterion that fails.
    """
    measured = measure(loop, spacing_nm=spacing_nm, planes_nm=planes_nm, probe_nm=probe_nm)
    if measured.failures:
        raise measured.failures[0]
    return measured.record


def condition_map(reduced: ReducedMap, contour: Contour, density: Density) -> ConditionedContour:
    """Condition a stage-3 map's mean as stage 4 does, with the case's own parameters."""
    return condition(
        reduced.mean,
        reduced.r_nm,
        reduced.z_nm,
        spacing_nm=density.grid_spacing_nm,
        isolevel=contour.isolevel,
        smoothing=contour.smoothing,
        simplify_tol_nm=contour.simplify_tol_nm,
        spline=contour.spline,
    )


def gate_inputs(
    loop: np.ndarray,
    z_nm: np.ndarray,
    ensemble: AlignedEnsemble,
    density: Density,
    *,
    radius_edits: Sequence[RadiusEdit] = (),
    progress: Progress | None = None,
    cancel: CancelToken | None = None,
) -> tuple[np.ndarray, np.ndarray, ResolvedRadii]:
    """Return the mid-planes and the probe radius on each, that :func:`gate` checks against.

    ``radius_edits`` scale the atoms' radii as stage 2 scales them, so the probe measures the
    atoms the density was deposited from.
    """
    radii = resolve_radii(
        KERNEL_RADII[density.kernel],
        resname=ensemble.resname,
        atom=ensemble.name,
        chain=ensemble.chain,
        resid=ensemble.resid,
        icode=ensemble.icode,
    )
    radii_nm = radii.radii_nm * residue_radius_scales(
        ensemble.resname, ensemble.resid, ensemble.icode, radius_edits
    )
    planes = mid_planes([loop], z_nm)
    probe = probe_radius_profile(
        ensemble.positions_nm, radii_nm, planes, progress=progress, cancel=cancel
    )
    return planes, probe, radii


def lumen_change(
    raw_loops: Sequence[np.ndarray], loop: np.ndarray, planes_nm: np.ndarray
) -> dict[str, Canonicalisable]:
    """Return how far conditioning moved the lumen radius from the raw contour's."""
    import numpy as np

    raw = innermost_crossings(raw_loops, planes_nm)
    final = innermost_crossings([loop], planes_nm)
    both = np.isfinite(raw) & np.isfinite(final)
    if not np.any(both):
        return {"max_nm": None, "rms_nm": None, "at_constriction_nm": None}
    change = final[both] - raw[both]
    worst = int(np.argmax(np.abs(change)))
    constriction = int(np.argmin(final[both]))
    return {
        "max_nm": float(abs(change[worst])),
        "max_z_nm": float(np.asarray(planes_nm)[both][worst]),
        "rms_nm": float(math.sqrt(float(np.mean(change * change)))),
        "at_constriction_nm": float(change[constriction]),
    }
