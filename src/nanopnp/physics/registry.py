"""The physics-model registry and the six registrations (PHY-21, PHY-22, FR-20, section 5.4.3)."""

from __future__ import annotations

import math
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING, Literal, cast

from nanopnp.core.errors import InvalidValueError, listed
from nanopnp.core.registry import Registry
from nanopnp.core.typing import Option
from nanopnp.io.switches import SWITCHES, Switch, governing, switch
from nanopnp.io.vocabulary import (
    POTENTIAL,
    PRESSURE,
    VELOCITY,
    concentration_field_name,
)
from nanopnp.materials.electrolyte import CorrectionSwitches, Electrolyte
from nanopnp.physics.coupled import COUPLED_TERMS, EPNP_NS, PNP, PNP_NS, slot_families
from nanopnp.physics.coupled_model import CoupledModel
from nanopnp.physics.interface import (
    COEFFICIENTS,
    LADDER_STRATEGY,
    LADDER_TARGETS,
    ModelBuilder,
    ModelDeclaration,
    ModelSolution,
    PhysicsModel,
    TransportModel,
    _reject_unknown,
)
from nanopnp.physics.kernel import KernelTerm
from nanopnp.physics.poisson import PB, PB_LINEAR, POISSON
from nanopnp.physics.single_field import ElectrostaticModel, PoissonModel

if TYPE_CHECKING:
    from nanopnp.io.resolved import ResolvedCase

__all__ = [
    "MODELS",
    "TERMS",
    "TERMS_PATH",
    "Control",
    "Model",
    "build_case_model",
    "case_model",
    "composed",
    "composes",
    "composition",
    "controls",
    "coupled_builder",
    "coupled_variant",
    "create",
    "declaration",
    "every_term",
    "register_variant",
    "role_conditions",
    "solves_transport",
    "splits_pressure",
    "terms_in_force",
    "transport_model",
    "unfit_terms",
    "with_term",
]


@dataclass(frozen=True)
class Model:
    """A registered physics model: its builder, and what it admits and assembles."""

    builder: ModelBuilder
    declaration: ModelDeclaration


def _admit(name: str, entry: Model) -> None:
    names = [term.name for term in entry.declaration.kernel_terms]
    if not names:
        raise InvalidValueError(
            f"The physics model {name!r} declares no term. A model is the list of terms it "
            "assembles."
        )
    repeated = sorted({each for each in names if names.count(each) > 1})
    if repeated:
        raise InvalidValueError(
            f"The physics model {name!r} declares the term {', '.join(map(repr, repeated))} more "
            "than once. Each term adds its contributions once."
        )
    if LADDER_STRATEGY in entry.declaration.strategies and name not in LADDER_TARGETS:
        raise InvalidValueError(
            f"The physics model {name!r} declares numerics.continuation {LADDER_STRATEGY!r}. "
            "The continuation ladder is a path through named models. It ends at "
            f"{' or '.join(LADDER_TARGETS)} only. Declare strategies=('none',).",
            case_paths=("numerics.continuation",),
            rule=("NUM-18", "§6.5"),
        )


MODELS: Registry[Model] = Registry(
    "physics model", door="model", case_paths=("physics.model",), admit=_admit
)
"""The physics models a case names at ``physics.model`` (section 5.4.3)."""


TERMS_PATH = "physics.terms"
"""The case path of a composed model's list of terms."""


def _coupled_models() -> dict[str, Model]:
    # Read from the registry, whose first read loads the packages that add names to the table.
    return {name: model for name, model in MODELS.items() if name in _COUPLED_ARGUMENTS}


def _check_one_name(term: KernelTerm) -> None:
    # A case, the record and the equations each name a term by one of the two.
    if term.display is not None and term.display.name != term.name:
        raise InvalidValueError(
            f"The term {term.name!r} has a display record with the name {term.display.name!r}. "
            "One term has one name. Give both the same name."
        )


def _listable() -> Iterator[str]:
    for model in _coupled_models().values():
        yield from (term.name for term in model.declaration.terms)


