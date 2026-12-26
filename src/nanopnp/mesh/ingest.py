"""Stage 6 of section 5.2: reading a supplied mesh, tagging it, gating it (IF-06, QR-12)."""

from __future__ import annotations

import logging
from collections.abc import Hashable, Iterable, Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.core.errors import (
    EXIT_GATE,
    InvalidValueError,
    MissingFileError,
    NanopnpError,
    UnknownNameError,
    listed,
)
from nanopnp.core.hashing import file_hash
from nanopnp.io.case import SuppliedArtefact
from nanopnp.io.defaults import ContributedDeviation
from nanopnp.io.vocabulary import (
    POTENTIAL,
    VELOCITY,
    VELOCITY_AXIS,
)
from nanopnp.mesh.adapter import SAVE_GROUPED, UNGROUPED, MeshData, detect_format, read
from nanopnp.mesh.primitives import (
    ELECTROLYTE_DOMAINS,
    PERMITTIVITY_EXEMPT,
)
from nanopnp.mesh.quality import QualityReport, check_quality, check_radii

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.core.typing import Mesh
    from nanopnp.io.artefact import Artefact
    from nanopnp.io.resolved import ResolvedCase

logger = logging.getLogger(__name__)

MATERIAL_VOCABULARY: tuple[str, ...] = (
    "analyte",
    "cis",
    "electrolyte",
    "exclusion",
    "membrane",
    "protein",
    "trans",
)
"""Domain names the solver speaks (section 5.3.1).

``protein`` is the pore's dielectric body (section 2.2): a solid Poisson is
solved on and Nernst-Planck and the flow are not. ``cis`` and ``trans`` are
domains *and* boundaries, in two separate namespaces, exactly as
:mod:`nanopnp.mesh.primitives` already names them.

``exclusion`` is the ion-exclusion shell of FR-15, and it is a *configuration* of
the machinery the other names already use rather than a third kind of domain: a
solid for Nernst-Planck and for the flow, so the no-slip surface sits at the
outer edge of the shell — the conventional hydrodynamic shear plane — and
ion-free water, ``eps_r,f^0``, for Poisson, which is what
:meth:`nanopnp.physics.coupled_model.CoupledModel.permittivity` gives every material off
the fluid with no entry of its own. It is therefore exempt from
:func:`check_solid_permittivities`, and its presence is a deviation from the
validated model: ePNP-NS has no explicit Stern layer (section 5.3.1 NOTE).
"""

BOUNDARY_VOCABULARY: tuple[str, ...] = (
    "analyte",
    "axis",
    "cis",
    "interface",
    "membrane",
    "membrane_outer",
    "trans",
    "wall",
)
"""Boundary-group names the solver speaks (section 5.3.1).

``interface`` is any interior seam nothing selects on. Fragmenting a region
produces one wherever two domains meet without a physical boundary between
them: the two pore-mouth interfaces of
:func:`~nanopnp.mesh.primitives.mesh_cylinder_pore`, which OCC leaves at
NGSolve's ``default`` and which separate fluid from fluid, and the
protein-to-membrane seam of :mod:`nanopnp.mesh.reference`, which separates one
solid from another. It is in the vocabulary because every group must be claimed
by a name, and calling an interior seam ``wall`` would put it in the PHY-02
distance source set and impose no-slip across the middle of the electrolyte.
"""

SEAMS: frozenset[str] = frozenset({"interface", "membrane_outer"})
"""The boundary names no condition is set on, so no edge that bounds a fluid carries one (NUM-06).

``interface`` lies inside the fluid or between two solids, and ``membrane_outer``
is the membrane's own rim.
"""

VOCABULARY: frozenset[str] = frozenset(MATERIAL_VOCABULARY) | frozenset(BOUNDARY_VOCABULARY)
"""Every name the mapping may produce, across both namespaces."""

FLUID_MATERIALS: frozenset[str] = frozenset(ELECTROLYTE_DOMAINS.split("|"))
"""The domains Nernst-Planck and the flow are solved on (PHY-03).

Split from the regular expression rather than written out, so that widening the
fluid set is one edit in :mod:`nanopnp.mesh.primitives` and not two that can
drift apart.
"""

