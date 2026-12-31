"""What the Library says of a model and its source, and what a tab has picked and ticked there."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from nanopnp.core.errors import InvalidValueError, UnknownNameError
from nanopnp.core.paths import library_root
from nanopnp.gui.web.library import SOURCES, ListedModel, Listing, model_file, split_model
from nanopnp.gui.web.tree import named_models
from nanopnp.gui.workbench.forms import (
    Action,
    FormField,
    FormNote,
    FormSection,
    FormTable,
    TableRow,
)
from nanopnp.gui.workbench.suites.served import to_study
from nanopnp.gui.workbench.suites.study import RUN_TOPIC
from nanopnp.gui.workbench.suites.study import TOPIC as STUDY
from nanopnp.io.models import MODEL_KINDS, ModelKind

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.project import Project
    from nanopnp.api.project.library import ModelSource, Update
    from nanopnp.gui.workbench.interface import Context


NAME = "library"
"""The plugin the Library's front end reads and writes through."""

TOPIC = "library:shown"
"""The topic named when the Library's shown source, picked model or ticks change."""

TOPICS = (TOPIC, "frame:project", "frame:settings", STUDY)
"""The topics on which the Library's tree, table and matrix read again; a setting names the user's
library."""

FORM_TOPICS = (*TOPICS, RUN_TOPIC, "frame:queue")
"""The topics on which the Library's form reads again: a run solved moves what a change reaches."""

BRANCHES: dict[str, tuple[str, dict[str, str]]] = {
    "sources": (
        "Models",
        {"all": "All models", **{str(source): title for source, title in SOURCES.items()}},
    ),
    "use": ("This project's", {"in-use": "In use", "unused": "Unused", "updates": "Updates"}),
}
"""The tree's branches: each one's title and its nodes, each node's rows named by its id."""
ONE: dict[ModelKind, str] = {
    "molecular": "molecular model",
    "continuum": "continuum model",
    "physics": "physics model",
}
PAST_RUNS = "Past runs keep their own values."
_TICK, _TAKE = "tick", "take-row"
_SHOWN_VALUES = 5


def node_id(node: str) -> str:
    """Return the tree's id of a source or filter: ``library/<branch>:<node>``."""
    branch = next(name for name, (_, nodes) in BRANCHES.items() if node in nodes)
    return f"{NAME}/{branch}:{node}"


def _node_of(node: str) -> str:
    _, _, name = node.partition(":")
    if not any(node_id(name) == node for _, nodes in BRANCHES.values() if name in nodes):
        raise InvalidValueError(f"The Library's tree has no node {node}.")
    return name


@dataclass
class _Shown:
    # What one tab shows of the Library: the tree's node, the row picked, the study its *Use*
    # names, and the rows unticked, a tick being each one's state until it is taken off.
    node: str = "project"
    picked: str | None = None
    study: str | None = None
    unticked: set[str] = field(default_factory=set)


def _open(context: Context) -> Project:
    if context.project is None:
        raise InvalidValueError("No project is open. Open or create one first.")
    return context.project


def _kind(kind: str) -> ModelKind:
    for each in MODEL_KINDS:
        if each == kind:
            return each
    raise UnknownNameError(f"{kind} is no kind of model.")


def _source(source: str) -> ModelSource:
    for each in SOURCES:
        if each == source:
            return each
    raise UnknownNameError(f"The Library has no source {source}.")


def _held_study(project: Project, study: str) -> None:
    if study not in project.items("study"):
        raise UnknownNameError(f"The project has no study {study}.")


def _is_library(project: Project) -> bool:
    return project.root == library_root().resolve()


def named_in(project: Project, item: str) -> tuple[str, ...]:
    """Return the studies whose own file names a model."""
    kind, _ = split_model(item)
    return tuple(
        study
        for study in project.items("study")
        if (model := named_models(project, study).get(kind)) is not None and model.item == item
    )


