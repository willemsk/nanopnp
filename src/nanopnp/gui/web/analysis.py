"""The Analysis suite's view-model: a project's runs, their fields, maps, cuts and comparisons."""

from __future__ import annotations

import json
import math
import re
import threading
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import TYPE_CHECKING, Any, ClassVar, Literal

from nanopnp.api.project import Project, RunState
from nanopnp.api.results import RunData
from nanopnp.core.errors import NanopnpError
from nanopnp.core.hashing import decode_floats
from nanopnp.core.quantities import UNITS, ion_label, unit_of
from nanopnp.core.quantities import quantity as catalogue_quantity
from nanopnp.gui.geometry import ImageModel
from nanopnp.gui.web.chart import Axis, Band, Chart, Panel, Rule, Series
from nanopnp.gui.web.fields import label_of
from nanopnp.gui.web.numbers import MINUS, science, typeset, with_unit
from nanopnp.gui.web.plane import SERIES, Plane, palette_stops, png
from nanopnp.gui.web.study import text_of
from nanopnp.io.manifest import MANIFEST_FILENAME
from nanopnp.io.results import Cut
from nanopnp.io.runs import RunRecord
from nanopnp.io.stamps import KEPT_RUNS, Stamped, stamp_of
from nanopnp.io.variables import unit_symbol
from nanopnp.plot.data import (
    MAP_PERCENTILE,
    axial_cutline,
    colour_scale,
    cut_samples,
    map_scale,
    qoi_rows,
    radial_cutline,
    section_heights_nm,
    section_words,
    segment_cutline,
    sweep_curves,
    sweep_lines,
)
from nanopnp.post.definitions import symbol
from nanopnp.post.fields import (
    FIELD_ALIASES,
    FIELDS_FILENAME,
    Window,
    field_difference,
    field_grid,
    field_unit,
    field_values,
    joint_range,
    quantity_name,
)
from nanopnp.post.sections import section_values
from nanopnp.sweep.collect import SweepCollectionError, read_members
from nanopnp.sweep.plan import PLAN_FILENAME, read_plan

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.gui.workbench.interface import Look
    from nanopnp.post.fields import SolutionFields
    from nanopnp.post.sections import SectionCurrents

__all__ = [
    "MAP_CELLS",
    "AnalysisModel",
    "FieldMap",
    "GlobalDataset",
    "GlobalRun",
    "GlobalSweep",
    "Positive",
    "RunChoice",
    "cut_chart",
    "cut_extremes",
    "dark_palette",
    "difference_map",
    "field_map",
    "field_title",
    "global_chart",
    "group_words",
    "iv_chart",
    "map_drawing",
    "map_palette",
    "mirrored_map",
    "pair_maps",
    "point_chart",
    "probe_quantities",
    "quantities_of",
    "recorded_name",
    "row_name",
    "scene_field",
    "section_chart",
    "section_current_chart",
    "stacked",
    "swept_in",
    "swept_units",
]

MAP_CELLS = 250_000
"""The cells of a map the explorer draws: a quarter of the difference's grid, for a map that
answers a pick at once."""

_KEPT_FIELDS = 4

_MAP_AXES = ("r (nm)", "z (nm)")

_BIAS = "boundary_conditions.bias_V"

_BRACKETED = re.compile(r"\(([^()]+)\)")


@dataclass(frozen=True)
class RunChoice:
    """A run the explorer can show: a study's own run or a member of one of its sweeps.

    Parameters
    ----------
    sweep
        The sweep's folder name, or ``""`` for a run of the study itself.
    status
        ``ok``, or how a sweep's member ended.
    """

    directory: Path
    study: str
    label: str
    bias_V: float | None
    current_A: float | None
    sweep: str = ""
    status: str = "ok"
    conductance_S: float | None = None