SOLID_MATERIALS: frozenset[str] = frozenset(MATERIAL_VOCABULARY) - FLUID_MATERIALS
"""The domains Poisson alone is solved on (PHY-03).

Each needs a ``physics.solid_permittivities`` entry except the members of
:data:`~nanopnp.mesh.primitives.PERMITTIVITY_EXEMPT`, which take the fluid's
``eps_r`` deliberately; :func:`check_solid_permittivities` is where that
distinction is enforced.
"""


# Characters a flat name alternation cannot contain; see :func:`_options`.
_METACHARACTERS: frozenset[str] = frozenset(".*+?[](){}^$\\")


class MeshVocabularyError(NanopnpError):
    """A supplied mesh's groups and the names this run selects on do not line up."""

    exit_code = EXIT_GATE


@dataclass(frozen=True)
class Requirement:
    """One name selection the run makes, and the names that would satisfy it."""

    purpose: str
    pattern: str
    options: tuple[str, ...]

    def satisfied_by(self, names: frozenset[str]) -> bool:
        """Return whether any of :attr:`options` is among ``names``."""
        return bool(set(self.options) & names)


@dataclass(frozen=True)
class RequiredNames:
    """Every name selection the run makes, split by namespace."""

    materials: tuple[Requirement, ...]
    boundaries: tuple[Requirement, ...]

    @property
    def names(self) -> frozenset[str]:
        """Every name any requirement mentions, in either namespace."""
        return frozenset(
            option
            for requirement in (*self.materials, *self.boundaries)
            for option in requirement.options
        )

    def unsatisfied(
        self, materials: frozenset[str], boundaries: frozenset[str]
    ) -> tuple[Requirement, ...]:
        """Return the requirements that neither name table supplies."""
        return tuple(
            [
                requirement
                for requirement in self.materials
                if not requirement.satisfied_by(materials)
            ]
            + [
                requirement
                for requirement in self.boundaries
                if not requirement.satisfied_by(boundaries)
            ]
        )


def _options(pattern: str) -> tuple[str, ...]:
    parts = tuple(part.strip() for part in pattern.split("|"))
    if not parts or any(not part or set(part) & _METACHARACTERS for part in parts):
        raise MeshVocabularyError(
            f"{pattern!r} is not a flat alternation of boundary or material names. The ingestion "
            "gate can tell which names a run selects on only when the pattern is one."
        )
    return parts


# What the diagnostic says each essential set is for, keyed by field (the models' vocabulary),
# not by model; a key missing here, such as a species' concentration, is described generically.
_ESSENTIAL_PURPOSES: dict[str, str] = {
    # PHY-09
    POTENTIAL: "the essential potential",
    # NUM-06
    VELOCITY: "no-slip",
    # NUM-06
    VELOCITY_AXIS: "the axis, carrying u_r = 0 and nothing else",
}


def required_names(resolved: ResolvedCase) -> RequiredNames:
    """Return every name selection ``resolved`` makes on its mesh."""
    materials = (
        Requirement(
            # PHY-03
            purpose="the fluid domains Nernst-Planck and the flow are solved on",
            pattern=ELECTROLYTE_DOMAINS,
            options=_options(ELECTROLYTE_DOMAINS),
        ),
    )

    # Read off the built model, not its name (section 5.4.3 NOTE); the potential only where
    # the model reports it.
    essential = dict(resolved.essential_boundaries)
    potential = essential.pop(POTENTIAL, None)
    boundaries: list[Requirement] = []
    if potential is not None:
        boundaries.append(
            Requirement(
                purpose=_ESSENTIAL_PURPOSES[POTENTIAL],
                pattern=potential,
                options=_options(potential),
            )
        )
    # The bias is applied between two named electrodes, so each is required on its own.
    driven = next(iter({"cis", "trans"} - {resolved.ground}))
    for name, role in ((resolved.ground, "grounded"), (driven, "driven")):
        boundaries.append(
            Requirement(
                purpose=f"the {role} electrode, boundary_conditions.ground",
                pattern=name,
                options=(name,),
            )
        )
    for key, pattern in essential.items():
        boundaries.append(
            Requirement(
                # PHY-09
                purpose=_ESSENTIAL_PURPOSES.get(key, f"the essential condition on {key}"),
                pattern=pattern,
                options=_options(pattern),
            )
        )

    # Required even with every wall correction off, so an ablation passes no gate the
    # validated configuration fails.
    if resolved.declaration.wall_distance:
        boundaries.append(
            Requirement(
                # PHY-02
                purpose="the wall-distance sources, numerics.wall_distance.sources",
                pattern=resolved.wall_distance_sources,
                options=_options(resolved.wall_distance_sources),
            )
        )
    return RequiredNames(materials=materials, boundaries=tuple(boundaries))


