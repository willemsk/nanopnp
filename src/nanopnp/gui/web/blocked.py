"""Why a study cannot run as its files stand, in the workbench's words, and the field to change."""

from __future__ import annotations

import re
from dataclasses import dataclass, replace
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.gui.web.changes import unit_of
from nanopnp.gui.web.fields import keeps_unit, label_of, labelled, uncited
from nanopnp.gui.web.forms import Action
from nanopnp.gui.web.misread import misread_at
from nanopnp.gui.web.numbers import typeset
from nanopnp.gui.web.study import (
    StudyModel,
    model_outside,
    named_file,
    named_model,
    own_path,
)
from nanopnp.io.case_paths import input_paths
from nanopnp.io.models import MODEL_KINDS, owner_of
from nanopnp.io.variables import unit_symbol

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.project import Project
    from nanopnp.core.errors import Refusal
    from nanopnp.gui.web.look import Look

__all__ = [
    "SETUP_TOOL",
    "Blocked",
    "blocked_by",
    "setup_tool",
    "study_blocked",
    "to_field",
    "to_study",
]

SETUP_TOOL = "study:setup"
"""The tool whose form holds the values a study sets itself."""


def setup_tool(project: Project, item: str, path: str | None) -> str | None:
    """Return the tool that holds a value a study sets itself, or None for any other value."""
    kind, _, name = item.partition("/")
    if kind != "study" or path is None or name not in project.items("study"):
        return None
    return None if own_path(StudyModel(project, name), path) is None else SETUP_TOOL


@dataclass(frozen=True)
class Blocked:
    """Why a check refuses a study's run, and where the value it refuses is changed.

    Parameters
    ----------
    reason
        The reason in plain words, the value under its field's label.
    path
        The case path of the refused value; None where the refusal names none.
    item
        The item that sets the value, a model or the study itself; empty where no form of the
        project's holds it.
    tool
        The tool whose form holds it, where the case path alone does not say so.
    """

    reason: str
    path: str | None = None
    item: str = ""
    tool: str | None = None

    @property
    def first(self) -> str:
        """Return what must be done before the study can run."""
        if self.path is None:
            return "Correct the study first."
        return f"Correct {label_of(self.path)} first."


def study_blocked(model: StudyModel, look: Look) -> Blocked | None:
    """Return why the study's run would be refused as its files stand, or None where it would not.

    ``look`` is how the user has numbers and units shown.
    """
    refusal = model.run_refusal()
    if refusal is not None:
        return blocked_by(model, refusal, look)
    case = model.case()
    base = None if case is None else case.source.base
    if case is None or base is None:
        return None
    for path, named in input_paths(case).items():
        file = Path(named) if Path(named).is_absolute() else base / named
        if not file.is_file():
            file = file.resolve()
            root = model.project.root.resolve()
            shown = file.relative_to(root) if file.is_relative_to(root) else file
            place = _placed(model, path)
            return place.blocked(f"The file {shown} does not exist.")
    return None


def blocked_by(model: StudyModel, refusal: Refusal, look: Look) -> Blocked:
    """Return a refusal of the study's case or run in plain words, with the field to change."""
    # A path of one part is a file's head or a whole block, unless the study writes a value there.
    path = next((each for each in refusal.case_paths if "." in each or own_path(model, each)), None)
    if path is None:
        return Blocked(_reason(refusal, None, look))
    place = _placed(model, path)
    wrong = None
    if place.file is not None:
        wrong = misread_at(place.file, model.project.root.resolve(), (path,))
    if wrong is None:
        return place.blocked(_reason(refusal, path, look))
    return place.blocked(wrong.at_field(look) if place.item else wrong.said(look))


def to_field(blocked: Blocked) -> list[Action]:
    """Return the link that shows a refused value in the form that holds it, or none."""
    if blocked.path is None or not blocked.item:
        return []
    args = {"item": blocked.item, "path": blocked.path}
    if blocked.tool is not None:
        args["tool"] = blocked.tool
    return [
        Action(
            id="to-field",
            label=f"Go to {label_of(blocked.path)}",
            command="app:show-field",
            args=args,
        )
    ]


def to_study(project: Project) -> Action:
    """Return the button that makes a study: from a structure where the project holds nothing."""
    if any(project.items(kind) for kind in (*MODEL_KINDS, "study")):
        return Action(id="new-study", label="New study…", command="app:new-study")
    return Action(id="first-study", label="Start from a structure", command="app:first-study")


# Where a refused value is changed: the study where it sets the path, else the model that owns it.
# ``file`` is that model's, and ``outside`` its name where it is no model of the project's.
@dataclass(frozen=True)
class _Place:
    path: str
    item: str = ""
    tool: str | None = None
    file: Path | None = None
    outside: str = ""

    def blocked(self, reason: str) -> Blocked:
        if self.outside:
            reason = (
                f"{reason} The model that sets it, {self.outside}, is no model of this project. "
                "Correct it in that file."
            )
        return Blocked(reason, self.path, self.item, self.tool)


def _placed(model: StudyModel, path: str) -> _Place:
    study = f"study/{model.name}"
    owner = owner_of(path)
    own = own_path(model, path)
    if owner == "study" or own is not None:
        return _Place(own or path, study, SETUP_TOOL)
    file = named_file(model, owner)
    if file is None:
        # The study names no model that could set the value: naming one is what gives it.
        return _Place(f"models.{owner}", study, SETUP_TOOL)
    name = named_model(model, owner)
    if name is None:
        return _Place(path, file=file, outside=model_outside(model, owner) or str(file))
    return _Place(path, f"{owner}/{name}", file=file)


# The refusal's own sentence of the value, its case path said as the field's label and the number
# as the workbench writes it; the document's head and the file, which the field's link shows, left.
def _reason(refusal: Refusal, path: str | None, look: Look) -> str:
    paths = refusal.case_paths if path is None else (path,)
    text = uncited(refusal.message, look, paths)
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    lines = [re.sub(r"\s*\[from [^\]]*\]$", "", line) for line in lines]
    lines = [line.removeprefix("<document>: ") for line in lines]
    if path is None:
        kept = [line for line in lines if not _HEAD.search(line)]
        said = kept[0] if kept else (lines[0] if lines else "A check refused it.")
        return typeset(labelled(said, refusal.case_paths))
    line = next((line for line in lines if line.startswith(path)), None)
    if line is None:
        line = next((line for line in lines if path in line), lines[0] if lines else "")
    # A concentration or a charge is written already where SI converts it.
    unit = unit_of(path) or ""
    number = r"(-?\d+(?:\.\d+)?(?:e[-+]?\d+)?)"
    # The unit stands beside the number already where the message gives a bound.
    after = f"(?: {re.escape(unit_symbol(unit))})?" if unit else ""
    found = re.match(rf"{re.escape(path)} is {number}{after}(?=[.,]? )", line)
    if found is not None:
        own = replace(look, units="natural") if keeps_unit(path) else look
        value = own.text(float(found[1]), unit, exact=True)
        line = f"{path} is {value}{line[found.end() :]}"
    return typeset(labelled(line, (*refusal.case_paths, path)))


_HEAD = re.compile(r"\d+ problems? in the case document$")
