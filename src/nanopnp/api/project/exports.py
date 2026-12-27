"""A plot group saved as a figure for a paper, or as its numbers, with the runs it draws named."""

from __future__ import annotations

import csv
import json
import logging
import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal

from nanopnp.api.project.folder import ProjectError
from nanopnp.core.errors import (
    InvalidValueError,
    MissingFileError,
    NanopnpError,
    UnknownNameError,
)
from nanopnp.core.public import __version__
from nanopnp.core.quantities import quantity as catalogue_quantity
from nanopnp.core.quantities import shown as display_unit
from nanopnp.io.results import (
    ComparisonNode,
    DataNode,
    DatasetNode,
    GlobalGroup,
    LineGroup,
    MapGroup,
    PlotGroup,
    PointGroup,
    ResultsFile,
    RunNode,
    SectionGroup,
    SetNode,
    SweepNode,
)
from nanopnp.io.runs import held_record
from nanopnp.plot.data import (
    MapScale,
    SweepCurves,
    cut_samples,
    difference_grid,
    field_arrows,
    field_streamlines,
    fluid_outline_nm,
    in_window,
    map_scale,
    pore_window,
    section_heights_nm,
    section_words,
    sweep_curves,
    sweep_lines,
)
from nanopnp.plot.groups import (
    MapSide,
    PlotPanel,
    PlotSeries,
    map_figure,
    plot_figure,
    save_figure,
)
from nanopnp.post.datasets import read_dataset
from nanopnp.post.fields import (
    field_split,
    field_unit,
    field_values,
    quantity_name,
)
from nanopnp.post.sections import section_values
from nanopnp.sweep.collect import SweepCollectionError, read_members

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np
    from matplotlib.figure import Figure

    from nanopnp.api.project.results import DatasetResiduals, ProjectResults
    from nanopnp.post.fields import SolutionFields

__all__ = [
    "DATA_FORMATS",
    "Positive",
    "data",
    "drawn_runs",
    "export_data",
    "export_figure",
    "figure",
    "fingerprint",
    "group_of",
]

logger = logging.getLogger(__name__)

DATA_FORMATS = {"map": ("npz", "vtu"), "plot": ("csv", "npz")}
"""The suffixes a map's data and a plot's data are saved under."""

type Positive = Literal["blue", "red"]
"""The colour a positive value takes on a map centred on zero; a negative one takes the other."""

_SIGNED = {"blue": "RdBu", "red": "RdBu_r"}

_BORROWED = {
    "diverging": "RdBu_r",
    "diverging_r": "RdBu",
    "diverging_dark": "RdBu_r",
    "diverging_dark_r": "RdBu",
}
"""Matplotlib's colour map for each that the workbench alone names, its reds and blues kept."""

_BIAS = "boundary_conditions.bias_V"

_RULE = ("FR-28", "FR-44")

_NM = 1e-9


@dataclass
class _Table:
    # A plot's numbers in long form: a row per sample, each column a stored key in SI.
    columns: dict[str, list[object]] = field(default_factory=dict)

    def add(self, **row: object) -> None:
        for name in row:
            self.columns.setdefault(name, [None] * self._length())
        for name, values in self.columns.items():
            values.append(row.get(name))

    def _length(self) -> int:
        return len(next(iter(self.columns.values()), []))

    def arrays(self) -> dict[str, np.ndarray]:
        import numpy as np

        found: dict[str, np.ndarray] = {}
        for name, values in self.columns.items():
            if all(value is None or isinstance(value, int | float) for value in values):
                found[name] = np.asarray(
                    [math.nan if value is None else value for value in values], dtype=np.float64
                )
            else:
                found[name] = np.asarray(["" if value is None else str(value) for value in values])
        return found


@dataclass(frozen=True)
class _Plot:
    table: _Table
    panels: tuple[PlotPanel, ...]
    runs: tuple[Path, ...]
    axis: str | None = None


@dataclass(frozen=True)
class _Map:
    arrays: dict[str, np.ndarray]
    panels: tuple[tuple[MapSide, ...], ...]
    titles: tuple[str, ...]
    label: str
    # Worked out only where the map is drawn: a sweep's reads the fields of every point.
    scale: Callable[[], MapScale]
    window_nm: tuple[float, float, float, float]
    runs: tuple[Path, ...]
    fields: SolutionFields | None = None


