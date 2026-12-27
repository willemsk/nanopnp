"""Analysis's Python side: the tree of results, its forms, its views' scenes and its writes."""

from __future__ import annotations

import contextlib
import functools
import math
import tempfile
import threading
import weakref
from collections import Counter
from collections.abc import Callable, Iterable, Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath
from typing import TYPE_CHECKING, Any, Literal, cast

from pydantic import BaseModel, ValidationError

from nanopnp.api.project.exports import DATA_FORMATS
from nanopnp.api.project.results import SHOWN
from nanopnp.api.project.runs import DeletedStudy
from nanopnp.api.results import QuantityDifference, RunData, differences, quantity_differences
from nanopnp.core.errors import (
    InvalidValueError,
    MissingFileError,
    NanopnpError,
    UnknownNameError,
)
from nanopnp.core.errors import listed as listed_words
from nanopnp.core.quantities import FIELDS as QUANTITY_ROWS
from nanopnp.core.quantities import ion_label
from nanopnp.gui.web.analysis import (
    MAP_CELLS,
    UNKNOWN_DEVIATIONS,
    AnalysisModel,
    GlobalDataset,
    GlobalRun,
    GlobalSweep,
    cut_chart,
    cut_extremes,
    field_title,
    global_chart,
    group_words,
    point_chart,
    probe_quantities,
    quantities_of,
    recorded_name,
    row_name,
    section_chart,
    section_current_chart,
    stacked,
    swept_in,
    swept_units,
)
from nanopnp.gui.web.fields import label_of
from nanopnp.gui.web.library import words_apart
from nanopnp.gui.web.numbers import typeset, with_unit
from nanopnp.gui.web.plane import DOMAINS
from nanopnp.gui.web.runs import queue_rebuild
from nanopnp.gui.web.study import record_of
from nanopnp.gui.workbench import scenes
from nanopnp.gui.workbench.forms import (
    Action,
    Choice,
    FormField,
    FormNote,
    FormSection,
    FormTable,
    ServedForm,
    TableRow,
    ToolEntry,
)
from nanopnp.gui.workbench.held import forget_folder
from nanopnp.gui.workbench.interface import Arrays, Look, Upload
from nanopnp.gui.workbench.notebooks import MARIMO_MISSING, marimo_installed, require_marimo
from nanopnp.gui.workbench.outdated import STALE_TOPIC, stale_words
from nanopnp.gui.workbench.suites.served import (
    point_nm,
    project_of,
    refused,
    to_run,
    to_study,
)
from nanopnp.io.case import said
from nanopnp.io.project import NOTEBOOKS_FOLDER
from nanopnp.io.results import (
    BOUNDARY_OPACITY,
    DATASET_KEYS,
    Column,
    ComparisonNode,
    Cut,
    DataNode,
    DatasetNode,
    ErrorColumn,
    ExportLook,
    GlobalGroup,
    LineGroup,
    MapGroup,
    MapView,
    MaterialLook,
    PlotGroup,
    PointGroup,
    Probe,
    ResultsFile,
    RevolutionNode,
    RunNode,
    SectionGroup,
    SetNode,
    SweepNode,
)
from nanopnp.io.runs import RUN_RECORD_FILENAME, held_record
from nanopnp.io.variables import Variable
from nanopnp.plot.data import (
    ARROWS_ACROSS,
    CENTRED_KINDS,
    SCALE_KINDS,
    cell_materials,
    field_arrows,
    field_streamlines,
    pore_window,
    qoi_rows,
)
from nanopnp.post.fields import FIELD_ALIASES, field_values, quantity_name
from nanopnp.post.sections import section_values
from nanopnp.post.streamlines import STREAMLINES_ACROSS
from nanopnp.sweep.collect import SweepCollectionError, read_members

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.api.project import Project
    from nanopnp.api.project.results import DatasetResiduals
    from nanopnp.core.plugins import Handler
    from nanopnp.gui.web.chart import Chart
    from nanopnp.gui.workbench.interface import Context
    from nanopnp.gui.workbench.opened import Opened
    from nanopnp.post.fields import SolutionFields

__all__ = [
    "MAP_TOPICS",
    "NAME",
    "NOTEBOOK_TOPIC",
    "SCENE_TOPICS",
    "SCRUB_TOPIC",
    "TOOLS",
    "TOPIC",
    "AnalysisSide",
    "node_id",
]

NAME = "analysis"
"""The plugin Analysis's front end reads and writes through."""

TOPIC = "analysis:results"
"""The topic a write of the results file names: the tree, forms and views read again on it."""

SCENE_TOPICS = (TOPIC, "frame:queue", "frame:store", STALE_TOPIC)
"""The topics on which Analysis's tree, forms and views read again: a run ended, the store was
cleaned, or a run came to be out of date, too."""

SCRUB_TOPIC = "analysis:scrub"
"""The topic the scrubber's write names: the point of a sweep a map draws moved."""

NOTEBOOK_TOPIC = "analysis:notebook"
"""The topic named once a notebook server that was starting stands, or did not start."""

MAP_TOPICS = (*SCENE_TOPICS, SCRUB_TOPIC)
"""The topics on which a map reads again: the scrubber's too."""

TOOLS: dict[str, str] = {
    "data": "Data",
    "definitions": "Definitions",
    "marks": "Probes and cuts",
    "quantities": "Quantities",
    "group": "Plot group",
}
"""Analysis's tools by their noun: each the form of one branch's nodes."""

BRANCHES: dict[str, tuple[str, str]] = {
    "data": ("Data", "data"),
    "definitions": ("Definitions", "definitions"),
    "marks": ("Probes and cuts", "marks"),
    "quantities": ("Quantities", "quantities"),
    "groups": ("Plot groups", "group"),
}
"""Each branch of the tree by its id: its title and the tool its nodes show."""

NO_RUN = "Run a study to see its results here."
NO_VALUE = "no value here"
NO_PROBE = "No probe yet. Place one on a map, or add one under Probes and cuts."
NO_CUT = "No cut yet. Place one on a map."
TWO_ENDS = "runs between two points: drag its ends on the map, or type them in its form."
type _Half = tuple[float, list[float | None]]
"""One half of a map: the sign of r it is drawn at, and its values at the points asked."""
type _Drawn = Literal["map", "pair", "difference"]
"""The read that draws a map, whose scene names the reads of its marks and of its values."""
END_FIELDS: dict[str, tuple[int, int]] = {
    "end1_r_nm": (0, 0),
    "end1_z_nm": (0, 1),
    "end2_r_nm": (1, 0),
    "end2_z_nm": (1, 1),
}
"""A two-point cut's form's fields, each an end's index and its axis, 0 for r and 1 for z."""
CUT_REACH_NM = 5.0
"""How far a cut turned into one between two points reaches where no run is shown."""
SIDE_BY_SIDE = (
    "Side by side: select the group in the tree to open the second run's map beside this one."
)
TERMS = {
    "data": ["data-node"],
    "group": ["plot-group"],
    "deviations": ["switch"],
}
"""The glossary's terms each part of the forms names."""
LAYERS = ("surface", "contours", "outline")
TWO_RUNS: dict[str, str] = {
    "mirrored": "Mirrored",
    "side_by_side": "Side by side",
    "difference": "Difference",
    "relative": "Relative difference",
}
"""The four ways a map draws two runs compared, by the value its group holds."""
DIFFERENCES = ("difference", "relative")
"""The views of two runs that draw their difference, whose colours are centred on zero."""
SCALES = {"linear": "Linear", "log": "Log", "symlog": "Symmetric log"}
"""The colour scales a map takes, by the value its group holds."""
ARROW_HEAD = 0.25
"""An arrow's head: two strokes a quarter of its length, each turned 30° from its shaft."""
_HEAD_ANGLE = math.radians(30.0)
PERCENT = 100.0
"""A share in percent."""
FIGURES = 4
"""The significant figures of a value in a name."""
EVERY_FIGURE = 17
"""The figures at which no two unlike numbers read the same."""
MEASURED_SUFFIXES = (".csv", ".tsv", ".txt")
"""The suffixes a measured file's browser lists."""
MEASURED: dict[str, str] = {
    "x_column": "bias",
    "x_unit": "mV",
    "y_column": "current",
    "y_key": "current_A",
    "y_unit": "pA",
    "error_column": "",
    "error_unit": "pA",
}
"""A measured file's columns as a global group's form maps them until they are typed."""
EXPORTS: dict[str, dict[str, str]] = {
    "figure": {"pdf": "PDF", "svg": "SVG", "png": "PNG"},
    "width_mm": {"85": "85 mm", "175": "175 mm"},
    "dpi": {"300": "300 dpi", "600": "600 dpi"},
}
"""A saved figure's choices, by the part of a group's ``export`` each sets."""
MEASURES = {"average": "Average", "integral": "Integral"}
"""What a section plot reads over each section, by the value its group holds."""
_KEPT_STREAMLINES = 8
_STREAMLINES: list[
    tuple[weakref.ReferenceType[SolutionFields], str, tuple[float, ...], tuple[np.ndarray, ...]]
] = []
_STREAMLINES_LOCK = threading.Lock()


def node_id(branch: str, key: str) -> str:
    """Return a node's id in the frame: ``analysis/<branch>:<key>``."""
    return f"{NAME}/{branch}:{key}"


def _parts(node: str) -> tuple[str, str]:
    head, colon, key = node.partition(":")
    branch = head.removeprefix(f"{NAME}/")
    if not colon or branch == head or branch not in BRANCHES:
        raise InvalidValueError(f"Analysis's tree has no node {node}.")
    return branch, key


def _relative(project: Project, run: Path) -> str:
    try:
        return run.relative_to(project.root).as_posix()
    except ValueError:
        return run.as_posix()


def _time_of(run: Path, layout: str = "%Y-%m-%d %H:%M:%S UTC") -> str:
    try:
        stamp = (run / RUN_RECORD_FILENAME).stat().st_mtime
    except OSError:
        return ""
    return datetime.fromtimestamp(stamp, tz=UTC).strftime(layout)


def _number(value: object) -> float | None:
    if isinstance(value, bool) or not isinstance(value, int | float):
        return None
    return float(value) if math.isfinite(value) else None


def _free(prefix: str, held: Sequence[str]) -> str:
    count = 1
    while f"{prefix}{count}" in held:
        count += 1
    return f"{prefix}{count}"


def _validated(results: ResultsFile, **lists: object) -> ResultsFile:
    # The whole file with some of its parts replaced, checked as a file read is; a refusal says
    # the first thing the file refuses in plain words.
    dumped = results.model_dump(by_alias=True)
    for key, value in lists.items():
        dumped[key] = [
            each.model_dump() if isinstance(each, BaseModel) else each
            for each in cast("list[object]", value)
        ]
    try:
        return ResultsFile.model_validate(dumped)
    except ValidationError as error:
        raise InvalidValueError(said(error.errors()[0])) from None


KEPT_UNTIL = "The runs stay until you remove them in Settings › Runs and storage."  # noqa: RUF001
"""What a deleted study's node says of its runs."""


def _gone(study: str) -> str:
    return f"The study {study} is deleted."


def _own_runs(project: Project, gone: DeletedStudy) -> list[Path]:
    # A deleted study's runs less its sweeps' points, the newest first.
    own = set(gone.runs)
    return [run for run in project.runs.newest_first(gone.name, read=record_of) if run in own]


class _Run:
    """A run the tree lists: its folder, its study, its label and its sweep point, if one."""

    def __init__(self, folder: Path, study: str, label: str, *, point: bool = False) -> None:
        self.folder = folder
        self.study = study
        self.label = label
        self.point = point


def _results_held[F: Callable[..., object]](write: F) -> F:
    # A write reads the results, changes them and writes them: what another program changes
    # comes before its read or after its write, never between. Slow work, as writing a run's
    # fields file, stays outside: the other program's save is refused after a short wait.
    @functools.wraps(write)
    def held(
        self: AnalysisSide, context: Context, root: str, *args: object, **kwargs: object
    ) -> object:
        with project_of(context, root).results.changing():
            return write(self, context, root, *args, **kwargs)

    return cast(F, held)


