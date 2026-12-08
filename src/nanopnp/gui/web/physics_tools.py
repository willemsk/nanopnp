"""The Physics suite's tool pages: a physics model's values, shown inside the study picked."""

from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING, Any, ClassVar
from urllib.parse import urlencode

from nicegui import run, ui
from nicegui.elements.mixins.text_element import TextElement

from nanopnp.core.errors import NanopnpError, Refusal, UnknownNameError
from nanopnp.core.quantities import unit_of
from nanopnp.gui.web.chart import Chart
from nanopnp.gui.web.fields import FIELDS
from nanopnp.gui.web.frame import Views, heading
from nanopnp.gui.web.physics import (
    CONCENTRATION,
    MODEL,
    NAMES,
    ORDERS,
    STERIC,
    PhysicsModel,
    field_tex,
)
from nanopnp.gui.web.plane import ROLE_TITLES, mesh_stored, physics_chart
from nanopnp.gui.web.screens import CORRECTED, Tool, field_control
from nanopnp.gui.web.shell import Shell
from nanopnp.gui.web.tools import _Pane, _value_of, _view_table, current_name
from nanopnp.io.models import Kind
from nanopnp.physics.registry import case_model, declaration, role_conditions
from nanopnp.physics.terms import CONDITIONS, Symbol, Term, symbols_in, written
from nanopnp.pipeline.checks import APPLIED_WALLS, options_at
from nanopnp.post.definitions import DefinitionError, field_names

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.case import Case
    from nanopnp.io.resolved import ResolvedCase

__all__ = ["current_physics", "physics_page"]

# Today's names of the logic both shells share, which the Study suite's pages import.
_field_tex = field_tex

SPECIES = "electrolyte.species"
DRIVER = "electrolyte.driver"
WALL_CHARGE = "boundary_conditions.wall_charge_C_m2"
UNLISTED = "Not listed while the study cannot run"
"""What a name's field is, while the shown study lists no fields."""
LATER = ", later"
"""What an option this release does not apply says after its name."""
WALL_DISTANCE = ("numerics.wall_distance.sources", "numerics.wall_distance.max_distance_nm")
COMPOSER = (
    "Later: the composer builds a model from registered terms. It comes in a later phase. Until "
    "then, choose a registered model."
)


def current_physics(shell: Shell) -> PhysicsModel | None:
    """Return the physics model the tools edit, shown in the study the window chose for it."""
    project, name = shell.bench.project, current_name(shell, "physics")
    if project is None or name is None:
        return None
    return PhysicsModel(project, name, shell.queue, shown_in=shell.shown_in.get(name))