def fingerprint(runs: Sequence[Path], root: Path) -> str:
    """Return the line a saved file names its runs by: version, folder, manifest, case and mesh.

    One part per run, joined by `` | ``; a run that holds no record this version reads gives its
    folder alone.
    """
    parts = []
    for run in runs:
        record = held_record(run)
        try:
            folder = run.relative_to(root).as_posix()
        except ValueError:
            folder = run.as_posix()
        if record is None:
            parts.append(f"nanopnp {__version__}; run {folder}")
            continue
        mesh = record.artefacts.get("mesh")
        parts.append(
            f"nanopnp {__version__}; run {folder}; manifest {record.manifest}; "
            f"case {record.case}; mesh {'none' if mesh is None else mesh.hash}"
        )
    return " | ".join(parts) if parts else f"nanopnp {__version__}"


def _shown(quantity: str) -> tuple[str, float]:
    try:
        unit = catalogue_quantity(quantity).unit
    except UnknownNameError:
        return "", 1.0
    if unit is None:
        return "", 1.0
    symbol, factor = display_unit(unit)
    return ("" if symbol == "1" else symbol), factor


def _axis_label(name: str, unit: str) -> str:
    return f"{name} ({unit})" if unit else name


def group_of(results: ResultsFile, group: str) -> PlotGroup:
    """Return the plot group of ``results`` with the id ``group``.

    Raises
    ------
    ProjectError
        The results hold no such group.
    """
    found = next((held for held in results.plot_groups if held.id == group), None)
    if found is None:
        raise ProjectError(f"The results hold no plot group {group}. Name one they hold.")
    return found


def _runs(owner: ProjectResults, entry: str) -> tuple[Path, ...]:
    runs = owner.runs_of(entry)
    if not runs:
        raise InvalidValueError(f"The entry {entry} reads no run yet. Run its study first.")
    return runs


def _folder(run: Path, root: Path) -> str:
    try:
        return run.relative_to(root).as_posix()
    except ValueError:
        return run.as_posix()


def _line(owner: ProjectResults, results: ResultsFile, group: LineGroup, root: Path) -> _Plot:
    cut = next(each for each in results.cuts if each.id == group.cut)
    runs = _runs(owner, group.data)
    fields = [owner.fields(run) for run in runs]
    table = _Table()
    panels = []
    for quantity in group.quantities or ["potential"]:
        along, values = cut_samples(fields, quantity, cut)
        unit, factor = _shown(quantity)
        series = []
        for run, held in zip(runs, values, strict=True):
            for at, value in zip(along, held, strict=True):
                table.add(
                    run=_folder(run, root), quantity=quantity, along_nm=float(at), value=value
                )
            series.append(PlotSeries(run.name, along, held * factor))
        across = (
            "distance (nm)" if cut.axis == "points" else f"{'z' if cut.axis == 'r' else 'r'} (nm)"
        )
        panels.append(PlotPanel(across, _axis_label(quantity_name(quantity), unit), tuple(series)))
    return _Plot(table, tuple(panels), runs)


def _section(owner: ProjectResults, group: SectionGroup, root: Path) -> _Plot:
    import numpy as np

    runs = _runs(owner, group.data)
    table = _Table()
    panels = []
    for quantity in group.quantities or ["potential"]:
        unit, factor = _shown(quantity)
        series = []
        for run in runs:
            fields = owner.fields(run)
            found = section_values(fields, quantity, section_heights_nm(fields, quantity))
            values = found.average if group.measure == "average" else found.integral
            for z, value in zip(found.z_nm, values, strict=True):
                table.add(
                    run=_folder(run, root), quantity=quantity, z_nm=float(z), value=float(value)
                )
            shown = values * factor if group.measure == "average" else values
            series.append(PlotSeries(run.name, found.z_nm, shown))
        name = quantity_name(quantity) + section_words(quantity, group.measure)
        label = (
            _axis_label(name, unit)
            if group.measure == "average"
            else _axis_label(name, f"{field_unit(quantity)} m²")
        )
        panels.append(PlotPanel("z (nm)", label, tuple(series)))
    if group.current:
        unit, factor = _shown("current_A")
        series = []
        notes = []
        for run in runs:
            try:
                currents = owner.section_currents(run)
            except NanopnpError as error:
                # As Analysis draws the group: a run with no section current is noted, not fatal.
                notes.append(f"{run.name}: no current through its sections. {error}")
                continue
            for k, z in enumerate(currents.z_nm):
                table.add(
                    run=_folder(run, root),
                    quantity="current_A",
                    z_nm=float(z),
                    value=float(currents.total_A[k]),
                )
                for species, held in currents.currents_A.items():
                    table.add(
                        run=_folder(run, root),
                        quantity=f"currents_A.{species}",
                        z_nm=float(z),
                        value=float(held[k]),
                    )
            series.append(
                PlotSeries(
                    run.name, currents.z_nm, np.asarray(currents.total_A) * factor, joined=False
                )
            )
            record = held_record(run)
            departure = None if record is None else currents.departure(record.quantities)
            if departure is not None:
                notes.append(
                    f"{run.name}: each section within {departure:.1e} of the run's current."
                )
        panels.append(
            PlotPanel(
                "z (nm)",
                _axis_label("current", unit),
                tuple(series),
                tuple(notes),
            )
        )
    return _Plot(table, tuple(panels), runs)


