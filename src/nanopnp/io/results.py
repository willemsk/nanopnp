"""A project's results file: its data, definitions, probes, cuts, quantities and plot groups."""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Iterable, Mapping
from pathlib import Path, PureWindowsPath
from typing import Annotated, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, FiniteFloat, ValidationError, model_validator

from nanopnp.core.documents import load_yaml
from nanopnp.core.errors import EXIT_CASE, NanopnpError
from nanopnp.io.case import said
from nanopnp.io.expressions import NAME
from nanopnp.io.project import ITEM_NAME
from nanopnp.io.store import atomic_write_bytes
from nanopnp.io.variables import Variable

__all__ = [
    "BOUNDARY_OPACITY",
    "DATASET_KEYS",
    "RESULTS_FILENAME",
    "RESULTS_SCHEMA",
    "Column",
    "ComparisonNode",
    "Cut",
    "DataNode",
    "DatasetNode",
    "ErrorColumn",
    "ExportLook",
    "FileDefinitions",
    "GlobalGroup",
    "LineGroup",
    "MapGroup",
    "MapLayers",
    "MapScaleKind",
    "MapView",
    "MaterialLook",
    "PlotGroup",
    "PointGroup",
    "Probe",
    "ResultsFile",
    "ResultsFormatError",
    "RevolutionNode",
    "RunNode",
    "SectionGroup",
    "SetNode",
    "SweepNode",
    "read_results",
    "write_results",
]

RESULTS_SCHEMA = "nanopnp/results/v0.9"

RESULTS_FILENAME = "results.yaml"
"""The results file's name, beside the project file."""


class ResultsFormatError(NanopnpError):
    """A results file is not a results file of this release."""

    exit_code = EXIT_CASE


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


_Id = Annotated[str, Field(pattern=ITEM_NAME)]


class RunNode(_Strict):
    """A run: the one its folder names, or with ``run`` None the newest that reached its quantities.

    Parameters
    ----------
    study
        The study whose newest run is followed; None follows the project's newest, whichever study.
    run
        The run's folder, relative to the project; None follows the newest run.
    """

    id: _Id
    kind: Literal["run"] = "run"
    label: str | None = None
    study: _Id | None = None
    run: str | None = None


class SweepNode(_Strict):
    """A sweep's runs, by the sweep's folder relative to the project."""

    id: _Id
    kind: Literal["sweep"] = "sweep"
    label: str | None = None
    sweep: str


class ComparisonNode(_Strict):
    """Two runs compared, first then second, each a folder relative to the project."""

    id: _Id
    kind: Literal["comparison"] = "comparison"
    label: str | None = None
    runs: tuple[str, str]


class RevolutionNode(_Strict):
    """A run entry's fields revolved about the axis; ``of`` is that entry's id."""

    id: _Id
    kind: Literal["revolution"] = "revolution"
    label: str | None = None
    of: _Id


class SetNode(_Strict):
    """Two or more runs drawn over one another, each a folder relative to the project."""

    id: _Id
    kind: Literal["set"] = "set"
    label: str | None = None
    runs: list[str]

    @model_validator(mode="after")
    def _distinct(self) -> SetNode:
        if len(self.runs) < 2:
            raise ValueError(
                f"A set holds two or more runs. The set {self.id} holds {len(self.runs)}."
            )
        twice = [run for run, count in Counter(self.runs).items() if count > 1]
        if twice:
            raise ValueError(
                f"A set holds each run once. The set {self.id} holds {' and '.join(twice)} twice."
            )
        return self


DATASET_KEYS = ("bias_V", "current_A", "conductance_S")
"""The record keys a measured file's columns may stand for."""


class Column(_Strict):
    """A measured file's column: its header, the record key it stands for and its unit."""

    column: str
    key: Literal["bias_V", "current_A", "conductance_S"]
    unit: str


class ErrorColumn(_Strict):
    """A measured file's column of error bars on its ``y``, and their unit."""

    column: str
    unit: str


class DatasetNode(_Strict):
    """A measured file in the project's inputs, its columns mapped by their headers.

    Parameters
    ----------
    file
        The file's path, relative to the project.
    error
        The column of error bars on ``y``; None draws none.
    """

    id: _Id
    kind: Literal["dataset"] = "dataset"
    label: str | None = None
    file: str
    x: Column
    y: Column
    error: ErrorColumn | None = None