def _place(project: Project, each: ListedModel) -> str:
    path = model_file(project, each.model.source, each.model.kind, each.model.name)
    if each.model.source == "project":
        return str(path.relative_to(project.root))
    return "part of nanopnp" if each.model.source == "presets" else str(path)


def _count(found: Listing, node: str) -> int | None:
    if node in found.refusals or (node in ("in-use", "unused") and found.unused is None):
        return None
    return len(found.of(node))


def _counted(listed: Sequence[object], one: str, more: str) -> str:
    return f"{len(listed)} {one if len(listed) == 1 else more}"


def _and_more(named: Sequence[str], count: int) -> str:
    rest = count - len(named)
    return ", ".join(named) + (f" and {rest} more" if rest else "")


def _ticked_rows(update: Update, item: str, shown: _Shown) -> list[str]:
    return [path for path, *_ in update.rows if f"{item}|{path}" not in shown.unticked]


def _toggle(id_: str, label: str, value: bool) -> FormField:
    return FormField(id=id_, label=label, kind="toggle", value=value)


def _said(id_: str, *lines: str) -> FormSection:
    return FormSection(notes=[FormNote(id=id_, tone="info", lines=list(lines))])


def _table_notes(found: Listing, node: str, rows: bool) -> list[str]:
    notes = [
        f"{title} is not listed. {found.refusals[source]}"
        for source, title in SOURCES.items()
        if source in found.refusals and node in ("all", source)
    ]
    if node in ("in-use", "unused") and found.unused is None:
        notes.append(found.unknown)
    elif not rows and not notes:
        notes.append(
            {
                "unused": "Every model of this project is in use.",
                "in-use": "No study uses a model of this project.",
                "updates": "No model has an update to take.",
                "user": "My library has no models yet. Save a model of a project to it.",
            }.get(node, "This project has no models yet.")
        )
    return notes


def _starts(project: Project, node: str) -> Action | None:
    # The button under a node's empty table: a study brings the project its first models. A node
    # that lists another source's models, or the updates, is empty with nothing to do about it.
    return None if project.items("study") or node in ("user", "updates") else to_study(project)


def _unused_section(found: Listing, shown: _Shown) -> FormSection:
    if found.unused is None:
        return _said("unknown", found.unknown)
    items = [f"{kind}/{name}" for kind, name in found.unused]
    ticked = [item for item in items if item not in shown.unticked]
    names = [item.partition("/")[2] for item in ticked]
    listed = _and_more(names[:_SHOWN_VALUES], len(names))
    return FormSection(
        title="Tidy unused",
        tables=[
            FormTable(
                id="unused",
                columns=["Model", "Delete"],
                rows=[
                    TableRow(
                        id=f"{kind}/{name}",
                        label=name,
                        lines=[ONE[kind]],
                        fields=[
                            _toggle(f"{_TICK}|{kind}/{name}", "Delete", f"{kind}/{name}" in ticked)
                        ],
                    )
                    for kind, name in found.unused
                ],
                empty="Every model of this project is in use.",
            )
        ],
        actions=[
            Action(
                id=f"tidy|{','.join(ticked)}",
                label="Tidy unused",
                held=None if ticked else "No model is selected.",
                confirm=f"Delete {_counted(names, 'model', 'models')} that no study uses: "
                f"{listed}? {PAST_RUNS}",
            )
        ]
        if items
        else [],
    )


def _library_section(project: Project, refusal: str | None) -> FormSection:
    lines = [f"The folder is {library_root()}."]
    notes = [FormNote(id="folder", tone="info", lines=lines)]
    if refusal is not None:
        notes.insert(
            0,
            FormNote(
                id="refused", tone="error", title="My library cannot be loaded", lines=[refusal]
            ),
        )
    return FormSection(
        title="My library",
        notes=notes,
        actions=[
            Action(
                id="open-library",
                label="Open my library",
                command="app:open-library",
                held="My library is the open project." if _is_library(project) else None,
            )
        ],
    )
