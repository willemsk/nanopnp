"""The plots of a model's corrections, with their ticks, units and lines."""

from __future__ import annotations

import math
import re
from collections.abc import Iterable
from typing import TYPE_CHECKING

from nanopnp.core.quantities import ion_label
from nanopnp.gui.web.chart import Axis, Band, Chart, Panel, Rule, Series
from nanopnp.gui.web.plane.drawing import SERIES
from nanopnp.plot.data import axis_label, case_curves, muted_curves

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.gui.web.look import Look
    from nanopnp.io.resolved import ResolvedCase
    from nanopnp.materials.electrolyte import Electrolyte
    from nanopnp.plot.data import CorrectionCurves


CURVE_PROPERTIES = ("viscosity", "density", "permittivity", "diffusivity", "mobility")
"""The corrected properties in the order their curves take the series' colours."""
ION_DASHES: tuple[tuple[int, ...], ...] = ((), (7, 4), (2, 3))
"""Each ion's dash, in the order the parameter set lists the ions: the first drawn solid."""
SQRT_TICKS_M = (0.0, 0.1, 0.5, 1.0, 2.0, 5.0, 10.0)
"""The ticks of a square-root concentration axis, in M, far enough apart near its origin."""
STAND_IN_M = 1.0
"""The salt the curves of a model with none are evaluated at; the drawing shows no value of it."""
PLOT_TICKS = 5
"""How many ticks each axis of a plot carries, its two ends among them."""

NICE_STEPS = (1.0, 2.0, 2.5, 5.0, 10.0, 20.0)
"""The multiples of a power of ten a plot's tick step is chosen from."""
REFUSED_SHOWN = "The shown study is blocked. The reason is in the properties panel."
"""What a Physics view says where the shown case does not resolve."""


def _nice(low: float, high: float) -> tuple[float, float]:
    if high - low <= 1e-12 * max(abs(low), abs(high), 1.0):
        low, high = low - 0.5, high + 0.5
    power = 10.0 ** math.floor(math.log10((high - low) / (PLOT_TICKS - 1)))
    for multiple in NICE_STEPS:
        step = multiple * power
        start = math.floor(low / step + 1e-9) * step
        end = start + (PLOT_TICKS - 1) * step
        if end >= high - 1e-9 * step:
            return round(start, 12), round(end, 12)
    return low, high


_SUPERSCRIPT = str.maketrans(
    "0123456789+-", "\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079\u207a\u207b"
)


def unit_text(units: str) -> str:
    """Return a unit as the panes write it, each power raised: ``C/m^3`` reads ``C m⁻³``."""
    raised = re.sub(r"\^([+-]?\d+)", lambda found: found.group(1).translate(_SUPERSCRIPT), units)
    over, slash, under = raised.partition("/")
    if not slash or "/" in under:
        return raised
    # One unit over another: the divisor's power negative, as C m⁻² in the panes.
    power = re.search(r"[\u2070\u00b9\u00b2\u00b3\u2074-\u2079]+$", under)
    base = under[: power.start()] if power else under
    return f"{over} {base}\u207b{power.group(0) if power else chr(0xB9)}"


def ion_text(name: str) -> str:
    """Return an ion's name with its charge raised, as Na⁺ for ``Na+``."""
    return ion_label(name)


def _curve_style(name: str, ions: list[str]) -> tuple[str, list[int]]:
    # The colour follows the property, the dash the ion.
    prop, _, ion = name.partition(":")
    colour = (
        SERIES[CURVE_PROPERTIES.index(prop) % len(SERIES)]
        if prop in CURVE_PROPERTIES
        else SERIES[-1]
    )
    rank = ions.index(ion) if ion in ions else 0
    return colour, list(ION_DASHES[rank % len(ION_DASHES)])


def _factor_range(curves: Iterable[np.ndarray]) -> tuple[float, float]:
    import numpy as np

    values = np.concatenate([curve[np.isfinite(curve)] for curve in curves])
    # A factor is read against 1, the uncorrected value, so the axis always holds it.
    return _nice(min(float(values.min()), 1.0), max(float(values.max()), 1.0))