class AnalysisSide:
    """Analysis's reads and writes, each over the project ``opened`` holds when it is called.

    The tree's nodes name what the results file holds by its id, and a run or a sweep it does not
    hold by its folder: ``run/<folder>`` and ``sweep/<folder>``.
    """

    def __init__(self, opened: Opened) -> None:
        self.opened = opened
        self.lock = threading.Lock()
        # The runs whose list of deviations is shown, by project folder and run folder: what no
        # file holds and no step takes back.
        self.unfolded: set[tuple[str, str]] = set()
        # The point of its sweep each map group draws, by project folder and group: what the
        # scrubber moves, which no file holds and no step takes back.
        self.scrubbed: dict[tuple[str, str], int] = {}
        # A measured file's columns as each global group's form maps them, by project folder and
        # group: what the next file sent is read by, which no file holds until it is added.
        self.columns: dict[tuple[str, str], dict[str, str]] = {}
        opened.forgets(self._forget)

    def _forget(self, root: Path) -> None:
        with self.lock:
            forget_folder((self.unfolded, self.scrubbed, self.columns), root)

    # -- the project and its results ---------------------------------------------------------

    @staticmethod
    def project(context: Context) -> Project:
        """Return the project open."""
        if context.project is None:
            raise InvalidValueError("No project is open. Open or create one first.")
        return context.project

    @staticmethod
    def results(project: Project, look: Look) -> ResultsFile:
        """Return the project's results file, refused in plain words where it does not read."""
        with refused(project, look):
            return project.results.read()

    @staticmethod
    def fields(project: Project, run: Path) -> SolutionFields:
        """Return a run's fields, writing its fields file first where it is not written."""
        found = AnalysisModel(project).fields(run, write=True)
        if found is None:
            raise InvalidValueError(
                f"The run {run.name}'s solve is not in the project's store. Solve it again."
            )
        return found

    def runs(self, project: Project, look: Look) -> list[_Run]:
        """Return each run of each study: its own runs newest first, then its sweeps' points.

        The runs of the deleted studies follow, while they are kept.
        """
        found: list[_Run] = []
        for study in project.items("study"):
            for run in project.runs.newest_first(study, read=record_of):
                found.append(_Run(run, study, _run_words(look, study, run)))
            for sweep in project.runs.sweeps(study):
                found += _points(project, look, study, sweep)
        for gone in project.runs.deleted(read=record_of):
            for run in _own_runs(project, gone):
                found.append(_Run(run, gone.name, _run_words(look, gone.name, run)))
            for sweep in gone.sweeps:
                found += _points(project, look, gone.name, sweep)
        _told_apart(found)
        return found

    def label_of(self, project: Project, look: Look, run: Path) -> str:
        """Return a run's name: its study with its bias or its sweep's values, and its time."""
        return self.labels_of(project, look, [run])[run]

    def labels_of(self, project: Project, look: Look, runs: Iterable[Path]) -> dict[Path, str]:
        """Return each run's name, as :meth:`label_of` gives it, from one reading of the project."""
        listed = {each.folder: each.label for each in self.runs(project, look)}
        return {run: listed.get(run, run.name) for run in runs}

    def entry_label(self, project: Project, look: Look, node: DataNode) -> str:
        """Return an entry's name: its label, else what it reads said."""
        if node.label:
            return node.label
        if isinstance(node, RunNode):
            try:
                runs = project.results.runs_of(node.id)
            except NanopnpError:
                runs = ()
            if runs:
                return self.label_of(project, look, runs[0])
            return f"{node.study}, no run yet" if node.study else "No run yet"
        if isinstance(node, SweepNode):
            folder = project.root / node.sweep
            return _sweep_words(look, _sweep_study(project, folder), folder)
        if isinstance(node, ComparisonNode):
            return _compared(project, look, node)
        if isinstance(node, SetNode):
            return f"{len(node.runs)} runs overlaid"
        if isinstance(node, DatasetNode):
            return f"Measured, {PurePosixPath(node.file).name}"
        return f"{node.of} revolved"

    def group_label(
        self, project: Project, look: Look, results: ResultsFile, group: PlotGroup
    ) -> str:
        """Return a plot group's name: its label, else what it draws and of which entry.

        The tree, the view's tab and the properties' head all name a group by it.
        """
        if group.label:
            return group.label
        if isinstance(group, GlobalGroup):
            named = listed_words([recorded_name(q) for q in group.quantities]) or "nothing"
            return f"{_initial(named)} against {self._swept(project, results, group)}"
        of = self._entry_words(project, look, results, group.data)
        if isinstance(group, MapGroup):
            return f"{_initial(quantity_name(group.quantity))} map, {of}"
        if isinstance(group, LineGroup):
            named = listed_words([quantity_name(q) for q in group.quantities]) or "nothing"
            cut = next((each for each in results.cuts if each.id == group.cut), None)
            along = "along lost cut" if cut is None else _along(cut)
            return f"{_initial(named)} {along}, {of}"
        if isinstance(group, SectionGroup):
            named = listed_words([quantity_name(q) for q in group.quantities]) or "nothing"
            return f"{_initial(named)}, section {group.measure}, {of}"
        return f"{_initial(quantity_name(group.quantity))} at probes, {of}"

    def _entry_words(self, project: Project, look: Look, results: ResultsFile, key: str) -> str:
        if key == SHOWN:
            return "shown run"
        found = next((node for node in results.data if node.id == key), None)
        return key if found is None else self.entry_label(project, look, found)

    def _swept(self, project: Project, results: ResultsFile, group: GlobalGroup) -> str:
        for key in group.data:
            node = next((each for each in results.data if each.id == key), None)
            if isinstance(node, SweepNode):
                axes = _swept_axes(project.root / node.sweep)
                if axes:
                    return listed_words([recorded_name(path.rsplit(".", 1)[-1]) for path in axes])
        return "swept value"

    def _study_of_entry(self, project: Project, results: ResultsFile, node: DataNode) -> str:
        # The study an entry belongs to, for Data grouped by study; "" where it belongs to none.
        if isinstance(node, RunNode):
            if node.study is not None:
                return node.study
            try:
                read = project.results.runs_of(node.id)
            except NanopnpError:
                return ""
            return self._listed_study(project, read[0]) if read else ""
        if isinstance(node, SweepNode):
            return _sweep_study(project, project.root / node.sweep)
        if isinstance(node, ComparisonNode | SetNode):
            return self._listed_study(project, project.root / node.runs[0])
        if isinstance(node, DatasetNode):
            return ""
        of = next((each for each in results.data if each.id == node.of), None)
        if of is None or isinstance(of, RevolutionNode):
            return ""
        return self._study_of_entry(project, results, of)

    def _listed_study(self, project: Project, run: Path) -> str:
        # The study of a run the tree lists; "" for one it does not.
        folder = run.resolve()
        listed = self.runs(project, Look())
        return next((each.study for each in listed if each.folder.resolve() == folder), "")

    # -- the reads ---------------------------------------------------------------------------

    def tools(self, context: Context) -> object:
        """Return Analysis's tools in their order, each with its title and topics."""
        return [
            ToolEntry(id=f"{NAME}:{noun}", title=title, topics=list(MAP_TOPICS)).model_dump(
                mode="json"
            )
            for noun, title in TOOLS.items()
        ]

    def tree(self, context: Context) -> object:
        """Return the tree of results: Data, Definitions, Probes and cuts, Quantities, Plot groups.

        The first read once a run reached its quantities writes the tree's defaults.
        """
        project = self.project(context)
        with refused(project, context.look):
            project.results.defaults()
        results = self.results(project, context.look)
        branches = [
            {
                "id": "data",
                "title": "Data",
                "nodes": self._data_nodes(project, results, context.look, marked=True),
            },
            {
                "id": "definitions",
                "title": "Definitions",
                "nodes": [
                    _node("definitions", name, name, "definition", actions=[_delete()])
                    for name in results.definitions.own
                ],
                "add": Action(id="add", label="Add definition").model_dump(mode="json"),
            },
            {
                "id": "marks",
                "title": "Probes and cuts",
                "nodes": [
                    _node(
                        "marks",
                        f"probe/{probe.id}",
                        _probe_label(probe),
                        "probe",
                        actions=[_delete()],
                    )
                    for probe in results.probes
                ]
                + [
                    _node("marks", f"cut/{cut.id}", _cut_label(cut), "cut", actions=[_delete()])
                    for cut in results.cuts
                ],
                "add": Action(id="add", label="Add probe").model_dump(mode="json"),
            },
            {
                "id": "quantities",
                "title": "Quantities",
                "nodes": [
                    _node(
                        "quantities",
                        key,
                        recorded_name(key),
                        "quantity",
                        actions=_moves(results.quantities, key),
                    )
                    for key in results.quantities
                ],
            },
            {
                "id": "groups",
                "title": "Plot groups",
                "nodes": [
                    {
                        **_node(
                            "groups",
                            f"{group.kind}/{group.id}",
                            self.group_label(project, context.look, results, group),
                            group.kind,
                            actions=[_delete()],
                        ),
                        "draws": _draws(results, group),
                    }
                    for group in results.plot_groups
                ],
                "add": Action(id="add", label="Add map").model_dump(mode="json"),
            },
        ]
        studies = project.items("study")
        empty = FormNote(
            id="no-run",
            tone="info",
            title="No results yet",
            lines=[NO_RUN],
            actions=[
                Action(id="runs", label="Open Runs") if studies else to_study(project),
            ],
        )
        return {"branches": branches, "empty": empty.model_dump(mode="json", exclude_none=True)}

    def _data_nodes(
        self, project: Project, results: ResultsFile, look: Look, *, marked: bool
    ) -> list[dict[str, Any]]:
        # Shown run first; then each study with its runs, newest first, and its sweeps with their
        # points; then what belongs to no study: the comparisons and the revolutions.
        runs = self.runs(project, look)
        # Each run out of date marked, where the tree asks: a chooser lists the names alone.
        old = {} if not marked else self._stale(project, [run.folder for run in runs], look)
        nodes = [
            self._entry_node(project, look, node, runs, old)
            for node in results.data
            if node.id == SHOWN
        ]
        entries = [node for node in results.data if node.id != SHOWN]
        named: dict[Path, list[RunNode]] = {}
        following: dict[str, list[RunNode]] = {}
        swept: dict[Path, list[SweepNode]] = {}
        for node in entries:
            if isinstance(node, RunNode) and node.run is not None:
                named.setdefault((project.root / node.run).resolve(), []).append(node)
            elif isinstance(node, RunNode) and node.study is not None:
                following.setdefault(node.study, []).append(node)
            elif isinstance(node, SweepNode):
                swept.setdefault((project.root / node.sweep).resolve(), []).append(node)
        placed: set[str] = set()

        def entry(node: DataNode) -> dict[str, Any]:
            placed.add(node.id)
            return self._entry_node(project, look, node, runs, old)

        listed = [
            (study, f"Study {study}", project.runs.sweeps(study))
            for study in project.items("study")
        ]
        listed += [
            (gone.name, f"Study {gone.name}, deleted", gone.sweeps)
            for gone in project.runs.deleted(read=record_of)
        ]
        for study, title, sweeps in listed:
            held = [entry(node) for node in following.get(study, [])]
            for run in runs:
                if run.point or run.study != study:
                    continue
                saved = named.get(run.folder.resolve())
                held += (
                    [entry(node) for node in saved]
                    if saved
                    else [self._run_node(project, run, old)]
                )
            for sweep in sweeps:
                saved_sweeps = swept.get(sweep.resolve())
                if saved_sweeps:
                    held += [entry(node) for node in saved_sweeps]
                    continue
                held.append(
                    _node(
                        "data",
                        f"sweep/{_relative(project, sweep)}",
                        _sweep_words(look, study, sweep),
                        "sweep",
                        actions=_sweep_actions(),
                        nodes=[
                            self._run_node(project, p, old)
                            for p in _points(project, look, study, sweep)
                        ],
                    )
                )
            if held:
                nodes.append(_node("data", f"study/{study}", title, "data", tool=None, nodes=held))
        # Run entries of a sweep's point, of a lost run or following the project's newest, then
        # the comparisons, the sets, the revolutions and the measured files.
        order = {"run": 0, "sweep": 1, "comparison": 2, "set": 3, "revolution": 4, "dataset": 5}
        rest = sorted(
            (node for node in entries if node.id not in placed), key=lambda n: order[n.kind]
        )
        nodes += [self._entry_node(project, look, node, runs, old) for node in rest]
        return nodes

    def _run_node(self, project: Project, run: _Run, old: Mapping[Path, str]) -> dict[str, Any]:
        mark, word, count = _deviation_mark(project, run.folder)
        return _node(
            "data",
            f"run/{_relative(project, run.folder)}",
            run.label,
            "run",
            mark=mark,
            word=word,
            count=count,
            stale=old.get(run.folder),
            actions=[
                Action(id="show", label="Show"),
                Action(id="compare", label="Compare with shown"),
                Action(id="overlay", label="Overlay on shown"),
                Action(id="map", label="Plot map"),
                Action(id="line", label="Plot along axis"),
                Action(id="section", label="Plot over sections"),
                Action(id="revolve", label="Turn in 3D"),
            ],
        )

    def _entry_node(
        self,
        project: Project,
        look: Look,
        node: DataNode,
        runs: list[_Run],
        old: Mapping[Path, str],
    ) -> dict[str, Any]:
        label = self.entry_label(project, look, node)
        actions: list[Action] = []
        mark: str | None = None
        word: str | None = None
        count: int | None = None
        stale: str | None = None
        children: list[dict[str, Any]] = []
        if isinstance(node, RunNode):
            if node.id == SHOWN:
                label = f"Shown: {label}"
                if node.run is not None:
                    actions.append(Action(id="follow", label="Follow newest"))
            else:
                actions.append(Action(id="show", label="Show"))
                actions.append(Action(id="compare", label="Compare with shown"))
                actions.append(Action(id="overlay", label="Overlay on shown"))
            actions += [
                Action(id="map", label="Plot map"),
                Action(id="line", label="Plot along axis"),
                Action(id="section", label="Plot over sections"),
                Action(id="revolve", label="Turn in 3D"),
            ]
            try:
                read = project.results.runs_of(node.id)
            except NanopnpError:
                read = ()
            if read:
                mark, word, count = _deviation_mark(project, read[0])
                stale = old.get(read[0])
        elif isinstance(node, SweepNode):
            actions += _sweep_actions()
            points = _points(project, look, "", project.root / node.sweep)
            members = {run.folder.resolve() for run in points}
            children = [
                self._run_node(project, run, old)
                for run in runs
                if run.point and run.folder.resolve() in members
            ]
        elif isinstance(node, ComparisonNode):
            actions.append(Action(id="map", label="Plot map"))
            actions.append(Action(id="section", label="Plot over sections"))
        elif isinstance(node, SetNode):
            actions.append(Action(id="line", label="Plot along axis"))
            actions.append(Action(id="section", label="Plot over sections"))
            actions.append(Action(id="global", label="Plot current against bias"))
        elif isinstance(node, DatasetNode):
            actions.append(Action(id="global", label="Plot measured points"))
        if node.id != SHOWN:
            actions.append(_delete())
        return _node(
            "data",
            node.id,
            label,
            node.kind,
            mark=mark,
            word=word,
            count=count,
            stale=stale,
            actions=actions,
            nodes=children,
        )

    def _stale(self, project: Project, runs: Sequence[Path], look: Look) -> dict[Path, str]:
        # What makes each of the runs out of date in words, of those that are.
        found = self.opened.outdated.of(project, tuple(runs))
        return {run: f"{stale_words(each, look)}." for run, each in found.items() if each.stale}

    def _stale_line(self, project: Project, runs: Sequence[Path], look: Look) -> str | None:
        # The one line over what draws the runs: the first of them out of date, and why.
        old = self._stale(project, runs, look)
        first = next((run for run in runs if run in old), None)
        if first is None:
            return None
        if len(runs) == 1:
            return f"Out of date. {old[first]}"
        if len(old) == len(runs):
            counted = "Both runs" if len(runs) == 2 else f"All {len(runs)} runs"
        else:
            counted = f"{len(old)} of the {len(runs)} runs"
        verb = "is" if len(old) == 1 else "are"
        named = "" if len(old) == len(runs) else f", first {self.label_of(project, look, first)}"
        return f"{counted} drawn {verb} out of date{named}. {old[first]}"

    def _drawn_runs(
        self, project: Project, look: Look, group: str, view: Mapping[str, str]
    ) -> list[Path]:
        # The runs a view's read draws: a group's, one side's alone of two, the point of a sweep a
        # map holds; the shown run where the view is no group's.
        if not group:
            return list(self._shown_runs(project))
        held = _plot_group(self.results(project, look), group)
        entries = held.data if isinstance(held, GlobalGroup) else [held.data]
        runs = [run for entry in entries for run in project.results.runs_of(entry)]
        if isinstance(held, MapGroup) and runs:
            node = _entry(self.results(project, look), held.data)
            if isinstance(node, SweepNode):
                return [runs[self.point_of(project, group, len(runs))]]
            side = view.get("side", "") or ("first" if held.view == "side_by_side" else "")
            if isinstance(node, ComparisonNode) and side:
                return runs[:1] if side == "first" else runs[1:]
        return list(dict.fromkeys(runs))

    def _dated(self, read: Callable[..., Any]) -> Callable[..., Any]:
        # A view's read whose scene says over it what makes the runs it draws out of date.
        @functools.wraps(read)
        def scene(context: Context, group: str = "", **view: str) -> object:
            drawn = read(context, group, **view) if group else read(context, **view)
            project = self.project(context)
            try:
                line = self._stale_line(
                    project, self._drawn_runs(project, context.look, group, view), context.look
                )
            except NanopnpError:
                return drawn
            if isinstance(drawn, Arrays):
                return Arrays(head={**drawn.head, "stale": line}, arrays=drawn.arrays)
            return {**drawn, "stale": line} if isinstance(drawn, dict) else drawn

        return scene

    def pane(self, context: Context, item: str, tool: str) -> object:
        """Return the form of ``tool`` for the node ``item``."""
        project = self.project(context)
        noun = _noun(tool)
        branch, key = _parts(item)
        if BRANCHES[branch][1] != noun:
            raise InvalidValueError(f"The node {item} is shown by {BRANCHES[branch][1]}'s form.")
        results = self.results(project, context.look)
        builders: dict[str, Callable[[Context, Project, ResultsFile, str], list[FormSection]]] = {
            "data": self._data_form,
            "definitions": _definition_form,
            "marks": _marks_form,
            "quantities": _quantities_form,
            "group": self._group_form,
        }
        with refused(project, context.look):
            sections = builders[noun](context, project, results, key)
        return ServedForm(sections=sections).shown_in(context.look).model_dump(mode="json")

    def map(self, context: Context, group: str, **view: str) -> Arrays:
        """Return a map group's scene: its quantity over its entry's run, with its layers.

        A sweep draws the point the scrubber holds on one scale over every point: the group's
        range, else the lowest and highest nodal value over the sweep's points. Two runs compared
        are drawn as the group's view says: mirrored, the first's side alone, or the difference.
        """
        project = self.project(context)
        found = self._group(project, context.look, group, MapGroup)
        with refused(project, context.look):
            node = _entry(self.results(project, context.look), found.data)
            if isinstance(node, ComparisonNode):
                if found.view in DIFFERENCES:
                    return self.difference(context, group, **view)
                return self.pair(context, group, **view)
            if isinstance(node, RevolutionNode):
                raise InvalidValueError(
                    f"The group {group} draws a revolution, which its 3D view shows. Select it "
                    "in the tree to open that view."
                )
            runs = project.results.runs_of(found.data)
            if not runs:
                raise InvalidValueError(f"The entry {found.data} reads no run yet. Run its study.")
            run = runs[self.point_of(project, group, len(runs))]
            fields = self.fields(project, run)
            colours = self._colours(project, context.look, found, node, scenes.colours_of(view))
            drawn = scenes.field(
                fields,
                found.quantity,
                look=context.look,
                colours=colours,
                marks=f"{NAME}/marks",
                values=f"{NAME}/value",
                topics=MAP_TOPICS,
                names=_names(run),
            )
            if isinstance(node, SweepNode):
                drawn = _titled(drawn, self.label_of(project, context.look, run))
            results = self.results(project, context.look)
            choosers = self.choosers(project, context.look, results, found)
        return _chosen(_layered(drawn, ((fields, 1.0),), found, results.cuts), choosers)

    def pair(self, context: Context, group: str, side: str = "", **view: str) -> Arrays:
        """Return a comparison's two runs on one bar: mirrored, or one ``side`` of the two.

        Mirrored, the first run is drawn at negative r beside the second; ``side``, ``first`` or
        ``second``, draws that run alone, as side by side draws each of two maps.
        """
        project = self.project(context)
        found = self._group(project, context.look, group, MapGroup)
        if side not in ("", "first", "second"):
            raise InvalidValueError(f"A side is first or second, not {side}.")
        with refused(project, context.look):
            results = self.results(project, context.look)
            node = _entry(results, found.data)
            if not isinstance(node, ComparisonNode):
                raise InvalidValueError(f"The group {group} draws no two runs compared.")
            runs = project.results.runs_of(found.data)
            first, second = (self.fields(project, run) for run in runs)
            colours = self._colours(project, context.look, found, node, scenes.colours_of(view))
            names = _names(runs[0])
            alone = not side and found.view == "side_by_side"
            if alone:
                side = "first"
            if side:
                one, other = (first, second) if side == "first" else (second, first)
                drawn = scenes.field(
                    one,
                    found.quantity,
                    look=context.look,
                    window_nm=pore_window(first, second),
                    colours=colours,
                    marks=f"{NAME}/pair_marks",
                    values=f"{NAME}/pair_value",
                    topics=MAP_TOPICS,
                    names=names,
                    others=(other,),
                )
                run = runs[0] if side == "first" else runs[1]
                drawn = _layered(
                    _titled(drawn, self.label_of(project, context.look, run)),
                    ((one, 1.0),),
                    found,
                    results.cuts,
                )
                if alone:
                    drawn = _noted(drawn, SIDE_BY_SIDE)
                return _chosen(drawn, self.choosers(project, context.look, results, found))
            drawn = scenes.mirrored(
                first,
                second,
                found.quantity,
                look=context.look,
                colours=colours,
                marks=f"{NAME}/pair_marks",
                values=f"{NAME}/pair_value",
                topics=MAP_TOPICS,
                names=names,
            )
            choosers = self.choosers(project, context.look, results, found)
        return _chosen(
            _layered(drawn, ((first, -1.0), (second, 1.0)), found, results.cuts), choosers
        )

    def difference(self, context: Context, group: str, **view: str) -> Arrays:
        """Return a comparison's second run less its first, with its contours and the outline.

        The group's arrows and streamlines are the first run's, as a saved figure draws them.
        A group whose view is ``relative`` draws the difference over the first's magnitude, in
        percent, divided by its floor where the first is smaller.
        """
        project = self.project(context)
        found = self._group(project, context.look, group, MapGroup)
        with refused(project, context.look):
            results = self.results(project, context.look)
            node = _entry(results, found.data)
            if not isinstance(node, ComparisonNode):
                raise InvalidValueError(f"The group {group} draws no two runs compared.")
            runs = project.results.runs_of(found.data)
            first, second = (self.fields(project, run) for run in runs)
            drawn = scenes.difference(
                first,
                second,
                found.quantity,
                look=context.look,
                cells=MAP_CELLS,
                colours=self._colours(project, context.look, found, node, scenes.colours_of(view)),
                marks=f"{NAME}/difference_marks",
                values=f"{NAME}/difference_value",
                topics=MAP_TOPICS,
                names=_names(runs[0]),
                relative=found.view == "relative",
                floor=found.relative_floor,
                contours=found.layers.contours,
            )
            labels = self.labels_of(project, context.look, runs)
            choosers = self.choosers(project, context.look, results, found)
        drawn = _noted(drawn, f"First: {labels[runs[0]]}. Second: {labels[runs[1]]}.")
        layered = _layered(drawn, ((first, 1.0),), found, results.cuts, of_first=True)
        return _chosen(layered, choosers)

    def revolved(self, context: Context, group: str, **view: str) -> Arrays:
        """Return a map group over a revolution: its quantity revolved about the axis.

        The cut faces are parted by the mesh's materials, each drawn as the group's materials
        say; a material the field does not map is drawn from its own elements, with no value.
        """
        project = self.project(context)
        found = self._group(project, context.look, group, MapGroup)
        with refused(project, context.look):
            node = _entry(self.results(project, context.look), found.data)
            if not isinstance(node, RevolutionNode):
                raise InvalidValueError(f"The group {group} draws no revolution.")
            runs = project.results.runs_of(found.data)
            if not runs:
                raise InvalidValueError(f"The entry {found.data} reads no run yet. Run its study.")
            return scenes.revolved(
                self.fields(project, runs[0]),
                found.quantity,
                look=context.look,
                colours=self._colours(project, context.look, found, node, scenes.colours_of(view)),
                topics=SCENE_TOPICS,
                names=_names(runs[0]),
                mesh=project.results.mesh(runs[0]),
                looks={**found.materials, scenes.BOUNDARY: found.boundary},
                titles=DOMAINS,
                shown=(found.layers.surface, found.layers.outline),
            )

    def point(self, context: Context, group: str, **_view: str) -> object:
        """Return a point group's plot: its quantity at each of its probes over its sweep's points.

        A field is read where it is located; another name is a definition, evaluated over each
        point by the results' definitions.
        """
        project = self.project(context)
        found = self._group(project, context.look, group, PointGroup)
        results = self.results(project, context.look)
        with refused(project, context.look):
            node = _entry(results, found.data)
            folder = project.root / cast("SweepNode", node).sweep
            try:
                members = [m for m in read_members(folder) if m.directory is not None]
            except SweepCollectionError as error:
                raise InvalidValueError(f"The sweep {node.id} reads no point: {error}") from None
            runs = project.results.runs_of(found.data)
            probes = [p for key in found.probes for p in results.probes if p.id == key]
            read = self._at_probes(project, context.look, found, runs, probes)
            unit, factor = read[1]
            values = tuple(
                (
                    _probe_label(probe),
                    tuple(float(at[k]) * factor for at in read[0]),
                )
                for k, probe in enumerate(probes)
            )
            name = field_title(found.quantity, _names(runs[0])) if runs else found.quantity
            chart = point_chart(
                tuple(member.row() for member in members),
                values,
                name,
                unit,
                look=context.look,
                units=swept_units(folder),
                label=found.label,
            )
        scene = scenes.plot(chart, look=context.look, topics=SCENE_TOPICS)
        scene["choosers"] = self.choosers(project, context.look, results, found)
        return scene

    def _at_probes(
        self,
        project: Project,
        look: Look,
        group: PointGroup,
        runs: Sequence[Path],
        probes: Sequence[Probe],
    ) -> tuple[list[np.ndarray], tuple[str, float]]:
        import numpy as np

        r, z = _places(probes)
        try:
            found = [self.fields(project, run).locate(r, z).read(group.quantity) for run in runs]
        except UnknownNameError:
            values = project.results.values(group.data, group.quantity, r, z) if runs else ()
            return [np.asarray(each, dtype=np.float64) for each in values], ("", 1.0)
        return [np.asarray(each, dtype=np.float64) for each in found], scenes.display_of(
            group.quantity, look
        )

    def choosers(
        self, project: Project, look: Look, results: ResultsFile, group: PlotGroup
    ) -> list[Any]:
        """Return the choices a group's views draw in their strips.

        Each map, line, section and point group chooses its data entry, listed as *Data* lists
        it: a map or a line the shown run, each study's runs and sweeps, the comparisons, sets
        and revolutions; a section group no revolution; a point group the sweeps; a ``global``
        group checks each of its sweeps, runs, sets and measured files. A map
        over a sweep chooses the point the scrubber holds, and one over two runs compared how it
        draws them.
        """
        root = str(project.root)
        if isinstance(group, GlobalGroup):
            # Its sweeps and runs, each checked or not, as its form lists them.
            return [
                scenes.chooser(
                    "data",
                    "Data",
                    "",
                    [
                        (f"data:{node.id}", self.entry_label(project, look, node))
                        for node in results.data
                        if isinstance(node, RunNode | SweepNode | SetNode | DatasetNode)
                    ],
                    write=f"{NAME}/set",
                    context={
                        "root": root,
                        "item": node_id("groups", f"global/{group.id}"),
                        "tool": f"{NAME}:group",
                    },
                    key="action",
                    checked=[f"data:{key}" for key in group.data],
                )
            ]
        kinds = {"sweep"} if isinstance(group, PointGroup) else {"run", "comparison", "revolution"}
        if isinstance(group, MapGroup):
            kinds.add("sweep")
        elif isinstance(group, LineGroup):
            kinds.add("set")
        elif isinstance(group, SectionGroup):
            kinds = {"run", "sweep", "comparison", "set"}
        listed: list[tuple[str, str]] = []

        def walk(nodes: Sequence[dict[str, Any]]) -> None:
            for node in nodes:
                if node.get("icon") in kinds:
                    listed.append((_parts(node["id"])[1], node["label"]))
                walk(node.get("nodes", ()))

        walk(self._data_nodes(project, results, look, marked=False))
        if all(value != group.data for value, _ in listed):
            listed.insert(0, (group.data, self._entry_words(project, look, results, group.data)))
        found = [
            scenes.chooser(
                "data",
                "Data",
                group.data,
                listed,
                write=f"{NAME}/choose",
                context={"root": root, "group": group.id},
                key="data",
            )
        ]
        if not isinstance(group, MapGroup):
            return found
        node = next((each for each in results.data if each.id == group.data), None)
        if isinstance(node, SweepNode):
            folder = project.root / node.sweep
            points = _points(project, look, _sweep_study(project, folder), folder)
            if points:
                found.append(
                    scenes.chooser(
                        "point",
                        "Point",
                        str(self.point_of(project, group.id, len(points))),
                        [(str(k), point.label) for k, point in enumerate(points)],
                        write=f"{NAME}/scrub",
                        context={"root": root, "group": group.id},
                        key="point",
                    )
                )
        elif isinstance(node, ComparisonNode):
            found.append(
                scenes.chooser(
                    "view",
                    "Two runs",
                    group.view or "mirrored",
                    list(TWO_RUNS.items()),
                    write=f"{NAME}/set",
                    context={
                        "root": root,
                        "item": node_id("groups", f"map/{group.id}"),
                        "tool": f"{NAME}:group",
                        "field": "view",
                    },
                    key="value",
                )
            )
        return found

    def point_of(self, project: Project, group: str, count: int) -> int:
        """Return the point of a group's sweep the scrubber holds, 0 until it is moved."""
        held = self.scrubbed.get((str(project.root), group), 0)
        return max(0, min(held, count - 1))

    def _colours(
        self,
        project: Project,
        look: Look,
        group: MapGroup,
        node: DataNode,
        colours: dict[str, scenes.BarColours],
    ) -> dict[str, scenes.BarColours]:
        relative = group.view == "relative"
        unit, factor = scenes.display_of(group.quantity, look)
        # A range typed under another unit goes first, or it would hide the group's own.
        chosen = colours.get("field", scenes.BarColours()).within("%" if relative else unit)
        palette = chosen.palette or group.colour_map
        # A read that sets an end alone names no scale, and leaves the group's.
        kind = chosen.kind or group.scale
        ends = chosen.typed
        if ends is None:
            span = group.range
            if span is None and isinstance(node, SweepNode):
                span = project.results.scale_of(group.data, group.quantity)
            if span is not None:
                # A relative difference's range is a fraction, drawn in percent.
                shown = scenes.PERCENT if relative else factor
                ends = (span[0] * shown, span[1] * shown)
        low, high = (None, None) if ends is None else ends
        return {
            **colours,
            "field": scenes.BarColours(
                palette=palette, kind=kind, low=low, high=high, width=chosen.width
            ),
        }

    def line(self, context: Context, group: str, **_view: str) -> object:
        """Return a line group's plot: each quantity along its cut, a series per run."""
        project = self.project(context)
        found = self._group(project, context.look, group, LineGroup)
        with refused(project, context.look):
            results = self.results(project, context.look)
            cut = next(each for each in results.cuts if each.id == found.cut)
            runs = project.results.runs_of(found.data)
            if not runs:
                raise InvalidValueError(f"The entry {found.data} reads no run yet. Run its study.")
            names = _names(runs[0])
            labels = self.labels_of(project, context.look, runs)
            pairs = tuple((labels[run], self.fields(project, run)) for run in runs)
            chart = stacked(
                tuple(
                    cut_chart(pairs, quantity, cut=cut, names=names, look=context.look)
                    for quantity in found.quantities or ["potential"]
                ),
                label=found.label,
            )
            choosers = self.choosers(project, context.look, results, found)
        scene = scenes.plot(chart, look=context.look, topics=SCENE_TOPICS)
        scene["choosers"] = choosers
        return scene

    def global_(self, context: Context, group: str, **_view: str) -> object:
        """Return a global group's plot: each of its quantities over its sweeps' points and runs.

        A point or a run clicked sets the shown run.
        """
        project = self.project(context)
        found = self._group(project, context.look, group, GlobalGroup)
        results = self.results(project, context.look)
        sweeps: list[GlobalSweep] = []
        runs: list[GlobalRun] = []
        measured: list[GlobalDataset] = []
        lost: list[str] = []
        with refused(project, context.look):
            for entry in found.data:
                node = _entry(results, entry)
                if isinstance(node, SweepNode):
                    folder = project.root / node.sweep
                    try:
                        members = read_members(folder)
                    except SweepCollectionError as error:
                        lost.append(
                            f"{self.entry_label(project, context.look, node)} is not drawn. {error}"
                        )
                        continue
                    sweeps.append(
                        GlobalSweep(
                            self.entry_label(project, context.look, node),
                            tuple(member.row() for member in members),
                            tuple(
                                None
                                if member.directory is None
                                else _relative(
                                    project, project.runs.member(folder, member.directory)
                                )
                                for member in members
                            ),
                            swept_units(folder),
                        )
                    )
                elif isinstance(node, DatasetNode):
                    try:
                        read = project.results.dataset(entry)
                    except MissingFileError:
                        lost.append(
                            f"The measured file {node.file} is not in the project. Add it again."
                        )
                        continue
                    measured.append(
                        GlobalDataset(
                            self.entry_label(project, context.look, node),
                            read.x_key,
                            read.y_key,
                            tuple(float(x) for x in read.x),
                            tuple(float(y) for y in read.y),
                            None if read.error is None else tuple(float(e) for e in read.error),
                        )
                    )
                elif isinstance(node, RunNode | SetNode):
                    held = project.results.runs_of(entry)
                    labels = self.labels_of(project, context.look, held)
                    for run in held:
                        record = held_record(run)
                        if record is not None:
                            runs.append(
                                GlobalRun(
                                    labels[run],
                                    record.quantities,
                                    _relative(project, run),
                                )
                            )
            residuals = project.results.residuals(found.id) if found.residuals else ()
            drawn = [
                global_chart(
                    tuple(sweeps),
                    tuple(runs),
                    quantity,
                    look=context.look,
                    label=found.label,
                    datasets=tuple(measured),
                    notes=(
                        *lost,
                        *self._residual_notes(
                            context, project, results, residuals, quantity, sweeps
                        ),
                    ),
                )
                for quantity in found.quantities or ["current_A"]
            ]
            chart = stacked(tuple(each for each, _ in drawn), label=found.label)
            picks = (
                drawn[0][1]
                if len(drawn) == 1
                else {
                    f"{index}-{ident}": keys
                    for index, (_, held) in enumerate(drawn)
                    for ident, keys in held.items()
                }
            )
        scene = scenes.plot(
            chart,
            look=context.look,
            topics=SCENE_TOPICS,
            picks=picks,
            pick=f"{NAME}/picked",
            context={"root": str(project.root)},
        )
        scene["choosers"] = self.choosers(project, context.look, results, found)
        return scene

    def export(self, context: Context, group: str, kind: str = "figure", **_view: str) -> Arrays:
        """Return a plot group saved as its figure or as its data: one file, as bytes.

        ``kind`` is ``figure``, drawn by the plotting library as the group's ``export`` says, a
        positive value in the colour that the setting *Charge colours* gives it, or
        ``data``, its numbers in SI; the array ``file`` holds the file's bytes and the head its
        ``name``. A map over a sweep saves the point the scrubber holds.
        """
        import numpy as np

        project = self.project(context)
        if kind not in ("figure", "data"):
            raise InvalidValueError(f"A plot group is saved as its figure or its data, not {kind}.")
        results = self.results(project, context.look)
        found = _plot_group(results, group)
        with refused(project, context.look):
            point = self._saved_point(project, results, found)
            with tempfile.TemporaryDirectory(prefix="nanopnp-export-") as folder:
                if kind == "figure":
                    path = Path(folder) / f"{group}.{found.export.figure}"
                    project.results.export_figure(
                        group, path, point=point, positive=context.look.positive
                    )
                else:
                    plotted = "npz" if isinstance(found, MapGroup) else "csv"
                    path = Path(folder) / f"{group}.{found.export.data or plotted}"
                    project.results.export_data(group, path, point=point)
                held = np.frombuffer(path.read_bytes(), dtype=np.uint8).copy()
        return Arrays(head={"name": path.name, "kind": kind}, arrays={"file": held})

    def _saved_point(self, project: Project, results: ResultsFile, group: PlotGroup) -> int:
        # The point of its sweep a map saves, its script reads and its notebook opens: the
        # scrubber's; a group of another kind draws every point.
        node = _entry(results, group.data) if isinstance(group, MapGroup) else None
        if not isinstance(node, SweepNode):
            return 0
        return self.point_of(project, group.id, len(project.results.runs_of(node.id)))

    def python(self, context: Context, group: str, **_view: str) -> object:
        """Return a plot group's script, which *Copy Python* copies, and the name of its group.

        The script reads the group by its id and saves its figure; a map over a sweep reads the
        point the scrubber holds. A group over a revolution is refused, as :meth:`notebook`
        refuses it: a script draws the flat map, not what its view shows.
        """
        project = self.project(context)
        results = self.results(project, context.look)
        found = _scripted_group(results, group)
        with refused(project, context.look):
            point = self._saved_point(project, results, found)
            script = project.results.script(group, point=point, positive=context.look.positive)
        return {"script": script, "name": self.group_label(project, context.look, results, found)}

    def notebook(self, context: Context, root: str, group: str) -> object:
        """Write a plot group's notebook where none is there, and answer its file.

        The notebook is ``notebooks/<group>.py`` in the project; one written before, as the user
        may since have changed it, is kept as it is. The project's notebook server is started
        where none runs, and this waits for none of it: :meth:`notebook_address` gives the
        address. Answers ``{file}``, relative to the project.
        """
        project = project_of(context, root)
        results = self.results(project, context.look)
        found = _scripted_group(results, group)
        # Refused before anything is written: without Marimo the notebook would not open.
        require_marimo()
        path = project.root / NOTEBOOKS_FOLDER / f"{found.id}.py"
        if not path.exists():
            with refused(project, context.look):
                text = project.results.notebook(
                    group,
                    point=self._saved_point(project, results, found),
                    positive=context.look.positive,
                )
            path.parent.mkdir(exist_ok=True)
            # Made exclusively, so that a notebook written meanwhile by another hand is kept.
            with contextlib.suppress(FileExistsError), path.open("x", encoding="utf-8") as file:
                file.write(text)
        key = (NOTEBOOK_TOPIC, project.root)
        self.opened.notebooks.start(
            project.root, lambda: self.opened.later(key, 0.0, lambda: (NOTEBOOK_TOPIC,))
        )
        return {"file": path.relative_to(project.root).as_posix()}

    def notebook_address(self, context: Context, root: str, file: str) -> object:
        """Return where Marimo serves a notebook that :meth:`notebook` answered, without a wait.

        Answers ``{address, refused}``, each None while the project's server starts:
        :data:`NOTEBOOK_TOPIC` names its end. ``refused`` says why it did not start.
        """
        project = project_of(context, root)
        address, why = self.opened.notebooks.address(project.root, PurePosixPath(file).name)
        return {"address": address, "refused": why}

    def _residual_notes(
        self,
        context: Context,
        project: Project,
        results: ResultsFile,
        residuals: Sequence[DatasetResiduals],
        quantity: str,
        sweeps: Sequence[GlobalSweep],
    ) -> list[str]:
        # Each measured file's residuals against each line of a sweep the plot draws, simulated
        # less measured, in the quantity's display unit: what they are read from, and their sums.
        unit, factor = scenes.display_of(quantity, context.look)
        look = context.look
        notes = []
        for found in residuals:
            node = _entry(results, found.dataset)
            if not isinstance(node, DatasetNode) or node.y.key != quantity:
                continue
            line = self.entry_label(project, context.look, _entry(results, found.sweep))
            if found.line:
                own = [sweep for sweep in sweeps if sweep.label == line]
                rows = [row for sweep in own for row in sweep.rows]
                units = own[0].units if own else {}
                line = f"{line}, {group_words(look, found.line, rows, units)}"
            head = f"{self.entry_label(project, context.look, node)} against {line}"
            held = found.residuals
            if not held.count:
                notes.append(f"{head}: no measured point lies between the line's ends.")
                continue
            chi = "" if held.chi_square is None else f", χ² {look.text(held.chi_square, '')}"
            notes.append(
                f"{head}, simulated less measured: RMSE {look.text(held.rmse * factor, unit)}, "
                f"MAE {look.text(held.mae * factor, unit)}, largest "
                f"{look.text(held.largest * factor, unit)}{chi}. {held.count} "
                f"point{'' if held.count == 1 else 's'} read, {held.left_out} beyond the line's "
                "ends."
            )
        return notes

    def section(self, context: Context, group: str, **_view: str) -> object:
        """Return a section group's plot: each quantity over the sections against z, per run.

        Each quantity's average or integral over the sections ``z = z₀`` is a panel; with
        ``current``, a last panel draws the current through nine sections between the membrane's
        faces, each by the indicator form, and says how far each is from the run's.
        """
        project = self.project(context)
        found = self._group(project, context.look, group, SectionGroup)
        with refused(project, context.look):
            results = self.results(project, context.look)
            runs = project.results.runs_of(found.data)
            if not runs:
                raise InvalidValueError(f"The entry {found.data} reads no run yet. Run its study.")
            names = _names(runs[0])
            labels = self.labels_of(project, context.look, runs)
            pairs = tuple((labels[run], self.fields(project, run)) for run in runs)
            charts = [
                section_chart(pairs, quantity, found.measure, look=context.look, names=names)
                for quantity in found.quantities or ["potential"]
            ]
            if found.current:
                charts.append(self._section_currents(project, context.look, runs))
            chart = stacked(tuple(charts), label=found.label)
            choosers = self.choosers(project, context.look, results, found)
        scene = scenes.plot(chart, look=context.look, topics=SCENE_TOPICS)
        scene["choosers"] = choosers
        return scene

    def _section_currents(self, project: Project, look: Look, runs: Sequence[Path]) -> Chart:
        held = []
        notes = []
        labels = self.labels_of(project, look, runs)
        for run in runs:
            label = labels[run]
            try:
                currents = project.results.section_currents(run)
            except NanopnpError as error:
                notes.append(f"{label}: no current through its sections. {error}")
                continue
            record = held_record(run)
            departure = None if record is None else currents.departure(record.quantities)
            held.append((label, currents, departure))
        return section_current_chart(tuple(held), look=look, notes=tuple(notes))

    def marks(
        self,
        context: Context,
        group: str = "",
        side: str = "",
        *,
        drawn: _Drawn = "map",
        **_view: str,
    ) -> object:
        """Return a map's marks: the file's probes, each with the map's value there, and cuts.

        A probe reads what the map draws at its place: the run it shows, a sweep's point the
        scrubber holds, the ``side`` of a pair, or the difference. A mirrored map marks it on
        both halves, each with its own run's value (WB-63), and once on the axis, with both.
        ``drawn`` is the read whose scene names these marks: an open map keeps its drawing after
        its group's view is set, until its views are opened again.

        A cut along r or z is a mark the map moves, one along z marked on both halves of a
        mirrored map; the file's last cut between two points has its ends as the map's two
        grips, its line the scene's layer ``cut/<id>``.
        """
        project = self.project(context)
        results = self.results(project, context.look)
        found = next((each for each in results.plot_groups if each.id == group), None)
        halves: list[_Half] = []
        unit = ""
        if isinstance(found, MapGroup) and results.probes:
            try:
                places = _places(results.probes)
                halves, unit = self._drawn_at(
                    project, context.look, results, found, side, drawn, places
                )
            except NanopnpError:
                halves = []
        halves = halves or [(1.0, [None] * len(results.probes))]

        def said(value: float | None) -> str:
            return NO_VALUE if value is None else context.look.text(value, unit)

        probes: list[dict[str, object]] = []
        for k, probe in enumerate(results.probes):
            read = [(sign, values[k]) for sign, values in halves]
            texts = [said(value) for _, value in read]
            if len(read) > 1 and probe.r_nm == 0.0:
                # The halves meet on the axis: one mark says each run's value, the left's first.
                read, texts = read[-1:], [f"{texts[0]} on the left, {texts[1]} on the right"]
            probes += [
                {
                    "r_nm": sign * probe.r_nm,
                    "z_nm": probe.z_nm,
                    "value": value,
                    "text": f"{_probe_label(probe)}: {text}",
                }
                for (sign, value), text in zip(read, texts, strict=True)
            ]
        halved = isinstance(found, MapGroup) and _halved(results, found, side, drawn)
        cuts = [
            {
                "id": cut.id,
                "axis": cut.axis,
                "at_nm": cut.at_nm,
                "text": _cut_label(cut),
                "mirrored": halved and cut.axis == "r",
            }
            for cut in results.cuts
            if cut.axis != "points"
        ]
        writes = {"probe": f"{NAME}/probe", "cut": f"{NAME}/cut"}
        held = {"root": str(project.root), "group": group}
        if halved:
            held["halves"] = "both"
        ends = next((cut for cut in reversed(results.cuts) if cut.ends_nm is not None), None)
        if ends is not None and ends.ends_nm is not None:
            writes["vertex"] = f"{NAME}/ends"
            held["cut"] = ends.id
        return scenes.marks(
            probes=probes,
            cuts=cuts,
            vertices=None if ends is None or ends.ends_nm is None else list(ends.ends_nm),
            closed=False,
            outline=None if ends is None else f"cut/{ends.id}",
            writes=writes,
            topics=list(MAP_TOPICS),
            context=held,
        )

    def value(
        self,
        context: Context,
        group: str,
        r_nm: object,
        z_nm: object,
        side: str = "",
        *,
        drawn: _Drawn = "map",
        **_view: str,
    ) -> object:
        """Return the value a map draws under the pointer, said with its unit.

        It is the solved field's own at the point, of what the map draws there, as :meth:`marks`
        reads a probe: the run or the sweep's point shown, a mirrored map's first run at r < 0
        and its second elsewhere, or the difference. A point outside the field's domain, or
        outside either fluid of a difference, holds no value.
        """
        import numpy as np

        r, z = point_nm(r_nm, z_nm)
        project = self.project(context)
        results = self.results(project, context.look)
        found = self._group(project, context.look, group, MapGroup)
        half = None
        if r < 0.0:
            if not _halved(results, found, side, drawn):
                return scenes.hovered(None, NO_VALUE)
            half, r = -1.0, -r
        elif _halved(results, found, side, drawn):
            half = 1.0
        place = np.array([r]), np.array([z])
        with refused(project, context.look):
            halves, unit = self._drawn_at(
                project, context.look, results, found, side, drawn, place, half
            )
        value = halves[0][1][0] if halves else None
        if value is None:
            return scenes.hovered(None, NO_VALUE)
        return scenes.hovered(value, context.look.text(value, unit))

    def _drawn_at(
        self,
        project: Project,
        look: Look,
        results: ResultsFile,
        group: MapGroup,
        side: str,
        drawn: _Drawn,
        places: tuple[np.ndarray, np.ndarray],
        half: float | None = None,
    ) -> tuple[list[_Half], str]:
        # Each half the read ``drawn`` draws of a map group, or the one ``half`` of a mirrored
        # map, with its values at the points ``places`` in (r, z), and their unit.
        runs = project.results.runs_of(group.data)
        if not runs:
            return [], ""
        unit, factor = scenes.display_of(group.quantity, look)

        def read(run: Path) -> list[float | None]:
            return self._values_at(self.fields(project, run), group.quantity, places, factor)

        if drawn == "map" or not isinstance(_entry(results, group.data), ComparisonNode):
            return [(1.0, read(runs[self.point_of(project, group.id, len(runs))]))], unit
        if drawn == "difference":
            first, second = (self.fields(project, run) for run in runs)
            values, unit = scenes.difference_at(
                first,
                second,
                group.quantity,
                *places,
                look=look,
                cells=MAP_CELLS,
                relative=group.view == "relative",
                floor=group.relative_floor,
            )
            return [(1.0, [_number(float(value)) for value in values])], unit
        if not _halved(results, group, side, drawn):
            return [(1.0, read(runs[1] if side == "second" else runs[0]))], unit
        signs = ((-1.0, runs[0]), (1.0, runs[1]))
        return [(sign, read(run)) for sign, run in signs if half in (None, sign)], unit

    @staticmethod
    def _values_at(
        fields: SolutionFields,
        quantity: str,
        places: tuple[np.ndarray, np.ndarray],
        factor: float,
    ) -> list[float | None]:
        import numpy as np

        read = fields.locate(*places).read(quantity)
        return [_number(float(value) * factor) for value in np.asarray(read)]

    def _group[G: MapGroup | LineGroup | PointGroup | GlobalGroup | SectionGroup](
        self, project: Project, look: Look, group: str, kind: type[G]
    ) -> G:
        found = next(
            (each for each in self.results(project, look).plot_groups if each.id == group),
            None,
        )
        if not isinstance(found, kind):
            raise InvalidValueError(
                f"The results hold no {kind.model_fields['kind'].default} group {group}."
            )
        return found

    def quantities(self, context: Context, **_view: str) -> object:
        """Return the shown run's recorded quantities in the results file's order, as a table."""
        project = self.project(context)
        results = self.results(project, context.look)
        runs = self._shown_runs(project)
        record = held_record(runs[0]) if runs else None
        if record is None:
            return scenes.table(
                "Quantities",
                ("Quantity", "Value", "Unit"),
                [],
                notes=[NO_RUN],
                topics=SCENE_TOPICS,
                leads_to=to_run(project),
            )
        rows = [
            (row_name(row["quantity"]), row["value"], row["unit"])
            for key in results.quantities
            if key in record.quantities
            for row in qoi_rows({key: record.quantities[key]})
        ]
        return scenes.table(
            f"Quantities, {self.label_of(project, context.look, runs[0])}",
            ("Quantity", "Value", "Unit"),
            rows,
            notes=[] if rows else ["The shown run records none of the quantities listed."],
            topics=SCENE_TOPICS,
        )

    def probes(self, context: Context, **_view: str) -> object:
        """Return each probe's place and the shown run's fields there, as a table.

        The fields are the potential and each ion's concentration, in their display units; a
        probe outside the fluid has no concentration there. Each row's r and z are edited in
        place, the text typed sent to :meth:`edit` with the row's key, ``probe/<id>``.
        """
        project = self.project(context)
        results = self.results(project, context.look)
        head = ("Probe", "r (nm)", "z (nm)")
        runs = self._shown_runs(project)
        if not runs:
            return scenes.table(
                "Probes",
                head,
                [],
                notes=[NO_RUN],
                topics=SCENE_TOPICS,
                leads_to=to_run(project),
            )
        fields = self.fields(project, runs[0])
        held = probe_quantities(fields)
        names = _names(runs[0])
        columns = (*head, *(_headed(context.look, key, names) for key in held))
        places = _places(results.probes)
        reads = [
            self._values_at(fields, key, places, scenes.display_of(key, context.look)[1])
            for key in held
        ]
        values: list[list[float | None]] = [
            [None, probe.r_nm, probe.z_nm, *(read[k] for read in reads)]
            for k, probe in enumerate(results.probes)
        ]
        look = context.look
        rows = [
            [probe.label or probe.id, *(look.text(value, "") for value in row[1:])]
            for probe, row in zip(results.probes, values, strict=True)
        ]
        return scenes.table(
            f"Probes, {self.label_of(project, context.look, runs[0])}",
            columns,
            rows,
            notes=[] if rows else [NO_PROBE],
            topics=SCENE_TOPICS,
            values=values,
            keys=[f"probe/{probe.id}" for probe in results.probes],
            edits=[[None, "r_nm", "z_nm", *(None for _ in held)] for _ in results.probes],
            edit=f"{NAME}/edit",
            context={"root": str(project.root)},
        )

    def cuts(self, context: Context, **_view: str) -> object:
        """Return the lowest and highest of the shown run's fields along each cut, as a table.

        The fields are the potential and each ion's concentration, in their display units, each
        row's place the z or the r along the cut; a cut's rows stand under its name. A cut along
        r at a fixed z is a section, and its row gives the field's average over it and what
        that average is taken over: the electrolyte alone, or the solids it crosses as well.
        """
        import numpy as np

        project = self.project(context)
        results = self.results(project, context.look)
        columns = (
            "Quantity",
            "Lowest",
            "Lowest at (nm)",
            "Highest",
            "Highest at (nm)",
            "Section average",
            "Averaged over",
            "Unit",
        )
        runs = self._shown_runs(project)
        if not runs:
            return scenes.table(
                "Cut values",
                columns,
                [],
                notes=[NO_RUN],
                topics=SCENE_TOPICS,
                leads_to=to_run(project),
            )
        fields = self.fields(project, runs[0])
        names = _names(runs[0])
        look = context.look
        rows: list[list[str]] = []
        values: list[list[float | None]] = []
        groups: list[str | None] = []
        for cut in results.cuts:
            for key in probe_quantities(fields):
                unit, factor = scenes.display_of(key, context.look)
                low, high = cut_extremes(fields, key, cut.axis, cut.at_nm, cut.ends_nm)
                average, over = None, ""
                if cut.axis == "z" and cut.at_nm is not None:
                    found = section_values(fields, key, np.array([cut.at_nm]))
                    average = _number(float(found.average[0]) * factor)
                    if average is not None:
                        over = "electrolyte and solids" if found.solids[0] else "electrolyte"
                numbers = [
                    None,
                    None if low is None else low[1] * factor,
                    None if low is None else low[0],
                    None if high is None else high[1] * factor,
                    None if high is None else high[0],
                    average,
                    None,
                    None,
                ]
                values.append(numbers)
                rows.append(
                    [
                        field_title(key, names),
                        *(look.text(number, "") for number in numbers[1:6]),
                        over,
                        unit,
                    ]
                )
                groups.append(_cut_label(cut))
        return scenes.table(
            f"Cut values, {self.label_of(project, context.look, runs[0])}",
            columns,
            rows,
            notes=[] if rows else [NO_CUT],
            topics=SCENE_TOPICS,
            groups=groups,
            values=values,
        )

    @staticmethod
    def _shown_runs(project: Project) -> tuple[Path, ...]:
        try:
            return project.results.runs_of(SHOWN)
        except NanopnpError:
            return ()

    def reads(self) -> dict[str, Handler]:
        """Return the reads by the names the page calls them by."""
        return {
            "tools": self.tools,
            "tree": self.tree,
            "pane": self.pane,
            "map": self._dated(_pythoned(self.map)),
            "pair": self._dated(_pythoned(self.pair)),
            "difference": self._dated(_pythoned(self.difference)),
            "revolved": self._dated(self.revolved),
            "point": self._dated(_pythoned(self.point)),
            "line": self._dated(_pythoned(self.line)),
            "global": self._dated(_pythoned(self.global_)),
            "section": self._dated(_pythoned(self.section)),
            "export": self.export,
            "python": self.python,
            "notebook_address": self.notebook_address,
            "marks": self.marks,
            "pair_marks": functools.partial(self.marks, drawn="pair"),
            "difference_marks": functools.partial(self.marks, drawn="difference"),
            "value": self.value,
            "pair_value": functools.partial(self.value, drawn="pair"),
            "difference_value": functools.partial(self.value, drawn="difference"),
            "quantities": self._dated(self.quantities),
            "probes": self._dated(self.probes),
            "cuts": self._dated(self.cuts),
        }

    def writes(self) -> dict[str, Handler]:
        """Return the writes by the names the page calls them by."""
        return {
            "set": self.set,
            "act": self.act,
            "probe": self.probe,
            "cut": self.cut,
            "ends": self.ends,
            "edit": self.edit,
            "show": self.show,
            "picked": self.picked,
            "scrub": self.scrub,
            "choose": self.choose,
            "dataset": self.dataset,
            "notebook": self.notebook,
        }

    # -- the writes --------------------------------------------------------------------------

    def _write(
        self, context: Context, project: Project, results: ResultsFile, *, said: str
    ) -> None:
        # ``said`` names the undo step the write makes: what it did to which node.
        context.named(said)
        with refused(project, context.look):
            project.results.write(results)
        context.changed(TOPIC)

    def act(self, context: Context, root: str, node: str | None, action: str) -> object:
        """Run a node's or a head's action: delete, show, plot, add, move; answer what to select."""
        answered = self._act(context, root, node, action)
        if node is not None and action in ("show", "follow"):
            self._defaulted(context, root)
        return answered

    def _defaulted(self, context: Context, root: str) -> None:
        # Outside the held write: the defaults restore the run's solve before they take the lock.
        project = project_of(context, root)
        with refused(project, context.look):
            project.results.defaults()

    @_results_held
    def _act(self, context: Context, root: str, node: str | None, action: str) -> object:
        project = project_of(context, root)
        if node is None:
            if action != "runs":
                raise InvalidValueError(f"The tree has no action {action}.")
            studies = project.items("study")
            if not studies:
                raise InvalidValueError("The project holds no study. Make one in Study first.")
            return {"select": f"study/{studies[0]}", "tool": "study:runs", "suite": "study"}
        results = self.results(project, context.look)
        if ":" not in node:
            return self._add(context, project, results, node.removeprefix(f"{NAME}/"), action)
        branch, key = _parts(node)
        acts: dict[str, Callable[..., object]] = {
            "data": self._act_data,
            "definitions": self._act_definition,
            "marks": self._act_mark,
            "quantities": self._act_quantity,
            "groups": self._act_group,
        }
        return acts[branch](context, project, results, key, action)

    def _add(
        self, context: Context, project: Project, results: ResultsFile, branch: str, action: str
    ) -> object:
        if action != "add" or branch not in ("definitions", "marks", "groups"):
            raise InvalidValueError(f"The branch {branch} has no action {action}.")
        if branch == "definitions":
            name = _free("d", list(results.definitions.own))
            context.named(f"Definition {name} added")
            with refused(project, context.look):
                project.results.set_definition(name, Variable(value=0.0))
            context.changed(TOPIC)
            return _selected("definitions", name)
        if branch == "marks":
            made = Probe(id=_free("p", [p.id for p in results.probes]), r_nm=0.0, z_nm=0.0)
            self._write(
                context,
                project,
                _validated(results, probes=[*results.probes, made]),
                said=f"Probe {made.id} placed",
            )
            return _selected("marks", f"probe/{made.id}")
        if not any(node.id == SHOWN for node in results.data):
            raise InvalidValueError("No run is shown yet. Show a run first.")
        group = MapGroup(id=_free("map", [g.id for g in results.plot_groups]), data=SHOWN)
        self._write(
            context,
            project,
            _validated(results, plot_groups=[*results.plot_groups, group]),
            said=f"Plot group {group.id} added",
        )
        return _selected("groups", f"map/{group.id}")

    def _entry_of(
        self, project: Project, results: ResultsFile, key: str
    ) -> tuple[ResultsFile, str]:
        # The entry a node names, made in the file where the node is a run or a sweep it lacks.
        kind, _, folder = key.partition("/")
        if not folder:
            _entry(results, key)
            return results, key
        # The shown run's id is never a new entry's: a folder of that name takes the next.
        held = [SHOWN, *(node.id for node in results.data)]
        name = Path(folder).name[:56]
        if kind == "run":
            made: DataNode = RunNode(
                id=_free(f"{name}-", held) if name in held else name,
                study=self._study_of(project, project.root / folder),
                run=folder,
            )
        elif kind == "sweep":
            made = SweepNode(id=_free(f"{name}-", held) if name in held else name, sweep=folder)
        else:
            raise InvalidValueError(f"Analysis's tree has no entry {key}.")
        return _validated(results, data=[*results.data, made]), made.id

    def _study_of(self, project: Project, run: Path) -> str:
        found = next(
            (each.study for each in self.runs(project, Look()) if each.folder == run), None
        )
        if found is None:
            raise InvalidValueError(f"{_relative(project, run)} is no run of the project.")
        return found

    def _act_data(
        self, context: Context, project: Project, results: ResultsFile, key: str, action: str
    ) -> object:
        if action == "show":
            kind, _, folder = key.partition("/")
            if kind == "run" and folder:
                return self._show(context, str(project.root), "", run=folder)
            node = _entry(results, key)
            if not isinstance(node, RunNode):
                raise InvalidValueError(f"{key} is no run.")
            return self._show(
                context,
                str(project.root),
                node.study or "",
                run=node.run,
                follow=node.run is None,
            )
        if action.startswith("member:"):
            return self._member(context, project, results, key, action.partition(":")[2])
        made_by: dict[str, Callable[[], object]] = {
            "compare": lambda: self._compare(context, project, results, key),
            "overlay": lambda: self._compare(context, project, results, key, overlay=True),
            "runs": lambda: self._runs_of(project, context.look, results, key),
            "revolve": lambda: self._revolve(context, project, results, key),
        }
        if action in made_by:
            return made_by[action]()
        if action in ("deviations", "again"):
            return self._act_run(context, project, key, action)
        if action == "follow":
            return self._show(context, str(project.root), follow=True)
        if action == "delete":
            if key == SHOWN:
                raise InvalidValueError("The shown run is not deleted. Show another run instead.")
            gone = _entry(results, key)
            kept = [node for node in results.data if node.id != key]
            self._write(
                context,
                project,
                _validated(results, data=kept),
                said=f"{_kind_word(gone)} {key} deleted",
            )
            return True
        if action in ("map", "line", "global", "section"):
            made, entry = self._entry_of(project, results, key)
            groups = list(made.plot_groups)
            held = [group.id for group in groups]
            cuts = list(made.cuts)
            group: PlotGroup
            if action == "map":
                view: MapView | None = (
                    "mirrored" if isinstance(_entry(made, entry), ComparisonNode) else None
                )
                group = MapGroup(id=_free(f"{entry[:50]}-map", held), data=entry, view=view)
            elif action == "line":
                if not any(cut.id == "axis" for cut in cuts):
                    cuts.append(Cut(id="axis", axis="r", at_nm=0.0))
                group = LineGroup(id=_free(f"{entry[:50]}-line", held), data=entry, cut="axis")
            elif action == "section":
                group = SectionGroup(id=_free(f"{entry[:50]}-section", held), data=entry)
            else:
                drawn = _entry(made, entry)
                quantities: list[str] = (
                    [drawn.y.key] if isinstance(drawn, DatasetNode) else ["current_A"]
                )
                group = GlobalGroup(
                    id=_free(f"{entry[:50]}-iv", held), data=[entry], quantities=quantities
                )
            self._write(
                context,
                project,
                _validated(made, cuts=cuts, plot_groups=[*groups, group]),
                said=f"Plot group {group.id} added",
            )
            return _selected("groups", f"{group.kind}/{group.id}")
        raise InvalidValueError(f"A data node has no action {action}.")

    def _revolve(
        self, context: Context, project: Project, results: ResultsFile, key: str
    ) -> object:
        # A run turned about the axis: a revolution of its entry, and a map group over it.
        made, entry = self._entry_of(project, results, key)
        if not isinstance(_entry(made, entry), RunNode):
            raise InvalidValueError(f"{key} is no run: a revolution turns one run.")
        revolution = RevolutionNode(
            id=_free(f"{entry[:50]}-3d-", [node.id for node in made.data]), of=entry
        )
        group = MapGroup(
            id=_free(f"{revolution.id}-map-", [g.id for g in made.plot_groups]),
            data=revolution.id,
        )
        self._write(
            context,
            project,
            _validated(
                made,
                data=[*made.data, revolution],
                plot_groups=[*made.plot_groups, group],
            ),
            said=f"Revolution {revolution.id} added",
        )
        return _selected("groups", f"map/{group.id}")

    def _act_run(self, context: Context, project: Project, key: str, action: str) -> object:
        # A run's list of deviations shown or hidden, held here; or its solve queued again.
        kind, _, folder = key.partition("/")
        if kind == "run" and folder:
            run = project.root / folder
        else:
            read = project.results.runs_of(key)
            if not read:
                raise InvalidValueError(f"The entry {key} reads no run yet. Run its study.")
            run = read[0]
        if action == "again":
            return self._solve_again(context, project, run)
        held = (str(project.root), str(run.resolve()))
        with self.lock:
            if held in self.unfolded:
                self.unfolded.discard(held)
            else:
                self.unfolded.add(held)
        return True

    def _runs_of(self, project: Project, look: Look, results: ResultsFile, key: str) -> object:
        # Study's Runs, with the study of the run a node names.
        kind, _, folder = key.partition("/")
        if kind == "run" and folder:
            study = self._study_of(project, project.root / folder)
        else:
            node = _entry(results, key)
            if not isinstance(node, RunNode):
                raise InvalidValueError(f"{self.entry_label(project, look, node)} is no run.")
            study = self._study_of_entry(project, results, node)
            if not study:
                raise InvalidValueError("No run is read yet. Run a study first.")
        if study not in project.items("study"):
            raise InvalidValueError(_gone(study))
        return {"select": f"study/{study}", "tool": "study:runs", "suite": "study"}

    def _compare(
        self,
        context: Context,
        project: Project,
        results: ResultsFile,
        key: str,
        *,
        overlay: bool = False,
    ) -> object:
        # Two runs compared, the shown run first; or, with ``overlay``, a set of the two drawn
        # over one another.
        shown = project.results.runs_of(SHOWN) if any(n.id == SHOWN for n in results.data) else ()
        if not shown:
            raise InvalidValueError("No run is shown yet. Show a run first.")
        kind, _, folder = key.partition("/")
        if kind == "run" and folder:
            other = project.root / folder
        else:
            read = project.results.runs_of(key)
            if not read:
                raise InvalidValueError(f"The entry {key} reads no run yet. Run its study.")
            other = read[0]
        if other.resolve() == shown[0].resolve():
            raise InvalidValueError("This is the shown run. Compare it with another run.")
        if overlay:
            overlaid = SetNode(
                id=_free("set-", [node.id for node in results.data]),
                runs=[_relative(project, shown[0]), _relative(project, other)],
            )
            self._write(
                context,
                project,
                _validated(results, data=[*results.data, overlaid]),
                said=f"Set {overlaid.id} added",
            )
            return _selected("data", overlaid.id)
        made = ComparisonNode(
            id=_free("comparison-", [node.id for node in results.data]),
            runs=(_relative(project, shown[0]), _relative(project, other)),
        )
        self._write(
            context,
            project,
            _validated(results, data=[*results.data, made]),
            said=f"Comparison {made.id} added",
        )
        return _selected("data", made.id)

    def _member(
        self, context: Context, project: Project, results: ResultsFile, key: str, folder: str
    ) -> object:
        # A run checked into a set, or out of it; a set keeps two runs at least.
        node = _entry(results, key)
        if not isinstance(node, SetNode):
            raise InvalidValueError(
                f"{self.entry_label(project, context.look, node)} is no set of runs."
            )
        if folder in node.runs:
            if len(node.runs) <= 2:
                raise InvalidValueError(
                    "A set holds two runs at least. Check another run before this one goes."
                )
            runs = [run for run in node.runs if run != folder]
        else:
            if held_record(project.root / folder) is None:
                raise InvalidValueError(f"{folder} holds no run record.")
            runs = [*node.runs, folder]
        data = [
            node.model_copy(update={"runs": runs}) if node.id == key else node
            for node in results.data
        ]
        self._write(context, project, _validated(results, data=data), said=f"Set {key} changed")
        return True

    def _act_definition(
        self, context: Context, project: Project, results: ResultsFile, key: str, action: str
    ) -> object:
        if action != "delete" or key not in results.definitions.own:
            raise InvalidValueError(f"The definition {key} has no action {action}.")
        context.named(f"Definition {key} deleted")
        with refused(project, context.look):
            project.results.set_definition(key, None)
        context.changed(TOPIC)
        return True

    def _act_mark(
        self, context: Context, project: Project, results: ResultsFile, key: str, action: str
    ) -> object:
        kind, _, ident = key.partition("/")
        if action != "delete":
            raise InvalidValueError(f"A probe or a cut has no action {action}.")
        if kind == "probe":
            kept_probes = [probe for probe in results.probes if probe.id != ident]
            self._write(
                context,
                project,
                _validated(results, probes=kept_probes),
                said=f"Probe {ident} deleted",
            )
        elif kind == "cut":
            kept_cuts = [cut for cut in results.cuts if cut.id != ident]
            self._write(
                context, project, _validated(results, cuts=kept_cuts), said=f"Cut {ident} deleted"
            )
        else:
            raise InvalidValueError(f"Analysis's tree has no mark {key}.")
        return True

    def _act_quantity(
        self, context: Context, project: Project, results: ResultsFile, key: str, action: str
    ) -> object:
        shown = list(results.quantities)
        if key not in shown:
            raise InvalidValueError(f"The quantity {key} is not shown.")
        at = shown.index(key)
        said = {"remove": "hidden", "up": "moved up", "down": "moved down"}.get(action, "")
        if action == "remove":
            shown.pop(at)
        elif action in ("up", "down"):
            to = at - 1 if action == "up" else at + 1
            if not 0 <= to < len(shown):
                named = recorded_name(key)
                raise InvalidValueError(f"{named[:1].upper()}{named[1:]} is already at that end.")
            shown[at], shown[to] = shown[to], shown[at]
        else:
            raise InvalidValueError(f"A quantity has no action {action}.")
        self._write(
            context,
            project,
            results.model_copy(update={"quantities": shown}),
            said=f"Quantity {recorded_name(key)} {said}",
        )
        return True

    def _act_group(
        self, context: Context, project: Project, results: ResultsFile, key: str, action: str
    ) -> object:
        ident = key.partition("/")[2]
        if action != "delete":
            raise InvalidValueError(f"A plot group has no action {action}.")
        kept = [group for group in results.plot_groups if group.id != ident]
        if len(kept) == len(results.plot_groups):
            raise InvalidValueError(f"The results hold no plot group {ident}.")
        self._write(
            context,
            project,
            _validated(results, plot_groups=kept),
            said=f"Plot group {ident} deleted",
        )
        return True

    def set(  # noqa: PLR0913 - a form's write names one of these
        self,
        context: Context,
        root: str,
        item: str,
        tool: str,
        field: str | None = None,
        value: object = None,
        reset: bool = False,
        action: str | None = None,
        file: object = None,
    ) -> object:
        """Set ``field``, reset it, or run ``action``, in ``tool``'s form of the node ``item``.

        A global group's ``measured.file`` takes a measured file: ``file``, the
        :class:`~nanopnp.gui.workbench.interface.Upload` a multipart write hands over, or a path
        on the workbench's computer as ``value``; its other ``measured.`` fields map the file's
        columns, held for the group until a file is added.
        """
        if action is not None and _noun(tool) not in ("quantities", "group"):
            return self.act(context, root, item, action)
        if field == "axis" and value == "points":
            # The cut's ends are read from the shown run's fields, whose file is written first.
            with contextlib.suppress(NanopnpError):
                project = project_of(context, root)
                for run in project.results.runs_of(SHOWN)[:1]:
                    self.fields(project, run)
        return self._set(context, root, item, tool, field, value, reset, action, file)

    @_results_held
    def _set(  # noqa: PLR0913 - what the form's write names
        self,
        context: Context,
        root: str,
        item: str,
        tool: str,
        field: str | None,
        value: object,
        reset: bool,
        action: str | None,
        file: object,
    ) -> object:
        project = project_of(context, root)
        noun = _noun(tool)
        branch, key = _parts(item)
        if noun == "group" and field is not None and field.startswith("measured."):
            ident = key.partition("/")[2]
            if field == "measured.file":
                return self.dataset(
                    context, root, ident, file=file, path=None if file is not None else value
                )
            return self._map_column(
                project, context.look, ident, field.removeprefix("measured."), value, reset
            )
        if field is None and action is None:
            raise InvalidValueError("A write of a form names a field or an action.")
        if noun == "group" and field == "point":
            # The scrubber's point is held by the server: no file changes and no step is recorded.
            return self.scrub(context, root, key.partition("/")[2], "0" if reset else str(value))
        results = self.results(project, context.look)
        written = None if reset else value
        setters: dict[str, Callable[..., ResultsFile | None]] = {
            "data": _set_data,
            "definitions": _set_definition,
            "marks": _set_mark,
            "quantities": _set_quantities,
            "group": functools.partial(_set_group, context.look),
        }
        del branch
        said = _set_said(results, noun, key, field, action)
        context.named(said)
        with refused(project, context.look, field):
            made = setters[noun](project, results, key, field, written, action)
        if made is not None:
            self._write(context, project, made, said=said)
        else:
            context.changed(TOPIC)
        return True

    def _map_column(
        self, project: Project, look: Look, group: str, part: str, value: object, reset: bool
    ) -> object:
        # A measured file's column as a global group's form maps it: no file changes and no step
        # is recorded until a file is added.
        self._group(project, look, group, GlobalGroup)
        if part not in MEASURED:
            raise InvalidValueError(f"A measured file has no column setting {part}.")
        text = MEASURED[part] if reset or value is None else str(value).strip()
        if part == "y_key" and text not in DATASET_KEYS[1:]:
            raise InvalidValueError(
                f"A measured file's y is a current or a conductance, not {text or 'nothing'}."
            )
        if not text and part not in ("error_column",):
            raise InvalidValueError("A column and its unit are each named. Type one.")
        held = self.columns.setdefault((str(project.root), group), dict(MEASURED))
        held[part] = text
        return True

    def measured(self, project: Project, group: str) -> dict[str, str]:
        """Return how a global group's form maps a measured file's columns, else the defaults."""
        return dict(self.columns.get((str(project.root), group), MEASURED))

    @_results_held
    def dataset(
        self,
        context: Context,
        root: str,
        group: str,
        file: object = None,
        path: object = None,
        **_context: object,
    ) -> object:
        """Add a measured file to the global group ``group``, read by the columns its form maps.

        ``file`` is the :class:`~nanopnp.gui.workbench.interface.Upload` sent from this computer;
        ``path`` a file on the workbench's. The file is copied into the project's inputs, an
        entry reads it, and the group draws it, in one step; a file refused leaves no copy.
        """
        project = project_of(context, root)
        found = self._group(project, context.look, group, GlobalGroup)
        held = self.measured(project, group)
        try:
            x = Column(column=held["x_column"], key="bias_V", unit=held["x_unit"])
            y = Column(
                column=held["y_column"],
                key=held["y_key"],  # type: ignore[arg-type]
                unit=held["y_unit"],
            )
            error = (
                ErrorColumn(column=held["error_column"], unit=held["error_unit"])
                if held["error_column"]
                else None
            )
        except ValidationError as refusal:
            raise InvalidValueError(said(refusal.errors()[0])) from None
        context.named(f"Measured file added to plot group {group}")
        with refused(project, context.look):
            if isinstance(file, Upload):
                with tempfile.TemporaryDirectory(prefix="nanopnp-upload-") as folder:
                    saved = file.save(Path(folder) / file.name)
                    entry = project.results.add_dataset(saved, x=x, y=y, error=error)
            elif file is not None:
                raise InvalidValueError(
                    "A file from this computer is sent as a part of the write, not as a value."
                )
            elif isinstance(path, str) and path.strip():
                entry = project.results.add_dataset(Path(path), x=x, y=y, error=error)
            else:
                raise InvalidValueError("Choose a measured file, or send one from this computer.")
            results = self.results(project, context.look)
        quantities = list(found.quantities)
        if y.key not in quantities:
            quantities.append(y.key)
        groups = [
            each.model_copy(update={"data": [*each.data, entry], "quantities": quantities})
            if each.id == group and isinstance(each, GlobalGroup)
            else each
            for each in results.plot_groups
        ]
        self._write(
            context,
            project,
            _validated(results, plot_groups=groups),
            said=f"Measured file added to plot group {group}",
        )
        return True

    @_results_held
    def probe(
        self,
        context: Context,
        root: str,
        r_nm: object,
        z_nm: object,
        id: str | None = None,
        **_context: object,
    ) -> object:
        """Place a probe at ``(r_nm, z_nm)``, a new one each time, or move the probe ``id``.

        A place at negative r, on the first run's half of a mirrored map, is the point at ``|r|``.
        """
        project = project_of(context, root)
        r, z = (_finite(value, f"A probe's {axis}") for value, axis in ((r_nm, "r"), (z_nm, "z")))
        r = abs(r)
        results = self.results(project, context.look)
        probes = list(results.probes)
        if id is None:
            made = Probe(id=_free("p", [p.id for p in probes]), r_nm=r, z_nm=z)
            probes.append(made)
            said = f"Probe {made.id} placed"
        else:
            at = next((k for k, p in enumerate(probes) if p.id == id), None)
            if at is None:
                raise InvalidValueError(f"The results hold no probe {id}.")
            probes[at] = probes[at].model_copy(update={"r_nm": r, "z_nm": z})
            said = f"Probe {id} moved"
        self._write(context, project, _validated(results, probes=probes), said=said)
        return True

    def edit(self, context: Context, root: str, key: str, field: str, value: object) -> object:
        """Set a mark's ``field`` to the text typed in its row, as its node's form sets it."""
        return self.set(context, root, node_id("marks", key), f"{NAME}:marks", field, value)

    @_results_held
    def cut(
        self,
        context: Context,
        root: str,
        axis: str,
        at_nm: object,
        id: str | None = None,
        **_context: object,
    ) -> object:
        """Place a cut at ``axis`` = ``at_nm``, or move the cut ``id`` there.

        A cut along z at negative r, on the first run's half of a mirrored map, is held at ``|r|``.
        """
        project = project_of(context, root)
        if axis not in ("r", "z"):
            raise InvalidValueError(f"A cut is along r or z, not {axis}.")
        at = _cut_at(axis, at_nm)
        results = self.results(project, context.look)
        cuts = list(results.cuts)
        if any(c.id == id and c.axis == "points" for c in cuts):
            raise InvalidValueError(f"The cut {id} {TWO_ENDS}")
        if id is None:
            made = _free("c", [c.id for c in cuts])
            cuts.append(Cut(id=made, axis=axis, at_nm=at))  # type: ignore[arg-type]
            said = f"Cut {made} placed"
        else:
            index = next((k for k, c in enumerate(cuts) if c.id == id), None)
            if index is None:
                raise InvalidValueError(f"The results hold no cut {id}.")
            cuts[index] = cuts[index].model_copy(update={"axis": axis, "at_nm": at})
            said = f"Cut {id} moved"
        self._write(context, project, _validated(results, cuts=cuts), said=said)
        return True

    @_results_held
    def ends(
        self,
        context: Context,
        root: str,
        index: object,
        r_nm: object,
        z_nm: object,
        cut: str = "",
        halves: str = "",
        **_context: object,
    ) -> object:
        """Move an end of the two-point cut ``cut``, as the map's grip is dragged to ``(r, z)``.

        An end dragged across the axis stops on it, but on a mirrored map, whose ``halves`` are
        ``both``: there it stands on the first run's half, and is held at ``|r|``.
        """
        project = project_of(context, root)
        r, z = (_finite(value, f"An end's {axis}") for value, axis in ((r_nm, "r"), (z_nm, "z")))
        if isinstance(index, bool) or index not in (0, 1):
            raise InvalidValueError(
                f"A cut between two points has ends 1 and 2, not {_said(index)}."
            )
        end = 0 if index == 0 else 1
        results = self.results(project, context.look)
        cuts = list(results.cuts)
        at = next((k for k, c in enumerate(cuts) if c.id == cut), None)
        held = None if at is None else cuts[at].ends_nm
        if at is None or held is None:
            raise InvalidValueError(f"The results hold no cut {cut} between two points.")
        moved = list(held)
        moved[end] = (abs(r) if halves == "both" else max(r, 0.0), z)
        cuts[at] = _cut_checked({**cuts[at].model_dump(), "ends_nm": moved})
        said = f"Cut {cut}'s end {end + 1} moved"
        self._write(context, project, _validated(results, cuts=cuts), said=said)
        return True

    def show(
        self,
        context: Context,
        root: str,
        study: str = "",
        run: str | None = None,
        follow: bool = False,
    ) -> object:
        """Set the shown run: ``run``'s folder, or with ``follow`` the newest run.

        Following, the shown run follows ``study``'s newest, or with ``study`` empty the project's
        newest, whichever study ran it. Showing one run, its study is the run record's where
        ``study`` is empty. Where the tree's defaults are not written, they are written in the same
        step.
        """
        shown = self._show(context, root, study, run, follow)
        self._defaulted(context, root)
        return shown

    @_results_held
    def _show(
        self,
        context: Context,
        root: str,
        study: str = "",
        run: str | None = None,
        follow: bool = False,
    ) -> object:
        project = project_of(context, root)
        results = self.results(project, context.look)
        if follow:
            if study and study not in project.items("study"):
                raise UnknownNameError(f"The project has no study {study}.")
            shown = RunNode(id=SHOWN, study=study or None)
            said = "Shown run follows the newest"
        else:
            if not run:
                raise InvalidValueError("Show a run by its folder, or follow a study's newest.")
            folder = Path(run) if Path(run).is_absolute() else project.root / run
            if held_record(folder) is None:
                raise InvalidValueError(f"{_relative(project, folder)} holds no run record.")
            study = study or self._study_of(project, folder)
            shown = RunNode(id=SHOWN, study=study, run=_relative(project, folder))
            said = f"Shown run: {self.label_of(project, context.look, folder)}"
        data = [shown if node.id == SHOWN else node for node in results.data]
        if all(node.id != SHOWN for node in data):
            data.insert(0, shown)
        self._write(context, project, _validated(results, data=data), said=said)
        return _selected("data", SHOWN)

    def picked(self, context: Context, root: str, key: str | None = None) -> object:
        """Show the run a point clicked on a global plot names by its folder, and say which."""
        if not key:
            return None
        shown = self.show(context, root, run=key)
        project = project_of(context, root)
        folder = Path(key) if Path(key).is_absolute() else project.root / key
        assert isinstance(shown, dict)
        return {**shown, "said": f"Shown run: {self.label_of(project, context.look, folder)}."}

    def scrub(self, context: Context, root: str, group: str, point: int | str) -> object:
        """Move the point of its sweep a map group draws, counted from 0; no file changes.

        The point is held for the project's folder, and the maps read again on its topic.
        """
        project = project_of(context, root)
        found = self._group(project, context.look, group, MapGroup)
        with refused(project, context.look):
            node = _entry(self.results(project, context.look), found.data)
            if not isinstance(node, SweepNode):
                raise InvalidValueError(
                    f"The group {group} draws no sweep. Only a sweep's points are stepped through."
                )
            count = len(project.results.runs_of(found.data))
        try:
            index = int(point)
        except ValueError:
            index = -1
        if not 0 <= index < count:
            raise InvalidValueError(
                f"The sweep {node.id} has {count} points, 0 to {count - 1}. "
                f"{point} is not one of them."
            )
        self.scrubbed[(str(project.root), group)] = index
        context.changed(SCRUB_TOPIC)
        return {"point": index, "count": count}

    @_results_held
    def choose(self, context: Context, root: str, group: str, data: str) -> object:
        """Set the data entry a plot group draws, as its view's strip chooses it: one step.

        ``data`` is an entry's id, or a run or a sweep the file does not name, ``run/<folder>`` or
        ``sweep/<folder>``, which becomes an entry in the same step.
        """
        project = project_of(context, root)
        results = self.results(project, context.look)
        found = next((each for each in results.plot_groups if each.id == group), None)
        if found is None or isinstance(found, GlobalGroup):
            raise InvalidValueError(f"The results hold no plot group {group} that draws one entry.")
        with refused(project, context.look):
            made, entry = self._entry_of(project, results, data)
            made = _set_group(
                context.look, project, made, f"{found.kind}/{group}", "data", entry, None
            )
        self._write(context, project, made, said=f"Plot group {group} changed")
        return True

    # -- the forms ---------------------------------------------------------------------------

    def _data_form(
        self, context: Context, project: Project, results: ResultsFile, key: str
    ) -> list[FormSection]:
        kind, _, folder = key.partition("/")
        if kind == "study" and folder:
            said = "Each run and sweep of the study."
            lines = [said] if folder in project.items("study") else [_gone(folder), KEPT_UNTIL]
            return [FormSection(notes=[_info(kind, lines)])]
        if kind in ("run", "sweep") and folder:
            run = project.root / folder
            if kind == "sweep":
                return [
                    FormSection(
                        tables=[
                            _facts(
                                [
                                    (
                                        "Sweep",
                                        _sweep_words(context.look, _sweep_study(project, run), run),
                                    ),
                                    ("Folder", folder),
                                ]
                            )
                        ],
                    )
                ]
            return self._run_sections(context, project, run, [])
        node = _entry(results, key)
        label = FormField(
            id="label",
            label="Label",
            kind="text",
            value=node.label or "",
            hint=self.entry_label(project, context.look, node.model_copy(update={"label": None})),
            resets=node.label is not None,
            changed="value" if node.label is not None else None,
            terms=TERMS["data"],
        )
        if isinstance(node, RunNode):
            runs = project.results.runs_of(node.id)
            study = node.study or self._study_of_entry(project, results, node)
            heading = [
                ("Study", study or "none yet"),
                (
                    "Follows",
                    "one run"
                    if node.run is not None
                    else "the study's newest run"
                    if node.study is not None
                    else "the newest run of any study",
                ),
            ]
            if not runs:
                return [
                    FormSection(
                        fields=[label],
                        tables=[_facts(heading)],
                        notes=[
                            FormNote(
                                id="none",
                                tone="info",
                                lines=[NO_RUN],
                                actions=[to_run(project, study)],
                            )
                        ],
                    )
                ]
            return self._run_sections(context, project, runs[0], heading, label, node)
        if isinstance(node, ComparisonNode):
            first, second = (project.root / each for each in node.runs)
            one, two = RunData.open(first), RunData.open(second)
            rows = [
                TableRow(
                    id=path,
                    label=label_of(path),
                    lines=[" and ".join(_both(context.look, path, a, b))],
                )
                for path, a, b in _case_differences(one, two)
            ]
            numbers = [_differs(context.look, each) for each in quantity_differences(one, two)]
            return [
                FormSection(
                    fields=[label],
                    tables=[
                        _facts(
                            [
                                ("First", self.label_of(project, context.look, first)),
                                ("Second", self.label_of(project, context.look, second)),
                            ]
                        ),
                        FormTable(
                            id="differences",
                            title="Differences",
                            rows=rows,
                            empty="The two cases are equal.",
                        ),
                        FormTable(
                            id="numbers",
                            title="Numbers",
                            rows=numbers,
                            empty="The two runs record no number in common.",
                        ),
                    ],
                )
            ]
        if isinstance(node, SweepNode):
            folder_path = project.root / node.sweep
            return [
                FormSection(
                    fields=[label],
                    tables=[
                        _facts(
                            [
                                (
                                    "Sweep",
                                    _sweep_words(
                                        context.look,
                                        _sweep_study(project, folder_path),
                                        folder_path,
                                    ),
                                ),
                                ("Folder", node.sweep),
                            ]
                        )
                    ],
                )
            ]
        if isinstance(node, SetNode):
            listed = {
                _relative(project, run.folder): run.label
                for run in self.runs(project, context.look)
            }
            for member in node.runs:
                listed.setdefault(member, member)
            return [
                FormSection(
                    fields=[label],
                    tables=[_checks("member", "Runs drawn", list(listed), node.runs, listed)],
                )
            ]
        if isinstance(node, DatasetNode):
            facts = [
                ("File", node.file),
                ("x", f"{node.x.column} as {recorded_name(node.x.key)}, in {node.x.unit}"),
                ("y", f"{node.y.column} as {recorded_name(node.y.key)}, in {node.y.unit}"),
            ]
            if node.error is not None:
                facts.append(("Error", f"{node.error.column}, in {node.error.unit}"))
            return [FormSection(fields=[label], tables=[_facts(facts)])]
        return [
            FormSection(
                fields=[label],
                tables=[
                    _facts(
                        [("Revolves", self._entry_words(project, context.look, results, node.of))]
                    )
                ],
            )
        ]

    def _run_sections(
        self,
        context: Context,
        project: Project,
        run: Path,
        heading: list[tuple[str, str]],
        label: FormField | None = None,
        node: RunNode | None = None,
    ) -> list[FormSection]:
        model = AnalysisModel(project)
        notes: list[FormNote] = []
        for why in self._stale(project, [run], context.look).values():
            notes.append(
                FormNote(
                    id="stale",
                    tone="warning",
                    title="Out of date",
                    lines=[why],
                )
            )
        deviations = self._deviations_note(project, model, run)
        if deviations is not None:
            notes.append(deviations)
        if model.state(run) == "removed":
            notes.append(
                FormNote(
                    id="removed",
                    tone="warning",
                    title="Solve removed",
                    lines=["The run's fields cannot be read until it is solved again."],
                    actions=[Action(id="again", label="Solve again")],
                )
            )
        rows = [
            TableRow(
                id=row["quantity"],
                label=row_name(row["quantity"]),
                lines=[typeset(with_unit(str(row["value"]), str(row["unit"])))],
            )
            for row in model.quantity_rows(run)
        ]
        # What a run offers stands first: follow the newest, show it, open it in Study's Runs.
        actions: list[Action] = []
        if node is not None and node.id == SHOWN:
            if node.run is not None:
                actions.append(Action(id="follow", label="Follow newest"))
        else:
            actions.append(Action(id="show", label="Show"))
        study = self._listed_study(project, run)
        held = _gone(study) if study and study not in project.items("study") else None
        actions.append(Action(id="runs", label="Open in Runs", held=held))
        facts = [
            *heading,
            ("Run", self.label_of(project, context.look, run)),
            ("Folder", _relative(project, run)),
            ("Written", _time_of(run)),
        ]
        return [
            FormSection(actions=actions),
            FormSection(
                notes=notes,
                fields=[label] if label is not None else [],
                tables=[
                    FormTable(
                        id="quantities",
                        title="Quantities",
                        rows=rows,
                        empty="The run recorded no quantity.",
                    ),
                    _facts(facts),
                ],
            ),
        ]

    def _deviations_note(
        self, project: Project, model: AnalysisModel, run: Path
    ) -> FormNote | None:
        # One line counting the settings away from the validated model; its list one press away.
        lines = model.deviations(run)
        if not lines:
            return None
        if lines == [UNKNOWN_DEVIATIONS]:
            return FormNote(
                id="deviations",
                tone="warning",
                title="Deviations unknown",
                lines=lines,
                terms=TERMS["deviations"],
            )
        count = len(lines)
        unfolded = (str(project.root), str(run.resolve())) in self.unfolded
        return FormNote(
            id="deviations",
            tone="warning",
            title=f"{count} changed setting{'' if count == 1 else 's'}",
            list=lines if unfolded else None,
            terms=TERMS["deviations"],
            actions=[Action(id="deviations", label="Hide list" if unfolded else "Show list")],
        )

    def _solve_again(self, context: Context, project: Project, run: Path) -> object:
        # The run's solve again, from its own record, where it was cleaned from the store.
        if AnalysisModel(project).state(run) != "removed":
            raise InvalidValueError(
                "The run's solve is still in the store, so the run is not solved again."
            )
        study = self._listed_study(project, run) or None
        queue_rebuild(self.opened.bench.queue, project, run, study=study)
        context.changed("frame:queue")
        return True

    def _group_form(
        self, context: Context, project: Project, results: ResultsFile, key: str
    ) -> list[FormSection]:
        ident = key.partition("/")[2]
        group = next((each for each in results.plot_groups if each.id == ident), None)
        if group is None:
            raise InvalidValueError(f"The results hold no plot group {ident}.")
        entries = [
            Choice(value=node.id, label=self.entry_label(project, context.look, node))
            for node in results.data
        ]
        fields = [
            FormField(
                id="label",
                label="Label",
                kind="text",
                value=group.label or "",
                hint=self.group_label(
                    project, context.look, results, group.model_copy(update={"label": None})
                ),
                resets=group.label is not None,
                changed="value" if group.label is not None else None,
                terms=TERMS["group"],
            ),
        ]
        tables: list[FormTable] = []
        if isinstance(group, SectionGroup):
            entries = [
                each
                for each, node in zip(entries, results.data, strict=True)
                if not isinstance(node, DatasetNode | RevolutionNode)
            ]
        if isinstance(group, MapGroup | LineGroup | PointGroup | SectionGroup):
            fields.append(
                FormField(
                    id="data",
                    label="Data",
                    kind="choice",
                    value=group.data,
                    choices=entries,
                    terms=TERMS["data"],
                )
            )
        offered = self._quantities(project, group)
        if isinstance(group, MapGroup) and _draws(results, group) == "revolved":
            fields += [
                FormField(
                    id="quantity",
                    label="Quantity",
                    kind="choice",
                    value=group.quantity,
                    choices=[Choice(value=q, label=quantity_name(q)) for q in offered],
                ),
                FormField(
                    id="layers.surface",
                    label="Cut faces",
                    kind="toggle",
                    value=group.layers.surface,
                ),
                FormField(
                    id="layers.outline",
                    label="Fluid's boundary",
                    kind="toggle",
                    value=group.layers.outline,
                ),
            ]
            return [
                FormSection(fields=fields, tables=tables),
                FormSection(title="Materials", fields=self._materials(project, group)),
            ]
        if isinstance(group, MapGroup):
            scales = CENTRED_KINDS if group.view in DIFFERENCES else SCALE_KINDS
            fields += [
                FormField(
                    id="quantity",
                    label="Quantity",
                    kind="choice",
                    value=group.quantity,
                    choices=[Choice(value=q, label=quantity_name(q)) for q in offered],
                ),
                *(
                    [
                        FormField(
                            id="view",
                            label="Two runs",
                            kind="choice",
                            value=group.view or "mirrored",
                            choices=[Choice(value=v, label=w) for v, w in TWO_RUNS.items()],
                        )
                    ]
                    if _draws(results, group) in TWO_RUNS
                    else []
                ),
                *_floor_field(context.look, group),
                *self._scrubber(project, context.look, results, group),
                FormField(
                    id="scale",
                    label="Colour scale",
                    kind="choice",
                    # A difference of a group saved with a log scale is drawn on a symmetric log.
                    value="symlog" if group.scale not in scales else group.scale,
                    choices=[Choice(value=v, label=SCALES[v]) for v in scales],
                ),
                *(
                    FormField(
                        id=f"layers.{layer}",
                        label=layer.capitalize(),
                        kind="toggle",
                        value=getattr(group.layers, layer),
                    )
                    for layer in LAYERS
                ),
                # A difference is drawn on a grid of its own, over no run's mesh.
                *(
                    []
                    if group.view in DIFFERENCES
                    else [FormField(id="mesh", label="Mesh", kind="toggle", value=group.mesh)]
                ),
                *(
                    FormField(
                        id=f"layers.{layer}",
                        label=title,
                        kind="choice",
                        value=getattr(group.layers, layer) or "",
                        hint="The first run's." if group.view in DIFFERENCES else None,
                        choices=[
                            Choice(value="", label="None"),
                            *(
                                Choice(value=v, label=_vector_name(v))
                                for v in self._vectors(project, group)
                            ),
                        ],
                    )
                    for layer, title in (("arrows", "Arrows"), ("streamlines", "Streamlines"))
                ),
            ]
        elif isinstance(group, LineGroup):
            fields.append(
                FormField(
                    id="cut",
                    label="Cut",
                    kind="choice",
                    value=group.cut,
                    choices=[Choice(value=c.id, label=_cut_label(c)) for c in results.cuts],
                )
            )
            tables.append(_checks("quantities", "Quantities", offered, group.quantities))
        elif isinstance(group, PointGroup):
            fields.append(
                FormField(
                    id="quantity",
                    label="Quantity",
                    kind="choice",
                    value=group.quantity,
                    choices=[Choice(value=q, label=quantity_name(q)) for q in offered],
                )
            )
            tables.append(_checks("probe", "Probes", [p.id for p in results.probes], group.probes))
        elif isinstance(group, SectionGroup):
            fields += [
                FormField(
                    id="measure",
                    label="Over each section",
                    kind="choice",
                    value=group.measure,
                    choices=[Choice(value=v, label=w) for v, w in MEASURES.items()],
                ),
                FormField(
                    id="current",
                    label="Current",
                    kind="toggle",
                    value=group.current,
                    help="Through sections between the membrane's faces alone, where a section "
                    "parts the two electrodes.",
                ),
            ]
            tables.append(_checks("quantities", "Quantities", offered, group.quantities))
        else:
            drawn = (RunNode, SweepNode, SetNode, DatasetNode)
            tables.append(
                _checks(
                    "data",
                    "Data",
                    [n.id for n in results.data if isinstance(n, drawn)],
                    group.data,
                    {n.id: self.entry_label(project, context.look, n) for n in results.data},
                )
            )
            recorded = ["current_A", "conductance_S", "transport_number", "bias_V"]
            tables.append(_checks("quantities", "Quantities", recorded, group.quantities))
            fields.append(
                FormField(
                    id="residuals",
                    label="Residuals",
                    kind="toggle",
                    value=group.residuals,
                    help="A plot below, of each line of a sweep less each measured file.",
                )
            )
            return [
                FormSection(fields=fields, tables=tables),
                FormSection(
                    title="Measured data", fields=_measured_fields(self.measured(project, group.id))
                ),
                _export_section(group),
            ]
        return [FormSection(fields=fields, tables=tables), _export_section(group)]

    def _materials(self, project: Project, group: MapGroup) -> list[FormField]:
        # A revolution's materials: each an opacity, and a colour where the field does not
        # map it; then the fluid's boundary, swept about the axis.
        fields: list[FormField] = []
        runs = project.results.runs_of(group.data)
        mesh = project.results.mesh(runs[0]) if runs else None
        if mesh is not None:
            import numpy as np

            points, cells, _ = field_values(self.fields(project, runs[0]), group.quantity)
            mapped = set(
                np.unique(cell_materials(np.asarray(points)[:, :2] * 1e9, cells, mesh)).tolist()
            )
            for index, material in enumerate(mesh.materials):
                if not np.any(np.asarray(mesh.material) == index):
                    continue
                title = DOMAINS.get(material, material.capitalize())
                own = group.materials.get(material, MaterialLook())
                fields += _look_fields(
                    f"materials.{material}", title, own, 1.0, colour=index not in mapped
                )
        fields += _look_fields(
            "boundary", "Fluid's boundary", group.boundary, BOUNDARY_OPACITY, colour=True
        )
        return fields

    def _scrubber(
        self, project: Project, look: Look, results: ResultsFile, group: MapGroup
    ) -> list[FormField]:
        # A map over a sweep steps through its points here as in its view's strip.
        node = next((each for each in results.data if each.id == group.data), None)
        if not isinstance(node, SweepNode):
            return []
        folder = project.root / node.sweep
        points = _points(project, look, _sweep_study(project, folder), folder)
        if not points:
            return []
        return [
            FormField(
                id="point",
                label="Point",
                kind="choice",
                value=str(self.point_of(project, group.id, len(points))),
                choices=[Choice(value=str(k), label=p.label) for k, p in enumerate(points)],
            )
        ]

    def _quantities(self, project: Project, group: PlotGroup) -> list[str]:
        if isinstance(group, GlobalGroup):
            return []
        try:
            runs = project.results.runs_of(group.data)
            if runs:
                # A scalar held under its key is offered by its name, as a group names it.
                named = {key: alias for alias, (key, part) in FIELD_ALIASES.items() if part is None}
                held = quantities_of(self.fields(project, runs[0]))
                return [named.get(key, key) for key in held]
        except NanopnpError:
            pass
        return ["potential"]

    def _vectors(self, project: Project, group: MapGroup) -> list[str]:
        try:
            runs = project.results.runs_of(group.data)
            if not runs:
                return []
            fields = self.fields(project, runs[0])
        except NanopnpError:
            return []
        held = {**fields.whole[2], **fields.fluid[2]}
        return [key for key, array in held.items() if array.ndim == 2 and array.shape[1] == 2]