@dataclass(frozen=True)
class FieldMap:
    """One quantity on a uniform ``[z, r]`` grid, with the scale and colour map it is drawn in."""

    quantity: str
    unit: str
    r_nm: np.ndarray
    z_nm: np.ndarray
    values: np.ndarray
    scale: tuple[float, float]
    palette: str
    note: str = ""

    def image(self) -> ImageModel:
        """Return the map as the (r, z) view's picture model."""
        return ImageModel(
            values=self.values,
            x_nm=self.r_nm,
            z_nm=self.z_nm,
            scale=self.scale,
            title=self.quantity,
            x_label="r (nm)",
            frame="model",
            palette=self.palette,
        )

    def png(self) -> bytes:
        """Return the map as a PNG, NaN transparent."""
        picture = self.image()
        return png(picture.rgba(), picture.width, picture.height)

    def extent_nm(self) -> tuple[float, float, float, float]:
        """Return ``(r0, r1, z0, z1)`` the picture covers: its samples are the cells' centres."""
        r_low, r_high = float(self.r_nm[0]), float(self.r_nm[-1])
        z_low, z_high = float(self.z_nm[0]), float(self.z_nm[-1])
        half_r = 0.5 * (r_high - r_low) / max(len(self.r_nm) - 1, 1)
        half_z = 0.5 * (z_high - z_low) / max(len(self.z_nm) - 1, 1)
        return (r_low - half_r, r_high + half_r, z_low - half_z, z_high + half_z)


def _number(value: object) -> float | None:
    return float(value) if isinstance(value, int | float) and math.isfinite(value) else None


def _json(path: Path) -> dict[str, Any]:
    # One that does not open raises, so that nothing keeps it as one that holds nothing.
    try:
        # A manifest writes a float that JSON cannot hold, as NaN, encoded.
        found = decode_floats(json.loads(path.read_text(encoding="utf-8")))
    except ValueError:
        return {}
    return found if isinstance(found, dict) else {}


def _bias_text(bias_V: float | None) -> str:
    return "no bias recorded" if bias_V is None else typeset(f"{bias_V * 1e3:+.4g} mV")


UNKNOWN_DEVIATIONS = (
    "The run's manifest is missing or does not count the deviations. It is not known whether a "
    "switch is away from the validated default."
)
"""The line shown for a run whose manifest does not count its deviations."""


# The tree of results counts each run's deviations, a sweep's points among them, at each read.
_DEVIATIONS: Stamped[list[str]] = Stamped(most=KEPT_RUNS)


