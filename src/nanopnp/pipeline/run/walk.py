"""The walk over a case's stages: which run, what each is given and what each is keyed by."""

from __future__ import annotations

import logging
import shutil
import time
from collections.abc import Iterable, Iterator, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, Any, NamedTuple

from nanopnp.core.errors import InvalidValueError
from nanopnp.core.hashing import Canonicalisable, content_hash, file_hash
from nanopnp.core.registry import Registry
from nanopnp.core.stages import (
    ArtefactHook,
    CancelToken,
    ContributesDeviations,
    Forecastable,
    NotBuilt,
    Progress,
    RecordsManifest,
    SolveHook,
    SolveReporting,
    Stage,
    StageDescription,
    StageHook,
    StageOption,
    check_cancelled,
    create,
    describe,
    report,
    walk_order,
)
from nanopnp.io.artefact import Artefact, CaseArtefact, StageInputs
from nanopnp.io.case import CaseDocument
from nanopnp.io.manifest import Manifest, ManifestRecord, build, merged
from nanopnp.io.runs import StageRecord
from nanopnp.io.store import Store
from nanopnp.physics.registry import case_model, terms_in_force
from nanopnp.pipeline.case import resolve
from nanopnp.pipeline.extension import INSTALLED_STAGES, FunctionStage
from nanopnp.pipeline.extension import walked as with_installed
from nanopnp.pipeline.run.reopen import open_run
from nanopnp.pipeline.run.result import MissingUpstreamError, RunResult, UnknownStageError, offered
from nanopnp.post.fields import FIELDS_FILENAME, write_solution_fields

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.io.defaults import ContributedDeviation
    from nanopnp.io.resolved import ResolvedCase

logger = logging.getLogger(__package__)

WALK_RECORDED: tuple[Registry[Any], ...] = (INSTALLED_STAGES,)
"""Every registry a walk takes an entry of without a case path, each named in the manifest."""

_RUN_KEY_SCHEMA = "nanopnp/run-key/v0.5"

FORECAST_SCHEMA = "nanopnp/forecast/v0.6"

_READ_BY: Mapping[str, tuple[str, ...]] = {
    "structure": ("structure", "trajectory"),
    "protonation": ("pqr",),
    "region": ("profile",),
    "mesh": ("mesh",),
    "charge": ("charge", "eps_r"),
}
"""The input files each stage reads, by role; every other is read as the case resolves."""


def write_fields(directory: str | Path, *, store: Store | None = None) -> Path:
    """Write a finished run's solved fields to its fields file and return the file's path.

    Whatever the directory held under that name is written over.

    Parameters
    ----------
    store
        Artefact store overriding the one the run record names.

    Raises
    ------
    UnknownNameError
        The run did not reach stage 10, ``solve``, or holds no resolved case.
    """
    opened = open_run(directory, store=store)
    fields = opened.fields
    solve = opened.artefacts["solve"]
    return write_solution_fields(fields, opened.directory / FIELDS_FILENAME, solve=solve.hash)


