"""The ``nanopnp/case/v0.10`` case schema: its shape, its diagnostics, validating and writing."""

from __future__ import annotations

import difflib
import itertools
from collections.abc import Collection, Hashable, Mapping, Sequence
from pathlib import Path
from typing import TYPE_CHECKING, Annotated, Any, ClassVar, Literal, TypeAlias, get_args

import yaml
from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    Field,
    PrivateAttr,
    SerializerFunctionWrapHandler,
    ValidationError,
    model_serializer,
    model_validator,
)

from nanopnp.core import extensions
from nanopnp.core.errors import EXIT_CASE, NanopnpError, RuledValueError, rules_in
from nanopnp.core.paths import available_corrections, names_a_path
from nanopnp.io.artefact import CASE_SCHEMA
from nanopnp.io.expressions import NAME
from nanopnp.io.keying import KEYED_WHEN_SET

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from pydantic_core import ErrorDetails

    from nanopnp.io.models import ModelRecord, VariableRecord

SCHEMA: str = CASE_SCHEMA

RETIRED_SCHEMAS: tuple[str, ...] = ("nanopnp/case/v0.5",)
"""Schema identifiers a refusal names the migration for, not just the mismatch."""

EARLIER_SCHEMAS: tuple[str, ...] = ("nanopnp/case/v0.6", "nanopnp/case/v0.8")
"""Schema identifiers a document reads under as its upgrade to ``SCHEMA``, by :func:`upgraded`."""

# Under an earlier identifier the first term held the drift that the second holds now.
_NERNST_PLANCK, _MIGRATION = "Nernst\N{EN DASH}Planck", "Migration"


def current(declared: object) -> object:
    """Return ``SCHEMA`` for an earlier identifier that reads as its upgrade, else ``declared``."""
    return SCHEMA if declared in EARLIER_SCHEMAS else declared


def upgraded(
    body: Mapping[str, Any], *, earlier: Collection[str] = EARLIER_SCHEMAS, schema: str = SCHEMA
) -> dict[str, Any]:
    """Return a document under an ``earlier`` identifier as its upgrade to ``schema``.

    A list of terms that names the ion equation's term names its migration after it; any other
    document is returned as it is.
    """
    found = dict(body)
    if found.get("schema") not in earlier:
        return found
    found["schema"] = schema
    physics = found.get("physics")
    if not isinstance(physics, Mapping):
        return found
    terms = physics.get("terms")
    if isinstance(terms, list) and _NERNST_PLANCK in terms and _MIGRATION not in terms:
        at = terms.index(_NERNST_PLANCK) + 1
        found["physics"] = {**physics, "terms": [*terms[:at], _MIGRATION, *terms[at:]]}
    return found


FieldType: TypeAlias = Any


FieldValue: TypeAlias = Any


CORRECTION_PROPERTIES: tuple[str, ...] = (
    "diffusivity",
    "mobility",
    "viscosity",
    "permittivity",
    "density",
)


class CaseValidationError(NanopnpError):
    """A case document failed validation; the message names every offending key by dotted path.

    Where no ``rule`` is given, it is the clauses of the validators' refusals in ``errors``.
    """

    exit_code = EXIT_CASE

    def __init__(
        self,
        message: str,
        errors: ValidationError | None = None,
        *,
        case_paths: Sequence[str] = (),
        file: str | None = None,
        rule: Sequence[str] = (),
    ) -> None:
        found = rules_in(errors.errors()) if errors is not None else ()
        super().__init__(message, case_paths=case_paths, file=file, rule=rule or found)
        self.errors = errors


class UnsupportedCaseSection(NanopnpError):  # noqa: N818 - a release gap, not a failure
    """The case asks for a section this release does not run; the message names its release."""

    exit_code = EXIT_CASE


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class SuppliedArtefact(_Strict):
    """One upstream stage output supplied from outside the pipeline, by path or hash."""

    path: Path | None = None
    artefact: str | None = Field(default=None, pattern=r"^[0-9a-f]{64}$")
    format: str | None = None
    groups: dict[str, str] = Field(default_factory=dict)

    @model_validator(mode="after")
    def _exactly_one_source(self) -> SuppliedArtefact:
        if (self.path is None) == (self.artefact is None):
            raise ValueError(
                "A supplied artefact must name exactly one of path: (a file on disk) and "
                "artefact: (a content hash that is in the store)."
            )
        return self


FiniteNumber = Annotated[float, Field(allow_inf_nan=False)]


class ChargeForm(_Strict):
    """A fixed-charge field written in the case as a registered analytic form on a grid."""

    name: str = Field(
        description="Name of a registered analytic form, such as gaussian_ring or an installed one."
    )
    quantity: Literal["areal_charge_density", "volume_charge_density"] = Field(
        description="What the form holds, in SI units: C/m^2 for an areal density, C/m^3 else."
    )
    parameters: dict[str, FiniteNumber] = Field(
        default_factory=dict,
        description=(
            "Numeric parameters the form reads, by name. A charge parameter such as "
            "gaussian_ring's charge_e (in e) and q_net_e must have one sign."
        ),
    )
    origin_nm: tuple[FiniteNumber, FiniteNumber] = Field(
        description="Coordinates (r, z) of the first sample the form is evaluated at, in nm."
    )
    spacing_nm: tuple[FiniteNumber, FiniteNumber] = Field(
        description="Sample spacing (dr, dz) of the form's grid, in nm."
    )
    shape: tuple[int, int] = Field(description="Sample counts (n_r, n_z) of the form's grid.")
    q_net_e: float | None = Field(
        default=None,
        allow_inf_nan=False,
        description=(
            "Declared net charge in e, which the grid is checked against. Unset: the grid "
            "integral is used."
        ),
    )
    # PHY-18.
    axis_cutoff_nm: float | None = Field(
        default=None,
        ge=0.0,
        allow_inf_nan=False,
        description=(
            "Axis cutoff in nm: an areal charge density is set to zero for r below it. "
            "Unset: a field document's default."
        ),
    )


