"""Physics' Python side: the reads that build its tools' forms and views, and its writes."""

from __future__ import annotations

import threading
from collections.abc import Iterator
from contextlib import contextmanager
from typing import TYPE_CHECKING, Any, Literal

from pydantic import ValidationError

from nanopnp.core.errors import InvalidValueError, NanopnpError, UnknownNameError
from nanopnp.core.quantities import unit_of
from nanopnp.gui.web.builds import REFUSED
from nanopnp.gui.web.fields import FIELDS, label_of, plain
from nanopnp.gui.web.physics import (
    CONCENTRATION,
    ELEMENTS,
    MODEL,
    NAMES,
    ORDERS,
    PERMITTIVITIES,
    SPECIES,
    STERIC,
    PhysicsModel,
    corrections_in_force,
    field_tex,
)
from nanopnp.gui.web.plane import ROLE_TITLES, mesh_stored
from nanopnp.gui.web.screens import CORRECTED, SUITES
from nanopnp.gui.workbench import scenes
from nanopnp.gui.workbench.forms import (
    Action,
    Choice,
    FormField,
    FormNote,
    FormSection,
    FormTable,
    ServedForm,
    TableRow,
    ToolEntry,
)
from nanopnp.io.case_paths import UnknownCasePathError, schema_default
from nanopnp.io.models import exposable_paths, read_model_file
from nanopnp.io.switches import SWITCHES
from nanopnp.mesh.ingest import BOUNDARY_VOCABULARY
from nanopnp.physics.registry import case_model, declaration, role_conditions
from nanopnp.physics.terms import CONDITIONS, symbols_in, written
from nanopnp.pipeline.checks import APPLIED_WALLS, options_at
from nanopnp.post.definitions import DefinitionError, field_names

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.project import Project
    from nanopnp.core.plugins import Handler
    from nanopnp.gui.web.screens import Tool
    from nanopnp.gui.workbench.interface import Context
    from nanopnp.gui.workbench.opened import Opened
    from nanopnp.io.models import ExposedValue

__all__ = ["NAME", "TOPIC", "PhysicsSide"]

NAME = "physics"
"""The plugin Physics' front end reads and writes through."""

TOPIC = "physics:model"
"""The topic a write of a physics model names; Physics' forms and views read again on it."""

FILE_TOPICS = ("frame:project", "frame:changes", "frame:problems")
"""The frame's topics a write of a model's file names beside :data:`TOPIC`."""

SCENE_TOPICS = (TOPIC, "frame:queue")
"""The topics on which Physics' views read their scenes again."""

SHOWN_IN = "shown-in"
MESH = "mesh"
EXPOSE = "expose"
WALL_CHARGE = "boundary_conditions.wall_charge_C_m2"
WALL_DISTANCE = ("numerics.wall_distance.sources", "numerics.wall_distance.max_distance_nm")
UNLISTED = "Not listed while the study cannot run"
STRAY = "Not a field of this model"
NOT_APPLIED = "Not applied in this release."
UNLOADED = "The model's file does not load. Correct it, and its values can be set here."
COMPOSER = (
    "Later: the composer builds a model from registered terms. It comes in a later phase. Until "
    "then, choose a registered model."
)
CANNOT_RUN = "The shown study cannot run with the model"
UNITS = {"molar": "M", "volt": "V", "kelvin": "K", "nanometre": "nm", "dimensionless": ""}
"""The symbol each unit an exposed value names in words is written with; none for a ratio."""
TERMS = {
    MODEL: ["physics-model"],
    SHOWN_IN: ["study"],
    EXPOSE: ["exposed-value"],
    **{record.path: ["switch"] for record in SWITCHES},
}
"""The glossary's terms each field names."""


