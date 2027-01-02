"""The validated default configuration, and what it means to deviate from it."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Any, Literal, TypeAlias

from pydantic_core import to_jsonable_python

from nanopnp.core.errors import EXIT_UNEXPECTED, NanopnpError
from nanopnp.io.artefact import CASE_SCHEMA
from nanopnp.io.case import CaseDocument
from nanopnp.io.case_paths import UnknownCasePathError, read_default
from nanopnp.io.case_paths import value_at as case_value_at
from nanopnp.io.models import METADATA_KEYS, Kind, leaves, owner_of
from nanopnp.io.switches import SWITCHES, log_by_default
from nanopnp.io.unknowns import DENSITY_CONTINUITY, LOG_VARIABLES, Unknowns, document_unknowns

SwitchValue: TypeAlias = Any

SWITCH_PATHS: tuple[str, ...] = (
    "physics.model",
    "electrolyte.parameters",
    "electrolyte.driver",
    # A float, classified by hand: a second reservoir's salt is a step outside the validated model.
    "electrolyte.trans_concentration_M",
    "electrolyte.corrections.diffusivity.model",
    "electrolyte.corrections.diffusivity.concentration",
    "electrolyte.corrections.diffusivity.wall",
    "electrolyte.corrections.mobility.model",
    "electrolyte.corrections.mobility.concentration",
    "electrolyte.corrections.mobility.wall",
    "electrolyte.corrections.viscosity.model",
    "electrolyte.corrections.viscosity.concentration",
    "electrolyte.corrections.viscosity.wall",
    "electrolyte.corrections.permittivity.model",
    "electrolyte.corrections.permittivity.concentration",
    "electrolyte.corrections.permittivity.wall",
    "electrolyte.corrections.density.model",
    "electrolyte.corrections.density.concentration",
    "electrolyte.corrections.density.wall",
    "electrolyte.corrections.steric.model",
    *(record.path for record in SWITCHES),
    "boundary_conditions.walls.ion_flux",
    "boundary_conditions.walls.slip",
    # Floats, so the walk does not type them as switches; classified here by hand.
    "charge.exclusion_offset_nm",
    "charge.dielectric_transition_nm",
    # charge.ph is a condition of the experiment, as concentration_M is, and is not here.
    "charge.titration",
    "charge.forcefield",
    # w_i = 0.5 R_i: a float, classified by hand.
    "charge.smearing.sharpness",
    "numerics.stabilisation",
    "numerics.continuation",
    "numerics.nonlinear.strategy",
    "numerics.nonlinear.damping",
    "numerics.wall_distance.sources",
    # A float, classified by hand: below ~1 nm the wall functions no longer reach 1.
    "numerics.wall_distance.max_distance_nm",
    "numerics.linear.solver",
    "geometry.density.atoms",
    "geometry.contour.spline",
)

MODEL_SWITCH_PATHS: frozenset[str] = frozenset(
    {*(record.path for record in SWITCHES), "electrolyte.corrections.steric.model"}
)

CONFIGURATION_PATHS: dict[str, str] = {
    "boundary_conditions.ground": (
        "which electrode is grounded is the operating point, not a model switch; it is "
        "recorded in the resolved case rather than as a deviation"
    ),
    "numerics.mesh.backend": (
        "the mesher is stage 6's choice (FR-10), recorded in the Geometry and mesh group of "
        "the manifest (section 5.3.3); it changes the discretisation, not the model"
    ),
    "numerics.mesh.boundary_layer": (
        "as numerics.mesh.backend: a discretisation choice, recorded with the mesh"
    ),
    "numerics.mesh.wall_h_nm": (
        "a mesh size in nm, or 'auto'; a discretisation choice like the two above, and "
        "the only reason it reads as a switch at all is the 'auto' literal"
    ),
    "geometry.pore.shape": (
        "the idealised pore's shape is geometry the case declares (section 5.3.1 NOTE on "
        "geometry.pore); it is recorded with the region, not a model switch"
    ),
    "inputs.charge.deposit": (
        "how a fixed-charge field the case supplies is put on the mesh (section 5.3.1 NOTE on "
        "inputs.charge), by the projection a structure's charge takes; it is recorded with the "
        "charge's conservation, not a model switch"
    ),
    "inputs.charge.form.name": (
        "the analytic form of a fixed-charge field the case supplies (section 5.3.1 NOTE on "
        "inputs.charge); it is recorded with the charge, not a model switch"
    ),
    "inputs.charge.form.quantity": (
        "whether a fixed-charge field the case supplies is an areal or a volume density "
        "(section 5.3.1 NOTE on inputs.charge); it is recorded with the charge, not a model "
        "switch"
    ),
    "structure.symmetry.axis": (
        "how stage 1 finds the axis, not a model term: z is admitted only inside the 0.01 nm "
        "displacement budget from the detected axis (section 5.2 NOTE on stage 1)"
    ),
    "geometry.density.kernel": (
        "stage 2's kernel, which names its radius set; gaussian_vdw is the one kernel and "
        "is recorded with the density in the Geometry and mesh group (section 5.2 NOTE on "
        "stage 2), so it is geometry input rather than a model switch"
    ),
    "geometry.contour.smoothing": (
        "stage 4's contour conditioning, which moves the wall by a few hundredths of a nm and "
        "is gated with the loop; it is recorded with the contour in the Geometry and mesh "
        "group (section 5.3.1 NOTE on geometry.contour), so it is geometry input rather than "
        "a model switch"
    ),
    "charge.smearing.grid_spacing_nm": (
        "the export lattice's spacing, on which stage 7 sums the kernel and takes the deposit's "
        "integrals; a discretisation choice recorded with the artefact, as "
        "numerics.mesh.size_scale is, and refused above half the narrowest kernel width "
        "(section 5.3.1 NOTE on charge.smearing)"
    ),
    "charge.edits.0.state": (
        "a residue edit is a variant of the molecular model, recorded with its parent and its "
        "difference from it (section 5.3.3, charge group), and never listed as a deviation "
        "(section 8.2.31 AG11)"
    ),
    "geometry.analyte.shape": (
        "the analyte body of stage 5 (FR-21): a generated region refuses it, so nothing reads "
        "it, and a supplied mesh carries its analyte already"
    ),
}

_VALIDATED_DEFAULTS: dict[str, Any] = {
    "schema": CASE_SCHEMA,
    "name": "validated-default",
    # The operating point below is arbitrary and never read: a case document cannot be built
    # without one, and only the paths of SWITCH_PATHS are compared.
    "inputs": {"mesh": {"path": "supplied.msh", "format": "msh41"}},
    "electrolyte": {
        "species": [{"name": "Na+", "z": 1}, {"name": "Cl-", "z": -1}],
        "concentration_M": 1.0,
        "temperature_K": 298.15,
        "parameters": "willems2020_nacl",
        "driver": "average",
        "corrections": {
            "diffusivity": {"model": "willems2020_nacl", "concentration": True, "wall": True},
            "mobility": {"model": "willems2020_nacl", "concentration": True, "wall": True},
            "viscosity": {"model": "willems2020_nacl", "concentration": True, "wall": True},
            "permittivity": {"model": "willems2020_nacl", "concentration": True, "wall": True},
            "density": {"model": "willems2020_nacl", "concentration": True, "wall": True},
            "steric": {"model": "borukhov"},
        },
    },
    # At its defaults so geometry.density.atoms reads off this document, as without ``geometry:``.
    "geometry": {"density": {"atoms": "protonated"}},
    "boundary_conditions": {
        "bias_V": 0.1,
        "ground": "cis",
        "walls": {"ion_flux": "no_flux", "slip": "no_slip"},
    },
    # At its defaults so every switch path reads off this document, as without ``charge:``.
    "charge": {
        "titration": "propka",
        "forcefield": "CHARMM",
        "smearing": {"sharpness": 0.5},
        "exclusion_offset_nm": 0.0,
        "dielectric_transition_nm": 0.0,
    },
    "physics": {"model": "epnp-ns"},
    "numerics": {
        "elements": {"phi": "P2", "c": "P2", "u": "P2", "p": "P1"},
        "nonlinear": {"strategy": "newton", "damping": "residual"},
        "continuation": "default_ladder",
        "stabilisation": "none",
        "wall_distance": {"sources": "wall", "max_distance_nm": 3.0},
        "linear": {"solver": "umfpack"},
    },
}


def _write_switch_defaults(document: dict[str, Any]) -> None:
    for record in SWITCHES:
        *blocks, leaf = record.path.split(".")
        target = document
        for block in blocks:
            target = target.setdefault(block, {})
        # A default that follows a rule is no value of the document, which leaves the key unset.
        target[leaf] = None if record.by_rule else record.default


_write_switch_defaults(_VALIDATED_DEFAULTS)

VALIDATED_DEFAULT_CASE: CaseDocument = CaseDocument.model_validate(_VALIDATED_DEFAULTS)

VALIDATED_CORRECTIONS: Mapping[str, str] = {
    f"electrolyte.corrections.{name}.model": correction["model"]
    for name, correction in _VALIDATED_DEFAULTS["electrolyte"]["corrections"].items()
}
"""The model of each validated correction, by its case path; the schema's default is ``none``."""


