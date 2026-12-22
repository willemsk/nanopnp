"""Why a study cannot run as its files stand, in the workbench's words, and the field to change."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.gui.web.changes import unit_of
from nanopnp.gui.web.fields import label_of, plain
from nanopnp.gui.web.misread import misread_at
from nanopnp.gui.web.study import models, sets
from nanopnp.io.case_paths import input_paths
from nanopnp.io.models import MODEL_KINDS, owner_of

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from collections.abc import Callable

    from nanopnp.core.errors import Refusal
    from nanopnp.gui.web.study import StudyModel

__all__ = ["Blocked", "blocked_by", "study_blocked"]

SETUP_TOOL = "study:setup"
"""The tool whose form holds the values a study sets itself."""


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
        The item that sets the value, a model or the study itself.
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


def study_blocked(
    model: StudyModel, number: Callable[[float, str], str] | None = None
) -> Blocked | None:
    """Return why the study's run would be refused as its files stand, or None where it would not.

    ``number`` writes a value with its unit, as the user has numbers shown.
    """
    refusal = model.run_refusal()
    if refusal is not None:
        return blocked_by(model, refusal, number)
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
            return _placed(model, path, f"The file {shown} does not exist.")
    return None


def blocked_by(
    model: StudyModel, refusal: Refusal, number: Callable[[float, str], str] | None = None
) -> Blocked:
    """Return a refusal of the study's case or run in plain words, with the field to change."""
    path = next((path for path in refusal.case_paths if "." in path), None)
    if path is None:
        return Blocked(_reason(refusal, None, number))
    placed = _placed(model, path, "")
    kind, _, name = placed.item.partition("/")
    wrong = None
    for each in MODEL_KINDS:
        if each == kind:
            wrong = misread_at(model.project.path(each, name), model.project.root, (path,))
    said = _reason(refusal, path, number) if wrong is None else wrong.at_field
    return Blocked(said, path, placed.item, placed.tool)


# Where a refused value is changed: the study where it sets the path, else the model that owns it.
def _placed(model: StudyModel, path: str, reason: str) -> Blocked:
    study = f"study/{model.name}"
    owner = owner_of(path)
    named = models(model).get(owner)
    if named is None or sets(model.body(), path):
        return Blocked(reason, path, study, SETUP_TOOL)
    return Blocked(reason, path, f"{owner}/{named}")


# The refusal's own sentence of the value, its case path said as the field's label and the number
# as the workbench writes it; the document's head and the file, which the field's link shows, left.
def _reason(refusal: Refusal, path: str | None, number: Callable[[float, str], str] | None) -> str:
    lines = [line.strip() for line in plain(refusal.message).splitlines() if line.strip()]
    lines = [re.sub(r"\s*\[from [^\]]*\]$", "", line) for line in lines]
    if path is None:
        kept = [line for line in lines if not _HEAD.search(line)]
        return kept[0] if kept else (lines[0] if lines else "A check refused it.")
    line = next((line for line in lines if line.startswith(path)), None)
    if line is None:
        line = next((line for line in lines if path in line), lines[0] if lines else "")
    label = label_of(path)
    if number is not None:
        found = re.match(rf"{re.escape(path)} is (-?\d+(?:\.\d+)?(?:e[-+]?\d+)?)(?=[.,]? )", line)
        if found is not None:
            value = number(float(found[1]), unit_of(path) or "")
            line = f"{label} is {value}{line[found.end() :]}"
    return line.replace(path, label)


_HEAD = re.compile(r"\d+ problems? in the case document$")
