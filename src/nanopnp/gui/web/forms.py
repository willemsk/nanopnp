"""A served tool's form as its plugin's read returns it: the host's one form, with no functions.

Each model is what the page's ``web/src/workbench-api.d.ts`` declares of a form, the plugin
interface's version 0, less the functions: the host sends a served form's values, resets and
actions through the tool's write. A sentence a field, a row or a note holds writes its mathematics
between ``$`` signs, which the host sets with KaTeX.
"""

from __future__ import annotations

import builtins
import re
from typing import TYPE_CHECKING, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from nanopnp.core.quantities import SI
from nanopnp.gui.web.builds import STAGE_TITLES
from nanopnp.gui.web.numbers import known

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from collections.abc import Iterator, Sequence

    from nanopnp.core.quantities import Unit
    from nanopnp.gui.web.builds import RecordRow
    from nanopnp.gui.web.look import Look

__all__ = [
    "NUMBER",
    "READS",
    "Action",
    "Choice",
    "FormField",
    "FormNote",
    "FormSection",
    "FormTable",
    "ServedForm",
    "TableRow",
    "ToolEntry",
    "ToolState",
    "ViewRef",
    "record_section",
]

Value = float | int | str | bool | list[int | float] | list[str]
"""A field's value: a scalar, a range's ``[low, high]`` or a multiple choice's values."""

LISTED = 24
"""The most numbers a stage's record lists in one row: a longer list says how many, and its ends."""

READS = {
    symbol: {"mol/m³": "mol/m^3", "C": "aC"}[unit]
    for symbol, (unit, _) in SI.items()
    if unit in ("mol/m³", "C")
}
"""The unit a number typed alone is read in under SI, by the natural one, as pint parses it."""

NUMBER = re.compile(r"[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?")
"""A text that is a number alone, which a typed value's unit may follow."""

COLOUR = re.compile(r"#[0-9a-f]{6}")
"""A colour field's value: ``#`` and six lower-case hex digits."""


class _Part(BaseModel):
    # A number that is not finite is the read's failure, not a value the page draws.
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False, frozen=True)


class Choice(_Part):
    """One value of a choice, with its label, and why it cannot be chosen where it cannot."""

    value: str
    label: str
    held: str | None = None