DataNode = Annotated[
    RunNode | SweepNode | ComparisonNode | RevolutionNode | SetNode | DatasetNode,
    Field(discriminator="kind"),
]

_Node = RunNode | SweepNode | ComparisonNode | RevolutionNode | SetNode | DatasetNode


class FileDefinitions(_Strict):
    """The library's names shown, and the user's own constants and expressions by name."""

    shown: list[str] = Field(default_factory=list)
    own: dict[str, Variable] = Field(default_factory=dict)

    @model_validator(mode="after")
    def _names(self) -> FileDefinitions:
        for name in self.own:
            if NAME.match(name) is None:
                raise ValueError(
                    f"A definition's name starts with a letter and holds letters, digits and "
                    f"'_'. {name} does not."
                )
        twice = [name for name, count in Counter(self.shown).items() if count > 1]
        if twice:
            raise ValueError(f"A name is shown once. {' and '.join(twice)} is shown twice.")
        return self


class Probe(_Strict):
    """A point of the (r, z) plane, in nm."""

    id: _Id
    label: str | None = None
    r_nm: FiniteFloat
    z_nm: FiniteFloat


_Point = tuple[FiniteFloat, FiniteFloat]


class Cut(_Strict):
    """A line of the (r, z) plane: ``axis`` = ``at_nm``, or between two points.

    Parameters
    ----------
    axis
        ``r`` or ``z`` for the line where that coordinate is ``at_nm``; ``points`` for the
        segment between ``ends_nm``.
    at_nm
        Where the line stands. A negative ``r`` is read as its radius, since no run has a field
        there.
    ends_nm
        The segment's two ends, each ``(r_nm, z_nm)``; sampled from the first.
    """

    id: _Id
    label: str | None = None
    axis: Literal["r", "z", "points"]
    at_nm: FiniteFloat | None = None
    ends_nm: tuple[_Point, _Point] | None = None

    @model_validator(mode="before")
    @classmethod
    def _at_its_radius(cls, raw: object) -> object:
        # A cut placed on the left half of a mirrored map was once stored at -r.
        if isinstance(raw, Mapping) and raw.get("axis") == "r":
            at = raw.get("at_nm")
            if isinstance(at, int | float) and not isinstance(at, bool) and at < 0:
                return {**raw, "at_nm": -at}
        return raw

    @model_validator(mode="after")
    def _placed(self) -> Cut:
        if self.axis != "points":
            if self.at_nm is None or self.ends_nm is not None:
                raise ValueError(
                    f"A cut along {self.axis} is placed by at_nm alone. Set at_nm and no ends."
                )
            if self.axis == "r":
                self.at_nm = abs(self.at_nm)
            return self
        if self.ends_nm is None or self.at_nm is not None:
            raise ValueError("A cut between two points is placed by ends_nm alone. Set two ends.")
        first, second = self.ends_nm
        if first == second:
            raise ValueError(f"A cut's two ends differ. Both are at r, z = {first[0]}, {first[1]}.")
        if min(first[0], second[0]) < 0.0:
            raise ValueError("A cut's ends lie at r ≥ 0.")
        return self


MapView = Literal["mirrored", "side_by_side", "difference", "relative"]

MapScaleKind = Literal["linear", "log", "symlog"]


class MapLayers(_Strict):
    """What a map draws over its data: each layer on or off, and the vector its arrows show.

    Parameters
    ----------
    arrows
        A vector field's key, such as ``u_m_s``, drawn as arrows; None draws none.
    streamlines
        A vector field's key whose streamlines are drawn; None draws none.
    """

    surface: bool = True
    contours: bool = True
    outline: bool = True
    arrows: str | None = None
    streamlines: str | None = None


BOUNDARY_OPACITY = 0.7
"""How opaque a revolution draws the fluid's boundary, where its group sets no opacity."""


class MaterialLook(_Strict):
    """How a revolution draws one material, or the fluid's boundary.

    Parameters
    ----------
    opacity
        From 0, clear, to 1, opaque.
    colour
        ``#rrggbb``, drawn where the field does not map the material; None draws it grey.
    """

    opacity: FiniteFloat = 1.0
    colour: str | None = None

    @model_validator(mode="after")
    def _bounded(self) -> MaterialLook:
        if not 0.0 <= self.opacity <= 1.0:
            raise ValueError(f"An opacity is from 0 to 1: 0 ≤ opacity ≤ 1. It is {self.opacity}.")
        if self.colour is not None and _COLOUR.fullmatch(self.colour) is None:
            raise ValueError(
                f"A colour is written as # and six hexadecimal digits, as #a0a0a0. It is "
                f"{self.colour}."
            )
        return self


