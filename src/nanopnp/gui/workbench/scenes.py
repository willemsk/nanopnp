"""The scenes the shared views draw: what a read hands the map, plot, molecule and equations.

Each builder returns what the page's ``web/src/scenes.d.ts`` declares, the plugin interface's
version 0: a map's scene as :class:`~nanopnp.gui.workbench.interface.Arrays`, the others as JSON.
Every number the page shows as text is written here, in the user's :class:`Look`.
"""

from __future__ import annotations

import math
import numbers
import re
import threading
import weakref
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING, Annotated, Any, Literal, cast

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from nanopnp.core.errors import InvalidValueError
from nanopnp.core.quantities import DISPLAY
from nanopnp.core.quantities import quantity as catalogue_quantity
from nanopnp.gui.geometry import lookup_table
from nanopnp.gui.web.analysis import dark_palette, field_title, map_palette
from nanopnp.gui.web.chart import Axis, Band, Chart, Panel, Rule, Series
from nanopnp.gui.web.plane import MARGIN
from nanopnp.gui.workbench.forms import Action
from nanopnp.gui.workbench.interface import Arrays, Look
from nanopnp.io.case import said
from nanopnp.io.results import MaterialLook
from nanopnp.plot.data import (
    CENTRED_KINDS,
    MAP_PERCENTILE,
    SCALE_KINDS,
    MapScale,
    ScaleKind,
    cell_materials,
    difference_grid,
    fluid_outline_nm,
    grid_contours,
    in_window,
    map_scale,
    pore_window,
)
from nanopnp.plot.data import revolved as revolved_field
from nanopnp.post.fields import (
    field_difference_at,
    field_values,
    subdivided,
)

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.gui.geometry import ImageModel
    from nanopnp.gui.web.plane import Plane
    from nanopnp.physics.terms import Written
    from nanopnp.plot.data import MeshElements
    from nanopnp.post.fields import FieldDifference, SolutionFields, Window

__all__ = [
    "AXES",
    "BOUNDARY",
    "CONTOUR_LEVELS",
    "LINEAR_ONLY",
    "Axis",
    "Band",
    "Bar",
    "BarColours",
    "Cell",
    "CellsLayer",
    "Chart",
    "Chooser",
    "ChooserChoice",
    "Contours",
    "CutMark",
    "EquationBlock",
    "EquationTerm",
    "EquationsScene",
    "Grid",
    "GridContours",
    "GridLayer",
    "HandleMark",
    "Hovered",
    "Label",
    "LabelsLayer",
    "LinesLayer",
    "MapHead",
    "MarkTool",
    "Marks",
    "MoleculeBar",
    "MoleculeDrop",
    "MoleculeKey",
    "MoleculeScene",
    "MoleculeSwitch",
    "MoleculeWrites",
    "Panel",
    "PickWrites",
    "Place",
    "PlotScene",
    "PointsLayer",
    "ProbeMark",
    "RegionsLayer",
    "RevolvedHead",
    "RevolvedPart",
    "Rule",
    "SceneCommand",
    "SentenceList",
    "SentenceTable",
    "Series",
    "SurfaceLayer",
    "TableScene",
    "TableWrites",
    "TermOffer",
    "Tick",
    "Vertices",
    "Writes",
    "chooser",
    "colours_of",
    "difference",
    "difference_at",
    "display_of",
    "equations",
    "field",
    "from_plane",
    "grid_of",
    "hovered",
    "marks",
    "mirrored",
    "molecule",
    "plot",
    "revolved",
    "table",
]

AXES = ("r (nm)", "z (nm)")
"""The axes' titles of a map of the (r, z) plane."""

CONTOUR_LEVELS = 12
"""How many contour lines a field's map draws, at the middles of as many equal bands of its bar."""

TICK_STEPS = 6
"""The most steps between the numbered ticks of a linear bar."""

LINEAR_ONLY = "No value is above zero: the colours are linear."

PERCENT = 100.0
"""A fraction in percent."""

RELATIVE_PERCENTILE = 99.0
"""The percentile of a relative difference's sizes its diverging bar spans, untyped."""

RELATIVE_NONE = "The first run's field is zero everywhere here: no relative difference is drawn."
"""The note of a map whose bar was asked for a log scale and holds no value above zero."""

_HEX = re.compile(r"#[0-9a-fA-F]{6}")
_NM = DISPLAY["length"].per_SI


class _Head(BaseModel):
    # A number that is not finite is the read's failure, not a value the page draws.
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False, frozen=True)


class Tick(_Head):
    """A tick of a colour bar: where it stands in the bar's coordinate, and its value's text."""

    at: float
    text: str


class Bar(_Head):
    """A colour bar: its quantity, its ends and their texts, its scale and its two tables' arrays.

    ``low`` and ``high`` are values, ``low`` the lesser; ``span`` is their coordinate on the bar's
    ``scale``, the ends its tables span, and each of ``ticks`` stands at a coordinate. ``scales``
    are the scales the bar offers.
    ``clipped_ends`` says, low end then high, whether values beyond that end take its colour, the
    end's text marked; ``clipped`` whether either does.
    ``reversed`` is a range typed from the greater end: its tables run from the colour map's last
    colour to its first, so that *Colours from* is the greater end's.
    """

    quantity: str
    unit: str
    low: float
    high: float
    low_text: str
    high_text: str
    clipped: bool
    clipped_ends: tuple[bool, bool]
    scale: ScaleKind = "linear"
    scales: tuple[ScaleKind, ...] = SCALE_KINDS
    span: tuple[float, float]
    ticks: list[Tick] = Field(default_factory=list)
    reversed: bool = False
    light: str
    dark: str


@dataclass(frozen=True)
class BarColours:
    """The colours a user chose for a bar: its colour map, scale, ends and symmetric log's width.

    Each is the scene's own where None, and the scale linear unless the caller has another.
    ``unit`` is the unit the ends and the width were typed in, where the read names it: "" for a
    bar with none.
    """

    palette: str | None = None
    kind: ScaleKind | None = None
    low: float | None = None
    high: float | None = None
    width: float | None = None
    unit: str | None = None

    def within(self, unit: str) -> BarColours:
        """Return the colours for a bar in ``unit``: a range typed in another unit is dropped."""
        if self.unit is None or self.unit == unit:
            return self
        return replace(self, low=None, high=None, width=None)

    @property
    def scale(self) -> ScaleKind:
        """The scale the bar is drawn on."""
        return self.kind or "linear"

    @property
    def typed(self) -> tuple[float, float] | None:
        """The typed ends, the lesser first, None where the ends are the scene's own."""
        if self.low is None or self.high is None:
            return None
        return min(self.low, self.high), max(self.low, self.high)

    @property
    def reversed(self) -> bool:
        """Whether *Colours from* was typed above *Colours to*, which reverses the colour map."""
        return self.low is not None and self.high is not None and self.low > self.high


class Contours(_Head):
    """A field's contour lines: each level in the display unit, and its text."""

    levels: list[float]
    texts: list[str]


class GridContours(Contours):
    """A grid's contour lines, which ``lines`` names the array of: segments, two points each."""

    lines: str


class Label(_Head):
    """A label at a point of the plane, in nm.

    ``outline`` names the array of the segments that bound the domain it names, each two points in
    turn, by which the map names the part in view once the point is out of it, and hides the name
    where no part is; a label with none is hidden while its point is out of view.
    """

    text: str
    at_nm: tuple[float, float]
    outline: str | None = None


class _Layer(_Head):
    id: str
    title: str
    shown: bool = True


class SurfaceLayer(_Layer):
    """A field's nodal values on linear triangles, with its contour lines."""

    kind: Literal["surface"] = "surface"
    points: str
    triangles: str
    values: str
    bar: str
    contours: Contours


class CellsLayer(_Layer):
    """One value per triangle, by a bar's table or, as a category, by ``palette``'s colours.

    ``focus`` and ``outlined`` each name an array of triangles' indices: the triangles ``focus``
    holds keep their colours and the rest recede in grey, as a picked material's do; those
    ``outlined`` holds stand edged over the rest, washed by the canvas, as a quality band's do.
    """

    kind: Literal["cells"] = "cells"
    points: str
    triangles: str
    values: str
    bar: str | None = None
    palette: list[str] | None = None
    legend: list[str] | None = None
    focus: str | None = None
    outlined: str | None = None
    edges: bool = True


class GridLayer(_Layer):
    """One value per quad of a grid: ``r`` and ``z`` its edges, ``values`` a row per z.

    Its contour lines, where it has any, are drawn over it.
    """

    kind: Literal["grid"] = "grid"
    r: str
    z: str
    values: str
    bar: str
    contours: GridContours | None = None


class LinesLayer(_Layer):
    """A polyline, or with ``segments`` each pair of points a segment of its own.

    It is drawn in ``colour``, ``#rrggbb``, where given, and in its role's colour otherwise;
    ``keyed`` names it by its title, in that colour, in the map's key. ``pick`` names it to a
    pick: a click near it, or the keys, write the marks' ``pick`` with it. ``label`` is written on
    a level line, one across the map at one z, over its right end: its height, which the key leaves
    out. It is served only where given.
    """

    kind: Literal["lines"] = "lines"
    points: str
    segments: bool = False
    role: str
    colour: str | None = None
    keyed: bool = False
    pick: str | None = None
    label: str | None = Field(default=None, exclude_if=lambda given: given is None)


class RegionsLayer(_Layer):
    """A region's rings, each an outline or a hole; ``pick`` names it to a pick.

    Where ``fill``, ``#rrggbb``, is given, the region is filled in it under its rings and named
    in the map's key: ``points`` and ``triangles`` are the triangles of its area, even-odd.
    ``also`` are the names of its parts, each a row of the key in the same colour.
    """

    kind: Literal["regions"] = "regions"
    rings: list[str]
    role: str
    pick: str | None = None
    fill: str | None = None
    also: list[str] = Field(default_factory=list)
    points: str | None = None
    triangles: str | None = None


class PointsLayer(_Layer):
    """Points, each in its colour where ``colours`` is given."""

    kind: Literal["points"] = "points"
    points: str
    role: str
    colours: list[str] | None = None


class LabelsLayer(_Layer):
    """Labels at points of the plane."""

    kind: Literal["labels"] = "labels"
    labels: list[Label]


Layer = Annotated[
    SurfaceLayer | CellsLayer | GridLayer | LinesLayer | RegionsLayer | PointsLayer | LabelsLayer,
    Field(discriminator="kind"),
]


class ChooserChoice(_Head):
    """One choice of a chooser: the value written and its label."""

    value: str
    label: str


class Chooser(_Head):
    """A choice a view's strip draws, as the run a plot group draws or the point of its sweep.

    A choice made is sent to the write ``write``, ``<plugin>/<name>``, as ``context`` with ``key``
    set to the value chosen. Where ``checked`` is given, the chooser is a set of checks, each
    choice in it checked, and a choice pressed is sent to toggle it.
    """

    id: str
    label: str
    value: str
    choices: list[ChooserChoice]
    write: str
    context: dict[str, Any]
    key: str
    checked: list[str] | None = None