class SuppliedCharge(SuppliedArtefact):
    """A supplied fixed-charge field: a document by path, or a form written in the case."""

    form: Annotated[ChargeForm | None, KEYED_WHEN_SET] = Field(
        default=None,
        description="An analytic form written in the case; give exactly one of path and form.",
    )

    @model_validator(mode="after")
    def _exactly_one_source(self) -> SuppliedCharge:
        given = [key for key in ("path", "artefact", "form") if getattr(self, key) is not None]
        if len(given) != 1:
            raise ValueError(
                f"inputs.charge names {', '.join(given) or 'none'} of its sources. Name "
                "exactly one of path: (a field document on disk), artefact: (a content hash in "
                "the store) and form: (an analytic form in the case)."
            )
        if self.form is not None and (self.format is not None or self.groups):
            raise ValueError(
                "inputs.charge.form is written in the case and has no file, so it takes no "
                "format: and no groups:. Remove them."
            )
        return self


SUPPLIED_FIELDS: dict[str, str] = {
    "charge": "a fixed-charge field",
    "eps_r": "a dielectric field",
}


def stored_artefact_refused(key: str) -> UnsupportedCaseSection:
    """Return the refusal of a hash-named field under ``inputs.<key>``: charge or eps_r.

    A mesh is the exception: ``inputs.mesh.artefact`` names a stage-6 artefact in the store.
    """
    return UnsupportedCaseSection(
        f"inputs.{key}: artefact: names {SUPPLIED_FIELDS[key]} by its store hash. A "
        "supplied field is substituted by its path alone (FR-27). No release of "
        f"SPECIFICATION.md schedules the store form. Set inputs.{key}: path: instead.",
        case_paths=(f"inputs.{key}.artefact", f"inputs.{key}.path"),
    )


class Inputs(_Strict):
    """Supplied upstream artefacts, by the stage whose output each replaces."""

    mesh: SuppliedArtefact | None = None
    charge: SuppliedCharge | None = None
    eps_r: SuppliedArtefact | None = None
    profile: SuppliedArtefact | None = None
    pqr: SuppliedArtefact | None = None


class StructureSource(_Strict):
    """The structure file and the MDAnalysis selection naming the pore."""

    path: Path = Field(
        description=(
            "A PDB or mmCIF file, optionally gzipped (.pdb, .ent, .cif, .mmcif). MDAnalysis reads "
            "PDB and gemmi reads mmCIF. The file's +z SHALL point from the trans side to the cis "
            "side, and every selected atom SHALL carry its element in the file"
        )
    )
    # OPN-04.
    variant: str | None = Field(
        default=None,
        description=(
            "A label for the prepared structure. It is recorded in the manifest through "
            "the case and keys no stage: relabelling does not re-run anything"
        ),
    )
    # FR-03.
    chains: str = Field(
        default="all",
        description=(
            "`all`, or a comma-separated list of chain identifiers, or of groups of them joined "
            "by `+`, such as `A+B,C+D`, each group one repeating unit of the ring. A chain is its "
            "chain identifier, or its segment identifier where the chain column is blank. The "
            "selected chains, or groups, SHALL number the point group's n"
        ),
    )
    selection: str = Field(
        default="protein",
        description="An MDAnalysis selection applied to the file; alternate locations are refused",
    )


class Frames(_Strict):
    """Which trajectory frames enter the ensemble average."""

    last_ns: float | None = Field(
        default=None,
        description=(
            "Keep the frames within this many ns of the last, by the times the file records; "
            "refused beyond the recorded span plus one frame interval"
        ),
    )
    count: int | None = Field(
        default=None,
        description=(
            "Keep this many frames at the uniform stride floor(N/count), ending on the last "
            "frame of the window of N"
        ),
    )


class Ensemble(_Strict):
    """The trajectory and its frame selection."""

    # FR-01.
    trajectory: Path | None = Field(
        default=None,
        description=(
            "A DCD, XTC, TRR or NetCDF trajectory whose frames are the ensemble; without one, "
            "the models of the source file are. Every frame is superposed on the C-alpha of the "
            "earliest selected frame"
        ),
    )
    frames: Frames = Field(default_factory=Frames)