_COLOUR = re.compile(r"#[0-9a-fA-F]{6}")


class ExportLook(_Strict):
    """How a group is saved as a figure and as data.

    Parameters
    ----------
    figure
        The figure's format.
    width_mm
        The figure's width: a journal's single or double column.
    dpi
        A PNG's resolution.
    data
        The data's format; None takes CSV for a plot and NPZ for a map.
    """

    figure: Literal["pdf", "svg", "png"] = "pdf"
    width_mm: Literal[85, 175] = 85
    dpi: Literal[300, 600] = 300
    data: Literal["csv", "npz", "vtu"] | None = None


class MapGroup(_Strict):
    """A map of one quantity over a data entry, and how it is drawn.

    Parameters
    ----------
    data
        The id of the data entry drawn.
    view
        How two runs compared are drawn; None for any other entry. ``relative`` is their
        difference over the first's magnitude.
    colour_map
        A colour map's name; None takes the default.
    range
        The colour scale's fixed ``(low, high)`` in SI, a relative difference's as a fraction;
        None spans the values drawn.
    mesh
        Whether the mesh is drawn over the map.
    layers
        The surface, contours, outline and arrows drawn.
    scale
        How the colours are spread over the range: ``linear``, ``log`` or ``symlog``.
    materials
        How a revolution draws each material, by its name in the mesh; one not named is opaque,
        and grey where the field does not map it.
    boundary
        How a revolution draws the fluid's boundary swept about the axis.
    relative_floor
        The magnitude, in SI, under which a relative difference divides by it instead of the
        first run's value; None takes a thousandth of the largest.
    export
        How the map is saved.
    """

    id: _Id
    kind: Literal["map"] = "map"
    label: str | None = None
    data: _Id
    quantity: str = "potential"
    view: MapView | None = None
    colour_map: str | None = None
    range: tuple[FiniteFloat, FiniteFloat] | None = None
    mesh: bool = False
    layers: MapLayers = Field(default_factory=MapLayers)
    scale: MapScaleKind = "linear"
    materials: dict[str, MaterialLook] = Field(default_factory=dict)
    boundary: MaterialLook = Field(default_factory=lambda: MaterialLook(opacity=BOUNDARY_OPACITY))
    relative_floor: FiniteFloat | None = None
    export: ExportLook = Field(default_factory=ExportLook)

    @model_validator(mode="after")
    def _ordered(self) -> MapGroup:
        if self.range is not None and not self.range[0] < self.range[1]:
            low, high = self.range
            raise ValueError(f"A range runs from low to high: low < high. It is {low} to {high}.")
        if self.relative_floor is not None and not self.relative_floor > 0.0:
            floor = self.relative_floor
            raise ValueError(f"A relative floor is positive: floor > 0. It is {floor}.")
        if self.export.data == "csv":
            raise ValueError("A map's data is saved as npz or vtu. Choose one.")
        return self


class LineGroup(_Strict):
    """Quantities along a cut over a data entry.

    Parameters
    ----------
    cut
        The id of the cut sampled.
    """

    id: _Id
    kind: Literal["line"] = "line"
    label: str | None = None
    data: _Id
    cut: _Id
    quantities: list[str] = Field(default_factory=lambda: ["potential"])
    export: ExportLook = Field(default_factory=ExportLook)

    @model_validator(mode="after")
    def _plotted(self) -> LineGroup:
        if self.export.data == "vtu":
            raise ValueError(_PLOT_DATA)
        return self


class PointGroup(_Strict):
    """A quantity at probes over each point of a sweep entry.

    Parameters
    ----------
    probes
        The ids of the probes read.
    """

    id: _Id
    kind: Literal["point"] = "point"
    label: str | None = None
    data: _Id
    quantity: str = "potential"
    probes: list[_Id] = Field(default_factory=list)
    export: ExportLook = Field(default_factory=ExportLook)

    @model_validator(mode="after")
    def _plotted(self) -> PointGroup:
        if self.export.data == "vtu":
            raise ValueError(_PLOT_DATA)
        return self