class SceneCommand(_Head):
    """A command of the workbench a view's strip draws as an icon alone, as a plot group's Python.

    The strip runs ``command``, ``<plugin>:<verb>``, with ``args`` as the icon is pressed, and its
    readout says a refusal. ``icon`` names one of the strip's own: ``python``, a code sign, or
    ``notebook``, a notebook and pen; ``label`` names the button and, with ``hint``, its tooltip.
    """

    id: str
    label: str
    icon: Literal["python", "notebook"]
    command: str
    args: dict[str, Any] = Field(default_factory=dict)
    hint: str | None = None


class Place(_Head):
    """A place the map's strip lists under *Zoom to*: choosing it fits the camera to its window.

    ``window_nm`` is ``[r_low, r_high, z_low, z_high]`` in nm, placed by the server.
    """

    id: str
    label: str
    window_nm: tuple[float, float, float, float]


class MapHead(_Head):
    """The head of a map's scene; its strings name the read's arrays.

    ``stale`` says what makes the results drawn out of date, over the map; None where nothing
    does, as in a plot's, a table's and a revolution's scene. ``next`` is the button drawn under
    the first note where a stage is not built, which leads to what builds it.
    """

    title: str
    axes: tuple[str, str]
    window_nm: tuple[float, float, float, float]
    layers: list[Layer]
    bars: dict[str, Bar]
    marks: str | None = None
    values: str | None = None
    topics: list[str]
    notes: list[str]
    choosers: list[Chooser] = Field(default_factory=list)
    commands: list[SceneCommand] = Field(default_factory=list)
    stale: str | None = None
    places: list[Place] = Field(default_factory=list)
    next: Action | None = None


class Hovered(_Head):
    """A map's ``values`` read's answer: the value at a point in the display unit, and its text.

    The value is None where the point holds none.
    """

    value: float | None
    text: str


class ProbeMark(_Head):
    """A probe and the server's value there in the display unit.

    The value is None outside the field, or where the probe reads another quantity than the
    map's, which its text names.
    """

    r_nm: float
    z_nm: float
    value: float | None
    text: str


class CutMark(_Head):
    """A cut: the line at ``axis`` = ``at_nm``.

    ``mirrored``, it stands at minus ``at_nm`` too, on the other half of a map that draws two runs.
    """

    id: str
    axis: Literal["r", "z"]
    at_nm: float
    text: str
    mirrored: bool = False


class Vertices(_Head):
    """An outline's vertices in nm, in their order along it.

    ``closed`` joins the last to the first. ``layer`` names the scene's layer that draws the
    outline: the map hides it while a vertex is dragged and draws the outline's edges from the
    marks, following the pointer, until the scene is read again. ``chosen`` is the index of the
    vertex the server holds chosen; None leaves the choice to the page. ``selected`` are the
    indices of the vertices the server holds selected, the chosen one among them, which the map
    draws after the rest.
    """

    points: list[tuple[float, float]]
    closed: bool = True
    layer: str | None = None
    chosen: int | None = None
    selected: list[int] = Field(default_factory=list)


class HandleMark(_Head):
    """A handle: the segment at ``axis`` = ``at_nm`` over ``span_nm`` of the other axis.

    It moves along its axis alone, and ``text`` says its label and position. A ``relative`` grip's
    value counts from its drawn place, as the membrane's centre in the region's own frame: the map
    sends each arrow key's step from there, not from the step before.
    """

    id: str
    label: str
    axis: Literal["r", "z"]
    at_nm: float
    span_nm: tuple[float, float]
    text: str
    relative: bool = False


class MarkTool(_Head):
    """A tool of the map's marks, which the map's strip draws as an icon alone after *Move*.

    A press sends the write ``tool`` with ``id``; where ``clipboard`` is set, the press reads the
    clipboard's text and sends the write ``paste`` with it instead. ``icon`` names one of the
    map's own icons, ``label`` names the button in its tooltip and to assistive technology, and
    ``held`` says why the tool cannot act, None where it can.
    """

    id: str
    label: str
    icon: Literal[
        "vertex-insert",
        "vertex-delete",
        "select-all",
        "smooth",
        "snap-contour",
        "align-r",
        "align-z",
        "paste",
        "undo",
        "redo",
    ]
    held: str | None = None
    clipboard: bool = False


class Writes(_Head):
    """The writes, ``<plugin>/<name>``, that place a probe, move a mark, pick and clear.

    ``choose``, ``insert`` and ``remove`` choose a vertex, insert one at the midpoint of an edge
    and remove one: the map's keys and its double click send them. ``select`` selects vertices,
    ``shift`` moves the selected ones together, ``tool`` presses a tool of the marks and
    ``paste`` places rows of pasted text over the selected run.
    """

    probe: str | None = None
    cut: str | None = None
    vertex: str | None = None
    handle: str | None = None
    pick: str | None = None
    clear: str | None = None
    choose: str | None = None
    insert: str | None = None
    remove: str | None = None
    select: str | None = None
    shift: str | None = None
    tool: str | None = None
    paste: str | None = None


class Marks(_Head):
    """A map's probes, cuts, outline's vertices and handles, their writes and their context.

    ``context`` holds the values the map sends back with each write, as the project's folder and
    the model the map shows, so that a write can tell which of them it acts on.
    """

    probes: list[ProbeMark]
    cuts: list[CutMark]
    vertices: Vertices | None = None
    handles: list[HandleMark] = Field(default_factory=list)
    tools: list[MarkTool] = Field(default_factory=list)
    writes: Writes
    topics: list[str] = Field(default_factory=list)
    context: dict[str, str] = Field(default_factory=dict)


class Cell(_Head):
    """One cell of a table: its value, and the server's text of it."""

    value: float | None
    text: str


class PlotScene(BaseModel):
    """A plot's scene: the chart's JSON, its topics, the cut it follows, its table and its picks.

    ``picks`` gives, by a series' id, each point's key, None for a point that picks nothing; a
    point clicked is sent to ``writes.pick`` with ``context`` and its key. ``pace_ms`` is the
    least time between two reads that the topics ask for. ``next`` is the button drawn under the
    notes where the plot draws nothing, which leads to what is missing.
    """

    model_config = ConfigDict(extra="allow", allow_inf_nan=False, frozen=True)

    topics: list[str]
    follows: dict[str, str] | None
    table: dict[str, Any]
    picks: dict[str, list[str | None]] | None = None
    writes: PickWrites = Field(default_factory=lambda: PickWrites())
    context: dict[str, str] = Field(default_factory=dict)
    choosers: list[Chooser] = Field(default_factory=list)
    commands: list[SceneCommand] = Field(default_factory=list)
    stale: str | None = None
    pace_ms: int | None = Field(default=None, gt=0)
    next: Action | None = None


class MoleculeBar(_Head):
    """The bar under a molecule: its title, its ends' texts and its colours from low to high."""

    title: str
    low: str
    high: str
    stops: list[str]


class PickWrites(_Head):
    """The write, ``<plugin>/<name>``, that a residue or a row picked is sent to."""

    pick: str | None = None


class TableWrites(PickWrites):
    """The writes of a table: a row picked or opened, a cell's text typed, and text pasted."""

    edit: str | None = None
    paste: str | None = None
    fold: str | None = None


class MoleculeSwitch(_Head):
    """A toggle button of the molecule's strip: its id, its label and whether it is pressed.

    ``icon`` names one of the strip's own, ``subunit``, a wedge of a ring, or ``clip``, a pair of
    scissors, beside which the label names the button in its tooltip and to assistive technology.
    A switch that names none is drawn as its label.
    """

    id: str
    label: str
    on: bool
    icon: str | None = None


class MoleculeKey(_Head):
    """One entry of the key beside a molecule's bar: its text in its colour, ``#rrggbb``."""

    text: str
    colour: str


class MoleculeWrites(PickWrites):
    """The writes of a molecule: a residue picked, and a switch pressed, ``{id, on}``."""

    switch: str | None = None


class MoleculeDrop(_Head):
    """Where a file dropped on an empty molecule is sent: the write, its values and the suffixes.

    The view sends the file as the part ``file`` of a multipart write, beside ``context``.
    """

    write: str
    context: dict[str, str]
    accepts: list[str]


class MoleculeScene(_Head):
    """A molecule's MolViewSpec document, its files' addresses, background, picks and bar.

    ``background`` is ``#rrggbb`` or ``theme``, the page's plot canvas. ``picked`` holds the
    residues drawn selected, each ``<chain>:<number><insertion code>``. ``switches`` are toggle
    buttons of the molecule's strip, and ``keys`` a key beside the bar. The view keeps its camera
    while ``framing`` and the document's ``camera`` node are unchanged; ``axis`` holds the
    structure's ends along z in Å, cis the high; ``empty`` is the sentence shown in place of the
    canvas where there is no structure, ``next`` the button under it, which leads to what is
    missing, and ``drop`` where a file dropped on it is sent.
    """

    document: dict[str, Any]
    files: dict[str, str]
    background: str
    topics: list[str]
    picked: list[str] = Field(default_factory=list)
    bar: MoleculeBar | None = None
    switches: list[MoleculeSwitch] | None = None
    keys: list[MoleculeKey] | None = None
    writes: MoleculeWrites = Field(default_factory=MoleculeWrites)
    context: dict[str, str] = Field(default_factory=dict)
    framing: str | None = None
    axis: tuple[float, float] | None = None
    empty: str | None = None
    next: Action | None = None
    drop: MoleculeDrop | None = None


class TermWrite(_Head):
    """What pressing a term's chip sends the scene's write, beside the scene's context."""

    field: str
    value: bool | list[str] | None


class TermLead(_Head):
    """The field that pressing a term's chip leads to: its item, its case path and its label."""

    item: str
    field: str
    label: str = ""


class TermSwitch(_Head):
    """What a chip that sets a switch of the case says of the switch, as a form's field would.

    Parameters
    ----------
    field
        The switch's case path, which a link to the field focuses the chip by.
    changed
        ``value`` where it is away from its default, ``override`` where it overrides a model's.
    resets
        Whether the chip offers a reset, sent to the scene's write as ``reset`` of ``field``.
    help
        What the switch does, in a sentence or two.
    notes
        Sentences in sight under the chips: why the value is refused, or what gives another.
    tone
        ``blocks`` or ``preview`` where the value is refused, as a form's field has it.
    """

    field: str
    on: bool
    changed: Literal["value", "override"] | None = None
    resets: bool = False
    help: str | None = None
    notes: list[str] = Field(default_factory=list)
    tone: Literal["blocks", "preview"] | None = None


class EquationTerm(_Head):
    """One term's chip: whether the term is in force, why not, and what a press does.

    Parameters
    ----------
    state
        ``"on"`` or ``"off"``; ``"fixed"`` for a term that nothing switches, whose place says
        whether it is in force.
    why
        Why the term is out of force or fixed; None while it is on.
    verified
        Whether an analytic case verifies the term.
    mark
        The place of the term in its block's marked equation; None for the block's own term, and
        for a term with no place there.
    write
        What a press sends, or None where it sends nothing.
    leads
        The field a press leads to, or None.
    switch
        The switch that the chip sets, for a term with one of its own; None for any other.
    """

    name: str
    state: Literal["on", "off", "fixed"]
    why: str | None = None
    verified: bool = True
    mark: int | None = None
    write: TermWrite | None = None
    leads: TermLead | None = None
    switch: TermSwitch | None = None


