"""The provenance manifest of SPECIFICATION.md section 5.3.3 (FR-25, IF-08)."""

from __future__ import annotations

import json
import platform
import sys
from collections.abc import Mapping
from dataclasses import dataclass, field, fields
from functools import cached_property
from importlib import metadata
from typing import TYPE_CHECKING

from nanopnp.core.errors import EXIT_CASE, MissingFileError, NanopnpError
from nanopnp.core.hashing import (
    Canonicalisable,
    CanonicalisationError,
    canonical,
    content_hash,
    decode_floats,
    file_hash,
)
from nanopnp.core.paths import correction_source, reads_a_file
from nanopnp.io.artefact import timestamp
from nanopnp.io.defaults import ContributedDeviation, Deviation, deviations
from nanopnp.io.store import atomic_write_bytes
from nanopnp.io.unknowns import Unknowns, document_unknowns

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from collections.abc import Iterable, Sequence
    from pathlib import Path

    from nanopnp.io.artefact import Artefact
    from nanopnp.io.case import CaseDocument
    from nanopnp.materials.electrolyte import Electrolyte

MANIFEST_SCHEMA = "nanopnp/manifest/v0.5"

MANIFEST_FILENAME = "manifest.json"

CASE_FILENAME = "case.yaml"

UNVERIFIED = "unverified"
"""The case the Solver group gives a term in force that states no analytic case."""

DEVIATIONS_GROUP = "deviations"

GROUPS: tuple[str, ...] = (
    "inputs",
    "environment",
    "geometry_and_mesh",
    "charge",
    "materials",
    "solver",
    "stabilisation",
    DEVIATIONS_GROUP,
)

DISTRIBUTIONS: tuple[str, ...] = (
    # By distribution name, not import name (they differ for PyYAML, MDAnalysis, GridDataFormats,
    # scikit-image): importlib.metadata keys on the distribution.
    "nanopnp",
    "ngsolve",
    "numpy",
    "scipy",
    "PyYAML",
    "pydantic",
    "meshio",
    "h5py",
    "sympy",
    # Optional extras are reported as None rather than omitted, so "not installed" differs from
    # "this release did not know to look".
    "MDAnalysis",
    "GridDataFormats",
    "scikit-image",
    "shapely",
    "pdb2pqr",
    "propka",
    "gmsh",
    "fastapi",
)


STAGE_GROUPS: tuple[str, ...] = (
    "geometry_and_mesh",
    "charge",
    "materials",
    "solver",
    "stabilisation",
)
"""The groups a stage of one's own may file its artefact's summary in, under :data:`STAGES_KEY`."""

STAGES_KEY = "stages"


@dataclass(frozen=True)
class ManifestRecord:
    """What one stage records in a run's manifest, read from its own artefact.

    A field left None is one the stage does not fill; the manifest records a field no stage
    fills as its group does, as not run, as null or not at all. ``stages`` holds the summaries
    of stages of one's own, by group and then by stage name.
    """

    mesh: Mapping[str, Canonicalisable] | None = None
    structure: Mapping[str, Canonicalisable] | None = None
    density: Mapping[str, Canonicalisable] | None = None
    reduction: Mapping[str, Canonicalisable] | None = None
    contour: Mapping[str, Canonicalisable] | None = None
    region: Mapping[str, Canonicalisable] | None = None
    charge: Mapping[str, Canonicalisable] | None = None
    protonation: Mapping[str, Canonicalisable] | None = None
    clamp_activations: int | None = None
    ladder: Mapping[str, Canonicalisable] | None = None
    stabilisation: str | None = None
    stabilisation_parameters: Mapping[str, Canonicalisable] | None = None
    stabilisation_provenance: Mapping[str, Canonicalisable] | None = None
    stabilisation_currents_A: Mapping[str, Canonicalisable] | None = None
    peclet: Mapping[str, Canonicalisable] | None = None
    warm_start: Mapping[str, Canonicalisable] | None = None
    wall_distance: Mapping[str, Canonicalisable] | None = None
    stages: Mapping[str, Mapping[str, Mapping[str, Canonicalisable]]] | None = None


