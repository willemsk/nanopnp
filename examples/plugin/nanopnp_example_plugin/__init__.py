"""An example plugin of the nanopnp workbench: views, a suite with its kind, tools and a job."""

from __future__ import annotations

import time
from fractions import Fraction
from pathlib import Path
from typing import TYPE_CHECKING, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from nanopnp import __version__
from nanopnp.core.errors import InvalidValueError
from nanopnp.core.plugins import PluginKind, PluginSetting, PluginSuite, PluginTerm
from nanopnp.core.scaling import debye_length_nm
from nanopnp.gui.workbench import scenes
from nanopnp.gui.workbench.forms import (
    Action,
    Choice,
    FormField,
    FormNote,
    FormSection,
    ServedForm,
    ToolState,
)
from nanopnp.gui.workbench.scenes import Axis, Chart, Panel, Series
from nanopnp.io.variables import typed_number

if TYPE_CHECKING:
    from nanopnp import Registrar
    from nanopnp.api.project import Project
    from nanopnp.gui.workbench.interface import Context, Job

STATIC = Path(__file__).resolve().parent / "static"
"""The plugin's built front end, which ``npm run build`` writes and the wheel carries."""

CONCENTRATIONS_M = tuple(10.0 ** (-3 + k / 8) for k in range(25))
"""The concentrations the plot samples, 1 mM to 1 M, eight to a decade."""

TOPIC = "example:valence"
"""The topic the tool's write names: its form and a study's plot read again on it."""

VALENCE = "example.valence"
"""The tool's one field: the valence a study's plot is drawn for."""

VALENCES: dict[str, int] = {}
"""Each study's valence, by item, held while the server runs; a study absent draws 1:1."""

FORGET = "forget"
"""The tool's one action: every study's valence forgotten, which the workbench asks first."""

NOTE = "example:note"
"""The plugin's kind of item, a note: each is ``plugins/example/note/<name>.yaml`` in the project.

The note's tool, which its suite lists under each note, has the same id.
"""

NOTE_TOPIC = "example:note"
"""The topic a write to a note names: the note's form reads again on it."""

COUNT = "count"
"""The note's action: a job counting up to the setting *Count to*, which the queue lists."""

COUNTED = "example:count"
"""The channel each count is sent on, which the tab *Counts* listens to."""

COUNT_TO = "count-to"
"""The plugin's setting, ``example.count-to``: how far a note's count goes."""

COUNT_EVERY_S = 0.2
"""The time between two counts, in seconds."""

TAGS = {"pore": "Pore", "salt": "Salt", "protein": "Protein"}
"""The tags a note may carry, by value, with their labels."""

LEVEL_MOST = 10
"""The highest level and the top of a note's window: both run from 0."""


class NoteFile(BaseModel):
    """A note's file: its name and the five values its tool sets, one of each new kind of field."""

    model_config = ConfigDict(extra="forbid")

    name: str
    level: int = Field(default=5, ge=0, le=LEVEL_MOST)
    window: tuple[int, int] = (2, 8)
    tags: list[Literal["pore", "salt", "protein"]] = Field(default_factory=lambda: ["salt"])
    text: str = ""
    colour: str = Field(default="#2a78d6", pattern=r"^#[0-9a-f]{6}$")

    @model_validator(mode="after")
    def _window_inside(self) -> Self:
        low, high = self.window
        if not 0 <= low <= high <= LEVEL_MOST:
            raise ValueError(f"window: 0 ≤ low ≤ high ≤ {LEVEL_MOST}, not {low} to {high}.")
        return self


TEMPLATE = NoteFile(name="note").model_dump(mode="json", exclude={"name"})
"""A new note's values: each field's default."""