class PhysicsSide:
    """Physics' reads and writes, each over the project ``opened`` holds when it is called.

    A read takes the item, ``physics/<name>``, or the model's name, and a write the folder of the
    project its page laid out, ``root``: one that names another project acts on nothing. What is
    shown, the study a model is shown in, the boundary picked and the mesh, is held here by
    project and model: every tab shares it, and a restart forgets it.
    """

    def __init__(self, opened: Opened) -> None:
        self.opened = opened
        self.lock = threading.Lock()
        self.shown_in: dict[tuple[str, str], str] = {}
        self.picked: dict[tuple[str, str], str] = {}
        self.meshed: set[tuple[str, str]] = set()
        # An exposed value's range typed at one end, held until the other end is typed.
        self.ends: dict[tuple[str, str, str], tuple[float | None, float | None]] = {}

    # -- the model a call names ------------------------------------------------------------

    def model(self, context: Context, item: str) -> PhysicsModel:
        """Return the physics model ``item`` names, shown in the study this side holds for it."""
        project = context.project
        if project is None:
            raise InvalidValueError("No project is open. Open or create one first.")
        name = item.removeprefix(f"{NAME}/")
        if name not in project.items("physics"):
            raise UnknownNameError(f"The project has no physics model {name!r}.")
        with self.lock:
            shown_in = self.shown_in.get((str(project.root), name))
        return PhysicsModel(project, name, self.opened.bench.queue, shown_in=shown_in)

    def _key(self, model: PhysicsModel) -> tuple[str, str]:
        return str(model.project.root), model.name

    def look(self, model: PhysicsModel) -> tuple[str | None, bool]:
        """Return the boundary picked on the model's map, or None, and whether its mesh shows."""
        key = self._key(model)
        with self.lock:
            return self.picked.get(key), key in self.meshed

    # -- the reads ---------------------------------------------------------------------------

    def tools(self, context: Context) -> object:
        """Return Physics' tools in their order, each with its title, case paths and topics."""
        return [
            ToolEntry(
                id=f"{NAME}:{tool.id}",
                title=tool.title,
                paths=[*tool.fields, *tool.parts, *tool.conditional],
                topics=[TOPIC],
            ).model_dump(mode="json")
            for tool in _suite_tools()
        ]

    def pane(self, context: Context, item: str, tool: str) -> object:
        """Return the form of ``tool`` for the physics model ``item``."""
        found = _tool(tool)
        model = self.model(context, item)
        with model.keyed_once():
            picked, meshed = self.look(model)
            sections = _Form(self, model, found, picked, meshed).sections()
        return ServedForm(sections=sections).model_dump(mode="json")

    def equations(self, context: Context, model: str, **_view: str) -> object:
        """Return the equations' scene of the physics model ``model``."""
        shown = self.model(context, model)
        with shown.keyed_once():
            return _equations(shown)

    def electrolyte(self, context: Context, model: str, **_view: str) -> object:
        """Return the plot's scene of the electrolyte's corrections of ``model``."""
        shown = self.model(context, model)
        with shown.keyed_once():
            return scenes.plot(shown.chart(), look=context.look, topics=SCENE_TOPICS)

    def conditions(self, context: Context, model: str, **_view: str) -> object:
        """Return the map's scene of the boundaries ``model`` sets, on the shown study's plane."""
        shown = self.model(context, model)
        picked, meshed = self.look(shown)
        with shown.keyed_once():
            plane = shown.plane(pick=picked, mesh=meshed)
            return scenes.from_plane(
                plane,
                look=context.look,
                title=f"Conditions, {shown.name}",
                marks=f"{NAME}/marks",
                topics=SCENE_TOPICS,
            )

    def marks(self, context: Context, model: str, **_view: str) -> object:
        """Return the conditions map's marks: the write that picks a boundary, and its context."""
        shown = self.model(context, model)
        return scenes.marks(
            writes={"pick": f"{NAME}/pick"},
            topics=[TOPIC],
            context={"root": str(shown.project.root), "model": shown.name},
        )

    def names(self, context: Context, model: str, **_view: str) -> object:
        """Return the table of the names a formula reads ``model``'s fields by."""
        shown = self.model(context, model)
        columns = ("Name", "Library name", "Field")
        with shown.keyed_once():
            resolved, keys, words = shown.named_fields()
        if resolved is None:
            note = f"{CANNOT_RUN}. Its problem is shown in the tool's form."
            return scenes.table("Variable names", columns, [], notes=[note], topics=SCENE_TOPICS)
        try:
            read = field_names(keys, resolved.document.physics.names)
            library = field_names(keys, {})
        except DefinitionError as error:
            return scenes.table(
                "Variable names", columns, [], notes=[str(error)], topics=SCENE_TOPICS
            )
        rows = [(read[key], library[key], words.get(key, key)) for key in keys]
        return scenes.table("Variable names", columns, rows, topics=SCENE_TOPICS)

    def exposed(self, context: Context, model: str, **_view: str) -> object:
        """Return the table of the values ``model`` exposes: each field's label, then its name."""
        shown = self.model(context, model)
        listed = _exposed(shown)
        rows = [
            (
                label_of(entry.path),
                entry.name,
                _value_text(context, entry.default),
                UNITS.get(entry.unit, entry.unit),
                _range(entry.low, entry.high),
            )
            for entry in listed or ()
        ]
        return scenes.table(
            "Exposed values",
            ("Value", "Name", "Model's value", "Unit", "Range"),
            rows,
            notes=[] if rows else [_none_exposed(listed)],
            topics=SCENE_TOPICS,
        )

    # -- the writes --------------------------------------------------------------------------

    def set(
        self,
        context: Context,
        root: str,
        item: str,
        tool: str,
        field: str | None = None,
        value: object = None,
        reset: bool = False,
        action: str | None = None,
    ) -> object:
        """Set ``field``, reset it, or run ``action``, in ``tool``'s form of ``item``."""
        project = _project(context, root)
        _tool(tool)
        model = self.model(context, item)
        with _refused(project, field):
            if action is not None:
                self._act(context, model, action)
            elif field is None:
                raise InvalidValueError("A write of a form names a field or an action.")
            else:
                self._write(context, model, field, None if reset else value, reset=reset)
        return True

    def pick(self, context: Context, root: str, model: str, id: str | None = None) -> object:
        """Pick the boundary ``id`` on ``model``'s map, or none; the one picked again unpicks.

        An ``id`` that names no boundary, as a click inside a region sends, picks none.
        """
        _project(context, root)
        shown = self.model(context, model)
        return self._pick(context, shown, id)

    def _pick(self, context: Context, model: PhysicsModel, role: str | None) -> str | None:
        key = self._key(model)
        with self.lock:
            if role is None or role not in BOUNDARY_VOCABULARY or self.picked.get(key) == role:
                self.picked.pop(key, None)
            else:
                self.picked[key] = role
            picked = self.picked.get(key)
        context.changed(TOPIC)
        return picked

    def _act(self, context: Context, model: PhysicsModel, action: str) -> None:
        verb, _, what = action.partition(":")
        if verb == "undo":
            refused = model.undo()
            _file_changed(context)
            if refused:
                raise InvalidValueError("; ".join(refused))
        elif verb == "dismiss":
            model.forget()
            context.changed(TOPIC)
        elif verb == "pick" and what:
            self._pick(context, model, what)
        elif verb == "remove" and what:
            self._rename(context, model, what, "")
        elif verb == "unexpose" and what:
            model.project.models.set_exposed("physics", model.name, what, False)
            with self.lock:
                self.ends.pop((*self._key(model), what), None)
            _file_changed(context)
        else:
            raise InvalidValueError(f"Physics' forms have no action {action!r}.")

    def _write(
        self, context: Context, model: PhysicsModel, field: str, value: object, *, reset: bool
    ) -> None:
        key = self._key(model)
        if field == SHOWN_IN:
            studies = model.project.items("study")
            with self.lock:
                if isinstance(value, str) and value in studies:
                    self.shown_in[key] = value
                elif value is None:
                    self.shown_in.pop(key, None)
                else:
                    raise InvalidValueError(f"The project has no study {value!r}.")
            context.changed(TOPIC)
            return
        if field == MESH:
            with self.lock:
                self.meshed.discard(key)
                if value:
                    self.meshed.add(key)
            context.changed(TOPIC)
            return
        if field == EXPOSE:
            if not isinstance(value, str) or value not in exposable_paths("physics"):
                raise InvalidValueError(f"A physics model cannot expose {value!r}.")
            model.project.models.set_exposed("physics", model.name, value, True)
        elif field.startswith("exposed:"):
            self._expose(model, field, value)
        elif field == MODEL:
            model.choose(str(_default(MODEL) if value is None else value))
        elif field in ORDERS:
            self._orders(model, field, value)
        elif field.startswith(f"{PERMITTIVITIES}."):
            self._material(model, field.removeprefix(f"{PERMITTIVITIES}."), value)
        elif field.startswith(f"{NAMES}."):
            self._rename(context, model, field.removeprefix(f"{NAMES}."), value or "")
            return
        elif field in _paths():
            if value is None and model.own(field) is None:
                return
            model.project.models.set_value("physics", model.name, field, _typed(field, value))
        else:
            raise InvalidValueError(f"Physics' forms have no field {field!r}.")
        model.dismiss()
        _file_changed(context)

    def _orders(self, model: PhysicsModel, field: str, value: object) -> None:
        # The two orders are equal or the study refuses them: the other follows, once written.
        models = model.project.models
        if value is None:
            for each in ORDERS:
                if model.own(each) is not None:
                    models.set_value("physics", model.name, each, None)
            return
        models.set_value("physics", model.name, field, str(value))
        other = ORDERS[1 - ORDERS.index(field)]
        if model.shown(field) == value and model.shown(other) != value:
            models.set_value("physics", model.name, other, str(value))

    def _material(self, model: PhysicsModel, solid: str, value: object) -> None:
        held = model.own(PERMITTIVITIES)
        mapping = dict(held) if isinstance(held, dict) else {}
        if isinstance(value, int | float) and not isinstance(value, bool):
            mapping[solid] = float(value)
        elif value is None:
            if solid not in mapping:
                return
            mapping.pop(solid)
        else:
            raise InvalidValueError(f"The permittivity of the {solid} is a number, not {value!r}.")
        model.project.models.set_value("physics", model.name, PERMITTIVITIES, mapping or None)

    def _rename(self, context: Context, model: PhysicsModel, library: str, name: object) -> None:
        if not isinstance(name, str):
            raise InvalidValueError(f"A field's name is a word, not {name!r}.")
        table = model.names_table()
        table[library] = name.strip()
        kept = {key: value for key, value in table.items() if value and value != key}
        if not kept and model.own(NAMES) is None:
            return
        model.project.models.set_value("physics", model.name, NAMES, kept or None)
        model.dismiss()
        _file_changed(context)

    def _expose(self, model: PhysicsModel, field: str, value: object) -> None:
        _, path, part = field.split(":", 2) if field.count(":") == 2 else ("", "", "")
        entry = next((each for each in _exposed(model) or () if each.path == path), None)
        if entry is None:
            raise InvalidValueError(f"The model does not expose {path!r}.")
        held = (*self._key(model), path)
        if part == "name":
            label = None if value is None else str(value).strip()
            if label == "":
                raise InvalidValueError("An exposed value's name cannot be blank.")
            span = None if entry.low is None or entry.high is None else (entry.low, entry.high)
            model.project.models.set_exposed(
                "physics", model.name, path, True, label=label, span=span
            )
            return
        if part not in ("low", "high"):
            raise InvalidValueError(f"An exposed value has no {part!r}.")
        if value is not None and (not isinstance(value, int | float) or isinstance(value, bool)):
            raise InvalidValueError(f"An end of a range is a number, not {value!r}.")
        with self.lock:
            low, high = self.ends.get(held, (entry.low, entry.high))
            low, high = (value, high) if part == "low" else (low, value)
            if (low is None) != (high is None):
                # A range is written whole: the end typed waits for the other.
                self.ends[held] = (low, high)
                return
            self.ends.pop(held, None)
        span = None if low is None or high is None else (float(low), float(high))
        model.project.models.set_exposed(
            "physics", model.name, path, True, label=entry.name, span=span
        )

    def reads(self) -> dict[str, Handler]:
        """Return the reads by the names the page calls them by."""
        return {
            "tools": self.tools,
            "pane": self.pane,
            "equations": self.equations,
            "electrolyte": self.electrolyte,
            "conditions": self.conditions,
            "marks": self.marks,
            "names": self.names,
            "exposed": self.exposed,
        }

    def writes(self) -> dict[str, Handler]:
        """Return the writes by the names the page calls them by."""
        return {"set": self.set, "pick": self.pick}


