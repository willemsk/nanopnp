"""The sections of a case that say what is built: structure, geometry and charge."""

from __future__ import annotations

from pathlib import Path
from typing import Annotated, Any, ClassVar, Literal, TypeAlias

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    SerializerFunctionWrapHandler,
    model_serializer,
    model_validator,
)

from nanopnp.core.errors import EXIT_CASE, NanopnpError
from nanopnp.io.keying import KEYED_WHEN_SET

FieldType: TypeAlias = Any

FieldValue: TypeAlias = Any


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
    deposit: Annotated[bool, KEYED_WHEN_SET] = Field(
        default=False,
        description=(
            "Hand each grid point's charge whole to the mesh cell that holds it, as a structure's "
            "own charge is. The mesh then keeps the charge of a map finer than its cells, which "
            "is refused where the map is sampled. The header's axis_cutoff_nm does not apply."
        ),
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
    # Section 5.2.1, step 7. Off, it enters no hash, so a case from before the key keeps its own.
    spline: Annotated[bool, KEYED_WHEN_SET] = Field(
        default=False,
        description=(
            "`true`: draw a closed cubic spline through the smoothed points and sample it evenly "
            "at 1.25 h, in place of the simplification, for an outline without the corners that "
            "the simplification leaves. It needs `smoothing: taubin` and the default "
            "`simplify_tol_nm`, which it does not read"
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