class _PhysicsPane(_Pane[PhysicsModel]):
    kind: ClassVar[str] = "physics"
    model_kind: ClassVar[Kind] = "physics"

    def __init__(self, shell: Shell, tool: Tool, built: Views, focus: str) -> None:
        super().__init__(shell, tool, built, focus, current_physics(shell))
        self.look: dict[str, str] = {"pick": "", "mesh": ""}
        self.flags: dict[str, bool] = {}
        self.groups: dict[str, tuple[str, ...]] = {}
        self.later_box: ui.element
        self.view_box: ui.element
        self.roles_box: ui.element
        # Each field's library name by its row's path, for the mark and the reset of its row.
        self.name_rows: dict[str, str] = {}

    # -- the model and the study it is shown in ---------------------------------------------

    def build_pane(self) -> None:
        # What runs after an event's handler, such as a redraw of the view, waits here.
        self.later_box = ui.element("div").classes("hidden")
        super().build_pane()

    def soon(self, then: Callable[[], Any]) -> None:
        with self.later_box:
            ui.timer(0.01, then, once=True)

    def usable(self) -> bool:
        return self.model is not None and bool(self.model.body())

    def declared_unread(self) -> frozenset[str]:
        return frozenset() if self.model is None else self.model.declared_unread()

    def aside(self, path: str) -> str | None:
        return None if self.model is None else self.model.aside(path)

    def solids(self) -> tuple[str, ...]:
        return () if self.model is None else self.model.solids()

    def subject(self) -> str:
        if self.project is not None and self.model is None:
            return "The project has no physics model. Import a case to add one."
        return super().subject()

    def before_cards(self) -> None:
        # The study the model is shown in comes first: the cards below it speak of that study.
        model = self.model
        if model is None or self.project is None:
            return
        studies = list(self.project.items("study"))
        with self.named("Shown in"):
            if studies:
                ui.select(
                    studies, value=model.within(), on_change=lambda e: self.show_in(str(e.value))
                ).props(
                    "dense outlined options-dense data-control=physics-shown-in "
                    'aria-label="The study the model is shown in"'
                )
            else:
                ui.label("No study. The model is shown over the continuum model.").classes("later")

    def show_in(self, study: str) -> None:
        if self.model is None:
            return
        self.shell.shown_in[self.model.name] = study
        self.soon(self.built.reopen)

    def own_status(self) -> None:
        if self.model is not None:
            ui.label(self.model.status())

    def show_status(self) -> None:
        self.status.clear()
        with self.status:
            if self.model is None:
                ui.label(self.subject())
                return
            self.own_status()

    def show_cards(self, problem: Refusal | None, refusal: tuple[str, Refusal] | None) -> None:
        self.cards.clear()
        self.flagged = None
        with self.cards:
            if problem is not None and self.model is not None:
                found = self.model.card(problem)
                kind = "err" if found.tone == "error" else "warn"
                self.card(kind, found.title, problem, found.path)
            for key, text in self.warnings():
                self.card("warn", "Warning", text, None, dismiss=key)

    # -- a field ----------------------------------------------------------------------------

    def field(self, path: str, body: dict[str, Any], changed: bool, exposed: bool) -> None:
        super().field(path, body, changed, exposed)
        if path == MODEL:
            # A change of model's note stands under the row that made it.
            self.chosen_note()
        model = self.model
        control = self.controls[path]
        if path in APPLIED_WALLS and isinstance(control, ui.select):
            # The walls this release applies, and the rest named as later.
            labels = {
                option: option.replace("_", " ") + ("" if option == APPLIED_WALLS[path] else LATER)
                for option in options_at(path) or ()
            }
            self.writing = False
            try:
                control.set_options(labels, value=control.value)
            finally:
                self.writing = True
            control.props(f':option-disable="o => String(o.label).endsWith({LATER!r})"')
        self.electrolyte_hints(path, control)
        if model is None:
            return
        hint = model.hint(path)
        if hint is not None and path not in (CONCENTRATION, *STERIC):
            with self.rows[path]:
                ui.label(hint).classes("field-hint")
        why = model.held(path, where="above" if self.tool.id == "equations" else "in Equations")
        if why is not None and isinstance(control, ui.select | ui.number | ui.input | ui.switch):
            control.disable()
            # Said where it is seen: a title alone does not reach a keyboard.
            self.rows[path].props(f'title="{why}"')
            with self.rows[path]:
                ui.label(why).classes("field-hint")

    def holds(self, tool_id: str, problem: Refusal) -> tuple[str, str, str] | None:
        model = self.model
        path = None if model is None else self.problem_path(problem)
        found = None if path is None else self.tool_of(path)
        if model is None or found is None or found[0].id != self.suite.id:
            return None
        if found[1].id != tool_id:
            return None
        # The study's own model blocks its run; a preview in another study blocks nothing.
        study = model.within()
        if study is None or model.names_this(study):
            return "✕", "blocked: the study cannot run with the model", "state-err"
        return "●", "preview: the study cannot run with the model", "state-warn"

    def electrolyte_hints(self, path: str, control: ui.element) -> None:
        """Say under an electrolyte value what the parameter set gives for it."""
        if self.model is None:
            return
        if path == SPECIES:
            listed = self.model.ions()
            control.props(f'title="The ions the parameter set gives: {listed}"')
            if isinstance(control, ui.label):
                control.set_text(listed or "none set")
        if path in (CONCENTRATION, *STERIC[1:]) and isinstance(control, ui.number):
            hint = self.model.hint(path)
            if hint is not None:
                control.props(f'hint="{hint}"')

    def problem_path(self, problem: Refusal) -> str | None:
        """Return the field a shown case's refusal is about, its solid's row or another suite's."""
        return None if self.model is None else self.model.problem_path(problem)

    def lead(self, path: str | None) -> str | None:
        found = None if self.model is None else self.model.lead(path)
        return found if found is not None else super().lead(path)

    def fitted(self) -> tuple[float, float] | None:
        return None if self.model is None else self.model.fitted()

    def mark(self, path: str, changed: bool) -> None:
        if path in self.name_rows:
            # One leaf holds the whole table: a row is changed while the table renames its field.
            changed = self.name_rows[path] in self.names_table()
        # A table's row holds several values: its mark shows while any of them is changed.
        self.flags[path] = changed
        group = self.groups.get(path, (path,))
        super().mark(path, any(self.flags.get(other, False) for other in group))

    def write(self, path: str, value: Any) -> None:  # noqa: ANN401 - a field's value
        if self.model is None or not self.writing:
            return
        if path == MODEL and value is not None:
            self.choose(str(value))
            return
        super().write(path, value)
        # The two orders are equal or the study refuses them: the other follows, once written.
        if path in ORDERS and value is not None and self.model.shown(path) == value:
            other = ORDERS[1 - ORDERS.index(path)]
            if self.model.shown(other) != value:
                super().write(other, value)
                control = self.controls[other]
                self.writing = False
                try:
                    if isinstance(control, ui.select):
                        control.value = value
                finally:
                    self.writing = True

    def reset(self, path: str) -> None:
        if self.model is None:
            return
        own = self.body()
        for each in ORDERS if path in ORDERS else (path,):
            if _value_of(own, each) is not None:
                super().reset(each)

    def after_write(self, path: str) -> None:
        super().after_write(path)
        if path.startswith("electrolyte.corrections.") and path.endswith(".model"):
            self.correction_parts(path)
        if self.tool.view in ("plane", "chart"):
            self.soon(self.show)

    def correction_parts(self, path: str) -> None:
        """Enable a correction's bulk and wall parts while its model is not none, and name it."""
        if self.model is None:
            return
        chosen = self.model.shown(path)
        select = self.controls.get(path)
        if isinstance(select, ui.select):
            select.props(f'title="{chosen}"')
        idle = self.idle() or path in self.declared_unread()
        base = path.removesuffix(".model")
        for part in ("concentration", "wall"):
            box = self.controls.get(f"{base}.{part}")
            if isinstance(box, ui.checkbox):
                box.set_enabled(not idle and chosen != "none")

    def choose(self, chosen: str) -> None:
        model = self.model
        if model is None:
            return
        try:
            model.choose(chosen)
        except (NanopnpError, ValueError, KeyError) as error:
            ui.notify(str(error).replace(f"{model.project.root}/", ""), type="negative")
            return
        self.built.changes_moved()
        self.soon(self.built.reopen)

    def chosen_note(self) -> None:
        held = None if self.model is None else self.model.chosen()
        if held is None:
            return
        with (
            ui.element("div")
            .classes("note-card note-info")
            .props("role=status data-control=physics-chosen")
        ):
            with ui.row().classes("items-center no-wrap note-head"):
                ui.label("●").props("aria-hidden=true")
                ui.label(held.title).classes("note-title")
            if held.lines:
                ui.label("These values changed:").classes("note-short")
                with ui.element("ul").classes("note-list"):
                    for line in held.lines:
                        TextElement(tag="li", text=line)
            else:
                ui.label("No other value changed.").classes("note-short")
            with ui.row().classes("items-center"):
                ui.button("Undo", on_click=self.undo).props(
                    "outline dense no-caps data-control=physics-undo"
                )
                ui.button("Dismiss", on_click=self.forget).props("flat dense no-caps")

    def undo(self) -> None:
        if self.model is None:
            return
        for said in self.model.undo():
            ui.notify(said, type="negative")
        self.built.changes_moved()
        self.soon(self.built.reopen)

    def forget(self) -> None:
        if self.model is not None:
            self.model.forget()
        self.soon(self.built.reopen)

    # -- each tool's own section -------------------------------------------------------------

    def equations_section(self) -> None:
        ui.label(COMPOSER).classes("later later-banner").props("data-control=composer-later")

    def electrolyte_section(self) -> None:
        body, changed = self.body(), self.changed()
        heading("Corrections", 2)
        with (
            ui.element("div")
            .classes("corrections")
            .props('data-control=tool-parts role=table aria-label="Corrections"')
        ):
            with ui.element("div").classes("corrections-row corrections-head").props("role=row"):
                for text in ("", "Property", "Model", "Bulk", "Wall", ""):
                    ui.label(text).props("role=columnheader")
            for name in CORRECTED:
                self.correction_row(name, changed)
        for path in STERIC:
            self.field(path, body, path in changed, path in self.exposed())
        heading("Distance to the wall", 2)
        for path in WALL_DISTANCE:
            self.field(path, body, path in changed, path in self.exposed())

    def correction_row(self, name: str, changed: set[str]) -> None:
        paths = tuple(
            f"electrolyte.corrections.{name}.{part}" for part in ("model", "concentration", "wall")
        )
        unread = self.declared_unread()
        model = self.model
        chosen = model.shown(paths[0]) if model else "none"
        idle = self.idle() or paths[0] in unread
        with (
            ui.element("div")
            .classes("corrections-row")
            .props(f'role=row data-field="{paths[0]}"') as row
        ):
            mark = ui.label("◆").classes("changed mark").props("aria-hidden=true")
            ui.label(name.capitalize()).props("role=rowheader")
            options = list(options_at(paths[0]) or ())
            select = ui.select(
                options,
                value=chosen if chosen in options else None,
                on_change=lambda e, p=paths[0]: self.write(p, e.value),
            ).props(
                # The small face, so most of the model's name shows beside its arrow.
                f"dense outlined options-dense "
                f"data-control={field_control(paths[0])} "
                f'aria-label="{FIELDS[paths[0]].label} correction"'
            )
            select.set_enabled(not idle)
            # The column cuts a long name: its whole is the select's tooltip.
            select.props(f'title="{chosen}"')
            self.controls[paths[0]] = select
            for path, part in zip(paths[1:], ("bulk", "wall"), strict=True):
                box = ui.checkbox(
                    value=bool(model.shown(path)) if model else True,
                    on_change=lambda e, p=path: self.write(p, bool(e.value)),
                ).props(
                    f"dense data-control={field_control(path)} "
                    f'aria-label="{name.capitalize()}, {part} part"'
                )
                box.set_enabled(not idle and chosen != "none")
                self.controls[path] = box
            reset = ui.button(
                icon="sym_o_undo", on_click=lambda _, ps=paths: self.reset_row(ps)
            ).props(
                f'flat dense aria-label="Reset {name}" data-control=reset-{field_control(paths[0])}'
            )
        if paths[0] in unread:
            row.props(
                f'title="{model.shown(MODEL) if model else ""} does not read this correction"'
            )
        for path in paths:
            self.rows[path] = row
            self.marks[path] = (mark, reset)
            self.groups[path] = paths
        for path in paths:
            self.mark(path, path in changed)

    def reset_row(self, paths: tuple[str, ...]) -> None:
        held = self.changed()
        for path in paths:
            if path in held:
                self.reset(path)

    def conditions_section(self) -> None:
        model = self.model
        resolved = None if model is None else model.resolved()
        geometry = None if resolved is None else resolved.document.geometry
        if geometry is not None and geometry.pore is not None:
            # A wall charge is read beside an idealised pore alone.
            self.field(
                WALL_CHARGE,
                self.body(),
                WALL_CHARGE in self.changed(),
                WALL_CHARGE in self.exposed(),
            )
        heading("Boundaries", 2)
        stored = model is not None and mesh_stored(resolved, model.stored())
        ui.checkbox(
            "Show mesh",
            value=stored and self.look["mesh"] == "1",
            on_change=lambda e: self.restyle("mesh", "1" if e.value else ""),
        ).props("dense data-control=physics-show-mesh").set_enabled(stored)
        if model is not None and not stored:
            ui.label(
                "The shown study cannot run, so no mesh is shown."
                if resolved is None
                else "No mesh is stored for the shown study. Build it in Continuum \u203a Mesh."
            ).classes("field-hint")
        self.roles_box = (
            ui.column()
            .classes("parts w-full gap-0")
            .props('data-control=physics-roles role=group aria-label="Boundary roles"')
        )
        self.show_roles()

    # -- the model's names of its fields ------------------------------------------------------

    def names_table(self) -> dict[str, str]:
        """Return the model's own ``physics.names``: each field's library name to the model's."""
        held = _value_of(self.body(), NAMES)
        if not isinstance(held, dict):
            return {}
        return {str(key): str(value) for key, value in held.items()}

    def named_fields(self) -> tuple[ResolvedCase | None, dict[str, int], dict[str, str]]:
        """Return the shown case resolved, each field it stores and its words."""
        return (None, {}, {}) if self.model is None else self.model.named_fields()

    def names_section(self) -> None:
        self.name_rows = {}
        # With no model open the table is drawn empty, as every tool that sets parts has its list.
        _, keys, words = self.named_fields()
        aside = self.aside(NAMES)
        if aside is not None:
            ui.label(aside).classes("field-hint")
        table = self.names_table()
        try:
            library = field_names(keys, {})
        except DefinitionError:
            library = {}
        # Unlisted fields leave each name of the table a field of unknown kind, not a stray one.
        stray = None if library else UNLISTED
        with (
            ui.element("div").props(f"data-control={field_control(NAMES)}"),
            ui.element("div")
            .classes("names")
            .props('data-control=tool-parts role=table aria-label="Variable names"'),
        ):
            with ui.element("div").classes("names-row names-head").props("role=row"):
                for text in ("", "Field", "Library", "Name", ""):
                    ui.label(text).props("role=columnheader")
            for key, name in library.items():
                unit = unit_of(key)
                said = words.get(key, key)
                self.name_row(name, f"{said}, {unit.symbol}" if unit else said, table)
            for name in table:
                if name not in library.values():
                    self.name_row(name, stray, table)
        if self.model is None:
            ui.label("No physics model is open, so no fields are listed.").classes("later")
        elif not library:
            ui.label(
                "The shown study cannot run with the model, so its fields are not listed."
            ).classes("later")

    def name_row(self, library: str, what: str | None, table: dict[str, str]) -> None:
        """Draw one field's row: what it is, its library name and the model's name of it.

        ``what`` is None for a name of the table that no field of the model has.
        """
        path = f"{NAMES}.{library}"
        with ui.element("div").classes("names-row").props(f'role=row data-field="{path}"') as row:
            mark = ui.label("◆").classes("changed mark").props("aria-hidden=true")
            ui.label(what or "Not a field of this model").props("role=rowheader").classes(
                "names-what" if what else "names-what later"
            )
            ui.label(library).classes("names-library").props("role=cell")
            box = ui.input(value=table.get(library, ""), placeholder=library).props(
                f"dense outlined debounce=800 no-error-icon data-control={field_control(path)} "
                f'aria-label="Name of {library}"'
            )
            box.on_value_change(lambda e, n=library, b=box: self.rename(n, str(e.value or ""), b))
            box.set_enabled(not self.idle() and what is not None)
            icon, said = ("sym_o_undo", "Reset") if what else ("sym_o_close", "Remove")
            reset = ui.button(
                icon=icon, on_click=lambda _, n=library, b=box: self.rename(n, "", b)
            ).props(f'flat dense aria-label="{said} the name of {library}"')
        self.rows[path] = row
        self.marks[path] = (mark, reset)
        self.controls[path] = box
        self.name_rows[path] = library
        self.mark(path, False)

    def rename(self, library: str, name: str, box: ui.input) -> None:
        """Write the model's table with ``library`` named ``name``; a blank name removes it."""
        model = self.model
        if model is None or not self.writing:
            return
        table = self.names_table()
        table[library] = name.strip()
        kept = {key: value for key, value in table.items() if value and value != key}
        written = kept or None
        if written is not None or _value_of(self.body(), NAMES) is not None:
            try:
                self.put(NAMES, written)
            except (NanopnpError, ValueError) as error:
                # Refused at the row that typed it; the file keeps its table.
                box.error = str(error).replace(f"{model.project.root}/", "")
                return
        self.writing = False
        try:
            # Every other row shows the file's table again, a refused name typed there with it.
            held = self.names_table()
            for path, each in self.name_rows.items():
                control = self.controls[path]
                if isinstance(control, ui.input):
                    control.error = None
                    if control is not box or name == "":
                        control.value = held.get(each, "")
        finally:
            self.writing = True
        for path in self.name_rows:
            self.mark(path, False)
        self.after_write(NAMES)

    def names_page(self) -> None:
        """Draw the Variable names tool's view: the name a formula reads each field by."""
        resolved, keys, words = self.named_fields()
        heading("Read in a formula", 2)
        if resolved is None:
            ui.label(
                "The shown study cannot run with the model. Its problem is shown in the pane."
            ).classes("later")
            return
        try:
            read = field_names(keys, resolved.document.physics.names)
            library = field_names(keys, {})
        except DefinitionError as error:
            ui.label(str(error)).classes("later")
            return
        _view_table(
            ("Name", "Library name", "Field"),
            [(read[key], library[key], words.get(key, key)) for key in keys],
            control="names-read",
        )

    def shown_case(self) -> Case | None:
        """Return the shown case as the view draws it: formed, though the study may refuse it."""
        return None if self.model is None else self.model.shown_case()

    def show_roles(self) -> None:
        self.roles_box.clear()
        model = self.model
        resolved = None if model is None else model.resolved()
        with self.roles_box:
            if model is None:
                ui.label("No model is open, so no role is shown.").classes("later")
                return
            if resolved is None:
                ui.label("The study cannot run with the model, so no role is shown.").classes(
                    "later"
                )
                return
            try:
                roles = role_conditions(case_model(resolved), resolved.ground)
            except (NanopnpError, KeyError, ValueError) as error:
                ui.label(f"The roles cannot be read: {error}").classes("later")
                return
            for name, texts in roles.items():
                picked = self.look["pick"] == name
                title = ROLE_TITLES.get(name, name.capitalize())
                if name == resolved.ground:
                    title = f"{title}, grounded"
                with (
                    ui.button(on_click=lambda _, n=name: self.pick(n))
                    .classes("parts-row")
                    .props(
                        f"flat dense no-caps align=left data-control=role-{name} "
                        f"aria-pressed={'true' if picked else 'false'}"
                    )
                ):
                    with ui.column().classes("gap-0 w-full"):
                        ui.label(title).classes("parts-name")
                        # A condition names its field; one written alike for each ion shows once.
                        written_out: set[tuple[str, str]] = set()
                        for field_name, text in texts.items():
                            latex, words = CONDITIONS.get(text, ("", text))
                            shown_as = (latex or _field_tex(field_name), words)
                            if shown_as in written_out:
                                continue
                            written_out.add(shown_as)
                            with ui.row().classes("role-text items-baseline no-wrap gap-2"):
                                _tex(shown_as[0])
                                _mtext(words, "role-words")
            used = [_field_tex(name) for texts in roles.values() for name in texts]
            used += [
                CONDITIONS.get(text, ("", text))[0]
                for texts in roles.values()
                for text in texts.values()
            ]
            heading("Symbols", 3)
            _symbols(symbols_in(used))

    async def pick(self, name: str) -> None:
        self.look["pick"] = "" if self.look["pick"] == name else name
        await self.show()
        self.show_roles()

    def fitted_for(self, path: str) -> tuple[float, float] | None:
        """Return the range the corrections are fitted over, beside the concentration."""
        return self.fitted() if path == CONCENTRATION else None

    # -- the view -----------------------------------------------------------------------------

    def after_refresh(self) -> None:
        if self.tool.view != "page":
            return
        self.view_box.clear()
        with self.view_box:
            if self.model is None:
                ui.label(self.subject()).classes("later")
            elif self.tool.id == "equations":
                self.draw_equations()
            elif self.tool.id == "names":
                self.names_page()

    def term_state(self, term: Term) -> str | None:
        """Return why a term is not in force, or None where it is."""
        return None if self.model is None else self.model.term_state(term)

    def constant(self) -> frozenset[str]:
        """Return the corrected properties the shown model holds at their reference values."""
        return frozenset() if self.model is None else self.model.constant()

    def draw_equations(self) -> None:
        model = self.model
        if model is None:
            return
        name = str(model.shown(MODEL))
        try:
            declared = declaration(name)
        except UnknownNameError:
            ui.label(f"No model has the name {name}.").classes("later")
            return
        driver = "average" if DRIVER in declared.unread else model.shown(DRIVER)
        shown = written(
            declared.terms,
            lambda term: self.term_state(term) is None,
            constant=self.constant(),
            driver="ionic_strength" if driver == "ionic_strength" else "average",
        )
        # By the display's name, which ``written`` hands back; a kernel term may name itself apart.
        cases = {
            term.display.name: term.verified_by
            for term in declared.kernel_terms
            if term.display is not None
        }
        heading("Equations", 2)
        # The symbols' table stands below the equations: one link reaches it.
        ui.link("What each symbol means", "#equations-symbols").classes("field-hint").props(
            "data-control=equations-symbols-link"
        )
        with ui.element("div").classes("terms").props("data-control=equations-terms"):
            for item in shown:
                with ui.element("section").classes("term"):
                    with ui.row().classes("term-head items-baseline no-wrap"):
                        ui.label(item.term.name).classes("term-name")
                        parts = (item.term, *item.joined)
                        clauses = dict.fromkeys(term.clause for term in parts)
                        ui.label(", ".join(clauses)).classes("term-clause")
                        # The case is the model's own term's, where a record stands in for it.
                        names = (item.declared.name, *(term.name for term in item.joined))
                        verified = dict.fromkeys(cases[name] for name in names)
                        verified.pop("", None)
                        if verified:
                            ui.label(f"verified by {', '.join(verified)}").classes("term-case")
                        blank = [name for name in names if not cases[name]]
                        if blank:
                            alone = blank == [item.declared.name]
                            ui.label(
                                "unverified" if alone else f"unverified: {', '.join(blank)}"
                            ).classes("term-unverified")
                    _tex(item.equation, display=True, classes="term-equation")
                    for each in item.defines:
                        _tex(each, display=True, classes="term-define")
                    for note in item.notes:
                        _mtext(note, "term-note")
        off = [(term, self.term_state(term)) for term in declared.terms]
        if any(why for _, why in off):
            heading("Not in force", 3)
            with ui.element("ul").classes("terms-off").props("data-control=equations-off"):
                for term, why in off:
                    if why:
                        TextElement(tag="li", text=f"{term.name} ({term.clause}). {why}")
        heading("Symbols", 3).props("id=equations-symbols")
        texts = [item.equation for item in shown]
        texts += [each for item in shown for each in (*item.defines, *item.notes)]
        _symbols(symbols_in(texts))
        resolved = model.resolved()
        if resolved is None:
            ui.label(
                "The shown study cannot run with the model, so the fields are not shown. The "
                "equations follow the model's own switches."
            ).classes("later")
            return
        try:
            built = case_model(resolved)
        except (NanopnpError, KeyError, ValueError) as error:
            ui.label(f"The model does not build: {error}").classes("later")
            return
        heading("Fields", 3)
        _table(
            ("Field", "Element", "Order", "Domain"),
            [
                (
                    _field_tex(field.name),
                    ELEMENTS.get(field.element, field.element),
                    f"P{field.order}",
                    "every domain" if field.domain is None else field.domain.replace("|", ", "),
                )
                for field in built.fields
            ],
            tex=(0,),
        )
        heading("Corrections in force", 3)
        _corrections_in_force(resolved)
        heading("Stabilisation", 3)
        ui.label(resolved.stabilisation)

    def plane_url(self) -> str | None:
        if self.model is None:
            return None
        query = {"tool": self.tool.id, "within": self.model.within() or "", **self.look}
        asked = urlencode({key: value for key, value in query.items() if value})
        return f"/api/physics/{self.model.name}/plane?{asked}"

    async def show(self) -> None:
        if self.tool.view == "page":
            # Ready once the equations are drawn in their own faces.
            await ui.run_javascript(
                "document.fonts.ready.then(() => { window.frameMath?.draw(document); "
                "document.body.dataset.screenReady = '1'; })",
                timeout=10,
            )
            return
        if self.tool.view == "chart":
            # None only while the server stops.
            chart = await run.io_bound(self.chart)
            if chart is not None:
                await self.built.show_chart(chart)
            return
        await self.built.show_plane(self.plane_url(), "" if self.model else self.subject())

    def chart(self) -> Chart:
        """Return Electrolyte's graphs of the model inside the study shown.

        A model that forms no case, as one with no salt, still draws its own block's curves
        against the driver, which read no salt.
        """
        if self.model is None or self.project is None:
            return physics_chart(None, note=self.subject())
        with self.model.keyed_once():
            return self.model.chart()

    async def restyle(self, what: str, value: str) -> None:
        self.look[what] = value
        await self.show()