def _admit_term(name: str, entry: KernelTerm) -> None:
    if entry.display is None:
        raise InvalidValueError(
            f"The term {name!r} has no display record. A registered term states the equation it "
            "writes."
        )
    _check_one_name(entry)
    for model, registered in _coupled_models().items():
        held = registered.declaration.kernel_terms
        if any(term.name == name and term != entry for term in held):
            raise InvalidValueError(
                f"The term {name!r} has the name of another term of the physics model {model!r}. "
                "One name is one term. Give the new term a name of its own."
            )


TERMS: Registry[KernelTerm] = Registry(
    "term", door="term", case_paths=(TERMS_PATH,), admit=_admit_term, found=_listable
)
"""The terms registered singly, which a list adds to a coupled model."""


def declaration(name: str, terms: Sequence[str] | None = None) -> ModelDeclaration:
    """Return what the model registered as ``name`` admits, composed of ``terms`` where given.

    Raises
    ------
    UnknownNameError
        If no model is registered as ``name``.
    InvalidValueError
        If the model cannot be composed of ``terms``.
    """
    return (MODELS.get(name) if terms is None else composed(name, terms)).declaration


def create(name: str, **kwargs: Option) -> PhysicsModel:
    """Build the physics model registered as ``name``; refuse a builder that builds another.

    ``terms`` among the keywords composes the model of the terms it names, as :func:`composed`.
    """
    terms = kwargs.pop("terms", None)
    registration = MODELS.get(name) if terms is None else composed(name, terms)
    model = registration.builder(**kwargs)
    if model.name != name:
        raise InvalidValueError(
            f"The builder registered as {name!r} built a model named {model.name!r}. The "
            "declaration is found by the built model's own name, so the two must agree.",
            rule=("§5.4.3",),
        )
    declared = registration.declaration.kernel_terms
    if tuple(model.terms) != declared:
        raise InvalidValueError(
            f"The builder registered as {name!r} built a model whose terms are "
            f"{', '.join(term.name for term in model.terms)}. Its declaration lists "
            f"{', '.join(term.name for term in declared)}. The declared terms are the ones "
            "assembled.",
            rule=("§5.4.4",),
        )
    # Read after the solve, whose result a model without it would lose.
    if registration.declaration.transport and not hasattr(model, "packing"):
        raise InvalidValueError(
            f"The builder registered as {name!r} built a model without the method packing. A model "
            "that solves ionic transport must measure how densely its ions pack.",
            rule=("PHY-06",),
        )
    return model


def build_case_model(
    model: str, electrolyte: Electrolyte, concentration_M: float, options: Mapping[str, Option]
) -> PhysicsModel:
    """Build the named model at a case's operating point, importing no backend."""
    return create(model, electrolyte=electrolyte, concentration_M=concentration_M, **options)


def case_model(resolved: ResolvedCase) -> PhysicsModel:
    """Build a resolved case's model at its operating point."""
    return build_case_model(
        resolved.model, resolved.electrolyte, resolved.concentration_M, resolved.model_options
    )


def role_conditions(
    model: PhysicsModel, ground: Literal["cis", "trans"]
) -> dict[str, dict[str, str]]:
    """Return each boundary's condition per field, with the potential grounded on ``ground``.

    A model's vocabulary grounds ``cis``; with ``ground`` set to ``trans`` the potential's two
    electrode conditions change places, as the solve imposes them.
    """
    roles: dict[str, dict[str, str]] = {}
    for field_name, conditions in model.boundary_conditions.items():
        texts = dict(conditions)
        if field_name == POTENTIAL and ground == "trans" and {"cis", "trans"} <= texts.keys():
            texts["cis"], texts["trans"] = texts["trans"], texts["cis"]
        for boundary, text in texts.items():
            roles.setdefault(boundary, {})[field_name] = text
    return roles


def solves_transport(model: PhysicsModel) -> bool:
    """Return whether ``model`` solves ionic transport, by its declaration."""
    registered = MODELS.find(model.name)
    if registered is not None:
        return registered.declaration.transport
    return isinstance(model, CoupledModel)


def transport_model(subject: PhysicsModel | ModelSolution) -> TransportModel:
    """Return the model, or the solution's model, as a transport model; refuse any other."""
    model = subject.model if isinstance(subject, ModelSolution) else subject
    if not solves_transport(model):
        raise InvalidValueError(
            f"{model.name!r} solves no ionic transport, so it has no species, no flux and no "
            "current. The quantities are defined for a model that declares transport.",
            rule=("NUM-27", "NUM-28"),
        )
    return cast(TransportModel, model)


