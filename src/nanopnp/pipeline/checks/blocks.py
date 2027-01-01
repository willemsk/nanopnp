"""The checks of a case's pore, charge, smearing, profile and generation blocks."""

from __future__ import annotations

import math

from nanopnp.charge.edits import check_edits
from nanopnp.charge.fields import FIELD_FORMAT
from nanopnp.geometry.shapes import numbers_of
from nanopnp.io.case import (
    PQR_FORMAT,
    PROFILE_FORMAT,
    SUPPLIED_FIELDS,
    CaseDocument,
    CaseValidationError,
    Charge,
    Contour,
    Density,
    Membrane,
    Reservoir,
    Smearing,
    SuppliedArtefact,
    UnsupportedCaseSection,
    stored_artefact_refused,
)
from nanopnp.io.resolved import ResolvedCase, contour_spacing_nm
from nanopnp.physics.interface import LADDER_STRATEGY
from nanopnp.pipeline.checks.rest import _check_driver, _check_outputs, _check_strategy
from nanopnp.pipeline.checks.switches import (
    _check_correction_parts,
    _check_ladder_can_honour,
    _check_physics_switches,
    _check_solid_permittivity_keys,
    _check_switch_partners,
    _check_terms,
    _check_unread,
)
from nanopnp.pipeline.reservoirs import check_reversal

_SLIP = "boundary_conditions.walls.slip"

_ION_FLUX = "boundary_conditions.walls.ion_flux"

APPLIED_WALLS: dict[str, str] = {_SLIP: "no_slip", _ION_FLUX: "no_flux"}
"""The one value of each wall condition the release applies; require_runnable refuses the rest."""

PROFILE_KEYS: tuple[str, ...] = ("exclusion_offset_nm", "dielectric_transition_nm")

SMEARING_KEYS: tuple[str, ...] = ("sharpness", "grid_spacing_nm")

PROTONATION_KEYS: tuple[str, ...] = ("ph", "forcefield", "titration")