class FormField(_Part):
    """One value the host's form draws.

    Parameters
    ----------
    id
        The field's id; a served tool's is the case path, which a link to the field focuses.
    value
        The value, or None where it is unset: an unset number is drawn empty.
    reads
        The unit a number typed alone is read in, as ``mol/m^3``, where it is not the one the
        library stores: the host writes it after the number it sends. :meth:`ServedForm.shown_in`
        sets it.
    keeps_unit
        Whether the box shows ``unit`` under every *Units* setting. It is not served.
    lists
        Whether a text holds a list of values, each number of which is in ``unit``: the host's box
        wraps it onto more lines, and any other text is shown as written under every *Units*
        setting. It is served only where it holds.
    changed
        ``value`` where it is away from its default, ``override`` where it overrides a model's.
    refusal, tone
        Why the value is refused, shown at the field; ``blocks`` where the refusal stops a
        build, ``preview`` where it only warns.
    help
        What the field does, in a sentence or two: the host shows it in a box behind an (i)
        symbol by the field's name.
    term
        The id of the glossary's term that the label names: the host shows its meaning, with a
        link to the documentation, in the box behind the (i) symbol. It is served only where set.
    hint
        One sentence in sight under the box: a value, as what an empty box stands for or the
        largest it takes. What explains the field is its ``help``.
    held
        Why the field cannot be changed now: the host draws it disabled with the reason.
    aside
        One sentence set aside beside the field, as a value not applied.
    resets
        Whether the host offers a reset, which it sends through the tool's write.
    accepts
        A file's suffixes, as ``.pdb``, that the host's browser lists; every file where None.
    folder
        The folder on the workbench's computer a file's browser opens in.
    minimum, maximum
        A slider's or a range's ends, which it needs; written ``min`` and ``max``.
    lines
        The rows a code box shows, 6 where None.
    search
        Whether a choice is found by typing: the host draws a box that filters its choices.
    columns
        The columns a multiple choice's boxes stand in, 1 where None; 2 in a wide pane alone.

    A ``slider`` holds a number, a ``range`` its ``[low, high]``, a ``multi`` the values of
    its ``choices`` ticked, a ``code`` a text of several lines in a fixed-width box, and a
    ``colour`` its ``#rrggbb``.
    """

    model_config = ConfigDict(populate_by_name=True, serialize_by_alias=True)

    id: str
    label: str
    kind: Literal[
        "number", "text", "choice", "toggle", "file", "slider", "range", "multi", "code", "colour"
    ]
    value: Value | None
    unit: str | None = None
    reads: str | None = None
    keeps_unit: bool = Field(default=False, exclude=True)
    lists: bool = Field(default=False, exclude_if=lambda given: not given)
    choices: list[Choice] | None = None
    default: Value | None = None
    changed: Literal["value", "override"] | None = None
    refusal: str | None = None
    tone: Literal["blocks", "preview"] | None = None
    help: str | None = None
    terms: list[str] | None = None
    term: str | None = Field(default=None, exclude_if=lambda given: given is None)
    hint: str | None = None
    held: str | None = None
    aside: str | None = None
    step: float | None = None
    digits: int | None = None
    resets: bool = False
    accepts: list[str] | None = None
    folder: str | None = None
    minimum: float | None = Field(default=None, alias="min")
    maximum: float | None = Field(default=None, alias="max")
    lines: int | None = Field(default=None, ge=1, le=60)
    search: bool = False
    columns: Literal[1, 2] | None = None

    @model_validator(mode="after")
    def _shaped(self) -> Self:
        # A value of another shape than its kind's would be drawn as no control can hold it.
        ends = (self.minimum, self.maximum)
        if self.kind in ("slider", "range") and not (
            ends[0] is not None and ends[1] is not None and ends[0] < ends[1]
        ):
            raise ValueError(f"A {self.kind} needs min < max.")
        if self.columns is not None and self.kind != "multi":
            raise ValueError(f"A {self.kind} has no columns: only a multiple choice has.")
        for given in (self.value, self.default):
            if given is None:
                continue
            if self.kind == "range" and not _is_range(given):
                raise ValueError("A range's value is two numbers, low ≤ high.")
            if self.kind == "multi" and not (
                isinstance(given, list) and all(isinstance(each, str) for each in given)
            ):
                raise ValueError("A multiple choice's value is a list of its choices' values.")
            if self.kind == "colour" and not (
                isinstance(given, str) and COLOUR.fullmatch(given) is not None
            ):
                raise ValueError("A colour is # and six lower-case hex digits, such as #5b3fd6.")
            if isinstance(given, list) and self.kind not in ("range", "multi"):
                raise ValueError(f"A {self.kind}'s value is one value, not a list.")
        return self


def _is_range(value: Value) -> bool:
    if not isinstance(value, list) or len(value) != 2:
        return False
    low, high = value
    if isinstance(low, str | bool) or isinstance(high, str | bool):
        return False
    return low <= high


class Action(_Part):
    """A button of a note, a row or a section; the tool's write takes ``{action: id}``.

    Parameters
    ----------
    icon
        Draws the button as one of the host's icons, its label its name and its tooltip:
        ``remove``, a cross, or ``delete``, a bin. None draws the label.
    symbol
        Draws one of the host's icons before the label, which stays: ``python``, a code sign, or
        ``notebook``, a notebook and pen, as a view's strip draws the same action alone.
    primary
        Draws the button as the form's main action, in the accent.
    beside
        Puts the button beside the form's main action in the footer that stays in view, drawn
        plain; a form names one such action at most.
    held
        Why the action cannot run now: the host draws it disabled, with the reason under it.
    field
        A case path of the form's item: the host draws the action as a link that shows that
        field and focuses it, and writes nothing.
    confirm
        A question the host asks first, in its dialog: the write is sent only where the user
        confirms it.
    command
        A command of the workbench, ``<plugin>:<verb>``, the host runs with ``args`` in place of
        the write, as a link to another suite.
    """

    id: str
    label: str
    icon: Literal["remove", "delete"] | None = None
    symbol: Literal["python", "notebook"] | None = None
    primary: bool = False
    beside: bool = False
    held: str | None = None
    field: str | None = None
    confirm: str | None = None
    command: str | None = None
    args: dict[str, str] | None = None


class FormNote(_Part):
    """A note shown above a section's fields: its tone, title, sentences, list and actions.

    Parameters
    ----------
    terms
        The ids of the glossary's terms its sentences use: the host marks the first word of a
        sentence that starts with each.
    detail
        Sentences the host shows folded under *Details*, one click away, as a library's full
        message beside the note's own words.
    verdict
        Whether the note is the answer of the tool's checks, which the host shows in the
        properties pane's footer beside the tool's main action; ``ok`` where they passed.
    quiet
        Whether the host leaves the note unsaid as it changes, as a count that moves with each
        step of a run: a screen reader still reads it where it stands.
    """

    id: str
    tone: Literal["info", "ok", "warning", "error"]
    title: str | None = None
    lines: builtins.list[str] = Field(default_factory=builtins.list)
    list: builtins.list[str] | None = None
    terms: builtins.list[str] | None = None
    actions: builtins.list[Action] = Field(default_factory=builtins.list)
    detail: builtins.list[str] | None = None
    verdict: bool = False
    quiet: bool = False