def splits_pressure(model: PhysicsModel) -> bool:
    """Return whether the pressure that ``model`` solves for lacks the ions' osmotic part."""
    return solves_transport(model) and transport_model(model).splits_pressure


if TYPE_CHECKING:  # pragma: no cover - checked by mypy, never executed

    def _coupled_is_transport(model: CoupledModel) -> TransportModel:
        return model

    def _models_are_physics(
        coupled: CoupledModel, screened: ElectrostaticModel, poisson: PoissonModel
    ) -> tuple[PhysicsModel, PhysicsModel, PhysicsModel]:
        return coupled, screened, poisson


def _coupled_electrolyte(
    electrolyte: Electrolyte | None, corrections: str, classical: bool
) -> Electrolyte:
    if electrolyte is not None:
        # ``with_switches``, not ``replace``: the corrections are resolved at
        # construction and every property reads the resolved model, so replacing
        # the switches alone would return an electrolyte that calls itself
        # classical and evaluates the full correction set.
        if classical:
            return electrolyte.with_switches(CorrectionSwitches.classical())
        return electrolyte
    switches = (
        CorrectionSwitches.classical() if classical else CorrectionSwitches.for_model(corrections)
    )
    return Electrolyte.from_parameter_file(corrections, switches=switches)


def coupled_builder(
    name: str,
    terms: tuple[KernelTerm, ...],
    *,
    flow: bool = True,
    classical: bool | None = None,
) -> ModelBuilder:
    """Return the builder of a coupled model named ``name`` that assembles ``terms``.

    Parameters
    ----------
    flow
        False fixes the model without the flow block; True leaves ``flow`` a build option.
    classical
        Whether the electrolyte's corrections are off; None leaves it a build option, off by
        default.
    """

    def build(
        *,
        electrolyte: Electrolyte | None = None,
        corrections: str = "willems2020_nacl",
        **kwargs: Option,
    ) -> PhysicsModel:
        chosen = bool(kwargs.pop("classical", False)) if classical is None else classical
        fixed: dict[str, Option] = {} if flow else {"flow": False}
        return CoupledModel(
            electrolyte=_coupled_electrolyte(electrolyte, corrections, classical=chosen),
            name=name,
            terms=terms,
            **fixed,
            **kwargs,
        )

    return build


def coupled_variant(
    name: str, of: str, add: tuple[KernelTerm, ...]
) -> tuple[ModelBuilder, ModelDeclaration]:
    """Return the builder and declaration of a coupled model ``of`` with the terms ``add`` appended.

    The variant takes no ladder: the NUM-18 ladder is a path through named models. A term that
    ``of`` can have in force under no setting is refused, because no run would assemble it.
    """
    arguments = _COUPLED_ARGUMENTS.get(of)
    if arguments is None:
        raise InvalidValueError(
            f"{name!r} is a variant of {of!r}, which is not a coupled model. A term is added to "
            f"one of {', '.join(sorted(_COUPLED_ARGUMENTS))}."
        )
    shown = [term.name for term in add if term.display is None]
    if shown:
        raise InvalidValueError(
            f"The added term {', '.join(map(repr, shown))} has no display record. A term added "
            "to a model states the equation it writes."
        )
    for term in add:
        _check_one_name(term)
        single = TERMS.find(term.name)
        if single is not None and single != term:
            raise InvalidValueError(
                f"The added term {term.name!r} has the name of another registered term. One name "
                "is one term. Give the added term a name of its own."
            )
        why = _unfit(term, declaration(of))
        if why:
            fitting = [
                model
                for model, registered in _coupled_models().items()
                if not _unfit(term, registered.declaration)
            ]
            remedy = f"Make a variant of {listed(fitting, 'or')} instead, or l" if fitting else "L"
            raise InvalidValueError(
                f"The variant {name!r} of {of!r} cannot use the added term {term.name!r}. {why} "
                f"{remedy}eave out the part of the term that does not fit."
            )
    terms = (*declaration(of).kernel_terms, *add)
    declared = replace(declaration(of), kernel_terms=terms, strategies=("none",), title="")
    return coupled_builder(name, terms, **arguments), declared


