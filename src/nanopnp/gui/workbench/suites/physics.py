"""Physics' Python side: the reads that build its tools' forms and views, and its writes."""

from __future__ import annotations

import threading
from collections.abc import Iterator
from typing import TYPE_CHECKING, Any, Literal

from nanopnp.core.errors import InvalidValueError, NanopnpError, UnknownNameError
from nanopnp.core.quantities import unit_of
from nanopnp.gui.web.builds import REFUSED
from nanopnp.gui.web.fields import FIELDS, plain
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
    held_chosen,
    hold_chosen,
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
from nanopnp.gui.workbench.history import Holder
from nanopnp.gui.workbench.suites.served import (
    EXPOSE,
    UNLOADED,
    Exposing,
    default,
    file_changed,
    number_typed,
    project_of,
    refused,
    shown_default,
    typed,
)
from nanopnp.io.switches import SWITCHES
from nanopnp.mesh.ingest import BOUNDARY_VOCABULARY
from nanopnp.physics.registry import case_model, declaration, role_conditions
from nanopnp.physics.terms import CONDITIONS, symbols_in, written
from nanopnp.pipeline.checks import APPLIED_WALLS, options_at
from nanopnp.post.definitions import DefinitionError, field_names

if TYPE_CHECKING:  # pragma: no cover - annotations only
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

SCENE_TOPICS = (TOPIC, "frame:queue")
"""The topics on which Physics' views read their scenes again."""

SHOWN_IN = "shown-in"
MESH = "mesh"
WALL_CHARGE = "boundary_conditions.wall_charge_C_m2"
WALL_DISTANCE = ("numerics.wall_distance.sources", "numerics.wall_distance.max_distance_nm")
UNLISTED = "Not listed while the study cannot run"
STRAY = "Not a field of this model"
NOT_APPLIED = "Not applied in this release."
COMPOSER = "Building a model from terms comes in a later phase. Choose a registered model."
CANNOT_RUN = "The shown study cannot run with the model"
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
        self.exposing = Exposing("physics")
        opened.hold("physics:ends", self.exposing.holder())
        opened.hold("chosen", Holder("Model chosen", "physics", held_chosen, hold_chosen))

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

    def conditions(self, context: Context, model: str, **view: str) -> object:
        """Return the map's scene of the boundaries ``model`` sets, on the shown study's plane."""
        shown = self.model(context, model)
        picked, meshed = self.look(shown)
        with shown.keyed_once():
            plane = shown.plane(pick=picked, mesh=meshed)
            return scenes.from_plane(
                plane,
                look=context.look,
                title=f"Conditions, {shown.name}",
                colours=scenes.colours_of(view),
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
        return self.exposing.table(context, self.model(context, model), SCENE_TOPICS)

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
        project = project_of(context, root)
        _tool(tool)
        model = self.model(context, item)
        with refused(project, field):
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
        project_of(context, root)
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
            file_changed(context, TOPIC)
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
            self.exposing.unexpose(model, what)
            file_changed(context, TOPIC)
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
            self.exposing.expose(model, value)
        elif field.startswith("exposed:"):
            self.exposing.write(model, field, value)
        elif field == MODEL:
            model.choose(str(default(MODEL) if value is None else value))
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
            model.project.models.set_value("physics", model.name, field, typed(field, value))
        else:
            raise InvalidValueError(f"Physics' forms have no field {field!r}.")
        model.dismiss()
        file_changed(context, TOPIC)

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
        if isinstance(value, str):
            # A number box sends the text typed.
            value = number_typed(value, f"{PERMITTIVITIES}.{solid}")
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
        file_changed(context, TOPIC)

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
        self.loads = model.loads()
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
            held=None if studies else "No study: shown over the continuum model.",
            help="Its values are read inside the study it is shown in.",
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
            default=shown_default(path),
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
        unset = self.model.own(path) is None and default(path) is None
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
        fitted = model.fitted()

        def lines(entry: ExposedValue, unit: str) -> list[str]:
            if entry.path == CONCENTRATION and fitted is not None:
                return [f"The corrections are fitted from {fitted[0]:g} to {fitted[1]:g} {unit}."]
            return []

        section = self.side.exposing.section(
            model, loads=self.loads, terms=TERMS[EXPOSE], lines=lines
        )
        return [section]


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


# Return a symbol's row: the symbol, its meaning, and its unit where it has one.
def _symbol_line(tex: str, meaning: str, unit: str) -> str:
    return f"${tex}$ {meaning}" if unit in ("", "1") else f"${tex}$ {meaning}, {unit}"