@dataclass
class _Walk:
    document: CaseDocument
    resolved: ResolvedCase
    store: Store
    arguments: Mapping[str, Mapping[str, StageOption]]
    workspace: Path | None
    only: bool
    artefacts: dict[str, Artefact] = field(default_factory=dict)
    records: list[StageRecord] = field(default_factory=list)
    contributed: list[ContributedDeviation] = field(default_factory=list)
    manifest_records: list[tuple[str, ManifestRecord]] = field(default_factory=list)
    records_manifest: bool = True
    base: Path | None = None
    scratch: Path | None = None
    held: bool = False
    overwrite_workspace: bool = False
    own: Mapping[str, FunctionStage] = field(default_factory=dict)
    mark: bool = True
    digests: dict[Path, str] = field(default_factory=dict)

    def hash_inputs(self, roles: Iterable[str]) -> None:
        # The case file is given by its own text, so no role here is it.
        files = input_files(self.resolved, None)
        for path in (files[role] for role in roles if role in files):
            if path.is_file():
                self.digests[path.resolve()] = file_hash(path)

    def describe(self, name: str) -> StageDescription:
        found = self.own.get(name)
        return found.describe() if found is not None else describe(name)

    def inputs(self, name: str, *, own: bool = False) -> StageInputs:
        return StageInputs(
            resolved=self.resolved,
            upstream=offered(name, self.artefacts, own=own, description=self.describe(name)),
        )

    def construct(self, name: str) -> Stage:
        if name in self.own:
            return self.own[name]
        extra = dict(self.arguments.get(name, {}))
        description = describe(name)
        if description.takes_store:
            extra["store"] = self.store
        if not description.takes_workspace:
            return create(name, **extra)
        root = self.workspace
        if root is None:
            if self.scratch is None:
                self.scratch = self.store.scratch(held=self.held)
            root = self.scratch
        directory = root / name
        directory.mkdir(parents=True, exist_ok=True)
        return create(
            name, workspace=directory, overwrite_workspace=self.overwrite_workspace, **extra
        )

    def keyed(self, name: str) -> Stage:
        # Built to compute a key only: no workspace, so no scratch directory is made.
        if name in self.own:
            return self.own[name]
        if self.describe(name).takes_store:
            return create(name, store=self.store)
        return create(name)

    def stored(self, name: str, key: Artefact) -> tuple[bool, Artefact | None]:
        if self.describe(name).key_is_artefact:
            return self.store.contains(key, mark=self.mark), key
        found = self.store.get(key.schema, key.hash, mark=self.mark)
        return found is not None, found


def _keying_walk(
    resolved: ResolvedCase, store: Store, stages: Mapping[str, FunctionStage] | None
) -> _Walk:
    return _Walk(
        document=resolved.document,
        resolved=resolved,
        store=store,
        arguments={},
        workspace=None,
        only=True,
        own=with_installed(stages),
    )


def _given(
    document: CaseDocument, resolved: ResolvedCase | None, base: Path | None
) -> ResolvedCase:
    if resolved is None:
        return resolve(document, base=base)
    if resolved.document is not document:
        raise InvalidValueError(
            f"The resolved case {resolved.name!r} was not resolved from the document "
            f"{document.name!r} passed with it."
        )
    return resolved