def _point(owner: ProjectResults, results: ResultsFile, group: PointGroup, root: Path) -> _Plot:
    import numpy as np

    node = next(each for each in results.data if each.id == group.data)
    if not isinstance(node, SweepNode):  # pragma: no cover - the results file refuses it
        raise InvalidValueError(f"The group {group.id} draws no sweep.")
    folder = root / node.sweep
    try:
        members = [m for m in read_members(folder) if m.directory is not None]
    except SweepCollectionError as error:
        raise InvalidValueError(f"The sweep {node.id} reads no point: {error}") from None
    runs = owner.runs_of(group.data)
    probes = [p for key in group.probes for p in results.probes if p.id == key]
    r = np.array([probe.r_nm for probe in probes], dtype=np.float64)
    z = np.array([probe.z_nm for probe in probes], dtype=np.float64)
    unit, factor = _shown(group.quantity)
    try:
        read = [owner.fields(run).locate(r, z).read(group.quantity) for run in runs]
    except UnknownNameError:
        read = list(owner.values(group.data, group.quantity, r, z)) if runs else []
        unit, factor = "", 1.0
    rows = [member.row() for member in members]
    curves = sweep_curves(rows)
    table = _Table()
    series = []
    axis = _BIAS if curves is None else curves.axis
    key = "bias_V" if axis == _BIAS else axis
    if curves is not None:
        position = {int(row["index"]): k for k, row in enumerate(rows)}
        for p, probe in enumerate(probes):
            for line in sweep_lines(curves, ok_only=False):
                held = []
                for point, at in zip(line.points, line.x, strict=True):
                    k = position[curves.index[point]]
                    value = float(np.asarray(read[k])[p])
                    held.append(value)
                    table.add(
                        probe=probe.id,
                        line=line.group,
                        run=_folder(runs[k], root),
                        **{key: float(at)},
                        value=value,
                    )
                label = f"{probe.id}, {line.group}" if line.group else probe.id
                series.append(PlotSeries(label, _along(axis, line.x), np.asarray(held) * factor))
    name = quantity_name(group.quantity)
    panel = PlotPanel(_axis_words(axis), _axis_label(name, unit), tuple(series))
    return _Plot(table, (panel,), tuple(runs), axis=key)


def _axis_words(axis: str) -> str:
    return "Bias (mV)" if axis == _BIAS else axis.rsplit(".", 1)[-1]


def _along(axis: str, x: np.ndarray) -> np.ndarray:
    return x * 1e3 if axis == _BIAS else x