class Symmetry(_Strict):
    """The expected point group and how the axis is found."""

    # FR-03.
    point_group: str = Field(description="C<n> with n >= 1, e.g. C12 for ClyA")
    # FR-02, on auto's limit from the file's z.
    axis: Literal["auto", "z", "cavity"] = Field(
        default="auto",
        description=(
            "`auto`: under C2 and above, the Cn axis by superposing the ring of chains, or of "
            "chain groups, on its cyclic permutation, gated on the spacing, the rotation angle "
            "and a 10 degree limit from the file's z; under C1, the channel's axis. "
            "`cavity`: the channel's axis on any pore, the line through the widest enclosed "
            "space of each plane across it, with no rule matching the chains. `z`: the file's z "
            "axis through its origin, refused where it strays from the axis that applies by "
            "more than that axis's budget over the C-alpha extent"
        ),
    )


class Structure(_Strict):
    """Stage 1: structure ingestion and alignment."""

    source: StructureSource
    ensemble: Ensemble = Field(default_factory=Ensemble)
    symmetry: Symmetry


class Density(_Strict):
    """Stage 2: Gaussian smearing to a grid."""

    grid_spacing_nm: float = 0.05
    kernel: Literal["gaussian_vdw"] = "gaussian_vdw"
    sharpness: float = 0.93
    # Section 5.3.1's NOTE on geometry.density.
    atoms: Literal["protonated", "as_loaded"] = Field(
        default="protonated",
        description=(
            "`protonated`: smear the atoms of the protonation stage, hydrogens included, each "
            "with its CHARMM radius, so a protonation state moves the density, the contour and "
            "the mesh. `as_loaded`: smear the structure's atoms as stage 1 holds them, as the "
            "published reference did"
        ),
    )


class Contour(_Strict):
    """Stage 4: contour extraction and conditioning."""

    # Section 5.3.1's NOTE on geometry.contour.
    isolevel: float = Field(
        default=0.25,
        description=(
            "The density isolevel whose contour is the pore wall, finite and in (0, 1). The "
            "source work used 0.25 without a sensitivity study"
        ),
    )
    # Section 5.2.1.
    smoothing: Literal["taubin", "none"] = Field(
        default="taubin",
        description=(
            "`taubin`: resample at arc length h/2, then ten Taubin passes of lambda 0.5 and mu "
            "-0.53, which keep the enclosed area where Laplacian smoothing shrinks it. `none` "
            "skips both"
        ),
    )
    # Section 5.2.1's NOTE.
    simplify_tol_nm: float = Field(
        default=0.02,
        description=(
            "The Douglas-Peucker tolerance, finite, positive and below the density grid "
            "spacing h: a larger one discards resolved geometry and breaks the margin of the "
            "closing of radius 2h that the feature-size gate relies on"
        ),
    )


class Membrane(_Strict):
    """The bilayer, defined analytically; ``centre_z_nm`` is in the structure's frame."""

    thickness_nm: float = 2.8
    centre_z_nm: float = 0.0


class Reservoir(_Strict):
    """The reservoir half-disc."""

    radius_nm: float = 250.0


PoreNumber = FiniteNumber


class Pore(BaseModel):
    """An idealised pore declared in the case: its shape's name and the shape's numbers.

    ``radius_nm`` is the cylinder's number; a registered shape declares its own, each a finite
    number under its own key, which the case check holds against the shape's names.
    """

    model_config = ConfigDict(extra="allow", frozen=True)

    shape: str = Field(description="The pore shape: cylinder, or one an installed package adds.")
    radius_nm: float | None = Field(default=None, gt=0.0, allow_inf_nan=False)
    __pydantic_extra__: dict[str, PoreNumber] = Field(init=False)
    extra_value: ClassVar[FieldType] = PoreNumber

    @model_serializer(mode="wrap")
    def _without_an_unset_radius(self, handler: SerializerFunctionWrapHandler) -> FieldValue:
        # Another shape's dump holds its own keys alone, as its case file writes them.
        dumped = handler(self)
        if self.radius_nm is None and isinstance(dumped, dict):
            dumped.pop("radius_nm", None)
        return dumped

    @property
    def numbers(self) -> dict[str, float]:
        """Return every number the case gives the shape, ``radius_nm`` first where set."""
        given = {} if self.radius_nm is None else {"radius_nm": self.radius_nm}
        return {**given, **(self.model_extra or {})}


def extra_annotation(model: type[BaseModel]) -> FieldType | None:
    """Return the value type a block admits under a key it does not declare, or None."""
    # Read from ``extra_value``, not ``__pydantic_extra__``'s annotation: resolving that
    # compiles its text, and reading a case's expressions compiles nothing.
    if model.model_config.get("extra") != "allow":
        return None
    extra: FieldType | None = getattr(model, "extra_value", None)
    return extra


class Analyte(_Strict):
    """An axisymmetric analyte body in the pore."""

    shape: Literal["sphere", "prolate_spheroid", "oblate_spheroid"]
    a_nm: float
    b_nm: float | None = None
    z_nm: float = 0.0
    charge_e: float = 0.0


class Geometry(_Strict):
    """Stages 2-5: density, contour, membrane, reservoir and analyte."""

    density: Density = Field(default_factory=Density)
    contour: Contour = Field(default_factory=Contour)
    membrane: Membrane = Field(default_factory=Membrane)
    reservoir: Reservoir = Field(default_factory=Reservoir)
    analyte: Analyte | None = None
    pore: Pore | None = None


