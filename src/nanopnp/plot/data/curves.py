"""The correction curves, the Newton history and the rows of recorded quantities."""

from __future__ import annotations

import dataclasses
import json
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any, cast

from nanopnp.core.hashing import decode_floats
from nanopnp.core.quantities import (
    LISTED_WHOLE,
    UNITS,
    Unit,
    in_order,
    recorded_name,
    shown,
    unit_of,
)
from nanopnp.io.artefact import Artefact
from nanopnp.materials.electrolyte import MOLAR_PER_SI, CorrectionSwitches
from nanopnp.plot.data.domain import _NM, _payload
from nanopnp.solve.state import NEWTON_HISTORY_KEY

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.io.resolved import ResolvedCase
    from nanopnp.materials.electrolyte import Electrolyte
    from nanopnp.materials.models import CorrectionModel


# --- stage 8 ---------------------------------------------------------------------------------


@dataclass(frozen=True)
class CorrectionCurves:
    """One correction against the declared driver and against the wall distance.

    Parameters
    ----------
    driver
        ``"average"`` or ``"ionic_strength"``: which quantity ``driver_M`` is.
    driver_M
        Driver values in mol/L; the factor is evaluated far from the wall.
    validity_M
        The fit's range in mol/L, which the figure shades.
    distance_m
        Distances to the nearest pore boundary, from 0.
    at_driver_M
        The driver value the distance curve is drawn at.
    wall_factor
        The wall part alone, f^w(d), at ``distance_m``: 1 where the wall part is off.
    """

    name: str
    model: str
    driver: str
    driver_M: np.ndarray
    factor_vs_driver: np.ndarray
    validity_M: tuple[float, float]
    distance_m: np.ndarray
    factor_vs_distance: np.ndarray
    at_driver_M: float
    wall_factor: np.ndarray

    @property
    def driver_label(self) -> str:
        """The x-axis name: ⟨c⟩ or I, from the declared driver."""
        return (
            "ionic strength I" if self.driver == "ionic_strength" else "average concentration ⟨c⟩"
        )


FAR_FROM_WALL_NM = 50.0
CURVE_POINTS = 120
DISTANCE_RANGE_NM = 3.0


def correction_curves(
    corrections: Mapping[str, CorrectionModel],
    *,
    driver: str,
    concentration_M: float,
    validity_M: tuple[float, float],
    walls: Mapping[str, CorrectionModel] | None = None,
) -> list[CorrectionCurves]:
    """Return every non-trivial correction's curves, evaluated by the model itself.

    Parameters
    ----------
    walls
        Each correction built with its concentration part off, whose factor is the wall part
        alone; without them each wall factor is 1.
    """
    import numpy as np

    curves = []
    for name, model in corrections.items():
        if model.name == "none":
            continue
        low, high = getattr(model, "validity_M", validity_M)
        # Past the fitted range the model clamps its driver, and the curve shows it going flat.
        # Even steps in the square root of the driver, as the corrections go with it.
        x = 1.25 * high * np.linspace(0.0, 1.0, CURVE_POINTS) ** 2
        d_nm = np.linspace(0.0, DISTANCE_RANGE_NM, CURVE_POINTS)
        curves.append(
            CorrectionCurves(
                name=name,
                model=model.name,
                driver=driver,
                driver_M=x,
                factor_vs_driver=np.asarray(model.evaluate(x, np.full_like(x, FAR_FROM_WALL_NM))),
                validity_M=(low, high),
                distance_m=d_nm * _NM,
                factor_vs_distance=np.asarray(
                    model.evaluate(np.full_like(d_nm, concentration_M), d_nm)
                ),
                at_driver_M=concentration_M,
                wall_factor=np.broadcast_to(
                    np.asarray(
                        1.0 if walls is None else walls[name].evaluate(concentration_M, d_nm),
                        dtype=np.float64,
                    ),
                    d_nm.shape,
                ).copy(),
            )
        )
    return curves


def case_correction_curves(resolved: ResolvedCase) -> list[CorrectionCurves]:
    """Return a resolved case's correction curves, drawn at the driver its bulk forms."""
    return case_curves(resolved.electrolyte, resolved.concentration_M)


def case_curves(electrolyte: Electrolyte, concentration_M: float) -> list[CorrectionCurves]:
    """Return an electrolyte's correction curves, drawn at the driver a bulk salt forms."""
    # Every species sits at the concentration in the bulk; the driver is formed from them as
    # the solve forms it: <c> = (1/n) sum c_i, or I, clamped to the fitted range.
    bulk_SI = concentration_M / MOLAR_PER_SI
    driver_M = float(electrolyte.average_concentration([bulk_SI] * len(electrolyte.species)))
    return correction_curves(
        electrolyte.corrections,
        driver=electrolyte.driver,
        concentration_M=driver_M,
        validity_M=electrolyte.validity_M,
        walls=_wall_parts(electrolyte),
    )


def _wall_parts(electrolyte: Electrolyte) -> dict[str, CorrectionModel]:
    # PHY-10 writes X = X0 f^c f^w, so the wall part reads no concentration: each correction
    # built with its concentration part off is its wall factor alone.
    switches = electrolyte.switches
    walls: dict[str, CorrectionModel] = {
        kind: dataclasses.replace(getattr(switches, kind), concentration=False).build(kind)
        for kind in ("viscosity", "density", "permittivity")
    }
    for ion in electrolyte.species:
        for kind in ("diffusivity", "mobility"):
            choice = dataclasses.replace(getattr(switches, kind), concentration=False)
            walls[f"{kind}:{ion.name}"] = choice.build(kind, ion.name)
    return walls


