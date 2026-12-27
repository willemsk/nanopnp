"""Study's Python side: the reads that build its tools' forms and views, and its writes."""

from __future__ import annotations

import math
import tempfile
import threading
from collections.abc import Hashable, Iterator, Mapping, Sequence
from contextlib import ExitStack, contextmanager
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal, cast

from pydantic import BaseModel, ConfigDict, ValidationError

from nanopnp.api.results import RunData
from nanopnp.core.errors import InvalidValueError, NanopnpError, UnknownNameError
from nanopnp.core.errors import listed as listed_words
from nanopnp.core.paths import without_root
from nanopnp.core.plugins import WORKBENCH_PLUGINS
from nanopnp.core.quantities import unit_of
from nanopnp.gui.convergence import ConvergenceModel
from nanopnp.gui.web.blocked import SETUP_TOOL, Blocked, blocked_by, study_blocked
from nanopnp.gui.web.builds import REFUSED
from nanopnp.gui.web.fields import FIELDS, keeps_unit, label_of, output_label, plain, uncited
from nanopnp.gui.web.manifests import GROUP_TITLES, difference_rows, manifest_rows
from nanopnp.gui.web.map import (
    CHARGE_MAP,
    EDITORS,
    STAGES,
    MapBefore,
    MapCell,
    MapColumn,
    MapStage,
    MapTool,
    ProjectMap,
)
from nanopnp.gui.web.numbers import typeset
from nanopnp.gui.web.physics import corrections_listed, field_tex
from nanopnp.gui.web.plane import ROLE_TITLES
from nanopnp.gui.web.queue import LOCK
from nanopnp.gui.web.runs import (
    RUNG_COLUMNS,
    SCHEDULERS,
    Scheduler,
    cluster_script,
    convergence_chart,
    queue_points,
    queue_run,
    queue_sweep,
    rung_rows,
    sweep_file,
    write_script,
    write_sweep,
)
from nanopnp.gui.web.screens import SUITES
from nanopnp.gui.web.study import (
    AXIS_FORMS,
    KIND_TITLES,
    METHODS,
    MODEL_PATHS,
    STAGE_WORDS,
    STEPS,
    SWEEP_MODES,
    AxisRow,
    LinkedCsv,
    Listed,
    ListedSweep,
    Planned,
    StudyModel,
    SweepMode,
    SweepRows,
    axes,
    axis_names,
    axis_paths,
    axis_symbol,
    case_rows,
    check_points,
    check_range,
    check_unlinked,
    declared_unit,
    default_of,
    first_tool,
    forget,
    in_mode,
    is_number,
    listed,
    listed_runs,
    listed_sweeps,
    look_again,
    model_outside,
    models,
    offered,
    own_path,
    pair_charge_map,
    pair_question,
    parsed,
    path_symbol,
    physics_rows,
    planned,
    planned_so_far,
    point_rows,
    point_states,
    preflight,
    range_of,
    reached,
    read_sweep,
    recipe_of,
    record_of,
    record_quantities,
    replayed,
    scalar_quantities,
    scaled,
    sets,
    study_entries,
    sweep_estimate,
    sweep_rows,
    text_at,
    text_of,
    unit_at,
    value_at_box,
    value_mark,
    written_axes,
    written_values,
)
from nanopnp.gui.web.tree import named_models, project_tree
from nanopnp.gui.workbench import scenes
from nanopnp.gui.workbench.forms import (
    NUMBER,
    Action,
    Choice,
    FormField,
    FormNote,
    FormSection,
    FormTable,
    ServedForm,
    TableRow,
    ToolEntry,
    ToolState,
)
from nanopnp.gui.workbench.held import forget_folder, rekey
from nanopnp.gui.workbench.interface import Look, Upload
from nanopnp.gui.workbench.outdated import STALE_TOPIC, STALE_WORD, stale_words
from nanopnp.gui.workbench.suites.served import (
    ITEM_TOPICS,
    NO_LIMIT,
    every_state,
    file_changed,
    number_typed,
    project_of,
    range_text,
    refused,
    to_blocked,
    to_box,
    to_expose,
    to_field,
    to_run,
    to_study,
    to_tool,
    with_unit,
)
from nanopnp.io.case import CaseValidationError, asked
from nanopnp.io.case_paths import UnknownCasePathError, case_fields, field_at, value_at
from nanopnp.io.manifest import DEVIATIONS_GROUP
from nanopnp.io.models import MODEL_KINDS
from nanopnp.io.project import INPUTS_FOLDER, SWEEPS_FOLDER, project_lock
from nanopnp.io.variables import known_unit, unit_symbol
from nanopnp.physics.registry import case_model, role_conditions
from nanopnp.physics.terms import CONDITIONS
from nanopnp.pipeline.checks import options_at
from nanopnp.sweep.collect import DATASET_FILENAME
from nanopnp.sweep.document import Axis
from nanopnp.sweep.estimate import words as estimate_words
from nanopnp.sweep.generate import points_from_csv

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.project import Preflight, Project, StudyValue
    from nanopnp.api.project.runs import Staleness
    from nanopnp.core.plugins import Handler
    from nanopnp.gui.web.map import States
    from nanopnp.gui.web.queue import Entry
    from nanopnp.gui.web.screens import Tool
    from nanopnp.gui.web.tree import StudyRow, TreeView
    from nanopnp.gui.workbench.interface import Context
    from nanopnp.gui.workbench.opened import Opened
    from nanopnp.io.models import ModelKind
    from nanopnp.sweep.estimate import Estimate

__all__ = [
    "NAME",
    "POLL_S",
    "RUN_TOPIC",
    "SCENE_TOPICS",
    "TOPIC",
    "MapScene",
    "StudySide",
    "run_state",
    "study_label",
]

NAME = "study"
"""The plugin Study's front end reads and writes through."""

TOPIC = ITEM_TOPICS["study"]
"""The topic a write of a study's file names; Study's forms and views read again on it."""

PLAN_TOPIC = "study:plan"
"""The topic of a sweep whose plan or forecast came to be known, which *Points* and Sweep hear."""

RUN_TOPIC = "study:run"
"""The topic of a followed run that moved: its state, its bands or its Newton steps."""

SCENE_TOPICS = (*ITEM_TOPICS.values(), "frame:queue", "frame:store")
"""The topics on which Study's forms and views read again: a write of one of its models and a store
cleaned, too."""

RESULTS_TOPIC = "analysis:results"
"""The topic the server's follower names where another process wrote a run (Analysis's own)."""

LIST_TOPICS = (*SCENE_TOPICS, STALE_TOPIC, RESULTS_TOPIC)
"""The topics on which *Runs* and Study's forms read again: a run that came out of date and one made
outside the workbench too."""

MAP_TOPICS = (
    TOPIC,
    "frame:queue",
    "frame:project",
    "frame:settings",
    "frame:store",
    STALE_TOPIC,
    RESULTS_TOPIC,
)
"""The topics on which the project map reads again: any item written, made, renamed or deleted, the
store cleaned, a run made outside the workbench, and the figures its numbers are written in."""

PICK_TOPICS = (TOPIC, "frame:queue", "frame:settings")
"""The topics on which *Manifest* and *Differences* read again: another run picked, or one ended."""

RUN_TOPICS = (TOPIC, "frame:queue", RUN_TOPIC)
"""The topics on which *Convergence* and *Rungs* read again: a followed run's steps too."""

POLL_S = 0.5
"""How often a run of the study that has not ended is looked at, in seconds."""

PACE_MS = 500
"""The least time between two reads of a view of *Runs*, while a run or a sweep moves."""

WHOLE = "whole"
MORE = "more"
MORE_VALUE = "more-value"
NEW_NAME = "variable-name"
NEW_VALUE = "variable-value"
NEW_UNIT = "variable-unit"
MODE = "sweep-mode"
ADD_AXIS = "sweep-add"
AXIS = "axis:"
AXIS_FORM = "axis-form:"
AXIS_ORIGIN = "axis-origin:"
RECIPE_KEYS = {
    "axis-start:": ("start", "Start"),
    "axis-stop:": ("stop", "Stop"),
    "axis-max:": ("max", "Largest"),
    "axis-count:": ("count", "Count"),
    "axis-zero:": ("zero", "With 0"),
}
"""The fields of a recipe, each with its key and its label."""
RANGE_KEYS = {
    "range-scale:": ("scale", "Scale"),
    "range-min:": ("min", "Minimum"),
    "range-max:": ("max", "Maximum"),
}
"""The fields of a sample's range, each with its key and its label."""
UNITED = ("start", "stop", "max", "min")
"""The keys of a recipe and of a range that hold a value of the axis, in its unit."""
SAMPLE_METHOD = "sample-method"
SAMPLE_COUNT = "sample-count"
SAMPLE_SEED = "sample-seed"
POINTS_FILE = "points-file"
POINTS_LINKED = "points-linked"
SCHEDULER = "script-scheduler"
DIFF_WITH = "diff-with"
"""The ids of the fields that hold no case path: the toggle, the adders' boxes and the sweep's."""

CONTINUATION = "numerics.continuation"
OUTPUTS = "outputs"
BEFORE = "Before the run"
"""The title of the summary beside a study's map."""

MINUTE_S = 60
COLUMN_ROWS = 5
"""The most outputs that stand in one column."""

NO_RUN = "No run yet. Run study starts one."
PICK_POINT = "A sweep is picked. Open its row in Runs and pick a point."
NONE_FAILED = "No point failed."
NONE_LEFT = "No point is left to run."
NO_MANIFEST = "The run has written no manifest."
ONE_ALONE = "A number that only one of the two runs records is not compared."
NO_CASE = "The study is blocked"
NO_SWEEP = "No sweep yet. Add an axis."
NO_SECOND = "The study has no second run to compare with."
OTHER_FORM = "The sweep's file writes its axes in another form. Edit them in the file."
MODE_HELP: dict[SweepMode, tuple[str, list[str]]] = {
    "every": (
        "Each combination of the rows' values is a point. The sweep runs the study once a "
        "point, first at each axis's origin.",
        ["sweep", "origin"],
    ),
    "stepped": (
        "Point k takes each row's k-th value. A row of one value keeps it. The sweep runs the "
        "study once a point.",
        ["sweep"],
    ),
    "sampled": (
        "Each point takes a value of each row's range, drawn at random from the seed. The sweep "
        "runs the study once a point, each point of the sample from scratch.",
        ["sweep", "sample"],
    ),
}
"""What each way of combining rows makes and runs, with the glossary's terms it uses."""
AXES_COLUMNS: dict[SweepMode, list[str]] = {
    "every": ["Axis", "Steps"],
    "stepped": ["Axis", "Values"],
    "sampled": ["Axis", "Scale"],
}
SCALES = {"linear": "Linear", "log": "Logarithmic"}
NO_RANGE = "Add an axis first."
UNLOADED = "The sweep's file does not load. Correct it in the file."
LINKED_ROWS = "The points are the linked CSV's. Copy them into the sweep to add an axis."
CHECKING = "The points are being checked. What each builds is not known yet."
FORECASTING = "What each point builds is being worked out."
NOT_CHECKED = "The points are being checked."
"""Why a sweep neither runs nor is scripted until its plan is known."""
TIME_UNKNOWN = "What it builds and how long it takes are not known yet."
WAVE_NOTE = "A point waits for the wave before it, whose solution it starts from."
RUN_COLUMNS = ("Run", "State", "Bias", "Current", "Conductance")
STATE_COLUMN = RUN_COLUMNS.index("State")
QUANTITY_COLUMNS = {"bias_V": 2, "current_A": 3, "conductance_S": 4}
"""The column of *Runs* each recorded quantity stands in."""
DASH = "\N{EM DASH}"
SAID_ALONE = {
    "structure.symmetry.axis": "Symmetry axis",
    "numerics.mesh.maxh_nm": "Global mesh size",
    "numerics.mesh.sizes.protein_nm": "Mesh size at the protein",
    "numerics.mesh.sizes.electrolyte_nm": "Mesh size in the electrolyte",
    "numerics.mesh.sizes.arc_nm": "Mesh size at the outer boundary",
    "numerics.mesh.sizes.axis_in_pore_nm": "Mesh size on the axis in the pore",
    "numerics.mesh.wall_h_nm": "Mesh size at the wall",
    "numerics.mesh.boundary_layer": "Mesh boundary layer",
    "physics.model": "Equations solved",
    "numerics.wall_distance.sources": "Wall distance measured from",
    "numerics.wall_distance.max_distance_nm": "Cap on the wall distance",
}
"""The label of each path whose field's label leans on its form's section, said where it stands
alone: in *More values* and as a row of *Values*."""
RowState = Literal["empty", "building", "built", "stale", "blocked"]
POINT_STATES: dict[str, RowState] = {
    "solved": "built",
    "running": "building",
    "waiting": "building",
    "not run": "empty",
}
"""The state of each word of a sweep's point; any other did not end well and is *blocked*."""

ON_SWEEP = ("cancel-sweep", "retry-failed", "run-rest")
"""The actions of a picked sweep, each written with the sweep's folder after a colon."""

FAILED = frozenset({"failed", "blocked"})
"""The states of a sweep's points that *Retry failed* runs again."""

LEFT = frozenset({"stopped", "not run", "no record"})
"""The states of a sweep's points that *Run the rest* runs."""

Key = tuple[str, str]

PICKED = ("entry:", "record:", "sweep:", "point:")
"""What a key of *Runs* starts with: a run by its entry or its record, a sweep, or a point."""