def selected_stages(  # noqa: C901
    resolved: ResolvedCase,
    upto: str | None,
    *,
    stages: Mapping[str, FunctionStage] | None = None,
) -> tuple[str, ...]:
    """Return the stages this case runs: every one, or the inputs of upto and upto.

    Parameters
    ----------
    upto
        The stage to walk to, or None for every stage.
    stages
        Stages of one's own, which follow every stage of the pipeline and the installed ones.
    """
    own = with_installed(stages)

    def described(name: str) -> StageDescription:
        return own[name].describe() if name in own else describe(name)

    supplied = resolved.charge is not None or resolved.eps_r is not None or resolved.derives_eps_r
    deposits = resolved.deposits_charge
    dropped = set() if supplied or deposits else {"charge"}
    if (
        not deposits
        and not resolved.density_protonated
        and (upto != "protonation" or not resolved.protonates)
    ):
        # Protonation feeds nothing unless a deposition or the protonated density reads it,
        # and costs about a minute per frame, so it runs only as a walk's named target.
        dropped.add("protonation")
    order = (*walk_order(), *own)
    sections = type(resolved.document).model_fields
    absent: dict[str, str] = {}
    for name in order:
        section = described(name).needs_section
        if section is None:
            continue
        if section not in sections:
            # ``register`` cannot check this: ``core`` does not import the case
            # schema. Named here rather than left to ``getattr``, because every
            # walk reads every registered stage's section, whatever its target.
            raise InvalidValueError(
                f"The stage {name!r} declares needs_section {section!r}, which is not a top-level "
                f"case section. The sections are {', '.join(sorted(sections))}."
            )
        if getattr(resolved.document, section) is None:
            absent[name] = section
    dropped.update(absent)
    # A supplied profile is stage 4's output, so stages 2 to 4 do not run beside it.
    superseded = {"density", "symmetry", "contour"} if resolved.profile is not None else set()
    dropped.update(superseded)
    if not resolved.generates_mesh:
        dropped.add("region")
    # A stage whose case drops one of its required inputs has nothing to read.
    # One pass suffices: registration order is a dependency order, so an input
    # is decided before the stage reading it.
    unfed: dict[str, str] = {}
    for name in order:
        if name in dropped:
            continue
        description = described(name)
        for needed in description.inputs:
            if needed not in description.optional_inputs and needed in dropped:
                unfed[name] = needed
                dropped.add(name)
                break
    walked = tuple(name for name in order if name not in dropped)
    if upto is None:
        return walked
    if upto in walked:
        closure = {upto}
        # Stage 2 reads the protonation only under geometry.density.atoms: protonated; a walk
        # to it under as_loaded must not pay for a protonation that another stage may have kept.
        for name in reversed(walked[: walked.index(upto) + 1]):
            if name in closure:
                closure.update(
                    needed
                    for needed in described(name).inputs
                    if (name, needed) != ("density", "protonation") or resolved.density_protonated
                )
        return tuple(name for name in walked if name in closure)
    if upto in absent:
        raise UnknownStageError(
            f"Stage {upto!r} is registered, but case {resolved.name!r} has no "
            f"{absent[upto]}: section. There is nothing for the stage to read. Add the "
            "section, or choose another stage.",
            case_paths=(absent[upto],),
        )
    if upto in superseded:
        raise UnknownStageError(
            f"Stage {upto!r} is registered, but case {resolved.name!r} supplies "
            "inputs.profile, the output of stage 4. Stages 2 to 4 do not run. Remove "
            "inputs.profile, or choose another stage.",
            case_paths=("inputs.profile",),
        )
    if upto in unfed:
        raise UnknownStageError(
            f"Stage {upto!r} is registered, but case {resolved.name!r} does not walk "
            f"{unfed[upto]!r}. The stage requires it as an input, so there is nothing for "
            "the stage to read. Choose another stage."
        )
    if upto == "protonation":
        raise UnknownStageError(
            f"Stage 'protonation' is registered, but case {resolved.name!r} "
            + (
                "supplies inputs.charge. That input replaces what stage 7 makes of the "
                "protonation. Remove inputs.charge, or choose another stage."
                if resolved.charge is not None
                else "has no structure: section and supplies no inputs.pqr. There is nothing "
                "to protonate. Add one of them, or choose another stage."
            ),
            case_paths=(
                ("inputs.charge",) if resolved.charge is not None else ("structure", "inputs.pqr")
            ),
        )
    if upto == "region":
        raise UnknownStageError(
            f"Stage 'region' is registered, but case {resolved.name!r} supplies inputs.mesh. "
            "There is no region to assemble. Remove inputs.mesh, or choose another stage.",
            case_paths=("inputs.mesh",),
        )
    if upto in order:
        raise UnknownStageError(
            f"Stage {upto!r} is registered, but case {resolved.name!r} supplies neither "
            "inputs.charge nor inputs.eps_r, and it deposits no charge. There is nothing for "
            "the stage to read. Choose another stage.",
            case_paths=("inputs.charge", "inputs.eps_r"),
        )
    raise UnknownStageError(
        f"The pipeline has no stage {upto!r}. It walks {', '.join(walked)}. "
        "Choose one of these stages."
    )


def _contributed(stage: Stage, inputs: StageInputs) -> tuple[ContributedDeviation, ...]:
    if not isinstance(stage, ContributesDeviations):
        return ()
    return stage.deviations(inputs)


def _slice(progress: Progress | None, low: float, high: float, name: str) -> Progress | None:
    if progress is None:
        return None

    def scaled(fraction: float, message: str) -> None:
        progress(low + (high - low) * min(1.0, max(0.0, fraction)), f"{name}: {message}")

    return scaled


def _resolve_stage(  # noqa: PLR0913
    walk: _Walk,
    stage: Stage,
    name: str,
    inputs: StageInputs,
    key: Artefact,
    *,
    substitute: bool,
    progress: Progress | None,
    cancel: CancelToken | None,
    on_solve: SolveHook | None = None,
) -> Artefact:
    if on_solve is not None and isinstance(stage, SolveReporting):
        stage = stage.with_solve_hook(on_solve)
    if walk.describe(name).key_is_artefact:
        # The key is the whole artefact. Running the stage as well would be its
        # whole work twice for an artefact that carries no file, so the key is
        # the answer; it still goes into the store, so the run record points
        # somewhere.
        if walk.store.contains(key):
            walk.store.hits += 1
            return key
        walk.store.misses += 1
        return walk.store.put(key)
    if substitute:
        _, found = walk.stored(name, key)
        if found is None:
            raise MissingUpstreamError(
                f"Stage {name!r} produces {key.schema} {key.short_hash}. It is not in the "
                f"store at {walk.store.root}, and 'only' refuses to compute it. Run the "
                f"pipeline through {name!r} first, or remove 'only'."
            )
        walk.store.hits += 1
        return found
    return walk.store.get_or_compute(
        key, lambda: stage.run(inputs, progress=progress, cancel=cancel)
    )


