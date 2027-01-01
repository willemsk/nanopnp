"""What every suite's Python side shares: the project, refusals, values and exposed values.

A write's project, a refusal's words, a value's type, a field's default, and a model's exposed
values with their form, their table and their writes. Each helper takes the model's kind where
it reads or writes a model's file, so that Physics' side and Continuum's call the same code.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Container, Iterator, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, Protocol, cast

from pydantic import ValidationError

from nanopnp.core.errors import InvalidValueError, NanopnpError, UnknownNameError, listed
from nanopnp.core.paths import without_root
from nanopnp.gui.web.blocked import SETUP_TOOL, Blocked, study_blocked, to_field, to_study
from nanopnp.gui.web.builds import MODEL_BLOCKED, REFUSED, STAGE_TITLES, tool_states
from nanopnp.gui.web.checks import said as said_of
from nanopnp.gui.web.fields import FIELDS, keeps_unit, label_of, plain, value_in
from nanopnp.gui.web.library import value_words
from nanopnp.gui.web.misread import misread_at
from nanopnp.gui.web.molecular import MolecularModel
from nanopnp.gui.web.numbers import typeset
from nanopnp.gui.web.screens import SUITES
from nanopnp.gui.web.study import is_number, path_symbol, scaled, text_at, text_of, value_at_box
from nanopnp.gui.workbench import scenes
from nanopnp.gui.workbench.forms import (
    READS,
    Action,
    Choice,
    FormField,
    FormNote,
    FormSection,
    FormTable,
    TableRow,
    ToolEntry,
    ToolState,
    record_section,
)
from nanopnp.io.case import asked
from nanopnp.io.case_paths import UnknownCasePathError, schema_default
from nanopnp.io.models import exposable_paths, read_model_file
from nanopnp.io.variables import typed_number, unit_symbol

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.project import Project
    from nanopnp.core.errors import Refusal
    from nanopnp.gui.web.builds import BuiltModel
    from nanopnp.gui.web.checks import Said
    from nanopnp.gui.web.screens import Tool
    from nanopnp.gui.web.study import StudyModel
    from nanopnp.gui.workbench.interface import Context, Look
    from nanopnp.io.defaults import Change
    from nanopnp.io.models import ExposedValue, ModelKind
    from nanopnp.io.project import ItemKind

__all__ = [
    "ANOTHER_PROJECT",
    "EXPOSE",
    "FILE_TOPICS",
    "ITEM_TOPICS",
    "NO_LIMIT",
    "Exposing",
    "Fork",
    "Named",
    "blocked_note",
    "default",
    "end_build",
    "every_state",
    "exposed",
    "field_refusal",
    "file_changed",
    "fork_of",
    "item_states",
    "misread_field",
    "none_exposed",
    "number_typed",
    "point_nm",
    "problem_words",
    "project_of",
    "range_text",
    "recorded",
    "refused",
    "shown_default",
    "start_build",
    "states_of",
    "to_blocked",
    "to_box",
    "to_build",
    "to_cause",
    "to_expose",
    "to_field",
    "to_run",
    "to_structure",
    "to_study",
    "to_tool",
    "tool_entries",
    "typed",
    "unloaded",
    "value_text",
    "write_value",
]

FILE_TOPICS = ("frame:project", "frame:changes", "frame:problems")
"""The frame's topics a write of a model's file names beside the suite's own."""

ITEM_TOPICS = {
    "molecular": "molecular:model",
    "continuum": "continuum:model",
    "physics": "physics:model",
    "study": "study:study",
}
"""The topic a write of each kind of item names: what reads a study and its models hears each."""

EXPOSE = "expose"
"""The id of the field that lists a value for the studies that use the model."""

NO_LIMIT = "no limit set"
"""What an end of a range that is not set says, as a hint and in words."""


def unloaded(model: BuiltModel) -> str:
    """Return why the values of a model whose file does not load cannot be set, and what to do."""
    wrong = model.misread()
    if wrong is not None:
        return wrong.others_held
    file = model.project.path(cast("ModelKind", model.kind), model.name)
    within = file.relative_to(model.project.root).as_posix()
    return (
        f"{MODEL_BLOCKED}. Its file, {within}, cannot be read. Correct it in a text editor to set "
        "its values here."
    )


