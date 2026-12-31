"""The resolved case: the objects a run is made of, as every stage reads them."""

from __future__ import annotations

from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass
from dataclasses import field as dataclass_field
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal

from nanopnp.core.extensions import Registration
from nanopnp.io.case import (
    CaseDocument,
    Contour,
    Density,
    Membrane,
    Pore,
    Reservoir,
    Smearing,
    Structure,
    SuppliedArtefact,
    SuppliedCharge,
)
from nanopnp.io.keying import unkeyed
from nanopnp.io.switches import SWITCHES
from nanopnp.io.unknowns import Unknowns

if TYPE_CHECKING:
    from nanopnp.materials.electrolyte import Electrolyte
    from nanopnp.numerics.newton import NewtonSettings
    from nanopnp.physics.interface import ModelDeclaration


SOLVE_IRRELEVANT_PROVENANCE = frozenset({"name", "outputs", "schema"})

SOLVE_ALGORITHM_REVISION = 3


@dataclass(frozen=True)
class ResolvedStructure:
    """The ``structure:`` block, with the refusals resolution can make before a file is read."""

    spec: Structure
    n: int
    chains: tuple[str, ...] | None
    groups: tuple[tuple[str, ...], ...] | None = None


@dataclass(frozen=True)
class ResolvedEdit:
    """One residue edit of the charge block, with its residue split into parts."""

    parent: str
    resid: int
    icode: str
    kind: Literal["state", "charge", "radius"]
    value: str | int | float


@dataclass(frozen=True)
class ResolvedProtonation:
    """What the protonation stage is configured with; defaults if there is no charge block."""

    ph: float = 7.5
    forcefield: str = "CHARMM"
    titration: str = "propka"
    edits: tuple[ResolvedEdit, ...] = ()


