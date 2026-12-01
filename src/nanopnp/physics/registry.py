"""The physics-model registry and the six registrations (PHY-21, PHY-22, FR-20, section 5.4.3)."""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING, Literal, cast

from nanopnp.core import extensions
from nanopnp.core.errors import InvalidValueError, UnknownNameError
from nanopnp.core.typing import Option
from nanopnp.io.switches import SWITCHES
from nanopnp.io.vocabulary import POTENTIAL
from nanopnp.materials.electrolyte import CorrectionSwitches, Electrolyte
from nanopnp.physics.coupled import EPNP_NS, PNP, PNP_NS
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
    "build_case_model",
    "case_model",
    "coupled_builder",
    "coupled_variant",
    "create",
    "declaration",
    "register_model",
    "register_variant",
    "registered_models",
    "role_conditions",
    "solves_transport",
    "terms_in_force",
    "transport_model",
]


@dataclass(frozen=True)
class _Registration:
    builder: ModelBuilder
    declaration: ModelDeclaration


_REGISTRY: dict[str, _Registration] = {}


def register_model(name: str, builder: ModelBuilder, declaration: ModelDeclaration) -> None:
    """Register a physics model under ``name``: what it admits and its terms (section 5.4.3)."""
    if name in _REGISTRY:
        raise InvalidValueError(f"physics model {name!r} is already registered")
    names = [term.name for term in declaration.kernel_terms]
    if not names:
        raise InvalidValueError(
            f"physics model {name!r} declares no term; a model is the list of terms it assembles"
        )
    repeated = sorted({each for each in names if names.count(each) > 1})
    if repeated:
        raise InvalidValueError(
            f"physics model {name!r} declares the term {', '.join(map(repr, repeated))} more than "
            "once; each term adds its contributions once"
        )
    if LADDER_STRATEGY in declaration.strategies and name not in LADDER_TARGETS:
        raise InvalidValueError(
            f"physics model {name!r} declares numerics.continuation {LADDER_STRATEGY!r}, but "
            f"the NUM-18 ladder is a path through named models and ends at "
            f"{' or '.join(LADDER_TARGETS)} only (section 6.5); declare strategies=('none',)",
            case_paths=("numerics.continuation",),
        )
    _REGISTRY[name] = _Registration(builder=builder, declaration=declaration)


def registered_models() -> tuple[str, ...]:
    """Return every selectable model name, sorted."""
    extensions.load()
    return tuple(sorted(_REGISTRY))


def _registration(name: str) -> _Registration:
    extensions.load()
    try:
        return _REGISTRY[name]
    except KeyError:
        known = ", ".join(registered_models())
        raise UnknownNameError(
            f"unknown physics model {name!r}; registered models are {known}"
        ) from None


def declaration(name: str) -> ModelDeclaration:
    """Return what the model registered as ``name`` admits; refuse an unregistered name."""
    return _registration(name).declaration