def problem_words(model: BuiltModel, problem: Refusal, look: Look) -> str:
    """Return why a model's file forms no case: what a value takes, else the library's words."""
    root = model.project.root
    # The refusal's own file: a study's may be of another model than the one shown.
    # A study's refusal names the study before the file, as "In study a: models/physics/b.yaml".
    file = "" if problem.file is None else problem.file.rpartition(": ")[2]
    wrong = misread_at(root / file, root, problem.case_paths) if file else model.misread()
    return plain(problem.message, look, problem.case_paths) if wrong is None else wrong.said(look)


def to_tool(item: str, tool: str) -> Action:
    """Return the button that shows ``tool``, ``<suite>:<id>``, under ``item``.

    The page focuses the form's main action, so that the button does something where the tool is
    shown already.
    """
    suite, _, noun = tool.partition(":")
    title = next(
        each.title for held in SUITES if held.id == suite for each in held.tools if each.id == noun
    )
    return Action(
        id="to-tool",
        label=f"Go to {title}",
        command="app:show-tool",
        args={"item": item, "tool": tool, "focus": "action"},
    )


def to_box(item: str, path: str, tool: str, label: str) -> Action:
    """Return the button that shows the field ``path`` of ``tool``'s form for ``item``, focused."""
    args = {"item": item, "path": path, "tool": tool}
    return Action(id="to-box", label=label, command="app:show-field", args=args)


def to_expose(kind: str, name: str) -> Action:
    """Return the button to the choice that exposes a value of a model."""
    return to_box(f"{kind}/{name}", EXPOSE, f"{kind}:exposed", "Expose a value")


def to_structure(name: str) -> Action:
    """Return the button to the structure file's field of the molecular model ``name``."""
    path = "structure.source.path"
    return to_box(f"molecular/{name}", path, "molecular:prepare", "Choose a structure file")


def to_build(model: BuiltModel, tool: str, molecular: str | None = None) -> Action | None:
    """Return the button to what an unbuilt picture of ``tool`` waits for.

    A refused value's field where the model forms no case; the structure file's field where the
    molecular model it is built from names neither a structure nor a PQR file; else the tool that
    builds it, under the model. ``molecular`` names that molecular model where ``model`` is
    another. None where the model takes what the tool builds from a file: nothing is missing.
    """
    item = f"{model.kind}/{model.name}"
    problem = model.problem()
    refused_at = None if problem is None else model.refused_path(problem)
    if refused_at is not None:
        return to_box(item, refused_at, tool, f"Go to {label_of(refused_at)}")
    if model.unbuilt(tool.partition(":")[2]) is not None:
        return None
    named = model.name if model.kind == "molecular" else molecular
    if named is not None:
        source = MolecularModel(model.project, named, model.queue)
        if source.problem() is None and not source.has_structure() and source.pqr() is None:
            return to_structure(named)
    return to_tool(item, tool)


def to_run(project: Project, study: str | None = None) -> Action:
    """Return the button to what gives results: Runs of ``study`` or of the first, else a study."""
    studies = project.items("study")
    if not studies:
        return to_study(project)
    return to_tool(f"study/{study if study in studies else studies[0]}", "study:runs")


def to_blocked(model: StudyModel, look: Look) -> Action:
    """Return the button to the value that refuses a study, else to Study setup."""
    blocked = study_blocked(model, look)
    found = None if blocked is None else to_cause(blocked)
    return found or to_tool(f"study/{model.name}", SETUP_TOOL)


def to_cause(blocked: Blocked) -> Action | None:
    """Return :func:`to_field`'s link as an empty table's or view's button, or None."""
    # An id of its own: the form's note holds the link too.
    return next((each.model_copy(update={"id": "to-box"}) for each in to_field(blocked)), None)


def misread_field(model: BuiltModel, path: str, look: Look) -> dict[str, Any]:
    """Return what a field shows where the file holds a value there that the field cannot take.

    The text the file holds, never the default; free to change, so that a value typed there
    replaces it; and the file and what belongs there under the box. None for another field.
    """
    wrong = model.misread()
    if wrong is None or wrong.path != path:
        return {}
    shown = {"value": wrong.text} if FIELDS[path].kind == "number" else {}
    return {**shown, "held": None, "refusal": wrong.at_field(look), "tone": "blocks"}