class GlobalGroup(_Strict):
    """Recorded quantities over sweep, run and set entries, against the swept value.

    Parameters
    ----------
    data
        The ids of the sweep, run, set and dataset entries drawn.
    quantities
        The record keys drawn.
    residuals
        Whether each dataset's residuals against the sweeps drawn are stated under the plot.
    """

    id: _Id
    kind: Literal["global"] = "global"
    label: str | None = None
    data: list[_Id] = Field(default_factory=list)
    quantities: list[str] = Field(default_factory=lambda: ["current_A"])
    residuals: bool = True
    export: ExportLook = Field(default_factory=ExportLook)

    @model_validator(mode="after")
    def _plotted(self) -> GlobalGroup:
        if self.export.data == "vtu":
            raise ValueError(_PLOT_DATA)
        return self


class SectionGroup(_Strict):
    """Each quantity's average or integral over the pore's cross-sections, against z.

    Parameters
    ----------
    measure
        ``average`` over the section's area, or ``integral`` over it.
    current
        Whether the current through sections between the membrane's faces is drawn.
    """

    id: _Id
    kind: Literal["section"] = "section"
    label: str | None = None
    data: _Id
    quantities: list[str] = Field(default_factory=lambda: ["potential"])
    measure: Literal["average", "integral"] = "average"
    current: bool = False
    export: ExportLook = Field(default_factory=ExportLook)

    @model_validator(mode="after")
    def _plotted(self) -> SectionGroup:
        if self.export.data == "vtu":
            raise ValueError(_PLOT_DATA)
        return self


_PLOT_DATA = "A plot's data is saved as csv or npz. Only a map's is saved as vtu."


PlotGroup = Annotated[
    MapGroup | LineGroup | PointGroup | GlobalGroup | SectionGroup, Field(discriminator="kind")
]

_Group = MapGroup | LineGroup | PointGroup | GlobalGroup | SectionGroup


class ResultsFile(_Strict):
    """The results file: what the tree of results shows, and no physics."""

    schema_: str = Field(default=RESULTS_SCHEMA, alias="schema")
    data: list[DataNode] = Field(default_factory=list)
    definitions: FileDefinitions = Field(default_factory=FileDefinitions)
    probes: list[Probe] = Field(default_factory=list)
    cuts: list[Cut] = Field(default_factory=list)
    quantities: list[str] = Field(default_factory=list)
    plot_groups: list[PlotGroup] = Field(default_factory=list)
    defaults_written: bool = False
    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    @model_validator(mode="after")
    def _checked(self) -> ResultsFile:
        if self.schema_ != RESULTS_SCHEMA:
            raise ValueError(f"The schema must be {RESULTS_SCHEMA}. It is {self.schema_}.")
        for branch, ids in (
            ("data", [node.id for node in self.data]),
            ("probes", [probe.id for probe in self.probes]),
            ("cuts", [cut.id for cut in self.cuts]),
            ("plot_groups", [group.id for group in self.plot_groups]),
        ):
            _unique(branch, ids)
        nodes = {node.id: node for node in self.data}
        for node in self.data:
            for path in _paths(node):
                _relative(path)
            if isinstance(node, RevolutionNode) and not isinstance(nodes.get(node.of), RunNode):
                raise ValueError(
                    f"The revolution {node.id} turns {node.of}, which is no run entry."
                )
        probes = {probe.id for probe in self.probes}
        cuts = {cut.id for cut in self.cuts}
        for group in self.plot_groups:
            _check_group(group, nodes, probes, cuts)
        return self