class TermOffer(_Head):
    """A term that is not in the model as solved, as the column of terms to add shows it.

    Parameters
    ----------
    latex
        The equation the term writes, or the part it adds to another.
    goes
        A sentence that names the equations the term adds to; empty where the model has none of
        them, which the term's reason says.
    package
        ``nanopnp``, or the name and the version of the package that registered the term.
    drops
        Whether the button takes the term off the model's list, which names it though the model
        cannot solve it, in place of adding it.
    """

    term: EquationTerm
    latex: str
    goes: str
    package: str
    drops: bool = False


class TermWrites(_Head):
    """The write, ``<plugin>/<name>``, that a chip pressed is sent to."""

    set: str | None = None


class EquationBlock(_Head):
    """One equation's LaTeX, the symbols it defines and the notes under it.

    It names no clause and no verifying case: the specification's identifiers mean nothing to a
    user, and the documentation's reference lists them. ``unverified`` names the block's terms,
    its own and the parts joined to it, that no analytic case verifies; the view marks the block
    *Unverified* where it names any. ``terms`` holds the chips of the block's terms, its own first,
    and ``marked`` the equation with the place of each joined part marked by its chip's ``mark``.
    ``switches`` holds the chips of the switches set at the equation that are no single term's of
    it. An equation that the model does not solve has an empty ``latex``, and a note that says why.
    """

    id: str
    title: str
    latex: str
    defines: list[str]
    notes: list[str]
    unverified: list[str] = Field(default_factory=list)
    marked: str = ""
    terms: list[EquationTerm] = Field(default_factory=list)
    switches: list[EquationTerm] = Field(default_factory=list)


class SentenceList(_Head):
    """A titled list of sentences, each with its mathematics between ``$`` signs."""

    title: str
    items: list[str]


class SentenceTable(_Head):
    """A titled table whose cells are sentences, each with its mathematics between ``$`` signs."""

    id: str
    title: str
    columns: list[str]
    rows: list[list[str]]


class EquationsScene(_Head):
    """The equations' blocks, the terms that can be added, then the lists and tables.

    ``offers`` holds the terms not in force, the model's own and those that installed packages
    register. A chip pressed is sent to ``writes.set`` with ``context`` and what the chip writes.
    """

    blocks: list[EquationBlock]
    topics: list[str]
    lists: list[SentenceList] = Field(default_factory=list)
    tables: list[SentenceTable] = Field(default_factory=list)
    offers: list[TermOffer] = Field(default_factory=list)
    writes: TermWrites = Field(default_factory=TermWrites)
    context: dict[str, str] = Field(default_factory=dict)


class TableScene(_Head):
    """A table alone: its title, its columns' heads, its rows of sentences and its notes.

    ``keys`` gives each row's key, None for a row that picks nothing; ``picked`` the keys drawn
    picked; ``filter`` puts a box over the rows whose words keep the rows that hold each.
    ``groups`` gives each row's group, None for a row in none: a header row stands over the first
    row of each run of a group, and a row's head that starts with its group and a dot shows the
    rest. ``tips`` gives each row's head a tooltip, None for none. ``values`` gives each row's
    cells' numbers, None for a cell that holds none: a column holding one sorts by them.
    ``edits`` gives each row's cells the field each edits, None for a cell drawn as text: the text
    typed in one is sent to ``writes.edit`` with ``context``, the row's key and the field.
    ``outdated`` gives each row the column whose cell ends in *, out of date*, None for a row
    current: the view draws those words as ↻, the row's tip its tooltip.
    ``levels`` gives each row's level, 1 for a row under the nearest row of level 0 before it.
    ``opens`` gives whether a row's own rows are shown, None for a row with no button: its button
    sends ``writes.fold`` the ``context``, the row's key and ``open``. ``pace_ms`` is the least
    time between two reads that the topics ask for. ``fit`` shares the view's width among the
    columns, so that all stand in sight, a longer text cut with an ellipsis. ``next`` is the
    button drawn under the first note where the table has no row, which leads to what is missing.
    """

    title: str
    columns: list[str]
    rows: list[list[str]]
    notes: list[str]
    topics: list[str]
    keys: list[str | None] | None = None
    picked: list[str] = Field(default_factory=list)
    filter: bool = False
    writes: TableWrites = Field(default_factory=TableWrites)
    context: dict[str, str] = Field(default_factory=dict)
    groups: list[str | None] | None = None
    tips: list[str | None] | None = None
    values: list[list[float | None]] | None = None
    edits: list[list[str | None]] | None = None
    outdated: list[int | None] | None = None
    levels: list[Literal[0, 1]] | None = None
    opens: list[bool | None] | None = None
    pace_ms: int | None = Field(default=None, gt=0)
    fit: bool = False
    stale: str | None = None
    next: Action | None = None


@dataclass(frozen=True)
class Grid:
    """A picture's values on a grid, for the plane's ``image`` layer of the same id.

    Parameters
    ----------
    r_nm, z_nm
        The quads' edges, one more than the values along each axis.
    values
        ``[nz, nr]`` in the bar's unit; NaN drawn clear.
    palette
        The light theme's colour map, and ``dark`` the dark theme's; the light one where absent.
    """

    r_nm: np.ndarray
    z_nm: np.ndarray
    values: np.ndarray
    palette: str = "viridis"
    dark: str | None = None

    def at(self, r_nm: float, z_nm: float) -> float | None:
        """Return the value of the quad that holds ``(r_nm, z_nm)``; None outside or where NaN."""
        import numpy as np

        r_edges = np.asarray(self.r_nm, dtype=np.float64)
        z_edges = np.asarray(self.z_nm, dtype=np.float64)
        if not (r_edges[0] <= r_nm <= r_edges[-1] and z_edges[0] <= z_nm <= z_edges[-1]):
            return None
        # The far edge belongs to the last quad.
        i = min(int(np.searchsorted(r_edges, r_nm, side="right")) - 1, len(r_edges) - 2)
        k = min(int(np.searchsorted(z_edges, z_nm, side="right")) - 1, len(z_edges) - 2)
        value = float(np.asarray(self.values)[k, i])
        return value if math.isfinite(value) else None


def grid_of(image: ImageModel, *, dark: str | None = None) -> Grid:
    """Return a picture's values as the grid its ``image`` layer is drawn from.

    The picture's nodes are its pixels' centres, so each edge lies half a spacing from them, and
    the grid spans the picture's ``extent_nm``. ``dark`` names the dark theme's colour map.
    """
    import numpy as np

    dr, dz = image.spacing_nm
    r_nm = np.asarray(image.x_nm, dtype=np.float64)
    z_nm = np.asarray(image.z_nm, dtype=np.float64)
    return Grid(
        r_nm=np.append(r_nm - 0.5 * dr, r_nm[-1] + 0.5 * dr),
        z_nm=np.append(z_nm - 0.5 * dz, z_nm[-1] + 0.5 * dz),
        values=np.asarray(image.values, dtype=np.float64),
        palette=image.palette,
        dark=dark,
    )


def _checked[T: BaseModel](model: type[T], **values: object) -> T:
    try:
        return model(**values)
    except ValidationError as error:
        first = error.errors()[0]
        where = ".".join(str(part) for part in first["loc"])
        raise InvalidValueError(f"The scene's {where or 'head'}: {said(first)}") from None


def _pairs(points: Any) -> np.ndarray:  # noqa: ANN401 - any array-like of (r, z) pairs
    import numpy as np

    found = np.asarray(points, dtype=np.float64).reshape(-1, 2)
    return np.ascontiguousarray(found, dtype=np.float32)


def chooser(
    ident: str,
    label: str,
    value: str,
    choices: Sequence[tuple[str, str]],
    *,
    write: str,
    context: Mapping[str, Any],
    key: str,
    checked: Sequence[str] | None = None,
) -> dict[str, Any]:
    """Return a chooser a view's strip draws: ``choices`` are ``(value, label)`` pairs.

    A choice made is sent to ``write`` as ``context`` with ``key`` set to its value. With
    ``checked``, the values checked, the chooser is a set of checks, each pressed to toggle it.
    """
    return _checked(
        Chooser,
        id=ident,
        label=label,
        value=value,
        choices=[ChooserChoice(value=v, label=w) for v, w in choices],
        write=write,
        context=dict(context),
        key=key,
        checked=None if checked is None else list(checked),
    ).model_dump(mode="json")


def display_of(quantity: str, look: Look) -> tuple[str, float]:
    """Return the unit a quantity is shown in, "" for none, and the factor from its SI values."""
    return look.display(catalogue_quantity(quantity).unit)


def _number(bar: str, part: str, value: str) -> float:
    words = {"low": "Colours from", "high": "Colours to", "width": "Linear within ±"}[part]
    try:
        number = float(value)
    except ValueError:
        number = math.nan
    if not math.isfinite(number):
        raise InvalidValueError(f"The colour bar {bar}'s {words} is a finite number, not {value}.")
    return number


def colours_of(parameters: Mapping[str, object]) -> dict[str, BarColours]:
    """Return the colours a map's read was asked for, by bar: ``<bar>.palette``, ``.scale``, ...

    ``<bar>.low`` and ``<bar>.high`` are given together or not at all, and ``<bar>.width`` is a
    symmetric log's linear width, each typed in ``<bar>.unit`` and left out where the bar's unit is
    another; an empty parameter is the scene's own. Other parameters are not a bar's and are left
    alone.
    """
    given: dict[str, dict[str, str]] = {}
    for key, value in parameters.items():
        bar, dot, part = str(key).rpartition(".")
        named = dot and bar and part in ("palette", "scale", "low", "high", "width", "unit")
        # An empty unit is a bar's with none: a range typed there says nothing in another unit.
        if named and value is not None and (str(value) != "" or part == "unit"):
            given.setdefault(bar, {})[part] = str(value)
    found: dict[str, BarColours] = {}
    for bar, parts in given.items():
        kind = parts.get("scale")
        if kind is not None and kind not in SCALE_KINDS:
            raise InvalidValueError(
                f"The colour bar {bar}'s scale is linear, log or symlog, not {kind}."
            )
        if ("low" in parts) != ("high" in parts):
            raise InvalidValueError(
                f"The colour bar {bar} takes Colours from and Colours to together: give both."
            )
        numbers = {
            part: _number(bar, part, parts[part])
            for part in ("low", "high", "width")
            if part in parts
        }
        found[bar] = BarColours(
            palette=parts.get("palette"),
            kind=kind,
            low=numbers.get("low"),
            high=numbers.get("high"),
            width=numbers.get("width"),
            unit=parts.get("unit"),
        )
    return found


def hovered(value: float | None, text: str) -> dict[str, Any]:
    """Return a ``values`` read's answer: the value at the point, None for none, and its text."""
    number = None if value is None or not math.isfinite(value) else float(value)
    return _checked(Hovered, value=number, text=text).model_dump(mode="json")