def require_runnable(document: CaseDocument) -> SuppliedArtefact | None:  # noqa: C901
    """Reject every section this release does not run; return the supplied mesh, if any."""
    _check_charge(document)
    for supplied in ("charge", "eps_r"):
        given: SuppliedArtefact | None = getattr(document.inputs, supplied)
        if given is not None and given.path is None and getattr(given, "form", None) is None:
            # Stage 7 reads a supplied field by path or a charge's form only; refused here so
            # that ``nanopnp validate case`` sees what ``run`` would.
            raise stored_artefact_refused(supplied)
    stored = document.inputs.mesh
    if stored is not None and stored.artefact is not None and (stored.format or stored.groups):
        raise CaseValidationError(
            "inputs.mesh.artefact names a stage-6 artefact that is in the store. That artefact "
            "has its own format and vocabulary mapping. Remove inputs.mesh.format and "
            "inputs.mesh.groups.",
            case_paths=("inputs.mesh.artefact", "inputs.mesh.format", "inputs.mesh.groups"),
        )
    for supplied, what in SUPPLIED_FIELDS.items():
        field: SuppliedArtefact | None = getattr(document.inputs, supplied)
        if field is None:
            continue
        if field.groups:
            raise CaseValidationError(
                f"inputs.{supplied}.groups is the vocabulary mapping of the mesh. It "
                f"means nothing for {what}. A header document names a field, and it holds the "
                "quantity and the units. "
                f"Remove inputs.{supplied}.groups.",
                case_paths=(f"inputs.{supplied}.groups",),
                rule=("IF-06", "§5.3.1"),
            )
        if field.format not in (None, FIELD_FORMAT):
            raise CaseValidationError(
                f"inputs.{supplied}.format is {field.format!r}. A header document names a "
                f"supplied field, so the format must be {FIELD_FORMAT!r}. The program reads the "
                "data format from the data.format key of the document. "
                f"Set inputs.{supplied}.format to {FIELD_FORMAT!r}.",
                case_paths=(f"inputs.{supplied}.format",),
                rule=("§5.3.1",),
            )
    if document.structure is not None and document.inputs.mesh is not None:
        raise CaseValidationError(
            f"The case {document.name!r} has a structure: section and supplies inputs.mesh. A "
            "stage whose output is supplied does not run. Nothing upstream of it runs. The "
            "structure is recorded as an input to a run that never read it. Remove one of them.",
            case_paths=("structure", "inputs.mesh"),
            rule=("§5.3.1",),
        )
    _check_pore(document)
    if document.geometry is not None and document.inputs.mesh is not None:
        raise CaseValidationError(
            f"The case {document.name!r} has a geometry: section and supplies inputs.mesh. A "
            "stage whose output is supplied does not run. Nothing upstream of it runs. The "
            "geometry is recorded as an input to a run that never read it. Remove one of them.",
            case_paths=("geometry", "inputs.mesh"),
            rule=("§5.3.1",),
        )
    _check_profile(document)
    if (
        document.inputs.mesh is None
        and document.structure is None
        and document.inputs.profile is None
        and (document.geometry is None or document.geometry.pore is None)
    ):
        raise CaseValidationError(
            f"The case {document.name!r} names no geometry. It supplies neither inputs.mesh nor "
            "inputs.profile. It declares no geometry.pore and has no structure: section. "
            "There is nothing to mesh and no mesh to solve on. "
            "Add one of them.",
            case_paths=("inputs.mesh", "inputs.profile", "geometry.pore", "structure"),
            rule=("§5.3.1",),
        )
    if document.inputs.mesh is None:
        _check_generation(document)
    mesh = document.inputs.mesh
    nonlinear = document.numerics.nonlinear
    if nonlinear.strategy != "newton":
        raise UnsupportedCaseSection(
            f"numerics.nonlinear.strategy {nonlinear.strategy!r} selects the hybrid segregated "
            "fallback. No release of SPECIFICATION.md schedules it. The monolithic "
            "damped Newton method solves every continuation step. Set strategy: newton.",
            case_paths=("numerics.nonlinear.strategy",),
            rule=("NUM-20", "NUM-16"),
        )
    if nonlinear.damping != "residual":
        raise UnsupportedCaseSection(
            f"numerics.nonlinear.damping {nonlinear.damping!r} selects the damped Newton method "
            "with l2 backtracking. No release of SPECIFICATION.md schedules it. The "
            "damping adapts on the reduction of the residual. The reference records "
            "its recovery rule. Set damping: residual.",
            case_paths=("numerics.nonlinear.damping",),
            rule=("NUM-20", "NUM-16"),
        )
    walls = document.boundary_conditions.walls
    if (walls.slip, walls.ion_flux) != (APPLIED_WALLS[_SLIP], APPLIED_WALLS[_ION_FLUX]):
        # Nothing downstream reads the wall values: the forms pose no-slip and
        # no-flux unconditionally, so any other value would be recorded in the
        # manifest without being applied (section 5.3.1 NOTE on walls).
        raise UnsupportedCaseSection(
            f"boundary_conditions.walls asks for slip: {walls.slip} and ion_flux: "
            f"{walls.ion_flux}. This release applies slip: no_slip and ion_flux: no_flux only. "
            "No release of SPECIFICATION.md schedules the others yet. Set slip: "
            "no_slip and ion_flux: no_flux.",
            case_paths=("boundary_conditions.walls.slip", "boundary_conditions.walls.ion_flux"),
            rule=("§3",),
        )
    # Read from the model's declaration, never from its name (section 5.4.3
    # NOTE): the switch check first, because a case the model cannot pose is a
    # more precise diagnostic than one about how to continue it.
    _check_solid_permittivity_keys(document)
    _check_terms(document)
    _check_physics_switches(document)
    _check_unread(document)
    _check_correction_parts(document)
    _check_switch_partners(document)
    _check_driver(document)
    _check_strategy(document)
    if document.numerics.continuation == LADDER_STRATEGY:
        _check_ladder_can_honour(document)
    _check_outputs(document)
    check_reversal(document)
    return mesh