def _global(owner: ProjectResults, results: ResultsFile, group: GlobalGroup, root: Path) -> _Plot:
    import numpy as np

    nodes = [next(each for each in results.data if each.id == entry) for entry in group.data]
    table = _Table()
    drawn: list[Path] = []
    axis = _BIAS
    swept: list[tuple[str, SweepCurves, dict[int, Path]]] = []
    lost: list[str] = []
    for node in nodes:
        if not isinstance(node, SweepNode):
            continue
        try:
            members = [m for m in read_members(root / node.sweep) if m.directory is not None]
        except SweepCollectionError as error:
            logger.warning("The sweep %s is not in the export. %s", node.id, error)
            lost.append(f"{node.id} is not drawn: a record of its points does not read.")
            continue
        curves = sweep_curves([member.row() for member in members])
        if curves is None or (swept and curves.axis != axis):
            continue
        axis = curves.axis
        runs = owner.runs_of(node.id)
        swept.append(
            (node.id, curves, {m.index: run for m, run in zip(members, runs, strict=True)})
        )
    key = "bias_V" if axis == _BIAS else axis
    residuals = owner.residuals(group.id) if group.residuals else ()
    panels = []
    for quantity in group.quantities or ["current_A"]:
        unit, factor = _shown(quantity)
        series: list[PlotSeries] = []
        notes = list(lost)
        for ident, curves, by_index in swept:
            if quantity not in curves.quantities:
                continue
            y = curves.quantities[quantity]
            for line in sweep_lines(curves, ok_only=True):
                kept = np.isfinite(y[line.points])
                for point, at in zip(line.points[kept], line.x[kept], strict=True):
                    run = by_index.get(curves.index[point])
                    if run is not None:
                        drawn.append(run)
                    table.add(
                        source=ident,
                        line=line.group,
                        run="" if run is None else _folder(run, root),
                        quantity=quantity,
                        **{key: float(at)},
                        value=float(y[point]),
                        error=None,
                    )
                label = f"{ident}, {line.group}" if line.group else ident
                series.append(
                    PlotSeries(label, _along(axis, line.x[kept]), y[line.points[kept]] * factor)
                )
        for node in nodes:
            if isinstance(node, RunNode | SetNode):
                series.extend(_recorded(owner, node.id, quantity, axis, table, drawn, root))
            elif isinstance(node, DatasetNode) and node.y.key == quantity and node.x.key == key:
                series.extend(_measured(node, root, quantity, table, axis))
                notes.extend(
                    _residual_note(found, unit, factor)
                    for found in residuals
                    if found.dataset == node.id and found.residuals.count
                )
        panels.append(
            PlotPanel(
                _axis_words(axis),
                _axis_label(quantity_name(quantity), unit),
                tuple(series),
                tuple(notes),
            )
        )
    return _Plot(table, tuple(panels), tuple(dict.fromkeys(drawn)), axis=key)


def _recorded(
    owner: ProjectResults,
    entry: str,
    quantity: str,
    axis: str,
    table: _Table,
    drawn: list[Path],
    root: Path,
) -> list[PlotSeries]:
    # A run is a marker at the bias it recorded, as the plot draws it; over another axis, none.
    import numpy as np

    found = []
    _, factor = _shown(quantity)
    for run in owner.runs_of(entry):
        record = held_record(run)
        if record is None or axis != _BIAS:
            continue
        bias, value = record.quantities.get("bias_V"), record.quantities.get(quantity)
        if not isinstance(bias, int | float) or not isinstance(value, int | float):
            continue
        drawn.append(run)
        table.add(
            source=entry,
            line="",
            run=_folder(run, root),
            quantity=quantity,
            bias_V=float(bias),
            value=float(value),
            error=None,
        )
        found.append(
            PlotSeries(
                run.name,
                np.asarray([float(bias) * 1e3]),
                np.asarray([float(value) * factor]),
                joined=False,
            )
        )
    return found


def _measured(
    node: DatasetNode, root: Path, quantity: str, table: _Table, axis: str
) -> list[PlotSeries]:
    _, factor = _shown(quantity)
    try:
        measured = read_dataset(root / node.file, node.x, node.y, node.error)
    except MissingFileError:
        return []
    errors = measured.error
    for k, (x, y) in enumerate(zip(measured.x, measured.y, strict=True)):
        table.add(
            source=node.id,
            line="",
            run="",
            quantity=quantity,
            **{node.x.key: float(x)},
            value=float(y),
            error=None if errors is None else float(errors[k]),
        )
    return [
        PlotSeries(
            node.label or node.id,
            _along(axis, measured.x),
            measured.y * factor,
            None if errors is None else errors * factor,
            joined=False,
        )
    ]


def _residual_note(found: DatasetResiduals, unit: str, factor: float) -> str:
    held = found.residuals
    where = f"{found.sweep}, {found.line}" if found.line else found.sweep
    chi = "" if held.chi_square is None else f", χ² {held.chi_square:.3g}"
    return (
        f"{found.dataset} against {where}: RMSE {held.rmse * factor:.3g} {unit}, MAE "
        f"{held.mae * factor:.3g} {unit}, largest {held.largest * factor:.3g} {unit}{chi}; "
        f"{held.count} points read, {held.left_out} beyond the line."
    )


