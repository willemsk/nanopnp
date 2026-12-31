"""The project map: a column a study, a row a stage from molecular model to results (WB-138)."""

from __future__ import annotations

from collections.abc import Callable, Iterator, Mapping, Sequence
from dataclasses import dataclass
from itertools import groupby
from typing import TYPE_CHECKING, Any, Literal, cast

from pydantic import BaseModel, ConfigDict

from nanopnp.api.project import own_outline
from nanopnp.core.paths import without_root
from nanopnp.gui.web.builds import REFUSED
from nanopnp.gui.web.fields import output_label, plain
from nanopnp.gui.web.library import what_it_is
from nanopnp.gui.web.meso import DRAWS_OWN_PORE
from nanopnp.gui.web.screens import SUITES
from nanopnp.gui.web.tree import NamedModel, StudyRow, TreeView, headline
from nanopnp.io.models import MODEL_KINDS, ModelKind, read_model_file

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.project import Project
    from nanopnp.api.project.models import BuiltOn
    from nanopnp.gui.web.look import Look

__all__ = [
    "CHARGE_MAP",
    "STAGES",
    "MapBefore",
    "MapCell",
    "MapColumn",
    "MapStage",
    "MapTool",
    "ProjectMap",
    "States",
]

CHARGE_MAP = "meso:charge"
"""The tool over a study's pair of models, the study's own row and cell of *Charge map*."""

STAGES: Mapping[str, str] = {
    "molecular": "Molecular model",
    "continuum": "Continuum model",
    "charge": "Charge map",
    "physics": "Physics model",
    "setup": "Setup",
    "runs": "Runs",
    "results": "Results",
}
"""The map's rows from the top, each with its title; three are the kinds of model."""

EDITORS: Mapping[ModelKind, tuple[str, ...]] = {
    "molecular": ("molecular",),
    "continuum": ("meso", "continuum"),
    "physics": ("physics",),
}
"""The suites that edit each kind of model, in the bar's order."""

States = Mapping[str, Mapping[str, Mapping[str, Any]]]
"""Each tool's state and its word, by item, then by the tool's id, as the suites' reads give it."""