# -- the tree's parts ------------------------------------------------------------------------


def _node(  # noqa: PLR0913 - a node's parts, each a keyword of its own
    branch: str,
    key: str,
    label: str,
    icon: str,
    *,
    tool: str | None = "",
    mark: str | None = None,
    word: str | None = None,
    count: int | None = None,
    stale: str | None = None,
    actions: Sequence[Action] = (),
    nodes: Sequence[dict[str, Any]] = (),
) -> dict[str, Any]:
    found: dict[str, Any] = {"id": node_id(branch, key), "label": label, "icon": icon}
    own = f"{NAME}:{BRANCHES[branch][1]}" if tool == "" else tool
    if own is not None:
        found["tool"] = own
    if mark is not None:
        found["mark"] = mark
        found["word"] = word or ""
        if count is not None:
            found["count"] = count
    if stale is not None:
        found["stale"] = stale
    if actions:
        found["actions"] = [action.model_dump(mode="json", exclude_none=True) for action in actions]
    if nodes:
        found["nodes"] = list(nodes)
    return found


_VELOCITY_KEYS = frozenset(field.key for field in QUANTITY_ROWS if field.component is not None)


def _vector_name(key: str) -> str:
    # A vector drawn as arrows, as a reader names it: the velocity's stored key is no word.
    if key in _VELOCITY_KEYS:
        return "velocity u"
    species = key.removeprefix("j_").removesuffix("_A_m2")
    if key.startswith("j_") and key.endswith("_A_m2") and species:
        return f"{ion_label(species)} current density j"
    return quantity_name(key)