def input_files(resolved: ResolvedCase, case_path: Path | None) -> dict[str, Path]:
    """Return the run's input files by role, keeping only files that exist as paths."""
    files: dict[str, Path] = {}
    if case_path is not None:
        files["case"] = case_path.resolve()
    for role, supplied in (
        ("mesh", resolved.mesh),
        ("profile", resolved.profile),
        ("charge", resolved.charge),
        ("eps_r", resolved.eps_r),
        ("pqr", resolved.pqr),
    ):
        if supplied is not None and supplied.path is not None:
            files[role] = supplied.path
    files.update(resolved.correction_files)
    record = resolved.document.models_record
    if record is not None:
        for model_file in record.files:
            files[f"models.{model_file.kind}"] = model_file.path
            if model_file.parent is not None:
                files[f"models.{model_file.kind}.parent"] = model_file.parent
    if resolved.structure is not None:
        files["structure"] = resolved.structure.spec.source.path
        trajectory = resolved.structure.spec.ensemble.trajectory
        if trajectory is not None:
            files["trajectory"] = trajectory
    return files


def _extension_records(walk: _Walk) -> list[dict[str, str]]:
    # The case's registrations and each installed stage walked, by kind and name (section 5.3.3).
    stages = [INSTALLED_STAGES.used(name) for name in walk.artefacts]
    found = [*walk.resolved.extensions, *(each for each in stages if each is not None)]
    return [each.summary() for each in sorted(found, key=lambda each: (each.kind, each.name))]


def _manifest(walk: _Walk, *, case_text: str, case_path: Path | None) -> Manifest:
    case = walk.artefacts.get("case")
    record = walk.document.models_record
    written = walk.document.variables_record
    # Each stage states its own record, read from its own artefact: a manifest that recomputed
    # what a stage did could report a mode or a start the run did not use.
    records = merged(walk.manifest_records)
    return build(
        walk.document,
        case_text=case_text,
        case_hash=case.hash if case is not None else CaseArtefact(walk.document).hash,
        records=records,
        input_files=input_files(walk.resolved, case_path),
        base=walk.base,
        overrides=None if record is None else record.overrides,
        variables=None if written is None else written.manifest(walk.document),
        upstream=dict(walk.artefacts),
        charge_reason=None if "charge" in walk.artefacts else _charge_reason(walk),
        protonation_reason=None if "protonation" in walk.artefacts else _protonation_reason(walk),
        electrolyte=walk.resolved.electrolyte,
        contributed_deviations=tuple(walk.contributed),
        extensions=_extension_records(walk),
        digests=walk.digests,
        terms=[
            (term.name, term.clause, term.verified_by)
            for term in terms_in_force(case_model(walk.resolved))
        ],
        unknowns=walk.resolved.unknowns,
    )


def _short_of_stage_7(walk: _Walk) -> str:
    order = walk_order()
    if walk.records and "charge" in order:
        target = str(walk.records[-1].name)
        if target in order and order.index(target) > order.index("charge"):
            return f"the walk to {target!r} does not read stage 7, so it did not run it"
    return "the walk stopped before stage 7"


def _protonation_reason(walk: _Walk) -> str:
    resolved = walk.resolved
    if not resolved.protonates and not resolved.density_protonated:
        return (
            "this case supplies inputs.charge, which replaces what stage 7 makes of a protonation"
            if resolved.charge is not None
            else "this case carries no structure: section and supplies no inputs.pqr"
        )
    if not resolved.deposits_charge and not resolved.density_protonated:
        return (
            f"physics.model {resolved.model!r} declares no fixed_charge, so nothing deposits a "
            "protonation; it runs only when a walk names it, as `nanopnp stage protonation`"
        )
    return _short_of_stage_7(walk)