class MapScene(BaseModel):
    """The project map's scene: its rows, a column a study, the cells, and where to write.

    Parameters
    ----------
    before
        What the run of the one study drawn will do; None on the map of every study.
    unrun
        How many studies *Run all not run* would start.
    unrun_held
        Why it would start none; empty where it would start one.
    next
        The button that makes a study, on the map of a project that holds none.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    stages: list[MapStage]
    columns: list[MapColumn]
    cells: list[MapCell]
    before: MapBefore | None = None
    unrun: int = 0
    unrun_held: str = ""
    topics: list[str]
    context: dict[str, str]
    next: Action | None = None


@dataclass(frozen=True)
class RunsListed:
    """What *Runs* lists of a study: its runs, then its sweeps with their points."""

    runs: list[Listed]
    sweeps: list[ListedSweep]


# What no file holds of one study: what is shown, the run picked and the adders' boxes.
@dataclass
class _Held:
    whole: bool = False
    picked: str | None = None
    boxes: dict[str, str] = field(default_factory=dict)
    more: str | None = None
    mode: SweepMode = "every"
    # Whether a CSV of points chosen next stays linked, or is copied in; None until it is set.
    linked: bool | None = None
    scheduler: Scheduler = "slurm"
    seen: Hashable = None
    # The folder names of the sweeps whose points *Runs* lists.
    opened: set[str] = field(default_factory=set)
    # The key of the run or point the picked one is compared with.
    other: str | None = None


class StudySide:
    """Study's reads and writes, each over the project ``opened`` holds when it is called.

    A read takes the item, ``study/<name>``, or the study's name, and a write the folder of the
    project its page laid out, ``root``: one that names another project acts on nothing. What no
    file holds, the whole case shown, the run picked, the sweeps opened and the adders' typed boxes,
    is held here by project and study: every tab shares it, and a restart forgets it.
    """

    def __init__(self, opened: Opened) -> None:
        self.opened = opened
        self.lock = threading.Lock()
        self.kept: dict[Key, _Held] = {}
        opened.follows(NAME, self._moved)
        opened.forgets(self._forget)

    def _moved(self, root: Path, name: str, new: str | None) -> None:
        with self.lock:
            rekey((self.kept,), root, name, new)

    def _forget(self, root: Path) -> None:
        with self.lock:
            forget_folder((self.kept,), root)

    # -- the study a call names ------------------------------------------------------------

    def model(self, context: Context, item: str) -> StudyModel:
        """Return the study ``item`` names, over the window's queue."""
        project = context.project
        if project is None:
            raise InvalidValueError("No project is open. Open or create one first.")
        name = item.removeprefix(f"{NAME}/")
        if name not in project.items("study"):
            raise UnknownNameError(f"The project has no study {name}.")
        return StudyModel(project, name, self.opened.bench.queue)

    def held(self, model: StudyModel) -> _Held:
        """Return what is held of the study: what is shown, the run picked, the typed boxes."""
        with self.lock:
            return self.kept.setdefault(_key(model), _Held())

    # -- the reads ---------------------------------------------------------------------------

    def tools(self, context: Context) -> object:
        """Return Study's tools in their order, each with its title, case paths and topics."""
        return [
            ToolEntry(
                id=f"{NAME}:{tool.id}",
                title=tool.title,
                paths=[*tool.fields, *tool.parts, *tool.conditional],
                # Sweep's form says how many points run at once, which is a setting.
                topics=[
                    *LIST_TOPICS,
                    *([PLAN_TOPIC, "frame:settings"] if tool.id == "sweep" else []),
                ],
            ).model_dump(mode="json")
            for tool in _suite_tools()
        ]

    def pane(self, context: Context, item: str, tool: str) -> object:
        """Return the form of ``tool`` for the study ``item``."""
        found = _tool(tool)
        model = self.model(context, item)
        with model.keyed_once():
            sections = _Form(self, context, model, found).sections()
        return ServedForm(sections=sections).shown_in(context.look).model_dump(mode="json")

    def states(self, context: Context, item: str = "") -> object:
        """Return each tool's state for ``item``: Runs' the newest run's, the others none.

        A newest run that is out of date names the change that made it so.

        With no item, each study's, by item.
        """
        if not item:
            return every_state(context, NAME, lambda each: self.states(context, each))
        if not item.startswith(f"{NAME}/"):
            return {}
        model = self.model(context, item)
        with model.keyed_once():
            rows = listed_runs(model, self.opened.bench.queue)[:1]
            stale = self.stale(model, rows)
            state, word = run_state(rows[0] if rows else None, stale)
            tip = stale_words(stale[rows[0].key], context.look) if state == "stale" else None
        return {
            f"{NAME}:{tool.id}": (
                ToolState(state=state, word=word, tip=tip)
                if tool.id == "runs"
                else ToolState(state="none", word="")
            ).model_dump(mode="json", exclude_none=True)
            for tool in _suite_tools()
        }

    def case(self, context: Context, study: str, **_view: str) -> object:
        """Return *Case*: each value the study's files set, or every value, and who sets it."""
        model = self.model(context, study)
        whole = self.held(model).whole
        title = "Whole case" if whole else "Case"
        with model.keyed_once():
            found = model.case()
            if found is None:
                return scenes.table(
                    title,
                    ("Value", "Set to", "Set by"),
                    [],
                    notes=[f"{NO_CASE}, so no case is shown."],
                    topics=SCENE_TOPICS,
                    leads_to=to_blocked(model, context.look),
                )
            root = model.project.root
            rows = [
                (path, without_root(_plain_value(context.look, path, value), root), owner)
                for path, value, owner in case_rows(model, found, whole=whole)
            ]
        # Each top-level key heads its rows, as the file's indentation groups them.
        groups = [path.partition(".")[0] if "." in path else None for path, _, _ in rows]
        return scenes.table(
            title,
            ("Value", "Set to", "Set by"),
            rows,
            topics=SCENE_TOPICS,
            filter=True,
            groups=groups,
        )

    def map(self, context: Context, study: str = "", **_view: str) -> object:
        """Return the project map: a column a study and a row a stage; with ``study``, its alone."""
        project = context.project
        if project is None:
            raise InvalidValueError("No project is open. Open or create one first.")
        only = self.model(context, study).name if study else ""
        tree = project_tree(project, frozenset())
        shown = [each for each in tree.studies if only in ("", each.name)]
        read = {each.name: self.model(context, each.name) for each in shown}
        with ExitStack() as once:
            # Each study's case is formed once for all that the map says of it.
            for model in read.values():
                once.enter_context(model.keyed_once())
            return self._drawn_map(context, project, tree, shown, read, only)

    def _drawn_map(
        self,
        context: Context,
        project: Project,
        tree: TreeView,
        shown: Sequence[StudyRow],
        read: Mapping[str, StudyModel],
        only: str,
    ) -> object:
        own = {each.name: project.runs.of(each.name, read=record_of) for each in shown}
        unrun = self._unrun(context, [read[name] for name, runs in own.items() if not runs])
        starts = self._starts(unrun)
        answers = self.opened.outdated.of(project, [run for runs in own.values() for run in runs])
        stale = {
            name: sum(run in answers and answers[run].stale for run in runs)
            for name, runs in own.items()
        }
        drawn = ProjectMap(
            project=project,
            tree=tree,
            states=self._tool_states(context, shown),
            questions={name: pair_question(model) for name, model in read.items()},
            held={
                name: f"{NO_CASE}. {blocked.reason}"
                for name, blocked in ((model.name, why) for model, why in unrun)
                if blocked is not None
            },
            stale=stale,
            look=context.look,
            study=only,
        )
        return MapScene(
            stages=[MapStage(id=stage, title=title) for stage, title in STAGES.items()],
            columns=list(drawn.columns()),
            cells=list(drawn.cells()),
            before=self._before(context, read[only]) if only else None,
            unrun=len(starts),
            unrun_held="" if starts else _none_unrun(len(shown), len(unrun)),
            topics=list(MAP_TOPICS),
            context={"root": str(project.root), "study": only},
            next=None if shown else to_study(project),
        ).model_dump(mode="json")

    def _unrun(
        self, context: Context, models: Sequence[StudyModel]
    ) -> list[tuple[StudyModel, Blocked | None]]:
        """Return each study of ``models``, which hold no run, and why it cannot run, if so."""
        return [(model, study_blocked(model, context.look)) for model in models]

    def _starts(self, unrun: Sequence[tuple[StudyModel, Blocked | None]]) -> list[StudyModel]:
        """Return the studies of ``unrun`` *Run all not run* starts.

        It starts none that waits or runs, nor one that a check of its case or a stage refuses.
        """
        entries = self.opened.bench.queue.entries
        started = {entry.study for entry in entries if entry.counted and not entry.ended}
        free = [model for model, why in unrun if why is None and model.name not in started]
        return [model for model in free if not isinstance(self._preflight(model), str)]

    def _preflight(self, model: StudyModel) -> Preflight | str:
        return preflight(model, _ended(self.opened), self.opened.cleaned)

    def _before(self, context: Context, model: StudyModel) -> MapBefore:
        """Return what the study's run will do: its verdict, its stages, its values, its physics."""
        blocked = study_blocked(model, context.look)
        if blocked is not None:
            link = None
            if blocked.path is not None and blocked.item:
                link = MapTool(
                    title=f"Go to {label_of(blocked.path)}",
                    item=blocked.item,
                    tool=blocked.tool or "",
                    field=blocked.path,
                )
            return MapBefore(title=BEFORE, verdict=blocked.reason, tone="error", link=link)
        found = self._preflight(model)
        if isinstance(found, str):
            return MapBefore(title=BEFORE, verdict=plain(found, context.look), tone="error")
        values = {value.path: value.study for value in listed(model)}
        return MapBefore(
            title=BEFORE,
            verdict="Ready to run",
            tone="ok",
            lines=(
                ("Builds", _stage_words(found.builds, "nothing, as the store holds each stage")),
                ("Reuses", _stage_words(found.reuses, "nothing")),
                *_time_line(context.look, found),
                ("Outputs", listed_words(output_label(each) for each in found.outputs)),
                ("Threads", str(self._threads())),
            ),
            own=tuple(
                MapTool(
                    title=f"{study_label(path)}: {_own_words(context.look, path, values[path])}",
                    item=f"{NAME}/{model.name}",
                    tool=SETUP_TOOL,
                    field=path,
                )
                for path in found.own
            ),
            physics=tuple(_physics_lines(context.look, model)),
        )

    def _tool_states(self, context: Context, shown: Sequence[StudyRow]) -> States:
        """Return each tool's state of each study and of its models, by each suite's ``states``.

        They are the reads the suites serve, which hold what the tab shows; an item whose states
        are refused has none.
        """
        found: dict[str, dict[str, Any]] = {}
        for row in shown:
            items = {f"{NAME}/{row.name}": (NAME,)} | {
                model.item: EDITORS[cast("ModelKind", kind)]
                for kind, model in row.models.items()
                if model.item is not None
            }
            for item, suites in items.items():
                if item in found:
                    continue
                found[item] = {}
                for suite in suites:
                    served = WORKBENCH_PLUGINS.find(suite)
                    states = None if served is None else served.reads.get("states")
                    try:
                        read = {} if states is None else states(context, item=item)
                    except REFUSED:
                        continue
                    found[item] |= cast("dict[str, Any]", read)
        return found

    def points(self, context: Context, study: str, **_view: str) -> object:
        """Return *Points*: a row a point of the sweep's plan, its values, wave and state.

        The rows come first: what each point builds is said once it is known, on ``PLAN_TOPIC``.
        """
        model = self.model(context, study)
        queue = self.opened.bench.queue
        topics = (*SCENE_TOPICS, PLAN_TOPIC)
        with model.keyed_once():
            found = self.planned(model)
            if not found.points:
                return scenes.table(
                    "Points",
                    ("Point",),
                    [],
                    notes=[found.refusal or NO_SWEEP],
                    topics=topics,
                    leads_to=self._to_points(model, found),
                )
            states = point_states(model, queue, len(found.points))
            head, rows = point_rows(model, found, states, axis_paths(model), context.look)
        notes = [CHECKING] if found.checking else [FORECASTING] if found.forecasting else []
        if any(point.wave for point in found.points):
            notes.append(WAVE_NOTE)
        plan = found.plan
        if plan is not None and plan.rectification:
            notes.append(f"Rectification pairs {len(plan.pairs)} points by their resolved bias.")
        return scenes.table("Points", head, rows, notes=notes, topics=topics)

    # The button of a sweep with no point: to the axis it lacks, else to the form that says why
    # it is refused, where no axis can be added.
    def _to_points(self, model: StudyModel, found: Planned) -> Action:
        rows = self._rows(model)
        if found.refusal is None and rows is not None and rows.linked is None:
            return _to_axis(model.name)
        return to_tool(f"{NAME}/{model.name}", f"{NAME}:sweep")

    def runs(self, context: Context, study: str, **_view: str) -> object:
        """Return *Runs*: each run of the study once, the newest first, the picked one marked.

        A row per sweep follows, its state the count of its points by state, and under it, where it
        is open, a row per point. A run that is out of date says so, and its tooltip why.
        """
        model = self.model(context, study)
        look = context.look
        opened = self.held(model).opened
        with model.keyed_once():
            found = self.rows(model)
            picked = self.picked(model, found)
            points = [p for sweep in found.sweeps if sweep.folder in opened for p in sweep.points]
            stale = self.stale(model, [*found.runs, *points])
            labels = axis_paths(model) if found.sweeps else {}
            rows = [_run_row(look, run, stale) for run in found.runs]
            for sweep in found.sweeps:
                shown = sweep.folder in opened
                rows.append(_sweep_row(sweep, labels, shown=shown))
                if shown:
                    total = len(sweep.points)
                    rows += [
                        _run_row(look, point, stale, name=f"Point {point.index + 1} of {total}")
                        for point in sweep.points
                    ]
        mark = None if picked is None else picked.key
        if isinstance(picked, Listed) and picked.point and picked.sweep not in opened:
            mark = f"sweep:{picked.sweep}"
        return scenes.table(
            "Runs",
            RUN_COLUMNS,
            [row.cells for row in rows],
            values=[row.values for row in rows],
            notes=[] if rows else [NO_RUN],
            topics=LIST_TOPICS,
            keys=[row.key for row in rows],
            tips=[row.tip for row in rows],
            outdated=[STATE_COLUMN if row.key in stale else None for row in rows],
            picked=[] if mark is None else [mark],
            filter=True,
            pick=f"{NAME}/pick",
            context={"root": str(model.project.root), "study": model.name},
            levels=[row.level for row in rows],
            opens=[row.open for row in rows],
            fold=f"{NAME}/fold",
            pace_ms=PACE_MS,
            leads_to=to_run(model.project, study),
        )

    def convergence(self, context: Context, study: str, **_view: str) -> object:
        """Return *Convergence*: the picked run's plot, which follows each Newton step."""
        model = self.model(context, study)
        with model.keyed_once():
            run = self.picked(model)
            found, said = _convergence(model, run)
        chart = convergence_chart(found if found is not None else ConvergenceModel())
        if found is None:
            chart = replace(chart, notes=(said,))
        return scenes.plot(
            chart,
            look=context.look,
            topics=RUN_TOPICS,
            pace_ms=PACE_MS,
            leads_to=to_run(model.project, study),
        )

    def rungs(self, context: Context, study: str, **_view: str) -> object:
        """Return *Rungs*: a row a rung of the picked run, its steps, its test and its damping.

        A rung's note is said under the table, once for the rungs that share it.
        """
        model = self.model(context, study)
        with model.keyed_once():
            found, said = _convergence(model, self.picked(model))
        rows = [] if found is None else rung_rows(found)
        shown = [column for column in RUNG_COLUMNS if column["field"] != "note"]
        noted: dict[str, list[str]] = {}
        for row in rows:
            if row["note"]:
                noted.setdefault(row["note"], []).append(row["number"])
        notes = [
            f"Rung{'' if len(numbers) == 1 else 's'} {listed_words(numbers)}: {note.rstrip('.')}."
            for note, numbers in noted.items()
        ]
        return scenes.table(
            "Rungs",
            tuple(column["label"] for column in shown),
            [[row[column["field"]] for column in shown] for row in rows],
            notes=notes if rows else [said if found is None else "The run reported no rung yet."],
            topics=RUN_TOPICS,
            pace_ms=PACE_MS,
            leads_to=to_run(model.project, study),
        )

    def manifest(self, context: Context, study: str, **_view: str) -> object:
        """Return *Manifest*: a row per value of the picked run's manifest, under its group.

        The switches away from the validated default come first.
        """
        model = self.model(context, study)
        root = model.project.root
        rows: list[tuple[str, str, str]] = []
        said = ""
        with model.keyed_once():
            run = self.picked(model)
        if run is None:
            said = NO_RUN
        elif isinstance(run, ListedSweep):
            said = PICK_POINT
        elif run.record is None:
            said = NO_MANIFEST
        else:
            try:
                rows = manifest_rows(run.record, root)
            except (NanopnpError, OSError, ValueError):
                said = "The run's manifest does not read."
        notes = [said] if said else []
        if rows and rows[0][0] != GROUP_TITLES[DEVIATIONS_GROUP]:
            notes.append("No switch is set away from the validated default.")
        return scenes.table(
            "Manifest",
            ("Entry", "Value"),
            [(path, value) for _, path, value in rows],
            groups=[title for title, _, _ in rows],
            notes=notes,
            topics=PICK_TOPICS,
            filter=True,
            pace_ms=PACE_MS,
            leads_to=to_run(model.project, study),
        )

    def differences(self, context: Context, study: str, **_view: str) -> object:
        """Return *Differences*: each value in which the picked run and *Diff with*'s differ."""
        model = self.model(context, study)
        root = model.project.root
        heads = ("One run", "The other")
        with model.keyed_once():
            found = self.rows(model)
            first = self.picked(model, found)
            names = self.comparable(model, found)
        second = self.other(model, names)
        rows: list[tuple[str, str, str, str]] = []
        notes: list[str] = []
        waits = None
        if not isinstance(first, Listed) or first.key not in names:
            notes.append("Pick a run that has a record in Runs.")
            waits = to_run(model.project, study)
        elif len(names) == 1:
            notes.append(NO_SECOND)
            waits = to_run(model.project, study)
        elif second is None:
            notes.append("Choose a second run under Diff with.")
            waits = to_box(f"{NAME}/{study}", DIFF_WITH, f"{NAME}:runs", "Choose a second run")
        else:
            heads = _heads(names[first.key][0], names[second][0])
            try:
                pair = [RunData.open(names[key][1]) for key in (first.key, second)]
                rows, alone = difference_rows(context.look, pair[0], pair[1], root)
            except (NanopnpError, OSError, ValueError) as error:
                notes.append(f"The two runs cannot be compared: {plain(str(error), context.look)}")
            else:
                notes += [] if rows else ["Nothing differs between the two runs."]
                notes += [ONE_ALONE] if alone else []
        return scenes.table(
            "Differences",
            ("Value", *heads),
            [cells for _, *cells in rows],
            groups=[title for title, *_ in rows],
            notes=[without_root(each, root) for each in notes],
            topics=PICK_TOPICS,
            filter=True,
            pace_ms=PACE_MS,
            fit=True,
            leads_to=waits,
        )

    def comparable(self, model: StudyModel, rows: RunsListed) -> dict[str, tuple[str, Path]]:
        """Return each run and point that holds a record, by its key: its name and its folder."""
        found = {run.key: (run.name, run.record) for run in rows.runs if run.record is not None}
        labels = axis_paths(model) if rows.sweeps else {}
        for sweep in rows.sweeps:
            total = len(sweep.points)
            for point in sweep.points:
                if point.record is not None:
                    # Two sweeps of a study label their points alike.
                    name = f"{sweep.named(labels)}, point {point.index + 1} of {total}"
                    found[point.key] = (name, point.record)
        return found

    def other(self, model: StudyModel, names: Mapping[str, object]) -> str | None:
        """Return the key of the run the picked one is compared with, where it is still listed."""
        key = self.held(model).other
        picked = self.picked(model)
        return key if key in names and (picked is None or picked.key != key) else None

    # -- the writes --------------------------------------------------------------------------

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
        """Set ``field``, reset it, or run ``action``, in ``tool``'s form of ``item``.

        ``file`` is the :class:`~nanopnp.gui.workbench.interface.Upload` a multipart write hands
        over, a CSV of points.
        """
        project = project_of(context, root)
        found = _tool(tool)
        model = self.model(context, item)
        with refused(project, context.look, field):
            if action is not None:
                return self._act(context, model, found, action)
            if field is None:
                raise InvalidValueError("A write of a form names a field or an action.")
            if file is not None:
                self._take(context, model, field, file)
            else:
                self._write(context, model, found, field, None if reset else value)
        return True

    def shown(
        self, context: Context, root: str, item: str, tool: str, entry: int | None = None
    ) -> object:
        """Take a tool shown: its sweep planned again, ``entry``'s run picked, the runs followed."""
        project_of(context, root)
        _tool(tool)
        model = self.model(context, item)
        look_again(model)
        if entry is not None:
            if not isinstance(entry, int) or isinstance(entry, bool):
                raise InvalidValueError(f"A queue's entry is a number, not {text_of(entry)}.")
            held = self.held(model)
            held.picked = f"entry:{entry}"
            held.opened |= {
                each.sweep
                for each in self.opened.bench.queue.entries
                if each.number == entry and each.sweep
            }
            context.changed(TOPIC)
        self.follow(model)
        return True

    def pick(self, context: Context, root: str, study: str, key: str | None = None) -> object:
        """Pick a row of *Runs* by its ``key``; None picks the newest run."""
        project_of(context, root)
        model = self.model(context, study)
        if key is not None and not key.startswith(PICKED):
            raise InvalidValueError(f"Runs has no row {text_of(key)}.")
        self.held(model).picked = key
        context.changed(TOPIC)
        self.follow(model)
        return key

    def fold(self, context: Context, root: str, study: str, key: str, open: bool) -> object:
        """Show the points of the sweep ``key`` under its row in *Runs*, or with ``open`` false not.

        A point picked stays picked while its sweep is shut.
        """
        project_of(context, root)
        model = self.model(context, study)
        kind, _, folder = str(key).partition(":")
        if kind != "sweep" or not folder:
            raise InvalidValueError(f"Runs has no sweep {text_of(key)}.")
        held = self.held(model)
        if open:
            held.opened.add(folder)
        else:
            held.opened.discard(folder)
        context.changed(TOPIC)
        return open

    def run_unrun(self, context: Context, root: str) -> object:
        """Queue a run of each study with no run yet that no check refuses; return how many."""
        project = project_of(context, root)
        # Held from the count to the queue, so that two presses queue a study once.
        with LOCK:
            names = project.items("study")
            models = [self.model(context, name) for name in names]
            unrun = self._unrun(
                context, [m for m in models if not project.runs.of(m.name, read=record_of)]
            )
            starts = self._starts(unrun)
            if not starts:
                raise InvalidValueError(_none_unrun(len(names), len(unrun)))
            for model in starts:
                self._start(model)
        for model in starts:
            self._queued(context, model)
        return len(starts)

    def open(self, context: Context, root: str, study: str, pair: bool = False) -> object:
        """Answer the item and tool of a study's charge map, which stands over its two models.

        With ``pair``, its continuum model is paired with its molecular model first, as the
        map's question asked. A study that names no continuum model of the project shows its
        setup.
        """
        project = project_of(context, root)
        model = self.model(context, study)
        with refused(project, context.look):
            continuum = pair_charge_map(model, pair=pair)
        if continuum is None or continuum not in project.items("continuum"):
            return {"select": f"{NAME}/{model.name}", "tool": f"{NAME}:setup"}
        if pair:
            file_changed(context, TOPIC)
            context.changed("continuum:model")
        return {"select": f"continuum/{continuum}", "tool": CHARGE_MAP}

    def reads(self) -> dict[str, Handler]:
        """Return the reads by the names the page calls them by."""
        return {
            "tools": self.tools,
            "pane": self.pane,
            "states": self.states,
            "case": self.case,
            "map": self.map,
            "points": self.points,
            "runs": self.runs,
            "convergence": self.convergence,
            "rungs": self.rungs,
            "manifest": self.manifest,
            "differences": self.differences,
        }

    def writes(self) -> dict[str, Handler]:
        """Return the writes by the names the page calls them by."""
        return {
            "set": self.set,
            "shown": self.shown,
            "pick": self.pick,
            "fold": self.fold,
            "open": self.open,
            "run-unrun": self.run_unrun,
        }

    # -- the run followed ----------------------------------------------------------------------

    def stale(self, model: StudyModel, rows: Sequence[Listed]) -> dict[str, Staleness]:
        """Return what makes each solved run of ``rows`` out of date, by its key, where one is."""
        # Two sweeps that share a point share its run.
        solved: dict[Path, list[str]] = {}
        for row in rows:
            if row.record is not None and run_state(row)[0] == "built":
                solved.setdefault(row.record, []).append(row.key)
        found = self.opened.outdated.of(model.project, tuple(solved))
        return {key: answer for run, answer in found.items() if answer.stale for key in solved[run]}

    def rows(self, model: StudyModel) -> RunsListed:
        """Return what *Runs* lists: the study's runs, then its sweeps, each the newest first."""
        queue = self.opened.bench.queue
        return RunsListed(listed_runs(model, queue), listed_sweeps(model, queue))

    def picked(
        self, model: StudyModel, rows: RunsListed | None = None
    ) -> Listed | ListedSweep | None:
        """Return the row picked, a point's too, else the newest run, else the newest sweep.

        An entry picked stays picked while the queue holds it: a run as its record once it wrote
        one, else as the entry, ended or not; a sweep's point as that point. A point stays picked
        while its sweep is shut.
        """
        rows = self.rows(model) if rows is None else rows
        points = [point for sweep in rows.sweeps for point in sweep.points]
        key = self.held(model).picked
        if key is not None and key.startswith("entry:"):
            number = key.removeprefix("entry:")
            held = (row for row in (*rows.runs, *points) if number in row.numbers)
            key = next((row.key for row in held), None)
        listed: list[Listed | ListedSweep] = [*rows.runs, *rows.sweeps]
        found = next((row for row in (*listed, *points) if row.key == key), None)
        return found or next(iter(listed), None)

    def follow(self, model: StudyModel) -> None:
        """Look at the study's run every :data:`POLL_S` while one of its entries has not ended.

        The look names :data:`RUN_TOPIC` where the run followed moved: its state, its bands or
        its Newton steps.
        """
        queue = self.opened.bench.queue
        if all(entry.ended for entry in study_entries(model, queue, every=True)):
            return
        self.held(model).seen = self._signature(model)
        root, name = _key(model)
        self.opened.later((NAME, root, name), POLL_S, lambda: self._follow(root, name))

    def _signature(self, model: StudyModel) -> Hashable:
        entries = study_entries(model, self.opened.bench.queue, every=True)
        picked = self.picked(model)
        waiting = [entry for entry in reversed(entries) if not entry.ended]
        followed = picked.entry if isinstance(picked, Listed) else None
        followed = followed or (waiting[0] if waiting else None)
        if followed is None:
            return None
        run = followed.run
        if run is None:
            return followed.number, followed.status
        bands = run.convergence.bands
        steps = sum(len(band.steps) for band in bands)
        return followed.number, followed.status, run.convergence.state, len(bands), steps

    def _follow(self, root: str, name: str) -> tuple[str, ...]:
        project = self.opened.project
        if project is None or str(project.root) != root or name not in project.items("study"):
            return ()
        model = StudyModel(project, name, self.opened.bench.queue)
        held = self.held(model)
        # Before the signature: a run that ends in between is looked at once more, which says so.
        entries = study_entries(model, self.opened.bench.queue, every=True)
        seen = self._signature(model)
        moved = seen != held.seen
        held.seen = seen
        if not all(entry.ended for entry in entries):
            self.opened.later((NAME, root, name), POLL_S, lambda: self._follow(root, name))
        return (RUN_TOPIC,) if moved else ()

    # -- what the writes do ------------------------------------------------------------------

    def _act(self, context: Context, model: StudyModel, tool: Tool, action: str) -> object:
        verb, _, what = action.partition(":")
        project = model.project
        queue = self.opened.bench.queue
        if verb == "run":
            self._run_study(context, model)
        elif verb == "sweep":
            # The whole check, waited for: no sweep is queued while its points are being checked.
            reason = self._sweep_held(model, self.planned(model, whole=True), context.look)
            if reason is not None:
                raise InvalidValueError(reason)
            try:
                queue_sweep(queue, project, model.name, threads=self._threads())
            except (*REFUSED, TypeError) as error:
                raise InvalidValueError(without_root(str(error), project.root)) from None
            self._queued(context, model)
        elif verb == "cancel":
            picked = self.picked(model)
            if not isinstance(picked, Listed) or picked.entry is None or picked.entry.ended:
                raise InvalidValueError("The run picked has ended. Pick a run that runs.")
            # The queue's own entry: the row holds a copy.
            queue.drop(next(each for each in queue.entries if each.number == picked.entry.number))
            context.changed(TOPIC)
            context.changed("frame:queue")
        elif verb in ON_SWEEP:
            self._act_on_sweep(context, model, verb, what)
        elif verb == "open" and what in MODEL_KINDS:
            named = models(model).get(what)
            if named is None:
                raise InvalidValueError(f"The study names no {what} model.")
            return {"select": f"{what}/{named}", "tool": first_tool(what)}
        elif verb == "ladder-on":
            project.studies.set_value(model.name, CONTINUATION, None)
            self._written(context, model)
        elif verb == "remove-variable" and what:
            project.studies.set_variable(model.name, what)
            self._written(context, model)
        elif verb == "add-variable":
            self._add_variable(context, model)
        elif not self._act_on_rows(context, model, verb, what):
            raise InvalidValueError(f"Study's forms have no action {text_of(action)}.")
        return True

    # Run an action on the rows of Sweep's form; return whether ``verb`` is one.
    def _act_on_rows(self, context: Context, model: StudyModel, verb: str, what: str) -> bool:
        if verb == "remove-axis" and what.isdigit():
            self._remove_axis(context, model, int(what))
        elif verb == "new-seed":
            found = self._formed(model, "sampled")
            self._sample(context, model, SAMPLE_SEED, found.sample.seed + 1)
        elif verb == "copy-points":
            self._copy_points(context, model)
        elif verb == "write-script":
            self._write_script(context, model)
        else:
            return False
        return True

    def _run_study(self, context: Context, model: StudyModel) -> None:
        blocked = study_blocked(model, context.look)
        if blocked is not None:
            raise InvalidValueError(f"{NO_CASE}. {blocked.reason}")
        self._start(model)
        self._queued(context, model)

    def _start(self, model: StudyModel) -> None:
        queue, threads = self.opened.bench.queue, self._threads()
        entry = queue_run(queue, model.project, model.name, threads=threads)
        self.held(model).picked = f"entry:{entry.number}"

    def _threads(self) -> int:
        return int(str(self.opened.settings.value("threads_per_solve")))

    def _act_on_sweep(self, context: Context, model: StudyModel, verb: str, sweep: str) -> None:
        if verb == "cancel-sweep":
            self._cancel_sweep(context, model, sweep)
        else:
            self._queue_points(context, model, sweep, FAILED if verb == "retry-failed" else LEFT)

    def _cancel_sweep(self, context: Context, model: StudyModel, sweep: str) -> None:
        queue = self.opened.bench.queue
        with LOCK:
            mine = [
                entry
                for entry in queue.entries
                if entry.sweep == sweep and entry.study == model.name and not entry.ended
            ]
            if not mine:
                raise InvalidValueError("The sweep has no point left to stop.")
            for entry in mine:
                queue.drop(entry)
        context.changed(TOPIC)
        context.changed("frame:queue")
        context.changed("frame:log")

    def _queue_points(
        self, context: Context, model: StudyModel, folder: str, words: frozenset[str]
    ) -> None:
        project, queue = model.project, self.opened.bench.queue
        threads = self._threads()
        # Held from the count to the queue, so that two presses queue a point once.
        with LOCK:
            sweep = next((s for s in listed_sweeps(model, queue) if s.folder == folder), None)
            if sweep is None:
                raise InvalidValueError("The sweep is no longer in the project.")
            indices = [point.index for point in sweep.points if point.word in words]
            if not indices:
                raise InvalidValueError(NONE_FAILED if words == FAILED else NONE_LEFT)
            try:
                queue_points(queue, project, model.name, folder, indices, threads=threads)
            except (*REFUSED, TypeError) as error:
                raise InvalidValueError(without_root(str(error), project.root)) from None
        self._queued(context, model)

    def _queued(self, context: Context, model: StudyModel) -> None:
        context.changed(TOPIC)
        context.changed("frame:queue")
        context.changed("frame:log")
        self.follow(model)

    def _written(self, context: Context, model: StudyModel) -> None:
        model.dismiss()
        file_changed(context, TOPIC)

    def _outputs(self, context: Context, model: StudyModel, value: object) -> None:
        words = options_at(OUTPUTS) or ()
        if not isinstance(value, list):
            raise InvalidValueError("A study's outputs are a list of outputs.")
        for word in value:
            if word not in words:
                raise InvalidValueError(f"A study has no output {text_of(word)}.")
        if _outputs_of(model) is None:
            raise InvalidValueError(f"{NO_CASE}. Correct it first.")
        model.project.studies.set_value(model.name, OUTPUTS, [w for w in words if w in value])
        self._written(context, model)

    def _add_variable(self, context: Context, model: StudyModel) -> None:
        held = self.held(model)
        name = held.boxes.get(NEW_NAME, "").strip()
        typed = held.boxes.get(NEW_VALUE, "").strip()
        unit = held.boxes.get(NEW_UNIT, "").strip() or "dimensionless"
        if not name or not typed:
            raise InvalidValueError("Type the variable's name and its value first.")
        found = parsed(typed)
        number = found if isinstance(found, int | float) and not isinstance(found, bool) else None
        model.project.studies.set_variable(
            model.name,
            name,
            value=None if number is None else float(number),
            expression=typed if number is None else None,
            unit=unit,
        )
        for box in (NEW_NAME, NEW_VALUE, NEW_UNIT):
            held.boxes.pop(box, None)
        self._written(context, model)

    def _box(self, context: Context, held: _Held, field: str, value: object) -> None:
        text = "" if value is None else str(value).strip()
        if field == NEW_UNIT and text and not known_unit(text):
            raise InvalidValueError(
                f"The units library does not know {text}. Write a unit such as nm, mV "
                "or angstrom, or leave it empty for a number without a unit."
            )
        held.boxes[field] = text
        context.changed(TOPIC)

    def _write(
        self, context: Context, model: StudyModel, tool: Tool, field: str, value: object
    ) -> None:
        held = self.held(model)
        if field == WHOLE:
            held.whole = bool(value)
            context.changed(TOPIC)
        elif field in (NEW_NAME, NEW_VALUE, NEW_UNIT):
            self._box(context, held, field, value)
        elif field == DIFF_WITH:
            if value is not None and value not in self.comparable(model, self.rows(model)):
                raise InvalidValueError(f"Runs holds no record of {text_of(value)}.")
            held.other = None if value is None else str(value)
            context.changed(TOPIC)
        elif field == MORE:
            if value is not None and value not in _more_offered(model, tool):
                raise InvalidValueError(f"A study cannot set {text_of(value)} here.")
            held.more = None if value is None else str(value)
            context.changed(TOPIC)
        elif field == MORE_VALUE:
            if held.more is None:
                raise InvalidValueError("Choose a value to set under More values first.")
            if value is None:
                return
            model.project.studies.set_value(
                model.name, held.more, _typed(held.more, value, context.look)
            )
            held.more = None
            self._written(context, model)
        elif field == OUTPUTS and value is not None:
            self._outputs(context, model, value)
        elif self._write_sweep(context, model, field, value):
            return
        elif "." in field or field == own_path(model, field):
            self._value(context, model, field, value)
        else:
            raise InvalidValueError(f"Study's forms have no field {text_of(field)}.")

    # Write a field of Sweep's form; return whether ``field`` is one.
    def _write_sweep(self, context: Context, model: StudyModel, field: str, value: object) -> bool:
        name, index = _split(field)
        if field == MODE:
            self._mode(context, model, value)
        elif field == ADD_AXIS:
            self._add_axis(context, model, value)
        elif name == AXIS:
            self._axis(context, model, index, value)
        elif name == AXIS_FORM:
            self._axis_form(context, model, index, value)
        elif name == AXIS_ORIGIN:
            self._origin(context, model, index, value)
        elif name in RECIPE_KEYS:
            self._recipe(context, model, name, index, value)
        elif name in RANGE_KEYS:
            self._range(context, model, name, index, value)
        elif field in (SAMPLE_METHOD, SAMPLE_COUNT, SAMPLE_SEED):
            self._sample(context, model, field, value)
        elif field == POINTS_LINKED:
            self.held(model).linked = None if value is None else bool(value)
            context.changed(TOPIC)
        elif field == POINTS_FILE:
            if not isinstance(value, str) or not value:
                raise InvalidValueError("Choose a CSV of points.")
            self._import(context, model, Path(value).expanduser().resolve())
        elif field == SCHEDULER:
            if value not in SCHEDULERS:
                raise InvalidValueError("A cluster script is for Slurm or a shell script.")
            self.held(model).scheduler = value
            context.changed(TOPIC)
        else:
            return False
        return True

    def _value(self, context: Context, model: StudyModel, path: str, value: object) -> None:
        if path.split(".", 1)[0] in ("variables", "schema", "name"):
            raise InvalidValueError(f"{path} is not a value Study's forms set.")
        if value is None:
            if path in MODEL_PATHS or not sets(model.body(), path):
                return
            model.project.studies.set_value(model.name, path, None)
        else:
            model.project.studies.set_value(
                model.name,
                path,
                str(value) if path in MODEL_PATHS else _typed(path, value, context.look),
            )
        self._written(context, model)

    # -- the sweep ---------------------------------------------------------------------------

    def _rows(self, model: StudyModel) -> SweepRows | None:
        read = read_sweep(model)
        if not read.axes and read.refusal is None:
            return SweepRows(self.held(model).mode)
        return sweep_rows(read.axes, read.refusal) if read.axes else None

    # The sweep's rows, where its file writes them in a form the rows hold, and in ``mode``.
    def _formed(self, model: StudyModel, mode: SweepMode | None = None) -> SweepRows:
        found = self._rows(model)
        if found is None:
            read = read_sweep(model)
            raise InvalidValueError(OTHER_FORM if read.axes else str(read.refusal))
        if mode is not None and (found.mode != mode or not found.rows):
            raise InvalidValueError(
                f"The sweep has no row of {SWEEP_MODES[mode]}. Its form has changed since."
            )
        return found

    def _write_rows(self, context: Context, model: StudyModel, found: SweepRows) -> None:
        project = model.project
        source = sweep_file(project, model.name)
        written: list[Axis] = []
        # Counted before a value of it is made.
        check_points(found.points)
        with _said(project):
            if found.rows or found.linked is not None:
                kept = axes(model)
                # A CSV is read from this folder, which a new project has not got yet.
                source.parent.mkdir(parents=True, exist_ok=True)
                written = written_axes(found, axis_paths(model), kept, beside=source.parent)
        self._write_axes(context, model, written)
        self.held(model).mode = found.mode

    # Write the sweep over ``written``, or remove its file where there is no axis.
    def _write_axes(self, context: Context, model: StudyModel, written: Sequence[Axis]) -> None:
        project = model.project
        linked = [axis for axis in (*axes(model), *written) if axis.csv is not None]
        with _said(project):
            if written:
                write_sweep(project, model.name, written)
            else:
                with project_lock(project.root):
                    sweep_file(project, model.name).unlink(missing_ok=True)
        forget(model)
        if linked:
            # A CSV linked or let go is another file that the frame follows.
            file_changed(context, TOPIC)
        else:
            context.changed(TOPIC)
            context.changed("frame:changes")

    def _write_row(
        self, context: Context, model: StudyModel, found: SweepRows, index: int, row: AxisRow
    ) -> None:
        rows = (*found.rows[:index], row, *found.rows[index + 1 :])
        self._write_rows(context, model, replace(found, rows=rows))

    def _remove_axis(self, context: Context, model: StudyModel, index: int) -> None:
        found = self._formed(model)
        if found.linked is not None and index == 0:
            self._write_rows(context, model, SweepRows(found.mode))
            return
        at = _place(found, str(index))
        rows = (*found.rows[:at], *found.rows[at + 1 :])
        self._write_rows(context, model, replace(found, rows=rows))

    def _mode(self, context: Context, model: StudyModel, value: object) -> None:
        if value not in SWEEP_MODES:
            raise InvalidValueError(
                "A sweep combines its rows as every combination, a stepped list or a sample."
            )
        turned = in_mode(self._formed(model), value, axis_paths(model))
        if not turned.rows:
            self.held(model).mode = turned.mode
            context.changed(TOPIC)
            return
        self._write_rows(context, model, turned)

    def _add_axis(self, context: Context, model: StudyModel, value: object) -> None:
        offered_paths = axis_paths(model)
        if value is None:
            return
        path = str(value)
        if path not in offered_paths:
            raise InvalidValueError(f"A sweep of this study cannot vary {path}.")
        found = self._formed(model)
        check_unlinked(found)
        if any(row.path == path for row in found.rows):
            raise InvalidValueError(f"{offered_paths[path]} has an axis already.")
        current = _current(model, path)
        if found.mode != "sampled":
            row = AxisRow(path, (current,))
        elif is_number(current):
            row = AxisRow(path, range=range_of((current,)))
        else:
            raise InvalidValueError(
                "A sample draws numbers between two ends. "
                f"{offered_paths[path]} takes other values."
            )
        self._write_rows(context, model, replace(found, rows=(*found.rows, row)))

    def _axis(self, context: Context, model: StudyModel, index: str, value: object) -> None:
        found = self._formed(model)
        at = _place(found, index)
        row = found.rows[at]
        if found.mode == "sampled" or row.generate is not None:
            raise InvalidValueError("The row's values are made, not typed. Set it to Typed first.")
        parts = [part.strip() for part in str(value or "").split(",") if part.strip()]
        if not parts:
            raise InvalidValueError("An axis takes one value or more, separated by commas.")
        values = [parsed(part) for part in parts]
        if row.path not in MODEL_PATHS:
            # A part that is more than a number is read with its unit, in the one stored.
            unit = declared_unit(model, row.path)
            values = [
                _typed(row.path, part, context.look, unit)
                if isinstance(each, str) or (is_number(each) and not NUMBER.fullmatch(part))
                else each
                for part, each in zip(parts, values, strict=True)
            ]
            for each in values if unit is None else ():
                _axis_value(row.path, each, context.look)
        self._write_row(context, model, found, at, row.given(values))

    def _axis_form(self, context: Context, model: StudyModel, index: str, value: object) -> None:
        if value not in AXIS_FORMS:
            raise InvalidValueError("An axis is typed, linear, logarithmic or symmetric.")
        found = self._formed(model, "every")
        at = _place(found, index)
        row = found.rows[at]
        if value == row.form:
            return
        made = (
            row.given(row.values)
            if value == "typed"
            else row.made(recipe_of(value, row.values), axis_symbol(model, row.path))
        )
        self._write_row(context, model, found, at, made)

    def _recipe(
        self, context: Context, model: StudyModel, field: str, index: str, value: object
    ) -> None:
        found = self._formed(model, "every")
        at = _place(found, index)
        row = found.rows[at]
        key, label = RECIPE_KEYS[field]
        if row.generate is None or key not in type(row.generate).model_fields:
            raise InvalidValueError(f"{label} is no part of this row's steps.")
        if key == "zero":
            given: object = bool(value)
        else:
            unit = declared_unit(model, row.path)
            given = (
                _whole(value) if key == "count" else _number(row.path, value, context.look, unit)
            )
            if key == "count":
                check_points(_whole(value))
        recipe = row.generate.model_copy(update={key: given})
        self._write_row(context, model, found, at, row.made(recipe, axis_symbol(model, row.path)))

    def _origin(self, context: Context, model: StudyModel, index: str, value: object) -> None:
        found = self._formed(model, "every")
        at = _place(found, index)
        row = found.rows[at]
        said = [_boxed(each) for each in row.values]
        if value is not None and value not in said:
            raise InvalidValueError(f"The axis holds no value {text_of(value)}.")
        origin = None if value is None else said.index(str(value))
        self._write_row(context, model, found, at, replace(row, origin=origin))

    def _range(
        self, context: Context, model: StudyModel, field: str, index: str, value: object
    ) -> None:
        found = self._formed(model, "sampled")
        at = _place(found, index)
        row = found.rows[at]
        key, _ = RANGE_KEYS[field]
        if key == "scale" and value not in SCALES:
            raise InvalidValueError("A range's scale is linear or logarithmic.")
        unit = declared_unit(model, row.path)
        given = value if key == "scale" else _number(row.path, value, context.look, unit)
        assert row.range is not None
        changed = row.range.model_copy(update={key: given})
        check_range(changed, row.path, axis_symbol(model, row.path))
        self._write_row(context, model, found, at, replace(row, range=changed))

    def _sample(self, context: Context, model: StudyModel, field: str, value: object) -> None:
        found = self._formed(model, "sampled")
        if field == SAMPLE_METHOD:
            if value not in METHODS:
                raise InvalidValueError("A sample is drawn as a Latin hypercube or by Sobol.")
            update: dict[str, object] = {"method": value}
        else:
            least = 1 if field == SAMPLE_COUNT else 0
            update = {field.removeprefix("sample-"): _whole(value, least)}
        self._write_rows(
            context, model, replace(found, sample=found.sample.model_copy(update=update))
        )

    # -- the CSV of points -------------------------------------------------------------------

    def _take(self, context: Context, model: StudyModel, field: str, file: object) -> None:
        if field != POINTS_FILE:
            raise InvalidValueError("Study's forms take a file only as a CSV of points.")
        if not isinstance(file, Upload):
            raise InvalidValueError(
                "A file from this computer is sent as a part of the write, not as a value."
            )
        with tempfile.TemporaryDirectory(prefix="nanopnp-upload-") as folder:
            sent = file.save(Path(folder) / file.name)
            if not self.keeps_linked(model):
                self._import(context, model, sent.resolve())
                return
            # The user's computer may be another one, so what is linked is the project's copy.
            points_from_csv(sent)
            stood = (model.project.root / INPUTS_FOLDER / file.name).exists()
            copy = model.project.inputs.add(sent)
            try:
                self._import(context, model, copy.resolve())
            except REFUSED:
                # Left there, it would refuse the corrected file its name.
                if not stood:
                    copy.unlink(missing_ok=True)
                raise

    def keeps_linked(self, model: StudyModel) -> bool:
        """Return whether a CSV chosen next stays linked: as set, else as the sweep's CSV is now."""
        held = self.held(model).linked
        return any(axis.csv is not None for axis in axes(model)) if held is None else held

    def _import(self, context: Context, model: StudyModel, source: Path) -> None:
        project = model.project
        if self._formed(model).mode != "stepped":
            raise InvalidValueError("A CSV's points make a stepped list. Choose that first.")
        points, _ = points_from_csv(source)
        check_points(len(points))
        if not self.keeps_linked(model):
            copied = Axis(name=STEPS, assignments=cast("Any", [dict(point) for point in points]))
            self._write_axes(context, model, [copied])
            return
        naming = [path for path in points[0] if path in MODEL_PATHS]
        if naming:
            raise InvalidValueError(
                f"The column {naming[0]} chooses a model, which a linked CSV cannot. Turn "
                "Keep the file linked off, and choose the CSV again."
            )
        inputs = (project.root / INPUTS_FOLDER).resolve()
        if inputs in source.parents:
            named = f"../{INPUTS_FOLDER}/{source.relative_to(inputs).as_posix()}"
        else:
            named = str(project.inputs.add(source, link=True))
        self._write_rows(context, model, SweepRows("stepped", linked=LinkedCsv(named)))

    def _copy_points(self, context: Context, model: StudyModel) -> None:
        found = self._formed(model)
        if found.linked is None:
            raise InvalidValueError("The sweep links no CSV.")
        if found.linked.refusal is not None:
            raise InvalidValueError(found.linked.refusal)
        self._write_axes(context, model, [axis.imported() for axis in axes(model)])

    # -- the plan's time and its script ------------------------------------------------------

    def at_once(self) -> int:
        """Return how many solves the workbench runs at once, its setting *Solves at once*."""
        return int(str(self.opened.settings.value("solves_at_once")))

    def planned(self, model: StudyModel, *, whole: bool = False) -> Planned:
        """Return the study's sweep planned, or with ``whole`` false what is known of it by now.

        What is not known yet is named on ``PLAN_TOPIC`` once it is.
        """
        ended, cleaned = _ended(self.opened), self.opened.cleaned
        if whole:
            return planned(model, ended, cleaned)

        def told() -> None:
            self.opened.later((PLAN_TOPIC, *_key(model)), 0.0, lambda: (PLAN_TOPIC,))

        return planned_so_far(model, ended, cleaned, told=told)

    def estimated(
        self, model: StudyModel, found: Planned, *, cold: bool = False
    ) -> Estimate | None:
        """Return how long the sweep ``found`` will take here; None where that is not known.

        With ``cold``, every solve is counted at the time of a full ladder.
        """
        return sweep_estimate(
            model, found, workers=self.at_once(), ended=_ended(self.opened), cold=cold
        )

    def script(
        self, model: StudyModel, found: Planned, look: Look
    ) -> tuple[tuple[Path, ...], str | None]:
        """Return the files of the sweep's cluster script, or none and why it cannot be written."""
        reason = self._sweep_held(model, found, look)
        if reason is not None or found.plan is None:
            return (), reason or NO_SWEEP
        try:
            texts = cluster_script(
                model.project, found.plan, self.held(model).scheduler, workers=self.at_once()
            )
        except InvalidValueError as error:
            return (), plain(str(error), look)
        return tuple(texts), None

    def _write_script(self, context: Context, model: StudyModel) -> None:
        planned = self.planned(model, whole=True)
        _, reason = self.script(model, planned, context.look)
        if reason is not None:
            raise InvalidValueError(reason)
        found = self.estimated(model, planned, cold=True)
        longest = None if found is None else found.longest_seconds
        with _said(model.project):
            first, *_ = write_script(
                model.project,
                model.name,
                self.held(model).scheduler,
                workers=self.at_once(),
                # A job has one thread, and no solve gains more from its threads than their count.
                longest_seconds=None if longest is None else longest * self._threads(),
            )
        named = first.relative_to(model.project.root).as_posix()
        self.opened.bench.queue.say(f"wrote the cluster script {named}")
        context.changed(TOPIC)
        context.changed("frame:log")

    # Why the sweep ``found`` neither runs nor is scripted, or None where it may.
    def _sweep_held(self, model: StudyModel, found: Planned, look: Look) -> str | None:
        read = read_sweep(model)
        if read.refusal is not None:
            if not read.axes:
                return "The sweep's file does not load. The note says why."
            # A CSV among several axes, a form the rows do not hold, has no row to say it.
            row = "The note" if sweep_rows(read.axes) is None else "The row of its axis"
            return f"The CSV of points is not read. {row} says why."
        if not read.axes:
            return "Add an axis to sweep."
        # A point takes its axis's value for the study's: the plan says whether one is refused.
        if found.checking:
            return NOT_CHECKED
        if found.refusal is None:
            return None
        blocked = study_blocked(model, look)
        if blocked is None or blocked.path in [
            path for axis in axes(model) for path in axis.paths()
        ]:
            return "The sweep cannot be planned. The note says why."
        return blocked.first