ANOTHER_PROJECT = "This tab shows another project. Reload it."
"""What a write is refused with whose page laid out another project than the one open."""


class Named(Protocol):
    """A model a side reads or writes: its project and its name."""

    project: Project
    name: str


def project_of(context: Context, root: str | None) -> Project:
    """Return the project open, refusing a write whose page laid out another project."""
    current = context.project
    if current is None:
        raise InvalidValueError("No project is open. Open or create one first.")
    # A write that names no project cannot be told from a stale tab's, so it is refused too.
    if root != str(current.root):
        raise InvalidValueError(ANOTHER_PROJECT)
    return current


@contextmanager
def refused(project: Project, look: Look, field: str | None = None) -> Iterator[None]:
    """Refuse a write's failure as a value refused, in short words, free of the project's folder.

    A value the schema refuses at the written ``field`` says what the schema asks, as
    ``Value > 0.``; any other refusal keeps its words, the specification's identifiers left out.
    """
    try:
        yield
    except (NanopnpError, ValueError, KeyError) as error:
        asked_of = _asked(error) if _at(error, field) else None
        said = str(error.args[0] if isinstance(error, KeyError) and error.args else error)
        paths = getattr(error, "case_paths", ())
        words = plain(without_root(said, project.root), look, paths)
        # The server words the message once more: the paths keep a charge edit's in e.
        raise InvalidValueError(asked_of or words, case_paths=paths) from None


# Return whether a refusal names the written field alone, not another value of the file.
def _at(error: BaseException, field: str | None) -> bool:
    paths = getattr(error, "case_paths", ())
    return (
        field is not None
        and bool(paths)
        and all(field == path or field.startswith(f"{path}.") for path in paths)
    )


# Return what the schema asks of a value it refused, as ``Value > 0.``, or None.
#
# A refusal of the case's schema keeps pydantic's own error as its context, its words a
# developer's: its types are read here. A refusal raised again over a staged file, as a study's
# value, holds it one context further down.
def _asked(error: BaseException) -> str | None:
    found = error.__context__
    while found is not None and not isinstance(found, ValidationError):
        found = found.__context__
    if not isinstance(found, ValidationError):
        return None
    said = []
    for problem in found.errors():
        each = asked(problem)
        if each is None:
            return None
        said.append(f"{each}.")
    return " ".join(dict.fromkeys(said)) or None


def file_changed(context: Context, topic: str) -> None:
    """Name the suite's ``topic`` and the frame's, as a write of a model's file does."""
    for each in (topic, *FILE_TOPICS):
        context.changed(each)


def point_nm(r_nm: object, z_nm: object) -> tuple[float, float]:
    """Return a point a read was sent, ``(r, z)`` in nm, each a number the page wrote as text.

    Raises
    ------
    InvalidValueError
        If either is not a finite number.
    """
    found = []
    for axis, value in (("r", r_nm), ("z", z_nm)):
        try:
            number = float(value)  # type: ignore[arg-type]
        except (TypeError, ValueError):
            number = math.nan
        if not math.isfinite(number):
            raise InvalidValueError(f"A point's {axis} is a finite number in nm, not {value}.")
        found.append(number)
    return found[0], found[1]


def default(path: str) -> Any:  # noqa: ANN401 - whatever the schema declares
    """Return the schema's default of a case path, or None where it has none."""
    try:
        has_default, found = schema_default(path)
    except UnknownCasePathError:
        return None
    return found if has_default else None


def shown_default(path: str) -> float | int | str | bool | None:
    """Return the schema's default of a case path where a field can show it, else None."""
    return showable(default(path))


def showable(value: object) -> float | int | str | bool | None:
    """Return a value where a field can show it, else None."""
    return value if isinstance(value, float | int | str | bool) else None