class Smearing(_Strict):
    """Stage 7: the kernel width and export lattice."""

    sharpness: float = 0.5
    grid_spacing_nm: float = 0.005
    axis_cutoff_nm: float = 0.01


class ChargeEdit(_Strict):
    """One edit of one residue, applied on every chain and frame."""

    residue: str = Field(
        pattern=r"^[A-Z]{3} -?\d{1,4}[A-Z]?$",
        description=(
            "The residue by parent name, number and optional insertion code, as 'ASP 21' or "
            "'HIS 292A'"
        ),
    )
    state: Literal["charged", "neutral"] | None = Field(
        default=None,
        description=(
            "Fixes the protonation state of an ASP, GLU or HIS whatever the pH would give; "
            "refused beside titration: none, off CHARMM and beside inputs.pqr"
        ),
    )
    charge_change_e: int | None = Field(
        default=None,
        description=(
            "A non-zero integer change of the residue's net charge, spread evenly over its "
            "titratable group's atoms; refused on a residue with no group"
        ),
    )
    radius_scale: float | None = Field(
        default=None,
        gt=0.0,
        allow_inf_nan=False,
        description="A positive factor on every atom radius of the residue, hydrogens included",
    )

    @property
    def kind(self) -> Literal["state", "charge", "radius"]:
        """Which of the three edits this is."""
        if self.state is not None:
            return "state"
        return "charge" if self.charge_change_e is not None else "radius"

    @property
    def value(self) -> str | int | float:
        """The value of the one edit set."""
        for given in (self.state, self.charge_change_e, self.radius_scale):
            if given is not None:
                return given
        raise ValueError("a charge edit sets one of its three kinds")  # pragma: no cover

    @property
    def residue_parts(self) -> tuple[str, int, str]:
        """The residue's parent name, number and insertion code (empty for none)."""
        name, number = self.residue.split(" ")
        icode = number[-1] if number[-1].isalpha() else ""
        return name, int(number[: len(number) - len(icode)]), icode

    @model_validator(mode="after")
    def _one_kind(self) -> ChargeEdit:
        given = [
            name
            for name in ("state", "charge_change_e", "radius_scale")
            if getattr(self, name) is not None
        ]
        if len(given) != 1:
            raise ValueError(
                f"The charge edit of {self.residue!r} sets {', '.join(given) or 'none'} of state, "
                "charge_change_e and radius_scale. It must set exactly one."
            )
        if self.charge_change_e == 0:
            raise ValueError(
                f"The charge edit of {self.residue!r} sets charge_change_e 0, which changes "
                "nothing. Set a value other than 0."
            )
        return self


class Charge(_Strict):
    """Stage 7: charge assembly; the offsets are switches whose validated default is 0."""

    # PHY-16 step 3.
    ph: float = Field(
        default=7.5,
        ge=0.0,
        le=14.0,
        allow_inf_nan=False,
        description=(
            "The pH PROPKA assigns protonation states at, in [0, 14]. A condition "
            "of the experiment, not a deviation; refused away from its default beside "
            "titration: none, where it reaches no calculation"
        ),
    )
    # Section 5.3.1's NOTE on the protonation keys.
    forcefield: Literal["CHARMM", "PEOEPB", "SWANSON"] = Field(
        default="CHARMM",
        description=(
            "The PDB2PQR force field, passed as both --ff and --ffout. AMBER, PARSE and TYL06 give "
            "charged atoms a zero radius and are refused"
        ),
    )
    titration: Literal["propka", "none"] = Field(
        default="propka",
        description=(
            "propka: PROPKA's states at charge.ph. none: every residue keeps the force field's "
            "standard state"
        ),
    )
    # Section 5.3.1's NOTE on charge.edits.
    edits: list[ChargeEdit] = Field(
        default_factory=list,
        description=(
            "Edits of single residues, saved as a variant of the molecular model beside its "
            "parent and never as a deviation"
        ),
    )
    smearing: Smearing = Field(default_factory=Smearing)
    # Section 5.2.1's NOTE on the ion-exclusion shell.
    exclusion_offset_nm: float = Field(
        default=0.0,
        ge=0.0,
        allow_inf_nan=False,
        description=(
            "The ion-exclusion shell's width a, in nm: stage 5 offsets the profile by a and "
            "meshes the shell as material exclusion, with wall on its outer surface. 0, the "
            "validated default, builds none; refused at or below twice the density grid spacing, "
            "and beside inputs.mesh"
        ),
    )
    # PHY-20's sharp split; section 4.4's NOTE on the derived solid fraction.
    dielectric_transition_nm: float = Field(
        default=0.0,
        ge=0.0,
        allow_inf_nan=False,
        description=(
            "The width delta, in nm, of the protein's dielectric transition to water: stage 7 "
            "derives chi from the profile as a C1 step of width delta. 0, the validated default, "
            "keeps the sharp split of the permittivity between protein and water; refused "
            "below the density grid spacing, beside inputs.eps_r and beside inputs.mesh"
        ),
    )


class Species(_Strict):
    """One solved ionic species, by the name the parameter file gives it."""

    name: str
    z: int


class CorrectionChoice(_Strict):
    """One property's correction: a registered model and its concentration and wall parts."""

    model: str = "none"
    concentration: bool = True
    wall: bool = True