# One tool's form of one model, read once: the sections the host draws.
class _Form:
    def __init__(
        self,
        side: PhysicsSide,
        model: PhysicsModel,
        tool: Tool,
        picked: str | None,
        meshed: bool,
    ) -> None:
        self.side = side
        self.model = model
        self.tool = tool
        self.picked = picked
        self.meshed = meshed
        self.loads = bool(model.body())
        try:
            listed = model.project.changes("physics", model.name)
        except (*REFUSED, OSError):
            listed = ()
        self.changes = {change.path: change.kind for change in listed}
        problem = model.problem()
        self.problem = problem
        self.card = None if problem is None else model.card(problem)

    def sections(self) -> list[FormSection]:
        """Return the form: what it is shown in and its notes, then the tool's own sections."""
        drawn = getattr(self, f"_{self.tool.id}")()
        return [self.head(), self.notes(), *drawn]

    # -- the head --------------------------------------------------------------------------

    def head(self) -> FormSection:
        studies = self.model.project.items("study")
        within = self.model.within()
        shown_in = FormField(
            id=SHOWN_IN,
            label="Shown in",
            kind="choice",
            value=within,
            choices=[Choice(value=study, label=study) for study in studies],
            terms=TERMS[SHOWN_IN],
            held=None if studies else "No study. The model is shown over the continuum model.",
            help="The study the model is shown in: its values are read inside it.",
        )
        return FormSection(fields=[shown_in])

    def notes(self) -> FormSection:
        notes = [FormNote(id="status", tone="info", lines=[self.model.status()])]
        if self.problem is not None and self.card is not None:
            lead = self.model.lead(self.card.path)
            message = plain(self.problem.message)
            notes.append(
                FormNote(
                    id="problem",
                    tone=self.card.tone,
                    title=self.card.title,
                    lines=[lead, message] if lead and lead != message else [message],
                )
            )
        return FormSection(notes=notes)

    # -- a field ---------------------------------------------------------------------------

    def field(self, path: str, *, label: str | None = None) -> FormField:
        model = self.model
        spec = FIELDS[path]
        own = model.own(path)
        shown = model.shown(path)
        options = [str(option) for option in options_at(path) or ()]
        held = self.held(path)
        hint = model.hint(path)
        if hint is None and spec.hint and shown is None:
            hint = spec.hint
        value: Any
        kind: Literal["number", "text", "choice", "toggle"]
        choices = None
        if spec.kind == "switch":
            kind, value = "toggle", bool(shown)
        elif spec.kind == "number":
            kind = "number"
            value = (
                shown if isinstance(shown, int | float) and not isinstance(shown, bool) else None
            )
        elif spec.kind == "list":
            kind, value = "text", model.ions() or "none set"
            held = held or "The parameter set gives the ions."
        elif options:
            kind, value = "choice", None if shown is None else str(shown)
            if value is not None and value not in options:
                options.append(value)
            applied = APPLIED_WALLS.get(path)
            choices = [
                Choice(
                    value=option,
                    label=option.replace("_", " "),
                    held=None if applied is None or option == applied else NOT_APPLIED,
                )
                for option in options
            ]
        else:
            kind, value = "text", None if shown is None else str(shown)
        if path.startswith("electrolyte.corrections.") and path.endswith(
            (".concentration", ".wall")
        ):
            base = path.rpartition(".")[0]
            if model.shown(f"{base}.model") == "none":
                held = held or "The correction is none: no part of it applies."
        return FormField(
            id=path,
            label=label or spec.label,
            kind=kind,
            value=value,
            unit=spec.unit or None,
            choices=choices,
            default=_shown_default(path),
            changed=self.changes.get(path),
            terms=TERMS.get(path),
            hint=hint,
            held=held,
            aside=model.aside(path),
            resets=own is not None,
            **self.refusal(path),
        )

    def held(self, path: str) -> str | None:
        if not self.loads:
            return UNLOADED
        return self.model.held(
            path, where="above" if self.tool.id == "equations" else "in Equations"
        )

    def refusal(self, path: str) -> dict[str, Any]:
        """Return the field's refusal and its tone where the shown study's problem names it."""
        if self.card is None or self.card.path != path:
            return {}
        unset = self.model.own(path) is None and _default(path) is None
        return {
            "refusal": "Type a value." if unset else "Change this value.",
            "tone": "blocks" if self.card.tone == "error" else "preview",
        }

    # -- each tool's sections ----------------------------------------------------------------

    def _equations(self) -> list[FormSection]:
        model = self.model
        chosen = model.chosen()
        notes = []
        if chosen is not None:
            notes.append(
                FormNote(
                    id="chosen",
                    tone="info",
                    title=chosen.title,
                    lines=["These values changed:" if chosen.lines else "No other value changed."],
                    list=list(chosen.lines) or None,
                    actions=[
                        Action(id="undo", label="Undo"),
                        Action(id="dismiss", label="Dismiss"),
                    ],
                )
            )
        switches = [record.path for record in SWITCHES]
        rest = [path for path in self.tool.fields if path not in (MODEL, *switches)]
        return [
            FormSection(title="Model", fields=[self.field(MODEL)], notes=notes),
            FormSection(title="Switches", fields=[self.field(path) for path in switches]),
            FormSection(
                title="Elements and stabilisation", fields=[self.field(path) for path in rest]
            ),
            FormSection(
                notes=[
                    FormNote(id="composer", tone="info", lines=[COMPOSER], terms=["later-phase"])
                ]
            ),
        ]

    def _electrolyte(self) -> list[FormSection]:
        rows = []
        for name in CORRECTED:
            paths = [
                f"electrolyte.corrections.{name}.{part}"
                for part in ("model", "concentration", "wall")
            ]
            rows.append(
                TableRow(
                    id=name,
                    label=name.capitalize(),
                    fields=[
                        self.field(paths[0], label=f"{name.capitalize()} correction"),
                        self.field(paths[1], label=f"{name.capitalize()}, bulk part"),
                        self.field(paths[2], label=f"{name.capitalize()}, wall part"),
                    ],
                )
            )
        corrections = FormTable(
            id="corrections",
            title="Corrections",
            columns=["Property", "Model", "Bulk", "Wall"],
            rows=rows,
        )
        return [
            FormSection(
                title="Electrolyte", fields=[self.field(path) for path in self.tool.fields]
            ),
            FormSection(title="Corrections", tables=[corrections]),
            FormSection(title="Steric flux", fields=[self.field(path) for path in STERIC]),
            FormSection(
                title="Distance to the wall", fields=[self.field(path) for path in WALL_DISTANCE]
            ),
        ]

    def _conditions(self) -> list[FormSection]:
        model = self.model
        resolved = model.resolved()
        geometry = None if resolved is None else resolved.document.geometry
        fields = [self.field(path) for path in self.tool.fields if path != PERMITTIVITIES]
        if geometry is not None and geometry.pore is not None:
            # A wall charge is read beside an idealised pore alone.
            fields.append(self.field(WALL_CHARGE))
        stored = mesh_stored(resolved, model.stored())
        mesh = FormField(
            id=MESH,
            label="Show mesh",
            kind="toggle",
            value=stored and self.meshed,
            held=None
            if stored
            else "The shown study cannot run, so no mesh is shown."
            if resolved is None
            else "No mesh is stored for the shown study. Build it in Continuum \u203a Mesh.",
        )
        return [
            FormSection(fields=fields),
            FormSection(title="Solid permittivities", tables=[self.solids()]),
            FormSection(title="Boundaries", fields=[mesh], tables=list(self.roles())),
        ]

    def solids(self) -> FormTable:
        held = self.model.own(PERMITTIVITIES)
        given = held if isinstance(held, dict) else {}
        reason = self.held(PERMITTIVITIES)
        rows = []
        for solid in self.model.solids():
            path = f"{PERMITTIVITIES}.{solid}"
            number = given.get(solid)
            rows.append(
                TableRow(
                    id=solid,
                    label=solid,
                    fields=[
                        FormField(
                            id=path,
                            label=f"{FIELDS[PERMITTIVITIES].label}, {solid}",
                            kind="number",
                            value=number if isinstance(number, int | float) else None,
                            hint=None if solid in given else "not set",
                            changed="value" if solid in given else None,
                            held=reason,
                            aside=self.model.aside(PERMITTIVITIES),
                            resets=solid in given,
                            **self.refusal(path),
                        )
                    ],
                )
            )
        return FormTable(
            id="solids",
            title=FIELDS[PERMITTIVITIES].label,
            columns=["Solid", "Relative permittivity"],
            rows=rows,
            empty="The pore has no solid.",
        )

    def roles(self) -> Iterator[FormTable]:
        resolved = self.model.resolved()
        empty = f"{CANNOT_RUN}, so no role is shown."
        roles: dict[str, dict[str, str]] = {}
        if resolved is not None:
            try:
                roles = role_conditions(case_model(resolved), resolved.ground)
            except (NanopnpError, KeyError, ValueError) as error:
                empty = f"The roles cannot be read: {error}"
        rows = []
        for name, texts in roles.items():
            title = ROLE_TITLES.get(name, name.capitalize())
            if resolved is not None and name == resolved.ground:
                title = f"{title}, grounded"
            # A condition names its field; one written alike for each ion shows once.
            lines = dict.fromkeys(
                f"${latex or field_tex(field)}$ {words}"
                for field, text in texts.items()
                for latex, words in [CONDITIONS.get(text, ("", text))]
            )
            rows.append(
                TableRow(
                    id=name,
                    label=title,
                    lines=list(lines),
                    pressed=self.picked == name,
                    actions=[Action(id=f"pick:{name}", label=f"Pick {title.lower()}")],
                )
            )
        yield FormTable(
            id="roles",
            title="Boundaries",
            columns=["Boundary conditions"],
            rows=rows,
            empty=empty,
        )
        used = [field_tex(name) for texts in roles.values() for name in texts]
        used += [
            CONDITIONS.get(text, ("", text))[0]
            for texts in roles.values()
            for text in texts.values()
        ]
        yield FormTable(
            id="symbols",
            title="Symbols",
            columns=["Symbol"],
            rows=[
                TableRow(id=symbol.tex, label=_symbol_line(symbol.tex, symbol.meaning, symbol.unit))
                for symbol in symbols_in(used)
            ],
            empty="No condition is shown.",
        )

    def _names(self) -> list[FormSection]:
        model = self.model
        _, keys, words = model.named_fields()
        table = model.names_table()
        try:
            library = field_names(keys, {})
        except DefinitionError:
            library = {}
        notes = []
        aside = model.aside(NAMES)
        if aside is not None:
            notes.append(FormNote(id="aside", tone="info", lines=[aside]))
        if not library:
            notes.append(
                FormNote(
                    id="unlisted",
                    tone="info",
                    lines=[f"{CANNOT_RUN}, so its fields are not listed."],
                )
            )
        rows = []
        for key, name in library.items():
            unit = unit_of(key)
            said = words.get(key, key)
            rows.append(self.name_row(name, said, table, unit.symbol if unit else None))
        for name in table:
            if name not in library.values():
                rows.append(self.name_row(name, None if library else UNLISTED, table))
        names = FormTable(
            id="names",
            title=FIELDS[NAMES].label,
            columns=["Field", "Name"],
            rows=rows,
            empty="No field is listed.",
        )
        return [FormSection(notes=notes, tables=[names])]

    def name_row(
        self, library: str, what: str | None, table: dict[str, str], unit: str | None = None
    ) -> TableRow:
        """Return one field's row: what it is, its library name, and the model's name of it.

        ``what`` is None for a name of the table that no field of the model has. The library's
        name is said once, under the field; the box's reset gives it back.
        """
        path = f"{NAMES}.{library}"
        reason = UNLOADED if not self.loads else None if what else STRAY
        box = FormField(
            id=path,
            label=f"Name of {library}",
            kind="text",
            value=table.get(library),
            unit=unit,
            changed="value" if library in table else None,
            held=reason,
            resets=library in table and what is not None,
            **self.refusal(path),
        )
        actions = [] if what else [Action(id=f"remove:{library}", label="Remove", icon="delete")]
        return TableRow(
            id=library, label=what or STRAY, lines=[library], fields=[box], actions=actions
        )

    def _exposed(self) -> list[FormSection]:
        model = self.model
        listed = _exposed(model)
        taken = {entry.path for entry in listed or ()}
        offered = [path for path in exposable_paths("physics") if path not in taken]
        usable = self.loads and listed is not None
        expose = FormField(
            id=EXPOSE,
            label="Expose",
            kind="choice",
            value=None,
            choices=[Choice(value=path, label=label_of(path)) for path in offered],
            terms=TERMS[EXPOSE],
            held=None
            if usable and offered
            else UNLOADED
            if not usable
            else "Every value the model can expose is listed.",
            help="A value to list first for the studies that use the model.",
        )
        fitted = model.fitted()
        rows = []
        for entry in listed or ():
            label = label_of(entry.path)
            unit = UNITS.get(entry.unit, entry.unit)
            with self.side.lock:
                low, high = self.side.ends.get(
                    (*self.side._key(model), entry.path), (entry.low, entry.high)
                )
            lines = []
            if entry.path == CONCENTRATION and fitted is not None:
                lines.append(
                    f"The corrections are fitted from {fitted[0]:g} to {fitted[1]:g} {unit}."
                )
            rows.append(
                TableRow(
                    id=entry.path,
                    label=label,
                    lines=lines,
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
                            hint="any",
                            resets=low is not None,
                        ),
                        FormField(
                            id=f"exposed:{entry.path}:high",
                            label=f"Highest {label}",
                            kind="number",
                            value=high,
                            unit=unit or None,
                            hint="any",
                            resets=high is not None,
                        ),
                    ],
                    actions=[
                        Action(id=f"unexpose:{entry.path}", label="Stop exposing", icon="remove")
                    ],
                )
            )
        values = FormTable(
            id="exposed",
            title="Exposed values",
            columns=["Value", "Name", "From", "To"],
            rows=rows,
            empty=_none_exposed(listed),
        )
        return [FormSection(fields=[expose], tables=[values])]