@dataclass(frozen=True)
class Fork:
    """A model that follows another one, as its form shows it.

    Parameters
    ----------
    look
        The page's figures and style, which the source's values are written in.
    source
        The model it follows.
    own
        The source's value of each value of its own, by case path; None where it sets none.
    """

    look: Look
    source: str
    own: dict[str, object]

    def note(self) -> FormNote:
        """Return the form's note: the model followed and the values that are the fork's own."""
        labels = list(dict.fromkeys(label_of(path) for path in self.own))
        line = (
            f"Own values: {listed(labels, 'and')}. All other values come from the source."
            if labels
            else "The copy has no values of its own yet. A value set here changes this model only."
        )
        return FormNote(id="fork", tone="info", title=f"Linked copy of {self.source}", lines=[line])

    def field(self, field: FormField) -> FormField:
        """Return a field that says what its reset gives: the source's value, not the default."""
        given = self.own.get(field.id)
        if given is None:
            return field
        said = f"Value in {self.source}: {value_words(self.look, field.id, given)}."
        hint = said if field.hint is None else f"{field.hint.removesuffix('.')}. {said}"
        return field.model_copy(update={"default": None, "hint": hint})


def fork_of(
    look: Look, project: Project, kind: ModelKind, name: str, changes: Sequence[Change]
) -> Fork | None:
    """Return the fork a model is, ``changes`` its differences from its source; None for no fork."""
    try:
        source = project.models.built_on(kind, name).source
    except (*REFUSED, OSError):
        return None
    if source is None:
        return None
    return Fork(look, source, {each.path: each.default for each in changes})


def typed(path: str, value: object, look: Look) -> Any:  # noqa: ANN401 - a field's value
    """Return a value as its field takes it: a switch's as a boolean, a number as a number.

    Raises
    ------
    InvalidValueError
        If the value is of another kind, or is a number with no unit where ``look`` shows the
        field in another unit than the one it is stored in.
    """
    spec = FIELDS[path]
    if value is None:
        return None
    if spec.kind == "switch":
        if not isinstance(value, bool):
            raise InvalidValueError(f"{spec.label} is on or off, not {text_of(value)}.")
        return value
    if spec.kind == "number":
        if isinstance(value, str):
            return number_typed(value, path)
        if not isinstance(value, int | float) or isinstance(value, bool):
            raise InvalidValueError(f"{spec.label} is a number, not {text_of(value)}.")
        with_unit(path, value, look)
        return value
    return str(value)


def with_unit(path: str, value: object, look: Look, symbol: str | None = None) -> None:
    """Refuse a number sent as no text where its box shows another unit than the stored one.

    The number says no unit, so it would be stored in the wrong one with nothing to show it. A
    page's box sends a text, which names the unit. ``symbol`` is the stored unit, the path's own
    where None.
    """
    if isinstance(value, str) or not is_number(value) or keeps_unit(path):
        return
    symbol = path_symbol(path) if symbol is None else symbol
    unit = look.unit(symbol)[0]
    if unit != symbol:
        raise InvalidValueError(
            f"{label_of(path)} is shown in {unit}. Send the number as a text with its unit, as "
            f"{text_at(look, path, value, symbol)} {READS[symbol]}."
        )


def write_value(project: Project, kind: ModelKind, name: str, path: str, value: Any) -> None:  # noqa: ANN401 - a field's value
    """Set a model's value, or with None reset it.

    A fork that holds the value itself then follows its source again; one that reads it from its
    source, and any other model, takes the default.
    """
    if value is None:
        project.models.set_values(kind, name, {}, resets=(path,))
    else:
        project.models.set_value(kind, name, path, value)


def number_typed(text: str, path: str, unit: str | None = None) -> int | float | None:
    """Return a number typed with an optional unit, in ``path``'s unit; an empty text is None.

    A path that is no case path's number reads a pure number, or one in ``unit``, the unit that a
    swept variable declares.

    Raises
    ------
    UnknownNameError
        If the text is no number or its unit is unknown; Study reads such text as an expression.
    InvalidValueError
        If the unit is of another dimension, an integer field is given a fraction, or the number
        is out of a float's range.
    """
    try:
        number = typed_number(text, path) if unit is None else typed_number(text, unit=unit)
    except UnknownNameError:
        if unit is not None or _numeric_path(path):
            raise
        number = typed_number(text)
    if number is None or isinstance(number, int):
        return number
    return float(number)


def _numeric_path(path: str) -> bool:
    try:
        typed_number("0", path)
    except UnknownNameError:
        return False
    return True