class Steric(_Strict):
    """The size-modified flux and the diameters it is built on."""

    model: str = "none"
    a_ion_nm: float | None = None
    a_water_nm: float | None = None


class Corrections(_Strict):
    """The nine independently switchable corrections."""

    diffusivity: CorrectionChoice = Field(default_factory=CorrectionChoice)
    mobility: CorrectionChoice = Field(default_factory=CorrectionChoice)
    viscosity: CorrectionChoice = Field(default_factory=CorrectionChoice)
    permittivity: CorrectionChoice = Field(default_factory=CorrectionChoice)
    density: CorrectionChoice = Field(default_factory=CorrectionChoice)
    steric: Steric = Field(default_factory=Steric)


class Electrolyte(_Strict):
    """Stage 8: the electrolyte, its reference parameter file and its corrections."""

    species: list[Species]
    concentration_M: float
    # FR-48.
    trans_concentration_M: Annotated[float | None, KEYED_WHEN_SET] = Field(
        default=None,
        gt=0.0,
        allow_inf_nan=False,
        description=(
            "The trans reservoir's bulk concentration, in mol/L; none holds both reservoirs at "
            "concentration_M, which stays cis's."
        ),
    )
    temperature_K: float = 298.15
    parameters: str = "willems2020_nacl"
    driver: Literal["average", "ionic_strength"] = "average"
    corrections: Corrections = Field(default_factory=Corrections)


class Wall(_Strict):
    """The conditions applied on the pore and membrane walls."""

    ion_flux: Literal["no_flux", "prescribed"] = "no_flux"
    slip: Literal["no_slip", "navier", "free"] = "no_slip"


class BoundaryConditions(_Strict):
    """The applied bias, the grounded electrode and the wall conditions."""

    bias_V: float
    ground: Literal["cis", "trans"] = "cis"
    walls: Wall = Field(default_factory=Wall)
    wall_charge_C_m2: Annotated[float, KEYED_WHEN_SET] = Field(
        default=0.0,
        allow_inf_nan=False,
        description=(
            "The uniform surface charge density of an idealised pore's wall, in C/m^2; read "
            "only beside geometry.pore."
        ),
    )


def _names_are_names(names: dict[str, str]) -> dict[str, str]:
    # On the type, not the block: a model file's leaf is checked by its type alone.
    for key, value in names.items():
        for word in (key, value):
            if NAME.match(word) is None:
                raise ValueError(
                    f"names: {word!r} is no name. A name is a letter, then letters, digits "
                    "or underscores."
                )
    owners: dict[str, str] = {}
    for key, value in names.items():
        if value in owners:
            raise ValueError(
                f"names: {owners[value]!r} and {key!r} are both named {value!r}. Give each "
                "field a name of its own."
            )
        owners[value] = key
    return names


def _terms_named_once(terms: list[str] | None) -> list[str] | None:
    if terms is None:
        return None
    if not terms:
        raise RuledValueError(
            "physics.terms names no term. Name the model's terms, or remove the key.",
            case_paths=("physics.terms",),
            rule=("§5.3.1",),
        )
    repeated = [name for name in dict.fromkeys(terms) if terms.count(name) > 1]
    if repeated:
        raise RuledValueError(
            f"physics.terms names {', '.join(repeated)} more than once. Name each term once.",
            case_paths=("physics.terms",),
            rule=("§5.3.1",),
        )
    return terms


class Physics(_Strict):
    """The named physics model and its switches."""

    model: str = "epnp-ns"
    terms: Annotated[list[str] | None, KEYED_WHEN_SET, AfterValidator(_terms_named_once)] = Field(
        default=None,
        description=(
            "The model's terms, by the names the Equations screen shows: those of physics.model "
            "that the case keeps, and any single term that an installed package registers. None "
            "takes every term of physics.model. A list that names other terms than the model's "
            "own takes numerics.continuation: none."
        ),
    )
    flow: bool = True
    migration: Annotated[bool, KEYED_WHEN_SET] = Field(
        default=True,
        description=(
            "Keep the drift of each ion in the electric field in its flux: on by default and a "
            "deviation when off. The electrostatic models take it on alone, and the "
            "continuation ladder refuses it off."
        ),
    )
    variable_density: bool = True
    inertia: bool = True
    # PHY-07's density continuity; the ladder is NUM-18's.
    density_continuity: Annotated[bool, KEYED_WHEN_SET] = Field(
        default=False,
        description=(
            "Add the flow's density continuity, u . grad(rho), to its continuity row, so "
            "that it reads div(rho u) = 0: off by default and a deviation when on. It requires "
            "physics.flow and physics.variable_density, and the continuation ladder refuses it."
        ),
    )
    dielectric_gradient_forces: bool = False
    solid_permittivities: dict[str, Annotated[float, Field(gt=0.0, allow_inf_nan=False)]] = Field(
        default_factory=dict
    )
    names: Annotated[dict[str, str], AfterValidator(_names_are_names)] = Field(
        default_factory=dict,
        description=(
            "The model's names of its solved fields, from the library's name (phi, u, c_Na) to "
            "the model's; a formula reads each field by it, and no stage key reads it"
        ),
    )


class Elements(_Strict):
    """Element orders per field; an equal-order pair needs a stabilising flow mode."""

    phi: str = "P2"
    c: str = "P2"
    u: str = "P2"
    p: str = "P1"


