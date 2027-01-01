"""The checks of a case's physics switches, one against another and against its terms."""

from __future__ import annotations

import difflib
from collections.abc import Callable, Mapping

from nanopnp.core.errors import InvalidValueError, listed
from nanopnp.io.case import CaseDocument, CaseValidationError, Charge
from nanopnp.io.case_paths import case_fields, schema_default, value_at
from nanopnp.io.switches import SWITCHES, Conflict, away, conflicts, switch
from nanopnp.io.unknowns import LOG_VARIABLES
from nanopnp.materials.models import PropertyKind, applies_any, applies_part
from nanopnp.mesh.ingest import SOLID_MATERIALS, fluid_permittivity_refusal, permittivity_paths
from nanopnp.physics.registry import MODELS, composed, declaration
from nanopnp.pipeline.checks.unknowns import PRIMITIVE_IONS, fitted_density, switch_values


def _check_ladder_can_honour(document: CaseDocument) -> None:
    # default_ladder reads two switches from the case, the ions' unknown and the density
    # continuity. Flow is on from the stage-6 rung and the others sit at the CoupledModel
    # defaults, so a case setting one would be ignored.
    fixed = [record for record in SWITCHES if not record.on_ladder]
    set_off = away(
        switch_values(document),
        stabilisation=document.numerics.stabilisation,
        density_fit=fitted_density(document),
    )
    mismatched = [record for record in set_off if record in fixed]
    if not mismatched:
        return
    named = ", ".join(record.path for record in mismatched)
    held = ", ".join(f"{record.path}: {str(record.default).lower()}" for record in fixed)
    raise CaseValidationError(
        f"The continuation ladder ignores {named}. The ladder fixes the path. It "
        "does not read these keys from the case. It holds each of them at its validated default, "
        f"{held}, the flow on from stage 6. Set numerics.continuation: none to run a single "
        "solve with the switches as given. Or set the switches to match the ladder.",
        case_paths=("numerics.continuation", *(record.path for record in mismatched)),
        rule=("NUM-18",),
    )


def _admitting(predicate: Callable[[str], bool]) -> str:
    names = [name for name in MODELS.names() if predicate(name)]
    return ", ".join(names) or "no registered model"


def _honouring(switch: str, value: bool) -> str:
    return _admitting(lambda other: value in declaration(other).switches[switch])


def _accepting(coefficient: str) -> str:
    return _admitting(lambda other: coefficient in declaration(other).coefficients)


def _check_solid_permittivity_keys(document: CaseDocument) -> None:
    named = document.physics.solid_permittivities
    refusal = fluid_permittivity_refusal(named)
    if refusal is not None:
        raise CaseValidationError(refusal, case_paths=permittivity_paths(named))
    solids = sorted(SOLID_MATERIALS)
    for name in named:
        if name not in SOLID_MATERIALS:
            close = difflib.get_close_matches(name, solids, n=1)
            hint = f" A close name is {close[0]!r}." if close else ""
            raise CaseValidationError(
                f"physics.solid_permittivities names {name!r}. That name is not a material of "
                f"the vocabulary. The solids are {listed(solids)}.{hint}",
                case_paths=(f"physics.solid_permittivities.{name}",),
            )


def _conflict_message(
    conflict: Conflict, model: str, honoured: Mapping[str, tuple[bool, ...]]
) -> str:
    path = switch(conflict.switch).path
    other = switch(conflict.other).path
    why = conflict.why[0].upper() + conflict.why[1:]
    if conflict.kind == "excludes":
        off = PRIMITIVE_IONS if path == LOG_VARIABLES else f"set {path}: false"
        ways = (
            f"Set {other}: false, or {off}."
            if True in honoured[conflict.other]
            else f"physics.model {model!r} runs with {other}: false only. Set {other}: false."
        )
        return f"{path} is true, and so is {other}. {why}. {ways}"
    remedy = (
        f"Set {other}: true, or set {path}: false."
        if True in honoured[conflict.other]
        else f"physics.model {model!r} runs with {other}: false only. Set {path}: false."
    )
    return f"{path} is true, but {other} is false. {why}. {remedy}"


def _check_terms(document: CaseDocument) -> None:
    if document.physics.terms is None:
        return
    try:
        composed(document.physics.model, document.physics.terms)
    except InvalidValueError as error:
        raise CaseValidationError(
            str(error),
            case_paths=tuple(dict.fromkeys((*error.case_paths, "physics.model"))),
            rule=error.rule,
        ) from error