def tool_entries(
    suite: str,
    tools: Sequence[Tool],
    topics: Sequence[str],
    more: Mapping[str, Sequence[str]] | None = None,
) -> list[dict[str, Any]]:
    """Return a suite's tools in their order, each with its title, case paths and topics.

    ``topics`` are every tool's, and ``more`` names those that one tool alone also listens to.
    """
    return [
        ToolEntry(
            id=f"{suite}:{tool.id}",
            title=tool.title,
            paths=[*tool.fields, *tool.parts, *tool.conditional],
            topics=[*topics, *(more or {}).get(tool.id, ())],
        ).model_dump(mode="json")
        for tool in tools
    ]


def item_states(context: Context, kind: str, item: str, one: Callable[[str], object]) -> object:
    """Return each tool's states for ``item`` as ``one`` reads them, none for another kind's item.

    With no item, every item's of ``kind``, by item.
    """
    if not item:
        return every_state(context, kind, one)
    return one(item) if item.startswith(f"{kind}/") else {}


def every_state(context: Context, kind: str, one: Callable[[str], object]) -> dict[str, object]:
    """Return each tool's states for every item of ``kind``, by item, as ``one`` reads an item's.

    An item whose states are refused is left out, as a read of it alone answers none.
    """
    project = context.project
    if project is None:
        return {}
    found: dict[str, object] = {}
    for name in project.items(cast("ItemKind", kind)):
        item = f"{kind}/{name}"
        try:
            found[item] = one(item)
        except REFUSED:
            continue
    return found


def states_of(
    model: BuiltModel, suite: str, tools: Sequence[Tool], look: Look, held: Container[str] = ()
) -> dict[str, object]:
    """Return each tool's state for a model, by ``<suite>:<tool>``, with its mark's tooltip.

    A built stage's is its hash, and a blocked one's the reason that the tool's form gives.
    ``held`` names the tools of which the model lets no value be set.
    """
    with model.keyed_once():
        blocked = blocked_words(model, look)
        return {
            f"{suite}:{tool}": ToolState(
                state=state,
                word=word,
                tip=model.tip(tool, word)
                if state == "built"
                else blocked
                if state == "blocked"
                else None,
                held=True if tool in held else None,
            ).model_dump(mode="json", exclude_none=True)
            for tool, (state, word) in tool_states(model, tools).items()
        }


def blocked_words(model: BuiltModel, look: Look) -> str | None:
    """Return why a model's tools are blocked, as their forms say it, or None where none is.

    A file that forms no case blocks each of them, and a build that a check refused its own stage.
    """
    problem, refused = model.problem(), model.refusal()
    if problem is not None:
        return problem_words(model, problem, look)
    if refused is None:
        return None
    note = blocked_note(model, refused, said_of(refused[1], look), look)
    return " ".join([f"{note.title}.", *note.lines])


def recorded(model: BuiltModel, tool: str, look: Look) -> list[FormSection]:
    """Return the folded section *Record* of a tool whose stage is built, else none."""
    stages = model.stage_records(tool)
    return [record_section(stages, look)] if stages else []


def start_build(
    context: Context, model: BuiltModel, stage: str, held: str | None, topic: str
) -> None:
    """Queue the build of ``stage``, refused with ``held`` where that says why it cannot start."""
    if held is not None:
        raise InvalidValueError(held)
    model.build(stage)
    context.changed(topic)
    context.changed("frame:queue")


def end_build(context: Context, model: BuiltModel, verb: str, topic: str) -> None:
    """Cancel the model's build where ``verb`` is ``cancel``, else dismiss the refusal it met."""
    if verb == "cancel":
        model.cancel()
    else:
        model.dismiss()
    context.changed(topic)
    context.changed("frame:queue" if verb == "cancel" else "frame:problems")


def blocked_note(
    model: BuiltModel, refused: tuple[str, Refusal], worded: Said | None, look: Look
) -> FormNote:
    """Return the note of a build that a check stopped: ``refused`` is its stage and its refusal.

    A check that the workbench words, as ``worded``, keeps the library's message one click away.
    """
    stage, refusal = refused
    message = plain(refusal.message, look, refusal.case_paths)
    if worded is None:
        title = f"The build of the {STAGE_TITLES.get(stage, stage).lower()} stopped"
        lines, detail = [message], None
        field = model.refused_path(refusal)
    else:
        title, lines, detail, field = worded.title, list(worded.lines), [message], worded.field
    links = [] if field not in FIELDS else [Action(id="show", label=label_of(field), field=field)]
    return FormNote(
        id="refusal",
        tone="error",
        title=title,
        lines=lines,
        detail=detail,
        actions=[*links, Action(id="dismiss", label="Dismiss")],
        verdict=True,
    )


