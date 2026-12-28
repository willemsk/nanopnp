"""A physics model in the workbench: the study it is shown in, its case there, and its words.

What the workbench decides of a physics model without drawing it stands here, apart from the
Physics suite's side that serves it: the values it shows, why a field is held or hinted, a
refusal's lead, the status, a change of model and its *Undo*, and the drawings of its views.
"""

from __future__ import annotations

import copy
from collections.abc import Collection, Iterable, Mapping
from dataclasses import dataclass, replace
from pathlib import Path
from typing import TYPE_CHECKING, Any, ClassVar, Literal, cast

import yaml
from pydantic import ValidationError

from nanopnp.core.documents import load_yaml
from nanopnp.core.errors import (
    InvalidValueError,
    NanopnpError,
    Refusal,
    UnknownNameError,
    refusal_of,
)
from nanopnp.core.paths import correction_source, names_a_path, without_root
from nanopnp.gui.web.builds import REFUSED, BuiltModel, StageState, relative
from nanopnp.gui.web.fields import FIELDS, label_of
from nanopnp.gui.web.plane import (
    STAND_IN_M,
    Plane,
    Stored,
    electrolyte_chart,
    ion_text,
    physics_chart,
    physics_plane,
    shown_solids,
    stored_stages,
)
from nanopnp.gui.web.screens import CORRECTED
from nanopnp.io import case as schema
from nanopnp.io.case_paths import UnknownCasePathError, schema_default
from nanopnp.io.models import ModelKind, leaves, owner_of
from nanopnp.io.project import INPUTS_FOLDER
from nanopnp.io.switches import SWITCHES, Conflict, Switch, conflicts, governing, switch, switch_at
from nanopnp.materials.corrections import load_corrections, own_sets
from nanopnp.mesh.ingest import SOLID_MATERIALS
from nanopnp.mesh.primitives import PERMITTIVITY_EXEMPT
from nanopnp.physics.coupled import equations_of, switch_equation
from nanopnp.physics.kernel import KernelTerm
from nanopnp.physics.registry import (
    MODELS,
    TERMS,
    TERMS_PATH,
    Control,
    build_case_model,
    case_model,
    composes,
    controls,
    declaration,
    with_term,
)
from nanopnp.physics.terms import Term, held_by
from nanopnp.pipeline.case import block_electrolyte, resolve
from nanopnp.pipeline.run import keyed_walk
from nanopnp.post.export import attribute_name, current_density_name, field_keys

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.case import Case
    from nanopnp.gui.web.chart import Chart
    from nanopnp.gui.workbench.interface import Look
    from nanopnp.io.artefact import Artefact
    from nanopnp.io.resolved import ResolvedCase
    from nanopnp.materials.electrolyte import Electrolyte
    from nanopnp.physics.interface import PhysicsModel as CaseModel

__all__ = [
    "CONCENTRATION",
    "CORRECTIONS",
    "ELEMENTS",
    "MODEL",
    "NAMES",
    "ORDERS",
    "PARAMETERS",
    "PERMITTIVITIES",
    "Card",
    "Chip",
    "Chosen",
    "PhysicsModel",
    "corrections_in_force",
    "corrections_listed",
    "field_tex",
    "held_chosen",
    "hold_chosen",
    "move_chosen",
]

MODEL = "physics.model"
ORDERS = ("numerics.elements.phi", "numerics.elements.c")
"""The two element orders that must be equal: setting one sets the other."""
CONCENTRATION = "electrolyte.concentration_M"
SPECIES = "electrolyte.species"
PARAMETERS = "electrolyte.parameters"
PERMITTIVITIES = "physics.solid_permittivities"
VARIABLE_DENSITY = "physics.variable_density"
DENSITY_CORRECTION = "electrolyte.corrections.density.model"
NAMES = "physics.names"
CORRECTIONS = "electrolyte.corrections"
STERIC = (
    "electrolyte.corrections.steric.model",
    "electrolyte.corrections.steric.a_ion_nm",
    "electrolyte.corrections.steric.a_water_nm",
)
UNSET_CONCENTRATION = "Type the concentration. It has no default. "
FIELD_WORDS = {
    "potential": "Electric potential",
    "velocity": "Flow velocity",
    "pressure": "Pressure",
}
"""What each field a model solves is, in words; an ion's concentration and current say their ion."""

FIXED_MODEL = "The terms of this model cannot be switched one by one."
"""Why no chip of a model of one field switches its term."""

# The change of model last made and the values it changed, by project and model, which Undo
# writes back; kept across the pages that show the change.
_CHOSEN: dict[tuple[Path, str], tuple[str, dict[str, Any]]] = {}


def held_chosen(root: Path) -> dict[str, object]:
    """Return a copy of each physics model's last change of model, which Undo writes back."""
    return {
        name: copy.deepcopy(held) for (where, name), held in list(_CHOSEN.items()) if where == root
    }


def hold_chosen(root: Path, states: Mapping[str, object | None]) -> None:
    """Set each named model's last change of model to a copy of one given; None forgets it."""
    for name, state in states.items():
        if state is None:
            _CHOSEN.pop((root, name), None)
        else:
            _CHOSEN[(root, name)] = copy.deepcopy(cast("tuple[str, dict[str, Any]]", state))