def _bar(  # noqa: PLR0913 - each part of the bar is a keyword of its own
    name: str,
    quantity: str,
    unit: str,
    scale: MapScale,
    *,
    clipped: tuple[bool, bool],
    tables: tuple[np.ndarray, np.ndarray],
    look: Look,
    arrays: dict[str, Any],
    reversed_: bool = False,
    scales: tuple[ScaleKind, ...] = SCALE_KINDS,
) -> Bar:
    # A range typed from its greater end runs the colour map from its last colour.
    light, dark = (table[::-1].copy() for table in tables) if reversed_ else tables
    arrays[f"bar.{name}.light"], arrays[f"bar.{name}.dark"] = light, dark
    ticks = [
        {"at": float(scale.coordinate(value)), "text": look.text(value, unit)}
        for value in _tick_values(scale)
    ]
    return _checked(
        Bar,
        quantity=quantity,
        unit=unit,
        low=scale.low,
        high=scale.high,
        low_text=look.text(scale.low, unit),
        high_text=look.text(scale.high, unit),
        clipped=any(clipped),
        clipped_ends=clipped,
        scale=scale.kind,
        scales=scales,
        span=scale.span,
        ticks=ticks,
        reversed=reversed_,
        light=f"bar.{name}.light",
        dark=f"bar.{name}.dark",
    )


def _tick_values(scale: MapScale) -> list[float]:
    """Return the values a bar's ticks stand at, ascending: zero among them where it holds zero.

    A log or symmetric log scale's are its own. A linear one's, and a log one's whose ends
    hold no power of ten, are the multiples of 1, 2 or 5 times a power of ten between its ends.
    """
    found = scale.ticks()
    span = scale.high - scale.low
    if found or not (span > 0.0 and math.isfinite(span)):
        return found
    decade = 10.0 ** math.floor(math.log10(span / TICK_STEPS))
    step = next(k * decade for k in (1.0, 2.0, 5.0, 10.0) if k * decade * TICK_STEPS >= span)
    first, last = math.ceil(scale.low / step - 1e-9), math.floor(scale.high / step + 1e-9)
    # Twelve figures drop the rounding of k times the step, 0.30000000000000004 for 0.3.
    return [float(f"{k * step:.12g}") + 0.0 for k in range(first, last + 1)]


def _levels(scale: MapScale, look: Look, unit: str) -> dict[str, object]:
    # A field's contour levels, evenly spaced in the bar's coordinate, and each one's text.
    low, high = scale.span
    levels = [low + (i + 0.5) * (high - low) / CONTOUR_LEVELS for i in range(CONTOUR_LEVELS)]
    return {"levels": levels, "texts": [look.text(scale.value_of(at), unit) for at in levels]}


def _map_places(*runs: SolutionFields, mirrored: bool = False) -> list[Place]:
    """Return a field map's places: the whole region its runs were solved on, and their pore.

    The pore is the box from the axis to the lumen's largest radius and the wall's ends, with a
    margin; none where a run's mesh names no wall. ``mirrored`` takes both halves.
    """

    def place(ident: str, label: str, r: float, low: float, high: float) -> Place:
        return Place(id=ident, label=label, window_nm=(-r if mirrored else 0.0, r, low, high))

    points = [run.whole[0] * _NM for run in runs]
    found = [
        place(
            "whole",
            "Whole region",
            max(float(each[:, 0].max()) for each in points),
            min(float(each[:, 1].min()) for each in points),
            max(float(each[:, 1].max()) for each in points),
        )
    ]
    walls = [run.wall_extent_nm for run in runs if run.wall_extent_nm is not None]
    if len(walls) == len(runs):
        r, z = (max(ends) for ends in zip(*walls, strict=True))
        pad = MARGIN * max(r, 2.0 * z, 1.0)
        found.append(place("pore", "Pore", r + pad, -z - pad, z + pad))
    return found


def _reach_notes(bar: Bar, values: np.ndarray, look: Look, *, named: bool = False) -> list[str]:
    """Return the least and greatest of a map's whole field, where the bar's ends do not say them.

    A map zoomed in shows a part of the field, so the words name the whole.
    """
    import numpy as np

    finite = values[np.isfinite(values)]
    if not finite.size:
        return []
    least, most = (look.text(float(end), bar.unit) for end in (finite.min(), finite.max()))
    if (least, most) == (bar.low_text, bar.high_text):
        return []
    what = f"{bar.quantity}, whole field" if named else "Whole field"
    return [f"{what}: {least} to {most}." if least != most else f"{what}: all {least}."]


def _tables(
    chosen: BarColours, own: tuple[np.ndarray, np.ndarray]
) -> tuple[np.ndarray, np.ndarray]:
    if chosen.palette is None:
        return own
    return lookup_table(chosen.palette), lookup_table(dark_palette(chosen.palette))


def _clipped(described: Mapping[str, Any], scale: MapScale) -> tuple[bool, bool]:
    # The plane's own clipping is at both ends; a log scale's adds its low end.
    own = bool(described.get("clipped", False))
    return own or scale.clipped, own


def _fell_back(colours: Mapping[str, BarColours], bars: Mapping[str, Bar]) -> list[str]:
    # A log scale asked of a bar with no value above zero is drawn linear, and says so.
    asked = [name for name, chosen in colours.items() if chosen.kind == "log"]
    return [LINEAR_ONLY] if any(bars[n].scale == "linear" for n in asked if n in bars) else []


def _edges(cells: np.ndarray) -> np.ndarray:
    """Return each edge of the cells' corner triangles once, as point indices ``[e, 2]``."""
    import numpy as np

    corners = np.asarray(cells, dtype=np.int64)[:, :3]
    edges = np.sort(
        np.concatenate([corners[:, [0, 1]], corners[:, [1, 2]], corners[:, [2, 0]]]), axis=1
    )
    found: np.ndarray = np.unique(edges, axis=0)
    return found


def field(  # noqa: PLR0913 - each part of the map is a keyword of its own
    fields: SolutionFields,
    quantity: str,
    *,
    look: Look,
    window_nm: Window | None = None,
    colours: Mapping[str, BarColours] | None = None,
    marks: str = "",
    values: str = "",
    topics: Sequence[str] = (),
    names: Mapping[str, str] | None = None,
    others: Sequence[SolutionFields] = (),
    together: bool = False,
) -> Arrays:
    """Return the map of one field: its nodal surface and contours, the fluid's outline, the mesh.

    The values are the field's own nodes on the linear triangles of its cells, in the display unit,
    drawn in the bar's coordinate. The bar spans :func:`~nanopnp.plot.data.map_scale` over the
    nodes, or the ends ``colours["field"]`` types, on its scale; its colour map is the one chosen,
    else a signed one's by ``look``'s charge colours, reversed where the range is typed from its
    greater end. The contour levels are evenly spaced in the coordinate.

    Parameters
    ----------
    window_nm
        ``(r_low, r_high, z_low, z_high)`` the map opens on; the pore's close-up by default.
    colours
        The colours chosen for each bar, by its name, :func:`colours_of` a read's parameters.
    values
        The read that gives the value under the pointer, ``<plugin>/<name>``; none where empty.
    marks
        The read that lists the map's marks, ``<plugin>/<name>``; none where empty.
    topics
        The topics whose writes make the view read the scene again.
    names
        The run's ``physics.names``, which title the field; the catalogue's label where it
        names none.
    others
        Other runs' fields the bar spans as well, so that maps drawn beside each other share it.
    together
        The least and greatest value the notes say are those of ``others`` too, drawn on this map.
    """
    import numpy as np

    points_m, cells, values_si = field_values(fields, quantity)
    unit, factor = display_of(quantity, look)
    shown = np.asarray(values_si, dtype=np.float64) * factor
    pooled = np.concatenate(
        [shown, *(np.asarray(field_values(other, quantity)[2]) * factor for other in others)]
    )
    finite = pooled[np.isfinite(pooled)]
    nodal = (float(finite.min()), float(finite.max())) if finite.size else (0.0, 0.0)
    chosen = (colours or {}).get("field", BarColours()).within(unit)
    scale = map_scale(pooled, nodal, typed=chosen.typed, kind=chosen.scale, width=chosen.width)
    light = map_palette(scale.signed, chosen.palette, look.positive)
    name = field_title(quantity, names)
    arrays: dict[str, Any] = {
        "field.points": _pairs(np.asarray(points_m, dtype=np.float64)[:, :2] * _NM),
        "field.triangles": np.ascontiguousarray(subdivided(np.asarray(cells)), dtype=np.uint32),
        "field.values": np.ascontiguousarray(scale.coordinate(shown), dtype=np.float32),
        "outline.points": _pairs(fluid_outline_nm(fields)),
        "mesh.points": _pairs(
            np.asarray(points_m, dtype=np.float64)[_edges(np.asarray(cells)).ravel(), :2] * _NM
        ),
    }
    bar = _bar(
        "field",
        name,
        unit,
        scale,
        # A log scale clips at its low end alone; a linear one's percentile at both.
        clipped=(scale.clipped, scale.clipped and scale.kind != "log"),
        tables=(lookup_table(light), lookup_table(dark_palette(light))),
        look=look,
        arrays=arrays,
        reversed_=chosen.reversed,
    )
    layers: list[Any] = [
        SurfaceLayer(
            id="field",
            title=name,
            points="field.points",
            triangles="field.triangles",
            values="field.values",
            bar="field",
            contours=_checked(Contours, **_levels(scale, look, unit)),
        ),
        LinesLayer(
            id="outline",
            title="Fluid's boundary",
            points="outline.points",
            segments=True,
            role="outline",
        ),
        LinesLayer(
            id="mesh", title="Mesh", shown=False, points="mesh.points", segments=True, role="mesh"
        ),
    ]
    reach = f"±{bar.high_text}" if scale.signed else bar.high_text
    notes = (
        [
            f"Colours to {reach}, the {MAP_PERCENTILE:g}th percentile of |values|. "
            "A value beyond takes the end's colour."
        ]
        if scale.clipped and scale.kind != "log"
        else []
    )
    notes += _reach_notes(bar, pooled if together else shown, look)
    notes += _fell_back(colours or {}, {"field": bar})
    head = _checked(
        MapHead,
        title=name,
        axes=AXES,
        window_nm=window_nm if window_nm is not None else pore_window(fields),
        layers=layers,
        bars={"field": bar},
        marks=marks or None,
        values=values or None,
        topics=list(topics),
        notes=notes,
        places=_map_places(fields, *others),
    )
    return Arrays(head=head.model_dump(mode="json"), arrays=arrays)