# Section 5.2.2's table gives each default size.
class MeshSizes(_Strict):
    """The element sizes besides the global and the wall's, in nm; none takes the default."""

    protein_nm: float | None = Field(
        default=None,
        gt=0.0,
        allow_inf_nan=False,
        description="The pore domain's element size, in nm; none takes the default, 0.1.",
    )
    electrolyte_nm: float | None = Field(
        default=None,
        gt=0.0,
        allow_inf_nan=False,
        description="The reservoir domain's element size, in nm; none takes the default, 2.8.",
    )
    arc_nm: float | None = Field(
        default=None,
        gt=0.0,
        allow_inf_nan=False,
        description=(
            "The element size on the reservoir's outer boundary, in nm; none takes the "
            "default, 5 nm."
        ),
    )
    axis_in_pore_nm: float | None = Field(
        default=None,
        gt=0.0,
        allow_inf_nan=False,
        description=(
            "The element size on the axis inside the pore, in nm; none takes the default, 0.075 nm."
        ),
    )


class Mesh(_Strict):
    """Stage 6: the mesher and its size field."""

    # Section 5.5.
    backend: str = Field(
        default="netgen",
        description="The mesher backend, checked against the mesher registry.",
    )
    wall_h_nm: float | Literal["auto"] = "auto"
    wall_for_concentration_M: float | None = Field(
        default=None,
        gt=0.0,
        allow_inf_nan=False,
        description=(
            "The concentration, in mol/L, at whose Debye length `wall_h_nm: auto` is sized; "
            "none sizes it at the case's own."
        ),
    )
    # Section 5.2.2's table gives the default.
    maxh_nm: float | None = Field(
        default=None,
        gt=0.0,
        allow_inf_nan=False,
        description=(
            "The global element size of a generated mesh, in nm; none takes the default, 10 nm."
        ),
    )
    sizes: Annotated[MeshSizes, KEYED_WHEN_SET] = Field(default_factory=MeshSizes)
    size_scale: float = Field(default=1.0, gt=0.0, allow_inf_nan=False)
    boundary_layer: bool = False


class Nonlinear(_Strict):
    """The damped-Newton policy; the defaults are the reference settings."""

    strategy: Literal["newton", "hybrid"] = "newton"
    damping: Literal["residual", "backtracking"] = "residual"
    max_iter: int = Field(default=100, ge=1)
    rtol: float = Field(default=1.0e-6, gt=0.0, lt=1.0, allow_inf_nan=False)


class Linear(_Strict):
    """The direct linear solver."""

    # Section 5.5.
    solver: str = Field(
        default="umfpack",
        description="Direct linear solver, checked against the solver registry.",
    )


class WallDistance(_Strict):
    """The wall-distance field: its source boundaries, as a regular expression, and its cap."""

    sources: str = "wall"
    max_distance_nm: float = 3.0


class Numerics(_Strict):
    """Discretisation, meshing, continuation, stabilisation and the solvers."""

    elements: Elements = Field(default_factory=Elements)
    mesh: Mesh = Field(default_factory=Mesh)
    nonlinear: Nonlinear = Field(default_factory=Nonlinear)
    continuation: Literal["default_ladder", "none"] = "default_ladder"
    # Section 5.5.
    stabilisation: str = Field(
        default="none",
        description="Residual stabilisation mode, checked against the stabilisation registry.",
    )
    wall_distance: WallDistance = Field(default_factory=WallDistance)
    linear: Linear = Field(default_factory=Linear)
    # NUM-02; the ladder is NUM-18's.
    log_variables: Annotated[bool, KEYED_WHEN_SET] = Field(
        default=False,
        description=(
            "Solve for w_i = ln(c~_i) in place of each concentration: a numerical "
            "fallback, off by default and a deviation when on. It excludes "
            "physics.dielectric_gradient_forces, and the continuation ladder refuses it."
        ),
    )


def _installed(name: str, installed: Sequence[str]) -> bool:
    # A name ending in .yaml is a path; resolution finds the file against the case's directory.
    return names_a_path(name) or name in installed


def _extension_correction(name: str) -> bool:
    extensions.load()
    return extensions.used("correction_model", name) is not None


def _extension_corrections() -> list[str]:
    return sorted(
        each.name for each in extensions.registrations() if each.kind == "correction_model"
    )


class Models(_Strict):
    """The molecular, continuum and physics model files a study names; at least one."""

    molecular: Path | None = Field(
        default=None,
        description=(
            "A molecular-model file (schema nanopnp/molecular-model/v0.6): the structure, the "
            "protonation and the charge edits, read beside the file that names it"
        ),
    )
    continuum: Path | None = Field(
        default=None,
        description=(
            "A continuum-model file (schema nanopnp/continuum-model/v0.6): the geometry, the "
            "region's exclusion offset and the mesh, read beside the file that names it"
        ),
    )
    physics: Path | None = Field(
        default=None,
        description=(
            "A physics-model file (schema nanopnp/physics-model/v0.10): the equations and their "
            "switches, the electrolyte, the boundary conditions, the element orders, the "
            "stabilisation and the wall distance, read beside the file that names it"
        ),
    )

    @model_validator(mode="after")
    def _names_one(self) -> Models:
        if self.molecular is None and self.continuum is None and self.physics is None:
            raise ValueError(
                "The models: block names no model file. Name at least one of a molecular:, a "
                "continuum: and a physics: file."
            )
        return self


