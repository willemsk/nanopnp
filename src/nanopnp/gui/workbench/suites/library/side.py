"""The Library's side of the workbench: its reads and writes, over the open project."""

from __future__ import annotations

import threading
from collections.abc import Iterable, Sequence
from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING, Any, cast

from nanopnp.core.errors import InvalidValueError, UnknownNameError
from nanopnp.core.paths import library_root
from nanopnp.gui.web.builds import REFUSED
from nanopnp.gui.web.fields import label_of
from nanopnp.gui.web.library import (
    KINDS,
    ListedModel,
    Listing,
    difference_row,
    equations_of,
    free_name,
    ladder_line,
    listing,
    model_file,
    split_model,
    steps_without_ladder,
    terms_of,
    words_apart,
)
from nanopnp.gui.web.tree import named_models
from nanopnp.gui.workbench import scenes
from nanopnp.gui.workbench.forms import (
    Action,
    Choice,
    FormField,
    FormSection,
    FormTable,
    ServedForm,
    TableRow,
)
from nanopnp.gui.workbench.held import (
    forget_folder,
    forget_project,
    making,
    move_model,
    refuse_busy,
)
from nanopnp.gui.workbench.suites.continuum import TOPIC as CONTINUUM
from nanopnp.gui.workbench.suites.library.words import (
    _SHOWN_VALUES,
    _TAKE,
    _TICK,
    BRANCHES,
    NAME,
    ONE,
    TOPIC,
    TOPICS,
    _and_more,
    _count,
    _counted,
    _held_study,
    _is_library,
    _kind,
    _library_section,
    _node_of,
    _open,
    _place,
    _said,
    _Shown,
    _source,
    _starts,
    _table_notes,
    _ticked_rows,
    _toggle,
    _unused_section,
    named_in,
    node_id,
)
from nanopnp.gui.workbench.suites.molecular import TOPIC as MOLECULAR
from nanopnp.gui.workbench.suites.physics import TOPIC as PHYSICS
from nanopnp.gui.workbench.suites.served import FILE_TOPICS, project_of, refused, to_study
from nanopnp.gui.workbench.suites.study import TOPIC as STUDY
from nanopnp.io.models import MODEL_KINDS, ModelKind
from nanopnp.io.project import PROJECT_FILENAME

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.project import Project
    from nanopnp.api.project.library import ModelSource
    from nanopnp.core.plugins import Handler
    from nanopnp.gui.workbench.interface import Context
    from nanopnp.gui.workbench.opened import Opened


TOPIC_OF: dict[ModelKind, str] = {
    "molecular": MOLECULAR,
    "continuum": CONTINUUM,
    "physics": PHYSICS,
}

SUITE_TITLES: dict[ModelKind, str] = {
    "molecular": "Molecular",
    "continuum": "Continuum",
    "physics": "Physics",
}
COLUMNS = ("Model", "Description", "Used by", "State", "Source")
OWN_LIBRARY = "This project is your own library. Other projects copy models from it."
OUTSIDE = "The study's model is a file outside the project, so its values are not compared."
LADDER_OFF = "Continuation stays off for this study."
_STUDY = "study"
_REPLACE = "replace"