def _check_physics_switches(document: CaseDocument) -> None:
    physics = document.physics
    model = physics.model
    declared = declaration(model)
    values = switch_values(document)
    refused = conflicts(values)
    if refused:
        raise CaseValidationError(
            _conflict_message(refused[0], model, declared.switches),
            case_paths=(switch(refused[0].switch).path, switch(refused[0].other).path),
        )
    for record in SWITCHES:
        value = values[record.name]
        honoured = declared.switches[record.name]
        if value not in honoured:
            admitted = " or ".join(str(choice).lower() for choice in honoured)
            raise CaseValidationError(
                f"physics.model {model!r} accepts {record.path}: {admitted} only. "
                f"{record.path} must be {admitted}. The manifest records "
                f"{str(value).lower()} and the run does not apply it. Models that accept "
                f"{str(value).lower()}: {_honouring(record.name, value)}.",
                case_paths=("physics.model", record.path),
                rule=("PHY-21",),
            )
    transition = (document.charge or Charge()).dielectric_transition_nm
    if transition > 0.0 and "solid_fraction" not in declared.coefficients:
        raise CaseValidationError(
            f"physics.model {model!r} takes no material permittivity field. "
            f"charge.dielectric_transition_nm = {transition} nm derives a chi that stage 7 "
            "gates and the solve ignores, as it refuses inputs.eps_r. "
            "Set it to 0, or use a model that accepts it: "
            f"{_accepting('solid_fraction')}.",
            case_paths=("physics.model", "charge.dielectric_transition_nm"),
            rule=("PHY-24", "§5.4.3"),
        )
    if physics.solid_permittivities and not declared.solids:
        raise CaseValidationError(
            f"physics.model {model!r} has no solid materials. It works on a mesh with no solid "
            "domain. The manifest records physics.solid_permittivities and the "
            "run does not apply it. Remove it, or use a model that has solids: "
            f"{_admitting(lambda other: declaration(other).solids)}.",
            case_paths=("physics.model", "physics.solid_permittivities"),
            rule=("PHY-21",),
        )
    if document.inputs.mesh is None and not declared.solids:
        # Every region stages 5 and 6 build carries a membrane and a protein, so
        # the stage-6 gate would refuse this case -- after meshing it.
        raise CaseValidationError(
            f"physics.model {model!r} has no solid materials. It works on a mesh with no solid "
            "domain. Every mesh that stages 5 and 6 generate has a membrane and "
            "a protein. Supply inputs.mesh with no solid domain, or use a model that has "
            f"solids: {_admitting(lambda other: declaration(other).solids)}.",
            case_paths=("physics.model", "inputs.mesh"),
            rule=("PHY-21",),
        )
    wall_charge = document.boundary_conditions.wall_charge_C_m2
    if wall_charge != 0.0 and "surface_charge" not in declared.coefficients:
        raise CaseValidationError(
            f"physics.model {model!r} takes no surface charge. The manifest records "
            f"boundary_conditions.wall_charge_C_m2 = {wall_charge} and the run does not apply "
            "it. Set it to 0, or use a model that accepts it: "
            f"{_accepting('surface_charge')}.",
            case_paths=("physics.model", "boundary_conditions.wall_charge_C_m2"),
            rule=("PHY-09",),
        )
    if document.inputs.pqr is not None and "fixed_charge" not in declared.coefficients:
        raise CaseValidationError(
            f"physics.model {model!r} takes no fixed-charge source. The protonation of "
            "inputs.pqr makes a charge that stage 7 does not deposit. The solve does not read "
            "it. Remove inputs.pqr, or use a model that accepts it: "
            f"{_accepting('fixed_charge')}.",
            case_paths=("physics.model", "inputs.pqr"),
            rule=("WP28 D8",),
        )
    for supplied, coefficient, what in (
        ("charge", "fixed_charge", "a fixed-charge source"),
        ("eps_r", "solid_fraction", "a material permittivity field"),
    ):
        if getattr(document.inputs, supplied) is not None and coefficient not in (
            declared.coefficients
        ):
            raise CaseValidationError(
                f"physics.model {model!r} takes no {what}. Stage 7 gates inputs.{supplied} and "
                "the manifest records it, but the solve ignores it. "
                f"Remove inputs.{supplied}, or use a model that accepts it: "
                f"{_accepting(coefficient)}.",
                case_paths=("physics.model", f"inputs.{supplied}"),
                rule=("PHY-24",),
            )