def move_chosen(root: Path, name: str, new: str | None) -> None:
    """Hold a physics model's last change of model under its new name, or with None forget it."""
    found = _CHOSEN.pop((root, name), None)
    if found is not None and new is not None:
        _CHOSEN[(root, new)] = found


def forget_chosen(root: Path) -> None:
    """Forget every last change of model held for a project."""
    # A copy: a read in another thread may hold a new model's change meanwhile.
    for key in [key for key in list(_CHOSEN) if key[0] == root]:
        _CHOSEN.pop(key, None)


@dataclass(frozen=True)
class Card:
    """What a refusal of the shown case says: its tone, its title and the field it names."""

    tone: Literal["error", "warning"]
    title: str
    path: str | None


@dataclass(frozen=True)
class Chosen:
    """A change of model just made: its title, and each value it changed, in words."""

    title: str
    lines: tuple[str, ...]


@dataclass(frozen=True)
class Chip:
    """What *Equations* shows of one term, and what pressing it does.

    Parameters
    ----------
    state
        ``"on"`` and ``"off"`` for a term that a press switches or leads from; ``"fixed"`` for
        one that nothing switches in this model.
    why
        Why the term is not in force, or why it cannot be switched; None while it is on.
    write
        The case path a press sets and the value it takes, or None.
    leads
        The case path of the field that a press leads to, or None.
    sets
        The case path of the switch that the chip is, whose reset and marks it draws; or None.
    drops
        Whether the write takes the term off a list that names it though the model cannot solve it.
    """

    name: str
    state: Literal["on", "off", "fixed"]
    why: str | None
    verified: bool
    write: tuple[str, bool | list[str] | None] | None = None
    leads: str | None = None
    sets: str | None = None
    drops: bool = False


