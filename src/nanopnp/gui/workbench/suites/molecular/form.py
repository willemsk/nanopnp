"""One tool's form of one molecular model: the sections that the host draws."""

from __future__ import annotations

import hashlib
import time
from typing import TYPE_CHECKING, Any, Literal

from nanopnp.api.project.first import PQR_NO_OUTLINE
from nanopnp.core.errors import listed
from nanopnp.gui.web.builds import BUILDS, MODEL_BLOCKED, REFUSED
from nanopnp.gui.web.checks import said
from nanopnp.gui.web.fields import FIELDS, plain, term_of, value_in
from nanopnp.gui.web.layers import section
from nanopnp.gui.web.molecular import (
    EDIT_KINDS,
    EDIT_STATES,
    OVERLAY_MOST,
    TRAJECTORY_SUFFIXES,
    MolecularModel,
    centre_shown,
    draft,
    edit_text,
)
from nanopnp.gui.web.molview import COLOURINGS, frame_count, net_changes, residues
from nanopnp.gui.web.settings import SETTINGS
from nanopnp.gui.web.study import number_held
from nanopnp.gui.workbench.forms import (
    Action,
    Choice,
    FormField,
    FormNote,
    FormSection,
    FormTable,
    TableRow,
)
from nanopnp.gui.workbench.suites.molecular.read import _MolecularRead
from nanopnp.gui.workbench.suites.molecular.words import (
    NAME,
    SOURCE,
    _height_hint,
    _in_hand,
    _over_frames,
    _recorded_frames,
    _source_suffixes,
)
from nanopnp.gui.workbench.suites.served import (
    EXPOSE,
    blocked_note,
    default,
    field_refusal,
    fork_of,
    misread_field,
    problem_words,
    recorded,
    shown_default,
    to_box,
    to_build,
    to_structure,
    unloaded,
)
from nanopnp.io.project import INPUTS_FOLDER
from nanopnp.pipeline.checks import options_at
from nanopnp.structure.fetch import OPM_CITE

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.gui.web.molview import NetChange
    from nanopnp.gui.web.screens import Tool
    from nanopnp.gui.workbench.interface import Context

TRAJECTORY = "structure.ensemble.trajectory"
SETTING = "settings"
"""A look's value that follows the user's setting."""
# A PQR model says why in its note ``pqr``: a held field and an empty table say it no more.
PQR_HELD = "Set by the PQR file."
GROUPED_HELD = "The chains are named in groups, as A+B. Change the groups in Chains."
NO_STRUCTURE = "Choose a structure file first."
UNBUILT_CHANGE = "Build the protonation to see how the edit changes the net charge."
ONE_FRAME = "The ensemble has only one frame."
PQR_BUILT = "Nothing to build."
FETCH_SETTING = "fetch_structures"
FETCH_ID = "fetch.id"
FETCH_SOURCE = "fetch.source"
FETCH_ASSEMBLY = "fetch.assembly"
FETCH_UNTYPED = "Enter a PDB ID first, such as 2WCD."
FETCH_SOURCES = {"rcsb": "RCSB databank", "opm": "OPM database"}
"""Where a structure is fetched from, by the library's name of it."""
ONE_FILE = "OPM has only one file for each entry."
"""Why no assembly is chosen of an entry fetched from OPM."""
TERMS = {
    "structure.symmetry.point_group": ["point-group"],
    "charge.ph": ["pka"],
    "charge.titration": ["titration"],
    "prepare.registration": ["registration-residues"],
    "cis": ["cis-and-trans"],
    "variant.kind": ["variant"],
    EXPOSE: ["exposed-value"],
}
"""The glossary's terms each field names."""
EMPTY_SOURCE_HELP = (
    "Choose a structure, or a PQR file, which already contains the charges and radii of the atoms."
)
"""The structure file's help while the model reads no file, the one time it takes a PQR file."""
HELPS = {
    "structure.symmetry.point_group": "Use C1 for a pore without symmetry.",
    "charge.ph": "PROPKA compares the pKa of each group with this pH.",
    "charge.titration": "Without a titration, each group keeps the force field's standard state.",
}
"""Each field's help, which names the field's glossary term, the host marking it."""