def electrolyte_chart(
    electrolyte: Electrolyte,
    concentration_M: float | None,
    *,
    look: Look,
    unread: frozenset[str] = frozenset(),
) -> Chart:
    """Return Electrolyte's two graphs: each correction against the driver, then its wall factor.

    The driver stands on a square-root axis, in the unit ``look`` shows a concentration in, ruled at
    the operating value where a concentration is given. The lower graph draws each wall factor
    f^w(d) alone, which reads no concentration: curves equal at every sample are drawn once, their
    names joined, and one that is 1 at every sample is left out. A correction not applied, its model
    ``none`` or a property in ``unread``, is drawn from the parameter set faded and named not
    applied, so the chart is never blank.
    """
    import numpy as np

    operating = concentration_M is not None
    at = STAND_IN_M if concentration_M is None else concentration_M
    switches = electrolyte.switches
    muted = {
        prop
        for prop in CURVE_PROPERTIES
        if prop in unread or getattr(switches, prop).model == "none"
    }
    applied = [
        curve for curve in case_curves(electrolyte, at) if curve.name.partition(":")[0] not in muted
    ]
    faded = muted_curves(electrolyte, muted, at) if muted else []
    curves = [*applied, *faded]
    # A curve holds arrays, so it is told faded by identity.
    faded_ids = {id(curve) for curve in faded}
    named = (
        curves[0].driver_label
        if curves
        else "ionic strength I"
        if electrolyte.driver == "ionic_strength"
        else "average concentration"
    )
    # The chart draws in the interface's face, which has no angle brackets: the axis names the
    # average in words, and the rule writes it c.
    symbol = "I" if electrolyte.driver == "ionic_strength" else "c"
    bracketed = " \u27e8c\u27e9"
    unit, scale = look.unit("M")
    driver_axis = f"{named.replace(bracketed, '')} ({unit})"
    factor = "correction factor"
    if not curves:
        flat = ("The parameter set gives no correction, so each factor is 1.",)
        empty = Panel(Axis(driver_axis, "sqrt", (0.0, 1.0)), Axis(factor, range=(0.0, 2.0)))
        return Chart((empty,), notes=flat, label=f"{factor} against {named}: nothing drawn")
    operated = look.converted(curves[0].at_driver_M, "M")
    low, high = electrolyte.validity_M
    fitted = (look.converted(low, "M"), look.converted(high, "M"))
    said = f"Fitted range, {look.bounds(low, high, 'M')}"
    bands = (Band("validity", fitted, title=said, panel=0),)
    rules = (Rule("driver", operated, f"Operating {symbol}, {operated:g} {unit}"),) * operating
    ions = [species.name for species in electrolyte.species]

    def title(curve: CorrectionCurves) -> str:
        prop, _, ion = curve.name.partition(":")
        said = f"{prop.capitalize()}, {ion_text(ion)}" if ion else prop.capitalize()
        return f"{said}, not applied" if id(curve) in faded_ids else said

    def line(
        key: str, label: str, curve: CorrectionCurves, x: np.ndarray, y: np.ndarray, panel: int
    ) -> Series:
        colour, dash = _curve_style(curve.name, ions)
        kept = np.isfinite(x) & np.isfinite(y)
        return Series(
            key,
            label,
            tuple(float(value) for value in x[kept]),
            tuple(float(value) for value in y[kept]),
            colour,
            tuple(float(gap) for gap in dash),
            panel=panel,
            muted=id(curve) in faded_ids,
        )

    series = [
        line(f"curve-0-{c.name}", title(c), c, c.driver_M * scale, c.factor_vs_driver, 0)
        for c in curves
    ]
    # Each wall factor once: the ions' share one wall function, and a factor of 1 says nothing.
    walls: list[list[CorrectionCurves]] = []
    for curve in curves:
        if np.all(curve.wall_factor == 1.0):
            continue
        same = next(
            (
                group
                for group in walls
                if (id(group[0]) in faded_ids) == (id(curve) in faded_ids)
                and np.array_equal(group[0].wall_factor, curve.wall_factor)
            ),
            None,
        )
        if same is None:
            walls.append([curve])
        else:
            same.append(curve)
    for group in walls:
        first = group[0]
        label = "; ".join(title(each) for each in group)
        series.append(
            line(
                f"curve-1-{first.name}", label, first, first.distance_m * 1e9, first.wall_factor, 1
            )
        )
    x_high = max(float(np.nanmax(curves[0].driver_M)) * scale, operated)
    distance = axis_label("wall distance d", "length")
    d_high = float(np.nanmax(curves[0].distance_m)) * 1e9
    wall = "wall factor"
    panels = (
        Panel(
            Axis(
                driver_axis,
                "sqrt",
                (0.0, x_high),
                tuple(tick * scale for tick in SQRT_TICKS_M if tick * scale <= x_high),
            ),
            Axis(factor, range=_factor_range(c.factor_vs_driver for c in curves)),
        ),
        Panel(
            Axis(
                distance,
                range=(0.0, d_high),
                ticks=tuple(0.5 * k for k in range(int(2 * d_high) + 1)),
            ),
            Axis(
                wall,
                range=_factor_range(group[0].wall_factor for group in walls)
                if walls
                else (0.0, 2.0),
            ),
        ),
    )
    return Chart(
        panels,
        tuple(series),
        bands,
        rules,
        (),
        label=f"Each {factor} against {named}, and each {wall} against the distance to the pore "
        "wall",
    )


def physics_chart(
    resolved: ResolvedCase | None,
    note: str = REFUSED_SHOWN,
    *,
    look: Look,
    unread: frozenset[str] = frozenset(),
) -> Chart:
    """Return Electrolyte's graphs for the shown case resolved; without one, the note.

    ``unread`` names the properties whose correction the model does not read.
    """
    if resolved is not None:
        return electrolyte_chart(
            resolved.electrolyte, resolved.concentration_M, look=look, unread=unread
        )
    empty = Panel(
        Axis(f"concentration driver ({look.unit('M')[0]})", "sqrt", (0.0, 1.0)),
        Axis("correction factor", range=(0.0, 2.0)),
    )
    return Chart((empty,), notes=(note,), label="Electrolyte's graphs: nothing drawn")