@dataclass(frozen=True)
class Deviation:
    """One switch set away from the validated default."""

    path: str
    validated: SwitchValue
    value: SwitchValue

    def __str__(self) -> str:
        return f"{self.path}: {self.value!r}, validated default {self.validated!r}"

    def summary(self) -> dict[str, Any]:
        """Return the manifest's record of this deviation."""
        return {"path": self.path, "value": self.value, "validated_default": self.validated}


@dataclass(frozen=True)
class ContributedDeviation:
    """A deviation from the validated model that no case-file switch selects."""

    source: str
    description: str

    def __str__(self) -> str:
        return f"{self.source}: {self.description}"

    def summary(self) -> dict[str, Any]:
        """Return the manifest's record of this deviation."""
        return {"source": self.source, "description": self.description}


class UnknownSwitchPathError(NanopnpError):
    """A dotted path does not name a field of the case document.

    Exit 1: internal: the switch paths are a frozen enumeration checked by VER-24 in
    both directions, so an unknown one means the manifest code and the case schema have
    diverged in this build, not that the user asked for something impossible.
    """

    exit_code = EXIT_UNEXPECTED


def value_at(document: CaseDocument, path: str) -> SwitchValue:
    """Return the value a dotted path names in a case document."""
    try:
        return case_value_at(document, path)
    except UnknownCasePathError as error:
        raise UnknownSwitchPathError(
            error.message, case_paths=error.case_paths, file=error.file, rule=error.rule
        ) from None