def _looks_reversed(groups: dict[str, str]) -> bool:
    if not groups:
        return False
    return all(key in VOCABULARY for key in groups) and not any(
        value in VOCABULARY for value in groups.values()
    )


def _mapped(
    table: tuple[str, ...], groups: dict[str, str], vocabulary: frozenset[str], label: str
) -> tuple[dict[str, str], list[str], list[str]]:
    applied: dict[str, str] = {}
    unclaimed: list[str] = []
    wrong_namespace: list[str] = []
    for name in table:
        if name in groups:
            target = groups[name]
            if target not in vocabulary:
                wrong_namespace.append(f"{name!r} -> {target!r}, which is not a {label} name")
                continue
            applied[name] = target
        elif name in vocabulary:
            applied[name] = name
        else:
            unclaimed.append(name)
    return applied, unclaimed, wrong_namespace


def apply_groups(data: MeshData, groups: dict[str, str]) -> tuple[MeshData, dict[str, str]]:
    """Map a mesh's own group names onto the project vocabulary.

    Parameters
    ----------
    groups
        ``{group name in the file: vocabulary name}``; many-to-one is allowed.

    Raises
    ------
    MeshVocabularyError
        If the mapping looks reversed, names an absent group, or leaves one unclaimed.
    """
    if _looks_reversed(groups):
        raise MeshVocabularyError(
            "inputs.mesh.groups maps a file group to a vocabulary name, and this mapping looks "
            f"written the other way round. Every key ({', '.join(sorted(groups))}) is a "
            f"vocabulary name and no value ({', '.join(sorted(set(groups.values())))}) is. The "
            "key is what the mesh file says, and the value is what the solver selects on. Swap "
            "each key and its value.",
            case_paths=("inputs.mesh.groups",),
        )

    stale = sorted(set(groups) - set(data.materials) - set(data.boundaries))
    if stale:
        raise MeshVocabularyError(
            f"inputs.mesh.groups names {', '.join(repr(name) for name in stale)}, which no group "
            f"in this mesh is called. The mesh carries the domains {listed(data.materials)} "
            f"and the boundaries {listed(data.boundaries)}.",
            case_paths=("inputs.mesh.groups",),
        )

    material_map, unclaimed_m, wrong_m = _mapped(
        data.materials, groups, frozenset(MATERIAL_VOCABULARY), "domain"
    )
    boundary_map, unclaimed_b, wrong_b = _mapped(
        data.boundaries, groups, frozenset(BOUNDARY_VOCABULARY), "boundary"
    )
    if wrong_m or wrong_b:
        raise MeshVocabularyError(
            "inputs.mesh.groups maps a group into the wrong namespace: "
            + ". ".join(wrong_m + wrong_b)
            + f". The domain names are {listed(MATERIAL_VOCABULARY)}. The boundary names are "
            f"{listed(BOUNDARY_VOCABULARY)}.",
            case_paths=("inputs.mesh.groups",),
        )
    if unclaimed_m or unclaimed_b:
        parts = []
        if unclaimed_m:
            parts.append(f"domains {', '.join(repr(name) for name in unclaimed_m)}")
        if unclaimed_b:
            parts.append(f"boundaries {', '.join(repr(name) for name in unclaimed_b)}")
        raise MeshVocabularyError(
            f"This mesh carries {' and '.join(parts)} that inputs.mesh.groups does not claim and "
            "the solver does not speak. Each group must map onto one of the vocabulary names "
            f"{listed(sorted(VOCABULARY))}. A boundary that nothing selects on carries the "
            "natural "
            "condition and is silently free. Map each group in inputs.mesh.groups."
            + (
                f" The cells of {UNGROUPED!r} are in no physical group. {SAVE_GROUPED}"
                if UNGROUPED in {*unclaimed_m, *unclaimed_b}
                else ""
            ),
            case_paths=("inputs.mesh.groups",),
            rule=("NUM-06",),
        )

    applied = {**material_map, **boundary_map}
    return data.renamed(materials=material_map, boundaries=boundary_map), applied