# Return the equations' scene: the blocks in force, then what is not, symbols and fields.
def _equations(model: PhysicsModel) -> dict[str, Any]:
    name = str(model.shown(MODEL))
    try:
        declared = declaration(name)
    except UnknownNameError:
        return scenes.equations(
            (), lists=[("Model", [f"No model has the name {name}."])], topics=SCENE_TOPICS
        )
    driver = (
        "average" if "electrolyte.driver" in declared.unread else model.shown("electrolyte.driver")
    )
    shown = written(
        declared.terms,
        lambda term: model.term_state(term) is None,
        constant=model.constant(),
        driver="ionic_strength" if driver == "ionic_strength" else "average",
    )
    # A term's clause and its verifying case are the specification's: a user reads neither.
    off = [(term, model.term_state(term)) for term in declared.terms]
    lists: list[tuple[str, list[str]]] = []
    if any(why for _, why in off):
        lists.append(
            (
                "Terms not used",
                [
                    why if why.startswith(term.name) else f"{term.name}: {why}"
                    for term, why in off
                    if why
                ],
            )
        )
    texts = [item.equation for item in shown]
    texts += [each for item in shown for each in (*item.defines, *item.notes)]
    tables: list[tuple[str, str, list[str], list[list[str]]]] = [
        (
            "symbols",
            "Symbols",
            ["Symbol", "Meaning", "Unit"],
            [[f"${symbol.tex}$", symbol.meaning, symbol.unit] for symbol in symbols_in(texts)],
        )
    ]
    resolved = model.resolved()
    if resolved is None:
        lists.append(
            (
                "Fields",
                [
                    f"{CANNOT_RUN}. The fields are not shown. The equations use the switches "
                    "of the model."
                ],
            )
        )
        return scenes.equations(shown, lists=lists, tables=tables, topics=SCENE_TOPICS)
    try:
        built = case_model(resolved)
    except (NanopnpError, KeyError, ValueError) as error:
        lists.append(("Fields", [f"The model does not build: {plain(str(error))}"]))
        return scenes.equations(shown, lists=lists, tables=tables, topics=SCENE_TOPICS)
    tables.append(
        (
            "fields",
            "Fields",
            ["Field", "Element", "Order", "Domain"],
            [
                [
                    f"${field_tex(field.name)}$",
                    ELEMENTS.get(field.element, field.element),
                    f"P{field.order}",
                    "every domain" if field.domain is None else field.domain.replace("|", ", "),
                ]
                for field in built.fields
            ],
        )
    )
    lists.append(("Corrections used", corrections_in_force(resolved) or ["No correction is used."]))
    lists.append(("Stabilisation", [resolved.stabilisation]))
    return scenes.equations(shown, lists=lists, tables=tables, topics=SCENE_TOPICS)