class TableRow(_Part):
    """One row of a table: its label and lines, its fields, whether it is pressed, its actions.

    The keys of a folding row are served only where they are set.

    Parameters
    ----------
    pressed
        Where given, the row is a toggle: the host draws its label as a button, pressed where
        True, that runs its first action. None where the row is no toggle.
    group
        The group the row stands in, None for none: a header that folds its rows stands over
        each run of rows of one group.
    folds
        Whether the row is one line that opens in place: its switch, swatch, label and lines,
        then a chevron that shows its fields under it, one under another, and its actions.
    swatch
        The colours of a folding row's square, one stripe each, as ``#rrggbb``: an empty square
        for an empty list, and none where None.
    shown
        A folding row's switch, a ``toggle`` in its line, as whether what it stands for is drawn.
    """

    id: str
    label: str
    lines: list[str] = Field(default_factory=list)
    fields: list[FormField] = Field(default_factory=list)
    pressed: bool | None = None
    actions: list[Action] = Field(default_factory=list)
    group: str | None = None
    folds: bool = Field(default=False, exclude_if=lambda given: not given)
    swatch: list[str] | None = Field(default=None, exclude_if=lambda given: given is None)
    shown: FormField | None = Field(default=None, exclude_if=lambda given: given is None)

    @model_validator(mode="after")
    def _lined(self) -> Self:
        # The host draws a switch and a swatch in a folding row's line alone.
        if not self.folds and (self.swatch is not None or self.shown is not None):
            raise ValueError("Only a row that folds has a swatch or a switch in its line.")
        if self.shown is not None and self.shown.kind != "toggle":
            raise ValueError(f"A row's switch is a toggle, not a {self.shown.kind}.")
        return self


class FormTable(_Part):
    """A table the host draws as one box of rows, its columns' heads above them.

    Where ``folds``, its title is a button that folds its rows away and shows them again; where
    ``folded`` too, it opens folded. A table with no row says ``empty``, and draws ``next`` under
    it, the button that leads to what is missing.
    """

    id: str
    title: str | None = None
    columns: list[str] = Field(default_factory=list)
    rows: list[TableRow] = Field(default_factory=list)
    empty: str | None = None
    next: Action | None = None
    folds: bool = False
    folded: bool = False


class FormSection(_Part):
    """One section: its title, notes, fields, tables and actions, drawn in that order.

    Where ``folds``, its title is a button that folds away all but its notes and shows them
    again; where ``folded`` too, it opens folded, its notes shown.
    """

    title: str | None = None
    notes: list[FormNote] = Field(default_factory=list)
    fields: list[FormField] = Field(default_factory=list)
    tables: list[FormTable] = Field(default_factory=list)
    actions: list[Action] = Field(default_factory=list)
    folds: bool = False
    folded: bool = False


class ServedForm(_Part):
    """A served tool's form for one item: its sections.

    While the form is narrower than 400 px, every name stands above its box.
    """

    sections: list[FormSection]

    def shown_in(self, look: Look) -> Self:
        """Return the form with each field in the unit the user chose to read it in.

        A field in M or e shows its value, its default and its bounds in the unit ``look`` gives,
        and names it as the one a bare number is read in. A value that is no number, as an
        expression or a text a file holds in a number's place, stays as it is written.
        """

        def section(each: FormSection) -> FormSection:
            tables = [
                table.model_copy(update={"rows": [row(one) for one in table.rows]})
                for table in each.tables
            ]
            fields = [_field_in(field, look) for field in each.fields]
            return each.model_copy(update={"fields": fields, "tables": tables})

        def row(each: TableRow) -> TableRow:
            return each.model_copy(
                update={"fields": [_field_in(field, look) for field in each.fields]}
            )

        if look.units == "natural":
            return self
        return self.model_copy(update={"sections": [section(each) for each in self.sections]})