@dataclass
class PhysicsModel(BuiltModel):
    """One physics model of a project, shown inside a study: it builds nothing alone.

    Parameters
    ----------
    shown_in
        The study the window shows the model in, or None for the one ``within`` picks.
    """

    shown_in: str | None = None

    kind: ClassVar[ModelKind] = "physics"
    stages: ClassVar[tuple[str, ...]] = ()

    # -- the study it is shown in, and the case ---------------------------------------------

    def within(self) -> str | None:
        """Return the study the model is shown in, or None where the project holds no study.

        It is ``shown_in`` while that names a study; else the first study that names this
        model; else the project's first study.
        """
        return self._once("within", self._within)

    def _within(self) -> str | None:
        studies = self.project.items("study")
        if self.shown_in in studies:
            return self.shown_in
        own = next((study for study in studies if self.names_this(study)), None)
        return own if own is not None else (studies[0] if studies else None)

    def names_this(self, study: str) -> bool:
        """Return whether a study's own physics model is this one, so it runs with it."""
        return self._named(study, "physics") == self.project.path(self.kind, self.name).resolve()

    def _named(self, study: str, kind: ModelKind) -> Path | None:
        location = self.project.path("study", study)
        named = _read(location).get("models")
        found = named.get(kind) if isinstance(named, dict) else None
        return (location.parent / found).resolve() if isinstance(found, str) else None

    def _placed(self, error: Exception) -> Refusal:
        # The case's own label, such as "<study S with physics model P>", names what the
        # study's place says.
        study = self.within()
        said = relative(refusal_of(error), self.project.root)
        file = None if said.file is not None and said.file.startswith("<") else said.file
        place = None if study is None else f"In study {study}"
        return replace(said, file=": ".join(part for part in (place, file) if part) or None)

    def _shown(self) -> Case | Refusal:
        try:
            return self.project.models.physics_case(self.name, self.within())
        except REFUSED as error:
            return self._placed(error)

    def _resolving(self) -> ResolvedCase | Refusal:
        case = self._once("shown", self._shown)
        if isinstance(case, Refusal):
            return case
        try:
            return resolve(case, base=case.source.base)
        except REFUSED as error:
            return self._placed(error)

    def _built_case(self) -> Case | Refusal:
        # A study refuses a model its own values cannot run with once it resolves, and its
        # stages' checks, such as a mesh's solids against the permittivities, once it keys.
        found = self._once("resolving", self._resolving)
        if isinstance(found, Refusal):
            return found
        try:
            keyed_walk(found, store=self.project.session().store, planned=set())
        except REFUSED as error:
            return self._placed(error)
        case = self.shown_case()
        assert case is not None  # it resolved
        return case

    def shown_case(self) -> Case | None:
        """Return the shown case as the views draw it: formed, though the study may refuse it."""
        found = self._once("shown", self._shown)
        return None if isinstance(found, Refusal) else found

    def resolved(self) -> ResolvedCase | None:
        """Return the shown case resolved, or None where it does not resolve.

        The case as it resolves, though a later stage's check, such as the mesh's solids,
        refuses it: what it holds is shown beside the refusal.
        """
        found = self._once("resolving", self._resolving)
        return None if isinstance(found, Refusal) else found

    def stored(self) -> Stored | None:
        """Return the region and the mesh the store holds for the shown case, or None."""
        return self._once("stored", self._stored)

    def _stored(self) -> Stored | None:
        resolved = self.resolved()
        if resolved is None:
            return None
        return stored_stages(resolved, self.project.session().store)

    def region_case(self) -> ResolvedCase | None:
        """Return the shown study's continuum model built alone, resolved, or None.

        It is the study's own continuum model, else the project's first: the region a study
        that refuses the model is drawn over.
        """
        return self._once("region", self._region)

    def _region(self) -> ResolvedCase | None:
        study = self.within()
        continua = self.project.items("continuum")
        target = None if study is None else self._named(study, "continuum")
        name = next(
            (each for each in continua if self.project.path("continuum", each).resolve() == target),
            continua[0] if continua else None,
        )
        if name is None:
            return None
        try:
            case = self.project.models.build_case("continuum", name)
            return resolve(case, base=case.source.base)
        except REFUSED:
            return None

    def plane(self, *, pick: str | None = None, mesh: bool = False) -> Plane:
        """Return the Conditions view's drawing of the shown case, else of its region alone."""
        resolved = self.resolved()
        region = None
        if resolved is None:
            found = self.region_case()
            if found is not None:
                region = (found, stored_stages(found, self.project.session().store))
        return physics_plane(resolved, self.stored(), pick=pick, mesh=mesh, region=region)

    def chart(self, look: Look) -> Chart:
        """Return Electrolyte's graphs of the model inside the study shown.

        A model that forms no case, as one with no salt, still draws its own block's curves
        against the driver, which read no salt.
        """
        if self.shown_case() is None:
            electrolyte = self.own_electrolyte()
            if electrolyte is not None:
                return electrolyte_chart(
                    electrolyte, None, look=look, unread=self.unread_properties()
                )
        # A case the study refuses still loads: the chart says it does not resolve.
        return physics_chart(self.resolved(), look=look, unread=self.unread_properties())

    def own_electrolyte(self) -> Electrolyte | None:
        """Return the electrolyte the model's own block gives, its salt aside, or None.

        A model that sets no salt forms no case, yet its corrections are its own: they are
        resolved at a stand-in salt, which only the curves against the wall's distance read.
        """
        block = self._once("body", self.body).get("electrolyte")
        if not isinstance(block, dict):
            return None
        try:
            given = schema.Electrolyte.model_validate({"concentration_M": 1.0, **block})
            base = self.project.path(self.kind, self.name).parent
            return block_electrolyte(given, base)
        except (*REFUSED, ValidationError):
            return None

    def refused_path(self, refusal: Refusal) -> str | None:
        """Return the case path a refusal is about: a value the model's choice refuses, else any."""
        own = [path for path in refusal.case_paths if self.owns(path)]
        # A refusal of the model's switch names the model and the switch: the switch is the
        # field to change, as Undo or another model is the other way out. A value of another
        # model is named where it is held.
        return next((path for path in own if path != MODEL), None) or next(
            iter((*own, *refusal.case_paths)), None
        )

    def problem_path(self, problem: Refusal) -> str | None:
        """Return the field a shown case's refusal is about, its solid's row or another suite's."""
        path = self.refused_path(problem)
        if path is not None and path.startswith(f"{PERMITTIVITIES}."):
            # A permittivity names its solid: its row takes the mark where the model shows one.
            solid = path.removeprefix(f"{PERMITTIVITIES}.")
            return path if solid in self.solids() else PERMITTIVITIES
        return path

    def study_values(self) -> dict[str, Any]:
        """Return the shown study's own values of the model's keys, which the shown case leaves out.

        Each is keyed by its dotted leaf path, as the study's file writes it.
        """
        return dict(self._once("study_values", self._study_values))

    def _study_values(self) -> dict[str, Any]:
        study = self.within()
        if study is None:
            return {}
        body = _read(self.project.path("study", study))
        return {path: value for path, value in leaves(body) if owner_of(path) == self.kind}

    def own(self, path: str) -> Any:  # noqa: ANN401 - whatever the file holds
        """Return the value the model's own file sets at a path, or None where it sets none."""
        cursor: Any = self._once("written", self.written)
        for part in path.split("."):
            if not isinstance(cursor, dict) or part not in cursor:
                return None
            cursor = cursor[part]
        return cursor

    def shown(self, path: str) -> Any:  # noqa: ANN401 - whatever the field holds
        """Return the value the model gives a path: its own, else the schema's default, or None."""
        found = self.own(path)
        if found is not None:
            return found
        return _default(path)

    # -- what a field says ------------------------------------------------------------------

    def declared_unread(self) -> frozenset[str]:
        """Return the leaves the model's registered declaration does not read."""
        try:
            return declaration(str(self.shown(MODEL))).unread
        except UnknownNameError:
            return frozenset()

    def aside(self, path: str, look: Look) -> str | None:
        """Return what the shown study sets in place of a field's value, or None."""
        held = {
            key: value
            for key, value in self.study_values().items()
            if key == path or key.startswith(f"{path}.")
        }
        if not held:
            return None
        unit = FIELDS[path].unit if path in FIELDS else ""
        # A value per material is one leaf: each material is said with its own number.
        flat = {
            f"{key}.{name}" if isinstance(value, dict) else key: number
            for key, value in held.items()
            for name, number in (value.items() if isinstance(value, dict) else [(None, value)])
        }

        def text(value: object) -> str:
            if isinstance(value, bool) or not isinstance(value, int | float):
                return str(value)
            return f"{look.converted(value, unit):.15g}"

        said = ", ".join(
            f"{text(value)} {look.unit(unit)[0]}".strip()
            if key == path
            else f"{key.removeprefix(path + '.')} {value}"
            for key, value in flat.items()
        )
        return (
            f"Study {self.within()} sets its own value, {said}. This field shows the model's value."
        )

    def held(self, path: str, *, where: str = "in Equations") -> str | None:
        """Return why a field cannot be changed now, or None where it can.

        A switch the model holds at the value shown cannot change; one the other switches refuse
        on is held off; a value the model does not read is held. ``where`` says where another
        model is chosen.
        """
        name = str(self.shown(MODEL))
        try:
            declared = declaration(name)
        except UnknownNameError:
            return None
        record = switch_at(path)
        if record is not None:
            honoured = declared.switches[record.name]
            # A switch held at a value the model runs with is held; one the model cannot run
            # with stays free, so the refusal's remedy can be made.
            state = "on" if honoured[0] else "off"
            if len(honoured) == 1 and bool(self.shown(path)) == honoured[0]:
                if path == VARIABLE_DENSITY and any(
                    DENSITY_CORRECTION.startswith(leaf) for leaf in declared.unread
                ):
                    # A density no correction moves is constant, whatever the switch says.
                    return f"{name} reads no density correction, so the density is constant."
                equation = switch_equation(record)
                if honoured[0] and equation not in {term.name for term in declared.terms}:
                    # On, yet of an equation the model lacks: "keeps it on" would say it solves it.
                    return f"{name} has no {equation} equation, so this switch changes nothing."
                return f"{name} keeps {_label(path).lower()} {state}. It cannot change."
            if len(honoured) > 1 and not self.shown(path):
                conflict = _conflict_on(record, self)
                if conflict is not None:
                    return _conflict_text(record, conflict)
            return None
        if self.unread(path):
            return f"{name} does not read this value. Choose another model {where}."
        return None

    def unread(self, path: str) -> bool:
        """Return whether the model leaves a value unread.

        A value is unread where the declaration leaves it, or a leaf under it, unread; a
        correction's leaf is unread where its ``model`` is, as a steric diameter is with its
        steric model.
        """
        declared = self.declared_unread()
        if any(path == leaf or leaf.startswith(f"{path}.") for leaf in declared):
            return True
        if path.startswith(f"{CORRECTIONS}."):
            name = path.removeprefix(f"{CORRECTIONS}.").partition(".")[0]
            return f"{CORRECTIONS}.{name}.model" in declared
        return False

    def unread_section(self, paths: Iterable[str]) -> bool:
        """Return whether the model reads none of a section's values; one with none is read."""
        listed = list(paths)
        return bool(listed) and all(self.unread(path) for path in listed)

    def unread_properties(self) -> frozenset[str]:
        """Return the corrected properties whose correction the model does not read."""
        return frozenset(name for name in CORRECTED if self.unread(_correction_leaf(name)))

    def hint(self, path: str, look: Look) -> str | None:
        """Return the sentence a field says under its box, or None.

        A switch the model needs at another value says so, and one on beside switches that
        refuse it says why; the concentration says its range of fit, and a steric diameter
        left unset the parameter set's.
        """
        record = switch_at(path)
        if record is not None:
            name = str(self.shown(MODEL))
            try:
                honoured = declaration(name).switches[record.name]
            except (UnknownNameError, KeyError):
                return None
            if len(honoured) == 1 and bool(self.shown(path)) != honoured[0]:
                state = "on" if honoured[0] else "off"
                return f"{name} needs {_label(path).lower()} {state}."
            if len(honoured) > 1 and self.shown(path):
                conflict = _conflict_on(record, self)
                if conflict is not None:
                    return _conflict_text(record, conflict)
            return None
        if path == CONCENTRATION:
            said = UNSET_CONCENTRATION if self.own(path) is None else ""
            fitted = self.fitted()
            if fitted is not None:
                said += f"Fitted from {look.bounds(*fitted, 'M')}."
            return said.strip() or None
        if path in STERIC[1:] and self.own(path) is None:
            given = self.set_diameters()
            return f"{given[path]} in the set" if path in given else None
        return None

    def lead(self, path: str | None) -> str | None:
        """Return one plain line for a refusal at a field: what to do there, or None."""
        record = None if path is None else switch_at(path)
        if path is not None and record is not None:
            name = str(self.shown(MODEL))
            try:
                declared = declaration(name)
                honoured = declared.switches[record.name]
            except (UnknownNameError, KeyError):
                return self._unset(path)
            if len(honoured) == 1:
                # Each switch the model cannot run with, in one line: each is its own refusal.
                wrong = [
                    (_label(each.path).lower(), held[0])
                    for each in SWITCHES
                    if len(held := declared.switches[each.name]) == 1
                    and bool(self.shown(each.path)) != held[0]
                ]
                turns = [
                    f"{_listed([label for label, on in wrong if on is state])} "
                    f"{'on' if state else 'off'}"
                    for state in (True, False)
                    if any(on is state for _, on in wrong)
                ]
                if turns:
                    return f"Turn {' and '.join(turns)}. {name} cannot run otherwise."
            conflict = _conflict_on(record, self)
            if conflict is not None:
                other = _other(record, conflict)
                state = "on" if conflict.kind == "requires" else "off"
                return (
                    f"Turn {_label(record.path).lower()} off, or turn "
                    f"{_label(other.path).lower()} {state}."
                )
        if path is not None and path.startswith(f"{PERMITTIVITIES}."):
            solid = path.rpartition(".")[2]
            return f"Type the relative permittivity of the {solid}. It has no default."
        return None if path is None else self._unset(path)

    def _unset(self, path: str) -> str | None:
        if path not in FIELDS or self.own(path) is not None or _default(path) is not None:
            return None
        return f"Type the {label_of(path).lower()}. It has no default."

    def status(self) -> str | None:
        """Return what the shown study makes of the model, in one sentence, or None.

        A study that names the model says nothing: its use is what *Shown in* says.
        """
        study = self.within()
        if study is None:
            return "There is no study, so the model is shown over the continuum model."
        if self.names_this(study):
            return None
        return "A preview. The study does not change."

    def card(self, problem: Refusal) -> Card:
        """Return the tone, the title and the field of the shown case's refusal.

        Saved and shown, not refused: the study's own values may be what is wrong. It blocks the
        study's run where the study runs with this model; elsewhere it is a preview, which
        blocks nothing.
        """
        study = self.within()
        own = study is not None and self.names_this(study)
        path = self.problem_path(problem)
        tone: Literal["error", "warning"] = "error" if own or study is None else "warning"
        title = "No case" if study is None else "Study blocked" if own else "Preview blocked"
        return Card(tone, title, path)

    # -- the electrolyte ----------------------------------------------------------------------

    def ions(self) -> str:
        """Return the ions the shown case, else the model's file, names, as the page writes them."""
        resolved = self.resolved()
        if resolved is not None:
            return ", ".join(ion_text(ion.name) for ion in resolved.electrolyte.species)
        held = self.shown(SPECIES)
        return (
            ", ".join(ion_text(str(ion.get("name"))) for ion in held if isinstance(ion, dict))
            if isinstance(held, list)
            else ""
        )

    def parameter_set(self) -> str:
        """Return the model's parameter set: a shipped name, or a file found as a case finds it."""
        named = str(self.shown(PARAMETERS))
        if not names_a_path(named):
            return named
        base = self.project.path("physics", self.name).parent
        return str(correction_source(named, base=base))

    def own_sets(self) -> dict[str, str]:
        """Return each parameter set the project holds in its inputs: its stem by the model's path.

        The path is the one the model names it by, as ``../../inputs/<stem>.yaml``.
        """
        return self._once("own_sets", self._own_sets)

    def _own_sets(self) -> dict[str, str]:
        found = own_sets(self.project.root / INPUTS_FOLDER)
        return {self.project.inputs.path_for(self.kind, path): path.stem for path in found}

    def own_set(self) -> Path | None:
        """Return the file of the model's parameter set where it is one of the project's own."""
        if not names_a_path(str(self.shown(PARAMETERS))):
            return None
        try:
            chosen = Path(self.parameter_set()).resolve()
        except (InvalidValueError, OSError):
            return None
        held = {path.resolve() for path in own_sets(self.project.root / INPUTS_FOLDER)}
        return chosen if chosen in held else None

    def set_diameters(self) -> dict[str, str]:
        """Return the steric diameters the parameter set gives, by the field they fill."""
        try:
            document = load_corrections(self.parameter_set())
        except (InvalidValueError, ValueError, OSError):
            return {}
        ions = sorted({f"{ion.steric_diameter_nm:g}" for ion in document.species.values()})
        return {
            STERIC[1]: f"{' or '.join(ions)} nm",
            STERIC[2]: f"{document.solvent.water_steric_diameter_nm:g} nm",
        }

    def fitted(self) -> tuple[float, float] | None:
        """Return the concentrations the parameter set's corrections are fitted over, in M."""
        try:
            return load_corrections(self.parameter_set()).concentration_validity_M
        except (InvalidValueError, ValueError, OSError):
            return None

    # -- the conditions -----------------------------------------------------------------------

    def solids(self) -> tuple[str, ...]:
        """Return the solids the permittivities have a row for: the stored mesh's, else all."""
        # The case as shown, though the study refuses it: its stored mesh names its solids.
        stored = shown_solids(self.resolved(), self.stored())
        if stored is not None:
            return stored
        # No mesh to read: every solid a pore may hold, so a refused one can be given its value.
        held = self.shown(PERMITTIVITIES)
        named = set(held) if isinstance(held, dict) else set()
        return tuple(sorted(named | (SOLID_MATERIALS - PERMITTIVITY_EXEMPT)))

    # -- the equations ------------------------------------------------------------------------

    def term_state(self, term: Term, given: Collection[str] = ()) -> str | None:
        """Return why a term is not in force, or None where it is.

        ``given`` holds the paths of switches and corrections taken as on, whatever they are.
        """
        control = self.controls().get(term.name)
        if control is not None and (
            not control.fits or (control.by == "fixed" and term.name not in self._own_names())
        ):
            return control.why
        out = self.kept_out(term, given)
        if out is not None:
            return out[0]
        own = str(control.path) if control is not None and control.by == "switch" else None
        if own is not None and own not in given and not self.shown(own):
            return f"{_label(own)} is off."
        if control is not None and term.name not in self.held_terms():
            return "Not among this model's terms."
        if term.correction is not None and self.shown(term.correction) == "none":
            return f"{FIELDS[term.correction].label} is set to none."
        return None

    def kept_out(self, term: Term, given: Collection[str] = ()) -> tuple[str, str] | None:
        """Return what keeps a term out beside its own control, and its case path, or None.

        It is a switch that also names the term, one its slots need, or a property held constant,
        which makes the term add nothing. ``given`` is :meth:`term_state`'s.
        """
        control = self.controls().get(term.name)
        own = control.path if control is not None and control.by == "switch" else None
        needs = () if control is None else control.needs
        for path in (*(record.path for record in governing(term.name)), *needs):
            if path != own and path not in given and not self.shown(path):
                return f"{_label(path)} is off.", path
        held = held_by(term.name, self.constant())
        if held is None or (leaf := _correction_leaf(held)) in given:
            return None
        return f"{FIELDS[leaf].label} is set to none, so this term is zero.", leaf

    def still_out(self, term: Term) -> list[Term]:
        """Return the terms that stay out of force once ``term`` is brought into force."""
        control = self.controls().get(term.name)
        given = {record.path for record in governing(term.name)}
        given |= set(() if control is None else control.needs)
        held = held_by(term.name, self.constant())
        if held is not None:
            given.add(_correction_leaf(held))
        return [
            each.display
            for each in self.terms()
            if each.display is not None
            and each.name != term.name
            and self.term_state(each.display, given) is not None
        ]

    def chip(self, term: KernelTerm) -> Chip:
        """Return the chip of a displayed term: its state, its reason, and what a press does."""
        assert term.display is not None
        why = self.term_state(term.display)
        shown = Chip(term.name, "on" if why is None else "off", why, bool(term.verified_by))
        control = self.controls().get(term.name)
        if control is None:
            return replace(shown, state="fixed", why=why or FIXED_MODEL)
        model, listed = str(self.shown(MODEL)), self.listed()
        own = term.name in self._own_names()
        kept = why is not None
        if listed is not None and control.by != "list" and (term.name in listed) is not own:
            # The solve refuses this list, so the press puts right what it says of the term.
            terms = with_term(model, listed, term.name, kept=own)
            write = (TERMS_PATH, _names(terms))
            return replace(shown, state="off", write=write, drops=not own)
        record = switch_at(str(control.path)) if control.by == "switch" else None
        if record is not None:
            return self._switched(replace(shown, sets=self.own_switch(term)), record, term)
        out = self.kept_out(term.display)
        if control.fits and out is not None:
            return replace(shown, leads=out[1])
        if control.by == "fixed":
            return replace(shown, state="fixed", why=control.why)
        path = str(control.path)
        if control.by == "correction":
            return replace(shown, leads=path)
        terms = with_term(model, listed, term.name, kept=kept)
        return replace(shown, write=(path, _names(terms)))

    def own_switch(self, term: KernelTerm) -> str | None:
        """Return the path of the switch that a term's chip is, or None where it is of none.

        A switch of one term, set at an equation the term adds to, is that term's chip. Any
        other, as the flow's, has a chip of its own, which its terms' chips lead to.
        """
        for record in SWITCHES:
            if record.terms == (term.name,) and switch_equation(record) in equations_of(term):
                return record.path
        return None

    def _switched(self, chip: Chip, record: Switch, term: KernelTerm) -> Chip:
        # The chip of a term under a switch of its own.
        assert term.display is not None
        conflict = _conflict_on(record, self) if self.shown(record.path) else None
        if chip.sets is not None and conflict is not None:
            # A switch refused on is turned off here, though what refuses it keeps the term out.
            why = _conflict_text(record, conflict)
            return replace(chip, state="on", why=why, write=(record.path, False))
        out = self.kept_out(term.display)
        if out is not None:
            return replace(chip, leads=out[1])
        if chip.sets is None:
            return replace(chip, leads=record.path)
        held = self.held(record.path)
        if held is not None:
            return replace(chip, state="fixed", why=held)
        return replace(chip, write=(record.path, chip.state == "off"))

    def switch_chip(self, record: Switch) -> Chip:
        """Return the chip of a switch that is no single term's, by the switch's label."""
        on = bool(self.shown(record.path))
        chip = Chip(
            _label(record.path), "on" if on else "off", None, verified=True, sets=record.path
        )
        held = self.held(record.path)
        if held is not None:
            return replace(chip, state="fixed", why=held)
        return replace(chip, write=(record.path, not on))

    def package(self, term: KernelTerm) -> str:
        """Return the package a term comes from, an installed one with its version."""
        for name, entry in MODELS.items():
            if MODELS.used(name) is None and term in entry.declaration.kernel_terms:
                return "nanopnp"
        found = TERMS.used(term.name) or MODELS.used(str(self.shown(MODEL)))
        return "nanopnp" if found is None else f"{found.package} {found.version}"

    def controls(self) -> dict[str, Control]:
        """Return each term's control by name; none for a model that takes no list of terms."""
        return self._once("controls", self._controls)

    def _controls(self) -> dict[str, Control]:
        name = str(self.shown(MODEL))
        if not composes(name):
            return {}
        return {control.term.name: control for control in controls(name)}

    def listed(self) -> list[str] | None:
        """Return the names in the model's list of terms, or None where the file holds no list."""
        found = self.shown(TERMS_PATH)
        return [str(each) for each in found] if isinstance(found, list) else None

    def terms(self) -> tuple[KernelTerm, ...]:
        """Return the shown model's own terms with a display, then each its list adds to them."""
        listed = self.listed() or ()
        return (
            *(term for term in self._own_terms() if term.display is not None),
            *(term for term in self._lacked() if term.name in listed),
        )

    def offered_terms(self) -> tuple[KernelTerm, ...]:
        """Return the registered terms that neither the shown model nor its list holds."""
        listed = self.listed() or ()
        return tuple(term for term in self._lacked() if term.name not in listed)

    def held_terms(self) -> tuple[str, ...]:
        """Return the names of the terms the model holds: its list's, else its own."""
        listed = self.listed()
        return self._own_names() if listed is None else tuple(listed)

    def _own_terms(self) -> tuple[KernelTerm, ...]:
        return declaration(str(self.shown(MODEL))).kernel_terms

    def _own_names(self) -> tuple[str, ...]:
        return tuple(term.name for term in self._own_terms())

    def _lacked(self) -> list[KernelTerm]:
        own = self._own_names()
        return [each.term for each in self.controls().values() if each.term.name not in own]

    def constant(self) -> frozenset[str]:
        """Return the corrected properties the shown model holds at their reference values."""
        unread = self.declared_unread()
        return frozenset(
            name
            for name in CORRECTED
            if _correction_leaf(name) in unread or self.shown(_correction_leaf(name)) == "none"
        )

    # -- the names ----------------------------------------------------------------------------

    def names_table(self) -> dict[str, str]:
        """Return the model's own ``physics.names``: each field's library name to the model's."""
        held = self.own(NAMES)
        if not isinstance(held, dict):
            return {}
        return {str(key): str(value) for key, value in held.items()}

    def named_fields(self) -> tuple[ResolvedCase | None, dict[str, int], dict[str, str]]:
        """Return the shown case resolved, each field it stores with its components, and its words.

        A table that clashes refuses the case: the fields are then read with no table, so that
        the clash can be corrected. A case that does not resolve without it either is read from
        the model built from its own block, at the chart's stand-in salt, with its own switches.
        """
        resolved = self.resolved()
        built = None
        try:
            built = case_model(resolved) if resolved is not None else self._unnamed_model()
        except REFUSED:
            built = None
        if built is None:
            built = self._own_model()
        if built is None:
            return resolved, {}, {}
        words = {
            current_density_name(ion): f"Current density of {ion_text(ion)}"
            for ion in built.species
        }
        for field in built.fields:
            ion = field.name.removeprefix("c_")
            said = field.name.capitalize()
            if ion != field.name:
                said = f"Concentration of {ion_text(ion)}"
            words[attribute_name(field.name)] = FIELD_WORDS.get(field.name, said)
        return resolved, field_keys(built), words

    def _unnamed_model(self) -> CaseModel | None:
        case = self.shown_case()
        if case is None:
            return None
        unnamed = case.physics.model_copy(update={"names": {}})
        plain = case.model_copy(update={"physics": unnamed})
        return case_model(resolve(plain, base=case.source.base))

    def _own_model(self) -> CaseModel | None:
        electrolyte = self.own_electrolyte()
        name = str(self.shown(MODEL))
        if electrolyte is None:
            return None
        try:
            options = declaration(name).options
            switches = {
                record.name: bool(self.shown(record.path))
                for record in SWITCHES
                if record.name in options
            }
            terms = self.listed()
            listed = {} if terms is None else {"terms": terms}
            return build_case_model(name, electrolyte, STAND_IN_M, {**switches, **listed})
        except REFUSED:
            return None

    # -- a change of model --------------------------------------------------------------------

    def choose(self, model: str) -> dict[str, Any]:
        """Set the registered model, and every value that changes with it; return the earlier.

        The change is kept for :meth:`undo` and :meth:`chosen`, and the last build's refusal
        is forgotten.

        Raises
        ------
        NanopnpError
            If the model is not registered or the edited file is refused.
        """
        earlier = self.project.models.choose_physics(self.name, model)
        if earlier:
            _CHOSEN[(self.project.root, self.name)] = (model, earlier)
        self.dismiss()
        return earlier

    def chosen(self, look: Look) -> Chosen | None:
        """Return the change of model last made and not undone or dismissed, or None."""
        held = _CHOSEN.get((self.project.root, self.name))
        if held is None:
            return None
        model, earlier = held
        lines = []
        for path, before in earlier.items():
            if path == MODEL:
                continue
            label = FIELDS[path].label if path in FIELDS else path
            was = _said(path, before, look)
            lines.append(
                f"{label}: {was} → {_said(path, self.shown(path), look)}"
                if path in FIELDS
                else f"{label}: {was} removed"
            )
        return Chosen(f"Model set to {model}", tuple(lines))

    def undo(self) -> tuple[str, ...]:
        """Write back the values the last change of model changed; return each refusal's words.

        A value unset since the change is already as it was; each other is written back, so one
        refused leaves the rest restored.
        """
        held = _CHOSEN.pop((self.project.root, self.name), None)
        if held is None:
            return ()
        refused = []
        written = {path for path, _ in leaves(_read(self.project.path(self.kind, self.name)))}
        for path, value in held[1].items():
            # A fork may hold an explicit null over its source's value, which is written back too.
            if value is None and path not in written:
                continue
            try:
                self.project.models.set_value("physics", self.name, path, value)
            except (NanopnpError, ValueError) as error:
                refused.append(without_root(str(error), self.project.root))
        self.dismiss()
        return tuple(refused)

    def forget(self) -> None:
        """Forget the last change of model: its note is dismissed."""
        _CHOSEN.pop((self.project.root, self.name), None)

    # -- what a physics model builds: nothing -------------------------------------------------

    def walked(self) -> tuple[str, ...]:
        """Return no stage: a physics model is built by the studies that name it."""
        return ()

    def artefacts(self) -> dict[str, Artefact]:
        """Return nothing: no stage is the physics model's alone."""
        return {}

    def states(self) -> dict[str, StageState]:
        """Return no stage's state: the suite builds nothing."""
        return {}


