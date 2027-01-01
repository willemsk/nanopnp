"""One tool's form of one physics model: the sections that the host draws."""

from __future__ import annotations

from collections.abc import Iterator
from typing import TYPE_CHECKING, Any, Literal

from nanopnp.core.errors import InvalidValueError, NanopnpError, UnknownNameError, listed
from nanopnp.gui.web.blocked import Blocked, blocked_by
from nanopnp.gui.web.builds import REFUSED
from nanopnp.gui.web.fields import FIELDS, plain, term_of
from nanopnp.gui.web.library import composition_words
from nanopnp.gui.web.physics import (
    CONCENTRATION,
    MODEL,
    NAMES,
    PARAMETERS,
    PERMITTIVITIES,
    STERIC,
    PhysicsModel,
    field_tex,
)
from nanopnp.gui.web.plane import ROLE_TITLES, SOLID_PICK, mesh_stored
from nanopnp.gui.web.screens import CORRECTED
from nanopnp.gui.web.study import StudyModel, number_held
from nanopnp.gui.workbench.forms import (
    Action,
    Choice,
    FormField,
    FormNote,
    FormSection,
    FormTable,
    TableRow,
)
from nanopnp.gui.workbench.interface import Look
from nanopnp.gui.workbench.suites.physics.words import (
    CANNOT_RUN,
    WALL_CHARGE,
    _presets_held,
    _set_model,
    _summary,
    _summary_rows,
    _symbol_line,
    _unit,
    _waits,
)
from nanopnp.gui.workbench.suites.served import (
    EXPOSE,
    fork_of,
    misread_field,
    problem_words,
    showable,
    to_field,
    unloaded,
)
from nanopnp.io.defaults import VALIDATED_CORRECTIONS
from nanopnp.io.models import owner_of
from nanopnp.io.project import INPUTS_FOLDER
from nanopnp.io.switches import SWITCHES
from nanopnp.materials.corrections import load_corrections
from nanopnp.physics.registry import TERMS_PATH, case_model, composes, composition, role_conditions
from nanopnp.physics.terms import CONDITIONS, symbols_in
from nanopnp.pipeline.checks import APPLIED_WALLS, options_at
from nanopnp.post.definitions import DefinitionError, field_names

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.core.errors import Refusal
    from nanopnp.gui.web.screens import Tool
    from nanopnp.gui.workbench.suites.physics.side import PhysicsSide
    from nanopnp.io.models import ExposedValue


SHOWN_IN = "shown-in"
MESH = "mesh"
WALL_DISTANCE = ("numerics.wall_distance.sources", "numerics.wall_distance.max_distance_nm")
UNLISTED = "Not listed while the study is blocked"
STRAY = "Not a field of this model"
NOT_APPLIED = "Not applied in this release."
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
    **{record.path: ["changed-setting"] for record in SWITCHES},
}
"""The glossary's terms each field names."""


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
        self.changes = {change.path: change for change in changes}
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
            lines=[f"{name} uses none of these values. Choose another model {where}."],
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
            help="The study that gives the other values, such as the mesh and the bias.",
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
                held = held or "The correction is none, so no part of it applies."
        change = self.changes.get(path)
        field = FormField(
            id=path,
            label=label or spec.label,
            kind=kind,
            value=value,
            unit=spec.unit or None,
            choices=choices,
            # A reset gives a correction its validated value, and not the schema's ``none``. A
            # changed value's default is the one its mark is told from.
            default=self.corrections.get(
                path,
                showable(
                    model.unset(path)
                    if change is None or change.default is None
                    else change.default
                ),
            ),
            changed=None if change is None else change.kind,
            terms=TERMS.get(path),
            term=term_of(path),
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
        unset = self.model.own(path) is None and self.model.unset(path) is None
        return {
            "refusal": "Enter a value." if unset else "Change this value.",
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
            title, lines = f"{name} does not take a list of terms", ["The model's file has one."]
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
            lines=[f"It uses {runs}. The equations show the model's terms."],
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
        """Return *Parameter set*: the set, an added file, *Duplicate* and an own set's text."""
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
                help="Copies the file into the project's inputs and selects it.",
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
                    help=(
                        "Saved when you leave the box. Text that is not a valid parameter "
                        "set is not saved."
                    ),
                )
            )
        clone = Action(id="clone", label="Duplicate", held=held)
        return FormSection(title="Parameter set", fields=fields, actions=[clone])

    def summary(self) -> FormTable:
        """Return the chosen set's values: each species', the solvent's, and the set's own."""
        try:
            document = load_corrections(self.model.parameter_set())
        except (InvalidValueError, ValueError, OSError) as error:
            return _summary([], f"The parameter set cannot be read: {plain(str(error), self.look)}")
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
            else "The shown study has no stored mesh. Build it in Continuum \u203a Mesh.",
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
        empty = f"{CANNOT_RUN}, so no boundary role is shown."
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
                    actions=[Action(id=f"pick:{name}", label=f"Select {title.lower()}")],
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