def register_variant(
    name: str, of: str, builder: ModelBuilder, declaration: ModelDeclaration
) -> None:
    """Register a variant :func:`coupled_variant` built, so that a variant of it can be built."""
    MODELS.register(name, Model(builder, declaration))
    _COUPLED_ARGUMENTS[name] = _COUPLED_ARGUMENTS[of]


@dataclass(frozen=True)
class Control:
    """What brings one term into a coupled model and takes it out.

    Parameters
    ----------
    by
        ``"switch"``, the term's own switch; ``"correction"``, the correction whose ``none``
        leaves it out; ``"list"``, the case's list of terms; ``"fixed"``, nothing.
    path
        The case path to set, or None where nothing switches the term.
    why
        Why nothing switches the term, in plain words; empty for any other.
    needs
        The paths of the switches, beside those that name the term, that must be true for the
        slots it adds to to exist.
    fits
        Whether the model has, under some setting it admits, every slot the term adds to.
    """

    term: KernelTerm
    by: Literal["switch", "correction", "list", "fixed"]
    path: str | None = None
    why: str = ""
    needs: tuple[str, ...] = ()
    fits: bool = True


_ESSENTIAL = frozenset(term.name for term in COUPLED_TERMS if term.essential)


def _own_switch(name: str) -> Switch | None:
    # A record that names an essential term switches a field, and is no single term's own.
    for record in SWITCHES:
        if name in record.terms and not _ESSENTIAL.intersection(record.terms):
            return record
    return None


def _families(*, flow: bool) -> frozenset[str]:
    # The fields a case solves: none of its keys pins the pressure by its mean.
    fields = [POTENTIAL, concentration_field_name("x")]
    if flow:
        fields += [VELOCITY, PRESSURE]
    return slot_families(("x",), fields)


_NO_FLOW = "It needs the flow, which this model never solves."


def _unfit(term: KernelTerm, declared: ModelDeclaration) -> str:
    # Why the term cannot be in force in the model under any setting, or nothing.
    refused = [
        record.name
        for record in governing(term.name)
        if True not in declared.switches.get(record.name, ())
    ]
    if "flow" in refused:
        return _NO_FLOW
    if refused:
        return "It needs a setting that this model does not take."
    slots = set(term.slots)
    if slots <= _families(flow=True in declared.switches["flow"]):
        return ""
    if slots <= _families(flow=True):
        return _NO_FLOW
    return "It adds to an equation that this model does not have."


def _control(term: KernelTerm, declared: ModelDeclaration, *, lacked: bool) -> Control:
    unfit = _unfit(term, declared)
    if unfit:
        return Control(term, "fixed", why=unfit, fits=False)
    own = _own_switch(term.name)
    leaf = None if term.display is None else term.display.correction
    if not lacked and own is not None:
        return Control(term, "switch", own.path)
    if not lacked and leaf is not None:
        return Control(term, "correction", leaf)
    if lacked and (own is not None or leaf is not None):
        why = "A switch or a correction governs it, and neither adds a term that a model lacks."
    elif not lacked and term.essential:
        why = "It is the main part of its equation, which cannot be solved without it."
    elif not term.slots:
        why = "It adds nothing by itself. It sets how the other terms read their properties."
    else:
        needs = () if set(term.slots) <= _families(flow=False) else (switch("flow").path,)
        governed = {record.path for record in governing(term.name)}
        return Control(
            term, "list", TERMS_PATH, needs=tuple(path for path in needs if path not in governed)
        )
    return Control(term, "fixed", why=why)


def composes(name: str) -> bool:
    """Return whether the model registered as ``name`` is one a list of terms composes."""
    return name in _coupled_models()


def _coupled(of: str) -> ModelDeclaration:
    declared = declaration(of)
    if of not in _COUPLED_ARGUMENTS:
        raise InvalidValueError(
            f"The physics model {of!r} takes no list of terms. A list composes one of "
            f"{', '.join(sorted(_COUPLED_ARGUMENTS))}. Remove {TERMS_PATH}, or name one of these "
            "models.",
            case_paths=(TERMS_PATH, "physics.model"),
            rule=("§5.3.1",),
        )
    return declared