ELEMENTS = {"h1": "Lagrange, scalar", "vector_h1": "Lagrange, vector"}
"""The words for each finite-element family a field takes."""


def corrections_listed(resolved: ResolvedCase) -> list[tuple[str, str | None]]:
    """Return each correction's name with its model and its parts in words, None where it is off."""
    corrections = resolved.document.electrolyte.corrections
    found: list[tuple[str, str | None]] = []
    for prop in CORRECTED:
        choice = getattr(corrections, prop)
        parts = [part for part, on in (("bulk", choice.concentration), ("wall", choice.wall)) if on]
        said = f"{choice.model}, {' and '.join(parts) or 'no part'}"
        found.append((prop.capitalize(), None if choice.model == "none" else said))
    steric = corrections.steric.model
    found.append(("Steric flux", None if steric == "none" else steric))
    return found


def corrections_in_force(resolved: ResolvedCase) -> list[str]:
    """Return each correction a resolved case applies, in words: its model and its parts."""
    return [f"{name}: {said}" for name, said in corrections_listed(resolved) if said is not None]


def field_tex(name: str) -> str:
    """Return a solved field's symbol in LaTeX: an ion's concentration takes its charge raised."""
    if name.startswith("c_"):
        ion = name.removeprefix("c_")
        base = ion.rstrip("+-")
        charge = ion[len(base) :]
        return rf"c_{{\mathrm{{{base}}}^{{{charge}}}}}" if charge else rf"c_{{\mathrm{{{base}}}}}"
    return {"potential": r"\phi", "velocity": r"\mathbf{u}", "pressure": "p"}.get(name, name)


