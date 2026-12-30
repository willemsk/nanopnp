"""Analysis's charts: along a cut, over sections, against a sweep, and at points."""

from __future__ import annotations

import math
import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal

from nanopnp.core.errors import NanopnpError
from nanopnp.core.quantities import UNITS, ion_label, unit_of
from nanopnp.core.quantities import quantity as catalogue_quantity
from nanopnp.gui.web.analysis.maps import field_title
from nanopnp.gui.web.analysis.model import RunChoice, _number
from nanopnp.gui.web.chart import Axis, Band, Chart, Panel, Rule, Series
from nanopnp.gui.web.fields import label_of
from nanopnp.gui.web.numbers import MINUS, science, typeset, with_unit
from nanopnp.gui.web.plane import SERIES
from nanopnp.io.results import Cut
from nanopnp.io.stamps import Stamped, stamp_of
from nanopnp.io.variables import unit_symbol
from nanopnp.plot.data import (
    axial_cutline,
    cut_samples,
    radial_cutline,
    section_heights_nm,
    section_words,
    segment_cutline,
    sweep_curves,
    sweep_lines,
)
from nanopnp.post.fields import Window, field_unit, quantity_name
from nanopnp.post.sections import section_values
from nanopnp.sweep.plan import PLAN_FILENAME, read_plan

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.gui.web.look import Look
    from nanopnp.post.fields import SolutionFields
    from nanopnp.post.sections import SectionCurrents

_BIAS = "boundary_conditions.bias_V"

_BRACKETED = re.compile(r"\(([^()]+)\)")
_ION_CURRENT = re.compile(r"currents \(([^()]+)\)")


def probe_quantities(fields: SolutionFields) -> tuple[str, ...]:
    """Return the fields a probe and a cut are read for: the potential, each ion's concentration."""
    return ("potential", *fields.species)


def cut_extremes(
    fields: SolutionFields,
    quantity: str,
    axis: Literal["r", "z", "points"],
    at_nm: float | None,
    ends_nm: tuple[tuple[float, float], tuple[float, float]] | None = None,
) -> tuple[tuple[float, float] | None, tuple[float, float] | None]:
    """Return the lowest and the highest value along a cut, each ``(place_nm, value)``, in SI.

    ``axis`` ``r`` is the line ``r = at_nm``, sampled along z over the fields' axial extent;
    ``z`` the line ``z = at_nm``, sampled along r from the axis to their outer edge; ``points``
    the segment between ``ends_nm``. The place is the sample's z, its r, or its distance from
    the first end. Both are None where the line misses the quantity's domain.
    """
    import numpy as np

    if axis == "points" and ends_nm is not None:
        along, _, _, values = segment_cutline(fields, quantity, ends_nm)
    elif axis == "r":
        along, values = axial_cutline(fields, quantity, r_nm=at_nm or 0.0)
    else:
        along, values = radial_cutline(fields, quantity, z_nm=at_nm or 0.0)
    if not np.isfinite(values).any():
        return None, None
    low = int(np.nanargmin(values))
    high = int(np.nanargmax(values))
    return (float(along[low]), float(values[low])), (float(along[high]), float(values[high]))