class AnalysisModel:
    """What the Analysis suite reads of a project: its runs, their records and their fields."""

    # Shared by every model of the server: a fields file read once serves each page.
    _fields: ClassVar[dict[tuple[Path, int, str], SolutionFields]] = {}
    _lock: ClassVar[threading.Lock] = threading.Lock()

    def __init__(self, project: Project) -> None:
        self.project = project

    def studies(self) -> tuple[str, ...]:
        """Return the project's studies."""
        return tuple(self.project.items("study"))

    def choices(self, study: str) -> tuple[RunChoice, ...]:
        """Return a study's runs, newest first, then its sweeps' members in their order."""
        found: list[RunChoice] = []
        for directory in self.project.runs.newest_first(study):
            record = self.record(directory)
            held: Mapping[str, Any] = {} if record is None else record.quantities
            bias = _number(held.get("bias_V"))
            found.append(
                RunChoice(
                    directory,
                    study,
                    f"Run {directory.name[:8]}, {_bias_text(bias)}",
                    bias,
                    _number(held.get("current_A")),
                    conductance_S=_number(held.get("conductance_S")),
                )
            )
        for sweep in self.project.runs.sweeps(study):
            try:
                members = read_members(sweep)
            except SweepCollectionError:
                continue
            for member in members:
                if member.directory is None:
                    continue
                directory = self.project.runs.member(sweep, member.directory)
                quantities = member.quantities or {}
                bias = _number(quantities.get("bias_V"))
                found.append(
                    RunChoice(
                        directory,
                        study,
                        f"Sweep {sweep.name}, point {member.index + 1}, {_bias_text(bias)}",
                        bias,
                        _number(quantities.get("current_A")),
                        sweep=sweep.name,
                        status=member.status,
                        conductance_S=_number(quantities.get("conductance_S")),
                    )
                )
        return tuple(found)

    def record(self, run: Path) -> RunRecord | None:
        """Return a run's record, or None where the run holds none this version reads."""
        data = RunData.held(run)
        return None if data is None else data.record

    def state(self, run: Path) -> RunState:
        """Return whether a run's solve is in the store, cleaned from it, or never reached."""
        return self.project.runs.state(run)

    def quantity_rows(self, run: Path) -> list[dict[str, str]]:
        """Return a run's quantities of interest as rows of quantity, value and unit."""
        record = self.record(run)
        return [] if record is None else qoi_rows(record.quantities)

    def deviations(self, run: Path) -> list[str]:
        """Return each switch the run set away from its validated default, and each a stage made.

        The list is empty only where the manifest counts no deviation.
        """
        try:
            return list(_DEVIATIONS(run / MANIFEST_FILENAME, self._deviations))
        except OSError:
            # Opened again at the next ask.
            return [UNKNOWN_DEVIATIONS]

    @staticmethod
    def _deviations(manifest: Path) -> list[str]:
        found = _json(manifest).get("deviations")
        if not isinstance(found, dict) or not isinstance(found.get("count"), int):
            # Unread is not none: "None" would credit the run's numbers to the validated model.
            return [UNKNOWN_DEVIATIONS]
        switches = found.get("switches")
        contributed = found.get("contributed")
        lines = [
            f"{label_of(str(switch.get('path')))}: {text_of(switch.get('value'))}, "
            f"validated default {text_of(switch.get('validated_default'))}"
            for switch in (switches if isinstance(switches, list) else ())
            if isinstance(switch, dict)
        ]
        lines += [
            f"{entry.get('source')}: {entry.get('description')}"
            for entry in (contributed if isinstance(contributed, list) else ())
            if isinstance(entry, dict)
        ]
        count = found["count"]
        if count > len(lines):
            lines.append(f"{count - len(lines)} more counted in the manifest and not described")
        return lines

    def solve_hash(self, run: Path) -> str | None:
        """Return the hash of the solve a run's record names, or None."""
        record = self.record(run)
        solve = None if record is None else record.artefacts.get("solve")
        return None if solve is None else solve.hash

    def fields(self, run: Path, *, write: bool = False) -> SolutionFields | None:
        """Return a run's fields from its fields file, or None while it is not written.

        A file written from another solve than the record names is not this run's, and reads
        as not written. The last four read are kept.

        Parameters
        ----------
        write
            Write the fields file first where it reads as not written, from the project's store
            or else the one the run's record names; None where neither holds the solve.
        """
        data = RunData.held(run)
        named = None if data is None else data.record.artefacts.get("solve")
        if data is None or named is None:
            return None
        path = run / FIELDS_FILENAME
        key = _stamped(path, named.hash)
        if key is not None:
            with self._lock:
                if key in self._fields:
                    return self._fields[key]
        fields = data.fields()
        if fields is None and write:
            try:
                fields = self.project.results.fields(run)
            except NanopnpError:
                return None
            key = _stamped(path, named.hash)
        if fields is None or key is None:
            return None
        with self._lock:
            self._fields[key] = fields
            while len(self._fields) > _KEPT_FIELDS:
                self._fields.pop(next(iter(self._fields)))
        return fields

    def run_path(self, run: str) -> Path:
        """Return a run folder named relative to the project."""
        return self.project.root / run


def _stamped(path: Path, solve: str) -> tuple[Path, int, str] | None:
    # A fields file is kept by its time and the solve it is of; None while it is not written.
    try:
        return (path, path.stat().st_mtime_ns, solve)
    except OSError:
        return None


def quantities_of(fields: SolutionFields) -> tuple[str, ...]:
    """Return the scalar quantities a run's fields carry, and a vector's two components."""
    found: list[str] = []
    for _, _, values in (fields.whole, fields.fluid):
        for key, array in values.items():
            if key in found:
                continue
            if array.ndim == 1:
                found.append(key)
    vectors = {key for _, _, values in (fields.whole, fields.fluid) for key in values}
    found.extend(
        alias for alias, (key, part) in FIELD_ALIASES.items() if part is not None and key in vectors
    )
    return tuple(found)


def scene_field(quantity: str) -> str:
    """Return the attribute a 3D scene draws for a quantity: a component's vector whole."""
    return FIELD_ALIASES.get(quantity, (quantity, None))[0]


Positive = Literal["blue", "red"]


def _diverging(positive: Positive) -> str:
    # The workbench's diverging map runs blue to red; positive blue is it reversed.
    return "diverging_r" if positive == "blue" else "diverging"