def controls(name: str) -> tuple[Control, ...]:
    """Return what controls each displayed term of the coupled model ``name``, in order.

    The terms registered singly that the model's own list lacks follow, in the order registered.
    """
    declared = _coupled(name)
    shown = [term for term in declared.kernel_terms if term.display is not None]
    held = {term.name for term in declared.kernel_terms}
    return (
        *(_control(term, declared, lacked=False) for term in shown),
        *(
            _control(term, declared, lacked=True)
            for added, term in TERMS.items()
            if added not in held
        ),
    )


def every_term(name: str, terms: Sequence[KernelTerm]) -> tuple[KernelTerm, ...]:
    """Return each displayed term that the model ``name`` can hold, and any of ``terms`` beside.

    It does not move with the terms in force, so a name resolved over it is the same in each state.
    """
    known = [control.term for control in controls(name)] if composes(name) else []
    return tuple({term.name: term for term in (*known, *terms)}.values())


def _refusal(control: Control, *, added: bool) -> str:
    name = control.term.name
    if added:
        return f"{TERMS_PATH} adds the term {name!r}. {control.why} Remove it from the list."
    remedy = {
        "switch": f"It has a switch of its own. Keep it in the list, and set {control.path} to "
        "bring it in or leave it out.",
        "correction": f"A correction governs it. Keep it in the list, and set {control.path} to "
        "none to leave it out.",
        "fixed": f"{control.why} Keep it in the list.",
    }
    return f"{TERMS_PATH} leaves out the term {name!r}. {remedy[control.by]}"


def composed(of: str, terms: Sequence[str]) -> Model:
    """Return the coupled model ``of`` composed of the terms named, whatever their order.

    The model is the registered one where ``terms`` names exactly its displayed terms. The terms
    with no display record are always kept, and the terms added follow the model's own in the
    order registered.

    Raises
    ------
    InvalidValueError
        If ``of`` is no coupled model, or a term named or left out may not be.
    """
    declared = _coupled(of)
    known = controls(of)
    own = {term.name: term for term in declared.kernel_terms}
    named = set(terms)
    problems = [
        f"{TERMS_PATH} names the term {name!r} more than once. Name each term once."
        for name in dict.fromkeys(terms)
        if list(terms).count(name) > 1
    ]
    paths = [TERMS_PATH]
    choices = [each.term.name for each in known if each.term.name in own or each.by == "list"]
    problems.extend(
        f"{TERMS_PATH} names {name!r}, which every model keeps and no list names. Remove it."
        if name in own
        else f"{TERMS_PATH} names {name!r}, which is no term of {of!r} and no registered term. "
        f"The terms to choose from are {', '.join(choices)}."
        for name in sorted(named - {each.term.name for each in known})
    )
    kept = [term for term in declared.kernel_terms if term.display is None or term.name in named]
    for control in known:
        name = control.term.name
        added = name not in own
        if added is not (name in named):
            continue
        if control.by != "list":
            problems.append(_refusal(control, added=added))
            if control.path is not None:
                paths.append(control.path)
        elif added:
            kept.append(control.term)
    if problems:
        raise InvalidValueError(
            " ".join(problems), case_paths=tuple(dict.fromkeys(paths)), rule=("§5.3.1", "§5.4.3")
        )
    chosen = tuple(kept)
    if chosen == declared.kernel_terms:
        return MODELS.get(of)
    return Model(
        coupled_builder(of, chosen, **_COUPLED_ARGUMENTS[of]),
        replace(declared, kernel_terms=chosen, strategies=("none",)),
    )


def with_term(
    of: str, terms: Sequence[str] | None, name: str, *, kept: bool
) -> tuple[str, ...] | None:
    """Return ``terms`` with ``name`` in or out, in assembly order; None for ``of`` as registered.

    ``terms`` None is the registered model's own list. A name in ``terms`` that no term here has,
    as of a package that is not installed, stays, after the others.
    """
    own = [term.name for term in _coupled(of).terms]
    chosen = set(own if terms is None else terms) - {name} | ({name} if kept else set())
    if chosen == set(own):
        return None
    order = [*own, *(each for each in TERMS.order() if each not in own)]
    unknown = [each for each in dict.fromkeys(terms or ()) if each in chosen and each not in order]
    return (*(each for each in order if each in chosen), *unknown)