def _look_fields(
    path: str, title: str, look: MaterialLook, opacity: float, *, colour: bool
) -> list[FormField]:
    # A material's opacity, and its colour where the field does not map it: grey where empty.
    found = [
        FormField(
            id=f"{path}.opacity",
            label=f"{title}, opacity",
            kind="number",
            value=look.opacity,
            default=opacity,
            step=0.1,
            digits=2,
            resets=look.opacity != opacity,
            changed="value" if look.opacity != opacity else None,
        )
    ]
    if colour:
        found.append(
            FormField(
                id=f"{path}.colour",
                label=f"{title}, colour",
                kind="text",
                value=look.colour or "",
                hint="Blank: grey.",
                help="Type a colour as # and six hexadecimal digits, as #a0a0a0.",
                resets=look.colour is not None,
                changed="value" if look.colour is not None else None,
            )
        )
    return found


def _set_look(dumped: dict[str, Any], field: str, value: object) -> None:
    # A revolution's material or its boundary, as its form writes it: None resets the value.
    path, _, part = field.rpartition(".")
    if path == "boundary":
        held = dumped["boundary"]
    else:
        material = path.removeprefix("materials.")
        held = dumped["materials"].setdefault(material, MaterialLook().model_dump())
    if part == "opacity":
        default = BOUNDARY_OPACITY if path == "boundary" else 1.0
        held["opacity"] = default if value is None else _opacity(value)
    elif part == "colour":
        held["colour"] = (str(value).strip() or None) if value is not None else None
    else:
        raise InvalidValueError(f"A material has an opacity and a colour, not {part}.")
    if path != "boundary" and held == MaterialLook().model_dump():
        del dumped["materials"][path.removeprefix("materials.")]