def map_palette(signed: bool, palette: str | None, positive: Positive) -> str:
    """Return a field map's colour map: the one named, else by its scale and ``positive``."""
    if palette:
        return palette
    return _diverging(positive) if signed else "viridis"


def dark_palette(palette: str) -> str:
    """Return the colour map a dark canvas draws in place of one: the diverging map's dark pair."""
    return {"diverging": "diverging_dark", "diverging_r": "diverging_dark_r"}.get(palette, palette)


def field_map(
    fields: SolutionFields,
    quantity: str,
    *,
    palette: str | None = None,
    colour_range: tuple[float, float] | None = None,
    window_nm: Window | None = None,
    positive: Positive = "blue",
    cells: int = MAP_CELLS,
) -> FieldMap:
    """Return one run's map of a quantity over its field's box, cut to ``window_nm``.

    Its scale is the typed range, else the values' own, centred on zero where they and the
    field's nodal values cross it, where the colour ``positive`` names takes the positive side.
    """
    import numpy as np

    r_nm, z_nm, values = field_grid(fields, quantity, window_nm=window_nm, cells=cells)
    nodal = field_values(fields, quantity)[2]
    found = map_scale(
        values, (float(np.nanmin(nodal)), float(np.nanmax(nodal))), typed=colour_range
    )
    scale, signed = found.ends, found.signed
    unit = field_unit(quantity)
    note = (
        f"Colours to ±{scale[1]:.3g}{f' {unit}' if unit else ''}, the {MAP_PERCENTILE:g}th "
        "percentile of |values|. A value beyond takes the end's colour."
        if found.clipped
        else ""
    )
    return FieldMap(
        quantity_name(quantity),
        unit,
        r_nm,
        z_nm,
        values,
        scale,
        map_palette(signed, palette, positive),
        note,
    )


def difference_map(
    first: SolutionFields,
    second: SolutionFields,
    quantity: str,
    *,
    palette: str | None = None,
    colour_range: tuple[float, float] | None = None,
    window_nm: Window | None = None,
    positive: Positive = "blue",
    cells: int = MAP_CELLS,
) -> FieldMap:
    """Return the second run less the first on their fluids' overlap, its scale symmetric."""
    found = field_difference(first, second, quantity, window_nm=window_nm, cells=cells)
    if colour_range is None:
        colour_range = colour_scale(found.difference).full()
    return FieldMap(
        f"{quantity_name(quantity)}, second less first",
        found.unit,
        found.r_nm,
        found.z_nm,
        found.difference,
        colour_range,
        palette or _diverging(positive),
    )


def pair_maps(
    first: SolutionFields,
    second: SolutionFields,
    quantity: str,
    *,
    palette: str | None = None,
    colour_range: tuple[float, float] | None = None,
    window_nm: Window | None = None,
    positive: Positive = "blue",
    cells: int = MAP_CELLS,
) -> tuple[FieldMap, FieldMap]:
    """Return the two runs' maps on the difference's grid, on one scale over what both draw."""
    import numpy as np

    found = field_difference(first, second, quantity, window_nm=window_nm, cells=cells)
    # The scale is the fluid's both maps draw, centred on zero where it spans it.
    joint = map_scale(
        np.concatenate([found.first, found.second]),
        joint_range(first, second, quantity),
        typed=colour_range,
    )
    scale, signed = joint.ends, joint.signed
    shown, name = map_palette(signed, palette, positive), quantity_name(quantity)
    return (
        FieldMap(name, found.unit, found.r_nm, found.z_nm, found.first, scale, shown),
        FieldMap(name, found.unit, found.r_nm, found.z_nm, found.second, scale, shown),
    )


def mirrored_map(first: FieldMap, second: FieldMap) -> FieldMap:
    """Return a pair's two maps as one: the first reflected to negative r, the second beside it.

    Both are on one grid and one scale, as ``pair_maps`` gives them.
    """
    import numpy as np

    return FieldMap(
        first.quantity,
        first.unit,
        np.concatenate([-first.r_nm[::-1], second.r_nm]),
        first.z_nm,
        np.concatenate([first.values[:, ::-1], second.values], axis=1),
        first.scale,
        first.palette,
        first.note,
    )