def mapping_in(
    summary: Mapping[str, Canonicalisable], key: str
) -> Mapping[str, Canonicalisable] | None:
    """Return the entry ``key`` of ``summary`` where it is a mapping, else None."""
    found = summary.get(key)
    return found if isinstance(found, Mapping) else None


def picked(
    summary: Mapping[str, Canonicalisable], keys: Iterable[str]
) -> dict[str, Canonicalisable]:
    """Return the entries of ``summary`` named in ``keys``, leaving out those it lacks."""
    return {key: summary[key] for key in keys if key in summary}


def merged(records: Iterable[tuple[str, ManifestRecord]]) -> ManifestRecord:
    """Return the records of a run's stages, by stage name, as the one record of the run.

    Raises
    ------
    ValueError
        If two stages fill one field, or file a summary under one group and name.
    """
    found: dict[str, object] = {}
    owners: dict[str, str] = {}
    filed: dict[str, dict[str, Mapping[str, Canonicalisable]]] = {}
    for stage, record in records:
        for each in fields(record):
            value = getattr(record, each.name)
            if value is None:
                continue
            if each.name == STAGES_KEY:
                for group, summaries in value.items():
                    held = filed.setdefault(group, {})
                    for name, summary in summaries.items():
                        if name in held:
                            raise ValueError(
                                f"Two stages file a summary named {name!r} in the manifest group "
                                f"{group!r}. A stage's name is unique to it, so one is misnamed."
                            )
                        held[name] = summary
                continue
            if each.name in owners:
                raise ValueError(
                    f"The stages {owners[each.name]!r} and {stage!r} both record the manifest "
                    f"field {each.name!r}. One stage owns each field."
                )
            owners[each.name] = stage
            found[each.name] = value
    return ManifestRecord(**found, stages=filed or None)  # type: ignore[arg-type]


class ManifestHashError(NanopnpError):
    """A manifest read back does not reproduce the hash it records."""

    exit_code = EXIT_CASE


def not_run(reason: str) -> dict[str, Canonicalisable]:
    """Return the record of a field group that no stage in this run contributed."""
    return {"status": "not run", "reason": reason}


def _version(distribution: str) -> str | None:
    try:
        return metadata.version(distribution)
    except metadata.PackageNotFoundError:
        return None


def environment() -> dict[str, Canonicalisable]:
    """Return the Environment group: distribution, interpreter and platform versions."""
    return {
        "packages": {name: _version(name) for name in DISTRIBUTIONS},
        "python": {
            "version": sys.version.split()[0],
            "implementation": platform.python_implementation(),
        },
        "platform": {
            "system": platform.system(),
            "release": platform.release(),
            "machine": platform.machine(),
        },
    }


def _digest(path: Path, digests: Mapping[Path, str] | None) -> str:
    held = (digests or {}).get(path.resolve())
    return held if held is not None else file_hash(path)


