"""The reads: Study's tools, their states and forms, and its views."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from contextlib import ExitStack
from dataclasses import replace
from typing import TYPE_CHECKING, Any, cast

from pydantic import BaseModel, ConfigDict

from nanopnp.api.results import RunData
from nanopnp.core.errors import InvalidValueError, NanopnpError
from nanopnp.core.errors import listed as listed_words
from nanopnp.core.paths import without_root
from nanopnp.core.plugins import WORKBENCH_PLUGINS
from nanopnp.gui.convergence import ConvergenceModel
from nanopnp.gui.web.blocked import SETUP_TOOL, Blocked, study_blocked
from nanopnp.gui.web.builds import REFUSED
from nanopnp.gui.web.fields import label_of, output_label, plain
from nanopnp.gui.web.manifests import GROUP_TITLES, difference_rows, manifest_rows
from nanopnp.gui.web.map import (
    EDITORS,
    STAGES,
    MapBefore,
    MapCell,
    MapColumn,
    MapStage,
    MapTool,
    ProjectMap,
)
from nanopnp.gui.web.runs import RUNG_COLUMNS, convergence_chart, rung_rows
from nanopnp.gui.web.study import (
    Listed,
    ListedSweep,
    Planned,
    StudyModel,
    axis_paths,
    case_rows,
    listed,
    listed_runs,
    number_held,
    pair_question,
    point_rows,
    point_states,
    point_values,
    preflight,
    record_of,
)
from nanopnp.gui.web.tree import project_tree
from nanopnp.gui.workbench import scenes
from nanopnp.gui.workbench.forms import Action, ServedForm, ToolState
from nanopnp.gui.workbench.outdated import stale_words
from nanopnp.gui.workbench.suites.served import (
    item_states,
    to_blocked,
    to_box,
    to_run,
    to_study,
    to_tool,
    tool_entries,
)
from nanopnp.gui.workbench.suites.study.form import _Form
from nanopnp.gui.workbench.suites.study.read import _StudyRead
from nanopnp.gui.workbench.suites.study.words import (
    BEFORE,
    CHECKING,
    DIFF_WITH,
    FORECASTING,
    LIST_TOPICS,
    MAP_TOPICS,
    NAME,
    NO_CASE,
    NO_MANIFEST,
    NO_RUN,
    NO_SECOND,
    NO_SWEEP,
    ONE_ALONE,
    PACE_MS,
    PICK_POINT,
    PICK_TOPICS,
    PLAN_TOPIC,
    RUN_COLUMNS,
    RUN_TOPICS,
    SCENE_TOPICS,
    STATE_COLUMN,
    WAVE_NOTE,
    _convergence,
    _ended,
    _ended_without,
    _heads,
    _none_unrun,
    _own_words,
    _physics_lines,
    _plain_value,
    _run_row,
    _stage_words,
    _suite_tools,
    _sweep_row,
    _time_line,
    _to_axis,
    _tool,
    run_state,
    study_label,
)
from nanopnp.io.manifest import DEVIATIONS_GROUP

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.project import Preflight, Project
    from nanopnp.gui.web.map import States
    from nanopnp.gui.web.tree import StudyRow, TreeView
    from nanopnp.gui.workbench.interface import Context
    from nanopnp.gui.workbench.opened import Opened
    from nanopnp.io.models import ModelKind


class MapScene(BaseModel):
    """The project map's scene: its rows, a column a study, the cells, and where to write.

    Parameters
    ----------
    before
        What the run of the one study drawn will do; None on the map of every study.
    unrun
        How many studies *Run remaining* would start.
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