def mirrored(  # noqa: PLR0913 - each part of the map is a keyword of its own
    first: SolutionFields,
    second: SolutionFields,
    quantity: str,
    *,
    look: Look,
    colours: Mapping[str, BarColours] | None = None,
    marks: str = "",
    values: str = "",
    topics: Sequence[str] = (),
    names: Mapping[str, str] | None = None,
) -> Arrays:
    """Return two runs' maps of one field as one: the first reflected to negative r.

    Each run draws its own nodal values, the first at ``(-r, z)`` and the second at ``(r, z)``,
    with its outline and mesh, on one bar over both runs' values, as :func:`field` draws one.
    The window is the close-up of both pores, on both sides of the axis.
    """
    import numpy as np

    window = pore_window(first, second)
    left, right = (
        field(
            one,
            quantity,
            look=look,
            window_nm=window,
            colours=colours,
            marks=marks,
            values=values,
            topics=topics,
            names=names,
            others=(other,),
            together=True,
        )
        for one, other in ((first, second), (second, first))
    )
    flip = np.asarray([-1.0, 1.0], dtype=np.float32)
    arrays = dict(right.arrays)
    for key in ("field.points", "outline.points", "mesh.points"):
        arrays[key] = np.ascontiguousarray(
            np.concatenate([left.arrays[key] * flip, right.arrays[key]]), dtype=np.float32
        )
    count = len(left.arrays["field.points"])
    arrays["field.triangles"] = np.ascontiguousarray(
        np.concatenate([left.arrays["field.triangles"], right.arrays["field.triangles"] + count]),
        dtype=np.uint32,
    )
    arrays["field.values"] = np.ascontiguousarray(
        np.concatenate([left.arrays["field.values"], right.arrays["field.values"]]),
        dtype=np.float32,
    )
    head = dict(right.head)
    head["window_nm"] = [-window[1], window[1], window[2], window[3]]
    head["places"] = [
        place.model_dump(mode="json") for place in _map_places(first, second, mirrored=True)
    ]
    return Arrays(head=head, arrays=arrays)


def difference(  # noqa: PLR0913 - each part of the map is a keyword of its own
    first: SolutionFields,
    second: SolutionFields,
    quantity: str,
    *,
    look: Look,
    cells: int,
    colours: Mapping[str, BarColours] | None = None,
    marks: str = "",
    values: str = "",
    topics: Sequence[str] = (),
    names: Mapping[str, str] | None = None,
    relative: bool = False,
    floor: float | None = None,
    contours: bool = True,
) -> Arrays:
    """Return the second run less the first, on the grid of their fluids' overlap, with an outline.

    The values are :func:`~nanopnp.post.fields.field_difference_at`'s at the centres of the cells
    that :func:`~nanopnp.plot.data.difference_grid` gives, ``cells`` of them over the close-up of
    both pores and larger ones beyond it, in the display unit; the head's window is the close-up.
    The bar is centred on zero whatever the values' signs and reaches the 99th percentile of the
    sizes in the close-up's cells, which are of one size, unless a range is typed; it is marked
    at each end that a cell of the whole box lies past, and the first run's fluid is outlined.
    It is linear or a symmetric log: a log scale holds no zero, so one asked for is the latter.
    The lines of ``contours`` stand at levels evenly spaced in the bar's coordinate, as a field's.

    Where ``relative``, the values are the difference over the first's magnitude, never under
    ``floor`` (SI; None takes the library's share of the largest), in percent.
    """
    import numpy as np

    window = pore_window(first, second)
    grid = difference_grid(first, second, cells)
    found, box = grid.sample(first, second, quantity), grid.box_nm
    unit, factor = display_of(quantity, look)
    chosen = (colours or {}).get("field", BarColours()).within("%" if relative else unit)
    notes: list[str] = []
    if relative:
        fraction, used = found.relative(floor)
        _largest_of(first, second, quantity, cells, found)
        shown = np.asarray(fraction, dtype=np.float64) * PERCENT
        near = in_window(shown, found.r_nm, found.z_nm, window)
        finite = near[np.isfinite(near)]
        reach = float(np.percentile(np.abs(finite), RELATIVE_PERCENTILE)) if finite.size else 0.0
        typed = chosen.typed or ((-reach, reach) if reach > 0.0 else None)
        name = f"{field_title(quantity, names)}, second less first over first"
        floor_text = look.text(used * factor, unit)
        unit = "%"
        notes.append(
            RELATIVE_NONE
            if not np.isfinite(shown).any()
            else f"Where |first| < {floor_text}, the difference is divided by {floor_text}."
        )
        percentile = RELATIVE_PERCENTILE
    else:
        shown = np.asarray(found.difference, dtype=np.float64) * factor
        near = in_window(shown, found.r_nm, found.z_nm, window)
        typed = chosen.typed
        name = f"{field_title(quantity, names)}, second less first"
        percentile = MAP_PERCENTILE
    # Centred on zero whatever the values' signs (RUL-8.16-16; WB-53), so no nodal range is read.
    scale = map_scale(
        near, (0.0, 0.0), typed=typed, kind=chosen.scale, width=chosen.width, centred=True
    )
    light = map_palette(scale.signed, chosen.palette, look.positive)
    arrays: dict[str, Any] = {
        "field.r": np.asarray(grid.r_edges_nm, dtype=np.float32),
        "field.z": np.asarray(grid.z_edges_nm, dtype=np.float32),
        "field.values": np.ascontiguousarray(scale.coordinate(shown), dtype=np.float32),
        "outline.points": _pairs(fluid_outline_nm(first)),
    }
    bar = _bar(
        "field",
        name,
        unit,
        scale,
        clipped=(bool((shown < scale.low).any()), bool((shown > scale.high).any())),
        tables=(lookup_table(light), lookup_table(dark_palette(light))),
        look=look,
        arrays=arrays,
        reversed_=chosen.reversed,
        scales=CENTRED_KINDS,
    )
    if chosen.typed is None and bar.clipped:
        notes.append(f"Colours to ±{bar.high_text}, {_reach_words(near, percentile)}")
    lines = None
    if contours:
        levels = _levels(scale, look, unit)
        # Traced over the values the page draws, so that a line stands where its colours change.
        segments = grid_contours(
            found.r_nm, found.z_nm, scale.coordinate(shown), cast("list[float]", levels["levels"])
        )
        arrays["contours.points"] = _pairs(segments)
        lines = _checked(GridContours, **levels, lines="contours.points")
    layers: list[Any] = [
        GridLayer(
            id="field",
            title=name,
            r="field.r",
            z="field.z",
            values="field.values",
            bar="field",
            contours=lines,
        ),
        LinesLayer(
            id="outline",
            title="Fluid's boundary",
            points="outline.points",
            segments=True,
            role="outline",
        ),
    ]
    head = _checked(
        MapHead,
        title=name,
        axes=AXES,
        window_nm=window,
        layers=layers,
        bars={"field": bar},
        marks=marks or None,
        values=values or None,
        topics=list(topics),
        notes=[
            *notes,
            *_reach_notes(bar, shown, look),
        ],
        places=[
            # The whole of the map is the box it samples, not either run's whole region.
            Place(id="whole", label="Whole map", window_nm=(box[0], box[1], box[2], box[3])),
            *(each for each in _map_places(first, second) if each.id != "whole"),
        ],
    )
    return Arrays(head=head.model_dump(mode="json"), arrays=arrays)


_KEPT_LARGEST = 8
_LARGEST: list[
    tuple[
        weakref.ReferenceType[SolutionFields],
        weakref.ReferenceType[SolutionFields],
        str,
        int,
        float,
    ]
] = []
_LARGEST_LOCK = threading.Lock()


def _reach_words(near: np.ndarray, percentile: float) -> str:
    # What a difference's colours end at, as map_scale falls back where the percentile is zero.
    import numpy as np

    sizes = np.abs(near[np.isfinite(near)])
    if sizes.size and float(np.percentile(sizes, percentile)) > 0.0:
        return f"the {percentile:g}th percentile of |values| near the pore."
    if sizes.size and float(sizes.max()) > 0.0:
        return "the largest |value| near the pore."
    return "since no value near the pore differs from zero."


def _largest_of(
    first: SolutionFields,
    second: SolutionFields,
    quantity: str,
    cells: int,
    sampled: FieldDifference | None = None,
) -> float:
    # The largest |first| on the grid a difference draws, kept while the runs' fields are: the
    # value under the pointer needs it at each point, and the grid takes a second or two to read.
    with _LARGEST_LOCK:
        _LARGEST[:] = [e for e in _LARGEST if e[0]() is not None and e[1]() is not None]
        for one, other, named, count, largest in _LARGEST:
            if one() is first and other() is second and (named, count) == (quantity, cells):
                return largest
    if sampled is None:
        sampled = difference_grid(first, second, cells).sample(first, second, quantity)
    found = sampled.largest()
    with _LARGEST_LOCK:
        _LARGEST.append((weakref.ref(first), weakref.ref(second), quantity, cells, found))
        del _LARGEST[:-_KEPT_LARGEST]
    return found


def difference_at(  # noqa: PLR0913 - each part of the map is a keyword of its own
    first: SolutionFields,
    second: SolutionFields,
    quantity: str,
    r_nm: np.ndarray,
    z_nm: np.ndarray,
    *,
    look: Look,
    cells: int,
    relative: bool = False,
    floor: float | None = None,
) -> tuple[np.ndarray, str]:
    """Return what :func:`difference` draws at the points ``(r_nm, z_nm)``, and its unit.

    The values are in the display unit, in percent where ``relative``, and NaN outside either
    run's fluid; beyond the map's grid, where it draws nothing, they are the runs' own
    difference. A relative difference's untyped floor is the map's, read on its grid.
    """
    import numpy as np

    at = field_difference_at(first, second, quantity, r_nm, z_nm)
    if relative:
        largest = _largest_of(first, second, quantity, cells)
        return at.relative(floor, largest=largest)[0] * PERCENT, "%"
    unit, factor = display_of(quantity, look)
    return np.asarray(at.difference, dtype=np.float64) * factor, unit


class RevolvedPart(_Head):
    """One surface of a revolution; its strings name the read's arrays.

    Parameters
    ----------
    id
        A material's name in the mesh, ``faces`` where no mesh names them, or ``boundary``, the
        fluid's boundary swept about the axis.
    points, triangles
        Its points ``(x, y, z)`` in nm and its triangles.
    values
        Its values in the bar's coordinate; None where the field does not map it, which is drawn
        in ``colour``, or the theme's grey where that is None.
    shown
        Whether it is drawn as the view opens, as the group's surface and outline say.
    """

    id: str
    title: str
    points: str
    triangles: str
    values: str | None
    colour: str | None
    opacity: float = Field(ge=0.0, le=1.0)
    shown: bool


class RevolvedHead(_Head):
    """The head of a revolution's scene: each material's cut faces, and the fluid's boundary.

    The faces of a material the field maps share ``faces.points`` and ``faces.values``, the map's
    nodes at 0° and at the sweep's end; a material it does not map holds its mesh's own.
    """

    title: str
    sweep_deg: float
    parts: list[RevolvedPart]
    bars: dict[str, Bar]
    topics: list[str]
    notes: list[str]
    stale: str | None = None


BOUNDARY = "boundary"
"""The id of a revolution's part that is the fluid's boundary swept about the axis."""


