"""The checks of a case's driver, strategy, outputs, names and operating point."""

from __future__ import annotations

import math

from nanopnp.io.case import CaseDocument, CaseValidationError
from nanopnp.materials.models import applies_part
from nanopnp.physics.interface import PhysicsModel
from nanopnp.physics.registry import TERMS_PATH, declaration
from nanopnp.pipeline.checks.switches import _admitting
from nanopnp.pipeline.reservoirs import check_reservoirs
from nanopnp.post.definitions import DefinitionError, field_names
from nanopnp.post.export import field_keys
from nanopnp.post.outputs import OUTPUTS, provided, record_keys


def _check_driver(document: CaseDocument) -> None:
    decl = declaration(document.physics.model)
    if "electrolyte.driver" in decl.unread:
        return
    if document.electrolyte.driver == "ionic_strength":
        species = document.electrolyte.species
        if len(species) == 2 and abs(species[0].z) == 1 and abs(species[1].z) == 1:
            raise CaseValidationError(
                "electrolyte.driver: ionic_strength drives the corrections with "
                "I = 1/2 sum z_i^2 c_i. For two species of unit valence, this equals the "
                "average concentration (c_1 + c_2)/2. The manifest records the setting as a "
                "deviation and it changes no number. Set it to its default, average.",
                case_paths=("electrolyte.driver",),
                rule=("PHY-22",),
            )


def _check_strategy(document: CaseDocument) -> None:
    model = document.physics.model
    value = document.numerics.continuation
    admitted = declaration(model, document.physics.terms).strategies
    if value in admitted:
        return
    if document.physics.terms is not None and value in declaration(model).strategies:
        raise CaseValidationError(
            "The terms named in physics.terms make a composed model. A composed model is solved in "
            f"one stage, so it does not take numerics.continuation {value!r}. Set "
            "numerics.continuation: none, or remove physics.terms.",
            case_paths=("numerics.continuation", TERMS_PATH),
            rule=("NUM-18",),
        )
    raise CaseValidationError(
        f"physics.model {model!r} accepts numerics.continuation {', '.join(admitted)} only, "
        f"not {value!r}. The continuation ladder is a path through named models. "
        "Every rung from "
        "stage 6 carries the flow coupling and transport, and this model can lack them. Set "
        f"numerics.continuation: {' or '.join(admitted)}, or choose a model that accepts "
        f"{value!r}: {_admitting(lambda other: value in declaration(other).strategies)}.",
        case_paths=("numerics.continuation", "physics.model"),
        rule=("NUM-18",),
    )


def _check_outputs(document: CaseDocument) -> None:
    model = document.physics.model
    declared = declaration(model)
    permittivity = document.electrolyte.corrections.permittivity
    # Any fit makes the permittivity vary with the state, and its gradient is then refused on
    # the log branch, the wall's fit as the concentration's.
    fitted = [
        f"electrolyte.corrections.permittivity.{part}"
        for part in ("concentration", "wall")
        if f"electrolyte.corrections.permittivity.{part}" not in declared.unread
        and getattr(permittivity, part)
        and applies_part(permittivity.model, "permittivity", part)
    ]
    if "analyte_force" in document.outputs and document.numerics.log_variables and fitted:
        raise CaseValidationError(
            "The list outputs: asks for analyte_force beside numerics.log_variables: true, and "
            f"permittivity model '{permittivity.model}' applies its fit at "
            f"{' and '.join(fitted)}. The force differentiates the permittivity that fit varies, "
            "which the log branch does not give. Remove analyte_force, set "
            "numerics.log_variables: false, or "
            f"set {' and '.join(f'{path}: false' for path in fitted)}.",
            case_paths=("outputs", "numerics.log_variables", *fitted),
            rule=("NUM-02",),
        )
    offered = provided(declared, flow=document.physics.flow)
    unoffered = [
        word for word in document.outputs if word in OUTPUTS.names() and word not in offered
    ]
    if not unoffered:
        return
    if not set(unoffered) - set(provided(declared)):
        raise CaseValidationError(
            f"The list outputs: asks for {', '.join(unoffered)} beside physics.flow: false. "
            f"Without the flow there is no velocity to take them from. Remove "
            f"{', '.join(unoffered)} from outputs, or set physics.flow: true.",
            case_paths=("outputs", "physics.flow"),
            rule=("§6.7",),
        )
    raise CaseValidationError(
        f"The list outputs: asks for {', '.join(unoffered)}. physics.model {model!r} does not "
        f"provide these outputs. It provides {', '.join(offered)}. Remove "
        f"{', '.join(unoffered)} from outputs.",
        case_paths=("outputs", "physics.model"),
        rule=("§6.7",),
    )


def check_names(document: CaseDocument, model: PhysicsModel) -> None:
    """Refuse a ``physics.names`` giving a field a name reserved, taken or a record number's."""
    try:
        field_names(
            field_keys(model), document.physics.names, numbers=record_keys(document.outputs)
        )
    except DefinitionError as error:
        raise CaseValidationError(
            f"physics.names: {error}", case_paths=("physics.names",)
        ) from error


def check_operating_point(document: CaseDocument) -> None:
    """Refuse a concentration, reservoir pair, bias or distance cap no solve could use."""
    concentration = document.electrolyte.concentration_M
    if not (math.isfinite(concentration) and concentration > 0.0):
        raise CaseValidationError(
            f"electrolyte.concentration_M is {concentration!r}. It must be finite and positive.",
            case_paths=("electrolyte.concentration_M",),
        )
    bias = document.boundary_conditions.bias_V
    if not math.isfinite(bias):
        raise CaseValidationError(
            f"boundary_conditions.bias_V is {bias!r}. It must be finite.",
            case_paths=("boundary_conditions.bias_V",),
        )
    cap = document.numerics.wall_distance.max_distance_nm
    if not (math.isfinite(cap) and cap > 0.0):
        raise CaseValidationError(
            f"numerics.wall_distance.max_distance_nm is {cap!r}. It is the saturation "
            "distance, where the wall functions cap d. It must be finite and positive.",
            case_paths=("numerics.wall_distance.max_distance_nm",),
            rule=("PHY-02",),
        )
    check_reservoirs(document)
