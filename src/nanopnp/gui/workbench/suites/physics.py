"""Physics' Python side: the reads that build its tools' forms and views, and its writes."""

from __future__ import annotations

import re
import tempfile
import threading
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import replace
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal

from pydantic import ValidationError

from nanopnp.core.errors import InvalidValueError, NanopnpError, UnknownNameError, listed
from nanopnp.core.paths import correction_source
from nanopnp.core.quantities import unit_of
from nanopnp.gui.web.blocked import Blocked, blocked_by
from nanopnp.gui.web.builds import REFUSED
from nanopnp.gui.web.fields import FIELDS, label_of, plain
from nanopnp.gui.web.library import composition_words
from nanopnp.gui.web.physics import (
    CONCENTRATION,
    CORRECTIONS,
    ELEMENTS,
    MODEL,
    NAMES,
    ORDERS,
    PARAMETERS,
    PERMITTIVITIES,
    SPECIES,
    STERIC,
    PhysicsModel,
    corrections_in_force,
    field_tex,
    held_chosen,
    hold_chosen,
)
from nanopnp.gui.web.plane import ROLE_TITLES, SOLID_PICK, ion_text, mesh_stored, unit_text
from nanopnp.gui.web.screens import CORRECTED, SUITES
from nanopnp.gui.web.study import StudyModel, number_held, text_of
from nanopnp.gui.web.tree import named_models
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
from nanopnp.gui.workbench.held import forget_folder, rekey
from nanopnp.gui.workbench.history import Holder
from nanopnp.gui.workbench.interface import Look, Upload
from nanopnp.gui.workbench.suites.served import (
    EXPOSE,
    ITEM_TOPICS,
    Exposing,
    default,
    file_changed,
    fork_of,
    misread_field,
    number_typed,
    problem_words,
    project_of,
    refused,
    shown_default,
    to_blocked,
    to_box,
    to_cause,
    to_field,
    to_study,
    to_tool,
    typed,
    unloaded,
    write_value,
)
from nanopnp.io.case import said
from nanopnp.io.defaults import VALIDATED_CORRECTIONS
from nanopnp.io.models import owner_of
from nanopnp.io.project import INPUTS_FOLDER
from nanopnp.io.store import atomic_write_bytes
from nanopnp.io.switches import SWITCHES
from nanopnp.materials.corrections import CorrectionDocument, load_corrections, parse_corrections
from nanopnp.materials.electrolyte import NO_STERIC_MODEL, VALIDATED_STERIC_MODEL
from nanopnp.mesh.ingest import BOUNDARY_VOCABULARY
from nanopnp.physics.coupled import MOMENTUM, applies_force, equations_of, switch_equation
from nanopnp.physics.registry import (
    TERMS_PATH,
    case_model,
    composes,
    composition,
    declaration,
    role_conditions,
    terms_in_force,
)
from nanopnp.physics.terms import CONDITIONS, alone, symbols_in, written
from nanopnp.pipeline.checks import APPLIED_WALLS, options_at
from nanopnp.post.definitions import DefinitionError, field_names

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.core.errors import Refusal
    from nanopnp.core.plugins import Handler
    from nanopnp.gui.web.physics import Chip
    from nanopnp.gui.web.screens import Tool
    from nanopnp.gui.workbench.interface import Context
    from nanopnp.gui.workbench.opened import Opened
    from nanopnp.io.models import ExposedValue
    from nanopnp.physics.kernel import KernelTerm
    from nanopnp.physics.terms import Written

__all__ = ["NAME", "TOPIC", "PhysicsSide"]

NAME = "physics"
"""The plugin Physics' front end reads and writes through."""

TOPIC = ITEM_TOPICS["physics"]
"""The topic a write of a physics model names; Physics' forms and views read again on it."""

SCENE_TOPICS = (*ITEM_TOPICS.values(), "frame:queue", "frame:store")
"""The topics on which Physics' forms and views read again: the shown study's case holds the values
of its other models."""