def map_drawing(
    shown: FieldMap,
    image_url: str,
    *,
    cut_r_nm: float | None = None,
    probes: tuple[tuple[float, float], ...] = (),
    note: str = "",
    outline_nm: tuple[np.ndarray, ...] = (),
    mirrored: bool = False,
    backdrop: tuple[FieldMap, str] | None = None,
) -> Plane:
    """Return a map as the (r, z) view draws it: the picture, the cut's line and the probes.

    A click on it asks about the point, which places the cut or a probe. Each of ``outline_nm``,
    rows ``(r0, z0, r1, z1)``, is drawn over it; a ``mirrored`` map draws the cut and the probes
    on both sides of the axis. ``backdrop``, a map of the whole domain on ``shown``'s scale and
    its picture's URL, is drawn beneath, so the field fills the view past the close-up.
    """
    import numpy as np

    extent = shown.extent_nm()
    stops = palette_stops(shown.palette)
    layers: list[dict[str, Any]] = []
    if backdrop is not None:
        whole, whole_url = backdrop
        under: dict[str, Any] = {
            "id": "field-whole",
            "kind": "image",
            "url": whole_url,
            "extent_nm": [round(value, 6) for value in whole.extent_nm()],
            "scale": list(whole.scale),
        }
        if dark_palette(whole.palette) != whole.palette:
            under["dark"] = {"url": f"{whole_url}&dark=1"}
        layers.append(under)
    layers.append(
        {
            "id": "field",
            "kind": "image",
            "url": image_url,
            "extent_nm": [round(value, 6) for value in extent],
            "scale": list(shown.scale),
            "title": shown.quantity,
            "bar": {
                "quantity": shown.quantity,
                "unit": shown.unit,
                "low": shown.scale[0],
                "high": shown.scale[1],
                "palette": stops,
            },
        }
    )
    dark = dark_palette(shown.palette)
    if dark != shown.palette:
        # A dark canvas takes the diverging map through a dark middle, the picture and its bar.
        layers[-1]["dark"] = {"url": f"{image_url}&dark=1", "bar": palette_stops(dark)}
    for index, segments in enumerate(outline_nm):
        if len(segments):
            layers.append(
                {
                    "id": f"outline-{index}",
                    "kind": "line",
                    "role": "outline",
                    "segments": True,
                    "points_nm": [round(float(value), 4) for value in segments.ravel()],
                    "title": "Outline",
                }
            )
    sides = (1.0, -1.0) if mirrored else (1.0,)
    if cut_r_nm is not None:
        cut = [
            v for side in sides for v in (side * cut_r_nm, extent[2], side * cut_r_nm, extent[3])
        ]
        layers.append(
            {
                "id": "cut",
                "kind": "line",
                "role": "probe",
                "segments": mirrored,
                "points_nm": cut,
                "title": f"Axial cut, r = {cut_r_nm:.3g} nm",
            }
        )
    if probes:
        shown_probes = [(side * r, z) for side in sides for r, z in probes]
        layers.append(
            {
                "id": "probes",
                "kind": "points",
                "points_nm": [value for point in shown_probes for value in point],
                "colours": [
                    SERIES[(k + 2) % len(SERIES)] for _ in sides for k in range(len(probes))
                ],
                "title": "Probes",
            }
        )
    finite = bool(np.isfinite(shown.values).any())
    notes = tuple(
        text
        for text in (note, shown.note, "" if finite else "The quantity is nowhere defined here.")
        if text
    )
    return Plane("model", _MAP_AXES, extent, tuple(layers), notes, point_pick=True)


def field_title(quantity: str, names: Mapping[str, str] | None = None) -> str:
    """Return the name a map or a cut titles a quantity by: the run's ``physics.names`` name.

    ``names`` maps the library's name of a field, as ``phi``, to the model's; a component takes
    its vector's name with ``_r`` or ``_z``. Where ``names`` gives none, the catalogue's label.
    """
    key, component = FIELD_ALIASES.get(quantity, (quantity, None))
    named = (names or {}).get(symbol(key))
    if named is None:
        return quantity_name(quantity)
    return named if component is None else f"{named}_{'rz'[component]}"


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
    """Return a row's name of the library's quantities with each ion's charge raised."""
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
    panel = Panel(Axis(across), Axis(f"{name} ({unit})" if unit else name))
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
    panel = Panel(Axis(words), Axis(f"{name} ({unit})" if unit else name))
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