# Each field of a note's form: its key in the note's file, its label, its kind and what it adds.
NOTE_FIELDS: dict[str, tuple[str, str, dict[str, object]]] = {
    "level": ("Level", "slider", {"min": 0, "max": LEVEL_MOST, "step": 1}),
    "window": ("Window", "range", {"min": 0, "max": LEVEL_MOST, "step": 1}),
    "tags": (
        "Tags",
        "multi",
        {"choices": [Choice(value=value, label=label) for value, label in TAGS.items()]},
    ),
    "text": ("Text", "code", {"lines": 6, "help": "Plain text, such as a few lines of YAML."}),
    "colour": ("Colour", "colour", {}),
}


def summary(context: Context) -> dict[str, object]:
    """Return nanopnp's version, the open project's name and its studies."""
    project = context.project
    return {
        "nanopnp": __version__,
        "project": None if project is None else project.name,
        "studies": [] if project is None else list(project.items("study")),
    }


def debye(context: Context, valence: str = "1", study: str = "") -> dict[str, object]:
    """Return the plot of a z:z electrolyte's Debye length against its concentration.

    The shared plot, ``views:plot``, draws the scene; its table writes each value in the user's
    figures and number style. A ``study`` draws the valence its tool set, read again on its topic.
    """
    z = VALENCES.get(f"study/{study}", 1) if study else int(valence)
    lengths = tuple(debye_length_nm(c, valence=z) for c in CONCENTRATIONS_M)
    chart = Chart(
        (Panel(Axis("concentration (M)", "log"), Axis("Debye length (nm)", "log")),),
        (Series("debye", f"{z}:{z} electrolyte", CONCENTRATIONS_M, lengths, "#2a78d6"),),
        label=f"The Debye length of a {z}:{z} electrolyte against its concentration",
    )
    return scenes.plot(chart, look=context.look, topics=[TOPIC] if study else [])


def form(context: Context, item: str, tool: str) -> dict[str, object]:
    """Return a served tool's form: a note's five fields and *Count*, or a study's valence."""
    if tool == NOTE:
        return _note_form(context, item)
    valence = VALENCES.get(item)
    note = FormNote(
        id="about",
        tone="info",
        lines=[r"The plot draws the Debye length $\lambda_D$ of a $z{:}z$ electrolyte."],
    )
    field = FormField(
        id=VALENCE,
        label="Valence",
        kind="number",
        value=valence,
        default=1,
        hint="Empty: 1, a 1:1 electrolyte.",
        step=1,
        digits=0,
        changed=None if valence is None else "value",
        resets=True,
    )
    forget = Action(
        id=FORGET,
        label="Forget every valence…",
        confirm="Every study's plot goes back to a 1:1 electrolyte.",
        held=None if VALENCES else "No study has a valence set.",
    )
    section = FormSection(notes=[note], fields=[field], actions=[forget])
    return ServedForm(sections=[section]).model_dump(mode="json")


def states(context: Context, item: str = "") -> dict[str, object]:
    """Return the served tool's state on its row under the study ``item``: it builds nothing.

    With no item, each study's, by item, as the host reads them in one call.
    """
    if not item:
        project = context.project
        studies = () if project is None else project.items("study")
        return {f"study/{name}": states(context, f"study/{name}") for name in studies}
    z = VALENCES.get(item, 1)
    found = ToolState(state="none", word=f"a {z}:{z} electrolyte")
    return {"example:debye": found.model_dump(mode="json")}


def set_value(
    context: Context,
    root: str,
    item: str,
    tool: str,
    field: str | None = None,
    value: object = None,
    reset: bool = False,
    action: str | None = None,
) -> None:
    """Set or reset a note's value or count it; set the valence of a study's plot, or forget each.

    The valence comes as the text its box holds, read as a plain number; a valence outside 1 to 3
    is refused at the field, and an emptied box resets it.

    ``root`` names the project the page laid out: a write from a tab that shows another acts on
    nothing.
    """
    project = context.project
    if project is None or str(project.root) != root:
        raise InvalidValueError("This tab shows another project; reload it.")
    if tool == NOTE:
        _set_note(context, project, item, field, value, reset=reset, action=action)
        return
    if action == FORGET:
        VALENCES.clear()
        context.changed(TOPIC)
        return
    if field != VALENCE:
        raise InvalidValueError(f"The example's tool has no field named {field}.")
    number = typed_number(value) if isinstance(value, str) else value
    if reset or number is None:
        VALENCES.pop(item, None)
    elif isinstance(number, int | float | Fraction) and number in (1, 2, 3):
        VALENCES[item] = int(number)
    else:
        raise InvalidValueError("The valence is 1, 2 or 3.")
    context.changed(TOPIC)