def composition(of: str, terms: Sequence[str]) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """Return the displayed terms of ``of`` that ``terms`` leaves out, and those it adds to them.

    No list leaves out a term with a switch of its own, so a record that lacks one has it on.
    """
    own = [term.name for term in declaration(of).terms]
    return (
        tuple(name for name in own if name not in terms and _own_switch(name) is None),
        tuple(name for name in terms if name not in own),
    )


def terms_in_force(model: PhysicsModel) -> tuple[KernelTerm, ...]:
    """Return the terms a built model assembles: a coupled model's in force, else all of them."""
    if isinstance(model, CoupledModel):
        return model.terms_in_force()
    return tuple(model.terms)


def unfit_terms(model: PhysicsModel) -> tuple[KernelTerm, ...]:
    """Return the terms a built model leaves out only because it lacks a slot they add to."""
    return model.unfit_terms() if isinstance(model, CoupledModel) else ()


def _symmetric_monovalent(name: str, electrolyte: Electrolyte) -> Electrolyte:
    valences = sorted(ion.valence for ion in electrolyte.species)
    if valences != [-1, 1]:
        carried = ", ".join(f"{ion.name} (z = {ion.valence:+d})" for ion in electrolyte.species)
        raise InvalidValueError(
            f"{name!r} is posed for a symmetric monovalent salt, for which its Debye length and "
            f"its screening term are exact. This electrolyte carries {carried}."
        )
    return electrolyte


def _screened_builder(name: str, screening: Literal["linear", "sinh"]) -> ModelBuilder:
    def build(
        *,
        electrolyte: Electrolyte | None = None,
        corrections: str = "willems2020_nacl",
        concentration_M: float = 1.0,
        order: int = 2,
        debye_length_nm: float | None = None,
        **kwargs: Option,
    ) -> PhysicsModel:
        _reject_unknown(kwargs, f"the {name!r} builder")
        resolved = (
            electrolyte if electrolyte is not None else Electrolyte.from_parameter_file(corrections)
        )
        if debye_length_nm is None:
            resolved = _symmetric_monovalent(name, resolved)
        elif not (math.isfinite(debye_length_nm) and debye_length_nm > 0.0):
            raise InvalidValueError(
                f"{name!r} was given debye_length_nm={debye_length_nm!r}. A screening length is "
                "finite and positive."
            )
        return ElectrostaticModel(
            name=name,
            screening=screening,
            electrolyte=resolved,
            concentration_M=concentration_M,
            order=order,
            screening_length_nm=debye_length_nm,
        )

    return build


def _build_poisson(
    *,
    electrolyte: Electrolyte | None = None,
    corrections: str = "willems2020_nacl",
    concentration_M: float = 1.0,
    order: int = 2,
    solid_permittivities: Mapping[str, float] | None = None,
    **kwargs: Option,
) -> PhysicsModel:
    _reject_unknown(kwargs, "the 'poisson' builder")
    return PoissonModel(
        electrolyte=(
            electrolyte if electrolyte is not None else Electrolyte.from_parameter_file(corrections)
        ),
        concentration_M=concentration_M,
        order=order,
        solid_permittivities=dict(solid_permittivities or {}),
    )


_BOTH: tuple[bool, ...] = (False, True)

_COUPLED_OPTIONS: tuple[str, ...] = (
    "terms",
    "solid_permittivities",
    "migration",
    "variable_density",
    "inertia",
    "density_continuity",
    "dielectric_gradient_forces",
    "log_variables",
    "order",
    "velocity_order",
    "pressure_order",
    "stabilisation",
)