class CaseDocument(_Strict):
    """A validated case file (schema ``nanopnp/case/v0.10``)."""

    schema_id: str = Field(alias="schema")
    name: str
    inputs: Inputs = Field(default_factory=Inputs)
    structure: Structure | None = None
    geometry: Geometry | None = None
    charge: Charge | None = None
    electrolyte: Electrolyte
    boundary_conditions: BoundaryConditions
    physics: Physics = Field(default_factory=Physics)
    numerics: Numerics = Field(default_factory=Numerics)
    outputs: list[str] = Field(default_factory=lambda: ["current"])
    # Left out of every dump: a study is identified by the case it resolves to, so it shares that
    # case's keys and a case without models keeps every key.
    models: Models | None = Field(default=None, exclude=True)
    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True, title="Case")
    _models: ModelRecord | None = PrivateAttr(default=None)
    # Outside the dump, equality and every hash, as `models` is: a case is identified by the
    # numbers its variables resolve to, and the record keeps what was written.
    _variables: VariableRecord | None = PrivateAttr(default=None)

    @property
    def variables_record(self) -> VariableRecord | None:
        """The variables and expressions this document was resolved from; ``None`` for none."""
        return self._variables

    @property
    def models_record(self) -> ModelRecord | None:
        """The model files this document was resolved from; ``None`` for a case without models."""
        return self._models

    def __eq__(self, other: object) -> bool:
        """Compare the documents as dumped; ``models`` and the model record do not count."""
        if not isinstance(other, CaseDocument):
            return NotImplemented
        return self.model_dump() == other.model_dump()

    def __hash__(self) -> int:
        """Hash the document as dumped, so that documents that compare equal hash equal."""
        return hash(_frozen(self.model_dump()))

    @model_validator(mode="after")
    def _check_installed(self) -> CaseDocument:
        problems: list[str] = []
        installed = available_corrections()
        for name in CORRECTION_PROPERTIES:
            choice: CorrectionChoice = getattr(self.electrolyte.corrections, name)
            if (
                choice.model != "none"
                and not _installed(choice.model, installed)
                and not _extension_correction(choice.model)
            ):
                registered = _extension_corrections()
                problems.append(
                    f"electrolyte.corrections.{name}.model {choice.model!r} is not installed. "
                    f"The correction files are {', '.join(installed) or 'none'}."
                    + (
                        f" The installed extensions add {', '.join(registered)}."
                        if registered
                        else ""
                    )
                )
        if not _installed(self.electrolyte.parameters, installed):
            problems.append(
                f"electrolyte.parameters {self.electrolyte.parameters!r} is not installed. The "
                f"correction files are {', '.join(installed) or 'none'}."
            )
        if problems:
            raise ValueError(" ".join(problems))
        return self

    @model_validator(mode="after")
    def _check_supplied(self) -> CaseDocument:
        problems: list[str] = []
        for chain in SUPPLY_CHAINS:
            given = [name for name in chain if getattr(self.inputs, name) is not None]
            for upstream, downstream in itertools.pairwise(given):
                problems.append(
                    f"inputs.{upstream} and inputs.{downstream} are both supplied, but "
                    f"{downstream} is downstream of {upstream} on one chain "
                    f"({' -> '.join(chain)}). inputs.{upstream} is recorded as an input "
                    "to a run that never read it. Supply one of them."
                )
        if self.inputs.mesh is not None:
            defaults = Mesh()
            for key in Mesh.model_fields:
                value = getattr(self.numerics.mesh, key)
                if value == getattr(defaults, key):
                    continue
                named = (
                    {
                        f"numerics.mesh.sizes.{part}": size
                        for part, size in value.model_dump().items()
                        if size is not None
                    }
                    if isinstance(value, MeshSizes)
                    else {f"numerics.mesh.{key}": value}
                )
                problems.extend(
                    f"{path} is {typed!r} beside inputs.mesh. It configures the mesher, and a "
                    "supplied mesh is not meshed, so it has no effect. Remove it or remove "
                    "inputs.mesh."
                    for path, typed in named.items()
                )
        if problems:
            raise ValueError(" ".join(problems))
        return self


SUPPLY_CHAINS: tuple[tuple[str, ...], ...] = (("profile", "mesh"), ("pqr", "charge"))


PQR_FORMAT = "pqr"


PROFILE_FORMAT = "profile1"


def _model_of(annotation: object) -> type[BaseModel] | None:
    if isinstance(annotation, type) and issubclass(annotation, BaseModel):
        return annotation
    for argument in get_args(annotation):
        found = _model_of(argument)
        if found is not None:
            return found
    return None


def _owner_of(loc: Sequence[str | int]) -> type[BaseModel]:
    owner: type[BaseModel] = CaseDocument
    for key in loc[:-1]:
        if isinstance(key, int):
            continue
        field = owner.model_fields.get(key)
        if field is None:
            break
        nested = _model_of(field.annotation)
        if nested is None:
            break
        owner = nested
    return owner


def _keys_of(model: type[BaseModel]) -> list[str]:
    return sorted(field.alias or name for name, field in model.model_fields.items())