def _suite_tools() -> tuple[Tool, ...]:
    return next(each for each in SUITES if each.id == NAME).tools


def _tool(tool: str) -> Tool:
    noun = tool.removeprefix(f"{NAME}:")
    found = next((each for each in _suite_tools() if each.id == noun), None)
    if found is None:
        raise UnknownNameError(f"Physics has no tool {tool!r}.")
    return found


def _paths() -> frozenset[str]:
    return frozenset(
        path
        for tool in _suite_tools()
        for path in (*tool.fields, *tool.parts, *tool.conditional)
        if path not in (SPECIES, PERMITTIVITIES, NAMES)
    )


def _project(context: Context, root: str | None) -> Project:
    current = context.project
    if current is None:
        raise InvalidValueError("No project is open. Open or create one first.")
    # A write that names no project cannot be told from a stale tab's, so it is refused too.
    if root != str(current.root):
        raise InvalidValueError("This tab shows another project; reload it.")
    return current


# Refuse a write's failure as a value refused, in short words, free of the project's folder.
#
# A value the schema refuses at the written ``field`` says what the schema asks, as
# ``Value > 0.``; any other refusal keeps its words, the specification's identifiers left out.
@contextmanager
def _refused(project: Project, field: str | None = None) -> Iterator[None]:
    try:
        yield
    except (NanopnpError, ValueError, KeyError) as error:
        asked = _asked(error) if _at(error, field) else None
        said = str(error.args[0] if isinstance(error, KeyError) and error.args else error)
        raise InvalidValueError(asked or plain(said.replace(f"{project.root}/", ""))) from None