def _check_pore(document: CaseDocument) -> None:
    geometry = document.geometry
    pore = geometry.pore if geometry is not None else None
    if pore is None:
        charge = document.boundary_conditions.wall_charge_C_m2
        if charge != 0.0:
            raise CaseValidationError(
                f"boundary_conditions.wall_charge_C_m2 is {charge} with no geometry.pore. It is "
                "the surface charge of the wall of an idealised pore. Nothing else has one. "
                "Remove it, or add geometry.pore.",
                case_paths=("boundary_conditions.wall_charge_C_m2", "geometry.pore"),
                rule=("§5.3.1",),
            )
        return
    for name, present in (
        ("structure:", document.structure is not None),
        ("inputs.profile", document.inputs.profile is not None),
        ("inputs.mesh", document.inputs.mesh is not None),
    ):
        if present:
            raise CaseValidationError(
                f"geometry.pore and {name} are both given. An idealised pore is the geometry. "
                f"{name} is a second geometry. Remove one of them.",
                case_paths=("geometry.pore", name.rstrip(":")),
                rule=("§5.3.1",),
            )
    assert geometry is not None
    numbers_of(pore)
    if pore.radius_nm is not None and pore.radius_nm >= geometry.reservoir.radius_nm:
        raise CaseValidationError(
            f"geometry.pore.radius_nm is {pore.radius_nm} nm. It is not below "
            f"geometry.reservoir.radius_nm {geometry.reservoir.radius_nm} nm. The lumen opens "
            f"into a larger reservoir. Set a pore radius below the reservoir radius.",
            case_paths=("geometry.pore.radius_nm", "geometry.reservoir.radius_nm"),
            rule=("§5.3.1",),
        )
    if "membrane" not in document.physics.solid_permittivities:
        raise CaseValidationError(
            "physics.solid_permittivities.membrane is not set. The solid around an idealised "
            "pore is the membrane domain. The program takes an unlisted solid as ion-free "
            "water. Set its relative permittivity.",
            case_paths=("physics.solid_permittivities.membrane",),
            rule=("§5.3.1",),
        )
    if geometry.membrane.centre_z_nm != 0.0:
        raise CaseValidationError(
            f"geometry.membrane.centre_z_nm is {geometry.membrane.centre_z_nm} with "
            "geometry.pore. It is a position in the frame of a structure. The pore sits at 0. "
            "Remove geometry.membrane.centre_z_nm.",
            case_paths=("geometry.membrane.centre_z_nm", "geometry.pore"),
            rule=("§5.3.1",),
        )
    for key, default in (("density", Density()), ("contour", Contour())):
        if getattr(geometry, key) != default:
            raise CaseValidationError(
                f"geometry.{key} is set beside geometry.pore. Stages 2 to 4 read it. An "
                f"idealised pore skips these stages. Remove it.",
                case_paths=(f"geometry.{key}", "geometry.pore"),
                rule=("§5.3.1",),
            )
    backend = document.numerics.mesh.backend
    if backend != "netgen":
        raise CaseValidationError(
            f"numerics.mesh.backend is {backend!r} beside geometry.pore. The size field of an "
            f"idealised pore works with netgen only. Set numerics.mesh.backend: netgen.",
            case_paths=("numerics.mesh.backend", "geometry.pore"),
            rule=("§5.3.1",),
        )
    for name, value in document.numerics.mesh.sizes.model_dump().items():
        if value is not None:
            raise CaseValidationError(
                f"numerics.mesh.sizes.{name} is {value} beside geometry.pore. An idealised pore "
                "is meshed at the global and wall sizes only. It has no such part, so the key "
                f"changes nothing. Remove it.",
                case_paths=(f"numerics.mesh.sizes.{name}", "geometry.pore"),
                rule=("§5.3.1",),
            )