def _palette(group: PlotGroup, signed: bool, positive: Positive) -> str:
    import matplotlib as mpl

    named = group.colour_map if isinstance(group, MapGroup) else None
    named = _BORROWED.get(named or "", named)
    if named and named in mpl.colormaps:
        return named
    return _SIGNED[positive] if signed else "viridis"


def _layers(
    fields: SolutionFields, group: MapGroup, window: tuple[float, float, float, float]
) -> dict[str, Any]:
    import numpy as np

    found: dict[str, Any] = {}
    if group.layers.outline:
        found["outline_nm"] = fluid_outline_nm(fields)
    if group.layers.arrows:
        arrows = field_arrows(fields, group.layers.arrows, window)
        found["arrows"] = np.column_stack([arrows.r_nm, arrows.z_nm, arrows.v_r, arrows.v_z])
    if group.layers.streamlines:
        found["streamlines"] = field_streamlines(fields, group.layers.streamlines, window).lines
    return found


def _scale(
    owner: ProjectResults, group: MapGroup, node: DataNode, values: np.ndarray, factor: float
) -> MapScale:
    # The scale the workbench's map takes over the field's nodes: the group's range, else a
    # sweep's one range over all its points, else the values' own.
    import numpy as np

    span = group.range
    if span is None and isinstance(node, SweepNode):
        span = owner.scale_of(group.data, group.quantity)
    typed = None if span is None else (span[0] * factor, span[1] * factor)
    finite = values[np.isfinite(values)]
    nodal = (float(finite.min()), float(finite.max())) if finite.size else (0.0, 0.0)
    return map_scale(values, nodal, typed=typed, kind=group.scale)


def _map(owner: ProjectResults, results: ResultsFile, group: MapGroup, point: int) -> _Map:
    import numpy as np

    node = next(each for each in results.data if each.id == group.data)
    runs = _runs(owner, group.data)
    quantity = group.quantity
    unit, factor = _shown(quantity)
    name = quantity_name(quantity)
    if isinstance(node, ComparisonNode):
        first, second = (owner.fields(run) for run in runs)
        window = pore_window(first, second)
        view = group.view or "mirrored"
        if view in ("difference", "relative"):
            grid = difference_grid(first, second, 250_000)
            found = grid.sample(first, second, quantity)
            edges = (grid.r_edges_nm, grid.z_edges_nm)
            # The cells are of more than one size, so their edges are saved beside their centres.
            arrays: dict[str, np.ndarray] = {
                "r_nm": found.r_nm,
                "z_nm": found.z_nm,
                "r_edges_nm": edges[0],
                "z_edges_nm": edges[1],
                "first": found.first,
                "second": found.second,
                "difference": found.difference,
            }
            if view == "relative":
                fraction, floor = found.relative(group.relative_floor)
                arrays["relative"] = fraction
                arrays["relative_floor"] = np.asarray(floor)
                shown, label = fraction * 100.0, f"{name}, second less first over first (%)"
            else:
                shown = found.difference * factor
                label = _axis_label(f"{name}, second less first", unit)
            side = MapSide(shown, edges_nm=edges, **_layers(first, group, window))
            near = in_window(shown, found.r_nm, found.z_nm, window)
            ends = None
            if group.range is not None:
                per = 100.0 if view == "relative" else factor
                ends = (group.range[0] * per, group.range[1] * per)
            # The scale the workbench's map takes, so that both show one difference in one range.
            scale = partial(map_scale, near, (0.0, 0.0), typed=ends, kind=group.scale, centred=True)
            return _Map(
                arrays,
                ((side,),),
                (),
                label,
                scale,
                window,
                runs,
            )
        sides = []
        arrays = {}
        for which, (fields, sign) in zip(
            ("first", "second"), ((first, -1.0), (second, 1.0)), strict=True
        ):
            points, cells, values = field_values(fields, quantity)
            split = field_split(points, cells)
            arrays[f"{which}_points_nm"] = points / _NM
            arrays[f"{which}_cells"] = cells
            arrays[f"{which}_values"] = values
            sides.append(
                MapSide(
                    values * factor,
                    nodes_nm=split.vertices_nm,
                    triangles=split.triangles,
                    sign=sign if view == "mirrored" else 1.0,
                    **_layers(fields, group, window),
                )
            )
        both = np.concatenate([side.values for side in sides])
        panels = ((sides[0], sides[1]),) if view == "mirrored" else ((sides[0],), (sides[1],))
        titles = () if view == "mirrored" else (runs[0].name, runs[1].name)
        return _Map(
            arrays,
            panels,
            titles,
            _axis_label(name, unit),
            partial(_scale, owner, group, node, both, factor),
            window,
            runs,
        )
    run = runs[max(0, min(point, len(runs) - 1))]
    fields = owner.fields(run)
    window = pore_window(fields)
    points, cells, values = field_values(fields, quantity)
    split = field_split(points, cells)
    shown = values * factor
    side = MapSide(
        shown,
        nodes_nm=split.vertices_nm,
        triangles=split.triangles,
        **_layers(fields, group, window),
    )
    return _Map(
        {"points_nm": points / _NM, "cells": cells, "values": values},
        ((side,),),
        (run.name,) if len(runs) > 1 else (),
        _axis_label(name, unit),
        partial(_scale, owner, group, node, shown, factor),
        window,
        (run,),
        fields,
    )