def _charge_reason(walk: _Walk) -> str:
    resolved = walk.resolved
    if (
        resolved.deposits_charge
        or resolved.charge is not None
        or resolved.eps_r is not None
        or resolved.derives_eps_r
    ):
        return _short_of_stage_7(walk)
    if resolved.protonates:
        return (
            f"physics.model {resolved.model!r} declares no fixed_charge, so stage 7 deposits "
            "nothing, and the case supplies neither inputs.charge nor inputs.eps_r"
        )
    return (
        "this run supplied neither inputs.charge nor inputs.eps_r and carries no structure: "
        "section and no inputs.pqr, so stage 7 had nothing to deposit or read"
    )


def stored_upstream(
    document: CaseDocument,
    *,
    store: Store,
    feeding: str = "solve",
    base: Path | None = None,
    stages: Mapping[str, FunctionStage] | None = None,
    resolved: ResolvedCase | None = None,
) -> dict[str, Artefact]:
    """Return the artefacts a walk hands feeding, read from the store without running a stage.

    Parameters
    ----------
    store
        Where the payload-writing stages' artefacts are looked up.
    base
        The directory a relative path of the case is read against.
    stages
        Stages of one's own, keyed as the walk keys them.
    resolved
        The document already resolved against ``base``, so it is not resolved again; another
        document's is refused.
    """
    walk = _keying_walk(_given(document, resolved, base), store, stages)
    for name in selected_stages(walk.resolved, feeding, stages=walk.own)[:-1]:
        # Built as the walk builds it: a mesh named by its store hash is keyed from the store.
        key = walk.keyed(name).key(walk.inputs(name))
        if walk.describe(name).key_is_artefact:
            walk.artefacts[name] = key
            continue
        _, found = walk.stored(name, key)
        if found is None:
            raise MissingUpstreamError(
                f"Stage {name!r} of case {document.name!r} produces {key.schema} "
                f"{key.short_hash}. It is not in the store at {store.root}. Run the pipeline "
                f"through {name!r} first."
            )
        walk.artefacts[name] = found
    return walk.artefacts


def stage_inputs(
    document: CaseDocument,
    stage: str,
    *,
    store: Store | None = None,
    base: Path | None = None,
    stages: Mapping[str, FunctionStage] | None = None,
    resolved: ResolvedCase | None = None,
    cancel: CancelToken | None = None,
) -> StageInputs:
    """Return what a walk hands ``stage``, building the stages it reads as the walk builds them.

    Writes no run directory; the stages' artefacts go into ``store`` as a walk's do.

    Parameters
    ----------
    base
        The directory a relative path of the case is read against.
    stages
        Stages of one's own, built as the walk builds them.
    resolved
        The document already resolved against ``base``, so it is not resolved again; another
        document's is refused.

    Raises
    ------
    UnknownStageError
        If this case does not walk ``stage``.
    nanopnp.core.stages.Cancelled
        If ``cancel`` turns true.
    """
    target = store if store is not None else Store()
    walk = _Walk(
        document=document,
        resolved=_given(document, resolved, base),
        store=target,
        arguments={},
        workspace=None,
        only=False,
        own=with_installed(stages),
        records_manifest=False,
    )
    try:
        with target.using() as walk.held:
            for name in selected_stages(walk.resolved, stage, stages=walk.own)[:-1]:
                check_cancelled(cancel, f"stage {name!r}")
                _build_stage(
                    walk, name, substitute=False, progress=None, cancel=cancel, on_solve=None
                )
            return walk.inputs(stage)
    finally:
        if walk.scratch is not None:
            # As in run_document: every payload is in the store by now.
            shutil.rmtree(walk.scratch, ignore_errors=True)


class Identity(NamedTuple):
    """What a forecast knows of one stage: the hash it keys by, and whether a walk builds it."""

    hash: str
    built: bool


class _NotBuiltPayload(Mapping[str, Path]):
    # The payload of an artefact no stage has built: any read of it is a forecast's question.

    def __init__(self, stage: str) -> None:
        self._stage = stage

    def _refuse(self) -> NotBuilt:
        return NotBuilt(self._stage)

    def __getitem__(self, key: str) -> Path:
        raise self._refuse()

    def __contains__(self, key: object) -> bool:
        raise self._refuse()

    def __iter__(self) -> Iterator[str]:
        raise self._refuse()

    def __len__(self) -> int:
        raise self._refuse()