def _check_unread(document: CaseDocument) -> None:
    model = declaration(document.physics.model)
    violations: list[tuple[str, object, object]] = []
    for ref in case_fields():
        path = ref.path
        if path in model.unread:
            has_default, default = schema_default(path)
            if not has_default:
                continue
            val = value_at(document, path)
            if val != default:
                violations.append((path, val, default))
    if not violations:
        return
    n = len(violations)
    model_name = document.physics.model
    if n == 1:
        header = (
            # PHY-21, §5.4.3
            f"physics.model '{model_name}' does not read 1 key that this case sets. The "
            "manifest records the key and the run does not apply it. "
            "Set the key to its default:"
        )
    else:
        header = (
            # PHY-21, §5.4.3
            f"physics.model '{model_name}' does not read {n} keys that this case sets. The "
            "manifest records each key and the run does not apply any of them. Set each key to "
            "its default:"
        )
    lines = [header]
    for path, val, default in violations:
        readers = [m for m in MODELS.names() if path not in declaration(m).unread]
        readers_str = ", ".join(sorted(readers)) or "no registered model"
        val_str = (
            "true"
            if val is True
            else ("false" if val is False else ("none" if val is None else str(val)))
        )
        def_str = (
            "true"
            if default is True
            else ("false" if default is False else ("none" if default is None else str(default)))
        )
        lines.append(f"  {path}: {val_str} (default {def_str}; read by {readers_str})")
    msg = "\n".join(lines)
    raise CaseValidationError(msg, case_paths=tuple(path for path, _, _ in violations))


def _check_correction_parts(document: CaseDocument) -> None:
    decl = declaration(document.physics.model)
    violations: list[tuple[PropertyKind, str, str]] = []
    props: tuple[PropertyKind, ...] = (
        "diffusivity",
        "mobility",
        "viscosity",
        "permittivity",
        "density",
    )
    for prop in props:
        spec = getattr(document.electrolyte.corrections, prop)
        for part in ("concentration", "wall"):
            path = f"electrolyte.corrections.{prop}.{part}"
            if path in decl.unread:
                continue
            is_active = getattr(spec, part)
            if is_active is False and not applies_part(spec.model, prop, part):
                violations.append((prop, part, spec.model))
    if not violations:
        return
    n = len(violations)
    header = (
        # PHY-22
        "electrolyte.corrections switches off 1 part that no correction model applies. The "
        "manifest records it as a deviation and the run does not apply it. Set it "
        "to its default, true:"
        if n == 1
        # PHY-22
        else (
            f"electrolyte.corrections switches off {n} parts that no correction model applies. "
            "The manifest records each as a deviation and the run does not apply any of them. Set "
            "each part to its default, true:"
        )
    )
    lines = [header]
    for prop, part, model in violations:
        lines.append(
            f"  electrolyte.corrections.{prop}.{part}: false ({prop} model '{model}' has no "
            f"{part} fit)"
        )
    raise CaseValidationError(
        "\n".join(lines),
        case_paths=tuple(f"electrolyte.corrections.{prop}.{part}" for prop, part, _ in violations),
    )


def _check_switch_partners(document: CaseDocument) -> None:
    decl = declaration(document.physics.model)
    corrections = document.electrolyte.corrections
    physics = document.physics
    lines: list[str] = []
    paths: list[str] = []

    density = corrections.density
    density_path = "electrolyte.corrections.density"
    # Read only where a switch asks: a model named by a path is found against the case's folder.
    constant_density = (
        (not physics.variable_density or physics.density_continuity)
        and f"{density_path}.concentration" not in decl.unread
        and not applies_any(
            density.model, "density", concentration=density.concentration, wall=density.wall
        )
    )
    if not physics.variable_density and constant_density:
        paths.append("physics.variable_density")
        lines.append(
            f"  physics.variable_density: false (density model '{density.model}' applies no "
            "fit that changes the density. The flow has a constant density)"
        )
    if physics.density_continuity and constant_density:
        paths.append("physics.density_continuity")
        lines.append(
            f"  physics.density_continuity: true (density model '{density.model}' applies no "
            "fit that changes the density. grad(rho) is zero, so the term is zero)"
        )

    permittivity = corrections.permittivity
    permittivity_path = "electrolyte.corrections.permittivity.concentration"
    # A solid fraction's step, (eps_p - eps_r,f) grad(chi), is a force with no fluid fit (PHY-23).
    # A derived chi reaches the electrolyte only where its half-width passes the exclusion shell,
    # which is not electrolyte: neither term is assembled in it.
    charge = document.charge or Charge()
    blended = document.inputs.eps_r is not None or (
        charge.dielectric_transition_nm / 2.0 > charge.exclusion_offset_nm
    )
    if (
        physics.dielectric_gradient_forces
        and not blended
        and permittivity_path not in decl.unread
        and not applies_any(
            permittivity.model,
            "permittivity",
            concentration=permittivity.concentration,
            wall=permittivity.wall,
        )
    ):
        paths.append("physics.dielectric_gradient_forces")
        lines.append(
            "  physics.dielectric_gradient_forces: true (permittivity model "
            f"'{permittivity.model}' applies neither a concentration nor a wall fit. grad(eps) "
            "is zero, so the force is zero)"
        )
    if lines:
        raise CaseValidationError(
            "A switch is set beside a leaf that leaves it nothing to switch. The manifest "
            "records it as a deviation and the run does not apply it. Set each switch "
            "to its default, or restore its partner:\n" + "\n".join(lines),
            case_paths=tuple(paths),
            rule=("PHY-22",),
        )