def create(name: str, **kwargs: Option) -> PhysicsModel:
    """Build the physics model registered as ``name``; refuse a builder that builds another."""
    registration = _registration(name)
    model = registration.builder(**kwargs)
    if model.name != name:
        raise InvalidValueError(
            f"the builder registered as {name!r} built a model named {model.name!r}; the "
            "declaration is found by the built model's own name, so the two must agree "
            "(section 5.4.3)"
        )
    declared = registration.declaration.kernel_terms
    if tuple(model.terms) != declared:
        raise InvalidValueError(
            f"the builder registered as {name!r} built a model whose terms are "
            f"{', '.join(term.name for term in model.terms)}; its declaration lists "
            f"{', '.join(term.name for term in declared)}, and the declared terms are the ones "
            "assembled (section 5.4.4)"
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
    extensions.load()
    if model.name in _REGISTRY:
        return _REGISTRY[model.name].declaration.transport
    return isinstance(model, CoupledModel)


def transport_model(subject: PhysicsModel | ModelSolution) -> TransportModel:
    """Return the model, or the solution's model, as a transport model; refuse any other."""
    model = subject.model if isinstance(subject, ModelSolution) else subject
    if not solves_transport(model):
        raise InvalidValueError(
            f"{model.name!r} solves no ionic transport, so it has no species, no flux and no "
            "current; the quantities of NUM-27 and NUM-28 are defined for a model that declares "
            "transport"
        )
    return cast(TransportModel, model)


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

    The variant takes no ladder: the NUM-18 ladder is a path through named models.
    """
    arguments = _COUPLED_ARGUMENTS.get(of)
    if arguments is None:
        raise InvalidValueError(
            f"{name!r} is a variant of {of!r}, which is not a coupled model; a term is added to "
            f"one of {', '.join(sorted(_COUPLED_ARGUMENTS))}"
        )
    shown = [term.name for term in add if term.display is None]
    if shown:
        raise InvalidValueError(
            f"the added term {', '.join(map(repr, shown))} has no display record; a term added "
            "to a model states the equation it writes"
        )
    terms = (*declaration(of).kernel_terms, *add)
    declared = replace(declaration(of), kernel_terms=terms, strategies=("none",))
    return coupled_builder(name, terms, **arguments), declared


def register_variant(
    name: str, of: str, builder: ModelBuilder, declaration: ModelDeclaration
) -> None:
    """Register a variant :func:`coupled_variant` built, so that a variant of it can be built."""
    register_model(name, builder, declaration)
    _COUPLED_ARGUMENTS[name] = _COUPLED_ARGUMENTS[of]


def terms_in_force(model: PhysicsModel) -> tuple[KernelTerm, ...]:
    """Return the terms a built model assembles: a coupled model's in force, else all of them."""
    if isinstance(model, CoupledModel):
        return model.terms_in_force()
    return tuple(model.terms)


def _symmetric_monovalent(name: str, electrolyte: Electrolyte) -> Electrolyte:
    valences = sorted(ion.valence for ion in electrolyte.species)
    if valences != [-1, 1]:
        carried = ", ".join(f"{ion.name} (z = {ion.valence:+d})" for ion in electrolyte.species)
        raise InvalidValueError(
            f"{name!r} is posed for a symmetric monovalent salt, for which its Debye length and "
            f"its screening term are exact; this electrolyte carries {carried}"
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
                f"{name!r} was given debye_length_nm={debye_length_nm!r}; a screening length is "
                "finite and positive"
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
    "solid_permittivities",
    "variable_density",
    "inertia",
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
    | frozenset({"numerics.stabilisation"})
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
)

_ELECTROSTATIC_SWITCHES: dict[str, tuple[bool, ...]] = {
    record.name: (False,) for record in SWITCHES
}

_COUPLED_ARGUMENTS: dict[str, dict[str, bool]] = {
    "epnp-ns": {"classical": False},
    "pnp-ns": {"classical": True},
    "pnp": {"flow": False},
}

register_model(
    "epnp-ns", coupled_builder("epnp-ns", EPNP_NS, **_COUPLED_ARGUMENTS["epnp-ns"]), _COUPLED
)
register_model(
    "pnp-ns",
    coupled_builder("pnp-ns", PNP_NS, **_COUPLED_ARGUMENTS["pnp-ns"]),
    replace(
        _COUPLED,
        switches={
            **_COUPLED.switches,
            "variable_density": (True,),
            "dielectric_gradient_forces": (False,),
        },
        unread=CORRECTION_LEAVES | WALL_DISTANCE_LEAVES,
        kernel_terms=PNP_NS,
    ),
)
register_model(
    "pnp",
    coupled_builder("pnp", PNP, **_COUPLED_ARGUMENTS["pnp"]),
    replace(
        _COUPLED,
        options=_COUPLED_OPTIONS,
        switches={
            **_COUPLED.switches,
            "flow": (False,),
            "variable_density": (False,),
            "inertia": (False,),
            "dielectric_gradient_forces": (False,),
        },
        strategies=("none",),
        unread=frozenset(
            {f"electrolyte.corrections.{p}.{k}" for p in ("viscosity", "density") for k in PARTS}
            | VELOCITY_PRESSURE
        ),
        kernel_terms=PNP,
    ),
)
register_model(
    "pb",
    _screened_builder("pb", "sinh"),
    ModelDeclaration(
        options=("order",),
        switches=_ELECTROSTATIC_SWITCHES,
        solids=False,
        unread=ELECTROSTATIC,
        kernel_terms=PB,
    ),
)
register_model(
    "pb-linear",
    _screened_builder("pb-linear", "linear"),
    ModelDeclaration(
        options=("order",),
        switches=_ELECTROSTATIC_SWITCHES,
        solids=False,
        unread=ELECTROSTATIC | LINEAR,
        kernel_terms=PB_LINEAR,
    ),
)
register_model(
    "poisson",
    _build_poisson,
    ModelDeclaration(
        options=("order", "solid_permittivities"),
        switches=_ELECTROSTATIC_SWITCHES,
        solids=True,
        coefficients=COEFFICIENTS,
        unread=ELECTROSTATIC | LINEAR | frozenset({"electrolyte.concentration_M"}),
        kernel_terms=POISSON,
    ),
)