def cut_chart(
    runs: tuple[tuple[str, SolutionFields], ...],
    quantity: str,
    r_nm: float = 0.0,
    window_nm: Window | None = None,
    *,
    cut: Cut | None = None,
    names: Mapping[str, str] | None = None,
    look: Look | None = None,
) -> Chart:
    """Return a cut: the quantity along a cut of the results file, a series per run.

    A cut along ``r`` (the axial cut at ``r = r_nm`` where ``cut`` is None) runs along z, over
    the z every run's domain and ``window_nm`` cover; one along ``z`` along r from the axis to
    the widest run's edge; one between two points along its distance from the first end. A
    point outside a run's domain is a gap. The quantity is titled by ``names``, the first run's
    ``physics.names``. With ``look``, values are in the unit it shows the quantity in, as a map
    shows them; else in SI.
    """
    unit = field_unit(quantity)
    factor = 1.0
    held = catalogue_quantity(quantity).unit
    if look is not None and held is not None:
        unit, factor = look.display(held)
    if cut is None:
        cut = Cut(id="cut", axis="r", at_nm=r_nm)
    along, cuts = cut_samples(tuple(fields for _, fields in runs), quantity, cut, window_nm)
    series = []
    for index, ((label, _), values) in enumerate(zip(runs, cuts, strict=True)):
        series.append(
            Series(
                f"cut-{index}",
                label,
                tuple(float(x) for x in along),
                tuple(float(v) * factor if math.isfinite(v) else None for v in values),
                SERIES[index % len(SERIES)],
                () if index == 0 else (5.0, 3.0),
            )
        )
    name = field_title(quantity, names)
    if cut.ends_nm is not None:
        (r0, z0), (r1, z1) = cut.ends_nm
        panel = Panel(
            Axis("distance (nm)"),
            Axis(f"{name} ({unit})" if unit else name),
        )
        label = f"{name} from (r, z) = ({r0:.3g}, {z0:.3g}) to ({r1:.3g}, {z1:.3g}) nm"
        label = label.replace("-", MINUS)
        return Chart((panel,), tuple(series), label=label)
    other = "z" if cut.axis == "r" else "r"
    panel = Panel(Axis(f"{other} (nm)"), Axis(f"{name} ({unit})" if unit else name))
    return Chart(
        (panel,),
        tuple(series),
        label=f"{name} along {other} at {cut.axis} = {cut.at_nm or 0.0:.3g} nm".replace("-", MINUS),
    )


def section_chart(
    runs: tuple[tuple[str, SolutionFields], ...],
    quantity: str,
    measure: Literal["average", "integral"],
    *,
    look: Look,
    names: Mapping[str, str] | None = None,
) -> Chart:
    """Return a quantity's average or integral over the sections ``z = z₀``, a series per run.

    Each run is read at :data:`~nanopnp.plot.data.SECTION_SAMPLES` heights over its field's
    axial extent (:func:`~nanopnp.post.sections.section_values`); a section the field does not
    cover is a gap. An average is in the quantity's display unit, as a map shows it; an integral
    in SI, its unit times m².
    """
    unit = field_unit(quantity)
    factor = 1.0
    held = catalogue_quantity(quantity).unit
    if measure == "average" and held is not None:
        unit, factor = look.display(held)
    elif measure == "integral":
        unit = f"{unit} m²" if unit else "m²"
    series = []
    for index, (label, fields) in enumerate(runs):
        found = section_values(fields, quantity, section_heights_nm(fields, quantity))
        values = found.average if measure == "average" else found.integral
        series.append(
            Series(
                f"section-{index}",
                label,
                tuple(float(z) for z in found.z_nm),
                tuple(float(v) * factor if math.isfinite(v) else None for v in values),
                SERIES[index % len(SERIES)],
                () if index == 0 else (5.0, 3.0),
            )
        )
    name = field_title(quantity, names) + section_words(quantity, measure)
    panel = Panel(Axis("z (nm)"), Axis(f"{name} ({unit})" if unit else name))
    return Chart((panel,), tuple(series), label=f"{name[:1].upper()}{name[1:]} against z")