def _default(path: str) -> Any:  # noqa: ANN401 - whatever the schema declares
    try:
        has_default, default = schema_default(path)
    except UnknownCasePathError:
        return None
    return default if has_default else None


def _correction_leaf(name: str) -> str:
    return f"electrolyte.corrections.{name}.model"


def _names(terms: tuple[str, ...] | None) -> list[str] | None:
    return None if terms is None else list(terms)


def _label(path: str) -> str:
    return FIELDS[path].label if path in FIELDS else path


def _conflict_on(record: Switch, model: PhysicsModel) -> Conflict | None:
    # The first relation of the records that refuses the switch on beside the others as shown.
    values = {each.name: bool(model.shown(each.path)) for each in SWITCHES}
    values[record.name] = True
    return next(
        (found for found in conflicts(values) if record.name in (found.switch, found.other)),
        None,
    )


def _other(record: Switch, conflict: Conflict) -> Switch:
    return switch(conflict.other if conflict.switch == record.name else conflict.switch)


def _conflict_text(record: Switch, conflict: Conflict) -> str:
    other = _other(record, conflict)
    state = "off" if conflict.kind == "requires" else "on"
    return f"With {_label(other.path).lower()} {state}, {_label(record.path).lower()} cannot be on."


def _listed(items: list[str]) -> str:
    return items[0] if len(items) == 1 else f"{', '.join(items[:-1])} and {items[-1]}"


def _read(location: Path) -> dict[str, Any]:
    try:
        raw = load_yaml(location.read_text(encoding="utf-8"))
    except (OSError, ValueError, yaml.YAMLError):
        return {}
    return raw if isinstance(raw, dict) else {}


def _said(path: str, value: object, look: Look) -> str:
    if value is None:
        return "unset"
    if isinstance(value, bool):
        return "on" if value else "off"
    if isinstance(value, list):
        return ", ".join(str(each) for each in value)
    if isinstance(value, int | float) and path in FIELDS:
        value = look.converted(value, FIELDS[path].unit)
    return str(value)