@dataclass(frozen=True)
class ResolvedCase:
    """A case document turned into the objects a run is made of."""

    document: CaseDocument
    electrolyte: Electrolyte
    concentration_M: float
    temperature_K: float
    bias_V: float
    ground: Literal["cis", "trans"]
    model: str
    model_options: Mapping[str, Any]
    newton: NewtonSettings
    linear_solver: str
    stabilisation: str
    continuation: str
    wall_distance_sources: str
    wall_distance_max_nm: float
    mesh: SuppliedArtefact | None
    charge: SuppliedCharge | None
    eps_r: SuppliedArtefact | None
    outputs: tuple[str, ...]
    declaration: ModelDeclaration
    essential_boundaries: Mapping[str, str]
    structure: ResolvedStructure | None = None
    density: Density | None = None
    contour: Contour | None = None
    profile: SuppliedArtefact | None = None
    membrane: Membrane | None = None
    reservoir: Reservoir | None = None
    pqr: SuppliedArtefact | None = None
    protonation: ResolvedProtonation = dataclass_field(default_factory=ResolvedProtonation)
    smearing: Smearing = dataclass_field(default_factory=Smearing)
    exclusion_offset_nm: float = 0.0
    dielectric_transition_nm: float = 0.0
    pore: Pore | None = None
    wall_charge_C_m2: float = 0.0
    trans_concentration_M: float | None = None
    correction_files: Mapping[str, Path] = dataclass_field(default_factory=dict)
    # Each file's sha256 as it was read, by its path: a later edit is another file.
    correction_digests: Mapping[str, str] = dataclass_field(default_factory=dict)
    # Each file's bytes as they were read, by its path: a run's folder keeps them.
    correction_contents: Mapping[str, bytes] = dataclass_field(default_factory=dict, repr=False)
    outline_spacing_nm: float | None = None
    outline_h_c_nm: float | None = None
    extensions: tuple[Registration, ...] = ()
    # The names of the terms left out whole because the model lacks a slot they add to.
    unfit_terms: tuple[str, ...] = ()
    unknowns: Unknowns = dataclass_field(default_factory=Unknowns)

    @property
    def contour_spacing_nm(self) -> float:
        """``h_c``: the density grid spacing, the contour's size target."""
        return contour_spacing_nm(self.document)

    @property
    def shell_spacing_nm(self) -> float:
        """``h_c`` of the ion-exclusion shell: a supplied outline's, else the density grid's.

        A supplied outline's is the point spacing its file records (``outline_spacing_nm``) held
        within the density grid's range; it is read at resolve only where the shell is on.
        """
        if self.outline_h_c_nm is not None:
            return self.outline_h_c_nm
        return self.contour_spacing_nm

    @property
    def reservoir_ratio(self) -> float | None:
        """``c_trans / c_cis``, trans's bulk in the scale's units; None for equal reservoirs."""
        if self.trans_concentration_M is None:
            return None
        return self.trans_concentration_M / self.concentration_M

    @property
    def derives_eps_r(self) -> bool:
        """Whether stage 7 derives ``chi`` from the stage-4 profile."""
        return self.dielectric_transition_nm > 0.0

    @property
    def protonates(self) -> bool:
        """Whether the protonation stage has a structure or PQR input and no charge input."""
        return (self.structure is not None or self.pqr is not None) and self.charge is None

    @property
    def density_protonated(self) -> bool:
        """Whether stage 2 smears the protonation artefact's atoms rather than stage 1's."""
        return self.density is not None and self.density.atoms == "protonated"

    @property
    def deposits_charge(self) -> bool:
        """Whether stage 7 deposits a charge from the protonation artefact."""
        return self.protonates and "fixed_charge" in self.declaration.coefficients

    @property
    def name(self) -> str:
        """The case name, which names the run directory in the store."""
        return self.document.name

    @property
    def generates_mesh(self) -> bool:
        """Whether stages 5 and 6 build this case's mesh: it supplies no ``inputs.mesh``."""
        return self.mesh is None

    @property
    def solve_provenance(self) -> dict[str, Any]:
        """Return the part of ``provenance`` that can change a converged field."""
        return {
            key: value
            for key, value in self.provenance.items()
            if key not in SOLVE_IRRELEVANT_PROVENANCE
        }

    @property
    def provenance(self) -> dict[str, Any]:
        """Return what the manifest must record about the resolved case."""
        left_out = unkeyed(self.document)
        options = dict(sorted(self.model_options.items()))
        if "terms" in options:
            options["terms"] = _without_unset_terms(options["terms"], left_out)
        recorded: dict[str, Any] = {
            "name": self.document.name,
            "schema": self.document.schema_id,
            "model": self.model,
            "model_options": options,
            "concentration_M": self.concentration_M,
            "temperature_K": self.temperature_K,
            "bias_V": self.bias_V,
            "ground": self.ground,
            "walls": self.document.boundary_conditions.walls.model_dump(),
            # Named here by identity, hashed in stage 8's artefact: as for the fields below, a
            # path in the key splits one calculation across two folders.
            "electrolyte": dict(self.electrolyte.identity),
            "newton": {
                "initial_damping": self.newton.initial_damping,
                "minimum_damping": self.newton.minimum_damping,
                "recovery_damping": self.newton.recovery_damping,
                "growth_factor": self.newton.growth_factor,
                "max_iterations": self.newton.max_iterations,
                "relative_tolerance": self.newton.relative_tolerance,
                "absolute_tolerance": self.newton.absolute_tolerance,
                "reference_norm": self.newton.reference_norm,
                "field_floor_ratio": self.newton.field_floor_ratio,
            },
            "algorithm_revision": SOLVE_ALGORITHM_REVISION,
            "linear_solver": self.linear_solver,
            "stabilisation": self.stabilisation,
            "continuation": self.continuation,
            "wall_distance": {
                "sources": self.wall_distance_sources,
                "max_distance_nm": self.wall_distance_max_nm,
            },
            # Named here, hashed in stage 7's artefact: a path in the key splits runs on a move.
            "fields": {
                "charge": self.charge is not None,
                "eps_r": self.eps_r is not None,
            },
            "outputs": list(self.outputs),
        }
        if "boundary_conditions.wall_charge_C_m2" not in left_out:
            recorded["wall_charge_C_m2"] = self.wall_charge_C_m2
        if "electrolyte.trans_concentration_M" not in left_out:
            recorded["trans_concentration_M"] = self.trans_concentration_M
        if self.unfit_terms:
            # A solve stored before such a term was left out whole assembled a part of it.
            recorded["unfit_terms"] = list(self.unfit_terms)
        if self.stabilisation == "willems2020" and options.get("density_continuity"):
            # A solve stored before grad-div penalised the density's transport left it out.
            recorded["grad_div"] = "whole residual"
        if self.extensions:
            # Only one in use is named: its digest keys what its edited code would not give.
            recorded["extensions"] = [each.summary() for each in self.extensions]
        return recorded


def _without_unset_terms(names: Sequence[str], unset: Collection[str]) -> list[str]:
    # A term whose switch is on by default and left out of the key is left out with it, so a
    # state solved before the term was one of its own keeps its key.
    implied = {
        name
        for record in SWITCHES
        if record.default and record.path in unset
        for name in record.terms
    }
    return [name for name in names if name not in implied]


def parse_chain_groups(chains: str) -> tuple[tuple[str, ...], ...] | None:
    """Return the groups ``source.chains`` lists, a lone chain a group of one; None for ``all``."""
    if chains.strip() == "all":
        return None
    return tuple(tuple(member.strip() for member in part.split("+")) for part in chains.split(","))


def parse_chains(chains: str) -> tuple[str, ...] | None:
    """Return the chain identifiers ``source.chains`` lists, or None for ``all``."""
    groups = parse_chain_groups(chains)
    if groups is None:
        return None
    return tuple(chain for group in groups for chain in group)


def contour_spacing_nm(document: CaseDocument) -> float:
    """Return ``h_c``, the density grid spacing the contour is placed on."""
    density = (
        document.geometry.density
        if document.geometry is not None and document.structure is not None
        else Density()
    )
    return density.grid_spacing_nm