def _note_form(context: Context, item: str) -> dict[str, object]:
    project = context.project
    if project is None:
        raise InvalidValueError("No project is open, so no note can be shown.")
    note = project.plugin_items.read(NOTE, item.partition("/")[2])
    fields = [
        FormField(
            id=f"example.{key}",
            label=label,
            kind=kind,
            value=note.get(key, TEMPLATE[key]),
            default=TEMPLATE[key],
            changed=None if note.get(key, TEMPLATE[key]) == TEMPLATE[key] else "value",
            resets=True,
            **extra,
        )
        for key, (label, kind, extra) in NOTE_FIELDS.items()
    ]
    count = Action(id=COUNT, label="Count", primary=True)
    return ServedForm(sections=[FormSection(fields=fields, actions=[count])]).model_dump(
        mode="json"
    )


def _set_note(
    context: Context,
    project: Project,
    item: str,
    field: str | None,
    value: object,
    *,
    reset: bool,
    action: str | None,
) -> None:
    name = item.partition("/")[2]
    if action == COUNT:
        _count(context, item, name)
        return
    key = (field or "").removeprefix("example.")
    if key not in NOTE_FIELDS:
        raise InvalidValueError(f"A note has no field named {field}.")
    note = project.plugin_items.read(NOTE, name)
    note[key] = TEMPLATE[key] if reset else value
    # The kind's model, NoteFile, refuses a value of the wrong shape; the file is then kept.
    project.plugin_items.write(NOTE, name, note)
    context.named(f"{'Reset' if reset else 'Set'} the {NOTE_FIELDS[key][0].lower()} of {name}")
    context.changed(NOTE_TOPIC)


def _count(context: Context, item: str, name: str) -> None:
    setting = context.setting(COUNT_TO)
    if isinstance(setting, bool) or not isinstance(setting, int | float):
        raise InvalidValueError(f"The setting Count to is {setting}, not a number.")
    most = int(setting)

    # The job runs in a thread of its own: it sends each count on the plugin's channel and stops
    # at the count after the user cancels it.
    def work(job: Job) -> None:
        for count in range(1, most + 1):
            if job.cancelled:
                return
            job.steps(count, most)
            job.send(COUNTED, {"note": name, "count": count, "of": most})
            time.sleep(COUNT_EVERY_S)

    context.queue(f"Count {name} to {most}", work, item=item, tool=NOTE)


def register(registrar: Registrar) -> None:
    """Register the plugin through the workbench plugins' door."""
    registrar.written_for(0)
    registrar.workbench_plugin(
        "example",
        STATIC,
        api=0,
        title="Example",
        reads={"summary": summary, "debye": debye, "form": form, "states": states},
        writes={"set": set_value},
        suites=[PluginSuite("example", "Example", "use", "example.svg", NOTE)],
        kinds=[
            PluginKind(
                NOTE,
                "Notes",
                "note",
                "notes",
                "example.svg",
                "example",
                model=NoteFile.model_validate,
                template=TEMPLATE,
            )
        ],
        settings=[
            PluginSetting(
                COUNT_TO,
                "Count to",
                "How far a note's Count goes, one count each 0.2 s.",
                "number",
                10,
                minimum=1,
                maximum=1000,
            )
        ],
        terms=[
            PluginTerm(
                "Example note",
                "An item the example plugin adds to a project: a file of five values and a count.",
            )
        ],
    )