def _sampled(owner: ProjectResults, group: str, point: int) -> _Plot | _Map:
    results = owner.read()
    found = group_of(results, group)
    root = owner.root
    if isinstance(found, MapGroup):
        return _map(owner, results, found, point)
    if isinstance(found, LineGroup):
        return _line(owner, results, found, root)
    if isinstance(found, SectionGroup):
        return _section(owner, found, root)
    if isinstance(found, PointGroup):
        return _point(owner, results, found, root)
    return _global(owner, results, found, root)


def _suffix(path: Path, allowed: tuple[str, ...], what: str) -> str:
    kind = path.suffix.lower().lstrip(".")
    if kind not in allowed:
        listed = " or ".join(f".{each}" for each in allowed)
        raise InvalidValueError(
            f"{what} is saved as {listed}, not as {path.suffix or 'no suffix'}. "
            f"Name the file {listed}.",
            rule=_RULE,
        )
    return kind


def data(owner: ProjectResults, group: str, *, point: int = 0) -> dict[str, np.ndarray]:
    """Return a plot group's numbers by name, in SI, as :func:`export_data` writes them as NPZ.

    A plot gives one array per column, a row per sample; a map its nodes, cells and values, or
    the grid two runs compared are sampled on. Positions are in nm.

    Parameters
    ----------
    point
        The point of a sweep a map draws, 0 for its first.

    Raises
    ------
    ProjectError
        The results hold no such group.
    InvalidValueError
        The group's entry reads no run.
    """
    sampled = _sampled(owner, group, point)
    arrays = sampled.arrays if isinstance(sampled, _Map) else sampled.table.arrays()
    return {name: values.copy() for name, values in arrays.items()}


def drawn_runs(owner: ProjectResults, group: str, *, point: int = 0) -> tuple[Path, ...]:
    """Return the run folders a plot group draws, in the order :func:`fingerprint` names them.

    Raises
    ------
    ProjectError
        The results hold no such group.
    InvalidValueError
        The group's entry reads no run.
    """
    return _sampled(owner, group, point).runs


def _drawn(
    owner: ProjectResults, group: str, width_mm: float | None, point: int, positive: Positive
) -> tuple[Figure, str]:
    # The group's figure and the line naming the runs it draws.
    if positive not in _SIGNED:
        raise InvalidValueError(f"A positive value is drawn blue or red, not {positive}.")
    found = group_of(owner.read(), group)
    sampled = _sampled(owner, group, point)
    width = float(found.export.width_mm if width_mm is None else width_mm)
    if isinstance(sampled, _Map):
        scale = sampled.scale()
        drawn = map_figure(
            sampled.panels,
            width_mm=width,
            label=sampled.label,
            cmap=_palette(found, scale.signed, positive),
            scale=scale,
            titles=sampled.titles,
            window_nm=sampled.window_nm,
        )
    else:
        drawn = plot_figure(sampled.panels, width_mm=width, title=found.label)
    return drawn, fingerprint(sampled.runs, owner.root)


def figure(
    owner: ProjectResults,
    group: str,
    *,
    width_mm: float | None = None,
    point: int = 0,
    positive: Positive = "blue",
) -> Figure:
    """Return a plot group drawn by Matplotlib, as :func:`export_figure` saves it.

    Parameters
    ----------
    width_mm
        The figure's width; None takes the group's ``export``.
    point
        The point of a sweep a map draws, 0 for its first.
    positive
        The colour a positive value takes on a map that crosses zero, ``blue`` or ``red``; a
        group that names its colour map keeps it.

    Raises
    ------
    ProjectError
        The results hold no such group.
    InvalidValueError
        The group's entry reads no run, or ``positive`` is another colour.
    """
    return _drawn(owner, group, width_mm, point, positive)[0]