def deviations(
    document: CaseDocument, *, unknowns: Unknowns | None = None
) -> tuple[Deviation, ...]:
    """Return every switch this case sets away from the validated default, sorted by path.

    Parameters
    ----------
    unknowns
        What the resolved case solves for; None reads it off the document alone.
    """
    solved = document_unknowns(document) if unknowns is None else unknowns
    found: list[Deviation] = []
    for path in SWITCH_PATHS:
        default = value_at(VALIDATED_DEFAULT_CASE, path)
        if _block_absent(document, path):
            continue
        value = value_at(document, path)
        if path == LOG_VARIABLES:
            default, value = solved.log_default, solved.log_variables
        elif path == DENSITY_CONTINUITY:
            default, value = solved.continuity_default, solved.density_continuity
        if default != value:
            found.append(Deviation(path=path, validated=default, value=value))
    return tuple(sorted(found, key=lambda deviation: deviation.path))


def _block_absent(document: CaseDocument, path: str) -> bool:
    components = path.split(".")
    return any(
        value_at(document, ".".join(components[:depth])) is None
        for depth in range(1, len(components))
    )


@dataclass(frozen=True)
class Change:
    """One value set away from its default, or one study override of a model's value.

    Parameters
    ----------
    kind
        ``value`` for a leaf away from its default, ``override`` for a study value over a model's.
    owner
        The model that owns the leaf, or ``study``.
    default
        The validated default for a switch, else the schema's; ``None`` where the leaf has none.
    model
        The model's value an override replaces; ``None`` for a value.
    """

    path: str
    kind: Literal["value", "override"]
    owner: Kind
    value: SwitchValue
    default: SwitchValue
    model: SwitchValue = None

    def summary(self) -> dict[str, Any]:
        """Return this change as plain data, for the workbench and ``--json``."""
        return {
            "path": self.path,
            "kind": self.kind,
            "owner": self.owner,
            "value": self.value,
            "default": self.default,
            "model": self.model,
        }


def _default_of(path: str, stated: Callable[[str], object]) -> tuple[bool, SwitchValue]:
    if path == LOG_VARIABLES:
        flow, mode = stated("physics.flow"), stated("numerics.stabilisation")
        return True, log_by_default(
            flow=flow is None or bool(flow), stabilisation="none" if mode is None else str(mode)
        )
    if path in SWITCH_PATHS and path != DENSITY_CONTINUITY:
        try:
            return True, to_jsonable_python(value_at(VALIDATED_DEFAULT_CASE, path))
        except UnknownSwitchPathError:
            pass
    try:
        has_default, default = read_default(path, stated)
    except UnknownCasePathError:
        return False, None
    return has_default, to_jsonable_python(default)


def _away(path: str, value: SwitchValue, stated: Callable[[str], object]) -> Change | None:
    has_default, default = _default_of(path, stated)
    if value is None or not has_default or default == value:
        return None
    return Change(path, "value", owner_of(path), value, default)


def mapping_changes(body: Mapping[str, Any]) -> tuple[Change, ...]:
    """Return each leaf of a case or model mapping that is away from its default, by path.

    The header and ``models:`` are a file's metadata, not values, and are never a change.
    """
    held = dict(leaves(body))
    found = (
        _away(path, value, held.get)
        for path, value in held.items()
        if path.split(".", 1)[0] not in METADATA_KEYS
    )
    return tuple(sorted((c for c in found if c is not None), key=lambda c: c.path))


def changes(document: CaseDocument) -> tuple[Change, ...]:
    """Return each leaf of ``document`` away from its default, and each study override, by path.

    A leaf that has no default is a change only where a study overrides it.
    """
    body = document.model_dump(by_alias=True, mode="json")
    held = dict(leaves(body))
    found = {c.path: c for c in mapping_changes(body)}
    record = document.models_record
    if record is not None:
        for path, (model, study) in record.overrides.items():
            _, default = _default_of(path, held.get)
            found[path] = Change(
                path, "override", owner_of(path), to_jsonable_python(study), default, model
            )
    return tuple(found[path] for path in sorted(found))