ELEMENTS = {"h1": "Lagrange, scalar", "vector_h1": "Lagrange, vector"}
"""The words for each finite-element family a field takes."""


def _corrections_in_force(resolved: ResolvedCase) -> None:
    corrections = resolved.document.electrolyte.corrections
    held = []
    for prop in CORRECTED:
        choice = getattr(corrections, prop)
        if choice.model != "none":
            parts = [
                part for part, on in (("bulk", choice.concentration), ("wall", choice.wall)) if on
            ]
            held.append(f"{prop.capitalize()}: {choice.model}, {' and '.join(parts) or 'no part'}")
    if corrections.steric.model != "none":
        held.append(f"Steric flux: {corrections.steric.model}")
    if held:
        with ui.element("ul").classes("terms-off"):
            for line in held:
                TextElement(tag="li", text=line)
    else:
        ui.label("None. Each correction is the none model.")


def _tex(latex: str, *, display: bool = False, classes: str = "") -> ui.element:
    element = ui.element("div" if display else "span").classes(f"tex {classes}".strip())
    element.props["data-tex"] = latex
    if display:
        element.props["data-display"] = "1"
    return element


def _mtext(text: str, classes: str = "") -> ui.element:
    # The sentence's mathematics stands between `$` signs.
    element = ui.element("div").classes(f"mtext {classes}".strip())
    element.props["data-mtext"] = text
    return element