def input_group(
    *,
    case_hash: str,
    files: Mapping[str, Path] | None = None,
    base: Path | None = None,
    upstream: Mapping[str, Artefact] | None = None,
    overrides: Mapping[str, tuple[Canonicalisable, Canonicalisable]] | None = None,
    variables: Mapping[str, Canonicalisable] | None = None,
    extensions: Sequence[Mapping[str, str]] = (),
    digests: Mapping[Path, str] | None = None,
) -> dict[str, Canonicalisable]:
    """Return the Inputs group: the content hash of every input, and each file's path.

    Parameters
    ----------
    overrides
        A study's values over its models, by dotted path as (model value, study value); the
        group holds them only when the case names a model.
    variables
        The variables a case defines as written beside the numbers they resolved to; the group
        holds them only when the case defines some.
    extensions
        Each installed extension's registration the case selects; the group holds them only
        where there is one.
    digests
        Each file's sha256 by its resolved path, taken before the run read it; a file it does
        not hold is hashed here.
    """
    group: dict[str, Canonicalisable] = {
        "case": case_hash,
        "files": {
            role: {"path": str(path), "sha256": _digest(path, digests)}
            for role, path in sorted((files or {}).items())
        },
        "artefacts": {
            stage: {
                "schema": artefact.schema,
                "hash": artefact.hash,
                "hand_substituted": artefact.hand_substituted,
            }
            for stage, artefact in sorted((upstream or {}).items())
        },
    }
    if overrides is not None:
        group["overrides"] = {
            path: {"model": model, "study": study}
            for path, (model, study) in sorted(overrides.items())
        }
    if variables is not None:
        group["variables"] = dict(variables)
    if base is not None and "case" not in (files or {}):
        # A case held in memory: its relative paths are read against this directory.
        group["base"] = str(base.resolve())
    if extensions:
        group["extensions"] = [dict(each) for each in extensions]
    return group


def materials_group(
    electrolyte: Electrolyte,
    *,
    clamp_activations: int | None = None,
    digests: Mapping[Path, str] | None = None,
) -> dict[str, Canonicalisable]:
    """Return the Materials group: correction models, file hashes and clamp counts.

    Parameters
    ----------
    clamp_activations
        Samples outside the fits' validity range; None if no solution was sampled.
    """
    provenance = dict(electrolyte.provenance)
    name = str(provenance.get("parameter_file", "") or "")
    # Every file the models read, as MaterialsStage keys them; a correction model may name another.
    named = {model.name for model in electrolyte.corrections.values()}
    read = sorted(({name} if name else set()) | {each for each in named if reads_a_file(each)})
    files: dict[str, Canonicalisable] = {}
    for each in read:
        try:
            path = correction_source(each)
        except MissingFileError as error:
            # A null hash here, or another file of that name's, is a manifest that cannot
            # reconstruct the run it records, which is what FR-25 asks of it.
            raise MissingFileError(
                f"The manifest cannot record a hash for correction file {each!r}: {error}. "
                "Name it by an absolute path, or by a path beside the case file. Then the run "
                "and its record read one file.",
                rule=("FR-25",),
            ) from None
        files[each] = _digest(path, digests)
    provenance["parameter_file_hashes"] = files
    provenance["clamp_activations"] = (
        clamp_activations
        if clamp_activations is not None
        # PHY-13
        else not_run("no solution was sampled for clamp activations")
    )
    return provenance


def solver_group(
    document: CaseDocument,
    *,
    ladder: Mapping[str, Canonicalisable] | None = None,
    warm_start: Mapping[str, Canonicalisable] | None = None,
    terms: Sequence[tuple[str, str, str]] | None = None,
    unknowns: Unknowns | None = None,
) -> dict[str, Canonicalisable]:
    """Return the Solver group: model, element orders, continuation and settings, as run.

    Parameters
    ----------
    unknowns
        What the resolved case solves for; None reads it off the document alone.
    warm_start
        Where Newton started; None if no solve ran.
    terms
        Each term in force, in the model's order, as its name, clause and analytic case, the
        case empty where none verifies it; None if no model was built.
    """
    numerics = document.numerics
    solved = document_unknowns(document) if unknowns is None else unknowns
    return {
        "terms": (
            [
                {"name": name, "clause": clause, "verified_by": case or UNVERIFIED}
                for name, clause, case in terms
            ]
            if terms is not None
            else not_run("no model was built, so no term was in force")
        ),
        "warm_start": (
            dict(warm_start)
            if warm_start is not None
            else not_run("no solve ran, so Newton had no starting point to record")
        ),
        "model": document.physics.model,
        "physics_switches": {
            **document.physics.model_dump(mode="json"),
            "density_continuity": solved.density_continuity,
        },
        "elements": {**numerics.elements.model_dump(mode="json"), "phi": solved.phi, "c": solved.c},
        "log_variables": solved.log_variables,
        "continuation": numerics.continuation,
        "nonlinear": numerics.nonlinear.model_dump(mode="json"),
        "linear": numerics.linear.model_dump(mode="json"),
        "wall_distance": numerics.wall_distance.model_dump(mode="json"),
        "run": dict(ladder) if ladder is not None else not_run("no solve ran"),
    }