def _check_charge(document: CaseDocument) -> None:
    pqr = document.inputs.pqr
    if pqr is not None:
        if pqr.path is None:
            raise CaseValidationError(
                "inputs.pqr: artefact: names a protonation artefact in the store. A structure: "
                "section reaches the artefact of the stage. A supplied PQR file is named by "
                "inputs.pqr.path. Set inputs.pqr.path instead.",
                case_paths=("inputs.pqr.artefact", "inputs.pqr.path"),
                rule=("§5.3.1",),
            )
        if pqr.groups:
            raise CaseValidationError(
                "inputs.pqr.groups is the vocabulary mapping of the mesh. It means "
                "nothing for a PQR file. Remove it.",
                case_paths=("inputs.pqr.groups",),
                rule=("IF-06", "§5.3.1"),
            )
        if pqr.format not in (None, PQR_FORMAT):
            raise CaseValidationError(
                f"inputs.pqr.format is {pqr.format!r}. A supplied PQR file of one frame, or of "
                f"one MODEL per frame, has the format {PQR_FORMAT!r}. Set inputs.pqr.format to "
                f"{PQR_FORMAT!r}.",
                case_paths=("inputs.pqr.format",),
                rule=("§5.3.1",),
            )
    charge = document.charge
    if charge is None:
        return
    check_edits(document, charge)
    defaults = Charge()
    _check_profile_keys(document, charge)
    _check_smearing(document, charge.smearing, defaults.smearing)
    if charge.titration == "none" and charge.ph != defaults.ph:
        raise CaseValidationError(
            f"charge.ph is {charge.ph} beside charge.titration: none. This setting runs PDB2PQR "
            "without a titration method, so the pH reaches no calculation. Remove charge.ph, "
            "or set charge.titration: propka.",
            case_paths=("charge.ph", "charge.titration"),
            rule=("§5.3.1",),
        )
    changed = [
        f"charge.{key}"
        for key in PROTONATION_KEYS
        if getattr(charge, key) != getattr(defaults, key)
    ]
    if not changed:
        return
    density = document.geometry.density if document.geometry is not None else Density()
    # Under the protonated density the stage runs for stage 2 even where the charge is supplied.
    feeds_density = document.structure is not None and density.atoms == "protonated"
    where = (
        "beside inputs.pqr. That input supplies the charges and radii that PDB2PQR computes "
        "otherwise"
        if pqr is not None
        else "beside inputs.charge with geometry.density.atoms: as_loaded. These leave nothing "
        "for the protonation to feed"
        if document.inputs.charge is not None and not feeds_density
        else "in a case with neither a structure: section nor inputs.pqr. There is nothing "
        "to protonate"
        if document.structure is None
        else None
    )
    if where is not None:
        raise CaseValidationError(
            f"{', '.join(changed)} {'is' if len(changed) == 1 else 'are'} set {where}. The "
            "protonation stage that the keys configure does not run, so the keys have no "
            "effect. Remove the keys.",
            case_paths=tuple(changed),
            rule=("§5.3.1",),
        )


def _check_profile_keys(document: CaseDocument, charge: Charge) -> None:
    changed = [f"charge.{key}" for key in PROFILE_KEYS if getattr(charge, key) != 0.0]
    if not changed:
        return
    named = f"{', '.join(changed)} {'is' if len(changed) == 1 else 'are'} set away from 0"
    if document.inputs.mesh is not None:
        raise CaseValidationError(
            f"{named} beside inputs.mesh. Both are built from the stage-4 profile. A supplied "
            "mesh has no profile, so the keys have no effect. Remove the keys.",
            case_paths=(*changed, "inputs.mesh"),
            rule=("§5.3.1",),
        )
    if document.structure is None and document.inputs.profile is None:
        raise CaseValidationError(
            f"{named} in a case with neither a structure: section nor inputs.profile. Both are "
            "built from the stage-4 profile. The case has no profile. Add a structure: section or "
            "inputs.profile, "
            "or remove the keys.",
            case_paths=(*changed, "structure", "inputs.profile"),
            rule=("§5.3.1",),
        )
    if charge.dielectric_transition_nm > 0.0 and document.inputs.eps_r is not None:
        raise CaseValidationError(
            f"charge.dielectric_transition_nm is {charge.dielectric_transition_nm} nm beside "
            "inputs.eps_r. Both supply the solid fraction chi, so the case names one quantity "
            "twice. Remove one of them.",
            case_paths=("charge.dielectric_transition_nm", "inputs.eps_r"),
            rule=("§5.3.1",),
        )
    h_c = contour_spacing_nm(document)
    delta = charge.dielectric_transition_nm
    if 0.0 < delta < h_c:
        raise CaseValidationError(
            f"charge.dielectric_transition_nm is {delta} nm, below "
            f"geometry.density.grid_spacing_nm = {h_c} nm. The transition is finer than the "
            "grid that places the contour. "
            f"Set it to {h_c} nm or more.",
            case_paths=("charge.dielectric_transition_nm", "geometry.density.grid_spacing_nm"),
            rule=("§4.4",),
        )


