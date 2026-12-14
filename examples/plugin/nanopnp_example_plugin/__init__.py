"""An example plugin of the nanopnp workbench: a view, a plot, a served tool and its Python side."""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp import __version__
from nanopnp.core.errors import InvalidValueError
from nanopnp.core.scaling import debye_length_nm
from nanopnp.gui.workbench import scenes
from nanopnp.gui.workbench.forms import (
    Action,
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
    from nanopnp.gui.workbench.interface import Context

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
    """Return the served tool's form for the study ``item``: a note, the valence and an action."""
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
    """Set the valence of ``item``'s plot, reset it, or forget every study's.

    The valence comes as the text its box holds, read as a plain number; a valence outside 1 to 3
    is refused at the field, and an emptied box resets it.

    ``root`` names the project the page laid out: a write from a tab that shows another acts on
    nothing.
    """
    project = context.project
    if project is None or str(project.root) != root:
        raise InvalidValueError("This tab shows another project; reload it.")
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


def register(registrar: Registrar) -> None:
    """Register the plugin through the workbench plugins' door."""
    registrar.written_for(0)
    registrar.workbench_plugin(
        "example",
        STATIC,
        api=0,
        reads={"summary": summary, "debye": debye, "form": form, "states": states},
        writes={"set": set_value},
    )