def section_current_chart(
    runs: tuple[tuple[str, SectionCurrents, float | None], ...],
    *,
    look: Look,
    notes: tuple[str, ...] = (),
) -> Chart:
    """Return the current through sections between the membrane's faces, a marker per section.

    Each of ``runs`` is its label, its section currents and their largest departure from its
    recorded currents, over its largest species current. The current is in its display unit,
    the total through each section; the note says where the sections lie, why none lies beyond
    a face, and each run's departure. ``notes`` are said after.
    """
    unit, factor = look.display(unit_of("current_A"))
    series = []
    spans: list[str] = []
    said: list[str] = []
    for index, (label, currents, departure) in enumerate(runs):
        series.append(
            Series(
                f"current-{index}",
                label,
                tuple(float(z) for z in currents.z_nm),
                tuple(float(total) * factor for total in currents.total_A),
                SERIES[index % len(SERIES)],
                marks=True,
                joined=False,
            )
        )
        low, high = currents.span_nm
        span = f"z = {low:.4g} to {high:.4g} nm".replace("-", MINUS)
        if span not in spans:
            spans.append(span)
        if currents.equilibrium:
            said.append(
                f"{label}: every current is noise. Between equal reservoirs, nothing drives an ion "
                "at zero bias or without migration."
            )
        elif departure is not None:
            said.append(
                f"{label}: each section's current is the run's within {science(departure, 2)} "
                "of its largest species current."
            )
    if spans:
        said.insert(
            0,
            f"The current is read through sections between the membrane's faces, "
            f"{' and '.join(spans)}. A section at or beyond a face does not part the two "
            "electrodes, so it has no current here.",
        )
    panel = Panel(Axis("z (nm)"), Axis(f"current ({unit})"))
    return Chart(
        (panel,),
        tuple(series),
        notes=(*said, *notes),
        label="Current through the sections against z",
    )