class _Part(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class MapStage(_Part):
    """A row of the map: its id and its title."""

    id: str
    title: str


class MapColumn(_Part):
    """A study: its newest finished run's current as text, None for none, and what that is."""

    study: str
    headline: str | None
    tip: str


class MapTool(_Part):
    """A part a cell opens: a tool under an item, or a field of the item; and the tool's state."""

    title: str
    item: str
    tool: str = ""
    field: str = ""
    state: str = "none"
    word: str = ""
    tip: str = ""


class MapBefore(_Part):
    """What a study's run will do, said before it starts.

    Parameters
    ----------
    verdict
        Whether the study can run, or why it cannot.
    link
        The field to change where a check refuses the study.
    lines
        The stages built and reused, their time, the outputs and the threads, each under its name.
    own
        The values the study sets itself, each a link to its field.
    physics
        The physics the run solves, each value and each correction under its name.
    """

    title: str
    verdict: str
    tone: Literal["ok", "error"]
    link: MapTool | None = None
    lines: tuple[tuple[str, str], ...] = ()
    own: tuple[MapTool, ...] = ()
    physics: tuple[tuple[str, str], ...] = ()


class MapCell(_Part):
    """What one stage of a study, or of ``span`` neighbouring studies from column ``first``, holds.

    Parameters
    ----------
    item
        The model's or the study's item; None for a model the project does not hold.
    line
        What it is, in a line.
    state, word, tip
        The state of the stage's one tool, its word, and what its tooltip says beside it, as what
        makes a run out of date or blocks it; ``none`` for a model that loads, whose tools differ.
    link
        How many studies use a model that studies apart share; None for any other.
    question
        What a press asks first, where it would pair the study's two models anew.
    held
        Why *Run* cannot start a study with no run; empty where it can.
    change
        The kind of model *Change…* offers others of; empty where the cell holds none.
    downstream
        The cells an edit of the model reaches, by id.
    """

    id: str
    stage: str
    first: int
    span: int = 1
    item: str | None
    title: str
    line: str = ""
    state: str = "none"
    word: str = ""
    tip: str = ""
    link: int | None = None
    fork: bool = False
    tools: tuple[MapTool, ...] = ()
    question: str = ""
    held: str = ""
    change: str = ""
    downstream: tuple[str, ...] = ()


@dataclass(frozen=True)
class ProjectMap:
    """The map of a project, or of one study of it: its columns and its cells.

    Parameters
    ----------
    tree
        The project by study, whole.
    states
        Each tool's state, by item, as the suites' reads give it.
    questions
        What a press of a study's *Charge map* asks first, by study.
    held
        Why *Run* cannot start a study, by study; none for one it can.
    stale
        How many of a study's own runs are out of date, by study.
    study
        The one study whose column is drawn; every study's where empty.
    """

    project: Project
    tree: TreeView
    states: States
    questions: Mapping[str, str]
    held: Mapping[str, str]
    stale: Mapping[str, int]
    look: Look
    study: str = ""

    @property
    def studies(self) -> tuple[StudyRow, ...]:
        """The studies drawn, in the project's order."""
        return tuple(each for each in self.tree.studies if self.study in ("", each.name))

    def columns(self) -> tuple[MapColumn, ...]:
        """Return a column for each study drawn."""
        found = []
        for study in self.studies:
            try:
                text, tip = headline(self.project, study.name, self.look)
            except REFUSED:
                text, tip = None, "The study's runs cannot be read."
            found.append(MapColumn(study=study.name, headline=text, tip=tip))
        return tuple(found)

    def cells(self) -> tuple[MapCell, ...]:
        """Return every cell, by stage from the top, each with the cells it reaches."""
        found = tuple(
            cell
            for stage in STAGES
            for cell in (self._models(stage) if stage in MODEL_KINDS else self._own(stage))
        )
        reached = {cell.id: self._downstream(cell, found) for cell in found}
        return tuple(cell.model_copy(update={"downstream": reached[cell.id]}) for cell in found)

    # -- a model's cells -------------------------------------------------------------------

    def _models(self, kind: ModelKind) -> Iterator[MapCell]:
        # A model neighbouring studies name is one cell over their columns; a file outside the
        # project, which the map does not compare, is a cell under each.
        named = [study.models.get(str(kind)) for study in self.studies]
        keys = [
            f"outside {at}" if model is None or model.item is None else model.item
            for at, model in enumerate(named)
        ]
        first = 0
        for _, same in groupby(keys):
            span = len(list(same))
            yield self._model(kind, named[first], first, span)
            first += span

    def _model(self, kind: ModelKind, model: NamedModel | None, first: int, span: int) -> MapCell:
        id_ = f"{kind}@{self.studies[first].name}"
        if model is None or model.item is None:
            # A study whose file names no model at all is not read, and takes no other model.
            unread = not self.studies[first].models
            return MapCell(
                id=id_,
                stage=str(kind),
                first=first,
                item=None,
                title=model.name if model is not None else "not read" if unread else "none",
                line="" if model is None else "a file outside the project",
                change="" if unread else str(kind),
            )
        try:
            line = what_it_is(self.project, kind, self.project.path(kind, model.name), self.look)
            state, word, tip = "none", "", ""
        except REFUSED as error:
            line, state, word = "", "blocked", "cannot be loaded"
            tip = plain(without_root(str(error), self.project.root), self.look)
        apart = self._naming(model.item)
        return MapCell(
            id=id_,
            stage=str(kind),
            first=first,
            span=span,
            item=model.item,
            title=model.name,
            line=line,
            state=state,
            word=word,
            tip=tip,
            link=None if apart <= span else model.users or apart,
            fork=model.fork,
            tools=tuple(
                self._tool(tool.title, model.item, f"{suite.id}:{tool.id}")
                for suite in SUITES
                if suite.id in EDITORS[kind]
                for tool in suite.tools
                if f"{suite.id}:{tool.id}" != CHARGE_MAP
            ),
            change=str(kind),
        )

    def _naming(self, item: str) -> int:
        """Return how many studies of the project, drawn or not, name a model themselves."""
        return sum(
            any(model.item == item for model in study.models.values())
            for study in self.tree.studies
        )

    def _tool(self, title: str, item: str, tool: str) -> MapTool:
        held = self.states.get(item, {}).get(tool, {})
        return MapTool(
            title=title,
            item=item,
            tool=tool,
            state=str(held.get("state", "none")),
            word=str(held.get("word", "")),
            tip=str(held.get("tip", "")),
        )

    # -- a study's own cells ---------------------------------------------------------------

    def _own(self, stage: str) -> Iterator[MapCell]:
        for first, study in enumerate(self.studies):
            item = f"study/{study.name}"
            tools, line, question = _OWN[stage](self, study, item)
            alone = tools[0] if stage in ("charge", "runs") and tools else None
            yield MapCell(
                id=f"{stage}@{study.name}",
                stage=stage,
                first=first,
                item=item,
                title=STAGES[stage],
                line=line,
                state="none" if alone is None else alone.state,
                word="" if alone is None else alone.word,
                tip="" if alone is None else alone.tip,
                tools=tools,
                question=question,
                held=self.held.get(study.name, "") if stage == "runs" else "",
            )

    def _charge(self, study: StudyRow, item: str) -> tuple[tuple[MapTool, ...], str, str]:
        continuum = study.models.get("continuum")
        if continuum is None or continuum.item is None:
            setup = MapTool(title="Charge map", item=item, tool="study:setup")
            return (setup,), "no continuum model of the project", ""
        question = self.questions.get(study.name, "")
        if question:
            # The tool's state is of the map over the model's own pairing, not of the study's.
            tool = MapTool(title="Charge map", item=continuum.item, tool=CHARGE_MAP)
            return (tool,), f"on {continuum.name}, paired with another model", question
        tool = self._tool("Charge map", continuum.item, CHARGE_MAP)
        return (tool,), f"on {continuum.name}", ""

    def _setup(self, study: StudyRow, item: str) -> tuple[tuple[MapTool, ...], str, str]:
        try:
            outputs = list(self.project.studies.case(study.name).outputs)
        except REFUSED:
            outputs = []
        return (
            (
                self._tool("Study setup", item, "study:setup"),
                self._tool("Sweep", item, "study:sweep"),
                MapTool(title="Solve", item=item, field="numerics.continuation"),
                *(
                    MapTool(title=output_label(each), item=item, field="outputs")
                    for each in outputs
                ),
            ),
            "",
            "",
        )

    def _runs(self, study: StudyRow, item: str) -> tuple[tuple[MapTool, ...], str, str]:
        # Of the runs the line counts, which leaves out a sweep's points.
        stale = self.stale.get(study.name, 0)
        line = f"{study.runs} {'run' if study.runs == 1 else 'runs'}" if study.runs else ""
        line += f", {stale} out of date" if line and stale else ""
        return (self._tool("Runs", item, "study:runs"),), line, ""

    def _results(self, study: StudyRow, item: str) -> tuple[tuple[MapTool, ...], str, str]:
        del item  # Analysis' tree holds the results of every study
        return (), "" if study.runs else "none yet", ""

    # -- what an edit reaches ----------------------------------------------------------------

    def _downstream(self, cell: MapCell, found: Sequence[MapCell]) -> tuple[str, ...]:
        """Return the cells an edit of a model's cell reaches, by id, in the cells' order.

        They are the forks that follow the model, the continuum models built on a molecular one,
        and the cells of its studies: *Setup*, *Runs* and *Results*, and *Charge map* but for a
        molecular model under a continuum model that takes no molecule's charge.
        """
        if cell.item is None or cell.stage not in MODEL_KINDS:
            return ()
        kind, _, name = cell.item.partition("/")
        forks = {
            f"{kind}/{fork}"
            for fork in self.project.items(cast("ModelKind", kind))
            if (on := self._built_on(cast("ModelKind", kind), fork)) is not None
            and on.source == name
        }
        built = {
            f"continuum/{each}"
            for each in (self.project.items("continuum") if kind == "molecular" else ())
            if (on := self._built_on("continuum", each)) is not None and on.molecular == name
        }
        edited = {cell.item, *forks}
        reaches = {"setup", "runs", "results", *(("charge",) if kind == "continuum" else ())}
        own: set[str] = set()
        for study in self.studies:
            if edited.isdisjoint(model.item for model in study.models.values()):
                continue
            stages = reaches | (
                {"charge"} if kind == "molecular" and self._deposits(study) else set()
            )
            own |= {f"{stage}@{study.name}" for stage in stages}
        return tuple(
            each.id
            for each in found
            if each.id in own or (each.stage in MODEL_KINDS and each.item in forks | built)
        )

    def _built_on(self, kind: ModelKind, name: str) -> BuiltOn | None:
        """Return what a model is built on, None where its file does not load."""
        try:
            return self.project.models.built_on(kind, name)
        except REFUSED:
            return None

    def _deposits(self, study: StudyRow) -> bool:
        """Return whether a study's continuum model takes its molecular model's charge."""
        model = study.models.get("continuum")
        if model is None or model.item is None:
            return False
        try:
            body = read_model_file("continuum", self.project.path("continuum", model.name)).body
        except REFUSED:
            return True
        return own_outline(body) not in DRAWS_OWN_PORE


_OWN: Mapping[str, Callable[[ProjectMap, StudyRow, str], tuple[tuple[MapTool, ...], str, str]]] = {
    "charge": ProjectMap._charge,
    "setup": ProjectMap._setup,
    "runs": ProjectMap._runs,
    "results": ProjectMap._results,
}
"""What a study's own stage holds: its tools, its line and what a press asks first."""