def check_exclusion_offset(resolved: ResolvedCase) -> None:
    """Refuse an ion-exclusion offset of at most twice the shell's resolution ``h_c``.

    Raises
    ------
    CaseValidationError
        Naming the offset, ``h_c`` and where ``h_c`` comes from: the density grid, or a supplied
        outline's recorded point spacing.
    """
    offset = resolved.exclusion_offset_nm
    h_c = resolved.shell_spacing_nm
    if not 0.0 < offset <= 2.0 * h_c:
        return
    recorded = resolved.outline_spacing_nm
    if recorded is None:
        source = f"geometry.density.grid_spacing_nm = {h_c} nm"
    else:
        assert resolved.profile is not None
        source = f"h_c = {h_c} nm, the point spacing that inputs.profile {resolved.profile.path} "
        if recorded == h_c:
            source += "records"
        else:
            # §8.2.42 AR6 for the coarsest, AR9 for the finest
            bound = "coarsest" if h_c < recorded else "finest"
            source += (
                f"records, {recorded:g} nm, held at the {bound} geometry.density.grid_spacing_nm"
            )
    raise CaseValidationError(
        _offset_refusal(offset, h_c, source), case_paths=("charge.exclusion_offset_nm",)
    )


def _offset_refusal(offset: float, h_c: float, source: str) -> str:
    return (
        # §5.2.1
        f"charge.exclusion_offset_nm is {offset} nm, at most twice {source}. The shell is a face "
        "of width a. The feature-size criterion admits nothing narrower than "
        f"2 h_c = {2.0 * h_c:g} nm. "
        f"Set it above {2.0 * h_c:g} nm."
    )


def _check_smearing(document: CaseDocument, smearing: Smearing, defaults: Smearing) -> None:
    if smearing.axis_cutoff_nm != defaults.axis_cutoff_nm:
        raise CaseValidationError(
            f"charge.smearing.axis_cutoff_nm is {smearing.axis_cutoff_nm}. The program refuses "
            f"every value other than its default {defaults.axis_cutoff_nm}, on every path. The "
            "deposited kernel is regular on the axis and takes no guard. A "
            "supplied field declares its own axis_cutoff_nm in its header document. The key "
            "changes nothing. Remove it.",
            case_paths=("charge.smearing.axis_cutoff_nm",),
            rule=("PHY-18", "§5.3.1"),
        )
    for key in SMEARING_KEYS:
        value = getattr(smearing, key)
        if not 0.0 < value < math.inf:
            raise CaseValidationError(
                f"charge.smearing.{key} is {value}. It must be finite and positive.",
                rule=("PHY-16",),
                case_paths=(f"charge.smearing.{key}",),
            )
    changed = [
        f"charge.smearing.{key}"
        for key in SMEARING_KEYS
        if getattr(smearing, key) != getattr(defaults, key)
    ]
    if not changed:
        return
    where = (
        "beside inputs.charge. That input supplies the field that stage 7 deposits otherwise"
        if document.inputs.charge is not None
        else "in a case with neither a structure: section nor inputs.pqr. There is nothing "
        "to deposit"
        if document.structure is None and document.inputs.pqr is None
        else None
    )
    if where is not None:
        other = "inputs.charge" if document.inputs.charge is not None else "structure:"
        raise CaseValidationError(
            f"{', '.join(changed)} {'is' if len(changed) == 1 else 'are'} set {where} "
            f"({other}). Stage 7 does not run the deposition that the keys configure, so the "
            "keys have no effect. Remove the keys.",
            case_paths=tuple(changed),
            rule=("§5.3.1",),
        )