def field_refusal(
    path: str,
    body: object,
    problem: Refusal | None,
    refused: tuple[str, Refusal] | None,
    worded: Said | None,
) -> dict[str, Any]:
    """Return a field's refusal and its tone where the file's problem or a build names it."""
    named = [
        *(() if problem is None else problem.case_paths),
        *(() if refused is None else refused[1].case_paths),
        *(() if worded is None or worded.field is None else (worded.field,)),
    ]
    if path not in named:
        return {}
    unset = value_in(body, path) is None and default(path) is None
    return {"refusal": "Enter a value." if unset else "Change this value.", "tone": "blocks"}


def exposed(kind: ModelKind, model: Named) -> tuple[ExposedValue, ...] | None:
    """Return the values the model exposes, as its file lists them, or None where it is not read."""
    try:
        return read_model_file(kind, model.project.path(kind, model.name)).exposed
    except REFUSED:
        return None


def none_exposed(listed: tuple[ExposedValue, ...] | None) -> str:
    """Return what an exposed values' table says where it has no row."""
    if listed is None:
        return f"{MODEL_BLOCKED}, so its list cannot be read."
    return "The model exposes no values."


def value_text(look: Look, symbol: str, value: object) -> str:
    """Return a model's value as its table writes it, a number in the user's figures and units.

    ``symbol`` is its natural unit, whose own column names the unit shown.
    """
    if value is None:
        return "unset"
    if isinstance(value, int | float) and not isinstance(value, bool):
        return look.text(look.converted(float(value), symbol), "", exact=True)
    return str(value)


def range_text(look: Look, path: str, low: float | None, high: float | None) -> str:
    """Return the range of a case path's value in words, in the unit its box shows."""
    return _range_words(
        *(cast("float | None", value_at_box(look, path, end)) for end in (low, high))
    )


def _range_words(low: float | None, high: float | None) -> str:
    if low is None and high is None:
        return NO_LIMIT
    if high is None:
        return typeset(f"from {low:g}")
    return typeset(f"up to {high:g}" if low is None else f"{low:g} to {high:g}")