SHOWN_IN = "shown-in"
MESH = "mesh"
GROUND = "boundary_conditions.ground"
BIAS = "boundary_conditions.bias_V"
ION_FLUX = "boundary_conditions.walls.ion_flux"
SLIP = "boundary_conditions.walls.slip"
WALL_CHARGE = "boundary_conditions.wall_charge_C_m2"
WALL_DISTANCE = ("numerics.wall_distance.sources", "numerics.wall_distance.max_distance_nm")
UNLISTED = "Not listed while the study is blocked"
STRAY = "Not a field of this model"
NOT_APPLIED = "Not applied in this release."
CANNOT_RUN = "The shown study is blocked with this model"
SET_FILE = "parameters-file"
"""The field that adds a parameter set from a file, copied into the project's inputs."""
SET_TEXT = "parameters-text"
"""The field that holds the text of the project's own parameter set, saved as it is left."""
SET_LINES = 24
"""The rows the box of a parameter set's text shows."""
PRESETS = {"all": "All corrections", "none": "No corrections"}
"""The presets of the corrections, by the action's word."""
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
    shown, the study a model is shown in, the part picked and the mesh, is held here by browser
    tab, project and model (``Context.tab``): each tab keeps its own, and a restart forgets it.
    """

    def __init__(self, opened: Opened) -> None:
        self.opened = opened
        self.lock = threading.Lock()
        self.shown_in: dict[tuple[str, str, str], str] = {}
        self.picked: dict[tuple[str, str, str], str] = {}
        self.meshed: set[tuple[str, str, str]] = set()
        self.exposing = Exposing("physics")
        opened.hold("chosen", Holder("Model chosen", "physics", held_chosen, hold_chosen))
        opened.follows("physics", self._moved)
        opened.follows("study", self._study_moved)
        opened.forgets(self._forget)

    def _moved(self, root: Path, name: str, new: str | None) -> None:
        with self.lock:
            rekey((self.shown_in, self.picked, self.meshed), root, name, new)

    def _study_moved(self, root: Path, name: str, new: str | None) -> None:
        # Each model shown in the study: it is shown in the first again, or in the study renamed.
        with self.lock:
            for key, study in list(self.shown_in.items()):
                if key[1] != str(root) or study != name:
                    continue
                if new is None:
                    del self.shown_in[key]
                else:
                    self.shown_in[key] = new

    def _forget(self, root: Path) -> None:
        with self.lock:
            forget_folder((self.shown_in, self.picked, self.meshed), root)

    # -- the model a call names ------------------------------------------------------------

    def model(self, context: Context, item: str) -> PhysicsModel:
        """Return the physics model ``item`` names, shown in the study this side holds for it."""
        project = context.project
        if project is None:
            raise InvalidValueError("No project is open. Open or create one first.")
        name = item.removeprefix(f"{NAME}/")
        if name not in project.items("physics"):
            raise UnknownNameError(f"The project has no physics model {name}.")
        with self.lock:
            shown_in = self.shown_in.get((context.tab, str(project.root), name))
        return PhysicsModel(project, name, self.opened.bench.queue, shown_in=shown_in)

    def _key(self, context: Context, model: PhysicsModel) -> tuple[str, str, str]:
        return context.tab, str(model.project.root), model.name

    def look(self, context: Context, model: PhysicsModel) -> tuple[str | None, bool]:
        """Return the part picked on the model's map in the calling tab, and whether its mesh shows.

        The part is a boundary's role or ``solid:<name>``, or None.
        """
        key = self._key(context, model)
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
                topics=[*ITEM_TOPICS.values(), "frame:store"],
            ).model_dump(mode="json")
            for tool in _suite_tools()
        ]

    def pane(self, context: Context, item: str, tool: str) -> object:
        """Return the form of ``tool`` for the physics model ``item``."""
        found = _tool(tool)
        model = self.model(context, item)
        with model.keyed_once():
            picked, meshed = self.look(context, model)
            sections = _Form(self, model, found, picked, meshed, context.look).sections()
        return ServedForm(sections=sections).shown_in(context.look).model_dump(mode="json")

    def equations(self, context: Context, model: str, **_view: str) -> object:
        """Return the equations' scene of the physics model ``model``."""
        shown = self.model(context, model)
        with shown.keyed_once():
            form = _Form(self, shown, _tool("equations"), None, False, context.look)
            return _equations(shown, context.look, form)

    def electrolyte(self, context: Context, model: str, **_view: str) -> object:
        """Return the plot's scene of the electrolyte's corrections of ``model``."""
        shown = self.model(context, model)
        with shown.keyed_once():
            return scenes.plot(
                shown.chart(context.look),
                look=context.look,
                topics=SCENE_TOPICS,
                leads_to=_waits(shown, context.look),
            )

    def conditions(self, context: Context, model: str, **view: str) -> object:
        """Return the map's scene of the boundaries ``model`` sets, on the shown study's plane."""
        shown = self.model(context, model)
        picked, meshed = self.look(context, shown)
        with shown.keyed_once():
            plane = shown.plane(pick=picked, mesh=meshed)
            return scenes.from_plane(
                plane,
                look=context.look,
                title=f"Conditions, {shown.name}",
                colours=scenes.colours_of(view),
                marks=f"{NAME}/marks",
                topics=SCENE_TOPICS,
                leads_to=None if plane.layers else _waits(shown, context.look),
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
        """Return the table of the names a formula reads ``model``'s fields by, with their units.

        Where the shown study cannot run, its note says why, and the fields are the model's own.
        """
        shown = self.model(context, model)
        columns = ("Name", "Library name", "Field", "Unit")
        notes = []
        with shown.keyed_once():
            resolved, keys, words = shown.named_fields()
            problem = shown.problem()
        if resolved is None:
            why = (
                ""
                if problem is None
                else f" {plain(problem.message, context.look, problem.case_paths)}"
            )
            notes.append(f"{CANNOT_RUN}.{why}")
        table = shown.names_table() if resolved is None else resolved.document.physics.names
        try:
            read = field_names(keys, table)
            library = field_names(keys, {})
        except DefinitionError as error:
            return scenes.table(
                "Variable names",
                columns,
                [],
                notes=[*notes, str(error)],
                topics=SCENE_TOPICS,
                leads_to=to_box(f"{NAME}/{shown.name}", NAMES, f"{NAME}:names", "Go to the names"),
            )
        rows = [
            (
                _components(read[key], keys[key]),
                _components(library[key], keys[key]),
                words.get(key, key),
                _unit(key),
            )
            for key in keys
        ]
        if not rows:
            notes.append("No field is listed.")
        return scenes.table(
            "Variable names",
            columns,
            rows,
            notes=notes,
            topics=SCENE_TOPICS,
            leads_to=None if rows else _waits(shown, context.look),
        )

    def exposed(self, context: Context, model: str, **_view: str) -> object:
        """Return the table of the values ``model`` exposes: each field's label, then its name."""
        return self.exposing.table(context, self.model(context, model), SCENE_TOPICS)

    # -- the writes --------------------------------------------------------------------------

    def set(  # noqa: PLR0913 - a form's write names one of these
        self,
        context: Context,
        root: str,
        item: str,
        tool: str,
        field: str | None = None,
        value: object = None,
        reset: bool = False,
        action: str | None = None,
        file: object = None,
    ) -> object:
        """Set ``field``, reset it, take a ``file`` from this computer, or run ``action``.

        ``file`` is the :class:`~nanopnp.gui.workbench.interface.Upload` a multipart write hands
        over, a parameter set added to the project's inputs.
        """
        project = project_of(context, root)
        _tool(tool)
        model = self.model(context, item)
        with refused(project, context.look, field):
            if action is not None:
                self._act(context, model, action)
            elif field is None:
                raise InvalidValueError("A write of a form names a field or an action.")
            elif file is not None:
                self._take(context, model, field, file)
            else:
                self._write(context, model, field, None if reset else value, reset=reset)
        return True

    def pick(self, context: Context, root: str, model: str, id: str | None = None) -> object:
        """Pick the part ``id`` on ``model``'s map, or none; the one picked again unpicks.

        ``id`` is a boundary's role or ``solid:<name>``; one that names neither, as a click on the
        electrolyte sends, picks none. A pick of a part that has a value answers
        ``{item, field}``, the field the map then shows; any other answers None.
        """
        project_of(context, root)
        shown = self.model(context, model)
        picked = self._pick(context, shown, id)
        field = None if picked is None else _picked_field(shown, picked)
        return None if field is None else {"item": f"{NAME}/{shown.name}", "field": field}

    def _pick(self, context: Context, model: PhysicsModel, part: str | None) -> str | None:
        key = self._key(context, model)
        solid = (part or "").removeprefix(SOLID_PICK)
        known = part in BOUNDARY_VOCABULARY or (
            part is not None and part.startswith(SOLID_PICK) and solid in model.solids()
        )
        with self.lock:
            if not known or self.picked.get(key) == part:
                self.picked.pop(key, None)
            else:
                self.picked[key] = str(part)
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
        elif verb == "terms" and what == "all":
            _write_terms(model, None, reset=False)
            model.dismiss()
            file_changed(context, TOPIC)
        elif verb == "clone" and not what:
            self._clone(context, model)
            model.dismiss()
            file_changed(context, TOPIC)
        elif verb == "preset" and what in PRESETS:
            self._preset(context, model, what)
            model.dismiss()
            file_changed(context, TOPIC)
        else:
            raise InvalidValueError(f"Physics' forms have no action {action}.")

    def _write(
        self, context: Context, model: PhysicsModel, field: str, value: object, *, reset: bool
    ) -> None:
        if field in (SHOWN_IN, MESH):
            self._show(context, model, field, value)
            return
        if field == EXPOSE:
            self.exposing.expose(model, value)
        elif field.startswith("exposed:"):
            self.exposing.write(model, field, value, context.look)
        elif field == MODEL:
            model.choose(str(default(MODEL) if value is None else value))
        elif field == TERMS_PATH:
            _write_terms(model, value, reset=reset)
        elif field in ORDERS:
            self._orders(model, field, value)
        elif field.startswith(f"{PERMITTIVITIES}."):
            self._material(model, field.removeprefix(f"{PERMITTIVITIES}."), value)
        elif field.startswith(f"{NAMES}."):
            self._rename(context, model, field.removeprefix(f"{NAMES}."), value or "")
            return
        elif field in (PARAMETERS, SET_FILE, SET_TEXT):
            self._set_write(context, model, field, value)
        elif field in _paths():
            # An unset correction that the model reads is off, so its reset still writes.
            settable = field in VALIDATED_CORRECTIONS and not model.unread(field)
            if value is None and model.own(field) is None and not settable:
                return
            write_value(
                model.project, "physics", model.name, field, typed(field, value, context.look)
            )
        else:
            raise InvalidValueError(f"Physics' forms have no field {field}.")
        model.dismiss()
        file_changed(context, TOPIC)

    def _show(self, context: Context, model: PhysicsModel, field: str, value: object) -> None:
        # What the calling tab shows of the model, which no file holds.
        key = self._key(context, model)
        studies = model.project.items("study")
        with self.lock:
            if field == MESH:
                self.meshed.discard(key)
                if value:
                    self.meshed.add(key)
            elif isinstance(value, str) and value in studies:
                self.shown_in[key] = value
            elif value is None:
                self.shown_in.pop(key, None)
            else:
                raise InvalidValueError(f"The project has no study {value}.")
        context.changed(TOPIC)

    # -- the parameter set -------------------------------------------------------------------

    def _set_write(self, context: Context, model: PhysicsModel, field: str, value: object) -> None:
        if field == PARAMETERS:
            self._choose_set(model, None if value is None else str(value))
        elif field == SET_FILE:
            if not isinstance(value, str) or not value:
                raise InvalidValueError("Choose a parameter set's file.")
            self._add_set(model, Path(value).expanduser())
        else:
            self._save_text(context, model, value)

    def _choose_set(self, model: PhysicsModel, chosen: str | None) -> None:
        # Each correction that named the earlier set moves with it in the same write, so that
        # the base values and the fits are read from one file.
        earlier = str(model.shown(PARAMETERS))
        target = chosen or str(_followed(model, PARAMETERS) or default(PARAMETERS))
        values: dict[str, Any] = {}
        resets = [PARAMETERS] if chosen is None and model.own(PARAMETERS) is not None else []
        if chosen is not None:
            values[PARAMETERS] = chosen
        if target != earlier:
            for name in CORRECTED:
                path = f"{CORRECTIONS}.{name}.model"
                if model.own(path) == earlier:
                    values[path] = target
        if values or resets:
            model.project.models.set_values("physics", model.name, values, resets=resets)

    def _take(self, context: Context, model: PhysicsModel, field: str, file: object) -> None:
        if field != SET_FILE:
            raise InvalidValueError("Physics' forms take a file only as a parameter set.")
        if not isinstance(file, Upload):
            raise InvalidValueError(
                "A file from this computer is sent as a part of the write, not as a value."
            )
        with tempfile.TemporaryDirectory(prefix="nanopnp-upload-") as folder:
            self._add_set(model, file.save(Path(folder) / file.name))
        model.dismiss()
        file_changed(context, TOPIC)

    def _add_set(self, model: PhysicsModel, source: Path) -> None:
        # A file that is no parameter set is refused before it is copied into the inputs.
        if source.suffix != ".yaml":
            raise InvalidValueError(f"{source.name} is not a parameter set. One is a .yaml file.")
        _read_set(_set_text(source), source.name)
        copied = model.project.inputs.add(source)
        self._choose_set(model, model.project.inputs.path_for("physics", copied))

    def _clone(self, context: Context, model: PhysicsModel) -> None:
        source = correction_source(model.parameter_set())
        folder = model.project.root / INPUTS_FOLDER
        stem = f"{source.stem}-copy"
        count = 1
        while (folder / f"{stem}.yaml").exists():
            count += 1
            stem = f"{source.stem}-copy-{count}"
        text = _set_text(source)
        # The copy names itself; every other byte, its comments with them, is the set's.
        named = f"name: {stem}"
        cloned = re.sub(r"^name: [^\r\n]*", lambda _: named, text, count=1, flags=re.MULTILINE)
        _read_set(cloned, f"{INPUTS_FOLDER}/{stem}.yaml")
        folder.mkdir(parents=True, exist_ok=True)
        target = folder / f"{stem}.yaml"
        atomic_write_bytes(target, cloned.encode("utf-8"))
        context.named(f"Clone of parameter set {source.stem}")
        self._choose_set(model, model.project.inputs.path_for("physics", target))

    def _save_text(self, context: Context, model: PhysicsModel, value: object) -> None:
        own = model.own_set()
        if own is None:
            raise InvalidValueError(
                "The parameter set is not the project's own. Clone it to edit its text."
            )
        if not isinstance(value, str):
            raise InvalidValueError("A parameter set's text is a text.")
        _read_set(value, f"{INPUTS_FOLDER}/{own.name}")
        written = value.encode("utf-8")
        if own.read_bytes() == written:
            return
        atomic_write_bytes(own, written)
        context.named(f"Text of parameter set {own.stem}")
        model.dismiss()
        file_changed(context, TOPIC)

    def _preset(self, context: Context, model: PhysicsModel, preset: str) -> None:
        reason = _presets_held(model)
        if reason is not None:
            raise InvalidValueError(reason)
        chosen = str(model.shown(PARAMETERS))
        values: dict[str, Any] = {}
        defaults: list[str] = []

        def put(path: str, value: object) -> None:
            # A value equal to its default is removed rather than written, but in a fork, which
            # would then read its source's.
            if value == default(path):
                if model.own(path) is not None:
                    defaults.append(path)
            elif model.own(path) != value:
                values[path] = value

        for name in CORRECTED:
            base = f"{CORRECTIONS}.{name}"
            if model.unread(f"{base}.model"):
                continue
            put(f"{base}.model", chosen if preset == "all" else "none")
            if preset == "all":
                put(f"{base}.concentration", True)
                put(f"{base}.wall", True)
        if not model.unread(STERIC[0]):
            put(STERIC[0], VALIDATED_STERIC_MODEL if preset == "all" else NO_STERIC_MODEL)
        context.named(f"{PRESETS[preset]} in {model.name}")
        if values or defaults:
            model.project.models.set_values("physics", model.name, values, defaults=defaults)

    def _orders(self, model: PhysicsModel, field: str, value: object) -> None:
        # The two orders are equal or the study refuses them: the other follows, once written.
        models = model.project.models
        if value is None:
            held = [each for each in ORDERS if model.own(each) is not None]
            if held:
                models.set_values("physics", model.name, {}, resets=held)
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
            own = mapping.pop(solid)
            given = _table(_followed(model, PERMITTIVITIES)).get(solid)
            if given is not None and given != own:
                mapping[solid] = given
        else:
            raise InvalidValueError(
                f"The permittivity of the {solid} is a number, not {text_of(value)}."
            )
        _write_table(model, PERMITTIVITIES, mapping)

    def _rename(self, context: Context, model: PhysicsModel, library: str, name: object) -> None:
        if not isinstance(name, str):
            raise InvalidValueError(f"A field's name is a word, not {text_of(name)}.")
        table = model.names_table()
        given = _table(_followed(model, NAMES)).get(library)
        own = table.get(library)
        table[library] = name.strip() or (str(given) if given is not None and given != own else "")
        kept = {key: value for key, value in table.items() if value and value != key}
        if not kept and model.own(NAMES) is None:
            return
        _write_table(model, NAMES, kept)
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
        look: Look,
    ) -> None:
        self.side = side
        self.model = model
        self.tool = tool
        self.picked = picked
        self.meshed = meshed
        self.look = look
        self.loads = model.loads()
        self.unloaded = "" if self.loads else unloaded(model)
        try:
            changes = model.project.changes("physics", model.name)
        except (*REFUSED, OSError):
            changes = ()
        self.changes = {change.path: change.kind for change in changes}
        self.corrections = {
            path: value for path, value in VALIDATED_CORRECTIONS.items() if not model.unread(path)
        }
        self.fork = fork_of(look, model.project, "physics", model.name, changes)
        problem = model.problem()
        self.problem = problem
        self.card = None if problem is None else model.card(problem)

    def sections(self) -> list[FormSection]:
        """Return the form: what it is shown in and its notes, then the tool's own sections."""
        drawn = getattr(self, f"_{self.tool.id}")()
        return [self.head(), self.notes(), *(self.folding(section) for section in drawn)]

    def folding(self, section: FormSection) -> FormSection:
        """Return a section of which the model reads no value folded under its one sentence."""
        ids = [field.id for field in section.fields]
        ids += [field.id for table in section.tables for row in table.rows for field in row.fields]
        if not self.loads or not self.model.unread_section(each for each in ids if each in FIELDS):
            return section
        name = str(self.model.shown(MODEL))
        where = "above" if self.tool.id == "equations" else "in Equations"
        slug = (section.title or "section").lower().replace(" ", "-")
        note = FormNote(
            id=f"unread-{slug}",
            tone="info",
            lines=[f"{name} reads none of these values. Choose another model {where}."],
        )
        return section.model_copy(
            update={"folds": True, "folded": True, "notes": [note, *section.notes]}
        )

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
            held=None
            if studies
            else "There is no study, so the model is shown over the continuum model.",
            help="The study whose case gives the values around the model.",
        )
        return FormSection(fields=[shown_in])

    def notes(self) -> FormSection:
        status = self.model.status()
        notes = [] if status is None else [FormNote(id="status", tone="info", lines=[status])]
        if self.fork is not None and self.tool.id != "exposed":
            notes.insert(0, self.fork.note())
        if self.problem is not None and self.card is not None:
            lead = self.model.lead(self.card.path)
            elsewhere = self.elsewhere(self.problem)
            message = (
                problem_words(self.model, self.problem, self.look)
                if elsewhere is None
                else elsewhere.reason
            )
            notes.append(
                FormNote(
                    id="problem",
                    tone=self.card.tone,
                    title=self.card.title,
                    lines=[lead, message] if lead and lead != message else [message],
                    actions=[] if elsewhere is None else to_field(elsewhere),
                )
            )
        return FormSection(notes=notes)

    def elsewhere(self, problem: Refusal) -> Blocked | None:
        # The reason and the field of a refusal the shown study's other models or its own values
        # cause, None for one of this model's values, which this form holds.
        study = self.model.within()
        if study is None:
            return None
        found = blocked_by(StudyModel(self.model.project, study), problem, self.look)
        if not found.item:
            # A model outside the project has no form to link: the reason names its file.
            others = found.path is not None and owner_of(found.path) != "physics"
            return found if others else None
        return None if found.item.startswith("physics/") else found

    # -- a field ---------------------------------------------------------------------------

    def field(self, path: str, *, label: str | None = None) -> FormField:
        model = self.model
        spec = FIELDS[path]
        own = model.own(path)
        shown = model.shown(path)
        options = [str(option) for option in options_at(path) or ()]
        held = self.held(path)
        hint = model.hint(path, self.look)
        if hint is None and spec.hint and shown is None:
            hint = spec.hint
        value: Any
        kind: Literal["number", "text", "choice", "toggle"]
        choices = None
        if spec.kind == "switch":
            kind, value = "toggle", bool(shown)
        elif spec.kind == "number":
            kind, value = "number", number_held(shown)
        elif spec.kind == "list":
            kind, value = "text", model.ions() or "none set"
            held = held or "The parameter set gives the ions."
        elif options:
            kind, value = "choice", None if shown is None else str(shown)
            # A parameter set, and a correction's model, list the project's own sets too.
            sets = model.own_sets() if path == PARAMETERS or _set_model(path) else {}
            options += [each for each in sets if each not in options]
            if value is not None and value not in options:
                options.append(value)
            applied = APPLIED_WALLS.get(path)
            choices = [
                Choice(
                    value=option,
                    label=sets.get(option, option.replace("_", " ")),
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
                # Beside none no part applies: each is drawn off, whatever the file holds.
                value = False
                held = held or "The correction is none: no part of it applies."
        field = FormField(
            id=path,
            label=label or spec.label,
            kind=kind,
            value=value,
            unit=spec.unit or None,
            choices=choices,
            # A reset gives a correction its validated value, and not the schema's ``none``.
            default=self.corrections.get(path, shown_default(path)),
            changed=self.changes.get(path),
            terms=TERMS.get(path),
            hint=hint,
            help=spec.help or None,
            held=held,
            aside=model.aside(path, self.look),
            resets=own is not None or (path in self.corrections and path in self.changes),
            **self.refusal(path),
        )
        if self.fork is not None:
            field = self.fork.field(field)
        return field.model_copy(update=misread_field(model, path, self.look))

    def held(self, path: str) -> str | None:
        if not self.loads:
            return self.unloaded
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
        chosen = model.chosen(self.look)
        notes = []
        if chosen is not None:
            notes.append(
                FormNote(
                    id="chosen",
                    tone="info",
                    title=chosen.title,
                    lines=["These values changed." if chosen.lines else "No other value changed."],
                    list=list(chosen.lines) or None,
                    actions=[
                        Action(id="undo", label="Undo"),
                        Action(id="dismiss", label="Dismiss"),
                    ],
                )
            )
        composed = self.composed()
        if composed is not None:
            notes.append(composed)
        aside = self.terms_aside()
        if aside is not None:
            notes.append(aside)
        # A switch of terms is set at its equation, in the view: the form holds the other one.
        moved = {record.path for record in SWITCHES if record.terms}
        others = [record.path for record in SWITCHES if not record.terms]
        rest = [
            path
            for path in self.tool.fields
            if path not in (MODEL, TERMS_PATH) and path not in moved and path not in others
        ]
        return [
            FormSection(title="Model", fields=[self.field(MODEL)], notes=notes),
            FormSection(
                title="Elements and stabilisation",
                fields=[self.field(path) for path in (*rest, *others)],
            ),
        ]

    def composed(self) -> FormNote | None:
        """Return the note of the terms that the model's list leaves out and adds, or None.

        Its action takes the list away, so that the model is the registered one again.
        """
        terms, name = self.model.listed(), str(self.model.shown(MODEL))
        if terms is None:
            return None
        try:
            taken = composes(name)
            left_out, added = composition(name, terms)
        except UnknownNameError:
            return None
        count = len(left_out) + len(added)
        if taken and count == 0:
            return None
        title = f"{count} term{' differs' if count == 1 else 's differ'} from {name}"
        lines = [
            f"{listed(names)} {'is' if len(names) == 1 else 'are'} {said}."
            for names, said in ((left_out, "left out"), (added, "added"))
            if names
        ]
        if not taken:
            title, lines = f"{name} takes no list of terms", ["The file of this model holds one."]
        return FormNote(
            id="composed",
            tone="info",
            title=title,
            lines=lines,
            actions=[Action(id="terms:all", label=f"Use every term of {name}")],
        )

    def terms_aside(self) -> FormNote | None:
        """Return the note of the terms that the shown study sets in place of the model's, or None.

        The list has no field, whose ``aside`` would say so.
        """
        values = self.model.study_values()
        if TERMS_PATH not in values:
            return None
        terms, name = values[TERMS_PATH], str(values.get(MODEL, self.model.shown(MODEL)))
        words = composition_words(name, terms if isinstance(terms, list) else None)
        runs = f"{name} {', '.join(words)}" if words else f"every term of {name}"
        return FormNote(
            id="terms-aside",
            tone="info",
            title=f"Study {self.model.within()} sets its own terms",
            lines=[f"It runs {runs}. The equations show the model's terms."],
        )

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
        reason = self.unloaded if not self.loads else _presets_held(self.model)
        presets = [
            Action(id=f"preset:{key}", label=label, held=reason) for key, label in PRESETS.items()
        ]
        return [
            self.parameter_set(),
            FormSection(
                title="Electrolyte",
                fields=[self.field(path) for path in self.tool.fields if path != PARAMETERS],
                tables=[self.summary()],
            ),
            FormSection(title="Corrections", tables=[corrections], actions=presets),
            FormSection(title="Steric flux", fields=[self.field(path) for path in STERIC]),
            FormSection(title="Wall distance", fields=[self.field(path) for path in WALL_DISTANCE]),
        ]

    def parameter_set(self) -> FormSection:
        """Return *Parameter set*: the set chosen, a file added, *Clone*, and an own set's text."""
        model = self.model
        held = self.held(PARAMETERS)
        fields = [
            self.field(PARAMETERS, label="Parameter set"),
            FormField(
                id=SET_FILE,
                label="Add a parameter set",
                kind="file",
                value=None,
                accepts=[".yaml"],
                folder=str(model.project.root / INPUTS_FOLDER),
                held=held,
                help="The file is copied into the project's inputs and chosen.",
            ),
        ]
        own = model.own_set()
        if own is not None:
            fields.append(
                FormField(
                    id=SET_TEXT,
                    label="Text",
                    kind="code",
                    value=own.read_bytes().decode("utf-8", errors="replace"),
                    lines=SET_LINES,
                    held=held,
                    help="Leaving the box saves the text. A text the reader refuses is not saved.",
                )
            )
        clone = Action(id="clone", label="Clone", held=held)
        return FormSection(title="Parameter set", fields=fields, actions=[clone])

    def summary(self) -> FormTable:
        """Return the chosen set's values: each species', the solvent's, and the set's own."""
        try:
            document = load_corrections(self.model.parameter_set())
        except (InvalidValueError, ValueError, OSError) as error:
            return _summary([], f"The parameter set does not read: {plain(str(error), self.look)}")
        return _summary(_summary_rows(document, self.look))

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
            else f"{CANNOT_RUN}, so no mesh is shown."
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
                    pressed=self.picked == f"{SOLID_PICK}{solid}",
                    fields=[
                        FormField(
                            id=path,
                            label=f"{FIELDS[PERMITTIVITIES].label}, {solid}",
                            kind="number",
                            value=number if isinstance(number, int | float) else None,
                            hint=None if solid in given else "not set",
                            changed="value" if solid in given else None,
                            held=reason,
                            aside=self.model.aside(PERMITTIVITIES, self.look),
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
            next=None if rows else _waits(self.model, self.look),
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
            next=None if used else _waits(self.model, self.look),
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
        aside = model.aside(NAMES, self.look)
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
        rows = [
            self.name_row(name, words.get(key, key), table, _unit(key) or None)
            for key, name in library.items()
        ]
        rows.extend(
            self.name_row(name, None if library else UNLISTED, table)
            for name in table
            if name not in library.values()
        )
        names = FormTable(
            id="names",
            title=FIELDS[NAMES].label,
            columns=["Field", "Name"],
            rows=rows,
            empty="No field is listed.",
            next=None if rows else _waits(self.model, self.look),
        )
        return [FormSection(notes=notes, tables=[names])]

    def name_row(
        self, library: str, what: str | None, table: dict[str, str], unit: str | None = None
    ) -> TableRow:
        """Return one field's row: what it is, its library name, and the model's name of it.

        ``what`` is None for a name of the table that no field of the model has. The library's
        name is said once, under the field, with the field's unit; the box's reset gives it back.
        """
        path = f"{NAMES}.{library}"
        reason = self.unloaded if not self.loads else None if what else STRAY
        box = FormField(
            id=path,
            label=f"Name of {library}",
            kind="text",
            value=table.get(library),
            changed="value" if library in table else None,
            held=reason,
            resets=library in table and what is not None,
            **self.refusal(path),
        )
        actions = [] if what else [Action(id=f"remove:{library}", label="Remove", icon="delete")]
        return TableRow(
            id=library,
            label=what or STRAY,
            lines=[f"{library}, {unit}" if unit else library],
            fields=[box],
            actions=actions,
        )

    def _exposed(self) -> list[FormSection]:
        model = self.model
        fitted = model.fitted()

        def lines(entry: ExposedValue, unit: str) -> list[str]:
            if entry.path == CONCENTRATION and fitted is not None:
                return [f"The corrections are fitted from {self.look.bounds(*fitted, unit)}."]
            return []

        section = self.side.exposing.section(
            model, self.look, loads=self.loads, terms=TERMS[EXPOSE], lines=lines
        )
        return [section]


# Return the equations' scene: a block for each equation, the terms to add, symbols and fields.
def _equations(model: PhysicsModel, look: Look, form: _Form) -> dict[str, Any]:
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
    terms = model.terms()
    records = [term.display for term in terms if term.display is not None]
    shown = written(
        records,
        lambda term: model.term_state(term) is None,
        constant=model.constant(),
        driver="ionic_strength" if driver == "ionic_strength" else "average",
        forces=[term.name for term in terms if applies_force(term)],
    )
    chips = {
        term.display.name: _chip(model, model.chip(term), form)
        for term in terms
        if term.display is not None
    }
    states = {term.name: model.term_state(term) for term in records}
    unsolved = _unsolved(name, terms, states)
    blocks = _block_terms(shown, unsolved, terms, states, chips)
    # A term no analytic case verifies is marked on its block (FR-45).
    marks = {
        name: unchecked
        for name, held in blocks.items()
        if (unchecked := [each.name for each in held if not each.verified])
    }
    switches = _block_switches(model, terms, form, blocks, chips)
    offers = _offers(model, terms, states, form, driver)
    texts = [*(item.equation for item in shown), *(offer.latex for offer in offers)]
    texts += [each for item in shown for each in (*item.defines, *item.notes)]
    tables: list[tuple[str, str, list[str], list[list[str]]]] = [
        (
            "symbols",
            "Symbols",
            ["Symbol", "Meaning", "Unit"],
            [[f"${symbol.tex}$", symbol.meaning, symbol.unit] for symbol in symbols_in(texts)],
        )
    ]
    lists = _fields_said(model, look, tables)
    return scenes.equations(
        shown,
        lists=lists,
        tables=tables,
        topics=SCENE_TOPICS,
        unverified=marks,
        terms=blocks,
        unsolved=[each.model_copy(update={"terms": blocks.get(each.id, [])}) for each in unsolved],
        switches=switches,
        order=[term.name for term in records],
        offers=offers,
        switch=f"{NAME}/set",
        context={
            "root": str(model.project.root),
            "item": f"{NAME}/{model.name}",
            "tool": "equations",
        },
    )


# Return what the shown case's fields and corrections are, a list each, and add the fields' table.
def _fields_said(
    model: PhysicsModel, look: Look, tables: list[tuple[str, str, list[str], list[list[str]]]]
) -> list[tuple[str, list[str]]]:
    resolved = model.resolved()
    if resolved is None:
        said = (
            f"{CANNOT_RUN}. The fields are not shown. The equations use the switches of the model."
        )
        return [("Fields", [said])]
    try:
        built = case_model(resolved)
    except (NanopnpError, KeyError, ValueError) as error:
        return [("Fields", [f"The model does not build: {plain(str(error), look)}"])]
    lists: list[tuple[str, list[str]]] = []
    hidden = [
        term.name for term in terms_in_force(built) if term.display is None and not term.verified_by
    ]
    if hidden:
        lists.append(("Terms not verified", hidden))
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
    return lists


# Return a chip as the scene draws it, with what the form's field says of the switch it is. A file
# that does not load takes no write.
def _chip(model: PhysicsModel, chip: Chip, form: _Form) -> scenes.EquationTerm:
    switch = None if chip.sets is None else _switch(form, chip.sets)
    if not model.loads():
        return scenes.EquationTerm(
            name=chip.name,
            state="fixed",
            why=unloaded(model),
            verified=chip.verified,
            switch=switch,
        )
    write, leads = chip.write, chip.leads
    return scenes.EquationTerm(
        name=chip.name,
        state=chip.state,
        why=chip.why,
        verified=chip.verified,
        write=None if write is None else scenes.TermWrite(field=write[0], value=write[1]),
        leads=None if leads is None else _lead(model, leads),
        switch=switch,
    )


def _lead(model: PhysicsModel, path: str) -> scenes.TermLead:
    return scenes.TermLead(item=f"{NAME}/{model.name}", field=path, label=label_of(path))


def _switch(form: _Form, path: str) -> scenes.TermSwitch:
    field = form.field(path)
    said = [each for each in (field.refusal, field.hint, field.aside) if each]
    return scenes.TermSwitch(
        field=path,
        on=field.value is True,
        changed=field.changed,
        resets=field.resets and field.changed is not None and field.held is None,
        help=field.help,
        notes=[f"{field.label}: {each}" for each in said],
        tone=field.tone,
    )


# Return a block with no equation for each equation that is not solved: an essential term's that is
# out of force, and the momentum's, where the flow's switch is set, in a model that has none.
def _unsolved(
    name: str, terms: Sequence[KernelTerm], states: Mapping[str, str | None]
) -> list[scenes.EquationBlock]:
    said = {
        term.name: f"{states[term.name]} This equation is not solved."
        for term in terms
        if term.essential and states[term.name] is not None
    }
    if MOMENTUM not in {term.name for term in terms}:
        said[MOMENTUM] = f"{name} never solves this equation."
    return [
        scenes.EquationBlock(id=each, title=each, latex="", defines=[], notes=[why])
        for each, why in said.items()
    ]


# Return each block's chips by the block's id: its own term, then the parts, each with its mark. A
# term in force that joins no equation has no place of its own: its chip stands in its host's block,
# or in that of the first equation it adds to.
def _block_terms(
    shown: Sequence[Written],
    unsolved: Sequence[scenes.EquationBlock],
    terms: Sequence[KernelTerm],
    states: Mapping[str, str | None],
    chips: Mapping[str, scenes.EquationTerm],
) -> dict[str, list[scenes.EquationTerm]]:
    blocks: dict[str, list[scenes.EquationTerm]] = {}
    placed: dict[str, str] = {}
    for item in shown:
        own = blocks[item.term.name] = [chips[item.declared.name]]
        for mark, part in enumerate(item.joined):
            own.append(chips[part.name].model_copy(update={"mark": mark}))
        placed |= {each.name: item.term.name for each in (item.declared, *item.joined)}
    for block in unsolved:
        # The momentum's block of a model that has no momentum holds no term's chip.
        blocks[block.id] = [chips[block.id]] if block.id in chips else []
        placed[block.id] = block.id
    for term in terms:
        if term.display is not None and states[term.name] is None and term.name not in placed:
            adds_to = (name for name in equations_of(term) if name in blocks)
            at = placed.get(term.display.joins or "") or next(adds_to, next(iter(blocks)))
            blocks[at].append(chips[term.name])
    return blocks


# Return the chips of the switches that are no single term's, by the title of the block each stands
# in, and add to ``blocks`` the chip of each term out of force that has a switch of its own there:
# a switch stands in one place, whether it is on or off.
def _block_switches(
    model: PhysicsModel,
    terms: Sequence[KernelTerm],
    form: _Form,
    blocks: dict[str, list[scenes.EquationTerm]],
    chips: Mapping[str, scenes.EquationTerm],
) -> dict[str, list[scenes.EquationTerm]]:
    single = {path: term.name for term in terms if (path := model.own_switch(term)) is not None}
    found: dict[str, list[scenes.EquationTerm]] = {}
    for record in SWITCHES:
        equation = switch_equation(record)
        if equation is None:
            continue
        at = equation if equation in blocks else MOMENTUM
        term = single.get(record.path) if model.controls() else None
        if term is None:
            chip = _chip(model, model.switch_chip(record), form)
            found.setdefault(at, []).append(chip)
        elif term not in {each.name for held in blocks.values() for each in held}:
            blocks[at].append(chips[term])
    return found


# Return the terms that can be added: the model's own out of force, but for one whose equation has
# a block of its own, then those that installed packages register, each package's together.
def _offers(
    model: PhysicsModel,
    terms: Sequence[KernelTerm],
    states: Mapping[str, str | None],
    form: _Form,
    driver: object,
) -> list[scenes.TermOffer]:
    out = [term for term in terms if states[term.name] is not None and not term.essential]
    found = []
    for term in (*out, *model.offered_terms()):
        assert term.display is not None
        chip = model.chip(term)
        if chip.sets is not None and chip.leads is None and (chip.write or ("",))[0] != TERMS_PATH:
            # The switch stands at its equation alone: the column leads to it.
            chip = replace(chip, write=None, leads=chip.sets)
        named = equations_of(term)
        goes = "" if term.slots else "Sets a property that the equations read."
        found.append(
            scenes.TermOffer(
                term=_chip(model, replace(chip, sets=None), form),
                latex=alone(
                    term.display,
                    out=model.still_out(term.display),
                    constant=model.constant(),
                    driver="ionic_strength" if driver == "ionic_strength" else "average",
                ),
                goes=f"Goes to {listed(named)}." if named else goes,
                package=model.package(term),
                drops=chip.drops,
            )
        )
    order = {
        package: k
        for k, package in enumerate(dict.fromkeys(["nanopnp", *(e.package for e in found)]))
    }
    return sorted(found, key=lambda each: order[each.package])


# Return a field's name as a formula reads it: a vector's by its components.
def _components(name: str, count: int) -> str:
    return f"{name}_r, {name}_z" if count == 2 else name


def _unit(key: str) -> str:
    unit = unit_of(key)
    return "" if unit is None else unit_text(unit.symbol)


# Return the field a part picked on the Conditions map sets, or None for one that sets none.
def _picked_field(model: PhysicsModel, picked: str) -> str | None:
    if picked.startswith(SOLID_PICK):
        return f"{PERMITTIVITIES}.{picked.removeprefix(SOLID_PICK)}"
    resolved = model.resolved()
    if picked in ("cis", "trans"):
        ground = resolved.ground if resolved is not None else model.shown(GROUND)
        return GROUND if picked == ground else BIAS
    if picked == "wall":
        geometry = None if resolved is None else resolved.document.geometry
        idealised = geometry is not None and geometry.pore is not None
        return WALL_CHARGE if idealised else ION_FLUX
    return SLIP if picked == "membrane" else None


def _suite_tools() -> tuple[Tool, ...]:
    return next(each for each in SUITES if each.id == NAME).tools


def _tool(tool: str) -> Tool:
    noun = tool.removeprefix(f"{NAME}:")
    found = next((each for each in _suite_tools() if each.id == noun), None)
    if found is None:
        raise UnknownNameError(f"Physics has no tool {tool}.")
    return found


# Return the value a fork's own one at a path gives way to on a reset: its source's. None where
# the model follows no source, or reads the path from it.
def _followed(model: PhysicsModel, path: str) -> object:
    project = model.project
    if project.models.built_on("physics", model.name).source is None:
        return None
    changes = project.changes("physics", model.name)
    return next((each.default for each in changes if each.path == path), None)


def _table(value: object) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


# Write a value per solid, or per field, whole. An empty one is the default, in a fork too.
def _write_table(model: PhysicsModel, path: str, table: dict[str, Any]) -> None:
    models = model.project.models
    if table:
        models.set_value("physics", model.name, path, table)
    else:
        models.set_values("physics", model.name, {}, defaults=(path,))


# Write the list of terms a chip names. None is the registered model's own terms, in a fork too,
# whose source may hold a list; a reset follows the source again.
def _write_terms(model: PhysicsModel, value: object, *, reset: bool) -> None:
    models = model.project.models
    if reset:
        models.set_values("physics", model.name, {}, resets=(TERMS_PATH,))
    elif value is None:
        models.set_values("physics", model.name, {}, defaults=(TERMS_PATH,))
    elif isinstance(value, list) and all(isinstance(each, str) for each in value):
        models.set_value("physics", model.name, TERMS_PATH, value)
    else:
        raise InvalidValueError(
            f"{FIELDS[TERMS_PATH].label} is a list of names, not {text_of(value)}."
        )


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


# Return whether a path is a correction's model, which a parameter set names.
def _set_model(path: str) -> bool:
    name = path.removeprefix(f"{CORRECTIONS}.").partition(".")[0]
    return path == f"{CORRECTIONS}.{name}.model" and name in CORRECTED


# Return why the presets cannot be pressed, or None: a model that reads no correction holds them.
def _presets_held(model: PhysicsModel) -> str | None:
    read = [name for name in CORRECTED if not model.unread(f"{CORRECTIONS}.{name}.model")]
    if read or not model.unread(STERIC[0]):
        return None
    return f"{model.shown(MODEL)} reads no correction. Choose another model in Equations."


# Return a parameter set's text; a file that is missing or is not UTF-8 text is refused.
def _set_text(source: Path) -> str:
    try:
        return source.read_bytes().decode("utf-8")
    except OSError:
        message = f"{source.name} cannot be read. Choose a file that exists."
        raise InvalidValueError(message) from None
    except UnicodeDecodeError:
        raise InvalidValueError(
            f"{source.name} is not UTF-8 text. A parameter set is a UTF-8 .yaml file."
        ) from None


# Check a parameter set's text as the library reads it; refuse it in the reader's words.
def _read_set(text: str, source: str) -> CorrectionDocument:
    try:
        return parse_corrections(text, source)
    except ValidationError as error:
        first = error.errors()[0]
        where = ".".join(str(part) for part in first["loc"])
        words = said(first)
        raise InvalidValueError(
            f"{source}: {where}: {words}" if where else f"{source}: {words}"
        ) from None


def _waits(model: PhysicsModel, look: Look) -> Action:
    """Return the button to what a picture of ``model`` waits for.

    A study where the project holds none; what refuses the shown study with this model; else
    the region the shown study is drawn on.
    """
    study = model.within()
    if study is None:
        return to_study(model.project)
    shown = StudyModel(model.project, study)
    problem = model.problem()
    if problem is not None:
        return to_cause(blocked_by(shown, problem, look)) or to_blocked(shown, look)
    named = named_models(model.project, study).get("continuum")
    if named is None or named.item is None:
        return to_blocked(shown, look)
    return to_tool(named.item, "continuum:region")


def _summary(rows: list[TableRow], empty: str | None = None) -> FormTable:
    return FormTable(
        id="parameter-set",
        title="Parameter set",
        columns=["Part", "Values"],
        rows=rows,
        empty=empty,
        folds=True,
        folded=True,
    )


# Each row of a set's summary, its numbers in the user's figures.
def _summary_rows(document: CorrectionDocument, look: Look) -> list[TableRow]:
    rows = [
        TableRow(
            id=f"species-{name}",
            label=ion_text(name),
            lines=[
                f"z = {species.z:+d}".replace("-", "\N{MINUS SIGN}"),
                f"D\u2070 = {look.text(species.diffusivity.D0, 'm\u00b2/s')}",
                f"\u03bc\u2070 = {look.text(species.mobility.mu0, 'm\u00b2/(V s)')}",
                f"Steric diameter = {look.text(species.steric_diameter_nm, 'nm')}",
            ],
        )
        for name, species in document.species.items()
    ]
    solvent = document.solvent
    rows.append(
        TableRow(
            id="solvent",
            label="Water",
            lines=[
                f"\u03b7\u2070 = {look.text(solvent.viscosity.eta0, 'Pa s')}",
                f"\u03c1\u2070 = {look.text(solvent.density.rho0, 'kg/m\u00b3')}",
                f"\u03b5\u1d63\u2070 = {look.text(solvent.permittivity.eps_r0, '')}",
                f"Steric diameter = {look.text(solvent.water_steric_diameter_nm, 'nm')}",
            ],
        )
    )
    low, high = document.concentration_validity_M
    rows += [
        TableRow(
            id="temperature", label="Temperature", lines=[look.text(document.temperature_K, "K")]
        ),
        TableRow(
            id="range",
            label="Fitted range",
            lines=[f"{look.text(low, 'M')} to {look.text(high, 'M')}"],
        ),
        TableRow(
            id="solids",
            label="Solid permittivities",
            lines=[
                f"{solid} {look.text(value, '')}"
                for solid, value in document.dielectrics.model_dump().items()
            ],
        ),
    ]
    return rows