def _check_group(
    group: _Group, nodes: Mapping[str, _Node], probes: set[str], cuts: set[str]
) -> None:
    if isinstance(group, GlobalGroup):
        for entry in group.data:
            if not isinstance(nodes.get(entry), RunNode | SweepNode | SetNode | DatasetNode):
                raise ValueError(
                    f"The plot group {group.id} draws {entry}, which is no run, sweep, set or "
                    "dataset entry."
                )
        return
    drawn = nodes.get(group.data)
    if drawn is None:
        raise ValueError(f"The plot group {group.id} draws {group.data}, which is no entry.")
    if isinstance(drawn, DatasetNode):
        raise ValueError(
            f"The plot group {group.id} draws the measured file {group.data}. Only a global "
            "group draws one."
        )
    if isinstance(group, SectionGroup) and isinstance(drawn, RevolutionNode):
        raise ValueError(
            f"The plot group {group.id} reads sections of {group.data}, a revolution. Draw its "
            "run entry instead."
        )
    if isinstance(group, MapGroup) and isinstance(drawn, SetNode):
        raise ValueError(
            f"The plot group {group.id} maps the set {group.data}. A map draws one run, a sweep "
            "or two runs compared."
        )
    if isinstance(group, LineGroup) and group.cut not in cuts:
        raise ValueError(f"The plot group {group.id} reads {group.cut}, which is no cut.")
    if isinstance(group, PointGroup):
        if not isinstance(drawn, SweepNode):
            raise ValueError(
                f"The plot group {group.id} reads each point of {group.data}, which is "
                "no sweep entry."
            )
        lost = [probe for probe in group.probes if probe not in probes]
        if lost:
            named = " and ".join(lost)
            raise ValueError(
                f"The plot group {group.id} reads the probe {named}, which the file lacks."
            )
    if not isinstance(group, MapGroup):
        return
    compared = isinstance(drawn, ComparisonNode)
    if compared and group.view is None:
        raise ValueError(
            f"The plot group {group.id} draws two runs compared. Set its view: "
            "mirrored, side_by_side, difference or relative."
        )
    if not compared and group.view is not None:
        raise ValueError(f"The plot group {group.id} draws no comparison. Its view must be null.")


def _unique(branch: str, ids: Iterable[str]) -> None:
    twice = [name for name, count in Counter(ids).items() if count > 1]
    if twice:
        raise ValueError(f"An id is used once in {branch}. {' and '.join(twice)} is used twice.")


def _paths(node: _Node) -> tuple[str, ...]:
    if isinstance(node, RunNode):
        return () if node.run is None else (node.run,)
    if isinstance(node, SweepNode):
        return (node.sweep,)
    if isinstance(node, ComparisonNode):
        return node.runs
    if isinstance(node, SetNode):
        return tuple(node.runs)
    if isinstance(node, DatasetNode):
        return (node.file,)
    return ()


def _relative(path: str) -> None:
    # Read as a Windows path, which parts at either slash, so one file is checked alike on both.
    windows = PureWindowsPath(path)
    if windows.anchor or ".." in windows.parts:
        raise ValueError(f"A folder is named relative to the project. {path} is not.")


def _parsed(raw: object, path: Path) -> ResultsFile:
    if not isinstance(raw, Mapping):
        raise ResultsFormatError("A results file must be a YAML mapping.", file=str(path))
    if raw.get("schema") != RESULTS_SCHEMA:
        raise ResultsFormatError(
            f"The schema must be {RESULTS_SCHEMA}. It is {raw.get('schema')}.", file=str(path)
        )
    try:
        return ResultsFile.model_validate(raw)
    except ValidationError as error:
        first = error.errors()[0]
        where = ".".join(str(part) for part in first["loc"])
        message = said(first)
        raise ResultsFormatError(
            f"{where}: {message}" if where else message, file=str(path)
        ) from None


def read_results(folder: str | Path) -> ResultsFile | None:
    """Read the results file of a project folder; None where it holds none.

    Raises
    ------
    ResultsFormatError
        If the file is no YAML mapping or is not a results file of this release.
    """
    path = Path(folder) / RESULTS_FILENAME
    if not path.is_file():
        return None
    try:
        raw = load_yaml(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as error:
        raise ResultsFormatError(
            f"The file cannot be read as YAML: {error}", file=str(path)
        ) from None
    return _parsed(raw, path)


def write_results(folder: str | Path, results: ResultsFile) -> Path:
    """Write the results file of a project folder atomically once it reads back; return its path.

    Raises
    ------
    ResultsFormatError
        If the text written does not read back as ``results``.
    """
    target = Path(folder) / RESULTS_FILENAME
    text = yaml.safe_dump(results.model_dump(by_alias=True, mode="json"), sort_keys=False)
    if _parsed(yaml.safe_load(text), target) != results:
        raise ResultsFormatError("The file does not read back as written.", file=str(target))
    target.parent.mkdir(parents=True, exist_ok=True)
    atomic_write_bytes(target, text.encode("utf-8"))
    return target