# -- what the reads and writes share ----------------------------------------------------------


# Refuse what a sweep's write raises in the library's words, free of the project's folder.
@contextmanager
def _said(project: Project) -> Iterator[None]:
    try:
        yield
    except (*REFUSED, TypeError) as error:
        raise InvalidValueError(without_root(str(error), project.root)) from None


# A field's id parted into what it is and the place of its row: ``axis-start:0``.
def _split(field: str) -> tuple[str, str]:
    name, colon, index = field.partition(":")
    return name + colon, index


def _place(found: SweepRows, index: str) -> int:
    if not index.isdigit() or int(index) >= len(found.rows):
        raise InvalidValueError(f"The sweep has no axis {index}.")
    return int(index)


# A value as an axis's box writes it: it is read back whole, so a number keeps every figure.
def _boxed(value: object) -> str:
    if isinstance(value, list | tuple):
        return ", ".join(_boxed(each) for each in value)
    if value is None or isinstance(value, bool):
        return text_of(value)
    return repr(value) if isinstance(value, float) else str(value)


# A number typed at a row of the case path ``path``, with its unit or without; ``unit`` is the one
# a swept variable declares.
def _number(path: str, value: object, look: Look, unit: str | None = None) -> float:
    with_unit(path, value, look, None if unit is None else unit_symbol(unit))
    number = number_typed(value, path, unit) if isinstance(value, str) else value
    if not isinstance(number, int | float) or isinstance(number, bool):
        raise InvalidValueError("Type a number.")
    if not math.isfinite(number):
        raise InvalidValueError("Type a finite number.")
    return float(number)