# Return whether a refusal names the written field alone, not another value of the file.
def _at(error: BaseException, field: str | None) -> bool:
    paths = getattr(error, "case_paths", ())
    return (
        field is not None
        and bool(paths)
        and all(field == path or field.startswith(f"{path}.") for path in paths)
    )


# What the schema asks of a value, by pydantic's error type: the bound's key and the relation.
_ASKS = {
    "greater_than": ("gt", ">"),
    "greater_than_equal": ("ge", "≥"),
    "less_than": ("lt", "<"),
    "less_than_equal": ("le", "≤"),
    "multiple_of": ("multiple_of", "is a multiple of"),
    "literal_error": ("expected", "is one of"),
    "enum": ("expected", "is one of"),
}
_KINDS = {
    "float_parsing": "Value is a number",
    "float_type": "Value is a number",
    "int_parsing": "Value is a whole number",
    "int_type": "Value is a whole number",
    "int_from_float": "Value is a whole number",
    "bool_parsing": "Value is on or off",
    "bool_type": "Value is on or off",
    "string_type": "Value is text",
    "finite_number": "Value is a finite number",
}


# Return what the schema asks of a value it refused, as ``Value > 0.``, or None.
#
# A refusal of the case's schema keeps pydantic's own error as its context, its words a
# developer's: its types are read here.
def _asked(error: BaseException) -> str | None:
    found = error.__context__
    if not isinstance(found, ValidationError):
        return None
    said = []
    for problem in found.errors():
        kind = problem["type"]
        context = problem.get("ctx") or {}
        if kind in _ASKS and _ASKS[kind][0] in context:
            key, relation = _ASKS[kind]
            bound = context[key]
            number = isinstance(bound, int | float) and not isinstance(bound, bool)
            shown = f"{bound:g}" if number else str(bound).replace("'", "")
            said.append(f"Value {relation} {shown}")
        elif kind in _KINDS:
            said.append(_KINDS[kind])
        else:
            return None
    return f"{'; '.join(dict.fromkeys(said))}." if said else None