def stabilisation_group(
    document: CaseDocument,
    *,
    solved: str | None = None,
    parameters: Mapping[str, Canonicalisable] | None = None,
    provenance: Mapping[str, Canonicalisable] | None = None,
    currents_A: Mapping[str, Canonicalisable] | None = None,
    peclet: Mapping[str, Canonicalisable] | None = None,
) -> dict[str, Canonicalisable]:
    """Return the Stabilisation group: the requested and the read-back mode.

    Parameters
    ----------
    currents_A
        Stabilisation's contribution to the current; None when no solution was extracted, not zero.
    peclet
        Cell Peclet number on the top rung; None when unmeasured.
    """
    requested = document.numerics.stabilisation
    return {
        "requested": requested,
        "mode": solved if solved is not None else requested,
        "matches_requested": solved is None or solved == requested,
        "parameters": None if parameters is None else dict(parameters),
        "parameter_provenance": None if provenance is None else dict(provenance),
        "stabilisation_current_A": None if currents_A is None else dict(currents_A),
        "max_cell_peclet": None if peclet is None else peclet.get("maximum"),
        "peclet": None if peclet is None else dict(peclet),
    }


def _deviations_payload(
    found: tuple[Deviation, ...],
    contributed: tuple[ContributedDeviation, ...] = (),
) -> dict[str, Canonicalisable]:
    return {
        "count": len(found) + len(contributed),
        "switches": [deviation.summary() for deviation in found],
        "contributed": [deviation.summary() for deviation in contributed],
    }