def _whole(value: object, least: int | None = None) -> int:
    number = _number("", value, Look())
    if number != int(number) or (least is not None and number < least):
        floor = "" if least is None else f" of {least} or more"
        raise InvalidValueError(f"Type a whole number{floor}.")
    return int(number)


# Refuse a value an axis of the case path ``path`` cannot take, at the axis's box, in the words
# of what the schema asks, as the plan would refuse it after the write.
def _axis_value(path: str, value: object, look: Look) -> None:
    try:
        field_at(path).validate(value)
    except CaseValidationError as error:
        found = error.__context__
        said = (
            [asked(problem) for problem in found.errors()]
            if isinstance(found, ValidationError)
            else []
        )
        words = " ".join(f"{each}." for each in said if each) or plain(str(error), look, (path,))
        raise InvalidValueError(
            f"The axis does not take {text_at(look, path, value)}. {words}"
        ) from None


def _key(model: StudyModel) -> Key:
    return str(model.project.root), model.name


def _ended(opened: Opened) -> int:
    return sum(entry.ended for entry in opened.bench.queue.entries)


# Why *Run all not run* starts no study, of ``studies`` of which ``unrun`` hold no run.
def _none_unrun(studies: int, unrun: int) -> str:
    if not studies:
        return "This project holds no study yet."
    if not unrun:
        return "Every study has a run."
    return "Each study with no run yet is blocked, waiting or running."