# Return a symbol's row: the symbol, its meaning, and its unit where it has one.
def _symbol_line(tex: str, meaning: str, unit: str) -> str:
    return f"${tex}$ {meaning}" if unit in ("", "1") else f"${tex}$ {meaning}, {unit}"


def _file_changed(context: Context) -> None:
    for topic in (TOPIC, *FILE_TOPICS):
        context.changed(topic)


def _default(path: str) -> Any:  # noqa: ANN401 - whatever the schema declares
    try:
        has_default, default = schema_default(path)
    except UnknownCasePathError:
        return None
    return default if has_default else None


def _shown_default(path: str) -> float | int | str | bool | None:
    found = _default(path)
    return found if isinstance(found, float | int | str | bool) else None


# Return a value as its field takes it: a switch's as a boolean, a choice's as its word.
def _typed(path: str, value: object) -> Any:  # noqa: ANN401 - a field's value
    spec = FIELDS[path]
    if value is None:
        return None
    if spec.kind == "switch":
        if not isinstance(value, bool):
            raise InvalidValueError(f"{spec.label} is on or off, not {value!r}.")
        return value
    if spec.kind == "number":
        if not isinstance(value, int | float) or isinstance(value, bool):
            raise InvalidValueError(f"{spec.label} is a number, not {value!r}.")
        return value
    return str(value)


# Return the values the model exposes, as its file lists them, or None where it is not read.
def _exposed(model: PhysicsModel) -> tuple[ExposedValue, ...] | None:
    try:
        return read_model_file("physics", model.project.path("physics", model.name)).exposed
    except REFUSED:
        return None


def _none_exposed(listed: tuple[ExposedValue, ...] | None) -> str:
    if listed is None:
        return "The model's file forms no case, so its list is not read."
    return "The model exposes no value."


def _value_text(context: Context, value: object) -> str:
    if value is None:
        return "unset"
    if isinstance(value, int | float) and not isinstance(value, bool):
        return context.look.text(float(value), "")
    return str(value)


def _range(low: float | None, high: float | None) -> str:
    if low is None and high is None:
        return "any"
    if high is None:
        return f"from {low:g}"
    return f"up to {high:g}" if low is None else f"{low:g} to {high:g}"