def export_figure(
    owner: ProjectResults,
    group: str,
    path: str | Path,
    *,
    width_mm: float | None = None,
    dpi: int | None = None,
    point: int = 0,
    positive: Positive = "blue",
) -> Path:
    """Draw a plot group with Matplotlib and save it under its suffix: PDF, SVG or PNG.

    The figure is ``width_mm`` wide, PNG at ``dpi``, on white; each run it draws is named in the
    file's metadata by :func:`fingerprint`. None takes the group's ``export``.

    Parameters
    ----------
    point
        The point of a sweep a map draws, 0 for its first.
    positive
        The colour a positive value takes on a map that crosses zero, as :func:`figure` takes it.

    Raises
    ------
    ProjectError
        The results hold no such group.
    InvalidValueError
        The suffix is not one of PDF, SVG and PNG, the group's entry reads no run, or
        ``positive`` is another colour.
    """
    look = group_of(owner.read(), group).export
    drawn, line = _drawn(owner, group, width_mm, point, positive)
    return save_figure(
        drawn, Path(path), dpi=int(look.dpi if dpi is None else dpi), description=line
    )


def export_data(owner: ProjectResults, group: str, path: str | Path, *, point: int = 0) -> Path:
    """Write a plot group's numbers under its suffix, in SI under the stored keys, its runs named.

    A plot is written as CSV, a ``#`` line naming its runs then a row per sample, or as NPZ, the
    same columns and a ``header`` of JSON; a map as NPZ of its nodes, cells and values, or of the
    grid two runs compared are sampled on, or as VTU of one run's own nodes and cells. Positions
    are in nm.

    Raises
    ------
    ProjectError
        The results hold no such group.
    InvalidValueError
        The suffix is not one the group's kind is saved as, a VTU of two runs compared, or the
        group's entry reads no run.
    """
    import numpy as np

    target = Path(path)
    sampled = _sampled(owner, group, point)
    line = fingerprint(sampled.runs, owner.root)
    target.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(sampled, _Map):
        kind = _suffix(target, DATA_FORMATS["map"], "A map's data")
        if kind == "npz":
            header: dict[str, object] = {"runs": line, "group": group, "positions": "nm"}
            _npz(target, header, sampled.arrays)
            return target
        if sampled.fields is None:
            raise InvalidValueError(
                f"The group {group} draws two runs compared, which have no one set of nodes. "
                "Save it as .npz.",
                rule=_RULE,
            )
        return _vtu(target, sampled, line)
    kind = _suffix(target, DATA_FORMATS["plot"], "A plot's data")
    arrays = sampled.table.arrays()
    if kind == "npz":
        _npz(target, {"runs": line, "group": group, "columns": list(arrays)}, arrays)
        return target
    with target.open("w", encoding="utf-8", newline="") as handle:
        handle.write(f"# {line}\n")
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(list(arrays))
        for row in zip(*arrays.values(), strict=True):
            writer.writerow(
                [repr(float(cell)) if isinstance(cell, np.floating) else str(cell) for cell in row]
            )
    return target


def _npz(target: Path, header: dict[str, object], arrays: dict[str, np.ndarray]) -> None:
    import numpy as np

    held: dict[str, Any] = {"header": np.asarray(json.dumps({**header, "units": "SI"})), **arrays}
    np.savez_compressed(target, **held)


def _vtu(target: Path, sampled: _Map, line: str) -> Path:
    import meshio
    import numpy as np

    points_nm, cells, values = (
        sampled.arrays["points_nm"],
        sampled.arrays["cells"],
        sampled.arrays["values"],
    )
    kind = "VTK_LAGRANGE_TRIANGLE" if cells.shape[1] == 10 else "triangle6"
    grid = meshio.Mesh(
        np.column_stack([points_nm, np.zeros(len(points_nm))]),
        [(kind, cells)],
        point_data={"values": values},
    )
    meshio.vtu.write(target, grid, binary=True, compression="zlib")
    target.with_suffix(".json").write_text(
        json.dumps({"runs": line, "positions": "nm", "values": "SI"}) + "\n", encoding="utf-8"
    )
    return target