def _stage_words(stages: Sequence[str], none: str) -> str:
    return listed_words(STAGE_WORDS.get(stage, stage) for stage in stages) if stages else none


# What the stages to build took in the newest run that built them all; no line where none is built.
def _time_line(look: Look, found: Preflight) -> list[tuple[str, str]]:
    if not found.builds:
        return []
    if found.timed is None:
        return [("Last time", "not known, as no run built these stages together")]
    seconds = found.timed[0]
    if seconds < MINUTE_S:
        return [("Last time", look.text(seconds, "s"))]
    minutes, rest = divmod(round(seconds), MINUTE_S)
    hours, minutes = divmod(minutes, 60)
    return [("Last time", f"{hours} h {minutes} min" if hours else f"{minutes} min {rest} s")]


def _own_words(look: Look, path: str, value: object) -> str:
    if path == OUTPUTS and isinstance(value, list | tuple):
        return listed_words(output_label(str(each)) for each in value)
    return _plain_value(look, path, value)


# The physics *Overview* lists, and each correction's model and parts, or that it is off.
def _physics_lines(look: Look, model: StudyModel) -> list[tuple[str, str]]:
    lines = [
        (label.partition(",")[0], _plain_value(look, path, value))
        for path, label, value, _ in physics_rows(model) or ()
    ]
    resolved = model.resolved()
    if resolved is not None:
        lines += [(name, said or "off") for name, said in corrections_listed(resolved)]
    return lines


def _suite_tools() -> tuple[Tool, ...]:
    return next(each for each in SUITES if each.id == NAME).tools


def _tool(tool: str) -> Tool:
    noun = tool.removeprefix(f"{NAME}:")
    for each in _suite_tools():
        if each.id == noun:
            return each
    raise UnknownNameError(f"Study has no tool {text_of(tool)}.")


def run_state(
    row: Listed | None, stale: Mapping[str, Staleness] | None = None
) -> tuple[RowState, str]:
    """Return a run's state for the tree's row, and its word, as *solved* or *waiting*.

    A solved run whose key is in ``stale`` is *out of date*.

    An entry that did not end well is said in the queue's word: *blocked* where a check refused
    it, *failed* where it broke off, *stopped* where it was stopped or dropped.
    """
    if row is None:
        return "empty", "no run"
    if row.point:
        if row.word == "solved" and stale is not None and row.key in stale:
            return "stale", STALE_WORD
        return POINT_STATES.get(row.word, "blocked"), row.word
    if row.entry is not None and row.entry.ended and row.entry.status != "done":
        return "blocked", row.entry.word
    if row.entry is not None and row.record is None and row.entry.ended:
        return "blocked", "no record"
    if row.entry is not None and row.record is None:
        return "building", "running" if row.entry.status == "running" else "waiting"
    if row.record is not None and "qoi" in reached(row.record):
        if stale is not None and row.key in stale:
            return "stale", STALE_WORD
        return "built", "solved"
    return "blocked", "stopped"


# Whether a path takes a list of words, as a composed model's terms.
def _takes_words(path: str) -> bool:
    return path in FIELDS and FIELDS[path].kind == "list" and bool(options_at(path))


# The words a path takes, or None: a study's file may write a key that is no path of a case.
def _words_at(path: str) -> tuple[str, ...] | None:
    if _takes_words(path):
        # No one of them is the value.
        return None
    try:
        return options_at(path)
    except UnknownCasePathError:
        return None