def _check_profile(document: CaseDocument) -> None:
    profile = document.inputs.profile
    if profile is None:
        return
    if profile.path is None:
        raise CaseValidationError(
            "inputs.profile: artefact: names a profile in the store. A structure: section "
            "reaches the artefact of stage 4. A supplied profile is named by "
            "inputs.profile.path. Set inputs.profile.path instead.",
            case_paths=("inputs.profile.artefact", "inputs.profile.path"),
            rule=("§5.3.1",),
        )
    if profile.groups:
        raise CaseValidationError(
            "inputs.profile.groups is the vocabulary mapping of the mesh. It means "
            "nothing for a profile. Stage 5 names the one boundary of a profile itself. Remove it.",
            case_paths=("inputs.profile.groups",),
            rule=("IF-06", "§5.3.1"),
        )
    if profile.format not in (None, PROFILE_FORMAT):
        raise CaseValidationError(
            f"inputs.profile.format is {profile.format!r}. A supplied profile is a "
            f"nanopnp/profile/v0.5 document with the format {PROFILE_FORMAT!r}. Set "
            f"inputs.profile.format to {PROFILE_FORMAT!r}.",
            case_paths=("inputs.profile.format",),
            rule=("§5.3.1",),
        )
    geometry = document.geometry
    if geometry is None:
        return
    for key, default in (("density", Density()), ("contour", Contour())):
        if getattr(geometry, key) != default:
            raise CaseValidationError(
                f"geometry.{key} is set beside inputs.profile. Stages 2 to 4 read it. A "
                "supplied profile means that these stages do not run, so the key has no effect. "
                "Remove it.",
                case_paths=(f"geometry.{key}", "inputs.profile"),
                rule=("§5.3.1",),
            )


def _check_generation(document: CaseDocument) -> None:
    mesh = document.numerics.mesh
    if mesh.boundary_layer:
        raise UnsupportedCaseSection(
            "numerics.mesh.boundary_layer is true. A boundary layer comes after v1.0. "
            "The reference mesh used none. It used isotropic grading to the wall. Set it to false.",
            case_paths=("numerics.mesh.boundary_layer",),
            rule=("FR-11", "§5.2.2"),
        )
    geometry = document.geometry
    if geometry is not None and geometry.analyte is not None:
        raise UnsupportedCaseSection(
            f"geometry.analyte is a {geometry.analyte.shape}. An analyte in a generated region "
            "comes with v0.14. The benchmark geometries embed one. "
            "Remove geometry.analyte.",
            case_paths=("geometry.analyte",),
            rule=("FR-21", "PHY-11"),
        )
    membrane = geometry.membrane if geometry is not None else Membrane()
    reservoir = geometry.reservoir if geometry is not None else Reservoir()
    for key, value in (
        ("geometry.membrane.thickness_nm", membrane.thickness_nm),
        ("geometry.reservoir.radius_nm", reservoir.radius_nm),
    ):
        if not (math.isfinite(value) and value > 0.0):
            raise CaseValidationError(
                f"{key} is {value}. It is a length. It must be finite and positive.",
                case_paths=(key,),
                rule=("§5.3.1",),
            )
    if not math.isfinite(membrane.centre_z_nm):
        raise CaseValidationError(
            f"geometry.membrane.centre_z_nm is {membrane.centre_z_nm}. It must be a finite "
            "position along the axis in the frame of the structure.",
            case_paths=("geometry.membrane.centre_z_nm",),
        )
    if mesh.wall_h_nm != "auto" and not (math.isfinite(mesh.wall_h_nm) and mesh.wall_h_nm > 0.0):
        raise CaseValidationError(
            f"numerics.mesh.wall_h_nm is {mesh.wall_h_nm}. It must be `auto`, or an element "
            "size in nm that is finite and positive.",
            case_paths=("numerics.mesh.wall_h_nm",),
            rule=("§5.3.1",),
        )
    if mesh.wall_for_concentration_M is not None and mesh.wall_h_nm != "auto":
        raise CaseValidationError(
            f"numerics.mesh.wall_for_concentration_M is {mesh.wall_for_concentration_M} beside "
            f"numerics.mesh.wall_h_nm {mesh.wall_h_nm}. It sizes `auto`. The program uses an "
            "explicit size as written, so the key changes nothing. Remove it.",
            case_paths=("numerics.mesh.wall_for_concentration_M", "numerics.mesh.wall_h_nm"),
            rule=("§5.3.1",),
        )