class Exposing:
    """A kind's exposed values: their form, their table and their writes.

    Each end of a range is written as it is typed; an end not typed stays open.
    """

    def __init__(self, kind: ModelKind) -> None:
        self.kind = kind

    def expose(self, model: Named, value: object) -> None:
        """List ``value``, a case path, among the values the model exposes."""
        if not isinstance(value, str) or value not in exposable_paths(self.kind):
            raise InvalidValueError(f"A {self.kind} model cannot expose {text_of(value)}.")
        model.project.models.set_exposed(self.kind, model.name, value, True)

    def unexpose(self, model: Named, path: str) -> None:
        """Stop exposing ``path``."""
        model.project.models.set_exposed(self.kind, model.name, path, False)

    def write(self, model: Named, field: str, value: object, look: Look) -> None:
        """Set an exposed value's name or an end of its range, ``exposed:<path>:<part>``."""
        _, path, part = field.split(":", 2) if field.count(":") == 2 else ("", "", "")
        entry = next((each for each in exposed(self.kind, model) or () if each.path == path), None)
        if entry is None:
            raise InvalidValueError(f"The model does not expose {label_of(path)}.")
        if part == "name":
            label = None if value is None else str(value).strip()
            if label == "":
                raise InvalidValueError("An exposed value's name cannot be blank.")
            model.project.models.set_exposed(
                self.kind, model.name, path, True, label=label, span=entry.span
            )
            return
        if part not in ("low", "high"):
            raise InvalidValueError(f"An exposed value has no {part}.")
        with_unit(path, value, look)
        if isinstance(value, str):
            value = number_typed(value, path)
        if value is not None and (not isinstance(value, int | float) or isinstance(value, bool)):
            raise InvalidValueError(f"An end of a range is a number, not {text_of(value)}.")
        low, high = entry.span or (None, None)
        typed_end = None if value is None else float(value)
        low, high = (typed_end, high) if part == "low" else (low, typed_end)
        # An end typed alone is written alone, the other left open; both open is no range.
        span = None if low is None and high is None else (low, high)
        model.project.models.set_exposed(
            self.kind, model.name, path, True, label=entry.name, span=span
        )

    def section(
        self,
        model: Named,
        look: Look,
        *,
        loads: bool,
        terms: list[str] | None = None,
        lines: Callable[[ExposedValue, str], list[str]] | None = None,
    ) -> FormSection:
        """Return the form's section: the choice that exposes a value, and a row per value.

        ``loads`` is whether the model's file loads; ``lines`` gives a row's sentences under its
        label, from the value and its unit's symbol.
        """
        listed = exposed(self.kind, model)
        taken = {entry.path for entry in listed or ()}
        offered = [path for path in exposable_paths(self.kind) if path not in taken]
        usable = loads and listed is not None
        expose = FormField(
            id=EXPOSE,
            label="Expose",
            kind="choice",
            value=None,
            choices=[Choice(value=path, label=label_of(path)) for path in offered],
            terms=terms,
            held=None
            if usable and offered
            else unloaded(cast("BuiltModel", model))
            if not usable
            else "Every value that the model can expose is already listed.",
            help="Exposed values are listed first in studies that use the model.",
        )
        rows = []
        for entry in listed or ():
            label = label_of(entry.path)
            unit = unit_symbol(entry.unit)
            low, high = entry.span or (None, None)
            rows.append(
                TableRow(
                    id=entry.path,
                    label=label,
                    lines=[] if lines is None else lines(entry, unit),
                    fields=[
                        FormField(
                            id=f"exposed:{entry.path}:name",
                            label=f"Name of {label}",
                            kind="text",
                            value=entry.name,
                            resets=entry.name != entry.path.rpartition(".")[2],
                        ),
                        FormField(
                            id=f"exposed:{entry.path}:low",
                            label=f"Lowest {label}",
                            kind="number",
                            value=low,
                            unit=unit or None,
                            keeps_unit=keeps_unit(entry.path),
                            hint=_open_end(look, entry.path, entry.low),
                            resets=low is not None,
                        ),
                        FormField(
                            id=f"exposed:{entry.path}:high",
                            label=f"Highest {label}",
                            kind="number",
                            value=high,
                            unit=unit or None,
                            keeps_unit=keeps_unit(entry.path),
                            hint=_open_end(look, entry.path, entry.high),
                            resets=high is not None,
                        ),
                    ],
                    actions=[
                        Action(
                            id=f"unexpose:{entry.path}",
                            label="Stop exposing",
                            icon="remove",
                        )
                    ],
                )
            )
        values = FormTable(
            id="exposed",
            title="Exposed values",
            columns=["Value", "Name", "From", "To"],
            rows=rows,
            empty=none_exposed(listed),
            next=None if rows else to_expose(self.kind, model.name),
        )
        return FormSection(fields=[expose], tables=[values])

    def table(self, context: Context, model: Named, topics: tuple[str, ...]) -> object:
        """Return the table of the values the model exposes: each field's label, then its name."""
        listed, look = exposed(self.kind, model), context.look
        rows = []
        for entry in listed or ():
            symbol = unit_symbol(entry.unit)
            ends = (scaled(look, symbol, end) for end in (entry.low, entry.high))
            rows.append(
                (
                    label_of(entry.path),
                    entry.name,
                    value_text(look, symbol, entry.default),
                    look.unit(symbol)[0],
                    _range_words(*cast("Iterator[float | None]", ends)),
                )
            )
        return scenes.table(
            "Exposed values",
            ("Value", "Name", "Model's value", "Unit", "Range"),
            rows,
            notes=[] if rows else [none_exposed(listed)],
            topics=topics,
            leads_to=to_expose(self.kind, model.name),
        )


# Return what an open end of a range says: the field's own bound, else that none is set.
def _open_end(look: Look, path: str, bound: float | None) -> str:
    return NO_LIMIT if bound is None else typeset(f"{value_at_box(look, path, bound):g}")