def _typed(path: str, value: object, look: Look, unit: str | None = None) -> object:
    # A word of a choice stays a word: YAML would read none as nothing. A number typed with its
    # unit is read in the field's, or in ``unit``, a swept variable's; any other text is an
    # expression, as `v` or `2 * v`.
    symbol = path_symbol(path) if unit is None else unit_symbol(unit)
    if isinstance(value, str) and _takes_words(path):
        # As YAML writes a list, or as its box shows one: its members with commas between.
        found = parsed(value)
        return found if isinstance(found, list) else [each.strip() for each in value.split(",")]
    if isinstance(value, str) and not _words_at(path):
        try:
            return number_typed(value, path, unit)
        except UnknownNameError:
            found = parsed(value)
            # YAML reads 1_000 as a number too, which the page sends with no unit after it.
            if is_number(found) and unit_at(look, path, symbol) != symbol:
                raise
            return found
    with_unit(path, value, look, symbol)
    return value


def _current(model: StudyModel, path: str) -> object:
    # The value an axis added starts from: the one the study runs with.
    if path in MODEL_PATHS:
        return models(model).get(path.removeprefix("models."), "")
    case = model.case()
    if case is None:
        return default_of(path)
    if path.startswith("variables."):
        entry = case.variables.get(path.removeprefix("variables."), {})
        return entry.get("value", entry.get("expression")) if isinstance(entry, dict) else entry
    try:
        return value_at(case, path)
    except UnknownCasePathError:
        return default_of(path)


def _value_line(look: Look, value: StudyValue) -> str:
    # One line across the row says it all: the cell under the box holds no words.
    unit = unit_at(look, value.path)

    def said(number: object) -> str:
        return f"{text_at(look, value.path, number)} {unit}".strip()

    default = default_of(value.path)
    if value.study is not None and value.kind != "study":
        given = "sets none" if value.model is None else f"gives {said(value.model)}"
        who = f"set by the study. The {value.kind} model {given}"
    elif value.kind == "study":
        who = "set by the study"
        if default is not None:
            who += f". The default is {said(default)}"
    elif value_mark(value) is not None:
        who = f"set by the {value.kind} model. The default is {said(default)}"
    else:
        who = f"from the {value.kind} model"
    head = who[0].upper() + who[1:] if value.name == value.path else f"{value.name}, {who}"
    return f"{head}. {_limit_line(look, value)}"


# As the line above, of a value whose model's is not known while the study forms no case.
def _written_line(look: Look, value: StudyValue) -> str:
    if value.kind == "study":
        return _value_line(look, value)
    return f"Set by the study in place of the {value.kind} model's. {_limit_line(look, value)}"


def _limit_line(look: Look, value: StudyValue) -> str:
    limit = range_text(look, value.path, value.low, value.high)
    return "No limit set." if limit == NO_LIMIT else f"Range: {limit}."


# The outputs a study asks for, those its file lists where it forms no case; None where unknown.
def _outputs_of(model: StudyModel) -> list[str] | None:
    case = model.case()
    if case is not None:
        return list(case.outputs)
    body = model.body()
    if "outputs" not in body:
        return None
    written = body["outputs"]
    return [str(each) for each in written] if isinstance(written, list) else []


# A case's value as a tool writes it: a number in its unit with its prefix.
def _plain_value(look: Look, path: str, value: object) -> str:
    if isinstance(value, int | float) and not isinstance(value, bool):
        unit = unit_of(path.rpartition(".")[2])
        return look.text(float(value), "" if unit is None else unit.pint)
    return text_of(value)


def study_label(path: str) -> str:
    """Return the label Study gives a case path: one that names its section, else its field's."""
    return SAID_ALONE.get(path) or label_of(path)


# The paths *More values* offers, each with its label, a shared one with its section.
def _more_offered(model: StudyModel, tool: Tool) -> dict[str, str]:
    shown = {value.path for value in listed(model)} | set(tool.fields)
    paths = [
        each.path
        for each in case_fields()
        if each.path not in shown and offered(each.path) and each.path not in MODEL_PATHS
    ]
    labels = {path: study_label(path) for path in paths}
    counted: dict[str, int] = {}
    for label in labels.values():
        counted[label] = counted.get(label, 0) + 1
    return {
        path: label
        if counted[label] == 1
        else f"{label}, {label_of(path.rpartition('.')[0]) if '.' in path else path}"
        for path, label in labels.items()
    }


# The run's convergence, and what is said where there is none.
def _convergence(
    model: StudyModel, row: Listed | ListedSweep | None
) -> tuple[ConvergenceModel | None, str]:
    if row is None:
        return None, NO_RUN
    if isinstance(row, ListedSweep):
        return None, PICK_POINT
    run = None if row.entry is None else row.entry.run
    if run is not None and run.convergence.bands:
        return run.convergence, ""
    if row.entry is not None and row.record is None:
        if row.entry.ended:
            return None, "The run ended before its solve."
        return None, "The run has not reached its solve yet."
    if row.record is None:
        return None, "The point has no run."
    found = replayed(model, row.record)
    if found is None:
        return None, "The solve recorded no Newton history."
    return found, ""


# A row of *Runs* as the table takes it: a run or a point, or with ``open`` a sweep.
@dataclass(frozen=True)
class _Row:
    key: str
    cells: list[str]
    values: list[float | None]
    tip: str | None = None
    level: int = 0
    open: bool | None = None


def _sweep_row(sweep: ListedSweep, labels: Mapping[str, str], *, shown: bool) -> _Row:
    # A sweep whose plan does not read has no point to show, and its tooltip says why.
    return _Row(
        sweep.key,
        [sweep.named(labels), sweep.counts, *[""] * len(QUANTITY_COLUMNS)],
        [None] * len(RUN_COLUMNS),
        tip=sweep.refusal,
        open=None if sweep.refusal is not None else shown,
    )


def _run_row(
    look: Look, row: Listed, stale: Mapping[str, Staleness], *, name: str | None = None
) -> _Row:
    # Each cell's text, and the number a quantity's cell is written from, which sorts its column.
    # A sweep's point is given its place as its `name`: the row over it names the sweep.
    cells = [DASH] * len(RUN_COLUMNS)
    values: list[float | None] = [None] * len(RUN_COLUMNS)
    cells[0] = name or row.name
    cells[STATE_COLUMN] = state = run_state(row)[1]
    # An entry's stage and rung stand in the form and the queue's line.
    stages = () if row.record is None else reached(row.record)
    if "qoi" not in stages and stages:
        cells[STATE_COLUMN] = f"{state} at its {STAGE_WORDS.get(stages[-1], stages[-1])}"
    if row.key in stale:
        cells[STATE_COLUMN] = f"{state}, {STALE_WORD}"
    for quantity, value, pint in _numbers(row):
        if quantity in QUANTITY_COLUMNS:
            cells[QUANTITY_COLUMNS[quantity]] = look.text(value, pint)
            values[QUANTITY_COLUMNS[quantity]] = value
    level = 0 if name is None else 1
    return _Row(row.key, cells, values, tip=_run_tip(look, row, stale), level=level)


# A run's scalars: its record's, or for a point those its sweep's folder holds.
def _numbers(row: Listed) -> list[tuple[str, float, str]]:
    if row.member is not None:
        return scalar_quantities(row.member.quantities)
    return [] if row.record is None else record_quantities(row.record)


# A row's tooltip: what makes its run out of date, then the run's identifier.
def _run_tip(look: Look, row: Listed, stale: Mapping[str, Staleness]) -> str | None:
    old = stale.get(row.key)
    said = [] if old is None else [f"Out of date. {stale_words(old, look)}."]
    said += [f"Identifier {row.identifier}"] if row.identifier else []
    return " ".join(said) or None