# What the schema asks of a value, by pydantic's error type: the bound's key and the relation.
_ASKS = {
    "greater_than": ("gt", ">"),
    "greater_than_equal": ("ge", "≥"),
    "less_than": ("lt", "<"),
    "less_than_equal": ("le", "≤"),
    "multiple_of": ("multiple_of", "is a multiple of"),
    "literal_error": ("expected", "is one of"),
    "enum": ("expected", "is one of"),
}
_KINDS = {
    "float_parsing": "Value is a number",
    "float_type": "Value is a number",
    "int_parsing": "Value is a whole number",
    "int_type": "Value is a whole number",
    "int_from_float": "Value is a whole number",
    "bool_parsing": "Value is on or off",
    "bool_type": "Value is on or off",
    "string_type": "Value is text",
    "finite_number": "Value is a finite number",
}

_VALUE_ERROR = "Value error, "


def asked(problem: ErrorDetails) -> str | None:
    """Return what the schema asks of a value it refused, as ``Value > 0``, or None."""
    kind = problem["type"]
    context = problem.get("ctx") or {}
    if kind in _ASKS and _ASKS[kind][0] in context:
        key, relation = _ASKS[kind]
        bound = context[key]
        number = isinstance(bound, int | float) and not isinstance(bound, bool)
        shown = f"{bound:.12g}" if number else str(bound).replace("'", "")
        return f"Value {relation} {shown}"
    return _KINDS.get(kind)


def said(problem: ErrorDetails) -> str:
    """Return a refused value's problem as a sentence: what the schema asks, else its message."""
    found = asked(problem) or str(problem["msg"]).removeprefix(_VALUE_ERROR)
    words = found.rstrip()
    return words if words.endswith((".", "?", "!")) else f"{words}."


def _problem_lines(error: ValidationError) -> list[str]:
    problems = error.errors()
    count = len(problems)
    lines = [f"{count} problem{'' if count == 1 else 's'} in the case document"]
    for problem in problems:
        loc = problem["loc"]
        dotted = ".".join(str(part) for part in loc) if loc else "<document>"
        if problem["type"] == "extra_forbidden":
            accepted = _keys_of(_owner_of(loc))
            close = difflib.get_close_matches(str(loc[-1]), accepted, n=1)
            hint = (
                f"A close name is {close[0]!r}."
                if close
                else f"This block accepts {', '.join(accepted)}."
            )
            lines.append(f"  {dotted}: unknown key. {hint}")
        else:
            lines.append(f"  {dotted}: {said(problem)}")
    return lines


def render_problems(source: str, error: ValidationError) -> str:
    """Render a pydantic error as one ``<dotted.path>: <what>`` line per problem."""
    first, *rest = _problem_lines(error)
    return "\n".join([f"{source}: {first}", *rest])


def case_refusal(source: str, error: ValidationError) -> CaseValidationError:
    """Return the refusal of a document whose validation raised ``error``, at its locations."""
    paths = dict.fromkeys(
        ".".join(str(part) for part in problem["loc"])
        for problem in error.errors()
        if problem["loc"]
    )
    return CaseValidationError(
        "\n".join(_problem_lines(error)), error, case_paths=tuple(paths), file=source
    )


def validate_mapping(
    raw: object, source: str, model: type[CaseDocument] = CaseDocument
) -> CaseDocument:
    """Validate a parsed case mapping against the schema, the `models:` key included."""
    if not isinstance(raw, Mapping):
        raise CaseValidationError(
            f"A case file must be a YAML mapping. It is a {type(raw).__name__}.", file=source
        )
    document = upgraded(raw)
    declared = document.get("schema")
    if declared in RETIRED_SCHEMAS:
        raise CaseValidationError(
            f"The schema {declared!r} is retired. Declare {SCHEMA!r}. A case with "
            "structure: that keeps its geometry must add geometry.density.atoms: as_loaded.",
            case_paths=("schema", "geometry.density.atoms"),
            file=source,
        )
    if declared != SCHEMA:
        raise CaseValidationError(
            f"The schema must be {SCHEMA!r}. It is {declared!r}.",
            case_paths=("schema",),
            file=source,
        )
    try:
        return model.model_validate(document)
    except ValidationError as error:
        raise case_refusal(source, error) from error


def dump_case(document: CaseDocument, path: str | Path) -> Path:
    """Write a validated case document back to YAML and return the path written."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(dumps_case(document), encoding="utf-8")
    return target


def dumps_case(document: CaseDocument, *, set_only: bool = False) -> str:
    """Return a validated case document as YAML text, under the aliases a case file writes.

    A case that defines variables or expressions writes them as written, beside the numbers.
    With ``set_only``, a value that no file set, a default or an unset value, is left out.
    """
    payload = document.model_dump(by_alias=True, mode="json", exclude_unset=set_only)
    record = document.variables_record
    if record is not None:
        payload = record.written(payload)
    return str(yaml.safe_dump(payload, sort_keys=False))


def _frozen(value: object) -> Hashable:
    if isinstance(value, dict):
        return frozenset((key, _frozen(item)) for key, item in value.items())
    if isinstance(value, list | tuple):
        return tuple(_frozen(item) for item in value)
    return value