@dataclass(frozen=True)
class Manifest:
    """The eight-group provenance record of one run."""

    case_text: str
    case_hash: str
    inputs: Mapping[str, Canonicalisable]
    environment: Mapping[str, Canonicalisable]
    geometry_and_mesh: Mapping[str, Canonicalisable]
    charge: Mapping[str, Canonicalisable]
    materials: Mapping[str, Canonicalisable]
    solver: Mapping[str, Canonicalisable]
    stabilisation: Mapping[str, Canonicalisable]
    deviations: tuple[Deviation, ...] = ()
    contributed_deviations: tuple[ContributedDeviation, ...] = ()
    created_at: str = field(default_factory=timestamp)

    def groups(self) -> dict[str, Canonicalisable]:
        """Return the eight field groups, keyed as :data:`GROUPS` names them."""
        return {
            "inputs": dict(self.inputs),
            "environment": dict(self.environment),
            "geometry_and_mesh": dict(self.geometry_and_mesh),
            "charge": dict(self.charge),
            "materials": dict(self.materials),
            "solver": dict(self.solver),
            "stabilisation": dict(self.stabilisation),
            "deviations": _deviations_payload(self.deviations, self.contributed_deviations),
        }

    @cached_property
    def hash(self) -> str:
        """Content hash over the case and the eight groups, excluding the timestamp.

        Computed on first use: a manifest is not edited after it is built.
        """
        return content_hash(
            MANIFEST_SCHEMA,
            {"case": self.case_hash, "groups": self.groups()},
        )

    def document(self) -> dict[str, Canonicalisable]:
        """Return the manifest as it is serialised."""
        return {
            "schema": MANIFEST_SCHEMA,
            "created_at": self.created_at,
            "hash": self.hash,
            "case": {"hash": self.case_hash, "text": self.case_text},
            **self.groups(),
        }

    @classmethod
    def from_document(cls, document: Mapping[str, Canonicalisable]) -> Manifest:
        """Rebuild a manifest from its serialised document.

        Raises
        ------
        ManifestHashError
            The document is not a manifest of this schema, or its groups do not hash to its hash.
        """
        parsed = decode_floats(dict(document))
        decoded: dict[str, Canonicalisable] = parsed if isinstance(parsed, dict) else {}
        if decoded.get("schema") != MANIFEST_SCHEMA:
            found = decoded.get("schema")
            raise ManifestHashError(
                f"The document declares schema {found!r}. This build reads {MANIFEST_SCHEMA!r}. "
                "It recomputes the hash under that schema only."
            )
        try:
            case = decoded["case"]
            block = decoded[DEVIATIONS_GROUP]
            manifest = cls(
                case_text=str(case["text"]),
                case_hash=str(case["hash"]),
                inputs=decoded["inputs"],
                environment=decoded["environment"],
                geometry_and_mesh=decoded["geometry_and_mesh"],
                charge=decoded["charge"],
                materials=decoded["materials"],
                solver=decoded["solver"],
                stabilisation=decoded["stabilisation"],
                deviations=tuple(
                    Deviation(
                        path=str(entry["path"]),
                        validated=entry["validated_default"],
                        value=entry["value"],
                    )
                    for entry in block["switches"]
                ),
                contributed_deviations=tuple(
                    ContributedDeviation(
                        source=str(entry["source"]), description=str(entry["description"])
                    )
                    for entry in block["contributed"]
                ),
                created_at=str(decoded["created_at"]),
            )
            computed = manifest.hash
        except KeyError as error:
            raise ManifestHashError(
                f"The document lacks the manifest field {error}, so the program cannot "
                "recompute its hash."
            ) from None
        except (CanonicalisationError, TypeError, ValueError) as error:
            raise ManifestHashError(
                f"The document holds a manifest field of the wrong shape ({error}). The "
                "program cannot recompute its hash."
            ) from None
        recorded = decoded.get("hash")
        if recorded != computed:
            raise ManifestHashError(
                f"The document records hash {str(recorded)[:12]}, but its case and groups hash "
                f"to {computed[:12]}. Someone edited it after the run wrote it, so it is not "
                "the record of that run. Use the manifest that the run wrote."
            )
        return manifest

    def write(self, directory: Path) -> Path:
        """Write the manifest and case file into a run directory; return the manifest path."""
        directory.mkdir(parents=True, exist_ok=True)
        # Atomic: job-array members sharing a case write one run directory.
        # Verbatim: the recorded case sha256 is of the source file's bytes.
        atomic_write_bytes(directory / CASE_FILENAME, self.case_text.encode("utf-8"))
        path = directory / MANIFEST_FILENAME
        atomic_write_bytes(path, canonical(self.document()) + b"\n")
        return path