# One tool's form of one study, read once: the sections the host draws.
class _Form:
    def __init__(self, side: StudySide, context: Context, model: StudyModel, tool: Tool) -> None:
        self.side = side
        self.context = context
        self.model = model
        self.tool = tool
        self.held = side.held(model)
        self.problem = model.problem()
        self.case = model.case()
        self.blocked = study_blocked(model, context.look)
        # Read once, so that every part of the form says the same of the sweep.
        self.found = side.planned(model) if tool.id == "sweep" else None
        self.sweeps = self.found is not None and (
            self.found.checking or side._sweep_held(model, self.found, context.look) is None
        )

    def sections(self) -> list[FormSection]:
        made = getattr(self, f"_{self.tool.id}")()
        # A sweep whose axis replaces the refused value runs all the same, and until its points are
        # checked it is not known to be blocked.
        if self.blocked is None or (self.tool.id == "sweep" and self.sweeps):
            return cast("list[FormSection]", made)
        note = FormNote(
            id="problem",
            tone="error",
            title="Study blocked",
            lines=[self.blocked.reason],
            actions=to_field(self.blocked),
            verdict=True,
        )
        return [FormSection(notes=[note]), *made]

    def _run_action(self) -> Action:
        held = None if self.blocked is None else self.blocked.first
        return Action(id="run", label="Run study", primary=True, held=held)

    # -- Overview --------------------------------------------------------------------------

    def _overview(self) -> list[FormSection]:
        named = models(self.model)
        outside = {kind: model_outside(self.model, kind) for kind in MODEL_KINDS}
        rows = [
            TableRow(
                id=kind,
                label=f"{KIND_TITLES[kind]} model",
                lines=[named.get(kind) or outside[kind] or "none"],
                actions=[
                    Action(
                        id=f"open:{kind}",
                        label="Open",
                        held=None
                        if kind in named
                        else "The model's file is outside this project."
                        if outside[kind]
                        else f"The study names no {kind} model.",
                    )
                ],
            )
            for kind in MODEL_KINDS
        ]
        found = physics_rows(self.model)
        physics = [
            TableRow(
                id=path,
                label=label,
                lines=[f"{_plain_value(self.context.look, path, value)}, set by {owner}"],
            )
            for path, label, value, owner in found or ()
        ]
        return [
            FormSection(
                title="Models",
                tables=[FormTable(id="models", title="Models", rows=rows)],
            ),
            FormSection(
                title="Physics",
                tables=[
                    FormTable(
                        id="physics",
                        title="Physics",
                        columns=["Value", "Set to"],
                        rows=physics,
                        empty=f"{NO_CASE}, so its physics is not shown.",
                        next=None if physics else to_blocked(self.model, self.context.look),
                    )
                ],
            ),
            FormSection(
                title="Sweep",
                notes=[
                    FormNote(
                        id="sweep",
                        tone="info",
                        lines=(swept := self._sweep_lines()),
                        actions=[_to_axis(self.model.name)] if swept == [NO_SWEEP] else [],
                    )
                ],
            ),
            FormSection(title="Runs", notes=[self._runs_note()]),
            FormSection(title="Boundary conditions", tables=[self._roles()]),
            FormSection(
                title="Case",
                fields=[
                    FormField(
                        id=WHOLE,
                        label="Show the whole case",
                        kind="toggle",
                        value=self.held.whole,
                        help="Adds each default to the values the files set.",
                    )
                ],
                actions=[self._run_action()],
            ),
        ]

    def _sweep_lines(self) -> list[str]:
        read = read_sweep(self.model)
        found = read.axes
        if not found and read.refusal is not None:
            return [plain(read.refusal, self.context.look)]
        if not found:
            return [NO_SWEEP]
        names = axis_paths(self.model)
        return [
            f"{names.get(str(axis.path), axis.name)}: {self._listed_at(axis, axis.values)}"
            if axis.values is not None
            else f"{names.get(str(axis.path), axis.name)}: "
            f"{AXIS_FORMS[axis.generate.kind].lower()} steps, "
            f"{self._listed_at(axis, _values(axis))}"
            if axis.generate is not None
            else f"{METHODS[axis.sample.method]} sample: {_points(axis.sample.count)}"
            if axis.sample is not None
            else _linked_line(axis)
            if axis.csv is not None
            else f"{axis.name}: {len(axis.points())} steps"
            for axis in found
        ]

    # An axis's values with their unit, as "0.05, 0.15 M".
    def _listed_at(self, axis: Axis | AxisRow, values: object) -> str:
        look, path = self.context.look, str(axis.path)
        symbol = axis_symbol(self.model, path)
        return f"{text_at(look, path, values, symbol)} {unit_at(look, path, symbol)}".strip()

    def _runs_note(self) -> FormNote:
        # The rows first: a run that ends in between is counted, and never missing from the count
        # while the newest is said to be solved.
        rows = listed_runs(self.model, self.side.opened.bench.queue)
        records = self.model.records()
        solved = [each for each in records if "qoi" in reached(each)]
        counted = f"{len(records)} run{'' if len(records) == 1 else 's'} recorded"
        stale = self.side.stale(self.model, rows[:1])
        state, newest = run_state(rows[0] if rows else None, stale)
        said = f"solved, {newest}" if state == "stale" else newest
        lines = [f"{counted}, {len(solved) or 'none'} solved. The newest: {said}."]
        lines += [f"{stale_words(each, self.context.look)}." for each in stale.values()]
        return FormNote(
            id="runs",
            tone="warning" if stale else "info",
            lines=lines,
            actions=[] if rows else [to_run(self.model.project, self.model.name)],
        )

    def _roles(self) -> FormTable:
        resolved = self.model.resolved()
        empty = f"{NO_CASE}, so no condition is shown."
        roles: dict[str, dict[str, str]] = {}
        if resolved is not None:
            try:
                roles = role_conditions(case_model(resolved), resolved.ground)
            except (NanopnpError, KeyError, ValueError) as error:
                empty = f"The conditions cannot be read: {plain(str(error), self.context.look)}"
        rows = []
        for name, texts in roles.items():
            title = ROLE_TITLES.get(name, name.capitalize())
            if resolved is not None and name == resolved.ground:
                title = f"{title}, grounded"
            # A condition written alike for each ion shows once.
            lines = dict.fromkeys(
                f"${latex or field_tex(each)}$ {words}"
                for each, text in texts.items()
                for latex, words in [CONDITIONS.get(text, ("", text))]
            )
            rows.append(TableRow(id=name, label=title, lines=list(lines)))
        return FormTable(
            id="roles",
            title="Boundary conditions",
            columns=["Boundary", "Conditions"],
            rows=rows,
            empty=empty,
            next=None if rows else to_blocked(self.model, self.context.look),
        )

    # -- Study setup -----------------------------------------------------------------------

    def _setup(self) -> list[FormSection]:
        return [
            FormSection(title="Models", tables=[self._model_rows()]),
            FormSection(title="Outputs", fields=[self._outputs()]),
            FormSection(
                title="Continuation", notes=self._ladder_notes(), fields=[self._continuation()]
            ),
            FormSection(title="Values", tables=[self._values()]),
            FormSection(title="More values", fields=self._more()),
            FormSection(title="Variables", tables=[self._variables()]),
            FormSection(
                title="New variable",
                fields=self._new_variable(),
                actions=[
                    Action(
                        id="add-variable",
                        label="Add variable",
                        held=None
                        if self.held.boxes.get(NEW_NAME) and self.held.boxes.get(NEW_VALUE)
                        else "Type a name and a value first.",
                    )
                ],
            ),
        ]

    def _model_rows(self) -> FormTable:
        named = models(self.model)
        outside = {kind: model_outside(self.model, kind) for kind in MODEL_KINDS}
        return FormTable(
            id="models",
            title="Models",
            rows=[
                TableRow(
                    id=f"models.{kind}",
                    label=f"{KIND_TITLES[kind]} model",
                    lines=[
                        named.get(kind)
                        # What the study names, not a model of the project that shares its name.
                        or (f"{outside[kind]}, outside this project" if outside[kind] else "none")
                    ],
                    actions=[
                        Action(
                            id=f"change:{kind}",
                            label="Change\N{HORIZONTAL ELLIPSIS}",
                            command="library:choose",
                            args={"study": self.model.name, "kind": str(kind)},
                        )
                    ],
                )
                for kind in MODEL_KINDS
            ],
        )

    def _ladder_notes(self) -> list[FormNote]:
        """Return the note that continuation is off where the study's physics model admits it."""
        try:
            off = self.model.project.studies.ladder_off(self.model.name)
        except REFUSED:
            off = False
        if not off:
            return []
        return [
            FormNote(
                id="ladder-off",
                tone="warning",
                lines=["Continuation is off for this study."],
                actions=[Action(id="ladder-on", label="Turn the ladder on")],
            )
        ]

    def _outputs(self) -> FormField:
        chosen = _outputs_of(self.model)
        words = options_at(OUTPUTS) or ()
        return FormField(
            id=OUTPUTS,
            label="Outputs of a run",
            kind="multi",
            # A word the study's file misnames has no box, so the page never sends it back.
            value=[word for word in chosen or () if word in words],
            choices=[Choice(value=word, label=output_label(word)) for word in words],
            columns=2 if len(words) > COLUMN_ROWS else 1,
            held=None if chosen is not None else f"{NO_CASE}, so its outputs are not shown.",
        )

    def _continuation(self) -> FormField:
        path = CONTINUATION
        value = self._value_of(path)
        if self.case is None:
            written = {each.path: each.study for each in written_values(self.model)}
            value = written.get(path)
        box = FormField(
            id=path,
            label=label_of(path),
            kind="choice",
            value=None if value is None else str(value),
            choices=[Choice(value=word, label=word) for word in options_at(path) or ()],
            default=_scalar(default_of(path)),
            changed="value" if sets(self.model.body(), path) else None,
            resets=sets(self.model.body(), path),
            help="Continuation reaches the bias rung by rung.",
            terms=["continuation"],
        )
        return box if self.case is not None else self._unformed(box)

    def _value_of(self, path: str) -> object:
        if self.case is None:
            return None
        try:
            return value_at(self.case, path)
        except UnknownCasePathError:
            return None

    def _values(self) -> FormTable:
        formed = self.case is not None
        found = listed(self.model) if formed else written_values(self.model)
        shown = [value for value in found if value.path not in self.tool.fields]
        rows = []
        for value in shown:
            label = study_label(value.path)
            box = _field(
                value.path,
                label,
                value.value,
                unit=path_symbol(value.path),
                default=value.model,
                changed=value_mark(value),
                resets=not formed or value.study is not None,
            )
            rows.append(
                TableRow(
                    id=value.path,
                    label=label,
                    lines=[
                        _value_line(self.context.look, value)
                        if formed
                        else _written_line(self.context.look, value)
                    ],
                    fields=[box if formed else self._unformed(box)],
                )
            )
        said = (
            "The study sets no value. Its models' values show once it forms a case."
            if self.problem is not None
            else "No model exposes a value, and the study sets none."
        )
        return FormTable(
            id="values",
            title="Values",
            columns=["Value", "Set to"],
            rows=rows,
            empty=said,
            next=None if rows else self._to_values(),
        )

    # The button where no value is listed: to what refuses the study, else to a model's choice of
    # the values it exposes.
    def _to_values(self) -> Action:
        if self.problem is None:
            for named in named_models(self.model.project, self.model.name).values():
                if named.item is not None:
                    return to_expose(*named.item.split("/", 1))
        return to_blocked(self.model, self.context.look)

    # A value of a study that forms no case: the refused one is free to change and says why; no
    # other can be written before it is.
    def _unformed(self, box: FormField) -> FormField:
        if self.blocked is None:
            return box
        if self.blocked.path == box.id:
            return box.model_copy(update={"refusal": self.blocked.reason, "tone": "blocks"})
        return box.model_copy(update={"held": self.blocked.first})

    def _more(self) -> list[FormField]:
        offered_paths = _more_offered(self.model, self.tool)
        chosen = self.held.more if self.held.more in offered_paths else None
        fields = [
            FormField(
                id=MORE,
                label="More values",
                kind="choice",
                value=chosen,
                choices=[Choice(value=path, label=label) for path, label in offered_paths.items()],
                help="The value becomes a row of Values.",
                held=None if self.case is not None else f"{NO_CASE}. Correct it first.",
            )
        ]
        if chosen is not None:
            fields.append(
                _field(
                    MORE_VALUE,
                    offered_paths[chosen],
                    self._value_of(chosen),
                    path=chosen,
                    default=_scalar(default_of(chosen)),
                )
            )
        return fields

    def _variables(self) -> FormTable:
        defined = self.model.body().get("variables")
        rows = []
        for name, entry in (defined if isinstance(defined, dict) else {}).items():
            held = entry if isinstance(entry, dict) else {}
            symbol = unit_symbol(str(held.get("unit", "dimensionless")))
            look = self.context.look
            unit = look.unit(symbol)[0]
            said = held.get("expression", scaled(look, symbol, held.get("value")))
            rows.append(
                TableRow(
                    id=f"variables.{name}",
                    label=str(name),
                    lines=[f"{text_of(said)} {unit}".strip()],
                    actions=[
                        Action(
                            id=f"remove-variable:{name}",
                            label="Remove variable",
                            icon="remove",
                        )
                    ],
                )
            )
        return FormTable(
            id="variables",
            title="Variables",
            columns=["Variable", "Value"],
            rows=rows,
            empty="The study defines no variable.",
            next=None
            if rows
            else to_box(f"{NAME}/{self.model.name}", NEW_NAME, f"{NAME}:setup", "Name a variable"),
        )

    def _new_variable(self) -> list[FormField]:
        boxes = self.held.boxes
        return [
            FormField(
                id=NEW_NAME,
                label="Name",
                kind="text",
                value=boxes.get(NEW_NAME) or None,
                help="A variable a value or a sweep can use.",
                terms=["variable"],
            ),
            FormField(
                id=NEW_VALUE,
                label="Value or expression",
                kind="text",
                value=boxes.get(NEW_VALUE) or None,
                help="A number, or an expression of other variables.",
            ),
            FormField(
                id=NEW_UNIT,
                label="Unit",
                kind="text",
                value=boxes.get(NEW_UNIT) or None,
                hint="Empty is a number without a unit.",
            ),
        ]

    # -- Sweep -----------------------------------------------------------------------------

    def _sweep(self) -> list[FormSection]:
        model = self.model
        found = self.side._rows(model)
        read = read_sweep(model)
        # Why the rows cannot be edited: the file writes another form, or does not load at all.
        closed = None if found is not None else OTHER_FORM if read.axes else UNLOADED
        linked = None if found is None else found.linked
        mode = self.held.mode if found is None else found.mode
        names = axis_paths(model)
        plan = self.found
        assert plan is not None, "Sweep's form reads its plan as it opens"
        warned = plan.forecast.warnings() if plan.forecast is not None else ()
        notes = []
        rows: list[TableRow] = []
        if closed == OTHER_FORM:
            notes.append(FormNote(id="form", tone="warning", lines=[OTHER_FORM]))
        if linked is not None:
            rows.append(_linked_row(linked, names, self.context.look))
        if found is not None:
            labels = axis_names(found.rows, axes(model))
            for index, row in enumerate(found.rows):
                mine = [line for line in warned if f"axis '{labels[index]}'" in line]
                rows.append(self._axis_row(mode, index, row, names.get(row.path, row.path), mine))
        # A CSV that does not read says so in its row.
        if plan.refusal is not None and (linked is None or linked.refusal is None):
            notes.append(
                FormNote(
                    id="refused",
                    tone="error",
                    title="Sweep refused",
                    lines=[plain(plan.refusal, self.context.look)],
                )
            )
        taken = {row.path for row in (() if found is None else found.rows)}
        lines = self._plan_lines(plan, () if mode == "every" else warned)
        said, terms = MODE_HELP[mode]
        return [
            FormSection(
                title="Sweep",
                notes=notes,
                fields=[
                    FormField(
                        id=MODE,
                        label="Combine rows as",
                        kind="choice",
                        value=mode,
                        choices=[
                            Choice(value=key, label=title) for key, title in SWEEP_MODES.items()
                        ],
                        help=said,
                        terms=terms,
                        held=closed,
                    )
                ],
                tables=[
                    FormTable(
                        id="axes",
                        title="Axes",
                        columns=AXES_COLUMNS[mode] if linked is None else ["CSV"],
                        rows=rows,
                        empty="No axis yet." if closed is None else closed,
                        next=None if rows or closed else _to_axis(self.model.name),
                    )
                ],
            ),
            *([] if found is None or mode != "sampled" else [self._sample(found)]),
            *([] if found is None or mode != "stepped" else [self._points(found)]),
            FormSection(
                title="New axis",
                fields=[
                    FormField(
                        id=ADD_AXIS,
                        label="Add axis",
                        kind="choice",
                        value=None,
                        choices=[
                            Choice(value=path, label=label)
                            for path, label in names.items()
                            if path not in taken
                            and (mode != "sampled" or is_number(_current(model, path)))
                        ],
                        help="A new axis starts around the study's value. Set its ends in its row."
                        if mode == "sampled"
                        else "A new axis starts at the study's value. Type more in its row.",
                        held=closed if linked is None else LINKED_ROWS,
                    )
                ],
            ),
            FormSection(
                title="Plan",
                notes=[FormNote(id="plan", tone="info", lines=lines, terms=["wave"])],
                actions=[
                    Action(
                        id="sweep",
                        label="Run sweep",
                        primary=True,
                        held=self.side._sweep_held(model, plan, self.context.look),
                    )
                ],
            ),
            self._script(plan),
        ]

    # The sweep's cluster script: what it is for, and the files that stand in the sweep's folder.
    def _script(self, found: Planned) -> FormSection:
        files, reason = self.side.script(self.model, found, self.context.look)
        notes = []
        if files and all(path.is_file() for path in files):
            folder = files[0].parent.relative_to(self.model.project.root).as_posix()
            notes.append(
                FormNote(
                    id="script",
                    tone="ok",
                    title="Script written",
                    lines=[
                        f"In {folder}: {listed_words(path.name for path in files)}.",
                        f"Read the script, then run bash {files[0].name} there. The script holds "
                        "this computer's paths, so write it on the computer that runs it.",
                    ],
                )
            )
        return FormSection(
            title="Cluster script",
            notes=notes,
            fields=[
                FormField(
                    id=SCHEDULER,
                    label="Script type",
                    kind="choice",
                    value=self.held.scheduler,
                    choices=[Choice(value=key, label=title) for key, title in SCHEDULERS.items()],
                    help="The script runs every point of the sweep outside the workbench, wave "
                    "by wave, and Runs lists them.",
                )
            ],
            actions=[Action(id="write-script", label="Write cluster script", held=reason)],
        )

    # One axis of the table of axes: its box in a stepped list, its form with its boxes and its
    # origin where rows are crossed, its scale and its ends in a sample.
    def _axis_row(
        self, mode: SweepMode, index: int, row: AxisRow, label: str, warned: Sequence[str]
    ) -> TableRow:
        lines = list(warned) if mode == "every" else []
        if mode == "sampled":
            fields = self._range_fields(index, row)
        elif mode == "stepped":
            symbol = axis_symbol(self.model, row.path)
            fields = [_values_field(index, row, f"Values of {label}", symbol)]
        else:
            fields = [
                FormField(
                    id=f"{AXIS_FORM}{index}",
                    label=f"Steps of {label}",
                    kind="choice",
                    value=row.form,
                    choices=[Choice(value=key, label=title) for key, title in AXIS_FORMS.items()],
                ),
                *self._steps_fields(index, row),
            ]
            if row.generate is not None:
                lines.insert(0, f"Values: {self._listed_at(row, row.values)}")
        return TableRow(
            id=f"axis-{index}",
            label=label,
            lines=lines,
            fields=fields,
            actions=[Action(id=f"remove-axis:{index}", label="Remove axis", icon="remove")],
        )

    def _steps_fields(self, index: int, row: AxisRow) -> list[FormField]:
        symbol = axis_symbol(self.model, row.path)
        if row.generate is None:
            made = [_values_field(index, row, "Values", symbol)]
        else:
            held = row.generate.model_dump()
            made = [
                FormField(
                    id=f"{name}{index}",
                    label="Count each side"
                    if row.form == "symmetric" and key == "count"
                    else label,
                    kind="toggle" if key == "zero" else "number",
                    value=held[key],
                    unit=symbol or None if key in UNITED else None,
                    keeps_unit=keeps_unit(row.path),
                )
                for name, (key, label) in RECIPE_KEYS.items()
                if key in held
            ]
        said = [_boxed(value) for value in row.values]
        shown = [value_at_box(self.context.look, row.path, value, symbol) for value in row.values]
        named = {each: typeset(_boxed(value)) for each, value in zip(said, shown, strict=True)}
        origin = FormField(
            id=f"{AXIS_ORIGIN}{index}",
            label="Origin",
            kind="choice",
            value=said[row.root()],
            choices=[Choice(value=each, label=label) for each, label in named.items()],
            changed=None if row.origin is None else "value",
            resets=row.origin is not None,
        )
        return [*made, origin]

    def _range_fields(self, index: int, row: AxisRow) -> list[FormField]:
        assert row.range is not None
        symbol = axis_symbol(self.model, row.path)
        return [
            FormField(
                id=f"{name}{index}",
                label=label,
                kind="choice" if key == "scale" else "number",
                value=getattr(row.range, key),
                unit=symbol or None if key in UNITED else None,
                keeps_unit=keeps_unit(row.path),
                choices=[Choice(value=word, label=title) for word, title in SCALES.items()]
                if key == "scale"
                else None,
            )
            for name, (key, label) in RANGE_KEYS.items()
        ]

    def _sample(self, found: SweepRows) -> FormSection:
        held = None if found.rows else NO_RANGE
        return FormSection(
            title="Sample",
            fields=[
                FormField(
                    id=SAMPLE_METHOD,
                    label="Method",
                    kind="choice",
                    value=found.sample.method,
                    choices=[Choice(value=key, label=title) for key, title in METHODS.items()],
                    held=held,
                ),
                FormField(
                    id=SAMPLE_COUNT,
                    label="Points",
                    kind="number",
                    value=found.sample.count,
                    held=held,
                ),
                FormField(
                    id=SAMPLE_SEED,
                    label="Seed",
                    kind="number",
                    value=found.sample.seed,
                    help="The same seed draws the same points again.",
                    terms=["seed"],
                    held=held,
                ),
            ],
            actions=[Action(id="new-seed", label="New seed", held=held)],
        )

    # Where a stepped list takes its points from a CSV, linked or copied in.
    def _points(self, found: SweepRows) -> FormSection:
        linked = found.linked
        copy = Action(
            id="copy-points",
            label="Copy into the sweep",
            held=None
            if linked is None or linked.refusal is None
            else "The CSV is not read, so it has no points to copy.",
        )
        return FormSection(
            title="Points from a CSV",
            fields=[
                FormField(
                    id=POINTS_LINKED,
                    label="Keep the file linked",
                    kind="toggle",
                    value=self.side.keeps_linked(self.model),
                    help="On, the sweep reads the file each time it is planned. Off, its rows are "
                    "copied into the sweep.",
                ),
                FormField(
                    id=POINTS_FILE,
                    label="Import points\N{HORIZONTAL ELLIPSIS}",
                    kind="file",
                    value=None,
                    accepts=[".csv"],
                    folder=str(self.model.project.root / INPUTS_FOLDER),
                    help="The first row names what each column sets, such as "
                    "boundary_conditions.bias_V, and each later row is a point.",
                    hint="The points replace the axes above." if found.rows or linked else None,
                ),
            ],
            actions=[] if linked is None else [copy],
            folds=True,
            # Open where a CSV is linked, whose copying in stands here.
            folded=linked is None,
        )

    def _plan_lines(self, found: Planned, warned: Sequence[str]) -> list[str]:
        points = found.points
        if not points:
            # A sweep that does not plan says where its reason stands, one with no axis NO_SWEEP.
            held = self.side._sweep_held(self.model, found, self.context.look)
            return [NO_SWEEP if found.refusal is None else held or NO_SWEEP]
        waves = len({point.wave for point in points})
        lines = [f"Waves: {waves}, over {len(points)} point{'' if len(points) == 1 else 's'}."]
        if found.checking:
            lines.append(NOT_CHECKED)
        if found.forecasting:
            lines.append(TIME_UNKNOWN)
        if found.forecast is not None:
            builds = ", ".join(
                f"{count} {STAGE_WORDS.get(stage, stage)}"
                for stage, count in found.forecast.builds.items()
                if count
            )
            lines.append(f"Builds: {builds or 'nothing new'}.")
        lines.append(f"Solves at once: {self.side.at_once()}, as set in Settings.")
        taken = self.side.estimated(self.model, found)
        if taken is not None:
            lines.append(estimate_words(taken, at="solves at once", of="this study"))
        said = () if found.plan is None else found.plan.warnings
        return [*lines, *(plain(line, self.context.look) for line in said), *warned]

    # -- Runs ------------------------------------------------------------------------------

    def _runs(self) -> list[FormSection]:
        row = self.side.picked(self.model)
        if isinstance(row, ListedSweep):
            return [self._picked_sweep(row)]
        lines: list[str] = []
        # What moves at each Newton step, which the pane does not read aloud.
        moving: list[str] = []
        links: list[Action] = []
        old: dict[str, Staleness] = {}
        title = "No run"
        if row is None:
            lines.append(NO_RUN)
        elif row.record is None:
            title = row.name
            lines.append(f"State: {run_state(row)[1]}.")
            if row.entry is not None:
                said, links = self._ended_without(row, row.entry)
                lines += said
                moving += _moving(row.entry)
            elif row.member is not None and row.member.error is not None:
                lines.append(
                    without_root(
                        plain(row.member.error, self.context.look), self.model.project.root
                    )
                )
        else:
            directory = row.record
            title = row.name
            stages = reached(directory)
            old = self.side.stale(self.model, [row])
            # The pane says a note's title and its first line: a run's name and its state.
            state = f"{run_state(row)[1]}{f', {STALE_WORD}' if old else ''}"
            lines.append(f"State: {state}.")
            lines += [f"{stale_words(each, self.context.look)}." for each in old.values()]
            lines.append(f"Identifier: {row.identifier}.")
            if stages:
                moving.append(f"Reached: {STAGE_WORDS.get(stages[-1], stages[-1])}.")
            record = record_of(directory)
            if record is not None and record.threads is not None and "solve" in stages:
                moving.append(f"Threads: {record.threads}.")
            found, said_none = _convergence(self.model, row)
            moving.append(found.headline if found is not None else said_none)
        actions = [self._run_action()]
        if row is not None and row.entry is not None and not row.entry.ended:
            actions.append(Action(id="cancel", label="Cancel run"))
        shown = _show_result(self.model, row)
        if shown is not None:
            actions.append(shown)
        notes = [
            FormNote(
                id="picked",
                tone="warning" if old else "info",
                title=title,
                lines=lines,
                actions=links,
            )
        ]
        if moving:
            notes.append(FormNote(id="progress", tone="info", lines=moving, quiet=True))
        fields, diff = self._diff(row)
        return [
            FormSection(title="Picked run", notes=notes, fields=fields, actions=[*actions, diff])
        ]

    # The second run of *Differences*, and what brings that view forward.
    def _diff(self, row: Listed | None) -> tuple[list[FormField], Action]:
        side, model = self.side, self.model
        names = side.comparable(model, side.rows(model))
        chosen = side.other(model, names)
        held: str | None = None
        if row is None or row.key not in names:
            held = "The picked run has no record."
        elif len(names) == 1:
            held = NO_SECOND
        box = FormField(
            id=DIFF_WITH,
            label="Diff with",
            kind="choice",
            value=chosen,
            choices=[
                Choice(value=key, label=name)
                for key, (name, _) in names.items()
                if row is None or key != row.key
            ],
            search=True,
            resets=chosen is not None,
            help="A second run or sweep point to compare the picked one with.",
            held=held,
        )
        action = Action(
            id="diff",
            label="Diff two runs",
            command=f"{NAME}:show-differences",
            args={"study": model.name},
            held=held or (None if chosen is not None else "Choose a run under Diff with."),
        )
        return [box], action

    # What is said of an entry that holds no record, and the link to what refused it.
    def _ended_without(self, row: Listed, entry: Entry) -> tuple[list[str], list[Action]]:
        refusal = None if entry.run is None else entry.run.refusal
        if entry.word == "blocked" and refusal is not None:
            cause = blocked_by(self.model, refusal, self.context.look)
            return [cause.reason], to_field(cause)
        if not entry.ended:
            return [], []
        if entry.status == "failed":
            return ["The run wrote no record. The log says why."], []
        if row.point:
            return ["The point's record is not in the sweep's folder."], []
        return ["The run's record is not among the study's runs."], []

    def _picked_sweep(self, sweep: ListedSweep) -> FormSection:
        folder = self.model.project.root / SWEEPS_FOLDER / sweep.folder
        if sweep.refusal is not None:
            lines = [plain(sweep.refusal, self.context.look)]
            actions = []
        else:
            lines = [f"{_points(len(sweep.points))}: {sweep.counts}."]
            collected = (folder / DATASET_FILENAME).is_file()
            lines.append(f"Dataset: {'collected' if collected else 'not collected yet'}.")
            actions = _sweep_actions(sweep)
        lines.append(f"Folder: {SWEEPS_FOLDER}/{sweep.folder}.")
        title = sweep.named(axis_paths(self.model))
        return FormSection(
            title="Picked sweep",
            notes=[
                FormNote(id="picked", tone="info", title=title, lines=[]),
                FormNote(id="progress", tone="info", lines=lines, quiet=True),
            ],
            actions=[self._run_action(), *actions],
        )