class LibrarySide:
    """The Library's reads and writes, over the project the workbench has open.

    What a tab shows, its node, its picked model and its ticks, is held here by the tab and its
    project, and is no value of the project: a reload keeps it, and an undo leaves it.
    """

    def __init__(self, opened: Opened) -> None:
        self.opened = opened
        self._lock = threading.Lock()
        self._shown: dict[tuple[Path, str], _Shown] = {}
        for kind in MODEL_KINDS:
            opened.follows(kind, partial(self._moved, kind))
        opened.follows("study", self._study_moved)
        opened.forgets(self._forget)

    def _moved(self, kind: ModelKind, root: Path, name: str, new: str | None) -> None:
        # A tick names a model, ``<kind>/<name>``, or a row of its update, ``<kind>/<name>|<path>``.
        item, then = f"{kind}/{name}", None if new is None else f"{kind}/{new}"
        with self._lock:
            for (folder, _), shown in self._shown.items():
                if folder != root:
                    continue
                if shown.picked == f"project/{item}":
                    shown.picked = None if then is None else f"project/{then}"
                held = {each for each in shown.unticked if each.partition("|")[0] == item}
                shown.unticked = {
                    each for each in shown.unticked if each.partition("|")[0] not in (item, then)
                }
                if then is not None:
                    shown.unticked |= {f"{then}{each[len(item) :]}" for each in held}

    def _study_moved(self, root: Path, name: str, new: str | None) -> None:
        with self._lock:
            for (folder, _), shown in self._shown.items():
                if folder == root and shown.study == name:
                    shown.study = new

    def _forget(self, root: Path) -> None:
        with self._lock:
            forget_folder((self._shown,), root)

    # -- Reads -----------------------------------------------------------------------------

    def tree(self, context: Context) -> object:
        """Return the sources and the filters of the project's models, each with its count.

        ``shown`` is the node whose rows the tab's table shows; ``picked``, whether one is picked.
        """
        project = _open(context)
        held = self._of(context, project)
        found = listing(project, context.look)
        branches = []
        for branch, (title, nodes) in BRANCHES.items():
            branches.append(
                {
                    "id": branch,
                    "title": title,
                    "nodes": [
                        {
                            "id": node_id(node),
                            "label": label,
                            "icon": NAME,
                            "tool": f"{NAME}:models",
                            "count": _count(found, node),
                            **(
                                {"mark": "warning", "word": "cannot be loaded"}
                                if node in found.refusals
                                else {}
                            ),
                        }
                        for node, label in nodes.items()
                    ],
                }
            )
        return {
            "branches": branches,
            "empty": None,
            "shown": node_id(held.node),
            "picked": held.picked is not None,
        }

    def models(self, context: Context, item: str = "", **_view: str) -> object:
        """Return the table of the models of the node ``item``, or of the one the tab shows."""
        project = _open(context)
        found = listing(project, context.look)
        shown = self._of(context, project)
        node = _node_of(item) if item else shown.node
        rows = found.of(node)
        rows = tuple(each for kind in MODEL_KINDS for each in rows if each.model.kind == kind)
        title = next(nodes[node] for _, nodes in BRANCHES.values() if node in nodes)
        return scenes.table(
            title,
            COLUMNS,
            [[each.model.name, each.what, each.users, each.state, each.source] for each in rows],
            notes=_table_notes(found, node, bool(rows)),
            topics=TOPICS,
            keys=[each.key for each in rows],
            picked=[] if shown.picked is None else [shown.picked],
            filter=True,
            pick=f"{NAME}/pick",
            context={"root": str(project.root)},
            groups=[KINDS[each.model.kind] for each in rows],
            tips=[
                f"{each.model.name}, used by {', '.join(each.studies)}" if each.studies else None
                for each in rows
            ],
            leads_to=_starts(project, node),
        )

    def matrix(self, context: Context, **_view: str) -> object:
        """Return the studies across and the project's models down, by which study names which."""
        project = _open(context)
        studies = list(project.items("study"))
        named = {study: named_models(project, study) for study in studies}
        return {
            "topics": list(TOPICS),
            "root": str(project.root),
            "next": None if studies else to_study(project).model_dump(mode="json"),
            "studies": studies,
            "named": {
                study: {str(kind): model.name for kind, model in models.items()}
                for study, models in named.items()
            },
            "groups": [
                {
                    "kind": kind,
                    "title": title,
                    "one": ONE[kind],
                    "models": [
                        {
                            "name": name,
                            "item": f"{kind}/{name}",
                            "used": [
                                study
                                for study in studies
                                if kind in named[study]
                                and named[study][kind].item == f"{kind}/{name}"
                            ],
                        }
                        for name in project.items(kind)
                    ],
                }
                for kind, title in KINDS.items()
            ],
        }

    def choices(self, context: Context, study: str, kind: str, **_view: str) -> object:
        """Return what the chooser offers in place of a study's model of ``kind``."""
        project = _open(context)
        model_kind = _kind(kind)
        _held_study(project, study)
        found = listing(project, context.look, model_kind)
        named = named_models(project, study).get(model_kind)
        current = None if named is None or named.item is None else f"project/{named.item}"
        return {
            "topics": list(TOPICS),
            "root": str(project.root),
            "study": study,
            "kind": model_kind,
            "one": ONE[model_kind],
            "current": None
            if named is None
            else {"name": named.name, "key": current, "outside": named.item is None},
            "sources": [
                {
                    "id": source,
                    "title": title,
                    "count": len(found.of(source)),
                    "refusal": found.refusals.get(source),
                }
                for source, title in BRANCHES["sources"][1].items()
            ],
            "models": [
                {
                    "key": each.key,
                    "source": each.model.source,
                    "name": each.model.name,
                    "what": each.what,
                    "users": each.users,
                    "state": each.state,
                    "from": each.source,
                    "current": each.key == current,
                }
                for each in found.models
            ],
        }

    def differences(
        self, context: Context, study: str, kind: str, source: str, name: str, **_view: str
    ) -> object:
        """Return each value in which a candidate differs from the model a study uses.

        ``note`` says why nothing is compared; ``ladder_off`` says that the study solves with
        no ladder under a candidate that admits one, as nothing puts its continuation back on.
        """
        project = _open(context)
        model_kind, from_ = _kind(kind), _source(source)
        _held_study(project, study)
        named = named_models(project, study).get(model_kind)
        rows: list[dict[str, Any]] = []
        with refused(project, context.look):
            if named is not None and named.item is not None:
                found = project.library.differences(model_kind, named.name, name, source=from_)
                rows = [difference_row(context.look, *row) for row in found]
            candidate = model_file(project, from_, model_kind, name)
            ladder = model_kind == "physics" and project.studies.ladder_off(
                study, equations_of(candidate), terms_of(candidate)
            )
        return {
            "rows": rows,
            "note": OUTSIDE if named is not None and named.item is None else None,
            "ladder_off": LADDER_OFF if ladder else None,
        }

    def form(self, context: Context, item: str, tool: str = "") -> object:
        """Return the picked model's answers and actions over the node's own."""
        del tool  # the Library has one tool
        project = _open(context)
        node = _node_of(item)
        found = listing(project, context.look)
        shown = self._of(context, project)
        picked = found.find(shown.picked) if shown.picked is not None else None
        sections = [] if picked is None else self._model_form(context, project, picked, shown)
        with refused(project, context.look):
            sections += self._node_form(context, project, found, node, shown, picked)
        return ServedForm(sections=sections).shown_in(context.look).model_dump(mode="json")

    # -- The form --------------------------------------------------------------------------

    def _model_form(
        self, context: Context, project: Project, each: ListedModel, shown: _Shown
    ) -> list[FormSection]:
        model = each.model
        own = model.source == "project"
        item = f"{model.kind}/{model.name}"
        rows = [("Description", [each.what])]
        rows += self._answers(project, each) if own else []
        rows.append(("Source", [each.source]))
        rows.append(("File", [_place(project, each)]))
        studies = project.items("study")
        used = named_in(project, item) if own else ()
        if shown.study not in studies:
            shown.study = next((study for study in studies if study not in used), None)
        wanted = shown.study
        fields = [
            FormField(
                id=_STUDY,
                label="Use in study",
                kind="choice",
                value=wanted,
                choices=[
                    Choice(
                        value=study,
                        label=study,
                        held="The study uses this model." if study in used else None,
                    )
                    for study in studies
                ],
                held=None if studies else "The project has no study.",
            )
        ]
        held = "Choose a study." if wanted is None else None
        if wanted is not None and wanted in used:
            held = f"{wanted} uses this model."
        actions = [Action(id="use", label="Use in study", held=held)]
        actions += (
            self._own_actions(context, project, each) if own else self._other_actions(project)
        )
        sections = [
            FormSection(
                title=model.name,
                tables=[
                    FormTable(
                        id="answers",
                        columns=["This model"],
                        rows=[TableRow(id=label, label=label, lines=said) for label, said in rows],
                    )
                ],
                fields=fields,
                actions=actions,
            )
        ]
        if model.newer:
            sections.append(self._update_section(context, project, model.kind, model.name, shown))
        return sections

    def _answers(self, project: Project, each: ListedModel) -> list[tuple[str, list[str]]]:
        model = each.model
        rows: list[tuple[str, list[str]]] = []
        try:
            built = project.models.built_on(model.kind, model.name)
        except REFUSED:
            built = None
        if built is not None:
            on = [
                words
                for name, words in (
                    (built.source, f"{built.source}, linked"),
                    (built.copy_of, f"{built.copy_of}, copied"),
                    (built.molecular, f"{built.molecular}, the molecular model"),
                )
                if name is not None
            ]
            if on:
                rows.append(("Built on", on))
        if each.studies is not None:
            rows.append(("Used by", [", ".join(each.studies) or "no study"]))
        try:
            changes = project.changes(model.kind, model.name)
        except REFUSED:
            return rows
        if changes:
            named = [label_of(change.path) for change in changes[:_SHOWN_VALUES]]
            rows.append(("Values changed", [_and_more(named, len(changes))]))
        return rows

    def _own_actions(self, context: Context, project: Project, each: ListedModel) -> list[Action]:
        kind, name = each.model.kind, each.model.name
        item = f"{kind}/{name}"
        named = {"item": item}
        library = _is_library(project)
        saved = not library and model_file(project, "user", kind, name).is_file()
        question = (
            f"My library already has a {ONE[kind]} named {name}. Replace it with this one? Undo "
            "does not restore the library's copy."
        )
        actions = [
            Action(
                id="open",
                label=f"Open in {SUITE_TITLES[kind]}",
                primary=True,
                command="app:show-item",
                args=named,
            ),
            Action(id="clone", label="Duplicate…", command="library:clone", args=named),
            Action(id="rename", label="Rename…", command="library:rename", args=named),
        ]
        back = self._back(context, project, kind, name)
        actions.append(Action(id="fork", label="Make linked copy") if back is None else back)
        actions.append(
            Action(
                # The write says whether the question was asked: a library that came to hold the
                # model since is not replaced unasked.
                id=f"save|{_REPLACE}" if saved else "save",
                label="Save to my library",
                held=OWN_LIBRARY if library else None,
                confirm=question if saved else None,
            )
        )
        actions.append(Action(id="delete", label="Delete…", command="app:delete-model", args=named))
        return actions

    def _back(
        self, context: Context, project: Project, kind: ModelKind, name: str
    ) -> Action | None:
        # *Move changes* of a fork, its question what the values reach; None where it is no fork.
        try:
            source = project.models.built_on(kind, name).source
        except REFUSED:
            return None
        if source is None:
            return None
        label = f"Move changes to “{source}”"
        try:
            sent = project.models.send_back(kind, name, check=True)
        except REFUSED as error:
            return Action(id="send-back", label=label, held=str(error))
        if not sent.values:
            return Action(
                id="send-back", label=label, held=f"The copy does not differ from {source}."
            )
        look = context.look
        values = [
            f"{label_of(path)} {' → '.join(words_apart(look, path, before, after))}"
            for path, before, after in sent.values[:_SHOWN_VALUES]
        ]
        reached = (
            f"changes {_counted(sent.studies, 'study', 'studies')}: {', '.join(sent.studies)}"
            if sent.studies
            else "changes no study"
        )
        runs = _counted(sent.runs, "finished run", "finished runs")
        question = (
            f"{source} takes {_and_more(values, len(sent.values))}. This {reached}, and {runs} "
            "will then be out of date."
        )
        return Action(id="send-back", label=label, confirm=question)

    def _other_actions(self, project: Project) -> list[Action]:
        library = _is_library(project)
        return [
            Action(
                id="take",
                label="Copy into the project",
                primary=True,
                held=OWN_LIBRARY if library else None,
            )
        ]

    def _update_section(
        self, context: Context, project: Project, kind: ModelKind, name: str, shown: _Shown
    ) -> FormSection:
        item = f"{kind}/{name}"
        with refused(project, context.look):
            update = project.library.update(kind, name)
        if update is None:
            return FormSection()
        ticked = _ticked_rows(update, item, shown)
        look = context.look
        rows = []
        for path, taken, here, there in update.rows:
            now, then, offered = words_apart(look, path, here, taken, there)
            lines = [f"here {now}", f"at the source {offered}"]
            if here != taken:
                lines.insert(1, f"when copied {then}")
            rows.append(
                TableRow(
                    id=f"{item}|{path}",
                    label=label_of(path),
                    lines=lines,
                    fields=[_toggle(f"{_TAKE}|{item}|{path}", "Take", path in ticked)],
                )
            )
        return FormSection(
            title=f"Update of {name}",
            tables=[
                FormTable(
                    id=f"update|{item}",
                    columns=[f"Version {update.version}", "Take"],
                    rows=rows,
                )
            ],
            actions=[
                Action(
                    id=f"update|{item}",
                    label="Take the ticked values",
                    held=None if ticked else "Tick a value to take.",
                )
            ],
        )

    def _node_form(
        self,
        context: Context,
        project: Project,
        found: Listing,
        node: str,
        shown: _Shown,
        picked: ListedModel | None,
    ) -> list[FormSection]:
        if node == "unused":
            return [_unused_section(found, shown)]
        if node == "updates":
            offered = [each for each in found.of(node) if each is not picked]
            return [
                self._update_section(context, project, each.model.kind, each.model.name, shown)
                for each in offered
            ] or ([] if picked else [_said("updates", "No model has an update to take.")])
        if node == "user":
            return [_library_section(project, found.refusals.get("user"))]
        if node == "project":
            return [
                FormSection(
                    title="New model",
                    actions=[
                        Action(
                            id=f"new-{kind}",
                            label=f"New {ONE[kind]}…",
                            command="library:new",
                            args={"kind": kind},
                        )
                        for kind in MODEL_KINDS
                    ],
                )
            ]
        if picked is not None:
            return []
        return [_said("pick", "Select a model in the table to see what it is and what uses it.")]

    # -- Writes ----------------------------------------------------------------------------

    def show(self, context: Context, root: str, item: str, tool: str = "") -> object:
        """Show a node of the tree in the table; another node than the one shown drops the pick."""
        del tool
        project = project_of(context, root)
        node, shown = _node_of(item), self._of(context, project)
        if node != shown.node:
            shown.node, shown.picked = node, None
            context.changed(TOPIC)
        return None

    def pick(self, context: Context, root: str, key: str, node: str = "") -> object:
        """Pick a model of the table, whose answers the form then holds; answer the node shown.

        ``node`` names the node of the tree to show it under, in place of the one shown.
        """
        project = project_of(context, root)
        if listing(project, context.look).find(key) is None:
            raise UnknownNameError("This model is no longer in the Library.")
        shown = self._of(context, project)
        shown.node = _node_of(node) if node else shown.node
        shown.picked, shown.study = key, None
        context.changed(TOPIC)
        return {"select": node_id(shown.node)}

    def act(
        self,
        context: Context,
        root: str,
        item: str | None = None,
        tool: str = "",
        node: str | None = None,
        action: str | None = None,
        field: str | None = None,
        value: object = None,
    ) -> object:
        """Run an action of the form over the picked model, or take one of its fields."""
        del tool, node, item
        project = project_of(context, root)
        shown = self._of(context, project)
        if field is not None:
            return self._set(context, project, shown, field, value)
        name, _, about = (action or "").partition("|")
        if name == "tidy":
            # The models the question named, whatever came to be unused since.
            return self.tidy(context, root, [item for item in about.split(",") if item])
        if name == "update":
            update = project.library.update(*split_model(about))
            paths = () if update is None else _ticked_rows(update, about, shown)
            return self.take_update(context, root, about, paths)
        picked = None
        if shown.picked is not None:
            picked = listing(project, context.look).find(shown.picked)
        if picked is None:
            raise InvalidValueError("Select a model in the table first.")
        model = picked.model
        if name == "use":
            if shown.study is None:
                raise InvalidValueError("Choose a study for the model.")
            return self.use(context, root, shown.study, model.kind, model.source, model.name)
        if name == "take":
            return self._take(context, project, picked)
        if model.source != "project":
            raise InvalidValueError("Only the models of this project can be changed.")
        if name == "save":
            return self._save(context, project, model.kind, model.name, replace=about == _REPLACE)
        runs = {"fork": self._fork, "send-back": self._send_back}
        if name not in runs:
            raise InvalidValueError(f"The Library's form has no action {action}.")
        return runs[name](context, project, model.kind, model.name)

    def _set(
        self, context: Context, project: Project, shown: _Shown, field: str, value: object
    ) -> object:
        name, _, about = field.partition("|")
        if name == _STUDY:
            _held_study(project, str(value))
            shown.study = str(value)
        elif name in (_TICK, _TAKE):
            (shown.unticked.discard if value else shown.unticked.add)(about)
        else:
            raise InvalidValueError(f"The Library's form has no field {field}.")
        context.changed(TOPIC)
        return None

    def _fork(self, context: Context, project: Project, kind: ModelKind, name: str) -> object:
        made = free_name(project, kind, f"{name}-copy")
        with refused(project, context.look), making(self.opened, project):
            project.models.fork(kind, name, made)
        line = f"copied {kind}/{name} as {made}"
        return self._made(context, project, kind, made, line)

    def _send_back(self, context: Context, project: Project, kind: ModelKind, name: str) -> object:
        with refused(project, context.look):
            sent = project.models.send_back(kind, name)
        context.named(f"Move changes of {name}")
        values = _counted(sent.values, "value", "values")
        self._changed(context, f"sent {values} of {kind}/{name} back to its source", kind)
        return None

    def _save(
        self, context: Context, project: Project, kind: ModelKind, name: str, *, replace: bool
    ) -> object:
        if not replace and model_file(project, "user", kind, name).is_file():
            raise InvalidValueError(
                f"My library now has a {ONE[kind]} named {name}. Nothing was saved. Save it again "
                "to choose whether to replace that one."
            )
        folder = library_root().resolve()
        made = not (folder / PROJECT_FILENAME).is_file()
        if made:
            self.opened.vacate(folder)
        with refused(project, context.look):
            project.library.save(kind, name, replace=replace)
        if made:
            # The library is a project: one opened here before, since emptied, is not this one.
            forget_project(self.opened, folder)
        self._changed(context, f"saved {kind}/{name} to my library", kind)
        return None

    def _take(self, context: Context, project: Project, picked: ListedModel) -> object:
        model = picked.model
        if model.source == "project":
            raise InvalidValueError("The project already has this model.")
        with refused(project, context.look), making(self.opened, project):
            made = project.library.take(model.source, model.kind, model.name)
        line = f"copied {model.kind}/{made} from {_FROM[model.source]}"
        return self._made(context, project, model.kind, made, line)

    def _made(
        self, context: Context, project: Project, kind: ModelKind, name: str, line: str
    ) -> object:
        # A model just made is picked, among the project's, where the table shows it.
        shown = self._of(context, project)
        shown.node, shown.picked, shown.study = "project", f"project/{kind}/{name}", None
        self._changed(context, line, kind)
        return {"select": node_id("project")}

    def use(
        self, context: Context, root: str, study: str, kind: str, source: str, name: str
    ) -> object:
        """Name a model in a study, copied in first where the project does not hold it.

        The copy and the study's change are one step; where the study refuses the model, nothing
        is written.
        """
        project = project_of(context, root)
        model_kind, from_ = _kind(kind), _source(source)
        _held_study(project, study)
        before = steps_without_ladder(project, study)
        with refused(project, context.look), making(self.opened, project):
            if from_ == "project":
                project.studies.set_value(study, f"models.{model_kind}", name)
                used = name
            else:
                used = project.library.take(from_, model_kind, name, study=study)
        context.named(f"Use {used} in {study}")
        self._changed(context, f"study {study} uses {model_kind}/{used}", model_kind, STUDY)
        if steps_without_ladder(project, study) and not before:
            self.opened.bench.queue.say(ladder_line(study, used))
        return {"name": used}

    def assign(self, context: Context, root: str, study: str, item: str) -> object:
        """Name a model of the project in a study, as a dot of the matrix does."""
        kind, name = split_model(item)
        return self.use(context, root, study, kind, "project", name)

    def tidy(self, context: Context, root: str, models: Sequence[str]) -> object:
        """Delete the listed models, none of which anything uses, in one step."""
        project = project_of(context, root)
        found = listing(project, context.look)
        if found.unused is None:
            raise InvalidValueError(f"No model was deleted. {found.unknown}")
        listed = [split_model(item) for item in models]
        if not listed:
            raise InvalidValueError("Tick a model to delete.")
        queue = self.opened.bench.queue
        for item in models:
            refuse_busy(queue, item, "delete")
        with refused(project, context.look):
            project.models.tidy(listed)
        for kind, name in listed:
            move_model(self.opened, project.root, kind, name, None)
        context.named("Tidy unused")
        line = f"deleted {_counted(listed, 'unused model', 'unused models')}: {', '.join(models)}"
        self._changed(context, line, *dict.fromkeys(kind for kind, _ in listed))
        return None

    def take_update(
        self, context: Context, root: str, item: str, paths: Iterable[str] | None = None
    ) -> object:
        """Take the rows an update offers a model, or those named by their case paths."""
        project = project_of(context, root)
        kind, name = split_model(item)
        chosen = None if paths is None else list(paths)
        if chosen is not None and not chosen:
            raise InvalidValueError("Tick a value to take.")
        with refused(project, context.look):
            project.library.take_update(kind, name, chosen)
        context.named(f"Update {name}")
        self._changed(context, f"updated {item} from its source", kind)
        return None

    def _changed(self, context: Context, line: str, *changed: str) -> None:
        self.opened.bench.queue.say(line)
        named = [TOPIC_OF.get(cast("ModelKind", each), each) for each in changed]
        for topic in (*named, *FILE_TOPICS, TOPIC, "frame:log"):
            context.changed(topic)

    def _of(self, context: Context, project: Project) -> _Shown:
        with self._lock:
            return self._shown.setdefault((project.root, context.tab), _Shown())

    def reads(self) -> dict[str, Handler]:
        """Return the Library's reads by name."""
        return {
            "tree": self.tree,
            "models": self.models,
            "matrix": self.matrix,
            "choices": self.choices,
            "differences": self.differences,
            "form": self.form,
        }

    def writes(self) -> dict[str, Handler]:
        """Return the Library's writes by name."""
        return {
            "show": self.show,
            "pick": self.pick,
            "act": self.act,
            "use": self.use,
            "tidy": self.tidy,
            "take-update": self.take_update,
            "assign": self.assign,
        }


_FROM: dict[ModelSource, str] = {"user": "my library", "presets": "nanopnp"}
