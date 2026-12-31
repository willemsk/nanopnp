"""Analysis's writes: what a node's action, a form or a map changes in the results."""

from __future__ import annotations

import contextlib
import functools
import tempfile
from collections.abc import Callable
from pathlib import Path
from typing import TYPE_CHECKING, cast

from pydantic import ValidationError

from nanopnp.agent.named import held_folder
from nanopnp.api.project.results import SHOWN
from nanopnp.core.errors import InvalidValueError, NanopnpError, UnknownNameError
from nanopnp.gui.web.analysis import AnalysisModel, recorded_name
from nanopnp.gui.web.runs import queue_rebuild
from nanopnp.gui.workbench.interface import Look, Upload
from nanopnp.gui.workbench.suites.analysis.read import _AnalysisRead
from nanopnp.gui.workbench.suites.analysis.sets import (
    TWO_ENDS,
    _cut_at,
    _cut_checked,
    _set_data,
    _set_definition,
    _set_group,
    _set_mark,
    _set_quantities,
    _set_said,
)
from nanopnp.gui.workbench.suites.analysis.tree import SCRUB_TOPIC, TOPIC
from nanopnp.gui.workbench.suites.analysis.words import (
    MEASURED,
    NAME,
    _entry,
    _finite,
    _free,
    _gone,
    _kind_word,
    _noun,
    _parts,
    _plot_group,
    _relative,
    _said,
    _selected,
    _validated,
    node_id,
)
from nanopnp.gui.workbench.suites.served import project_of, refused
from nanopnp.io.case import said
from nanopnp.io.results import (
    DATASET_KEYS,
    Column,
    ComparisonNode,
    Cut,
    DataNode,
    DatasetNode,
    ErrorColumn,
    GlobalGroup,
    LineGroup,
    MapGroup,
    MapView,
    PlotGroup,
    Probe,
    ResultsFile,
    RevolutionNode,
    RunNode,
    SectionGroup,
    SetNode,
    SweepNode,
)
from nanopnp.io.runs import held_record
from nanopnp.io.variables import Variable

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.project import Project
    from nanopnp.gui.workbench.interface import Context
    from nanopnp.gui.workbench.opened import Opened
    from nanopnp.gui.workbench.suites.analysis.side import AnalysisSide


def _results_held[F: Callable[..., object]](write: F) -> F:
    # A write reads the results, changes them and writes them: what another program changes
    # comes before its read or after its write, never between. Slow work, as writing a run's
    # fields file, stays outside: the other program's save is refused after a short wait.
    @functools.wraps(write)
    def held(
        self: _AnalysisWrites, context: Context, root: str, *args: object, **kwargs: object
    ) -> object:
        with project_of(context, root).results.changing():
            return write(self, context, root, *args, **kwargs)

    return cast(F, held)