def _to_axis(study: str) -> Action:
    # The button to the choice that adds the sweep's axis.
    return to_box(f"{NAME}/{study}", ADD_AXIS, f"{NAME}:sweep", "Add an axis")


def _linked_line(axis: Axis) -> str:
    said = "not read" if axis.unread else _points(len(axis.points()))
    return f"Points of {Path(str(axis.csv)).name}: {said}"


# The row of a linked CSV: its name, where it lies, and what it holds or why it is not read.
def _linked_row(linked: LinkedCsv, names: Mapping[str, str], look: Look) -> TableRow:
    if linked.refusal is None:
        columns = listed_words(names.get(path, path) for path in linked.columns)
        said = f"{_points(linked.count)}, each setting {columns}."
    else:
        # A column is headed by its case path, which the file is corrected by.
        said = typeset(uncited(linked.refusal, look))
    return TableRow(
        id="axis-0",
        label=Path(linked.file).name,
        lines=[f"Linked: {linked.file}", said],
        actions=[Action(id="remove-axis:0", label="Remove axis", icon="remove")],
    )


def _values(axis: Axis) -> list[object]:
    return [point[str(axis.path)] for point in axis.points()]


def _values_field(index: int, row: AxisRow, label: str, symbol: str) -> FormField:
    return FormField(
        id=f"{AXIS}{index}",
        label=label,
        kind="text",
        value=", ".join(_boxed(each) for each in row.values),
        unit=symbol or None,
        keeps_unit=keeps_unit(row.path),
        lists=True,
        help="Values separated by commas.",
    )


def _points(count: int) -> str:
    return f"{count} point{'' if count == 1 else 's'}"


# What a sweep's cancelling stops: ``12 waiting points are dropped and 2 running ones stopped.``
def _stops(waiting: int, running: int) -> str:
    dropped = f"{waiting} waiting point{' is' if waiting == 1 else 's are'} dropped"
    if not running:
        return f"{dropped}."
    if not waiting:
        return f"{running} running point{' is' if running == 1 else 's are'} stopped."
    return f"{dropped} and {running} running one{'' if running == 1 else 's'} stopped."


# What a picked sweep offers: its live points stopped, those that broke run again, and the rest run.
def _sweep_actions(sweep: ListedSweep) -> list[Action]:
    words = [point.word for point in sweep.points]
    waiting, running = words.count("waiting"), words.count("running")
    actions = []
    if waiting or running:
        actions.append(
            Action(
                id=f"cancel-sweep:{sweep.folder}",
                label="Cancel sweep\N{HORIZONTAL ELLIPSIS}",
                confirm=f"Cancel this sweep? {_stops(waiting, running)} "
                "Solved points keep their results.",
            )
        )
    for verb, label, states, none in (
        ("retry-failed", "Retry failed", FAILED, NONE_FAILED),
        ("run-rest", "Run the rest", LEFT, NONE_LEFT),
    ):
        count = sum(word in states for word in words)
        actions.append(
            Action(
                id=f"{verb}:{sweep.folder}",
                label=f"{label} ({_points(count)})" if count else label,
                held=None if count else none,
            )
        )
    return actions


# Two runs as short as they are still told apart: ``Run 2`` and ``Point 1 of 5``, and two points of
# one number by their sweeps' times too.
def _heads(first: str, second: str) -> tuple[str, str]:
    def parted(name: str) -> tuple[str, str]:
        start, _, last = name.rpartition(", ")
        if name.startswith("Run "):
            return start, last
        return f"{last[0].upper()}{last[1:]}", start.rpartition(", ")[2]

    (one, at), (two, then) = parted(first), parted(second)
    return (one, two) if one != two else (f"{one}, {at}", f"{two}, {then}")


# How far an entry's run has come, which changes at each Newton step.
def _moving(entry: Entry) -> list[str]:
    if entry.run is None:
        return []
    progress = entry.run.progress_line()
    lines = [f"Reached: {progress}."] if progress else []
    return [*lines, entry.run.convergence.headline] if entry.run.convergence.bands else lines


def _show_result(model: StudyModel, row: Listed | None) -> Action | None:
    # A run that recorded its quantities is shown in Analysis as the shown run.
    record = None if row is None or row.record is None else record_of(row.record)
    if row is None or row.record is None or record is None or not record.quantities:
        return None
    root = model.project.root
    folder = row.record.relative_to(root) if row.record.is_relative_to(root) else row.record
    return Action(
        id="show-result",
        label="Show result",
        command="analysis:show-run",
        args={"run": folder.as_posix()},
    )


def _scalar(value: object) -> float | int | str | bool | None:
    return value if isinstance(value, float | int | str | bool) else None


# A field of a case path's kind: a choice of its words, a toggle, a number or a text.
def _field(  # noqa: PLR0913 - a field's parts, each a keyword of its own
    id: str,
    label: str,
    value: object,
    *,
    path: str | None = None,
    unit: str = "",
    default: object = None,
    changed: Literal["value", "override"] | None = None,
    hint: str | None = None,
    resets: bool = False,
) -> FormField:
    at = path or id
    words = _words_at(at)
    if words:
        kind: Literal["number", "text", "choice", "toggle"] = "choice"
    elif isinstance(value, bool) or isinstance(default, bool):
        kind = "toggle"
    elif (isinstance(value, int | float) or isinstance(default, int | float)) and not isinstance(
        value, str
    ):
        kind = "number"
    else:
        kind = "text"
    shown: float | int | str | bool | None
    if value is None:
        shown = None
    elif kind == "choice":
        shown = str(value)
    elif kind in ("number", "toggle") and isinstance(value, float | int | bool):
        shown = value
    else:
        shown = _boxed(value)
    return FormField(
        id=id,
        label=label,
        kind=kind,
        value=shown,
        unit=unit or (FIELDS[at].unit if at in FIELDS else "") or path_symbol(at) or None,
        keeps_unit=keeps_unit(at),
        choices=[Choice(value=word, label=word) for word in words] if words else None,
        default=_scalar(default),
        changed=changed,
        hint=hint,
        resets=resets,
    )