def revolved(  # noqa: PLR0913 - each part of the scene is a keyword of its own
    fields: SolutionFields,
    quantity: str,
    *,
    look: Look,
    colours: Mapping[str, BarColours] | None = None,
    topics: Sequence[str] = (),
    names: Mapping[str, str] | None = None,
    sweep_deg: float = 270.0,
    mesh: MeshElements | None = None,
    looks: Mapping[str, MaterialLook] | None = None,
    titles: Mapping[str, str] | None = None,
    shown: tuple[bool, bool] = (True, True),
) -> Arrays:
    """Return one field revolved about the axis: :func:`~nanopnp.plot.data.revolved`'s numbers.

    The faces hold the field's nodes at 0° and at ``sweep_deg`` with its nodal values in the
    display unit, drawn in the bar's coordinate; the shell sweeps the fluid's outline between.
    The bar is :func:`field`'s.

    Parameters
    ----------
    mesh
        The mesh the run solved on: the faces are parted by its materials, and a material the
        field does not map is drawn from its own elements, with no value. None draws one part.
    looks
        Each part's opacity and colour, by its id; a part not named is opaque.
    titles
        Each material's title, by its name; the name capitalised where absent.
    shown
        Whether the cut faces, then the boundary, are drawn as the view opens.
    """
    import numpy as np

    points_m, cells, values_si = field_values(fields, quantity)
    unit, factor = display_of(quantity, look)
    shown_values = np.asarray(values_si, dtype=np.float64) * factor
    finite = shown_values[np.isfinite(shown_values)]
    nodal = (float(finite.min()), float(finite.max())) if finite.size else (0.0, 0.0)
    chosen = (colours or {}).get("field", BarColours()).within(unit)
    scale = map_scale(
        shown_values, nodal, typed=chosen.typed, kind=chosen.scale, width=chosen.width
    )
    light = map_palette(scale.signed, chosen.palette, look.positive)
    name = field_title(quantity, names)
    points_nm = np.asarray(points_m, dtype=np.float64)[:, :2] * _NM
    split = subdivided(np.asarray(cells))
    found = revolved_field(
        points_nm, split, shown_values, fluid_outline_nm(fields), sweep_deg=sweep_deg
    )
    # The faces carry the map's values; the shell carries none.
    face_values = cast("np.ndarray", found.faces.values)
    arrays: dict[str, Any] = {
        "faces.points": np.ascontiguousarray(found.faces.points, dtype=np.float32),
        "faces.triangles": np.ascontiguousarray(found.faces.triangles, dtype=np.uint32),
        "faces.values": np.ascontiguousarray(scale.coordinate(face_values), dtype=np.float32),
        "shell.points": np.ascontiguousarray(found.shell.points, dtype=np.float32),
        "shell.triangles": np.ascontiguousarray(found.shell.triangles, dtype=np.uint32),
    }
    held = looks or {}
    faces_shown, boundary_shown = shown

    def part(ident: str, title: str, points: str, triangles: str, values: str | None) -> object:
        own = held.get(ident, MaterialLook())
        return {
            "id": ident,
            "title": title,
            "points": points,
            "triangles": triangles,
            "values": values,
            "colour": own.colour,
            "opacity": own.opacity,
            "shown": boundary_shown if ident == BOUNDARY else faces_shown,
        }

    parts: list[object] = []
    if mesh is None:
        parts.append(part("faces", "Cut faces", "faces.points", "faces.triangles", "faces.values"))
    else:
        owned = cell_materials(points_nm, np.asarray(cells), mesh)
        # A subdivided cell's triangles are grouped by their place in it, each group in the
        # cells' order, and the faces repeat them at the sweep's end.
        per_triangle = np.tile(owned, len(split) // max(len(owned), 1))
        per_face = np.concatenate([per_triangle, per_triangle])
        faces = np.asarray(found.faces.triangles, dtype=np.uint32)
        for index, material in enumerate(mesh.materials):
            title = (titles or {}).get(material, material.capitalize())
            if np.any(owned == index):
                key = f"faces.{index}.triangles"
                arrays[key] = np.ascontiguousarray(faces[per_face == index])
                parts.append(part(material, title, "faces.points", key, "faces.values"))
                continue
            elements = np.asarray(mesh.triangles)[np.asarray(mesh.material) == index]
            if not len(elements):
                continue
            solid = revolved_field(
                np.asarray(mesh.vertices_m, dtype=np.float64)[:, :2] * _NM,
                elements,
                np.zeros(len(mesh.vertices_m)),
                np.empty((0, 4)),
                sweep_deg=sweep_deg,
            )
            arrays[f"solid.{index}.points"] = np.ascontiguousarray(
                solid.faces.points, dtype=np.float32
            )
            arrays[f"solid.{index}.triangles"] = np.ascontiguousarray(
                solid.faces.triangles, dtype=np.uint32
            )
            parts.append(
                part(material, title, f"solid.{index}.points", f"solid.{index}.triangles", None)
            )
    parts.append(part(BOUNDARY, "Fluid's boundary", "shell.points", "shell.triangles", None))
    bar = _bar(
        "field",
        name,
        unit,
        scale,
        clipped=(scale.clipped, scale.clipped and scale.kind != "log"),
        tables=(lookup_table(light), lookup_table(dark_palette(light))),
        look=look,
        arrays=arrays,
        reversed_=chosen.reversed,
    )
    head = _checked(
        RevolvedHead,
        title=name,
        sweep_deg=sweep_deg,
        parts=parts,
        bars={"field": bar},
        topics=list(topics),
        notes=_fell_back(colours or {}, {"field": bar}),
    )
    return Arrays(head=head.model_dump(mode="json"), arrays=arrays)


def _stops_table(stops: Sequence[str]) -> np.ndarray:
    """Return a colour table of 256 entries through a colour map's stops, each ``#rrggbb``."""
    import numpy as np

    anchors = np.asarray(
        [[int(stop[k : k + 2], 16) for k in (1, 3, 5)] for stop in stops], dtype=np.float64
    )
    positions = np.linspace(0.0, 1.0, len(anchors))
    samples = np.linspace(0.0, 1.0, 256)
    table = np.empty((256, 4), dtype=np.uint8)
    for channel in range(3):
        table[:, channel] = np.round(np.interp(samples, positions, anchors[:, channel]))
    table[:, 3] = 255
    return table


def _closed(points: Sequence[float]) -> list[float]:
    flat = list(points)
    if len(flat) >= 4 and flat[:2] != flat[-2:]:
        flat += flat[:2]
    return flat


def _area(rings: Sequence[Sequence[float]]) -> tuple[np.ndarray, np.ndarray]:
    """Return the triangles of the area rings bound, even-odd: their corners and their indices."""
    import numpy as np
    import shapely

    shapes = [shapely.make_valid(shapely.Polygon(_pairs(ring))) for ring in rings if len(ring) >= 6]
    area = shapely.GeometryCollection()
    for shape in shapes:
        area = area.symmetric_difference(shape)
    found = shapely.constrained_delaunay_triangles(area)
    triangles = list(getattr(found, "geoms", []))
    # Each triangle's ring closes on its first corner, which the drawing does not repeat.
    corners = shapely.get_coordinates(np.asarray(triangles, dtype=object)).reshape(-1, 4, 2)
    return _pairs(corners[:, :3]), np.arange(3 * len(triangles), dtype=np.uint32).reshape(-1, 3)


def _plane_scale(layer: Mapping[str, Any], values: np.ndarray, chosen: BarColours) -> MapScale:
    # The layer's own range is the scale's ends where the user typed none, as a linear one draws.
    low, high = (float(end) for end in layer["scale"])
    return map_scale(
        values,
        (low, high),
        typed=chosen.typed or (low, high),
        kind=chosen.scale,
        width=chosen.width,
    )


def _names(
    identifier: str, names: Iterable[Mapping[str, Any]], arrays: dict[str, Any]
) -> list[Label]:
    labels = []
    for k, name in enumerate(names):
        outline = None
        if name.get("outline_nm"):
            outline = f"{identifier}.{k}.outline"
            arrays[outline] = _pairs(name["outline_nm"])
        at = (float(name["at_nm"][0]), float(name["at_nm"][1]))
        labels.append(Label(text=str(name["text"]), at_nm=at, outline=outline))
    return labels


def _plane_layer(
    layer: Mapping[str, Any],
    *,
    look: Look,
    grids: Mapping[str, Grid],
    colours: Mapping[str, BarColours],
    arrays: dict[str, Any],
    bars: dict[str, Bar],
    reaches: dict[str, np.ndarray],
) -> Any:  # noqa: ANN401 - one of the layers' models
    import numpy as np

    kind, identifier = layer["kind"], str(layer["id"])
    common: dict[str, Any] = {
        "id": identifier,
        "title": str(layer.get("title") or identifier),
        "shown": not layer.get("hidden", False),
    }
    named = f"{identifier}.points"
    if kind in ("line", "polygon"):
        points = layer["points_nm"]
        arrays[named] = _pairs(_closed(points) if kind == "polygon" else points)
        return LinesLayer(
            **common,
            points=named,
            segments=bool(layer.get("segments")),
            role=layer["role"],
            colour=layer.get("colour"),
            keyed=bool(layer.get("title")),
            pick=layer.get("pick"),
            label=layer.get("label"),
        )
    if kind == "domain":
        rings = []
        for k, ring in enumerate(layer["rings"]):
            arrays[f"{identifier}.ring.{k}"] = _pairs(ring)
            rings.append(f"{identifier}.ring.{k}")
        filled: dict[str, Any] = {}
        if layer.get("filled") and layer.get("fill"):
            arrays[named], arrays[f"{identifier}.triangles"] = _area(layer["rings"])
            filled = {
                "fill": layer["fill"],
                "also": list(layer.get("also", [])),
                "points": named,
                "triangles": f"{identifier}.triangles",
            }
        return RegionsLayer(
            **common,
            rings=rings,
            role="picked" if layer.get("picked") else layer["role"],
            pick=layer.get("pick", layer.get("domain")),
            **filled,
        )
    if kind == "points":
        arrays[named] = _pairs(layer["points_nm"])
        return PointsLayer(
            **common,
            points=named,
            role=str(layer.get("role", "points")),
            colours=layer.get("colours"),
        )
    if kind == "label":
        text = f"{layer['name']}: {look.text(layer['value'], layer['unit'])}"
        anchor = layer["anchor_nm"]
        return LabelsLayer(
            **common, labels=[Label(text=text, at_nm=(float(anchor[0]), float(anchor[1])))]
        )
    if kind == "names":
        return LabelsLayer(**common, labels=_names(identifier, layer["names"], arrays))
    if kind == "mesh":
        arrays[named] = _pairs(layer["vertices_nm"])
        arrays[f"{identifier}.triangles"] = np.asarray(layer["triangles"], dtype=np.uint32).reshape(
            -1, 3
        )
        arrays[f"{identifier}.values"] = np.asarray(layer["values"], dtype=np.float32)
        focus = outlined = None
        if layer.get("focus") is not None:
            material = np.asarray(layer["material"], dtype=np.int64)
            arrays[f"{identifier}.focus"] = np.flatnonzero(material == int(layer["focus"])).astype(
                np.uint32
            )
            focus = f"{identifier}.focus"
        if len(layer.get("outlined", [])):
            arrays[f"{identifier}.outlined"] = np.asarray(layer["outlined"], dtype=np.uint32)
            outlined = f"{identifier}.outlined"
        if layer.get("categorical"):
            return CellsLayer(
                **common,
                points=named,
                triangles=f"{identifier}.triangles",
                values=f"{identifier}.values",
                palette=list(layer["palette"]),
                legend=list(layer.get("legend", [])),
                focus=focus,
                outlined=outlined,
                edges=bool(layer.get("edges", True)),
            )
        described = layer.get("bar", {})
        chosen = colours.get(identifier, BarColours()).within(str(described.get("unit", "")))
        raw = np.asarray(layer["values"], dtype=np.float64)
        reaches[identifier] = raw
        scale = _plane_scale(layer, raw, chosen)
        arrays[f"{identifier}.values"] = np.asarray(scale.coordinate(raw), dtype=np.float32)
        dark = layer.get("dark", {}).get("palette", layer["palette"])
        bars[identifier] = _bar(
            identifier,
            str(described.get("quantity", layer.get("colour", identifier))),
            str(described.get("unit", "")),
            scale,
            clipped=_clipped(described, scale),
            tables=_tables(chosen, (_stops_table(layer["palette"]), _stops_table(dark))),
            look=look,
            arrays=arrays,
            reversed_=chosen.reversed,
        )
        return CellsLayer(
            **common,
            points=named,
            triangles=f"{identifier}.triangles",
            values=f"{identifier}.values",
            bar=identifier,
            focus=focus,
            outlined=outlined,
            edges=bool(layer.get("edges", True)),
        )
    if kind == "image":
        grid = grids.get(identifier)
        if grid is None:
            raise InvalidValueError(
                f"The plane's picture {identifier} is drawn from its values: give its grid."
            )
        described = layer.get("bar", {})
        chosen = colours.get(identifier, BarColours()).within(str(described.get("unit", "")))
        raw = np.asarray(grid.values, dtype=np.float64)
        reaches[identifier] = raw
        scale = _plane_scale(layer, raw, chosen)
        arrays[f"{identifier}.r"] = np.asarray(grid.r_nm, dtype=np.float32)
        arrays[f"{identifier}.z"] = np.asarray(grid.z_nm, dtype=np.float32)
        arrays[f"{identifier}.values"] = np.ascontiguousarray(
            scale.coordinate(raw), dtype=np.float32
        )
        own = (lookup_table(grid.palette), lookup_table(grid.dark or grid.palette))
        bars[identifier] = _bar(
            identifier,
            str(described.get("quantity", common["title"])),
            str(described.get("unit", "")),
            scale,
            clipped=_clipped(described, scale),
            tables=_tables(chosen, own),
            look=look,
            arrays=arrays,
            reversed_=chosen.reversed,
        )
        return GridLayer(
            **common,
            r=f"{identifier}.r",
            z=f"{identifier}.z",
            values=f"{identifier}.values",
            bar=identifier,
        )
    raise InvalidValueError(f"The plane's layer {identifier} is of a kind no map draws: {kind}.")


def from_plane(  # noqa: PLR0913 - each part of the map is a keyword of its own
    plane: Plane,
    *,
    look: Look,
    grids: Mapping[str, Grid] | None = None,
    title: str = "",
    colours: Mapping[str, BarColours] | None = None,
    marks: str = "",
    values: str = "",
    topics: Sequence[str] = (),
    places: Iterable[Mapping[str, object]] = (),
    choosers: Iterable[Mapping[str, object]] = (),
    leads_to: Action | None = None,
) -> Arrays:
    """Return a drawing of the (r, z) view as a map's scene, each of its layers as a map draws it.

    A line and a polygon are lines, a titled one named in the key; a domain a region, filled where
    the view fills it and drawn as picked where it is; a mesh cells, by its palette as a category
    or else by a bar through its stops, with its picked material and its quality band; points as
    theirs; a label and names as labels. A picture is the grid of its id in ``grids``, drawn from
    its values, and is refused where none is given. A bar's colours are those ``colours`` gives
    for the layer's id, its values drawn in the bar's coordinate; ``values`` names the read that
    gives the value under the pointer. Each place is ``{id, label, window_nm}`` (`Place`), and
    each chooser one :func:`chooser` gives, drawn on the map's strip. ``leads_to`` is the button
    drawn under the first note, for a stage not built yet.
    """
    arrays: dict[str, Any] = {}
    bars: dict[str, Bar] = {}
    chosen = colours or {}
    reaches: dict[str, np.ndarray] = {}
    layers = [
        _plane_layer(
            layer,
            look=look,
            grids=grids or {},
            colours=chosen,
            arrays=arrays,
            bars=bars,
            reaches=reaches,
        )
        for layer in plane.layers
    ]
    said = [
        note
        for name, bar in bars.items()
        for note in _reach_notes(bar, reaches[name], look, named=len(bars) > 1)
    ]
    head = _checked(
        MapHead,
        title=title,
        axes=plane.axes,
        window_nm=plane.extent_nm,
        layers=layers,
        bars=bars,
        marks=marks or None,
        values=values or None,
        topics=list(topics),
        notes=[*plane.notes, *said, *_fell_back(chosen, bars)],
        places=list(places),
        choosers=list(choosers),
        next=leads_to,
    )
    return Arrays(head=head.model_dump(mode="json"), arrays=arrays)


def marks(  # noqa: PLR0913 - each mark kind is a keyword of its own
    *,
    probes: Iterable[Mapping[str, object]] = (),
    cuts: Iterable[Mapping[str, object]] = (),
    vertices: Sequence[tuple[float, float]] | None = None,
    closed: bool = True,
    outline: str | None = None,
    chosen: int | None = None,
    selected: Sequence[int] = (),
    handles: Iterable[Mapping[str, object]] = (),
    tools: Iterable[Mapping[str, object]] = (),
    writes: Mapping[str, str],
    topics: Sequence[str] = (),
    context: Mapping[str, str] | None = None,
) -> dict[str, Any]:
    """Return a map's marks as the page reads them, each value and text the caller's.

    Each probe is ``{r_nm, z_nm, value, text}``, its value None outside the field; each cut
    ``{id, axis, at_nm, text, mirrored}`` (`CutMark`). ``vertices`` are an outline's in their
    order, ``closed`` where the last joins the first, ``outline`` the scene's layer that draws
    them, and ``chosen`` the vertex the server holds chosen and ``selected`` those it holds
    selected (`Vertices`).
    Each handle is ``{id, label, axis, at_nm, span_nm, text}`` (`HandleMark`), and each tool
    ``{id, label, icon, held, clipboard}`` (`MarkTool`).
    ``topics`` are those whose writes make the map read its marks again, and ``context`` the
    values the map sends back with each write.
    """

    def _probe(probe: Mapping[str, object]) -> dict[str, object]:
        value = probe.get("value")
        number = math.nan
        if not isinstance(value, bool) and isinstance(value, numbers.Real):
            number = float(value)
        return {**probe, "value": number if math.isfinite(number) else None}

    found = _checked(
        Marks,
        probes=[_probe(probe) for probe in probes],
        cuts=list(cuts),
        vertices=None
        if vertices is None
        else {
            "points": [tuple(p) for p in vertices],
            "closed": closed,
            "layer": outline,
            "chosen": chosen,
            "selected": list(selected),
        },
        handles=list(handles),
        tools=list(tools),
        writes=dict(writes),
        topics=list(topics),
        context=dict(context or {}),
    )
    return found.model_dump(mode="json")


def _finite(value: object, where: str) -> None:
    # The chart's own fields pass through the scene unchecked: a number in them that is not
    # finite is refused here, as a head's is.
    if isinstance(value, float) and not math.isfinite(value):
        raise InvalidValueError(f"The scene's {where} must be a finite number.")
    if isinstance(value, Mapping):
        for key, each in value.items():
            _finite(each, f"{where}.{key}")
    elif isinstance(value, list | tuple):
        for index, each in enumerate(value):
            _finite(each, f"{where}.{index}")


def _rows(chart: Chart, look: Look) -> tuple[list[str], list[list[Cell]]]:
    def cell(value: float | None) -> Cell:
        if value is None or not math.isfinite(value):
            return Cell(value=None, text="")
        return Cell(value=value, text=look.text(value, ""))

    def kept(each: Series) -> int:
        # A stepped series' last x only closes its last interval: the table has a row per interval.
        return len(each.x) - 1 if each.steps else len(each.x)

    series = chart.series
    shared = bool(series) and all(
        each.x == series[0].x and each.steps == series[0].steps for each in series
    )
    if shared:
        columns = [chart.panels[series[0].panel].x.label, *(each.label for each in series)]
        rows = [
            [cell(x), *(cell(each.y[k]) for each in series)]
            for k, x in enumerate(series[0].x[: kept(series[0])])
        ]
        return columns, rows
    columns = ["Series", "x", "y"]
    rows = [
        [Cell(value=None, text=each.label), cell(x), cell(y)]
        for each in series
        for x, y in zip(each.x[: kept(each)], each.y[: kept(each)], strict=True)
    ]
    return columns, rows


def plot(  # noqa: PLR0913 - each part of the scene is a keyword of its own
    chart: Chart,
    *,
    look: Look,
    topics: Sequence[str] = (),
    follows: tuple[str, str] | None = None,
    picks: Mapping[str, Sequence[str | None]] | None = None,
    pick: str | None = None,
    context: Mapping[str, str] | None = None,
    pace_ms: int | None = None,
    leads_to: Action | None = None,
) -> dict[str, Any]:
    """Return a chart as the plot's scene, with its table of values in the server's text.

    The table has a column per series beside the shared x where every series shares one x, and
    otherwise a row per sample. ``follows`` is ``(cut, parameter)``: the cut the plot draws along,
    and the parameter of its read that places it. ``picks`` gives, by a series' id, a key per
    point of it, None for one that picks nothing: a point clicked sends ``pick`` its key with
    ``context``. ``pace_ms``, where given, is the least time between two reads that ``topics``
    ask for. ``leads_to`` is the button shown where the chart draws nothing.

    Raises
    ------
    InvalidValueError
        A value is not finite, or ``picks`` names a series the chart lacks or gives it another
        count of keys than its points.
    """
    columns, rows = _rows(chart, look)
    drawn = chart.json()
    for key, value in drawn.items():
        _finite(value, key)
    points = {each.id: len(each.x) for each in chart.series}
    for series, keys in (picks or {}).items():
        if series not in points:
            raise InvalidValueError(f"The plot picks along {series}, which is no series of it.")
        if len(keys) != points[series]:
            raise InvalidValueError(
                f"The series {series} holds {points[series]} points and {len(keys)} keys to pick."
            )
    scene = _checked(
        PlotScene,
        **drawn,
        topics=list(topics),
        follows=None if follows is None else {"cut": follows[0], "parameter": follows[1]},
        picks=None if picks is None else {series: list(keys) for series, keys in picks.items()},
        writes={"pick": pick},
        context=dict(context or {}),
        pace_ms=pace_ms,
        next=None if chart.series else leads_to,
        table={
            "columns": columns,
            "rows": [[each.model_dump(mode="json") for each in row] for row in rows],
        },
    )
    return scene.model_dump(mode="json")


def molecule(  # noqa: PLR0913 - each part of the scene is a keyword of its own
    document: Mapping[str, Any],
    files: Mapping[str, str],
    *,
    background: str,
    topics: Sequence[str] = (),
    picked: Sequence[str] = (),
    bar: Mapping[str, Any] | None = None,
    pick: str | None = None,
    context: Mapping[str, str] | None = None,
    switches: Iterable[Mapping[str, object]] | None = None,
    keys: Iterable[Mapping[str, str]] | None = None,
    switch: str | None = None,
    framing: str | None = None,
    axis: tuple[float, float] | None = None,
    empty: str | None = None,
    leads_to: Action | None = None,
    drop: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Return a MolViewSpec document as the molecule's scene.

    ``files`` gives each address the document names by the address, relative to the page, the
    view reads it from; the view swaps each for the file it read. ``pick`` names the write a
    residue clicked is sent to, with ``context`` and its key. ``switches`` are the strip's
    toggle buttons, each ``{id, label, on, icon}``, whose press is sent to ``switch`` with
    ``context``, its id and its new state; ``keys`` the key beside the bar, each ``{text, colour}``.
    The view keeps its camera while ``framing`` and the document's ``camera`` node are unchanged;
    ``axis`` gives the structure's ends along z in Å, cis the high, and ``empty`` the sentence
    shown where there is no structure, with the button ``leads_to`` under it; ``drop``,
    ``{write, context, accepts}``, makes that place take a file dropped on it, sent to ``write``
    with ``context`` as the part ``file``.
    """
    if background != "theme" and _HEX.fullmatch(background) is None:
        raise InvalidValueError(
            f"A molecule's background is a colour as #rrggbb or theme, not {background}."
        )
    return _checked(
        MoleculeScene,
        document=dict(document),
        files=dict(files),
        background=background,
        topics=list(topics),
        picked=list(picked),
        bar=None if bar is None else dict(bar),
        switches=None if switches is None else [dict(each) for each in switches],
        keys=None if keys is None else [dict(each) for each in keys],
        writes={"pick": pick, "switch": switch},
        context=dict(context or {}),
        framing=framing,
        axis=axis,
        empty=empty,
        next=None if empty is None else leads_to,
        drop=None if drop is None else dict(drop),
    ).model_dump(mode="json")


def equations(  # noqa: PLR0913 - each part of the scene is a keyword of its own
    written: Iterable[Written],
    *,
    topics: Sequence[str] = (),
    lists: Sequence[tuple[str, Sequence[str]]] = (),
    tables: Sequence[tuple[str, str, Sequence[str], Sequence[Sequence[str]]]] = (),
    unverified: Mapping[str, Sequence[str]] | None = None,
    terms: Mapping[str, Sequence[EquationTerm]] | None = None,
    unsolved: Sequence[EquationBlock] = (),
    switches: Mapping[str, Sequence[EquationTerm]] | None = None,
    order: Sequence[str] = (),
    offers: Sequence[TermOffer] = (),
    switch: str | None = None,
    context: Mapping[str, str] | None = None,
) -> dict[str, Any]:
    """Return a model's equations as its terms in force write them, one block each.

    Parameters
    ----------
    unverified
        The names of each block's terms that no analytic case verifies, by the block's id.
    lists
        ``(title, sentences)`` written after the blocks, such as the terms not in force.
    tables
        ``(id, title, columns, rows)`` of sentences written after the lists, such as the symbols.
    terms
        The chips of each block's terms, by the block's id.
    unsolved
        A block, with no equation, for each equation that the model does not solve.
    switches
        The chips of the switches set at each equation, by the block's title.
    order
        The titles of the blocks in the order they are drawn; one it does not name follows.
    offers
        The terms that can be added to the model.
    switch
        The write, ``<plugin>/<name>``, that a chip pressed is sent to, with ``context``.
    """
    blocks = []
    for each in written:
        blocks.append(
            EquationBlock(
                id=each.term.name,
                title=each.declared.name,
                latex=each.equation,
                defines=list(each.defines),
                notes=list(each.notes),
                unverified=list((unverified or {}).get(each.term.name, ())),
                marked=each.marked,
                terms=list((terms or {}).get(each.term.name, ())),
            )
        )
    set_at = switches or {}
    blocks = [
        each.model_copy(update={"switches": list(set_at.get(each.title, ()))})
        for each in (*blocks, *unsolved)
    ]
    place = {title: k for k, title in enumerate(order)}
    blocks.sort(key=lambda each: place.get(each.title, len(place)))
    return _checked(
        EquationsScene,
        blocks=blocks,
        topics=list(topics),
        lists=[{"title": title, "items": list(items)} for title, items in lists],
        tables=[
            {
                "id": key,
                "title": title,
                "columns": list(columns),
                "rows": [list(row) for row in rows],
            }
            for key, title, columns, rows in tables
        ],
        offers=list(offers),
        writes={"set": switch},
        context=dict(context or {}),
    ).model_dump(mode="json")


def table(  # noqa: PLR0913 - each part of the scene is a keyword of its own
    title: str,
    columns: Sequence[str],
    rows: Iterable[Sequence[str]],
    *,
    notes: Sequence[str] = (),
    topics: Sequence[str] = (),
    keys: Sequence[str | None] | None = None,
    picked: Sequence[str] = (),
    filter: bool = False,
    pick: str | None = None,
    context: Mapping[str, str] | None = None,
    groups: Sequence[str | None] | None = None,
    tips: Sequence[str | None] | None = None,
    values: Sequence[Sequence[float | None]] | None = None,
    edits: Sequence[Sequence[str | None]] | None = None,
    edit: str | None = None,
    paste: str | None = None,
    outdated: Sequence[int | None] | None = None,
    levels: Sequence[int] | None = None,
    opens: Sequence[bool | None] | None = None,
    fold: str | None = None,
    pace_ms: int | None = None,
    fit: bool = False,
    leads_to: Action | None = None,
) -> dict[str, Any]:
    """Return a table alone as ``views:table`` draws it: its cells sentences, every number text.

    A row holds a cell per column. A table with no row draws its first note in its place.
    ``keys``, where given, holds a key per row, which a row picked sends to ``pick`` with
    ``context``; ``groups`` a group per row, drawn as a header over its rows, and ``tips`` a
    tooltip per row's head. ``values``, where given, holds a number per cell of each row, None (or
    a number that is not finite) for a cell that holds none: a column sorts by them. ``edits``,
    where given, holds per cell of each keyed row the field it edits, None for a cell drawn as
    text: the text typed in one is sent to ``edit`` with ``context``, the row's key and the field.
    ``paste``, where given, takes the text pasted on the table, sent with ``context``.
    ``outdated``, where given, holds per row the column whose cell ends in *, out of date*.
    ``levels``, where given, holds 0 or 1 per row: a row of level 1 stands under the nearest row
    of level 0 before it, in its group. ``opens``, where given, holds per row whether its own rows
    are shown, None for a row with no button: its button sends ``fold`` the ``context``, the row's
    key and ``open``, and the next read holds the rows under it or not. ``pace_ms``, where given,
    is the least time between two reads that ``topics`` ask for. ``fit`` shares the view's width
    among the columns, so that all stand in sight, a longer text cut with an ellipsis. ``leads_to``
    is the button shown where the table has no row.
    """
    listed = [list(map(str, row)) for row in rows]
    ragged = next((k for k, row in enumerate(listed) if len(row) != len(columns)), None)
    if ragged is not None:
        raise InvalidValueError(
            f"The table's row {ragged} holds {len(listed[ragged])} cells for "
            f"{len(columns)} columns."
        )
    held = {
        "keys": keys,
        "groups": groups,
        "tips": tips,
        "values": values,
        "outdated": outdated,
        "levels": levels,
        "opens": opens,
    }
    for named, each in held.items():
        if each is not None and len(each) != len(listed):
            raise InvalidValueError(f"The table holds {len(listed)} rows and {len(each)} {named}.")
    numbers = (
        None if values is None else [_row_values(k, row, columns) for k, row in enumerate(values)]
    )
    edited = None if edits is None else _edits(edits, listed, columns, keys, edit)
    _check_levels(levels, opens, groups=groups, keys=keys, fold=fold)
    return _checked(
        TableScene,
        title=title,
        columns=list(columns),
        rows=listed,
        notes=list(notes),
        topics=list(topics),
        keys=None if keys is None else list(keys),
        picked=list(picked),
        filter=filter,
        writes={"pick": pick, "edit": edit, "paste": paste, "fold": fold},
        context=dict(context or {}),
        groups=None if groups is None else list(groups),
        tips=None if tips is None else list(tips),
        values=numbers,
        edits=edited,
        outdated=None if outdated is None else list(outdated),
        levels=None if levels is None else list(levels),
        opens=None if opens is None else list(opens),
        pace_ms=pace_ms,
        fit=fit,
        next=None if listed else leads_to,
    ).model_dump(mode="json")


def _check_levels(
    levels: Sequence[int] | None,
    opens: Sequence[bool | None] | None,
    *,
    groups: Sequence[str | None] | None,
    keys: Sequence[str | None] | None,
    fold: str | None,
) -> None:
    for index, level in enumerate(levels or ()):
        if level not in (0, 1):
            raise InvalidValueError(f"The table's row {index} has the level {level}, not 0 or 1.")
        if level == 1 and index == 0:
            raise InvalidValueError("The table's first row is of level 1 and has no row above it.")
        if level == 1 and groups is not None and groups[index] != groups[index - 1]:
            raise InvalidValueError(
                f"The table's row {index} is of level 1 and not in the group of the row above it."
            )
    for index, mark in enumerate(opens or ()):
        if mark is None:
            continue
        if keys is None or keys[index] is None:
            raise InvalidValueError(f"The table's row {index} opens and has no key.")
        if levels is not None and levels[index] == 1:
            raise InvalidValueError(f"The table's row {index} opens and stands under another row.")
        if fold is None:
            raise InvalidValueError("A table whose rows open names the write they are sent to.")


def _edits(
    edits: Sequence[Sequence[str | None]],
    rows: Sequence[Sequence[str]],
    columns: Sequence[str],
    keys: Sequence[str | None] | None,
    edit: str | None,
) -> list[list[str | None]]:
    if edit is None:
        raise InvalidValueError("A table whose cells are edited names the write they are sent to.")
    if len(edits) != len(rows):
        raise InvalidValueError(f"The table holds {len(rows)} rows and {len(edits)} rows of edits.")
    listed = [list(row) for row in edits]
    for index, row in enumerate(listed):
        if len(row) != len(columns):
            raise InvalidValueError(
                f"The table's row {index} holds {len(row)} edits for {len(columns)} columns."
            )
        if any(field is not None for field in row) and (keys is None or keys[index] is None):
            raise InvalidValueError(f"The table's row {index} edits a cell and has no key.")
    return listed


def _row_values(
    index: int, row: Sequence[float | None], columns: Sequence[str]
) -> list[float | None]:
    if len(row) != len(columns):
        raise InvalidValueError(
            f"The table's row {index} holds {len(row)} values for {len(columns)} columns."
        )
    return [None if v is None or not math.isfinite(v) else float(v) for v in row]