@dataclass(frozen=True)
class GlobalSweep:
    """A sweep a ``global`` plot draws: its label, its points' dataset rows, and their keys.

    Parameters
    ----------
    keys
        A key per row, in the rows' order, that a point clicked sends; None for none.
    units
        The symbol of each swept variable's unit, by its path, as :func:`swept_units` gives them.
    """

    label: str
    rows: tuple[Mapping[str, Any], ...]
    keys: tuple[str | None, ...] = ()
    units: Mapping[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class GlobalRun:
    """A study's own run a ``global`` plot marks: its label, recorded quantities and key."""

    label: str
    quantities: Mapping[str, Any]
    key: str | None = None


@dataclass(frozen=True)
class GlobalDataset:
    """A measured file a ``global`` plot draws as markers: its label and its points in SI.

    Parameters
    ----------
    x_key, y_key
        The record keys its ``x`` and ``y`` stand for.
    error
        The error bar on each ``y``, in its unit; None where the file gives none.
    """

    label: str
    x_key: str
    y_key: str
    x: tuple[float, ...]
    y: tuple[float, ...]
    error: tuple[float, ...] | None = None


def recorded_name(key: str) -> str:
    """Return a recorded quantity as a reader names it: the catalogue's label, else its key's words.

    A key the catalogue does not name is read without its unit's suffix, ``current`` for
    ``current_A`` and ``transport number`` for ``transport_number``.
    """
    label = quantity_name(key)
    if label != key:
        return label
    unit = unit_of(key)
    stem = key if unit is None else key.removesuffix(unit.suffix)
    return stem.replace("_", " ") or key


def row_name(name: str) -> str:
    """Return a row's name of the library's quantities as every table reads it.

    An ion's current is *Cl⁻ current*, as its curve and its difference are named; any other
    ion's charge is raised in its brackets.
    """
    current = _ION_CURRENT.fullmatch(name)
    if current is not None:
        return f"{ion_label(current[1])} current"
    return _BRACKETED.sub(lambda found: f"({ion_label(found[1])})", name)


VARIABLES = "variables."
"""What the path of a study's variable begins with."""

# Read again only where the plan's file changed.
_SWEPT: Stamped[dict[str, str]] = Stamped(lambda sweep: stamp_of(sweep / PLAN_FILENAME))


def swept_units(sweep: Path) -> Mapping[str, str]:
    """Return the symbol of the unit each variable of a sweep's case declares, by its path.

    A sweep's rows hold its variables' numbers alone; its plan holds the case's definitions. A
    plan that does not read gives none.
    """

    def read(folder: Path) -> dict[str, str]:
        try:
            held = read_plan(folder / PLAN_FILENAME).variables.get("definitions")
        except (AttributeError, KeyError, NanopnpError, OSError, TypeError, ValueError):
            return {}
        return {
            f"{VARIABLES}{name}": unit_symbol(str(each.get("unit", "dimensionless")))
            for name, each in (held if isinstance(held, dict) else {}).items()
            if isinstance(each, dict)
        }

    return _SWEPT(sweep, read)


_BY_SYMBOL = {unit.symbol: unit for unit in UNITS.values()}


def swept_in(look: Look, path: str, units: Mapping[str, str]) -> tuple[str, float]:
    """Return the unit a swept value of ``path`` is shown in, "" for none, and the factor into it.

    A variable's is the one of ``units``, whatever its name ends in, and none where they name
    none; another path's is the one its name ends in.
    """
    if not path.startswith(VARIABLES):
        return look.display(unit_of(path))
    symbol = units.get(path, "")
    unit = _BY_SYMBOL.get(symbol)
    return look.unit(symbol) if unit is None else look.display(unit)


def group_words(
    look: Look, group: str, rows: Iterable[Mapping[str, Any]], units: Mapping[str, str]
) -> str:
    """Return the values of a sweep's other axes in words, ``concentration 0.1 M``.

    ``group`` is a line's of the library, ``concentration_M=0.1``, its keys the last parts of the
    paths that the sweep's ``rows`` assign: each is named by its path's label, as an axis is, and
    a variable's unit is the one of ``units``.
    """
    paths = {path for row in rows for path in row["assignments"]}
    said = []
    for part in group.split(", "):
        key, _, value = part.partition("=")
        ending = [path for path in paths if path.rpartition(".")[2] == key]
        # Two paths of one last part cannot be told apart here.
        path = ending[0] if len(ending) == 1 else key
        unit, factor = swept_in(look, path, units)
        try:
            text = typeset(f"{float(value) * factor:.4g}")
        except ValueError:
            text, unit = value, ""
        said.append(f"{_axis_name(path)} {with_unit(text, unit)}")
    return ", ".join(said)


# A case path's label within a sentence; a variable, and a recorded key, by its own name's words.
def _axis_name(path: str) -> str:
    if "." not in path or path.startswith(VARIABLES):
        return recorded_name(path.rpartition(".")[2])
    label = label_of(path)
    return f"{label[:1].lower()}{label[1:]}"


def _axis_words(look: Look, axis: str, units: Mapping[str, str]) -> tuple[str, float]:
    # An axis's title, a case path's label, and the factor of its values as swept: ``bias (mV)``.
    unit, factor = swept_in(look, axis, units)
    name = _axis_name(axis)
    return f"{name} ({unit})" if unit else name, factor


def global_chart(
    sweeps: tuple[GlobalSweep, ...],
    runs: tuple[GlobalRun, ...],
    quantity: str,
    *,
    look: Look,
    label: str | None = None,
    datasets: tuple[GlobalDataset, ...] = (),
    notes: tuple[str, ...] = (),
) -> tuple[Chart, dict[str, list[str | None]]]:
    """Return recorded quantities against the swept value, and each series' keys to pick.

    Each sweep draws a line per value of its other axes, its points that ended ``ok`` joined in
    the axis's order; over the bias, a point stands at the bias its current is reported against
    (:func:`~nanopnp.plot.data.cis_referenced_bias_V`), so that a point and a run of one physical
    bias share their place. Each run is a marker of its own at its recorded ``bias_V``, joined to
    none. The first sweep drawn sets the axis: a sweep over another axis, and a run where that
    axis is not the bias, is left out and said in a note. Each of ``datasets`` whose ``y`` is
    ``quantity`` is drawn as markers, not joined, with its error bars, where its ``x`` is the
    bias the axis holds; one over another axis is left out and said. ``notes`` are said after
    the chart's own. Values are in each quantity's display unit, as the quantities' table shows
    them.
    """
    series: list[Series] = []
    unit, factor = look.display(unit_of(quantity))
    picks: dict[str, list[str | None]] = {}
    axis, units = _BIAS, dict[str, str]()
    colour = 0
    left: list[str] = []
    for number, sweep in enumerate(sweeps):
        curves = sweep_curves(list(sweep.rows))
        if curves is None or quantity not in curves.quantities:
            continue
        if not series:
            axis, units = curves.axis, dict(sweep.units)
        across, along = _axis_words(look, curves.axis, sweep.units)
        # Two studies may declare one variable's name in two units.
        if curves.axis != axis or across != _axis_words(look, axis, units)[0]:
            left.append(sweep.label)
            continue
        y = curves.quantities[quantity]
        keyed = dict(zip((int(row["index"]) for row in sweep.rows), sweep.keys, strict=False))
        for line in sweep_lines(curves, ok_only=True):
            pairs = [
                (int(k), float(at))
                for k, at in zip(line.points, line.x, strict=True)
                if math.isfinite(float(y[k]))
            ]
            if not pairs:
                continue
            kept = [k for k, _ in pairs]
            ident = f"sweep-{number}-{len(series)}"
            series.append(
                Series(
                    ident,
                    f"{sweep.label}, {group_words(look, line.group, sweep.rows, sweep.units)}"
                    if line.group
                    else sweep.label,
                    tuple(at * along for _, at in pairs),
                    tuple(float(y[k]) * factor for k in kept),
                    SERIES[colour % len(SERIES)],
                    marks=True,
                )
            )
            picks[ident] = [keyed.get(curves.index[k]) for k in kept]
            colour += 1
    for number, run in enumerate(runs):
        bias, value = _number(run.quantities.get("bias_V")), _number(run.quantities.get(quantity))
        if bias is None or value is None:
            continue
        if axis != _BIAS:
            left.append(run.label)
            continue
        ident = f"run-{number}"
        series.append(
            Series(
                ident,
                run.label,
                (bias * _axis_words(look, _BIAS, {})[1],),
                (value * factor,),
                SERIES[colour % len(SERIES)],
                marks=True,
            )
        )
        picks[ident] = [run.key]
        colour += 1
    for number, measured in enumerate(datasets):
        if measured.y_key != quantity:
            continue
        if measured.x_key != "bias_V" or axis != _BIAS:
            left.append(measured.label)
            continue
        ident = f"dataset-{number}"
        series.append(
            Series(
                ident,
                measured.label,
                tuple(x * _axis_words(look, _BIAS, {})[1] for x in measured.x),
                tuple(y * factor for y in measured.y),
                SERIES[colour % len(SERIES)],
                marks=True,
                errors=None
                if measured.error is None
                else tuple(error * factor for error in measured.error),
                joined=False,
            )
        )
        colour += 1
    name = recorded_name(quantity)
    across = _axis_words(look, axis, units)[0]
    # A bias is the one its run recorded, and any other swept value the one that was typed.
    panel = Panel(Axis(across, exact=axis != _BIAS), Axis(f"{name} ({unit})" if unit else name))
    said: tuple[str, ...] = () if series else ("No point or run records this quantity yet.",)
    if left:
        said = (*said, f"Not drawn against {across}: {', '.join(left)}.")
    return (
        Chart(
            (panel,),
            tuple(series),
            notes=(*said, *notes),
            label=label or f"{name.capitalize()} against {across.partition(' (')[0]}",
        ),
        picks,
    )


def stacked(charts: tuple[Chart, ...], *, label: str | None = None) -> Chart:
    """Return charts one above the other as one chart, each its own panel; one chart as it is.

    A series, a band and a rule of the chart at ``k`` take the panel ``k``, and a series' id
    becomes ``<k>-<id>`` so that two charts' ids stay apart.
    """
    if len(charts) == 1:
        return charts[0]
    panels: list[Panel] = []
    series: list[Series] = []
    bands: list[Band] = []
    rules: list[Rule] = []
    notes: list[str] = []
    for index, chart in enumerate(charts):
        base = len(panels)
        panels.extend(chart.panels)
        series += [
            replace(each, id=f"{index}-{each.id}", panel=base + each.panel) for each in chart.series
        ]
        bands += [replace(each, panel=base + each.panel) for each in chart.bands]
        rules += [replace(each, panel=base + each.panel) for each in chart.rules]
        notes += [note for note in chart.notes if note not in notes]
    return Chart(
        tuple(panels),
        tuple(series),
        tuple(bands),
        tuple(rules),
        tuple(notes),
        label=label or "; ".join(chart.label for chart in charts),
    )


def point_chart(
    rows: tuple[Mapping[str, Any], ...],
    probes: tuple[tuple[str, tuple[float, ...]], ...],
    name: str,
    unit: str,
    *,
    look: Look,
    units: Mapping[str, str],
    label: str | None = None,
) -> Chart:
    """Return a quantity at probes against a sweep's swept value: a line per probe and group.

    ``rows`` are the sweep's points' dataset rows, and each probe's values are in their order,
    in the unit ``unit``; ``units`` are the sweep's :func:`swept_units`. Each probe draws a line
    per value of the sweep's other axes, its points in the axis's order; over the bias, a point
    stands at the bias the current is reported against, as :func:`global_chart` draws it. A point
    whose value is not finite is a gap.
    """
    curves = sweep_curves(list(rows))
    series: list[Series] = []
    axis = _BIAS if curves is None else curves.axis
    if curves is not None:
        across = _axis_words(look, curves.axis, units)[1]
        lines = sweep_lines(curves, ok_only=False)
        for probe, values in probes:
            by_index = dict(zip((int(row["index"]) for row in rows), values, strict=True))
            for line in lines:
                read = [by_index.get(curves.index[k], math.nan) for k in line.points]
                series.append(
                    Series(
                        f"probe-{len(series)}",
                        f"{probe}, {group_words(look, line.group, rows, units)}"
                        if line.group
                        else probe,
                        tuple(float(x) * across for x in line.x),
                        tuple(float(v) if math.isfinite(v) else None for v in read),
                        SERIES[len(series) % len(SERIES)],
                        marks=True,
                    )
                )
    words = _axis_words(look, axis, units)[0]
    panel = Panel(Axis(words, exact=axis != _BIAS), Axis(f"{name} ({unit})" if unit else name))
    notes = () if series else ("No probe is read over the sweep's points yet.",)
    return Chart(
        (panel,),
        tuple(series),
        notes=notes,
        label=label or f"{name} at the probes against {words.partition(' (')[0]}",
    )


def iv_chart(choices: tuple[RunChoice, ...], picked: Path | None = None) -> Chart:
    """Return the current against the bias of a study's runs and its sweeps' members.

    Each point is a run with both numbers recorded; the note gives the shown run's recorded
    conductance, a number of its record and none the chart makes.
    """
    points = sorted(
        (choice.bias_V, choice.current_A, choice.directory)
        for choice in choices
        if choice.bias_V is not None and choice.current_A is not None and choice.status == "ok"
    )
    x = tuple(bias * 1e3 for bias, _, _ in points)
    series = [
        Series(
            "iv",
            "Current",
            x,
            tuple(current * 1e9 for _, current, _ in points),
            SERIES[0],
            marks=True,
        )
    ]
    shown = [index for index, (_, _, run) in enumerate(points) if run == picked]
    if shown:
        k = shown[0]
        series.append(
            Series("picked", "Shown run", (x[k],), (points[k][1] * 1e9,), SERIES[3], marks=True)
        )
    notes: list[str] = []
    if len({bias for bias, _, _ in points}) < 2:
        notes.append("One bias is recorded. Sweep the bias to draw the current against it.")
    picked_choice = next((choice for choice in choices if choice.directory == picked), None)
    if picked_choice is not None and picked_choice.conductance_S is not None:
        notes.append(
            f"The shown run records a conductance, the current over the bias, of "
            f"{picked_choice.conductance_S * 1e9:.4g} nS."
        )
    panel = Panel(Axis("bias (mV)"), Axis("current (nA)"))
    return Chart((panel,), tuple(series), notes=tuple(notes), label="Current against bias")