def _symbols(symbols: tuple[Symbol, ...]) -> None:
    with ui.element("table").classes("view-table").props("data-control=equations-symbols"):
        with ui.element("thead"), ui.element("tr"):
            for text in ("Symbol", "Meaning", "Unit"):
                TextElement(tag="th", text=text).props("scope=col")
        with ui.element("tbody"):
            for symbol in symbols:
                with ui.element("tr"):
                    with ui.element("td"):
                        _tex(symbol.tex)
                    with ui.element("td"):
                        _mtext(symbol.meaning)
                    TextElement(tag="td", text=symbol.unit)


def _table(
    head: tuple[str, ...], rows: list[tuple[str, ...]], *, tex: tuple[int, ...] = ()
) -> None:
    with ui.element("table").classes("view-table"):
        with ui.element("thead"), ui.element("tr"):
            for text in head:
                TextElement(tag="th", text=text).props("scope=col")
        with ui.element("tbody"):
            for row in rows:
                with ui.element("tr"):
                    for k, text in enumerate(row):
                        if k in tex:
                            with ui.element("td"):
                                _tex(str(text))
                        else:
                            TextElement(tag="td", text=str(text))


def physics_page(shell: Shell, tool: Tool) -> Callable[..., None]:
    """Return the page of one Physics tool, which the frame's sub-pages build."""

    def page(built: Views, field: str = "") -> None:
        shell.last_tool["physics"] = tool.id
        _PhysicsPane(shell, tool, built, field).build()

    return page