# One tool's form of one model, read once: the sections the host draws.
class _Form:
    def __init__(
        self, side: _MolecularRead, context: Context, model: MolecularModel, tool: Tool
    ) -> None:
        self.side = side
        self.context = context
        self.model = model
        self.tool = tool
        self.look = side.look(model)
        self.body = model.written()
        self.loads = model.loads()
        self.unloaded = "" if self.loads else unloaded(model)
        try:
            found = model.project.changes("molecular", model.name)
        except (*REFUSED, OSError):
            found = ()
        self.changes = {change.path: change.kind for change in found}
        self.fork = fork_of(context.look, model.project, "molecular", model.name, found)
        self.problem = model.problem()
        self.refusal = model.refusal()
        self.said = None if self.refusal is None else said(self.refusal[1], self.context.look)
        self.usable = self.loads and self.problem is None
        self.unusable = self.unloaded or f"{MODEL_BLOCKED}. Correct it first."
        self.structure = self.usable and model.has_structure()
        self.pqr = self.usable and not self.structure and model.pqr() is not None
        # A new model that names neither a structure nor a PQR file takes its structure first.
        self.empty = self.usable and not self.structure and not self.pqr

    def text(self, value: object, unit: str = "", *, exact: bool = False) -> str:
        if not isinstance(value, int | float) or isinstance(value, bool):
            return "unknown"
        return self.context.look.text(value, unit, exact=exact)

    def held(self, *, path: str | None = None) -> str | None:
        """Return why the tool's values cannot be set: the file, or a PQR model.

        A model with no structure yet holds every value but ``path`` the structure file's.
        """
        if not self.loads:
            return self.unloaded
        if self.pqr:
            return PQR_HELD
        if self.empty and path != SOURCE:
            return NO_STRUCTURE
        return None

    def sections(self) -> list[FormSection]:
        """Return the form: its notes and build, the tool's own, then what is built and recorded."""
        drawn = getattr(self, f"_{self.tool.id}")()
        built = [] if self.tool.id == "exposed" else [self.built()]
        record = recorded(self.model, self.tool.id, self.context.look)
        return [self.notes(), *drawn, *built, *record]

    # -- the notes and the build -------------------------------------------------------------

    def notes(self) -> FormSection:
        model = self.model
        notes = []
        if self.fork is not None and self.tool.id != "exposed":
            notes.append(self.fork.note())
        if self.pqr and self.tool.id != "exposed":
            notes.append(
                FormNote(
                    id="pqr",
                    tone="info",
                    lines=[
                        "A PQR file supplies the atoms and charges, so there is nothing to "
                        "prepare, align or protonate.",
                        PQR_NO_OUTLINE,
                    ],
                )
            )
        progress = model.progress()
        if progress is not None:
            k, n, title, began = progress
            if began is None:
                words = f"Queued: {n} stages to build"
            else:
                started = time.strftime("%H:%M:%S", time.localtime(began))
                words = f"Building: stage {k} of {n}, {title}, started at {started}"
            notes.append(FormNote(id="progress", tone="info", lines=[f"{words}."]))
        if self.problem is not None:
            notes.append(
                FormNote(
                    id="problem",
                    tone="error",
                    title="No case",
                    lines=[problem_words(self.model, self.problem, self.context.look)],
                )
            )
        if self.structure and self.tool.id == "view" and (missing := model.not_built()):
            # The protonation's build walks through the ensemble's.
            waits = to_build(model, f"{NAME}:protonation")
            notes.append(
                FormNote(
                    id="unbuilt",
                    tone="info",
                    lines=[f"Not built: {listed(missing, 'and')}. Build each one in its tool."],
                    actions=[] if waits is None else [waits],
                )
            )
        if self.usable:
            dismissed = self.side.dismissed_of(model)
            for key, words in model.warnings(self.tool.id, self.text):
                if key in dismissed:
                    continue
                notes.append(
                    FormNote(
                        id=f"warning-{hashlib.sha256(key.encode()).hexdigest()[:8]}",
                        tone="warning",
                        lines=[plain(words, self.context.look)],
                        actions=[Action(id=f"dismiss-warning:{key}", label="Dismiss")],
                    )
                )
        if self.refusal is not None:
            notes.append(blocked_note(self.model, self.refusal, self.said, self.context.look))
        return FormSection(notes=notes, actions=self.actions(progress is not None))

    def actions(self, building: bool) -> list[Action]:
        stage, label, _ = BUILDS.get(self.tool.id, (None, "", ""))
        if stage is None or (self.usable and self.model.unbuilt(self.tool.id) is not None):
            return []
        held = (
            self.unloaded
            if not self.loads
            else self.unusable
            if not self.usable
            else "A build of the model is running."
            if building
            else NO_STRUCTURE
            if self.empty
            else self.model.build_held()
        )
        found = []
        if self.tool.id == "prepare":
            source = self.model.raw_source() if self.structure else None
            found.append(
                Action(
                    id="save-prepared",
                    label="Save prepared",
                    beside=True,
                    held=held or self.held() or (None if source is not None else NO_STRUCTURE),
                )
            )
        found.append(Action(id="build", label=label, primary=True, held=held))
        if building:
            found.append(Action(id="cancel", label="Cancel"))
        return found

    # -- a field ---------------------------------------------------------------------------

    def field(self, path: str, *, label: str | None = None) -> FormField:
        spec = FIELDS[path]
        own = value_in(self.body, path)
        shown = own if own is not None else default(path)
        options = [str(option) for option in options_at(path) or ()]
        value: Any
        kind: Literal["number", "text", "choice", "toggle", "file"]
        choices = None
        if spec.kind == "switch":
            kind, value = "toggle", bool(shown)
        elif spec.kind == "number":
            kind, value = "number", number_held(shown)
        elif options:
            kind, value = "choice", None if shown is None else str(shown)
            choices = [Choice(value=option, label=option) for option in options]
        else:
            kind, value = "text", None if shown is None else str(shown)
        extra: dict[str, Any] = {}
        if path in (SOURCE, TRAJECTORY):
            kind = "file"
            extra = {
                "accepts": list(
                    _source_suffixes(self.model) if path == SOURCE else TRAJECTORY_SUFFIXES
                ),
                "folder": str(self.model.project.root / INPUTS_FOLDER),
            }
        field = FormField(
            id=path,
            label=label or spec.label,
            kind=kind,
            value=value,
            unit=spec.unit or None,
            choices=choices,
            default=shown_default(path),
            changed=self.changes.get(path),
            hint=spec.hint if value is None and spec.hint else None,
            held=self.held(path=path),
            resets=own is not None and path != SOURCE,
            help=(
                EMPTY_SOURCE_HELP
                if self.empty and path == SOURCE
                else HELPS.get(path) or spec.help or None
            ),
            terms=TERMS.get(path),
            term=term_of(path),
            **extra,
            **field_refusal(path, self.body, self.problem, self.refusal, self.said),
        )
        if self.fork is not None:
            field = self.fork.field(field)
        return field.model_copy(update=misread_field(self.model, path, self.context.look))

    def own(  # noqa: PLR0913 - a field of the side's own, each part a keyword
        self,
        id: str,
        label: str,
        kind: Literal["number", "text", "choice", "toggle"],
        value: object,
        *,
        choices: list[Choice] | None = None,
        unit: str | None = None,
        help: str | None = None,
        hint: str | None = None,
        held: str | None = None,
        step: float | None = None,
        search: bool = False,
        keeps_unit: bool = False,
        term: str | None = None,
    ) -> FormField:
        return FormField(
            id=id,
            label=label,
            kind=kind,
            value=value if isinstance(value, float | int | str | bool) else None,
            choices=choices,
            unit=unit,
            keeps_unit=keeps_unit,
            help=help,
            hint=hint,
            held=held,
            step=step,
            search=search,
            terms=TERMS.get(id),
            term=term,
        )

    def colour(self) -> FormField:
        return self.own(
            "look.colour",
            "Colour by",
            "choice",
            self.look["colour"],
            choices=[Choice(value=k, label=v) for k, v in COLOURINGS.items()],
            held=None if self.usable else self.unusable,
        )

    def find(self) -> FormField:
        return self.own(
            "look.find",
            "Find a residue",
            "text",
            self.look["find"] or None,
            help="Enter a residue as GLU 57, 57 or A:57.",
            held=None
            if self.structure or self.pqr
            else NO_STRUCTURE
            if self.empty
            else self.unusable,
        )

    def built(self) -> FormSection:
        rows = [
            TableRow(id=name, label=name, lines=[value])
            for name, value, _ in (
                self.model.readout(self.tool.id, self.text) if self.usable else []
            )
        ]
        # Each row's value stands under its name, so no head stands over the column.
        empty = PQR_BUILT if self.pqr else "Not built yet."
        waits = to_structure(self.model.name) if self.empty else None
        if self.structure and self.tool.id == "view":
            # The view's own form builds nothing; the protonation's build walks through both.
            waits = to_build(self.model, f"{NAME}:protonation")
        table = FormTable(
            id="built",
            title="Built",
            columns=[],
            rows=rows,
            empty=empty,
            next=None if rows else waits,
        )
        return FormSection(title="Built", tables=[table])

    # -- each tool's sections ----------------------------------------------------------------

    def _prepare(self) -> list[FormSection]:
        model = self.model
        held = self.held()
        found = model.chains() if self.structure else ()
        chosen = model.kept_chains()
        named = (
            set(found)
            if chosen == "all"
            else {c.strip() for c in chosen.replace("+", ",").split(",")}
        )
        renamed = model.renamed() if self.structure else {}
        # A row toggles one chain, which would break a group apart.
        toggles = held or (GROUPED_HELD if "+" in chosen else None)
        chains = FormTable(
            id="chains",
            title="Chains in file",
            columns=["Chain"],
            rows=[
                TableRow(
                    id=chain,
                    label=chain,
                    lines=[f"Chain {renamed[chain]} of the prepared file"]
                    if chain in renamed
                    else [],
                    pressed=chain in named,
                    actions=[Action(id=f"chain:{chain}", label=f"Use chain {chain}", held=toggles)],
                )
                for chain in found
            ],
            empty=None
            if found
            else "All chains of a PQR file are used."
            if self.pqr
            else "Choose a structure file to see its chains.",
            next=to_structure(model.name) if self.empty else None,
            folds=True,
            folded=True,
        )
        # The section's title names the file, and its first field says it in one word.
        source = self.field(SOURCE, label="File")
        fields = [self.field(path) for path in self.tool.fields if path != SOURCE]
        held_draft = draft(model) if self.structure else None
        prepared = model.orientation_note() if self.structure else None
        # No angle or height takes a step: the field would snap an estimated or typed value to it.
        orientation = [
            self.own(
                "prepare.tilt",
                "Tilt",
                "number",
                None if held_draft is None else held_draft.tilt,
                unit="°",
                hint="Blank: estimated when the structure is saved.",
                held=held,
            ),
            self.own(
                "prepare.azimuth",
                "Azimuth",
                "number",
                None if held_draft is None else held_draft.azimuth,
                unit="°",
                held=held,
            ),
        ]
        cis = FormNote(
            id="cis",
            tone="info",
            lines=[
                *([] if self.structure else [NO_STRUCTURE]),
                *([] if prepared is None else [prepared]),
                *([] if held_draft is None else [f"{held_draft.cis()}."]),
            ],
            terms=TERMS["cis"],
        )
        membrane = [
            self.own(
                "prepare.registration",
                "Registration residues",
                "text",
                None if held_draft is None else held_draft.registration or None,
                help="First and last residue, such as 164:186.",
                term="registration-residues",
                held=held,
            ),
            self.own(
                "prepare.centre",
                "Centre, z",
                "number",
                None if held_draft is None else centre_shown(model, held_draft),
                unit="nm",
                hint=None if held_draft is None else _height_hint(model, held_draft.keep_height),
                held=held,
            ),
        ]
        leaflets = FormNote(
            id="leaflets",
            tone="info",
            lines=[
                "This is the height of the centre of the registration residues, or of all C-alpha "
                "atoms.",
                *([model.leaflets(self.text)] if self.usable else []),
            ],
            terms=TERMS["prepare.registration"],
        )
        moves = [
            Action(
                id="estimate",
                label="Estimate",
                held=held or (None if self.structure else NO_STRUCTURE),
            ),
            Action(
                id="flip", label="Flip", held=held or (None if self.structure else NO_STRUCTURE)
            ),
        ]
        return [
            *self.source_sections(source),
            FormSection(title="Chains and symmetry", fields=fields, tables=[chains]),
            FormSection(title="Orientation", notes=[cis], fields=orientation, actions=moves),
            FormSection(title="Membrane", notes=[leaflets], fields=membrane),
        ]

    def source_sections(self, source: FormField) -> list[FormSection]:
        """Return *Structure file*: the file, and *PDB ID* and *Fetch* where the setting allows.

        The file that a fetch replaces is named over *Fetch*, in a part of its own with no title.
        """
        if self.side.opened.settings.value(FETCH_SETTING) is not True:
            return [FormSection(title="Structure file", fields=[source])]
        held = self.held(path=SOURCE)
        typed = str(self.look["fetch"])
        opm = self.look["fetch_source"] == "opm"
        replaced = self.model.source() if self.structure else None
        fields = [
            source,
            self.own(
                FETCH_ID,
                "PDB ID",
                "text",
                typed or None,
                help="Four characters, such as 2WCD. The download becomes the structure file.",
                held=held,
            ),
            self.own(
                FETCH_SOURCE,
                "Source",
                "choice",
                self.look["fetch_source"],
                choices=[Choice(value=k, label=v) for k, v in FETCH_SOURCES.items()],
                help="OPM contains only membrane proteins. In its files, the membrane is centred "
                "at z = 0.",
                hint=OPM_CITE if opm else None,
                held=held,
            ),
            self.own(
                FETCH_ASSEMBLY,
                "Biological assembly",
                "number",
                None if opm else self.look["fetch_assembly"],
                help="Needed when the deposited entry contains only part of the ring.",
                hint=None if opm else "Blank: entry as deposited.",
                held=held or (ONE_FILE if opm else None),
                step=1,
            ),
        ]
        action = Action(
            id="fetch",
            label="Fetch",
            held=held or (None if typed else FETCH_UNTYPED),
        )
        notes = []
        if replaced is not None:
            line = f"Fetch replaces {replaced.name}."
            notes.append(FormNote(id="replaces", tone="info", lines=[line]))
        return [
            FormSection(title="Structure file", fields=fields),
            FormSection(notes=notes, actions=[action]),
        ]

    def _ensemble(self) -> list[FormSection]:
        count = frame_count(self.model) if self.structure else 1
        at = min(int(self.look["frame"]), count - 1)
        # One frame has no span for a slider to move along: its box is held instead.
        frame = FormField(
            id="look.frame",
            label="Frame shown",
            kind="slider" if count > 1 else "number",
            value=at + 1,
            min=1 if count > 1 else None,
            max=count if count > 1 else None,
            step=1,
            hint=self.frame_hint(at, count),
            held=None if count > 1 else ONE_FRAME,
            terms=TERMS.get("look.frame"),
        )
        overlay = self.own(
            "look.overlay",
            f"Overlay first {OVERLAY_MOST} frames",
            "toggle",
            bool(self.look["overlay"]),
            held=None if count > 1 else ONE_FRAME,
        )
        return [
            FormSection(fields=[self.field(path) for path in self.tool.fields]),
            FormSection(title="Frames", fields=[frame, overlay]),
        ]

    def frame_hint(self, at: int, count: int) -> str | None:
        """Say which frame of the file the frame shown is, and its time, where the slider does not.

        None where the ensemble kept each of the file's frames and the file records no time: the
        slider's value is then the file's frame.
        """
        recorded = _recorded_frames(self.model) if self.structure else None
        if recorded is None or at >= len(recorded.indices):
            return f"1 to {count}."
        case = self.model.case()
        structure = None if case is None else case.structure
        # A file with no trajectory records no times: MDAnalysis gives its models 1 ps apart.
        timed = structure is not None and structure.ensemble.trajectory is not None
        if not timed and recorded.indices == tuple(range(recorded.available)):
            return None
        said = f"The file's frame {recorded.indices[at] + 1} of {recorded.available}"
        if timed:
            said += f", at {self.text(recorded.times_ns[at], 'ns')}"
        return f"{said}."

    def _protonation(self) -> list[FormSection]:
        # Before the protonation is built, no table can say that it found none.
        found = self.pqr or "protonation" in self.model.artefacts()
        none = "None." if found else "Not built yet."
        waits = to_structure(self.model.name) if self.empty else None
        unapplied = self.model.unapplied(self.text) if self.usable else []
        picked = set(self.look["picked"])
        states = FormTable(
            id="unapplied",
            title="Unapplied states",
            columns=["State"],
            rows=[
                TableRow(
                    id=key,
                    label=line,
                    pressed=key in picked,
                    actions=[Action(id=f"pick:{key}", label="Select residue")],
                )
                for line, key in unapplied
            ],
            empty=none,
            next=waits,
            folds=True,
        )
        warned = self.model.protonation_warnings() if self.usable else []
        warnings = FormTable(
            id="warnings",
            title="Warnings",
            columns=["Warning"],
            rows=[
                TableRow(id=str(k), label=line.removeprefix("● ")) for k, line in enumerate(warned)
            ],
            empty=none,
            next=waits,
            folds=True,
        )
        differed = self.model.chain_differences(self.text) if self.usable else []
        differences = FormTable(
            id="differences",
            title="Differences",
            columns=["Residue"],
            rows=[TableRow(id=str(k), label=line) for k, line in enumerate(differed)],
            empty=none,
            next=waits,
            folds=True,
        )
        return [
            FormSection(fields=[self.field(path) for path in self.tool.fields]),
            FormSection(
                title="Molecule",
                fields=[self.colour(), self.find()],
                notes=self.picked_residue(),
                tables=[states, warnings, differences],
            ),
        ]

    def picked_residue(self) -> list[FormNote]:
        """Name the residue picked, with a link to Charge edit that takes it as the edit's."""
        picked = [str(each) for each in self.look["picked"]]
        if not picked or not self.structure:
            return []
        named = dict(residues(self.model))
        return [
            FormNote(
                id="picked",
                tone="info",
                title="Selected residue",
                lines=[named.get(picked[0], picked[0])],
                actions=[
                    Action(
                        id="show-edit",
                        label="Edit in Charge edit",
                        command="app:show-tool",
                        args={"item": f"{NAME}/{self.model.name}", "tool": f"{NAME}:edit"},
                    )
                ],
            )
        ]

    # The button of an empty list of edits: to the residue of the first, once the ensemble that
    # lists the residues is built.
    def _first_edit(self) -> Action | None:
        if self.empty:
            return to_structure(self.model.name)
        if self.pqr:
            return None
        if not self.model.residue_choices():
            return to_build(self.model, f"{NAME}:prepare")
        item = f"{NAME}/{self.model.name}"
        return to_box(item, "edit.residue", f"{NAME}:edit", "Choose a residue")

    def _edit(self) -> list[FormSection]:
        model = self.model
        held = self.held()
        edit = self.side.edit(model)
        named = model.residue_choices() if self.structure else {}
        kind = str(edit["kind"])
        fields = [
            self.own(
                "edit.residue",
                "Residue",
                "choice",
                edit["residue"],
                choices=[Choice(value=label, label=label) for label in named],
                help="Search for one, or select it in the molecule or in the titratable groups.",
                search=True,
                held=held or (None if named else "Build the ensemble first to list its residues."),
            ),
            self.own(
                "edit.kind",
                "Edit",
                "choice",
                kind,
                choices=[Choice(value=k, label=v) for k, v in EDIT_KINDS.items()],
                held=held,
            ),
        ]
        if kind == "state":
            fields.append(
                self.own(
                    "edit.state",
                    "State",
                    "choice",
                    edit["state"],
                    choices=[Choice(value=s, label=s) for s in EDIT_STATES],
                    held=held,
                )
            )
        else:
            fields.append(
                self.own(
                    "edit.number",
                    EDIT_KINDS[kind],
                    "number",
                    edit["number"],
                    unit="e" if kind == "charge_change_e" else "\u00d7",
                    keeps_unit=kind == "charge_change_e",
                    step=1 if kind == "charge_change_e" else None,
                    held=held,
                )
            )
        listed_edits = model.edits() if self.usable else []
        staged = model.staged()
        in_hand = _in_hand(edit)
        changes = (
            net_changes(model, [*listed_edits, in_hand]) if self.structure and not held else None
        )
        said = [] if changes is None else [self.net_change(each) for each in changes]
        rows = [
            TableRow(
                id=str(index),
                label=edit_text(entry),
                lines=[line for line in said[index : index + 1] if line],
                actions=[
                    Action(
                        id=f"remove-edit:{index}",
                        label=f"Remove the edit of {entry.get('residue', '?')}",
                        icon="remove",
                        held=held,
                    )
                ],
            )
            for index, entry in enumerate(listed_edits)
        ]
        edits = FormTable(
            id="edits",
            title="Edits",
            columns=["Edit"],
            rows=rows,
            empty="None.",
            next=None if rows else self._first_edit(),
        )
        notes = (
            [
                FormNote(
                    id="staged",
                    tone="warning",
                    lines=[("Not saved yet. Save the edits as a variant.")],
                )
            ]
            if staged
            else []
        )
        if changes is None:
            change = [UNBUILT_CHANGE] if self.structure and not held else []
        else:
            change = [line for line in said[-1:] if line]
        sections = [
            FormSection(
                title="New edit",
                notes=[
                    FormNote(
                        id="every",
                        tone="info",
                        lines=["An edit applies to the residue in every chain and frame."],
                    ),
                    *([FormNote(id="net-change", tone="info", lines=change)] if change else []),
                ],
                fields=fields,
                actions=[Action(id="add-edit", label="Add edit", held=held)],
            ),
            FormSection(notes=notes, tables=[edits]),
        ]
        if self.structure and not model.in_place():
            variant = [
                self.own("variant.name", "Name", "text", edit["name"]),
                self.own(
                    "variant.kind",
                    "Kind",
                    "choice",
                    "copy" if edit["copy"] else "linked",
                    choices=[
                        Choice(value="linked", label="Linked: follows the parent's values"),
                        Choice(value="copy", label="Full copy: contains every value itself"),
                    ],
                ),
            ]
            save = Action(
                id="save-variant",
                label="Save as variant",
                held=None if staged else "Add an edit first, because a variant needs at least one.",
            )
            sections.append(FormSection(title="Variant", fields=variant, actions=[save]))
        sections.append(FormSection(title="Molecule", fields=[self.colour()]))
        return sections

    def net_change(self, found: NetChange | None) -> str | None:
        """Say an edit's copies and how it moves the net charge."""
        if found is None:
            return None
        if found.refusal is not None:
            return found.refusal
        change = _over_frames(found.change_e, self.text, signed=True)
        before = _over_frames(found.before_e, self.text)
        after = _over_frames(found.after_e, self.text)
        return f"{found.copies} copies: {change}. Net charge from {before} to {after}."

    def _view(self) -> list[FormSection]:
        held = None if self.structure or self.pqr else NO_STRUCTURE if self.empty else self.unusable
        settings = self.side.opened.settings
        fields = [
            self.colour(),
            self.setting("look.background", "viewer_background", self.look["background"], settings),
            self.setting("look.charges", "charge_colours", self.look["charges"], settings),
            self.find(),
        ]
        return [
            FormSection(fields=fields),
            section(
                self.model.project.models.layers(self.model.name),
                held,
                positive=self.side.positive(self.context, self.look),
            ),
        ]

    def setting(self, id: str, setting: str, value: object, settings: Any) -> FormField:  # noqa: ANN401 - the window's settings
        declared = SETTINGS[setting]
        offered = declared.choices or {}
        current = str(settings.value(setting))
        return self.own(
            id,
            declared.title.replace("3D view background", "Background"),
            "choice",
            value or SETTING,
            choices=[
                Choice(
                    value=SETTING, label=f"Same as in Settings ({offered.get(current, current)})"
                ),
                *(Choice(value=k, label=v) for k, v in offered.items()),
            ],
        )

    def _exposed(self) -> list[FormSection]:
        return [
            self.side.exposing.section(
                self.model, self.context.look, loads=self.loads, terms=TERMS[EXPOSE]
            )
        ]
