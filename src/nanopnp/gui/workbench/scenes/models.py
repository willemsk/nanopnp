"""The scenes' models: each part of what a read hands a shared view, as the page declares it."""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from nanopnp.gui.workbench.forms import Action
from nanopnp.plot.data import SCALE_KINDS, ScaleKind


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
    out. A ``cased`` line stands over a picture: it is drawn over a wider casing in the ground's
    colour, its own moved towards the ink until it reads on that casing. ``label`` and ``cased``
    are served only where given.
    """

    kind: Literal["lines"] = "lines"
    points: str
    segments: bool = False
    role: str
    colour: str | None = None
    keyed: bool = False
    pick: str | None = None
    label: str | None = Field(default=None, exclude_if=lambda given: given is None)
    cased: bool = Field(default=False, exclude_if=lambda given: not given)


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
    writes: PickWrites = Field(default_factory=lambda: PickWrites())  # noqa: PLW0108 - defined below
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