class _AnalysisWrites:
    def __init__(self, opened: Opened, side: AnalysisSide, read: _AnalysisRead) -> None:
        self.opened = opened
        self._side = side
        self._read = read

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
                raise InvalidValueError("The project has no study yet. Create one in Study first.")
            return {"select": f"study/{studies[0]}", "tool": "study:runs", "suite": "study"}
        results = self._read.results(project, context.look)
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
            (each.study for each in self._read.runs(project, Look()) if each.folder == run), None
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
                raise InvalidValueError("The shown run cannot be deleted. Show another run first.")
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
            raise InvalidValueError(f"{key} is not a run. Only a run can be turned in 3D.")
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
                raise InvalidValueError(f"The entry {key} has no run yet. Run its study.")
            run = read[0]
        if action == "again":
            return self._solve_again(context, project, run)
        held = (str(project.root), str(run.resolve()))
        with self._side.lock:
            if held in self._side.unfolded:
                self._side.unfolded.discard(held)
            else:
                self._side.unfolded.add(held)
        return True

    def _runs_of(self, project: Project, look: Look, results: ResultsFile, key: str) -> object:
        # Study's Runs, with the study of the run a node names.
        kind, _, folder = key.partition("/")
        if kind == "run" and folder:
            study = self._study_of(project, project.root / folder)
        else:
            node = _entry(results, key)
            if not isinstance(node, RunNode):
                raise InvalidValueError(f"{self._read.entry_label(project, look, node)} is no run.")
            study = self._read._study_of_entry(project, results, node)
            if not study:
                raise InvalidValueError("There is no run yet. Run a study first.")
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
                raise InvalidValueError(f"The entry {key} has no run yet. Run its study.")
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
        runs = (_relative(project, shown[0]), _relative(project, other))
        return self._compared(context, project, results, runs)

    @_results_held
    def compare_runs(self, context: Context, root: str, first: object, second: object) -> object:
        """Select the comparison of two runs, by their folders in this order; add it where none is.

        A comparison that the results hold is selected with nothing written.
        """
        project = project_of(context, root)
        results = self._read.results(project, context.look)
        pair: list[str] = []
        for run in (first, second):
            if not isinstance(run, str) or not run:
                raise InvalidValueError("Compare two runs, each by its folder.")
            folder = held_folder(project, run)
            if held_record(folder) is None:
                raise InvalidValueError(f"{_relative(project, folder)} has no run record.")
            pair.append(_relative(project, folder))
        if pair[0] == pair[1]:
            raise InvalidValueError("This is the same run. Compare it with another run.")
        for node in results.data:
            if isinstance(node, ComparisonNode) and list(node.runs) == pair:
                return _selected("data", node.id)
        return self._compared(context, project, results, (pair[0], pair[1]))

    def _compared(
        self, context: Context, project: Project, results: ResultsFile, runs: tuple[str, str]
    ) -> object:
        made = ComparisonNode(
            id=_free("comparison-", [node.id for node in results.data]), runs=runs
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
                f"{self._read.entry_label(project, context.look, node)} is no set of runs."
            )
        if folder in node.runs:
            if len(node.runs) <= 2:
                raise InvalidValueError(
                    "A set needs at least two runs. Add another run before you remove this one."
                )
            runs = [run for run in node.runs if run != folder]
        else:
            if held_record(project.root / folder) is None:
                raise InvalidValueError(f"{folder} has no run record.")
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
        if action == "runs":
            held = _plot_group(results, ident)
            if isinstance(held, GlobalGroup):
                raise InvalidValueError("A plot against a swept value always shows several runs.")
            return self._runs_of(project, context.look, results, held.data)
        if action != "delete":
            raise InvalidValueError(f"A plot group has no action {action}.")
        kept = [group for group in results.plot_groups if group.id != ident]
        if len(kept) == len(results.plot_groups):
            raise InvalidValueError(f"The results have no plot group {ident}.")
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
        if action is not None and (action == "runs" or _noun(tool) not in ("quantities", "group")):
            return self.act(context, root, item, action)
        if field == "axis" and value == "points":
            # The cut's ends are read from the shown run's fields, whose file is written first.
            with contextlib.suppress(NanopnpError):
                project = project_of(context, root)
                for run in project.results.runs_of(SHOWN)[:1]:
                    self._read.fields(project, run)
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
        results = self._read.results(project, context.look)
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
        self._read._group(project, look, group, GlobalGroup)
        if part not in MEASURED:
            raise InvalidValueError(f"A measured file has no column setting {part}.")
        text = MEASURED[part] if reset or value is None else str(value).strip()
        if part == "y_key" and text not in DATASET_KEYS[1:]:
            raise InvalidValueError(
                f"A measured file's y is a current or a conductance, not {text or 'nothing'}."
            )
        if not text and part != "error_column":
            raise InvalidValueError("A column and its unit are both needed. Enter the missing one.")
        held = self._side.columns.setdefault((str(project.root), group), dict(MEASURED))
        held[part] = text
        return True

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
        found = self._read._group(project, context.look, group, GlobalGroup)
        held = self._read.measured(project, group)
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
            results = self._read.results(project, context.look)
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
        results = self._read.results(project, context.look)
        probes = list(results.probes)
        if id is None:
            made = Probe(id=_free("p", [p.id for p in probes]), r_nm=r, z_nm=z)
            probes.append(made)
            said = f"Probe {made.id} placed"
        else:
            at = next((k for k, p in enumerate(probes) if p.id == id), None)
            if at is None:
                raise InvalidValueError(f"The results have no probe {id}.")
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
        results = self._read.results(project, context.look)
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
                raise InvalidValueError(f"The results have no cut {id}.")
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
        results = self._read.results(project, context.look)
        cuts = list(results.cuts)
        at = next((k for k, c in enumerate(cuts) if c.id == cut), None)
        held = None if at is None else cuts[at].ends_nm
        if at is None or held is None:
            raise InvalidValueError(f"The results have no cut {cut} between two points.")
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
        results = self._read.results(project, context.look)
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
                raise InvalidValueError(f"{_relative(project, folder)} has no run record.")
            study = study or self._study_of(project, folder)
            shown = RunNode(id=SHOWN, study=study, run=_relative(project, folder))
            said = f"Shown run: {self._read.label_of(project, context.look, folder)}"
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
        return {
            **shown,
            "said": f"Shown run: {self._read.label_of(project, context.look, folder)}.",
        }

    def scrub(self, context: Context, root: str, group: str, point: int | str) -> object:
        """Move the point of its sweep a map group draws, counted from 0; no file changes.

        The point is held for the project's folder, and the maps read again on its topic.
        """
        project = project_of(context, root)
        found = self._read._group(project, context.look, group, MapGroup)
        with refused(project, context.look):
            node = _entry(self._read.results(project, context.look), found.data)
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
        self._side.scrubbed[(str(project.root), group)] = index
        context.changed(SCRUB_TOPIC)
        return {"point": index, "count": count}

    @_results_held
    def choose(self, context: Context, root: str, group: str, data: str) -> object:
        """Set the data entry a plot group draws, as its view's strip chooses it: one step.

        ``data`` is an entry's id, or a run or a sweep the file does not name, ``run/<folder>`` or
        ``sweep/<folder>``, which becomes an entry in the same step.
        """
        project = project_of(context, root)
        results = self._read.results(project, context.look)
        found = next((each for each in results.plot_groups if each.id == group), None)
        if found is None or isinstance(found, GlobalGroup):
            raise InvalidValueError(f"The results have no plot group {group} that draws one entry.")
        with refused(project, context.look):
            made, entry = self._entry_of(project, results, data)
            made = _set_group(
                context.look, project, made, f"{found.kind}/{group}", "data", entry, None
            )
        self._write(context, project, made, said=f"Plot group {group} changed")
        return True

    def _solve_again(self, context: Context, project: Project, run: Path) -> object:
        # The run's solve again, from its own record, where it was cleaned from the store.
        if AnalysisModel(project).state(run) != "removed":
            raise InvalidValueError(
                "The run's solve is still stored, so there is no need to solve it again."
            )
        study = self._read._listed_study(project, run) or None
        queue_rebuild(self.opened.bench.queue, project, run, study=study)
        context.changed("frame:queue")
        return True