def _field_in(field: FormField, look: Look) -> FormField:
    symbol = field.unit or ""
    reads = READS.get(symbol)
    if reads is None or field.keeps_unit:
        return field

    def turned(value: Value | None) -> Value | None:
        if isinstance(value, list):
            numbers = [each for each in value if not isinstance(each, str)]
            return [look.converted(each, symbol) for each in numbers] if numbers else value
        if isinstance(value, bool) or value is None:
            return value
        if isinstance(value, str):
            return _listed_in(value, symbol, look) if field.lists else value
        return number(value)

    def number(value: float | None) -> float | None:
        return None if value is None else look.converted(value, symbol)

    return field.model_copy(
        update={
            "unit": look.unit(symbol)[0],
            "reads": reads,
            "value": turned(field.value),
            "default": turned(field.default),
            "minimum": number(field.minimum),
            "maximum": number(field.maximum),
            "step": number(field.step),
        }
    )


def _listed_in(text: str, symbol: str, look: Look) -> str:
    # An axis's list, each of its numbers in the unit shown. A bracket makes it one expression,
    # whose own commas part no values.
    parts = [part.strip() for part in text.split(",")]
    if "(" in text or not any(NUMBER.fullmatch(part) for part in parts):
        return text
    return ", ".join(
        f"{look.converted(float(part), symbol):.15g}" if NUMBER.fullmatch(part) else part
        for part in parts
    )


class ViewRef(_Part):
    """A view a tool opens: its kind, its subject, and where a newly opened one stands.

    ``beside`` puts the view in a second area, to the ``right`` of or ``down`` from the first,
    where the dock has one area; ``tab`` opens it as a tab of the area of the view named before
    it, which stays in front; None opens it as a tab of the active area.
    """

    kind: str
    subject: dict[str, str] = Field(default_factory=dict)
    beside: Literal["right", "down", "tab"] | None = None


class ToolEntry(_Part):
    """A suite's tool as its plugin's side lists it: its id, title, case paths and topics.

    Parameters
    ----------
    id
        ``<plugin>:<noun>``, the id the front end registers it under.
    paths
        The case paths its form holds, which a link to a field selects it by.
    topics
        The topics whose writes make the host read its form again.
    """

    id: str
    title: str
    paths: list[str] = Field(default_factory=list)
    topics: list[str] = Field(default_factory=list)


class ToolState(_Part):
    """What a tool's row in the project tree says of its part: a state and its word.

    Parameters
    ----------
    state
        ``none`` where the tool builds nothing, else whether its part is ``empty``, ``building``,
        ``built``, ``stale`` where what it was built from changed since, or ``blocked``; the host
        draws its glyph, and a bar while it builds.
    word
        The state in words, as the row's name says it.
    tip
        What the row's tooltip says of the state, as what makes it stale; its word where None.
    held
        True where the tool's form holds every value for this item, so that the item opens on its
        first tool that is not held; None where it does not.
    """

    state: Literal["none", "empty", "building", "built", "stale", "blocked"]
    word: str
    tip: str | None = None
    held: bool | None = None


def _numbers(value: object) -> Iterator[float]:
    if isinstance(value, list | tuple):
        for each in value:
            yield from _numbers(each)
    elif isinstance(value, int | float) and not isinstance(value, bool):
        yield value


def _worded(value: object) -> object:
    # A truth value in words, not as Python writes it.
    if isinstance(value, list | tuple):
        return [_worded(each) for each in value]
    return ("yes" if value else "no") if isinstance(value, bool) else value


def _recorded(value: object, unit: Unit | None, look: Look) -> str:
    name = "dimensionless" if unit is None else unit.pint if known(unit.pint) else unit.symbol

    def text(each: object) -> str:
        return look.words(each, name)

    numbers = list(_numbers(value))
    if len(numbers) > LISTED:
        return f"{len(numbers)} values, {text(min(numbers))} to {text(max(numbers))}"
    return text(_worded(value))


def record_section(stages: Sequence[tuple[str, Sequence[RecordRow]]], look: Look) -> FormSection:
    """Return the folded section *Record*: what each stage recorded, a table a stage (WB-148).

    ``stages`` is what `BuiltModel.stage_records` gives. Each value is written with the look's
    figures, style and units, a count with every digit, and stands under its name, so no head
    stands over the column; a table is titled by its stage where there are two.
    """
    return FormSection(
        title="Record",
        folds=True,
        folded=True,
        tables=[
            FormTable(
                id=f"record-{stage}",
                title=STAGE_TITLES.get(stage, stage) if len(stages) > 1 else None,
                columns=[],
                rows=[
                    TableRow(id=str(index), label=name, lines=[_recorded(value, unit, look)])
                    for index, (name, value, unit) in enumerate(rows)
                ],
            )
            for stage, rows in stages
        ],
    )