class _StudyShown:
    def __init__(self, opened: Opened, read: _StudyRead) -> None:
        self.opened = opened
        self._read = read

    def tools(self, context: Context) -> object:
        """Return Study's tools in their order, each with its title, case paths and topics."""
        # Sweep's form says how many points run at once, which is a setting.
        of_sweep = {"sweep": (PLAN_TOPIC, "frame:settings")}
        return tool_entries(NAME, _suite_tools(), LIST_TOPICS, of_sweep)

    def pane(self, context: Context, item: str, tool: str) -> object:
        """Return the form of ``tool`` for the study ``item``."""
        found = _tool(tool)
        model = self._read.model(context, item)
        with model.keyed_once():
            sections = _Form(self._read, context, model, found).sections()
        return ServedForm(sections=sections).shown_in(context.look).model_dump(mode="json")

    def states(self, context: Context, item: str = "") -> object:
        """Return each tool's state for ``item``, or with no item each study's, by item."""
        return item_states(context, NAME, item, lambda each: self._states(context, each))

    def _states(self, context: Context, item: str) -> object:
        model = self._read.model(context, item)
        with model.keyed_once():
            rows = listed_runs(model, self.opened.bench.queue)[:1]
            stale = self._read.stale(model, rows)
            state, word = run_state(rows[0] if rows else None, stale)
            tip = None
            if state == "stale":
                tip = stale_words(stale[rows[0].key], context.look)
            elif (
                # A run that the user stopped has no reason to give.
                (state, word) in (("blocked", "blocked"), ("blocked", "failed"))
                and rows[0].record is None
                and rows[0].entry is not None
            ):
                lines, _ = _ended_without(model, rows[0], rows[0].entry, context.look)
                tip = " ".join(lines)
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
        model = self._read.model(context, study)
        whole = self._read.held(model).whole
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
        only = self._read.model(context, study).name if study else ""
        tree = project_tree(project, frozenset())
        shown = [each for each in tree.studies if only in ("", each.name)]
        read = {each.name: self._read.model(context, each.name) for each in shown}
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
        """Return the studies of ``unrun`` *Run remaining* starts.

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
                ("Builds", _stage_words(found.builds, "Nothing. All stages are stored.")),
                ("Reuses", _stage_words(found.reuses, "nothing")),
                *_time_line(context.look, found),
                ("Outputs", listed_words(output_label(each) for each in found.outputs)),
                ("Threads", str(self._read._threads())),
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
        model = self._read.model(context, study)
        queue = self.opened.bench.queue
        topics = (*SCENE_TOPICS, PLAN_TOPIC)
        with model.keyed_once():
            found = self._read.planned(model)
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
            values = point_values(model, found, context.look)
        notes = [CHECKING] if found.checking else [FORECASTING] if found.forecasting else []
        if any(point.wave for point in found.points):
            notes.append(WAVE_NOTE)
        plan = found.plan
        if plan is not None and plan.rectification:
            notes.append(
                "Rectification compares points in pairs of opposite bias. Pairs: "
                f"{len(plan.pairs)}."
            )
        return scenes.table("Points", head, rows, values=values, notes=notes, topics=topics)

    # The button of a sweep with no point: to the axis it lacks, else to the form that says why
    # it is refused, where no axis can be added.
    def _to_points(self, model: StudyModel, found: Planned) -> Action:
        rows = self._read._rows(model)
        if found.refusal is None and rows is not None and rows.linked is None:
            return _to_axis(model.name)
        return to_tool(f"{NAME}/{model.name}", f"{NAME}:sweep")

    def runs(self, context: Context, study: str, **_view: str) -> object:
        """Return *Runs*: each run of the study once, the newest first, the picked one marked.

        A row per sweep follows, its state the count of its points by state, and under it, where it
        is open, a row per point. A run that is out of date says so, and its tooltip why.
        """
        model = self._read.model(context, study)
        look = context.look
        opened = self._read.held(model).opened
        with model.keyed_once():
            found = self._read.rows(model)
            picked = self._read.picked(model, found)
            points = [p for sweep in found.sweeps if sweep.folder in opened for p in sweep.points]
            stale = self._read.stale(model, [*found.runs, *points])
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
        model = self._read.model(context, study)
        with model.keyed_once():
            run = self._read.picked(model)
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
        """Return *Continuation steps*: a row a step of the picked run, its test and its damping.

        A rung's note is said under the table, once for the rungs that share it.
        """
        model = self._read.model(context, study)
        with model.keyed_once():
            found, said = _convergence(model, self._read.picked(model))
        rows = [] if found is None else rung_rows(found)
        shown = [column for column in RUNG_COLUMNS if column["field"] != "note"]
        noted: dict[str, list[str]] = {}
        for row in rows:
            if row["note"]:
                noted.setdefault(row["note"], []).append(row["number"])
        notes = [
            f"Continuation step{'' if len(numbers) == 1 else 's'} {listed_words(numbers)}: "
            f"{note.rstrip('.')}."
            for note, numbers in noted.items()
        ]
        return scenes.table(
            "Continuation steps",
            tuple(column["label"] for column in shown),
            [[row[column["field"]] for column in shown] for row in rows],
            values=[
                [
                    number_held(row[column["field"]]) if column["align"] == "right" else None
                    for column in shown
                ]
                for row in rows
            ],
            notes=notes
            if rows
            else [said if found is None else ("The run has not reported a continuation step yet.")],
            topics=RUN_TOPICS,
            pace_ms=PACE_MS,
            leads_to=to_run(model.project, study),
        )

    def manifest(self, context: Context, study: str, **_view: str) -> object:
        """Return *Manifest*: a row per value of the picked run's manifest, under its group.

        The switches away from the validated default come first.
        """
        model = self._read.model(context, study)
        root = model.project.root
        rows: list[tuple[str, str, str]] = []
        said = ""
        with model.keyed_once():
            run = self._read.picked(model)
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
                said = "The run's manifest cannot be read."
        notes = [said] if said else []
        if rows and rows[0][0] != GROUP_TITLES[DEVIATIONS_GROUP]:
            notes.append("Every switch has its validated default.")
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
        model = self._read.model(context, study)
        root = model.project.root
        heads = ("One run", "The other")
        with model.keyed_once():
            found = self._read.rows(model)
            first = self._read.picked(model, found)
            names = self._read.comparable(model, found)
        second = self._read.other(model, names)
        rows: list[tuple[str, str, str, str]] = []
        tips: list[str | None] = []
        notes: list[str] = []
        waits = None
        if not isinstance(first, Listed) or first.key not in names:
            notes.append("Select a run that has a record in Runs.")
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
                rows, tips, alone = difference_rows(context.look, pair[0], pair[1], root)
            except (NanopnpError, OSError, ValueError) as error:
                notes.append(f"The two runs cannot be compared: {plain(str(error), context.look)}")
            else:
                notes += [] if rows else ["The two runs do not differ."]
                notes += [ONE_ALONE] if alone else []
        return scenes.table(
            "Differences",
            ("Value", *heads),
            [cells for _, *cells in rows],
            groups=[title for title, *_ in rows],
            tips=tips or None,
            notes=[without_root(each, root) for each in notes],
            topics=PICK_TOPICS,
            filter=True,
            pace_ms=PACE_MS,
            fit=True,
            leads_to=waits,
        )