def muted_curves(
    electrolyte: Electrolyte, properties: Iterable[str], concentration_M: float
) -> list[CorrectionCurves]:
    """Return the parameter set's own curves of the named properties, as if each were applied.

    The workbench draws them faded where a correction is not applied, so a chart is never blank.
    """
    named = set(properties)
    applied = electrolyte.with_switches(CorrectionSwitches.for_model(electrolyte.parameter_file))
    return [
        curve
        for curve in case_curves(applied, concentration_M)
        if curve.name.partition(":")[0] in named
    ]


# --- stage 10 --------------------------------------------------------------------------------


@dataclass(frozen=True)
class NewtonRung:
    """One continuation rung's Newton steps.

    Parameters
    ----------
    forced
        Whether each step was forced; None where a step does not say.
    reporting
        Whether the rung's model takes a Newton callback; None where the history predates it.
    tolerance
        The rung's relative tolerance; None where the history predates it.
    """

    name: str
    iteration: np.ndarray
    residual: np.ndarray
    update: np.ndarray
    damping: np.ndarray
    stage: int = 0
    trials: np.ndarray | None = None
    forced: np.ndarray | None = None
    reporting: bool | None = None
    tolerance: float | None = None


def newton_history(artefact: Artefact) -> list[NewtonRung] | None:
    """Return the recorded rungs; None for a solve cached before the history was written."""
    path = _payload(artefact, NEWTON_HISTORY_KEY)
    if path is None:
        return None
    return read_newton_history(path)


def read_newton_history(path: Path) -> list[NewtonRung]:
    """Return the rungs of a solve's ``newton_history.json``."""
    import numpy as np

    record = cast("dict[str, Any]", decode_floats(json.loads(path.read_text(encoding="utf-8"))))
    rungs = []
    for rung in record["rungs"]:
        steps = rung["steps"]
        reporting = rung.get("reporting")
        tolerance = rung.get("tolerance")
        rungs.append(
            NewtonRung(
                name=rung["name"],
                iteration=np.array([s["iteration"] for s in steps], dtype=np.int64),
                residual=np.array([s["residual"] for s in steps], dtype=np.float64),
                update=np.array([s["update"] for s in steps], dtype=np.float64),
                damping=np.array([s["damping"] for s in steps], dtype=np.float64),
                stage=int(rung.get("stage", 0)),
                trials=np.array([s.get("trials", 1) for s in steps], dtype=np.int64),
                # A step that does not say whether it was forced cannot be credited to the
                # update test (NUM-16), so the rung keeps no forced record at all.
                forced=(
                    np.array([bool(s["forced"]) for s in steps], dtype=bool)
                    if all("forced" in s for s in steps)
                    else None
                ),
                reporting=None if reporting is None else bool(reporting),
                tolerance=None if tolerance is None else float(tolerance),
            )
        )
    return rungs


QOI_UNITS: dict[str, str | None] = {suffix: unit.kind for suffix, unit in UNITS.items()}
"""Every key suffix and the :data:`DISPLAY` quantity that shows it; ``None`` shows it as written."""


def _qoi_number(value: float, per: float, zeros: bool) -> str:
    # A count and a zero have no trailing zeros to keep.
    kept = zeros and not isinstance(value, int) and value != 0
    return f"{value * per:{'#' if kept else ''}.4g}".removesuffix(".")


def _qoi_value(value: object, per: float, zeros: bool) -> str | None:
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, int | float):
        return _qoi_number(value, per, zeros)
    if isinstance(value, list) and value and all(isinstance(item, int | float) for item in value):
        if len(value) > LISTED_WHOLE:
            return f"{len(value)} values"
        return " to ".join(_qoi_number(item, per, zeros) for item in value)
    return None


def _qoi_words(key: str, summary: Mapping[str, Any]) -> str | None:
    # What a row says in place of a number: of a profile, and of a value that is null for a reason.
    value = summary[key]
    if key == "pore_potential_profile":
        return f"{len(value['z_nm'])} points"
    if value is not None:
        return None
    if key in ("pore_potential_peak_V", "pore_potential_peak_z_nm"):
        return "no peak"
    if key == "water_conductance_m3_Vs":
        bias_V = summary.get("bias_V")
        # Without the bias the record cannot tell the two reasons apart.
        if bias_V is not None:
            return "none at zero bias" if bias_V == 0 else "none between unequal reservoirs"
    return None


def qoi_rows(
    summary: Mapping[str, Any], *, zeros: bool = False, keys: Iterable[str] | None = None
) -> list[dict[str, str]]:
    """Return the quantities of interest as rows of ``quantity``, ``value`` and ``unit``.

    A key's suffix (:data:`QOI_UNITS`) sets the display unit; a mapping gives one row per
    entry, each entry taking its own suffix or, without one, its mapping's. ``zeros`` keeps the
    trailing zeros of each number's four figures, as the workbench shows a recorded value (WB-21).
    ``keys`` gives the rows of those keys alone, in that order; ``summary`` is still the whole
    record, from which a row reads why its value is null.
    """
    rows: list[dict[str, str]] = []

    def visit(key: str, unit: Unit | None, value: object) -> None:
        if isinstance(value, Mapping):
            for entry, inner in value.items():
                visit(f"{key}.{entry}", unit_of(str(entry)) or unit, inner)
            return
        symbol, per = shown(unit) if unit is not None else ("", 1.0)
        text = _qoi_value(value, per, zeros)
        if text is not None:
            rows.append({"quantity": recorded_name(key), "value": text, "unit": symbol})

    for key in in_order(summary) if keys is None else keys:
        if key not in summary:
            continue
        words = _qoi_words(key, summary)
        if words is None:
            visit(key, unit_of(key), summary[key])
        else:
            rows.append({"quantity": recorded_name(key), "value": words, "unit": ""})
    return rows