def keyed_walk(
    resolved: ResolvedCase,
    *,
    store: Store,
    stages: Mapping[str, FunctionStage] | None = None,
    planned: set[str],
    upto: str | None = None,
    looked: dict[tuple[str, str], tuple[bool, Artefact | None]] | None = None,
) -> dict[str, Identity]:
    """Return each stage's identity for ``resolved``, running none of them.

    A stage is built unless the store or an earlier point of the same forecast holds its
    hash. ``planned`` collects the hashes the forecast builds, across points. With ``upto``,
    only that stage and its inputs are keyed, so a later stage's check does not refuse. ``looked``
    keeps what the store was found to hold of each hash, across points, so that each is read once.
    """
    # A forecast reads nothing, so it leaves the order a clean-up removes entries in alone: the
    # stages it builds read through the same unmarked store.
    walk = _keying_walk(resolved, store.unmarked(), stages)
    walk.mark = False
    identities: dict[str, Identity] = {}
    for name in selected_stages(resolved, upto, stages=walk.own):
        description = walk.describe(name)
        stage = walk.keyed(name)
        inputs = walk.inputs(name)
        try:
            key = stage.key(inputs)
        except NotBuilt:
            digest = _forecast_digest(name, stage, description, inputs, resolved, identities)
            built = digest not in planned
            planned.add(digest)
            identities[name] = Identity(digest, built)
            walk.artefacts[name] = Artefact(
                schema=description.artefact_schema,
                parameters={"forecast": digest},
                payload=_NotBuiltPayload(name),
            )
            continue
        entry = (key.schema, key.hash)
        if looked is None or entry not in looked:
            found = walk.stored(name, key)
            if looked is not None:
                looked[entry] = found
        else:
            found = looked[entry]
        held, stored = found
        walk.artefacts[name] = stored if stored is not None else _standing_in(key, name)
        built = not held and key.hash not in planned
        if not held:
            planned.add(key.hash)
        identities[name] = Identity(key.hash, built)
    return identities


def _forecast_digest(
    name: str,
    stage: Stage,
    description: StageDescription,
    inputs: StageInputs,
    resolved: ResolvedCase,
    identities: Mapping[str, Identity],
) -> str:
    # A stage that forecasts itself names everything its key reads; any other is
    # taken to read its case and every input it declares.
    if isinstance(stage, Forecastable):
        parameters: Mapping[str, Canonicalisable] = stage.forecast_parameters(inputs)
        read: dict[str, str] = {}
    else:
        case = identities.get("case")
        parameters = {"case": case.hash if case else CaseArtefact(resolved.document).hash}
        read = {
            needed: identities[needed].hash for needed in description.inputs if needed in identities
        }
    return content_hash(FORECAST_SCHEMA, {"stage": name, "parameters": dict(parameters)}, read)


def _standing_in(key: Artefact, name: str) -> Artefact:
    return Artefact(
        schema=key.schema,
        parameters=key.parameters,
        inputs=key.inputs,
        payload=_NotBuiltPayload(name),
    )


def _build_stage(
    walk: _Walk,
    name: str,
    *,
    substitute: bool,
    progress: Progress | None,
    cancel: CancelToken | None,
    on_solve: SolveHook | None,
) -> StageRecord:
    started = time.perf_counter()
    hits = walk.store.hits
    stage = walk.construct(name)
    inputs = walk.inputs(name)
    artefact = _resolve_stage(
        walk,
        stage,
        name,
        inputs,
        stage.key(inputs),
        substitute=substitute,
        progress=progress,
        cancel=cancel,
        on_solve=on_solve,
    )
    walk.artefacts[name] = artefact
    # After the artefact is recorded, and on inputs rebuilt so that the
    # stage's own artefact is present under its own name: a stage that
    # already wrote what it found into its parameters answers from there
    # rather than reading and gating its input a second time.
    own = walk.inputs(name, own=True)
    walk.contributed.extend(_contributed(stage, own))
    if walk.records_manifest and isinstance(stage, RecordsManifest):
        walk.manifest_records.append((name, stage.manifest_record(own)))
        # Refused at the stage that clashes, not after every later stage has run.
        merged(walk.manifest_records)
    record = StageRecord(
        stage=name,
        number=walk.describe(name).number,
        schema=artefact.schema,
        hash=artefact.hash,
        cached=walk.store.hits > hits,
        seconds=time.perf_counter() - started,
    )
    walk.records.append(record)
    logger.info(
        "stage %s %s %s in %.3f s",
        name,
        artefact.short_hash,
        "from the store" if record.cached else "computed",
        record.seconds,
    )
    return record