def build(  # noqa: PLR0913
    document: CaseDocument,
    *,
    case_text: str,
    case_hash: str,
    records: ManifestRecord | None = None,
    input_files: Mapping[str, Path] | None = None,
    base: Path | None = None,
    upstream: Mapping[str, Artefact] | None = None,
    protonation_reason: str | None = None,
    charge_reason: str | None = None,
    electrolyte: Electrolyte | None = None,
    contributed_deviations: tuple[ContributedDeviation, ...] = (),
    overrides: Mapping[str, tuple[Canonicalisable, Canonicalisable]] | None = None,
    variables: Mapping[str, Canonicalisable] | None = None,
    extensions: Sequence[Mapping[str, str]] = (),
    terms: Sequence[tuple[str, str, str]] | None = None,
    digests: Mapping[Path, str] | None = None,
    unknowns: Unknowns | None = None,
) -> Manifest:
    """Assemble a manifest from the run's outputs; absent stage outputs are recorded as not run.

    Parameters
    ----------
    records
        What the run's stages recorded, as :func:`merged` returns it; None when no stage ran.
    overrides
        A study's values over its models; see :func:`input_group`.
    variables
        The case's variables as written; see :func:`input_group`.
    unknowns
        What the resolved case solves for; None reads it off the document alone.

    Raises
    ------
    ValueError
        If a group already holds a field named ``stages`` where a stage of one's own files into it.
    """
    record = records if records is not None else ManifestRecord()
    clamps = record.clamp_activations
    groups = {
        "geometry_and_mesh": _geometry_group(
            record.mesh,
            record.wall_distance,
            structure=record.structure,
            density=record.density,
            reduction=record.reduction,
            contour=record.contour,
            region=record.region,
        ),
        "charge": _charge_group(
            record.charge, record.protonation, protonation_reason, charge_reason
        ),
        "materials": (
            materials_group(electrolyte, clamp_activations=clamps, digests=digests)
            if electrolyte is not None
            else not_run("no electrolyte was resolved")
        ),
        "solver": solver_group(
            document,
            ladder=record.ladder,
            warm_start=record.warm_start,
            terms=terms,
            unknowns=unknowns,
        ),
        "stabilisation": stabilisation_group(
            document,
            solved=record.stabilisation,
            parameters=record.stabilisation_parameters,
            provenance=record.stabilisation_provenance,
            currents_A=record.stabilisation_currents_A,
            peclet=record.peclet,
        ),
    }
    for group, summaries in (record.stages or {}).items():
        held = groups[group]
        if STAGES_KEY in held:
            raise ValueError(
                f"The manifest group {group!r} already holds a field named {STAGES_KEY!r}, so the "
                "summaries of stages of one's own cannot be filed there."
            )
        held[STAGES_KEY] = {name: dict(summaries[name]) for name in sorted(summaries)}
    return Manifest(
        case_text=case_text,
        case_hash=case_hash,
        inputs=input_group(
            case_hash=case_hash,
            files=input_files,
            base=base,
            upstream=upstream,
            overrides=overrides,
            variables=variables,
            extensions=extensions,
            digests=digests,
        ),
        environment=environment(),
        geometry_and_mesh=groups["geometry_and_mesh"],
        charge=groups["charge"],
        materials=groups["materials"],
        solver=groups["solver"],
        stabilisation=groups["stabilisation"],
        deviations=deviations(document, unknowns=unknowns),
        contributed_deviations=contributed_deviations,
    )


def _charge_group(
    charge: Mapping[str, Canonicalisable] | None,
    protonation: Mapping[str, Canonicalisable] | None,
    reason: str | None,
    charge_reason: str | None = None,
) -> dict[str, Canonicalisable]:
    group = (
        dict(charge)
        if charge is not None
        else not_run(
            charge_reason
            or "this run supplied neither inputs.charge nor inputs.eps_r and deposited no charge"
        )
    )
    group["protonation"] = (
        dict(protonation)
        if protonation is not None
        else not_run(reason or "the protonation stage did not run")
    )
    return group


def _geometry_group(
    mesh: Mapping[str, Canonicalisable] | None,
    wall_distance: Mapping[str, Canonicalisable] | None,
    **stages: Mapping[str, Canonicalisable] | None,
) -> dict[str, Canonicalisable]:
    if mesh is None:
        group = not_run("no mesh was built or supplied to this run")
    else:
        group = {
            **dict(mesh),
            **({} if wall_distance is None else {"wall_distance": dict(wall_distance)}),
        }
    for name, record in stages.items():
        if record is not None:
            group[name] = dict(record)
    return group


def read(path: Path) -> dict[str, Canonicalisable]:
    """Return a written manifest, parsed."""
    parsed: dict[str, Canonicalisable] = json.loads(path.read_text(encoding="utf-8"))
    return parsed