def check_names(data: MeshData, required: RequiredNames, *, where: str) -> None:
    """Abort unless ``data`` supplies every selection ``required`` makes.

    Raises
    ------
    MeshVocabularyError
        Naming each unsatisfied requirement and the names the mesh does carry.
    """
    unsatisfied = required.unsatisfied(frozenset(data.materials), frozenset(data.boundaries))
    if not unsatisfied:
        return
    lines = "; ".join(
        f"{requirement.pattern!r} for {requirement.purpose}" for requirement in unsatisfied
    )
    raise MeshVocabularyError(
        f"{where} supplies no group for {lines}. After mapping it carries the domains "
        f"{listed(data.materials)} and the boundaries {listed(data.boundaries)}. A selection "
        "that "
        "matches nothing applies its condition to nothing, and under the r-weighted forms that is "
        "silent.",
        rule=("NUM-06", "QR-12"),
    )


def check_tagged_edges(data: MeshData, *, where: str) -> None:
    """Abort unless every edge that bounds a fluid of ``data`` has a name that sets a condition.

    An edge in no boundary group has none, and one named after a seam (:data:`SEAMS`) has no
    condition. The outer edges of a solid may be either: no condition is imposed on them.

    Raises
    ------
    MeshVocabularyError
        Naming how many edges there are, and where the first of them lies.
    """
    import numpy as np

    n = data.vertex_count
    sides = np.sort(data.triangles[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2), axis=1)
    keys, owner = np.unique(sides[:, 0] * n + sides[:, 1], return_inverse=True)
    fluid = np.isin(np.array(data.materials), sorted(FLUID_MATERIALS))[data.triangle_material]
    # An edge inside the fluid has a fluid triangle on both sides, and one that bounds it has one.
    bounding = np.bincount(owner, weights=np.repeat(fluid, 3), minlength=len(keys)) == 1
    pairs = np.sort(data.edges, axis=1)
    named = pairs[:, 0] * n + pairs[:, 1]

    def counted(found: np.ndarray) -> tuple[str, str]:
        r_nm, z_nm = data.vertices[[found[0] // n, found[0] % n]].mean(axis=0)
        count = "1 edge" if found.size == 1 else f"{found.size} edges"
        return count, f"(r, z) = ({r_nm:.4g}, {z_nm:.4g}) nm"

    bare = keys[bounding & ~np.isin(keys, named)]
    if bare.size:
        count, place = counted(bare)
        raise MeshVocabularyError(
            f"{where} has {count} around its fluid in no boundary group. The first is at "
            f"{place}. No boundary condition reaches such an edge, so the solver leaves it open. "
            "Put every curve around the fluid in a physical group.",
            case_paths=("inputs.mesh.path",),
            rule=("NUM-06", "QR-12"),
        )
    around = np.isin(named, keys[bounding])
    for position, name in enumerate(data.boundaries):
        open_ = named[around & (data.edge_group == position)]
        if name not in SEAMS or not open_.size:
            continue
        count, place = counted(open_)
        raise MeshVocabularyError(
            f"{where} has {count} around its fluid with the name {name!r}. The first is at "
            f"{place}. No boundary condition is set on {name!r}, so the solver leaves such an "
            "edge open. Give these edges a group of their own in the mesh file. Map that group "
            "to the surface they lie on, such as 'wall'. Seams inside the fluid stay 'interface'.",
            case_paths=("inputs.mesh.groups",),
            rule=("NUM-06", "QR-12"),
        )


def fluid_permittivity_refusal(names: Iterable[str]) -> str | None:
    """Return the refusal for fluid domains named in ``physics.solid_permittivities``, else None."""
    fluid = sorted(name for name in names if name in FLUID_MATERIALS)
    if not fluid:
        return None
    return (
        # PHY-03, PHY-20
        f"physics.solid_permittivities names the fluid {'domains' if len(fluid) > 1 else 'domain'} "
        f"{', '.join(repr(name) for name in fluid)}. "
        "A constant there replaces the concentration-dependent eps_r,f in the electrolyte "
        "with nothing to say so"
    )


def permittivity_paths(names: Iterable[str]) -> tuple[str, ...]:
    """Return the case path of each fluid domain named in ``physics.solid_permittivities``."""
    return tuple(
        f"physics.solid_permittivities.{name}" for name in sorted(names) if name in FLUID_MATERIALS
    )


def check_solid_permittivities(
    data: MeshData,
    solid_permittivities: dict[str, float],
    *,
    where: str,
    model: str | None = None,
    solids: bool = True,
) -> None:
    """Abort unless every solid domain of ``data`` has a permittivity.

    Members of ``PERMITTIVITY_EXEMPT`` take the fluid's ``eps_r`` deliberately.

    Parameters
    ----------
    solids
        Whether the model carries solid materials. If not, any solid domain aborts.

    Raises
    ------
    MeshVocabularyError
        Naming every solid material with no entry, or the model and its solid domains.
    """
    refusal = fluid_permittivity_refusal(solid_permittivities)
    if refusal is not None:
        raise MeshVocabularyError(
            f"{where}: {refusal}", case_paths=permittivity_paths(solid_permittivities)
        )
    if not solids:
        present = sorted(name for name in data.materials if name not in FLUID_MATERIALS)
        if present:
            raise MeshVocabularyError(
                f"{where} carries the solid {'domains' if len(present) > 1 else 'domain'} "
                f"{', '.join(repr(name) for name in present)}. physics.model {model!r} cannot be "
                "posed on a mesh with a solid domain. It carries no solid materials, and its "
                "screening term treats the solid as electrolyte.",
                case_paths=("physics.model", "physics.solid_permittivities"),
                rule=("PHY-21",),
            )
        return
    missing = sorted(
        name
        for name in data.materials
        if name not in FLUID_MATERIALS
        and name not in PERMITTIVITY_EXEMPT
        and name not in solid_permittivities
    )
    if not missing:
        return
    raise MeshVocabularyError(
        f"{where} carries the solid {'domains' if len(missing) > 1 else 'domain'} "
        f"{', '.join(repr(name) for name in missing)} with no physics.solid_permittivities entry. "
        "Poisson is solved there too, so the electrolyte's eps_r stands in at about 24 times "
        "the right value with nothing to say so. The membrane takes eps_r = 3.2, and "
        "the protein and the analyte take 20. Add an entry for each.",
        case_paths=tuple(f"physics.solid_permittivities.{name}" for name in missing),
        rule=("PHY-03", "PHY-20"),
    )


def exclusion_deviations(materials: Iterable[str]) -> tuple[ContributedDeviation, ...]:
    """Return the deviation an ``exclusion`` material contributes, if any."""
    if not set(materials) & PERMITTIVITY_EXEMPT:
        return ()
    return (
        ContributedDeviation(
            source="mesh material 'exclusion'",
            description=(
                # PHY-02, §5.3.1
                "an ion-exclusion shell, where ePNP-NS carries no explicit Stern layer. The "
                "no-slip surface then sits at the outer edge of the shell, which is the "
                "conventional hydrodynamic shear plane, and the wall distance is measured from "
                "there rather than from the dielectric contour"
            ),
        ),
    )


@dataclass(frozen=True)
class IngestedMesh:
    """A supplied mesh that has passed every gate, with what the gates measured."""

    data: MeshData
    quality: QualityReport
    source: Path
    source_hash: str
    applied: dict[str, str]

    @property
    def content_hash(self) -> str:
        """The mesh's identity: its vertices, connectivity and tags."""
        return self.data.content_hash

    @cached_property
    def mesh(self) -> Mesh:
        """The NGSolve mesh, built once on first use."""
        from nanopnp.mesh.adapter import to_ngsolve

        return to_ngsolve(self.data)

    def deviations(self) -> tuple[ContributedDeviation, ...]:
        """Return the departures from the validated model this mesh carries.

        An ``exclusion`` material adds an ion-exclusion shell that ePNP-NS does not have.
        """
        return exclusion_deviations(self.data.materials)

    def summary(self) -> dict[str, object]:
        """Return what the manifest's geometry-and-mesh group records."""
        return {
            "source": self.source.name,
            "source_sha256": self.source_hash,
            "content_hash": self.content_hash,
            **self.data.summary(),
            "groups": dict(sorted(self.applied.items())),
            "quality": self.quality.summary(),
        }


def _source_path(supplied: SuppliedArtefact) -> Path:
    if supplied.path is None:
        raise InvalidValueError(
            "inputs.mesh names a stored artefact. Ingest reads a file, and the mesh stage reads "
            "a stored mesh from the store.",
            case_paths=("inputs.mesh.artefact",),
        )
    if not supplied.path.is_file():
        # Quoted rather than ``!r``, which doubles a Windows path's separators.
        raise MissingFileError(
            f"inputs.mesh.path '{supplied.path}' does not exist.",
            case_paths=("inputs.mesh.path",),
        )
    return supplied.path


_SHARED: ContextVar[dict[Hashable, IngestedMesh] | None] = ContextVar("shared", default=None)


@contextmanager
def shared_meshes() -> Iterator[None]:
    """Read and gate each mesh once for what runs inside, whatever asks for it.

    For a walk over many cases of one mesh, such as a sweep's forecast. What is read is shared,
    so nothing inside may change a mesh.
    """
    token = _SHARED.set({})
    try:
        yield
    finally:
        _SHARED.reset(token)


def ingest(
    supplied: SuppliedArtefact, resolved: ResolvedCase, *, solved: bool = False
) -> IngestedMesh:
    """Read, map and gate the mesh a case supplies.

    Parameters
    ----------
    solved
        True for the mesh of a finished run: an edge of its fluid that no condition reaches is a
        warning there, and a refusal for a mesh still to be solved on.

    Raises
    ------
    InvalidValueError
        If the supplied artefact names a stored mesh rather than a file.
    MissingFileError
        If the mesh file does not exist.
    MeshVocabularyError
        On any naming failure.
    MeshQualityError
        On a sliver, an inverted element or a negative radius.
    """
    path = _source_path(supplied)
    shared = _SHARED.get()
    if shared is None:
        return _ingested(path, supplied, resolved, solved=solved)
    # Everything below reads of the case, beside the file and its groups.
    key = (
        path,
        supplied.format,
        tuple(sorted(supplied.groups.items())),
        required_names(resolved),
        tuple(sorted(resolved.document.physics.solid_permittivities.items())),
        resolved.model,
        solved,
    )
    if key not in shared:
        shared[key] = _ingested(path, supplied, resolved, solved=solved)
    return shared[key]


def _ingested(
    path: Path, supplied: SuppliedArtefact, resolved: ResolvedCase, *, solved: bool
) -> IngestedMesh:
    where = f"the mesh {path.name!r}"
    data = read(path, format=detect_format(path, supplied.format))

    mapped, applied = apply_groups(data, dict(supplied.groups))
    check_names(mapped, required_names(resolved), where=where)
    check_solid_permittivities(
        mapped,
        dict(resolved.document.physics.solid_permittivities),
        where=where,
        model=resolved.model,
        solids=resolved.declaration.solids,
    )

    try:
        check_tagged_edges(mapped, where=where)
    except MeshVocabularyError as error:
        if not solved:
            raise
        logger.warning(
            "%s This run was solved before such a mesh was refused.",
            error,
            extra={"rule": error.rule},
        )
    quality = check_quality(mapped, where=where)
    check_radii(mapped, where=where)

    logger.info(
        "ingested %s: %d elements, %d vertices, min SICN %.4f, min gamma %.4f, domains %s",
        path.name,
        mapped.element_count,
        mapped.vertex_count,
        quality.min_sicn,
        quality.min_gamma,
        ", ".join(mapped.materials),
    )
    return IngestedMesh(
        data=mapped,
        quality=quality,
        source=path,
        source_hash=file_hash(path),
        applied=applied,
    )


MESH_PAYLOAD = "mesh"
"""The stage-6 artefact's payload key: the archival, or generated, MSH 4.1 file."""


def deployed_mesh(
    resolved: ResolvedCase, generated: Artefact | None, *, solved: bool = False
) -> IngestedMesh:
    """Return the mesh a run solves on: a supplied file, else the stage-6 payload.

    Parameters
    ----------
    solved
        True to read a finished run, as in :func:`ingest`.

    Raises
    ------
    UnknownNameError
        If the case generates its mesh or names a stored one, and no stage-6 artefact is given.
    """
    if resolved.mesh is not None and resolved.mesh.path is not None:
        return ingest(resolved.mesh, resolved, solved=solved)
    if generated is None or MESH_PAYLOAD not in generated.payload:
        raise UnknownNameError(
            f"The case {resolved.name!r} generates or names its mesh, and this stage has no "
            "stage-6 mesh artefact to read it from. A consumer reads the stage-6 mesh and never "
            "regenerates it. Run the pipeline through 'mesh' first."
        )
    supplied = SuppliedArtefact(path=generated.payload[MESH_PAYLOAD], format="msh41")
    return ingest(supplied, resolved, solved=solved)