CORRECTION_PROPERTIES_ALL = ("diffusivity", "mobility", "permittivity", "viscosity", "density")
PARTS = ("model", "concentration", "wall")
CORRECTION_LEAVES = frozenset(
    {f"electrolyte.corrections.{p}.{k}" for p in CORRECTION_PROPERTIES_ALL for k in PARTS}
    | {"electrolyte.corrections.steric.model", "electrolyte.driver"}
)
WALL_DISTANCE_LEAVES = frozenset(
    {"numerics.wall_distance.sources", "numerics.wall_distance.max_distance_nm"}
)
VELOCITY_PRESSURE = frozenset({"numerics.elements.u", "numerics.elements.p"})
ELECTROSTATIC = (
    CORRECTION_LEAVES
    | VELOCITY_PRESSURE
    | WALL_DISTANCE_LEAVES
    | frozenset({"numerics.stabilisation", "electrolyte.trans_concentration_M"})
)
LINEAR = frozenset({"numerics.nonlinear.max_iter", "numerics.nonlinear.rtol"})

_COUPLED = ModelDeclaration(
    options=(*_COUPLED_OPTIONS, "flow"),
    switches={record.name: _BOTH for record in SWITCHES},
    solids=True,
    coefficients=COEFFICIENTS,
    wall_distance=True,
    strategies=(LADDER_STRATEGY, "none"),
    transport=True,
    reports_newton=True,
    kernel_terms=EPNP_NS,
    title="ePNP-NS",
)

# Migration is on by default, so each case of these models states it: they solve no ion's flux.
_ELECTROSTATIC_SWITCHES: dict[str, tuple[bool, ...]] = {
    record.name: (record.name == "migration",) for record in SWITCHES
}


_COUPLED_ARGUMENTS: dict[str, dict[str, bool]] = {
    "epnp-ns": {"classical": False},
    "pnp-ns": {"classical": True},
    "pnp": {"flow": False},
}

MODELS.register(
    "epnp-ns", Model(coupled_builder("epnp-ns", EPNP_NS, **_COUPLED_ARGUMENTS["epnp-ns"]), _COUPLED)
)
MODELS.register(
    "pnp-ns",
    Model(
        coupled_builder("pnp-ns", PNP_NS, **_COUPLED_ARGUMENTS["pnp-ns"]),
        replace(
            _COUPLED,
            switches={
                **_COUPLED.switches,
                "variable_density": (True,),
                "density_continuity": (False,),
                "dielectric_gradient_forces": (False,),
            },
            unread=CORRECTION_LEAVES | WALL_DISTANCE_LEAVES,
            kernel_terms=PNP_NS,
            title="PNP-NS",
        ),
    ),
)
MODELS.register(
    "pnp",
    Model(
        coupled_builder("pnp", PNP, **_COUPLED_ARGUMENTS["pnp"]),
        replace(
            _COUPLED,
            options=_COUPLED_OPTIONS,
            switches={
                **_COUPLED.switches,
                "flow": (False,),
                "variable_density": (False,),
                "inertia": (False,),
                "density_continuity": (False,),
                "dielectric_gradient_forces": (False,),
            },
            strategies=("none",),
            unread=frozenset(
                {
                    f"electrolyte.corrections.{p}.{k}"
                    for p in ("viscosity", "density")
                    for k in PARTS
                }
                | VELOCITY_PRESSURE
            ),
            kernel_terms=PNP,
            title="PNP",
        ),
    ),
)
MODELS.register(
    "pb",
    Model(
        _screened_builder("pb", "sinh"),
        ModelDeclaration(
            options=("order",),
            switches=_ELECTROSTATIC_SWITCHES,
            solids=False,
            unread=ELECTROSTATIC,
            kernel_terms=PB,
            title="Poisson-Boltzmann",
        ),
    ),
)
MODELS.register(
    "pb-linear",
    Model(
        _screened_builder("pb-linear", "linear"),
        ModelDeclaration(
            options=("order",),
            switches=_ELECTROSTATIC_SWITCHES,
            solids=False,
            unread=ELECTROSTATIC | LINEAR,
            kernel_terms=PB_LINEAR,
            title="linear Poisson-Boltzmann",
        ),
    ),
)
MODELS.register(
    "poisson",
    Model(
        _build_poisson,
        ModelDeclaration(
            options=("order", "solid_permittivities"),
            switches=_ELECTROSTATIC_SWITCHES,
            solids=True,
            coefficients=COEFFICIENTS,
            unread=ELECTROSTATIC | LINEAR | frozenset({"electrolyte.concentration_M"}),
            kernel_terms=POISSON,
            title="Poisson",
        ),
    ),
)