def _opacity(value: object) -> float:
    try:
        number = float(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        number = math.nan
    if not 0.0 <= number <= 1.0:
        raise InvalidValueError(f"An opacity is from 0 to 1: 0 ≤ opacity ≤ 1. It is {value}.")
    return number


def _differs(look: Look, found: QuantityDifference) -> TableRow:
    # One number of two runs compared: both values, second less first, and its share of the
    # first's size. A species' current reads in a current's unit.
    key, _, species = found.key.partition(".")
    shown = "current_A" if key == "currents_A" else key
    label = f"{ion_label(species)} current" if species else recorded_name(key)
    first, second = (_valued(look, shown, value) for value in (found.first, found.second))
    number, unit = _in_unit(look, shown, found.difference, signed=True)
    share = (
        "the first is zero"
        if found.share is None
        else with_unit(f"{found.share * PERCENT:+.3g}".replace("-", "\u2212"), "%")
    )
    return TableRow(
        id=found.key,
        label=label,
        lines=[f"{first} and {second}: {with_unit(number, unit)}, {share}"],
    )


def _floor_of(look: Look, value: object, quantity: str) -> float | None:
    # A relative difference's floor typed in the quantity's display unit, held in SI; empty
    # takes the default.
    if value is None or (isinstance(value, str) and not value.strip()):
        return None
    try:
        number = float(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        number = math.nan
    if not (math.isfinite(number) and number > 0.0):
        raise InvalidValueError(
            f"A relative difference's floor is a number above zero: floor > 0. It is {value}."
        )
    return number / scenes.display_of(quantity, look)[1]


def _floor_field(look: Look, group: MapGroup) -> list[FormField]:
    # A relative difference's floor, in the quantity's display unit; empty takes the default.
    if group.view != "relative":
        return []
    unit, factor = scenes.display_of(group.quantity, look)
    held = group.relative_floor
    return [
        FormField(
            id="relative_floor",
            label="Floor",
            kind="number",
            value=None if held is None else held * factor,
            unit=unit or None,
            hint="Blank: a thousandth of the largest |first|.",
            help="Where |first| is under it, the difference is divided by it.",
            resets=held is not None,
            changed="value" if held is not None else None,
        )
    ]


def _set_export(dumped: dict[str, Any], part: str, value: object) -> None:
    # One of a group's saving choices: the figure's format, width and dots per inch, and the
    # data's format, empty for the kind's own.
    defaults = ExportLook().model_dump()
    if part not in defaults:
        raise InvalidValueError(f"A plot group's saving has no choice {part}.")
    if value is None or value == "":
        dumped["export"][part] = defaults[part]
    elif part in ("width_mm", "dpi"):
        try:
            dumped["export"][part] = int(str(value))
        except ValueError:
            raise InvalidValueError(
                f"{part.partition('_')[0].capitalize()} is a whole number, not {value}."
            ) from None
    else:
        dumped["export"][part] = str(value)


def _plot_group(results: ResultsFile, group: str) -> PlotGroup:
    found = next((each for each in results.plot_groups if each.id == group), None)
    if found is None:
        raise InvalidValueError(f"The results hold no plot group {group}.")
    return found


def _scripted_group(results: ResultsFile, group: str) -> PlotGroup:
    # A plot group a script or a notebook draws: any but one over a revolution (WB-122).
    found = _plot_group(results, group)
    if isinstance(found, MapGroup) and isinstance(_entry(results, found.data), RevolutionNode):
        raise InvalidValueError(
            "This plot is a 3D revolution, which no script draws. Use Save PNG on its view."
        )
    return found


def _export_section(group: PlotGroup) -> FormSection:
    # A group saved for a paper: the figure's format, width and dots per inch, the data's
    # format, and the two saves, each a command of the page, which saves the file it reads.
    look = group.export
    data = DATA_FORMATS["map" if isinstance(group, MapGroup) else "plot"]
    return FormSection(
        title="Export",
        fields=[
            FormField(
                id="export.figure",
                label="Figure",
                kind="choice",
                value=look.figure,
                choices=[Choice(value=v, label=w) for v, w in EXPORTS["figure"].items()],
            ),
            FormField(
                id="export.width_mm",
                label="Width",
                kind="choice",
                help="85 mm is a journal's column, 175 mm its page.",
                value=str(look.width_mm),
                choices=[Choice(value=v, label=w) for v, w in EXPORTS["width_mm"].items()],
            ),
            FormField(
                id="export.dpi",
                label="Resolution",
                kind="choice",
                value=str(look.dpi),
                choices=[Choice(value=v, label=w) for v, w in EXPORTS["dpi"].items()],
                held=None if look.figure == "png" else "A PDF and an SVG are drawn as vectors.",
            ),
            FormField(
                id="export.data",
                label="Data",
                kind="choice",
                value=look.data or data[0],
                choices=[Choice(value=v, label=v.upper()) for v in data],
            ),
        ],
        actions=[
            *(
                Action(
                    id=f"save-{kind}",
                    label=f"Save {kind}",
                    command=f"{NAME}:save",
                    args={"group": group.id, "kind": kind},
                )
                for kind in ("figure", "data")
            ),
            # The group as Python: a script on the clipboard, or a notebook in Marimo.
            Action(
                id="copy-python",
                label="Copy Python",
                symbol="python",
                command=f"{NAME}:copy-python",
                args={"group": group.id},
            ),
            Action(
                id="open-notebook",
                label="Open in Marimo",
                symbol="notebook",
                command=f"{NAME}:open-notebook",
                args={"group": group.id},
                held=None if marimo_installed() else MARIMO_MISSING,
            ),
        ],
    )


def _measured_fields(held: dict[str, str]) -> list[FormField]:
    # A measured file's columns, named by their headers, and the file itself, read by them.
    def text(ident: str, label: str, help: str | None = None, hint: str | None = None) -> FormField:
        return FormField(
            id=f"measured.{ident}",
            label=label,
            kind="text",
            value=held[ident],
            help=help,
            hint=hint,
            resets=held[ident] != MEASURED[ident],
            changed="value" if held[ident] != MEASURED[ident] else None,
        )

    return [
        text(
            "x_column",
            "Bias column",
            "The column's header. The bias is the trans side's less the cis.",
        ),
        text("x_unit", "Bias unit"),
        text("y_column", "Measured column", "The column's header."),
        FormField(
            id="measured.y_key",
            label="Measured quantity",
            kind="choice",
            value=held["y_key"],
            choices=[Choice(value=key, label=recorded_name(key)) for key in DATASET_KEYS[1:]],
        ),
        text("y_unit", "Measured unit"),
        text("error_column", "Error column", "The column's header.", "Blank: no error bars."),
        text("error_unit", "Error unit"),
        FormField(
            id="measured.file",
            label="Measured file",
            kind="file",
            value=None,
            accepts=list(MEASURED_SUFFIXES),
            help="A table with a header row, read by the columns above and copied into the "
            "project's inputs.",
        ),
    ]


def _draws(results: ResultsFile, group: PlotGroup) -> str:
    # How a group is drawn, which picks the views its node opens: a map over two runs compared
    # by its view, a relative difference as a difference, over a revolution in 3D; any other
    # group by its kind.
    if not isinstance(group, MapGroup):
        return group.kind
    node = next((each for each in results.data if each.id == group.data), None)
    if isinstance(node, ComparisonNode):
        view = group.view or "mirrored"
        return "difference" if view == "relative" else view
    return "revolved" if isinstance(node, RevolutionNode) else "map"


def _delete() -> Action:
    # It asks nothing first: the deletion is a step that Ctrl+Z takes back (WB-107).
    return Action(id="delete", label="Delete")


def _moves(keys: Sequence[str], key: str) -> list[Action]:
    at = list(keys).index(key)
    held_up = "It is first." if at == 0 else None
    held_down = "It is last." if at == len(keys) - 1 else None
    return [
        Action(id="up", label="Move up", held=held_up),
        Action(id="down", label="Move down", held=held_down),
        Action(id="remove", label="Remove"),
    ]


def _sweep_actions() -> list[Action]:
    return [
        Action(id="global", label="Plot current against bias"),
        Action(id="map", label="Plot map"),
    ]


def _selected(branch: str, key: str) -> dict[str, str]:
    # A write's answer selecting a node names its tool too: the frame's tree has not yet read the
    # node the write made, so it cannot find the tool by the node.
    noun = "group" if branch == "groups" else branch
    return {"select": node_id(branch, key), "tool": f"{NAME}:{noun}"}


def _noun(tool: str) -> str:
    noun = tool.removeprefix(f"{NAME}:")
    if noun == tool or noun not in TOOLS:
        raise InvalidValueError(f"Analysis has no tool {tool}.")
    return noun


def _entry(results: ResultsFile, key: str) -> DataNode:
    found = next((node for node in results.data if node.id == key), None)
    if found is None:
        raise InvalidValueError(f"The results hold no entry {key}.")
    return found


def _names(run: Path) -> dict[str, str]:
    try:
        return RunData.open(run).names()
    except (NanopnpError, ValueError):
        return {}


def _deviation_mark(project: Project, run: Path) -> tuple[str | None, str | None, int | None]:
    lines = AnalysisModel(project).deviations(run)
    if not lines:
        return None, None, None
    if lines == [UNKNOWN_DEVIATIONS]:
        return "warning", "Deviations unknown", None
    count = len(lines)
    return (
        "warning",
        f"{count} deviation{'' if count == 1 else 's'} from the validated model",
        count,
    )


def _run_words(look: Look, study: str, run: Path) -> str:
    record = held_record(run)
    bias = None if record is None else _number(record.quantities.get("bias_V"))
    return f"{study}, {'no bias' if bias is None else _valued(look, 'bias_V', bias)}"


def _in_unit(
    look: Look,
    key: str,
    value: float,
    *,
    signed: bool = False,
    units: Mapping[str, str] | None = None,
    figures: int = FIGURES,
) -> tuple[str, str]:
    # A value of a key in its display unit: its number, a true minus where negative, and its unit.
    # A variable's unit is the one of ``units``, its sweep's.
    symbol, factor = swept_in(look, key, units or {})
    number = f"{value * factor:{'+' if signed else ''}.{figures}g}".replace("-", "\u2212")
    return number, symbol


def _in_unit_apart(look: Look, key: str, one: float, two: float) -> tuple[str, str, str]:
    # Two values of a key in its display unit, a bias signed, in the figures that tell unlike ones
    # apart: their two numbers and their unit.
    signed = key.rpartition(".")[2] == "bias_V"
    for figures in range(FIGURES, EVERY_FIGURE + 1):
        first, unit = _in_unit(look, key, one, signed=signed, figures=figures)
        second, _ = _in_unit(look, key, two, signed=signed, figures=figures)
        if first != second or one == two:
            break
    return first, second, unit


def _valued(look: Look, key: str, value: float, units: Mapping[str, str] | None = None) -> str:
    # A bias reads +50 mV, signed; another value 1.5 nA.
    signed = key.rpartition(".")[2] == "bias_V"
    return with_unit(*_in_unit(look, key, value, signed=signed, units=units))


def _assigned(look: Look, path: str, value: object, units: Mapping[str, str]) -> str:
    # A sweep's value of a case path as a name reads it: a bias alone, else its quantity's name.
    key = path.rsplit(".", 1)[-1]
    number = _number(value)
    if number is None:
        return f"{recorded_name(key)} {_said(value)}"
    said = _valued(look, path, number, units)
    return said if key == "bias_V" else f"{recorded_name(key)} {said}"


def _swept_axes(sweep: Path) -> dict[str, list[float]]:
    # Each case path a sweep's points vary, with the numbers they take, in their order.
    try:
        members = read_members(sweep)
    except SweepCollectionError:
        return {}
    taken: dict[str, list[float]] = {}
    for member in members:
        for path, value in member.assignments.items():
            number = _number(value)
            if number is not None:
                taken.setdefault(path, []).append(number)
    return {path: values for path, values in taken.items() if len(set(values)) > 1}


def _sweep_words(look: Look, study: str, sweep: Path) -> str:
    # A sweep named by its study and each axis's range: charged-tube, bias -50 to +50 mV.
    axes, units = _swept_axes(sweep), swept_units(sweep)
    parts = []
    for path, values in axes.items():
        key = path.rsplit(".", 1)[-1]
        signed = key == "bias_V"
        low, unit = _in_unit(look, path, min(values), signed=signed, units=units)
        high, _ = _in_unit(look, path, max(values), signed=signed, units=units)
        parts.append(f"{recorded_name(key)} {low} to {with_unit(high, unit)}")
    said = ", ".join(parts) or f"sweep {sweep.name}"
    return f"{study}, {said}" if study else said


def _sweep_study(project: Project, sweep: Path) -> str:
    # The study whose sweep a folder is, a deleted one with its runs kept too; "" where none is.
    held = sweep.resolve()
    for study in project.items("study"):
        if any(each.resolve() == held for each in project.runs.sweeps(study)):
            return study
    for gone in project.runs.deleted(read=record_of):
        if any(each.resolve() == held for each in gone.sweeps):
            return gone.name
    return ""


def _initial(words: str) -> str:
    # The words with their first letter raised alone: str.capitalize would lower "Na" and "SO4".
    return words[:1].upper() + words[1:]


def _along(cut: Cut) -> str:
    # Where a line runs, in words: along the axis, or along z at r = 2 nm.
    if cut.label:
        return f"along {cut.label}"
    if cut.axis == "points":
        return f"from {_ends_words(cut)}"
    if cut.axis == "r":
        return "along axis" if cut.at_nm == 0.0 else f"along z at {_placed('r', cut.at_nm)}"
    return f"along r at {_placed('z', cut.at_nm)}"


def _placed(axis: str, at_nm: float | None) -> str:
    # A place on an axis, r = 2 nm, which no line breaks within.
    return f"{axis}\u00a0=\u00a0{with_unit(typeset(f'{at_nm:.4g}'), 'nm')}"


def _ends_words(cut: Cut) -> str:
    # A two-point cut's ends in words: (r, z) = (0, -3) to (1, 3) nm.
    first, second = cut.ends_nm or ((0.0, 0.0), (0.0, 0.0))
    said = f"(r, z) = ({first[0]:.4g}, {first[1]:.4g}) to ({second[0]:.4g}, {second[1]:.4g})"
    return with_unit(said.replace("-", "\u2212"), "nm")


def _points(project: Project, look: Look, study: str, sweep: Path) -> list[_Run]:
    try:
        members = read_members(sweep)
    except SweepCollectionError:
        return []
    found, units = [], swept_units(sweep)
    for member in members:
        if member.directory is None:
            continue
        values = ", ".join(
            _assigned(look, path, value, units) for path, value in member.assignments.items()
        )
        folder = project.runs.member(sweep, member.directory, read=record_of)
        found.append(
            _Run(folder, study, f"{study}, {values or f'point {member.index + 1}'}", point=True)
        )
    return found


def _told_apart(runs: list[_Run]) -> None:
    # Two runs of one name are told apart by their time of day, and by their date where that ties.
    tied = _tied(runs)
    stems = {id(run): run.label for run in tied}
    for layout in ("%H:%M:%S", "%Y-%m-%d %H:%M:%S"):
        if not tied:
            return
        for run in tied:
            run.label = f"{stems[id(run)]}, {_time_of(run.folder, layout)}"
        tied = _tied(tied)


def _tied(runs: list[_Run]) -> list[_Run]:
    counts = Counter(run.label for run in runs)
    return [run for run in runs if counts[run.label] > 1]


def _case_differences(one: RunData, two: RunData) -> list[tuple[str, object, object]]:
    # What parts two runs' cases, less the name a case is given, which no solve reads.
    return [each for each in differences(one, two) if each[0] != "name"]


def _both(look: Look, path: str, one: object, two: object) -> list[str]:
    # Two runs' values of one case path, each with its unit and told apart: a bias +50 mV, signed.
    a, b = _number(one), _number(two)
    if path.endswith("bias_V") and a is not None and b is not None:
        first, second, unit = _in_unit_apart(look, path, a, b)
        return [with_unit(first, unit), with_unit(second, unit)]
    return words_apart(look, path, one, two)


def _compared(project: Project, look: Look, node: ComparisonNode) -> str:
    try:
        found = _case_differences(
            RunData.open(project.root / node.runs[0]), RunData.open(project.root / node.runs[1])
        )
    except (NanopnpError, ValueError):
        return f"{node.id}, two runs compared"
    if not found:
        return f"{node.id}, two equal cases"
    # The difference a reader looks for first: the bias, else the first in a number, else the first.
    numeric = [
        each for each in found if _number(each[1]) is not None and _number(each[2]) is not None
    ]
    path, first, second = next(
        (each for each in numeric if each[0].endswith("bias_V")),
        numeric[0] if numeric else found[0],
    )
    key = path.rsplit(".", 1)[-1]
    a, b = _number(first), _number(second)
    if a is not None and b is not None:
        low, high, unit = _in_unit_apart(look, key, a, b)
        said = f"{recorded_name(key)} {low} or {with_unit(high, unit)}"
    else:
        said = f"{recorded_name(key)} {_said(first)} or {_said(second)}"
    others = len(found) - 1
    if others:
        said += f", and {others} more difference{'' if others == 1 else 's'}"
    return said


def _said(value: object) -> str:
    if isinstance(value, int | float) and not isinstance(value, bool):
        return typeset(f"{value:.6g}" if isinstance(value, float) else str(value))
    if value is None:
        return "unset"
    if isinstance(value, list | tuple):
        return listed_words([_said(each) for each in value])
    return str(value)


def _headed(look: Look, quantity: str, names: dict[str, str]) -> str:
    # A column's head: the field's name, with its display unit where it has one.
    unit = scenes.display_of(quantity, look)[0]
    title = field_title(quantity, names)
    return f"{title} ({unit})" if unit else title


def _halved(results: ResultsFile, group: MapGroup, side: str, drawn: _Drawn) -> bool:
    # Whether the read ``drawn`` draws the group's two runs as the halves of one mirrored map.
    return (
        drawn == "pair"
        and not side
        and group.view != "side_by_side"
        and any(isinstance(node, ComparisonNode) for node in results.data if node.id == group.data)
    )


def _places(probes: Sequence[Probe]) -> tuple[np.ndarray, np.ndarray]:
    import numpy as np

    r = np.array([probe.r_nm for probe in probes], dtype=np.float64)
    return r, np.array([probe.z_nm for probe in probes], dtype=np.float64)


def _probe_label(probe: Probe) -> str:
    return (
        probe.label or f"Probe {probe.id} at {_placed('r', probe.r_nm)}, {_placed('z', probe.z_nm)}"
    )


def _cut_label(cut: Cut) -> str:
    if cut.axis == "points":
        return cut.label or f"Cut {cut.id}, {_ends_words(cut)}"
    return cut.label or f"Cut {cut.id}, {_placed(cut.axis, cut.at_nm)}"


def _info(ident: str, lines: list[str]) -> FormNote:
    return FormNote(id=ident, tone="info", lines=lines)


def _shown(ident: str, label: str, value: str, held: str) -> FormField:
    return FormField(
        id=ident,
        label=label,
        kind="text",
        value=value,
        held=held,
    )


def _facts(rows: Sequence[tuple[str, str]]) -> FormTable:
    # What is read from a run or an entry and not set here: text, not boxes.
    return FormTable(
        id="about",
        title="About",
        rows=[
            TableRow(id=label.lower(), label=label, lines=[value or "unknown"])
            for label, value in rows
        ],
        empty="Nothing is known yet.",
    )


def _checks(
    prefix: str,
    title: str,
    offered: Sequence[str],
    checked: Sequence[str],
    names: dict[str, str] | None = None,
) -> FormTable:
    every = [*checked, *(each for each in offered if each not in checked)]
    return FormTable(
        id=prefix,
        title=title,
        rows=[
            TableRow(
                id=f"{prefix}:{each}",
                label=recorded_name(each)
                if prefix == "quantities"
                else (names or {}).get(each, each),
                pressed=each in checked,
                actions=[Action(id=f"{prefix}:{each}", label="Show or hide")],
            )
            for each in every
        ],
        empty="Nothing to choose yet.",
    )


def _label(value: object) -> str | None:
    return (str(value).strip() or None) if value else None


def _finite(value: object, what: str) -> float:
    try:
        number = float(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        number = math.nan
    if not math.isfinite(number):
        raise InvalidValueError(f"{what} is a finite number in nm, not {value}.")
    return number


# -- the form's writes -----------------------------------------------------------------------


def _kind_word(node: DataNode) -> str:
    # An entry's kind as a step names it: Run, Sweep, Comparison or Revolution.
    return node.kind.capitalize()


def _set_said(
    results: ResultsFile, noun: str, key: str, field: str | None, action: str | None
) -> str:
    # The undo step a form's write makes, named by what it does to which node.
    if noun == "data":
        return f"{_kind_word(_entry(results, key))} {key} changed"
    if noun == "definitions":
        return f"Definition {key} changed"
    if noun == "marks":
        kind, _, ident = key.partition("/")
        verb = "changed" if field == "label" else "moved"
        return f"{kind.capitalize()} {ident} {verb}"
    if noun == "quantities":
        quantity = (action or "").partition(":")[2]
        verb = "hidden" if quantity in results.quantities else "shown"
        return f"Quantity {recorded_name(quantity or key)} {verb}"
    return f"Plot group {key.partition('/')[2]} changed"


def _set_data(
    project: Project,
    results: ResultsFile,
    key: str,
    field: str | None,
    value: object,
    action: str | None,
) -> ResultsFile:
    if field != "label":
        raise InvalidValueError(f"A data entry has no value {field}.")
    node = _entry(results, key)
    label = str(value).strip() if value else None
    data = [
        each.model_copy(update={"label": label}) if each is node else each for each in results.data
    ]
    return _validated(results, data=data)


def _set_definition(
    project: Project,
    results: ResultsFile,
    key: str,
    field: str | None,
    value: object,
    action: str | None,
) -> None:
    held = results.definitions.own.get(key)
    if held is None:
        raise InvalidValueError(f"The results hold no definition {key}.")
    if field == "expression":
        text = "0" if value is None else str(value).strip()
        try:
            number: float | None = float(text)
        except ValueError:
            number = None
        made = (
            Variable(value=number, unit=held.unit)
            if number is not None and math.isfinite(number)
            else Variable(expression=text, unit=held.unit)
        )
    elif field == "unit":
        made = held.model_copy(update={"unit": str(value or "1")})
        made = Variable.model_validate(made.model_dump())
    else:
        raise InvalidValueError(f"A definition has no value {field}.")
    project.results.set_definition(key, made)


def _set_mark(
    project: Project,
    results: ResultsFile,
    key: str,
    field: str | None,
    value: object,
    action: str | None,
) -> ResultsFile:
    kind, _, ident = key.partition("/")
    if kind == "probe":
        probes = list(results.probes)
        at = next((k for k, p in enumerate(probes) if p.id == ident), None)
        if at is None or field not in ("label", "r_nm", "z_nm"):
            raise InvalidValueError(f"The probe {ident} has no value {field}.")
        moved: dict[str, object]
        if field == "label":
            moved = {"label": _label(value)}
        else:
            number = _finite(value, f"A probe's {field[0]}")
            # As a place on a map is: at -r, a mirrored map would mark each run on the other's half.
            moved = {field: abs(number) if field == "r_nm" else number}
        probes[at] = probes[at].model_copy(update=moved)
        return _validated(results, probes=probes)
    if kind == "cut":
        cuts = list(results.cuts)
        at = next((k for k, c in enumerate(cuts) if c.id == ident), None)
        if at is None or field not in ("label", "axis", "at_nm", *END_FIELDS):
            raise InvalidValueError(f"The cut {ident} has no value {field}.")
        cut = cuts[at]
        if field == "label":
            update: dict[str, object] = {"label": _label(value)}
        elif cut.ends_nm is not None:
            if field not in END_FIELDS:
                raise InvalidValueError(f"The cut {ident} {TWO_ENDS}")
            end, axis = END_FIELDS[field]
            ends = [list(each) for each in cut.ends_nm]
            typed = _finite(value, f"An end's {'rz'[axis]}")
            ends[end][axis] = abs(typed) if axis == 0 else typed
            update = {"ends_nm": [tuple(each) for each in ends]}
        elif field == "axis" and value == "points":
            update = {"axis": "points", "at_nm": None, "ends_nm": _ends_across(project, cut)}
        elif field == "axis":
            update = {"axis": value, "at_nm": _cut_at(value, cut.at_nm)}
        elif field == "at_nm":
            update = {"at_nm": _cut_at(cut.axis, value)}
        else:
            raise InvalidValueError(f"The cut {ident} runs along r or z: it has no ends.")
        cuts[at] = _cut_checked({**cut.model_dump(), **update})
        return _validated(results, cuts=cuts)
    raise InvalidValueError(f"Analysis's tree has no mark {key}.")


def _cut_at(axis: object, value: object) -> float:
    # Along z at -r neither run has a field: the cut is held at |r|, as a probe is.
    at = _finite(value, "A cut's position")
    return abs(at) if axis == "r" else at


def _cut_checked(dumped: dict[str, Any]) -> Cut:
    # A cut as the file reads it; a refusal says the first thing it refuses in plain words.
    try:
        return Cut.model_validate(dumped)
    except ValidationError as error:
        raise InvalidValueError(said(error.errors()[0])) from None


def _ends_across(project: Project, cut: Cut) -> list[tuple[float, float]]:
    # A cut along r or z turned into one between two points keeps its line, its ends at the
    # shown run's close-up of the pore, or 5 nm out where no run is shown.
    reach_r = reach_z = CUT_REACH_NM
    try:
        runs = project.results.runs_of(SHOWN)
        if runs:
            _, reach_r, _, reach_z = pore_window(AnalysisSide.fields(project, runs[0]))
    except NanopnpError:
        pass
    at = cut.at_nm or 0.0
    if cut.axis == "r":
        return [(at, -reach_z), (at, reach_z)]
    return [(0.0, at), (reach_r, at)]


def _set_quantities(
    project: Project,
    results: ResultsFile,
    key: str,
    field: str | None,
    value: object,
    action: str | None,
) -> ResultsFile:
    shown = list(results.quantities)
    word, _, quantity = (action or "").partition(":")
    if word != "quantities" or not quantity:
        raise InvalidValueError("A quantity is checked or unchecked in the list.")
    shown = [q for q in shown if q != quantity] if quantity in shown else [*shown, quantity]
    return results.model_copy(update={"quantities": shown})


def _set_group(
    look: Look,
    project: Project,
    results: ResultsFile,
    key: str,
    field: str | None,
    value: object,
    action: str | None,
) -> ResultsFile:
    ident = key.partition("/")[2]
    groups = list(results.plot_groups)
    at = next((k for k, g in enumerate(groups) if g.id == ident), None)
    if at is None:
        raise InvalidValueError(f"The results hold no plot group {ident}.")
    dumped = groups[at].model_dump()
    if action is not None:
        part, _, chosen = action.partition(":")
        listed_part = {"quantities": "quantities", "data": "data", "probe": "probes"}.get(part)
        held = dumped.get(listed_part or "")
        if listed_part is None or not isinstance(held, list):
            raise InvalidValueError(f"A plot group has no action {action}.")
        dumped[listed_part] = (
            [x for x in held if x != chosen] if chosen in held else [*held, chosen]
        )
    elif field == "label":
        dumped["label"] = _label(value)
    elif field is not None and field.startswith("layers."):
        part = field.removeprefix("layers.")
        if part in ("arrows", "streamlines"):
            dumped["layers"][part] = str(value) if value else None
        elif part in LAYERS:
            dumped["layers"][part] = bool(value) if value is not None else True
        else:
            raise InvalidValueError(f"A map has no layer {part}.")
    elif (
        field is not None and field.startswith(("materials.", "boundary.")) and "boundary" in dumped
    ):
        _set_look(dumped, field, value)
    elif field is not None and _plotted(field) in dumped:
        _set_plotted(look, dumped, field, value)
    elif field == "view" and "view" in dumped:
        if value not in TWO_RUNS:
            raise InvalidValueError(
                f"Two runs are drawn {listed_words(list(TWO_RUNS.values()), 'or').lower()}, "
                f"not {_said(value)}."
            )
        dumped["view"] = value
    elif field in ("data", "quantity", "scale", "cut", "mesh") and field in dumped:
        defaults = {"quantity": "potential", "scale": "linear", "mesh": False}
        dumped[field] = value if value is not None else defaults.get(field, dumped[field])
        if field == "data" and "view" in dumped:
            # A map over two runs compared draws them as its view says, and any other map has none.
            compared = isinstance(
                next((node for node in results.data if node.id == dumped["data"]), None),
                ComparisonNode,
            )
            dumped["view"] = (dumped["view"] or "mirrored") if compared else None
    else:
        raise InvalidValueError(f"The plot group {ident} has no value {field}.")
    _forget_ends(dumped, groups[at])
    try:
        groups[at] = type(groups[at]).model_validate(dumped)
    except ValidationError as error:
        raise InvalidValueError(said(error.errors()[0])) from None
    return _validated(results, plot_groups=groups)


def _forget_ends(dumped: dict[str, Any], was: PlotGroup) -> None:
    # A map's range and floor are in SI of the quantity they were set for, and a relative
    # difference's range is a fraction: neither carries over to what the map now draws.
    if not isinstance(was, MapGroup):
        return
    if dumped["quantity"] != was.quantity:
        dumped.update(range=None, relative_floor=None)
    elif (dumped["view"] == "relative") != (was.view == "relative"):
        dumped["range"] = None


def _plotted(field: str) -> str:
    # The key of a group's file that ``_set_plotted`` sets for ``field``; "" for none.
    if field.startswith("export."):
        return "export"
    return field if field in ("relative_floor", "measure", "current", "residuals") else ""


def _set_plotted(look: Look, dumped: dict[str, Any], field: str, value: object) -> None:
    # A saved figure's and data's choices, a relative difference's floor, a section plot's
    # measure and current, and a global plot's residuals; None resets each.
    if field.startswith("export."):
        _set_export(dumped, field.removeprefix("export."), value)
        return
    if field == "relative_floor":
        dumped[field] = _floor_of(look, value, dumped["quantity"])
        return
    if field != "measure":
        dumped[field] = bool(value) if value is not None else field == "residuals"
        return
    if value is not None and value not in MEASURES:
        raise InvalidValueError(
            f"A section plot reads an average or an integral, not {_said(value)}."
        )
    dumped["measure"] = value or "average"


# -- a map's layers --------------------------------------------------------------------------


def _noted(drawn: Arrays, note: str) -> Arrays:
    # A map's head with a note of its own after the scene's.
    head = dict(drawn.head)
    head["notes"] = [*cast("list[str]", head["notes"]), note]
    return Arrays(head=head, arrays=drawn.arrays)


def _python_commands(group: str) -> list[dict[str, Any]]:
    # A plot group's Python as its view's strip offers it, icons alone (WB-122): the form's
    # *Export* offers the same two with their words.
    return [
        scenes.SceneCommand(
            id="copy-python",
            label="Copy Python",
            icon="python",
            command=f"{NAME}:copy-python",
            args={"group": group},
            hint="a script that draws this plot",
        ).model_dump(mode="json"),
        scenes.SceneCommand(
            id="open-notebook",
            label="Open in Marimo",
            icon="notebook",
            command=f"{NAME}:open-notebook",
            args={"group": group},
            hint="a notebook of this plot, in a new tab",
        ).model_dump(mode="json"),
    ]


def _pythoned(read: Callable[..., Any]) -> Callable[..., Any]:
    # A plot group's read whose scene carries its Python's commands for the view's strip.
    @functools.wraps(read)
    def scene(context: Context, group: str, **view: str) -> object:
        drawn = read(context, group, **view)
        commands = _python_commands(group)
        if isinstance(drawn, Arrays):
            return Arrays(head={**drawn.head, "commands": commands}, arrays=drawn.arrays)
        if isinstance(drawn, dict):
            return {**drawn, "commands": commands}
        return drawn

    return scene


def _chosen(drawn: Arrays, choosers: list[Any]) -> Arrays:
    # A map's head with the choices its view's strip draws.
    return Arrays(head={**drawn.head, "choosers": choosers}, arrays=drawn.arrays)


def _titled(drawn: Arrays, run: str) -> Arrays:
    # A map of one run of several names the run after its field.
    head = dict(drawn.head)
    head["title"] = f"{head['title']}, {run}"
    return Arrays(head=head, arrays=drawn.arrays)


def _layered(
    drawn: Arrays,
    sides: Sequence[tuple[SolutionFields, float]],
    group: MapGroup,
    cuts: Sequence[Cut] = (),
    *,
    of_first: bool = False,
) -> Arrays:
    # The group's layers over a drawn map; each of ``sides``, a run's fields and the sign of r it
    # is drawn at, carries its arrows, the longest over all of them one cell long, and its
    # streamlines, over the close-up of the pore alone. A note says so of each that is drawn, and
    # names the first run where they are its own over a difference. Each cut between two points is
    # a line of its own, ``cut/<id>``, on each side.
    head = dict(drawn.head)
    arrays = dict(drawn.arrays)
    layers = [dict(layer) for layer in cast("list[dict[str, Any]]", head["layers"])]
    for layer in layers:
        if layer["id"] == "field":
            layer["shown"] = group.layers.surface
            if not group.layers.contours and layer.get("contours") is not None:
                layer["contours"] = {"levels": [], "texts": []}
        elif layer["id"] == "outline":
            layer["shown"] = group.layers.outline
        elif layer["id"] == "mesh":
            layer["shown"] = group.mesh
    if group.layers.arrows and sides:
        import numpy as np

        low, high, z_low, z_high = (float(end) for end in cast("list[float]", head["window_nm"]))
        window = (max(low, 0.0), max(abs(low), high), z_low, z_high)
        top = max(_arrow_top(fields, group.layers.arrows, window) for fields, _ in sides)
        parts = [
            arrow_segments(fields, group.layers.arrows, window, top=top)
            * np.asarray([sign, 1.0], dtype=np.float32)
            for fields, sign in sides
        ]
        segments = np.ascontiguousarray(np.concatenate(parts), dtype=np.float32)
        if segments.size:
            arrays["arrows.points"] = segments
            layers.append(
                scenes.LinesLayer(
                    id="arrows",
                    title=f"Arrows of {_vector_name(group.layers.arrows)}",
                    points="arrows.points",
                    segments=True,
                    role="outline",
                ).model_dump(mode="json")
            )
    if group.layers.streamlines and sides:
        import numpy as np

        low, high, z_low, z_high = (float(end) for end in cast("list[float]", head["window_nm"]))
        window = (max(low, 0.0), max(abs(low), high), z_low, z_high)
        parts = [
            streamline_segments(_streamlines(fields, group.layers.streamlines, window), window)
            * np.asarray([sign, 1.0], dtype=np.float32)
            for fields, sign in sides
        ]
        segments = np.ascontiguousarray(np.concatenate(parts), dtype=np.float32)
        if segments.size:
            arrays["streamlines.points"] = segments
            layers.append(
                scenes.LinesLayer(
                    id="streamlines",
                    title=f"Streamlines of {_vector_name(group.layers.streamlines)}",
                    points="streamlines.points",
                    segments=True,
                    role="outline",
                ).model_dump(mode="json")
            )
    for cut in cuts:
        if cut.ends_nm is None:
            continue
        import numpy as np

        ends = np.asarray(cut.ends_nm, dtype=np.float32)
        signs = sorted({sign for _, sign in sides} or {1.0}, reverse=True)
        arrays[f"cut/{cut.id}.points"] = np.concatenate(
            [ends * np.asarray([sign, 1.0], dtype=np.float32) for sign in signs]
        )
        layers.append(
            scenes.LinesLayer(
                id=f"cut/{cut.id}",
                title=_cut_label(cut),
                points=f"cut/{cut.id}.points",
                segments=True,
                role="cut",
            ).model_dump(mode="json")
        )
    head["layers"] = layers
    result = Arrays(head=head, arrays=arrays)
    traced = [layer for layer in ("arrows", "streamlines") if f"{layer}.points" in arrays]
    if not traced:
        return result
    whose = " of the first run," if of_first else ":"
    return _noted(result, f"{_initial(listed_words(traced))}{whose} near the pore only.")


def _streamlines(
    fields: SolutionFields, vector: str, window_nm: tuple[float, float, float, float]
) -> tuple[np.ndarray, ...]:
    # A run's streamlines over a window, traced once and kept while its fields are: a map reads
    # again on every write of the results, and a trace takes most of a second.
    with _STREAMLINES_LOCK:
        _STREAMLINES[:] = [entry for entry in _STREAMLINES if entry[0]() is not None]
        for held, named, window, lines in _STREAMLINES:
            if held() is fields and named == vector and window == window_nm:
                return lines
    lines = field_streamlines(fields, vector, window_nm).lines
    with _STREAMLINES_LOCK:
        _STREAMLINES.append((weakref.ref(fields), vector, tuple(window_nm), lines))
        del _STREAMLINES[:-_KEPT_STREAMLINES]
    return lines


def streamline_segments(
    lines: Sequence[np.ndarray], window_nm: tuple[float, float, float, float]
) -> np.ndarray:
    """Return streamlines as segments' ends, ``[2n, 2]`` in nm, each with a head at its middle.

    Each line's successive vertices are a segment each; at its middle vertex stand two strokes,
    each a quarter of a seed cell long and turned 30° from the line, pointing along it.
    """
    import numpy as np

    cell = min(window_nm[1] - window_nm[0], window_nm[3] - window_nm[2]) / STREAMLINES_ACROSS
    parts: list[np.ndarray] = []
    for line in lines:
        points = np.asarray(line, dtype=np.float64)
        if len(points) < 2:
            continue
        parts.append(np.stack([points[:-1], points[1:]], axis=1).reshape(-1, 2))
        middle = len(points) // 2
        along = points[min(middle + 1, len(points) - 1)] - points[max(middle - 1, 0)]
        size = float(np.hypot(*along))
        if size > 0.0:
            tip = points[middle]
            heads = _heads(tip[None, :], along[None, :] / size, np.array([ARROW_HEAD * cell]))
            parts.append(np.stack([tip, heads[0][0], tip, heads[1][0]]))
    if not parts:
        return np.zeros((0, 2), dtype=np.float32)
    return np.ascontiguousarray(np.concatenate(parts), dtype=np.float32)


def _heads(tip: np.ndarray, along: np.ndarray, length: np.ndarray) -> list[np.ndarray]:
    # An arrow's head at each tip: two strokes ``length`` long, each turned 30° back from the
    # unit direction ``along``.
    import numpy as np

    d_r, d_z = along[:, 0], along[:, 1]
    heads = []
    for turn in (_HEAD_ANGLE, -_HEAD_ANGLE):
        back_r = -(d_r * math.cos(turn) - d_z * math.sin(turn))
        back_z = -(d_r * math.sin(turn) + d_z * math.cos(turn))
        heads.append(tip + length[:, None] * np.stack([back_r, back_z], axis=1))
    return heads


def _arrow_top(
    fields: SolutionFields, vector: str, window_nm: tuple[float, float, float, float]
) -> float:
    import numpy as np

    found = field_arrows(fields, vector, window_nm)
    size = np.hypot(found.v_r, found.v_z)
    return float(size.max()) if size.size else 0.0


def arrow_segments(
    fields: SolutionFields,
    vector: str,
    window_nm: tuple[float, float, float, float],
    *,
    top: float | None = None,
) -> np.ndarray:
    """Return a vector field's arrows over a window as segments' ends, ``[3n * 2, 2]`` in nm.

    Each arrow stands centred on its cell, the longest one cell long, the others in proportion
    to their size, with a head of two strokes a quarter of its length. ``top``, where given, is
    the size one cell long, as over two runs drawn together.
    """
    import numpy as np

    found = field_arrows(fields, vector, window_nm)
    size = np.hypot(found.v_r, found.v_z)
    if top is None:
        top = float(size.max()) if size.size else 0.0
    if not math.isfinite(top) or top <= 0.0:
        return np.zeros((0, 2), dtype=np.float32)
    cell = min(window_nm[1] - window_nm[0], window_nm[3] - window_nm[2]) / ARROWS_ACROSS
    keep = size > 0.0
    length = cell * size[keep] / top
    d_r, d_z = found.v_r[keep] / size[keep], found.v_z[keep] / size[keep]
    r, z = found.r_nm[keep], found.z_nm[keep]
    tail = np.stack([r - 0.5 * length * d_r, z - 0.5 * length * d_z], axis=1)
    tip = np.stack([r + 0.5 * length * d_r, z + 0.5 * length * d_z], axis=1)
    heads = _heads(tip, np.stack([d_r, d_z], axis=1), ARROW_HEAD * length)
    ends = np.stack([tail, tip, tip, heads[0], tip, heads[1]], axis=1).reshape(-1, 2)
    return np.ascontiguousarray(ends, dtype=np.float32)


# -- the branches' forms ---------------------------------------------------------------------


def _definition_form(
    context: Context, project: Project, results: ResultsFile, key: str
) -> list[FormSection]:
    held = results.definitions.own.get(key)
    if held is None:
        raise InvalidValueError(f"The results hold no definition {key}.")
    written = held.expression if held.expression is not None else f"{held.value:g}"
    return [
        FormSection(
            fields=[
                _shown("name", "Name", key, "A definition keeps the name it was added with."),
                FormField(
                    id="expression",
                    label="Value or expression",
                    kind="text",
                    value=written,
                    help="A number, or an expression of the fields and the other definitions.",
                ),
                FormField(id="unit", label="Unit", kind="text", value=held.unit),
            ]
        )
    ]


def _marks_form(
    context: Context, project: Project, results: ResultsFile, key: str
) -> list[FormSection]:
    kind, _, ident = key.partition("/")
    if kind == "probe":
        probe = next((each for each in results.probes if each.id == ident), None)
        if probe is None:
            raise InvalidValueError(f"The results hold no probe {ident}.")
        return [
            FormSection(
                fields=[
                    FormField(id="label", label="Label", kind="text", value=probe.label or ""),
                    FormField(id="r_nm", label="r", kind="number", value=probe.r_nm, unit="nm"),
                    FormField(id="z_nm", label="z", kind="number", value=probe.z_nm, unit="nm"),
                ]
            )
        ]
    cut = next((each for each in results.cuts if each.id == ident), None)
    if kind != "cut" or cut is None:
        raise InvalidValueError(f"The results hold no mark {key}.")
    label = FormField(id="label", label="Label", kind="text", value=cut.label or "")
    if cut.ends_nm is not None:
        ends = [
            FormField(
                id=field,
                label=f"{('First', 'Second')[end]} end, {'rz'[axis]}",
                kind="number",
                value=cut.ends_nm[end][axis],
                unit="nm",
            )
            for field, (end, axis) in END_FIELDS.items()
        ]
        held = "A cut between two points keeps its kind. Add a cut on a map for one along r or z."
        return [
            FormSection(
                fields=[label, _shown("axis", "Line", "Two points", held), *ends],
                notes=[
                    _info(
                        "ends",
                        ["On a map, drag either end of the last cut between two points."],
                    )
                ],
            )
        ]
    return [
        FormSection(
            fields=[
                label,
                FormField(
                    id="axis",
                    label="Line",
                    kind="choice",
                    value=cut.axis,
                    choices=[
                        Choice(value="r", label="Along z, at a fixed r"),
                        Choice(value="z", label="Along r, at a fixed z"),
                        Choice(value="points", label="Between two points"),
                    ],
                ),
                FormField(id="at_nm", label="Position", kind="number", value=cut.at_nm, unit="nm"),
            ]
        )
    ]


def _quantities_form(
    context: Context, project: Project, results: ResultsFile, key: str
) -> list[FormSection]:
    recorded: list[str] = []
    try:
        runs = project.results.runs_of(SHOWN)
    except NanopnpError:
        runs = ()
    record = held_record(runs[0]) if runs else None
    if record is not None:
        recorded = list(record.quantities)
    return [
        FormSection(
            title=recorded_name(key),
            tables=[_checks("quantities", "Quantities shown", recorded, results.quantities)],
        )
    ]
