"""What Physics' forms and views say, and the values typed into them, as words, terms and sets."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import replace
from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING, Any

from pydantic import ValidationError

from nanopnp.core.errors import InvalidValueError, NanopnpError, UnknownNameError, listed
from nanopnp.core.quantities import unit_of
from nanopnp.gui.web.blocked import blocked_by
from nanopnp.gui.web.fields import FIELDS, label_of, plain
from nanopnp.gui.web.physics import (
    CORRECTIONS,
    ELEMENTS,
    MODEL,
    NAMES,
    PERMITTIVITIES,
    SPECIES,
    STERIC,
    PhysicsModel,
    corrections_in_force,
    field_tex,
)
from nanopnp.gui.web.plane import SOLID_PICK, ion_text, unit_text
from nanopnp.gui.web.screens import CORRECTED, SUITES
from nanopnp.gui.web.study import StudyModel, text_of
from nanopnp.gui.web.tree import named_models
from nanopnp.gui.workbench import scenes
from nanopnp.gui.workbench.forms import Action, FormTable, TableRow
from nanopnp.gui.workbench.interface import Look
from nanopnp.gui.workbench.suites.served import (
    ITEM_TOPICS,
    to_blocked,
    to_cause,
    to_study,
    to_tool,
    unloaded,
)
from nanopnp.io.case import said
from nanopnp.io.switches import SWITCHES
from nanopnp.materials.corrections import CorrectionDocument, parse_corrections
from nanopnp.physics.coupled import MOMENTUM, applies_force, equations_of, switch_equation
from nanopnp.physics.registry import TERMS_PATH, case_model, declaration, terms_in_force
from nanopnp.physics.terms import alone, symbols_in, written

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.gui.web.physics import Chip
    from nanopnp.gui.web.screens import Tool
    from nanopnp.gui.workbench.suites.physics.form import _Form
    from nanopnp.physics.kernel import KernelTerm
    from nanopnp.physics.terms import Written


NAME = "physics"
"""The plugin Physics' front end reads and writes through."""

SCENE_TOPICS = (*ITEM_TOPICS.values(), "frame:queue", "frame:store")
"""The topics on which Physics' forms and views read again: the shown study's case holds the values
of its other models."""

GROUND = "boundary_conditions.ground"
BIAS = "boundary_conditions.bias_V"
ION_FLUX = "boundary_conditions.walls.ion_flux"
SLIP = "boundary_conditions.walls.slip"
WALL_CHARGE = "boundary_conditions.wall_charge_C_m2"
CANNOT_RUN = "The shown study is blocked with this model"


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
            f"{CANNOT_RUN}, so the fields are not shown. The equations use the switches of the "
            "model."
        )
        return [("Fields", [said])]
    try:
        built = case_model(resolved)
    except (NanopnpError, KeyError, ValueError) as error:
        return [("Fields", [f"The model cannot be built: {plain(str(error), look)}"])]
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
        goes = "" if term.slots else "Sets a property that the equations use."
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
    return f"{model.shown(MODEL)} uses no correction. Choose another model in Equations."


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


# Each row of a set's summary, its numbers in the user's figures and as exact as the set gives them.
def _summary_rows(document: CorrectionDocument, look: Look) -> list[TableRow]:
    text = partial(look.text, exact=True)
    rows = [
        TableRow(
            id=f"species-{name}",
            label=ion_text(name),
            lines=[
                f"z = {species.z:+d}".replace("-", "\N{MINUS SIGN}"),
                f"D\u2070 = {text(species.diffusivity.D0, 'm\u00b2/s')}",
                f"\u03bc\u2070 = {text(species.mobility.mu0, 'm\u00b2/(V s)')}",
                f"Steric diameter = {text(species.steric_diameter_nm, 'nm')}",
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
                f"\u03b7\u2070 = {text(solvent.viscosity.eta0, 'Pa s')}",
                f"\u03c1\u2070 = {text(solvent.density.rho0, 'kg/m\u00b3')}",
                f"\u03b5\u1d63\u2070 = {text(solvent.permittivity.eps_r0, '')}",
                f"Steric diameter = {text(solvent.water_steric_diameter_nm, 'nm')}",
            ],
        )
    )
    low, high = document.concentration_validity_M
    rows += [
        TableRow(id="temperature", label="Temperature", lines=[text(document.temperature_K, "K")]),
        TableRow(
            id="range",
            label="Fitted range",
            lines=[f"{text(low, 'M')} to {text(high, 'M')}"],
        ),
        TableRow(
            id="solids",
            label="Solid permittivities",
            lines=[
                f"{solid} {text(value, '')}"
                for solid, value in document.dielectrics.model_dump().items()
            ],
        ),
    ]
    return rows