def _walk(  # noqa: PLR0913
    walk: _Walk,
    *,
    upto: str | None,
    case_text: str,
    case_path: Path | None,
    write: bool,
    progress: Progress | None,
    cancel: CancelToken | None,
    on_stage: StageHook | None,
    on_solve: SolveHook | None,
    on_artefact: ArtefactHook | None,
) -> RunResult:
    document = walk.document
    stages = selected_stages(walk.resolved, upto, stages=walk.own)
    weights = [walk.describe(name).weight for name in stages]
    total = sum(weights)
    offsets = [sum(weights[:index]) / total for index in range(len(stages) + 1)]

    for index, name in enumerate(stages):
        check_cancelled(cancel, f"stage {name!r}")
        low, high = offsets[index], offsets[index + 1]
        if on_stage is not None:
            on_stage(name, index, len(stages))
        report(progress, low, f"stage {name}")
        walk.hash_inputs(_READ_BY.get(name, ()))
        record = _build_stage(
            walk,
            name,
            substitute=walk.only and index < len(stages) - 1,
            progress=_slice(progress, low, high, name),
            cancel=cancel,
            on_solve=on_solve,
        )
        if on_artefact is not None:
            # After ``_resolve_stage`` has put the artefact in the store or found
            # it there, so a reader told this hash can read the entry at once.
            # Handed the record's values, never a key: the hook cannot reach one.
            artefact = walk.artefacts[name]
            on_artefact(name, artefact.schema, artefact.hash, record.cached)
    report(progress, 1.0, f"{len(stages)} stages complete")

    manifest = _manifest(walk, case_text=case_text, case_path=case_path)
    # A truncated walk is another record of the same case; it must not replace the
    # run record a complete walk wrote, because QR-08 reproduces from that one.
    # Complete when it walks every stage this case walks. Reaching the last one is
    # not enough: a walk runs its target's input closure, so a target
    # walked last that reads only some of the stages before it is still truncated.
    complete = stages == selected_stages(walk.resolved, None, stages=walk.own)
    directory = walk.store.run_directory(
        document.name,
        _run_key(manifest, document.physics.names),
        upto=None if complete else stages[-1],
    )
    if write:
        # The last check: a process ended while it writes could leave part of a run.
        check_cancelled(cancel, "it wrote its run directory")
    result = RunResult(
        directory=directory,
        manifest=manifest,
        artefacts=dict(walk.artefacts),
        stages=tuple(walk.records),
        store=walk.store,
        resolved=walk.resolved,
        replaced=directory.is_dir(),
    )
    if write:
        result.write()
        logger.info("run %r written to %s", document.name, result.directory)
    return result


def _run_key(manifest: Manifest, names: Mapping[str, str] | None = None) -> str:
    # The case hash does not cover input file contents; a regenerated file at the same path
    # must not overwrite the earlier run. Nor does it cover an installed extension's code.
    files = manifest.inputs.get("files")
    digests: dict[str, Canonicalisable] = {}
    if isinstance(files, Mapping):
        digests = {role: record["sha256"] for role, record in sorted(files.items())}
    keyed: dict[str, Canonicalisable] = {"case": manifest.case_hash, "files": digests}
    used = manifest.inputs.get("extensions")
    if used:
        # Only where there is one, so no run of a case without an extension moves.
        keyed["extensions"] = used
    if names:
        # The case's hash leaves the table out, so a renamed case built in memory would
        # otherwise write over its twin's folder; only where there is one, as above.
        keyed["names"] = dict(names)
    return content_hash(_RUN_KEY_SCHEMA, keyed)
