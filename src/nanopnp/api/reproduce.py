"""QR-08 made executable: re-run an archived run directory and compare its numbers."""

from __future__ import annotations

import logging
import math
import tempfile
from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.api.case import Case
from nanopnp.api.session import Session
from nanopnp.core import extensions
from nanopnp.core.errors import EXIT_GATE, NanopnpError, listed
from nanopnp.core.hashing import Canonicalisable, content_hash, decode_floats, file_hash
from nanopnp.core.stages import StageName, describe, walk_order
from nanopnp.io.artefact import FIELD_NORMS
from nanopnp.io.case import SCHEMA, CaseValidationError, EarlierSchemaError
from nanopnp.io.earlier import solved_earlier
from nanopnp.io.manifest import CASE_FILENAME, MANIFEST_FILENAME, environment
from nanopnp.io.manifest import read as read_manifest
from nanopnp.io.runs import RunRecord, read_record
from nanopnp.io.store import Store
from nanopnp.io.unknowns import DENSITY_CONTINUITY
from nanopnp.pipeline.case import resolve
from nanopnp.pipeline.extension import walked as installed_stages
from nanopnp.pipeline.run import RUN_RECORD_FILENAME, held_corrections, recorded_base

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.core.stages import CancelToken, Progress
    from nanopnp.io.artefact import Artefact
    from nanopnp.pipeline.run import RunResult

__all__ = [
    "DEFAULT_TOLERANCE",
    "Drift",
    "EnvironmentDrift",
    "InputMovedError",
    "Reproduction",
    "ReproductionError",
    "check_extensions",
    "reproduce",
]

logger = logging.getLogger(__name__)

# The schema default of numerics.nonlinear.rtol (NUM-16), the reproduction QR-08 asks for.
DEFAULT_TOLERANCE = 1e-6


class InputMovedError(NanopnpError):
    """An input file's contents differ from what the manifest recorded."""

    exit_code = EXIT_GATE


class ReproductionError(NanopnpError):
    """The run could not be reproduced, or the check could not be made honestly."""

    exit_code = EXIT_GATE


@dataclass(frozen=True)
class Drift:
    """One scalar that did not come back, and by how much."""

    path: str
    recorded: Canonicalisable
    reproduced: Canonicalisable
    relative: float | None

    def summary(self) -> dict[str, Canonicalisable]:
        """Return this drift as plain data."""
        return {
            "quantity": self.path,
            "recorded": self.recorded,
            "reproduced": self.reproduced,
            "relative": self.relative,
        }


@dataclass(frozen=True)
class EnvironmentDrift:
    """One library, interpreter, platform, extension or revision counter whose value moved."""

    key: str
    recorded: Canonicalisable
    current: Canonicalisable

    def summary(self) -> dict[str, Canonicalisable]:
        """Return this difference as plain data."""
        return {"key": self.key, "recorded": self.recorded, "current": self.current}


@dataclass(frozen=True)
class Reproduction:
    """What a reproduction attempt found.

    Parameters
    ----------
    worst
        The largest relative difference over every scalar compared, or None.
    drifts
        The scalars outside the tolerance, or unequal where they are not numbers.
    unchecked
        What the record could not be compared on, each said in words.
    """

    directory: Path
    manifest_hash: str
    run: RunResult
    quantities: Mapping[str, Canonicalisable]
    worst: float | None
    drifts: tuple[Drift, ...]
    environment: tuple[EnvironmentDrift, ...]
    tolerance: float
    upto: str | None = None
    unchecked: tuple[str, ...] = ()

    @property
    def reproduced(self) -> bool:
        """Return whether every scalar came back within tolerance."""
        return not self.drifts

    def summary(self) -> dict[str, Canonicalisable]:
        """Return the whole finding as plain data."""
        return {
            "directory": str(self.directory),
            "manifest": self.manifest_hash,
            "reproduced": self.reproduced,
            "tolerance": self.tolerance,
            "upto": self.upto,
            "worst_relative_difference": self.worst,
            "compared": len(self.quantities),
            "not_compared": list(self.unchecked),
            "drifts": [drift.summary() for drift in self.drifts],
            "environment": [difference.summary() for difference in self.environment],
            "stages": [record.summary() for record in self.run.stages],
        }


def _flatten(value: Canonicalisable, prefix: str = "") -> dict[str, Canonicalisable]:
    if isinstance(value, dict):
        flat: dict[str, Canonicalisable] = {}
        for key, item in value.items():
            flat.update(_flatten(item, f"{prefix}.{key}" if prefix else str(key)))
        return flat
    return {prefix: value}


def _relative(recorded: float, reproduced: float) -> float:
    if recorded == reproduced or (math.isnan(recorded) and math.isnan(reproduced)):
        return 0.0
    if not (math.isfinite(recorded) and math.isfinite(reproduced)):
        return math.inf
    difference = abs(reproduced - recorded)
    return difference / abs(recorded) if recorded != 0.0 else difference


GAP = "route_agreement.relative_difference"
"""A quantity that is already the relative gap between two routes to one current."""


def _gap(path: str) -> bool:
    return path == GAP or path.endswith(f".{GAP}")


def _moved(recorded: float, reproduced: float) -> float:
    # The two routes agree near rounding, so the gap's own digits are rounding noise: it is held
    # to how far it moved, as a share of the current it is already relative to (RUL-p888-1).
    if recorded == reproduced or (math.isnan(recorded) and math.isnan(reproduced)):
        return 0.0
    if not (math.isfinite(recorded) and math.isfinite(reproduced)):
        return math.inf
    return abs(reproduced - recorded)


def compare(
    recorded: Mapping[str, Canonicalisable],
    reproduced: Mapping[str, Canonicalisable],
    *,
    tolerance: float = DEFAULT_TOLERANCE,
) -> tuple[tuple[Drift, ...], float | None]:
    """Compare two quantity records; return the drifts and the worst relative difference.

    Each number is compared relative to itself, except a route agreement's relative difference,
    which is compared by how far it moved. A list is compared entry by entry, each at
    ``<path>.<index>``, and one of another length is a drift whole.
    """
    left, right = _flatten(dict(recorded)), _flatten(dict(reproduced))
    missing = sorted(set(left) - set(right))
    if missing:
        raise ReproductionError(
            f"The reproduction produced no value for {', '.join(missing)}, which the archived "
            "run recorded. The case selects what is extracted, so this is a changed case rather "
            "than a changed number."
        )

    drifts: list[Drift] = []
    worst: float | None = None
    for path, value in sorted(left.items()):
        other = right[path]
        if isinstance(value, list) and isinstance(other, list) and len(value) == len(other):
            inner, furthest = compare(
                {f"{path}.{index}": item for index, item in enumerate(value)},
                {f"{path}.{index}": item for index, item in enumerate(other)},
                tolerance=tolerance,
            )
            drifts += inner
            worst = max((each for each in (worst, furthest) if each is not None), default=None)
            continue
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            if value != other:
                drifts.append(Drift(path=path, recorded=value, reproduced=other, relative=None))
            continue
        if isinstance(other, bool) or not isinstance(other, (int, float)):
            drifts.append(Drift(path=path, recorded=value, reproduced=other, relative=None))
            continue
        measure = _moved if _gap(path) else _relative
        difference = measure(float(value), float(other))
        worst = difference if worst is None else max(worst, difference)
        if not difference <= tolerance:
            drifts.append(Drift(path=path, recorded=value, reproduced=other, relative=difference))
    return tuple(drifts), worst


def check_inputs(manifest: Mapping[str, Canonicalisable], *, where: Path) -> dict[str, Path]:
    """Re-hash every input file the manifest recorded, aborting on any that moved.

    Returns the run's own copy of each correction file that moved, by case key: a reproduction
    reads it in place of the file.
    """
    inputs = manifest.get("inputs")
    files = inputs.get("files", {}) if isinstance(inputs, dict) else {}
    if not isinstance(files, dict):
        return {}
    held = held_corrections(where, inputs if isinstance(inputs, dict) else None)
    taken: dict[str, Path] = {}
    # A study's run reads its case.yaml, the merged case the manifest embeds; the study and model
    # files it was formed from are not read again, so an edit of them moves no reproduction.
    study = any(str(role).startswith("models.") for role in files)
    for role, record in sorted(files.items()):
        if not isinstance(record, dict):
            continue
        if study and (role == "case" or str(role).startswith("models.")):
            continue
        path = Path(str(record["path"]))
        recorded = str(record["sha256"])
        if role == "case":
            # The case travelled with the run: it is `case.yaml` in the run
            # directory, and the manifest embeds its text. Its recorded path is
            # wherever it was read from, which need not still exist.
            path = where / CASE_FILENAME
        copy = held.get(role)
        moved = not path.is_file() or file_hash(path) != recorded
        if copy is not None and moved and file_hash(copy) == recorded:
            taken[role] = copy
            continue
        if not path.is_file():
            raise InputMovedError(
                # Quoted rather than ``!r``: ``repr`` of a Windows path doubles
                # every separator, so the message would name a path the reader
                # cannot open. QR-12 asks for the location, not an escaping of
                # it (VER-35).
                f"The {role!r} input '{path}' recorded in {where / MANIFEST_FILENAME} "
                "is not there. A reproduction cannot be made from an input that is gone."
            )
        found = file_hash(path)
        if found != recorded:
            raise InputMovedError(
                f"The {role!r} input '{path}' has moved. The manifest recorded sha256 "
                f"{recorded}, and the file now hashes to {found}. A reproduction against it is "
                "a different calculation reported as the same one.",
                rule=("QR-08",),
            )
    return taken


def _recorded_directory(manifest: Mapping[str, Canonicalisable]) -> Path:
    # A relative path of the case is read against the directory of the case file the run read, so
    # the reproduction reads the files the run read (QR-08); a case held in memory read the
    # working directory.
    inputs = manifest.get("inputs")
    found = recorded_base(inputs) if isinstance(inputs, Mapping) else None
    return found if found is not None else Path.cwd()


# The library's own revision counters, each a parameter of one stage's key (section 5.3.2).
_COUNTERS: Mapping[str, str] = {
    StageName.STRUCTURE: "channel_axis_revision",
    StageName.REGION: "cylinder_revision",
    StageName.SOLVE: "algorithm_revision",
}
_COUNTER_PREFIX = "revisions"


def moved_counter(
    stage: str, artefact: Artefact, recorded: str, *, upstream: Mapping[str, str]
) -> EnvironmentDrift | None:
    """Return the revision counter that alone moved a stage's own key, with both its values.

    The recorded hash is worked out again from the reproduced artefact with an earlier value of
    the counter, or with none, which a run made before the counter existed has. None where no
    earlier value gives it: the counter stood, or something else moved too.

    Parameters
    ----------
    recorded
        The content hash the run recorded for the stage.
    upstream
        The recorded hash of each upstream artefact, by its reproduced one.
    """
    counter = _COUNTERS.get(stage)
    if counter is None or artefact.hash == recorded:
        return None
    current = artefact.parameters.get(counter)
    if not isinstance(current, int):
        return None
    inputs = {name: upstream.get(value, value) for name, value in artefact.inputs.items()}
    without = {key: value for key, value in artefact.parameters.items() if key != counter}
    for earlier in (None, *range(1, current)):
        parameters = without if earlier is None else {**without, counter: earlier}
        if content_hash(artefact.schema, parameters, inputs) == recorded:
            return EnvironmentDrift(
                key=f"{_COUNTER_PREFIX}.{stage}.{counter}", recorded=earlier, current=current
            )
    return None


def _moved_counters(record: RunRecord, result: RunResult) -> tuple[EnvironmentDrift, ...]:
    held = {stage: entry.hash for stage, entry in record.artefacts.items()}
    upstream = {
        artefact.hash: held[stage] for stage, artefact in result.artefacts.items() if stage in held
    }
    found = (
        moved_counter(stage, artefact, held[stage], upstream=upstream)
        for stage, artefact in result.artefacts.items()
        if stage in held
    )
    return tuple(each for each in found if each is not None)


def _restated(
    drifts: tuple[Drift, ...], record: RunRecord, result: RunResult
) -> tuple[tuple[Drift, ...], tuple[str, ...]]:
    # A case written out whole before the density continuity's default went by a rule states the
    # default of its version, false, which its hash left out and now holds. Each key is worked out
    # again as that version took it, so a stage that anything else moved stays a drift.
    case = result.artefacts.get(StageName.CASE)
    held = {stage: entry.hash for stage, entry in record.artefacts.items()}
    if case is None or StageName.CASE not in held:
        return drifts, ()
    block, _, leaf = DENSITY_CONTINUITY.rpartition(".")
    stated = case.parameters[block]
    if not isinstance(stated, Mapping) or stated.get(leaf) is not False:
        return drifts, ()
    unstated = {key: value for key, value in stated.items() if key != leaf}
    parameters = {**case.parameters, block: unstated}
    if content_hash(case.schema, parameters, case.inputs) != held[StageName.CASE]:
        return drifts, ()
    upstream = {
        artefact.hash: held[stage] for stage, artefact in result.artefacts.items() if stage in held
    }
    proven = {f"artefacts.{StageName.CASE}"}
    for stage, artefact in result.artefacts.items():
        inputs = {name: upstream.get(value, value) for name, value in artefact.inputs.items()}
        if case.hash in artefact.inputs.values() and content_hash(
            artefact.schema, artefact.parameters, inputs
        ) == held.get(stage):
            proven.add(f"artefacts.{stage}")
    kept = tuple(each for each in drifts if each.path not in proven)
    if len(kept) == len(drifts):
        return drifts, ()
    said = listed(sorted(path.removeprefix("artefacts.") for path in proven))
    return kept, (
        f"the hashes of {said}: the run's case states {DENSITY_CONTINUITY}: false, the default "
        "of its version, which its hash left out",
    )


def _counted(item: EnvironmentDrift) -> str:
    _, stage, counter = item.key.split(".", 2)
    was = "none" if item.recorded is None else item.recorded
    return f"{counter} of the stage {stage}, from {was} to {item.current}"


def check_mesh(
    manifest: Mapping[str, Canonicalisable],
    result: RunResult,
    *,
    where: Path,
    counters: Sequence[EnvironmentDrift] = (),
) -> None:
    """Abort if the reproduced mesh is not the one the manifest recorded.

    Parameters
    ----------
    counters
        The revision counters that moved since the run; the refusal names each that keys a mesh.
    """
    group = manifest.get("geometry_and_mesh")
    recorded = group.get("content_hash") if isinstance(group, dict) else None
    artefact = result.artefacts.get("mesh")
    if recorded is None or artefact is None:
        return
    reproduced = artefact.summary.get("content_hash")
    if reproduced != recorded:
        origin = "generated" if group.get("generated") else "supplied"  # type: ignore[union-attr]
        keying = [_counted(item) for item in counters if StageName.MESH in _keyed_by([item])]
        cause = (
            f"The library has changed how it makes this geometry since the run ({'; '.join(keying)}"
            "), and a mesher can also place vertices differently on this platform. Either makes"
            if keying
            else "A mesher that places vertices differently on this platform makes"
        )
        raise InputMovedError(
            f"The {origin} mesh has moved. {where / MANIFEST_FILENAME} recorded the content hash "
            f"{recorded}, and the reproduction's mesh hashes to {reproduced}. {cause} a different "
            "calculation, reported as the same one.",
            rule=("QR-08", "WP21 D13"),
        )


def check_environment(
    manifest: Mapping[str, Canonicalisable],
) -> tuple[EnvironmentDrift, ...]:
    """Return every environment key whose value differs from this machine's."""
    recorded = manifest.get("environment")
    if not isinstance(recorded, dict):
        return ()
    current = environment()
    differences: list[EnvironmentDrift] = []
    for group in sorted(set(recorded) | set(current)):
        was, now = recorded.get(group), current.get(group)
        if not isinstance(was, dict) or not isinstance(now, dict):
            if was != now:
                differences.append(EnvironmentDrift(key=group, recorded=was, current=now))
            continue
        differences.extend(
            EnvironmentDrift(key=f"{group}.{key}", recorded=was.get(key), current=now.get(key))
            for key in sorted(set(was) | set(now))
            if was.get(key) != now.get(key)
        )
    return tuple(differences)


def check_extensions(manifest: Mapping[str, Canonicalisable]) -> tuple[EnvironmentDrift, ...]:
    """Return every extension the run used whose package, version or code has moved since.

    Raises
    ------
    ReproductionError
        If an extension the run used is not installed.
    """
    inputs = manifest.get("inputs")
    recorded = inputs.get("extensions") if isinstance(inputs, dict) else None
    if not isinstance(recorded, list):
        return ()
    extensions.load()
    differences: list[EnvironmentDrift] = []
    for entry in recorded:
        if not isinstance(entry, dict):
            continue
        if "kind" not in entry or "name" not in entry:
            raise ReproductionError(
                f"The manifest records an extension with no kind or no name: {entry!r}."
            )
        kind, name = str(entry["kind"]), str(entry["name"])
        was = {key: entry.get(key) for key in ("package", "version", "digest")}
        loaded = extensions.used(kind, name)
        if loaded is None:
            raise ReproductionError(
                f"The run used the {kind} {name!r} of {was['package']} {was['version']}, which "
                "is not installed."
            )
        now = {"package": loaded.package, "version": loaded.version, "digest": loaded.digest}
        if now != was:
            differences.append(
                EnvironmentDrift(key=f"extensions.{kind}.{name}", recorded=was, current=now)
            )
    return tuple(differences)


# The first stage whose key a case-selected extension of each kind enters; any other kind keys
# the solve first (section 5.3.3), and an installed stage keys its own artefact alone.
_FIRST_KEYED: Mapping[str, str] = {
    "pore_shape": "region",
    "mesher": "mesh",
    "charge_form": "charge",
}


def _keyed_by(moved: Sequence[EnvironmentDrift]) -> frozenset[str]:
    # Each stage whose key holds a moved extension's record or a moved counter, and each stage
    # that reads one.
    keyed: set[str] = set()
    for item in moved:
        group, kind, name = item.key.split(".", 2)
        if group == _COUNTER_PREFIX:
            keyed.add(kind)
            continue
        keyed.add(name if kind == "stage" else _FIRST_KEYED.get(kind, "solve"))
    installed = installed_stages()
    for stage in (*walk_order(), *installed):
        reads = installed[stage].describe().inputs if stage in installed else describe(stage).inputs
        if keyed.intersection(reads):
            keyed.add(stage)
    return frozenset(keyed)


FLOOR = 1e-6
"""The share of the largest of a kind that a field's number is compared against at least: the
absolute floor of NUM-16's update test, under which Newton does not resolve a field."""


def compare_norms(
    recorded: Mapping[str, Canonicalisable],
    reproduced: Mapping[str, Canonicalisable],
    *,
    tolerance: float = DEFAULT_TOLERANCE,
) -> tuple[tuple[Drift, ...], float | None]:
    """Compare the solve's recorded field norms and integrals; return the drifts and the worst.

    Each number is compared relative to itself, or to ``FLOOR`` times the largest of its kind
    over the fields where it is smaller, as Newton converges a field (NUM-16). A number on one
    side only is a drift: the model's fields changed.
    """
    left = _flatten(dict(recorded))
    right = _flatten(dict(reproduced))
    largest: dict[str, float] = {}
    for path, value in left.items():
        if isinstance(value, int | float) and not isinstance(value, bool) and math.isfinite(value):
            kind = path.rsplit(".", 1)[-1].split("_")[0]
            largest[kind] = max(largest.get(kind, 0.0), abs(float(value)))
    drifts: list[Drift] = []
    worst: float | None = None
    for path in sorted(set(left) | set(right)):
        was, now = left.get(path), right.get(path)
        where = f"{FIELD_NORMS}.{path}"
        if not isinstance(was, int | float) or not isinstance(now, int | float):
            drifts.append(Drift(path=where, recorded=was, reproduced=now, relative=None))
            continue
        kind = path.rsplit(".", 1)[-1].split("_")[0]
        scale = max(abs(float(was)), FLOOR * max(largest.get(kind, 0.0), 1.0))
        if not (math.isfinite(was) and math.isfinite(now)):
            relative = 0.0 if was == now else math.inf
        else:
            relative = abs(float(now) - float(was)) / scale
        worst = relative if worst is None else max(worst, relative)
        if relative > tolerance:
            drifts.append(Drift(path=where, recorded=was, reproduced=now, relative=relative))
    return tuple(drifts), worst


def _recorded_stages(record: RunRecord, *, where: Path) -> list[str]:
    names = [entry.name for entry in record.stages]
    if not names:
        raise ReproductionError(f"{where / RUN_RECORD_FILENAME} lists no stage the run reached.")
    return names


def _target_stage(upto: str | None, recorded: list[str], *, where: Path) -> str | None:
    last = recorded[-1]
    if upto is not None and upto not in recorded:
        raise ReproductionError(
            f"The stage upto {upto!r} is past what {where / RUN_RECORD_FILENAME} recorded. The "
            f"run stopped at {last!r} (it reached {', '.join(recorded)}), so there is nothing "
            f"recorded at {upto!r} to reproduce."
        )
    if upto is not None:
        return upto
    return None if "qoi" in recorded else last


def _compare_artefacts(
    record: RunRecord, result: RunResult, walked: Sequence[str]
) -> tuple[Drift, ...]:
    recorded = record.artefacts
    drifts: list[Drift] = []
    # A stage the record made within the walk that the reproduction did not make is a walk that
    # changed, not one that matched.
    for stage in walked:
        entry = recorded.get(stage)
        was = entry.hash if entry is not None else None
        if was is not None and stage not in result.artefacts:
            drifts.append(
                Drift(path=f"artefacts.{stage}", recorded=was, reproduced=None, relative=None)
            )
    for stage, artefact in result.artefacts.items():
        entry = recorded.get(stage)
        was = entry.hash if entry is not None else None
        if was is not None and was != artefact.hash:
            drifts.append(
                Drift(
                    path=f"artefacts.{stage}",
                    recorded=was,
                    reproduced=artefact.hash,
                    relative=None,
                )
            )
    return tuple(drifts)


def _report_environment(
    drift: Sequence[EnvironmentDrift], *, manifest_path: Path, strict: bool
) -> None:
    if drift and strict:
        named = ", ".join(f"{item.key}: {item.recorded!r} -> {item.current!r}" for item in drift)
        raise ReproductionError(
            f"The environment differs from the one recorded in {manifest_path}, and "
            f"strict_environment is set: {named}."
        )
    for item in drift:
        logger.warning(
            "The environment differs: %s recorded %r, now %r.",
            item.key,
            item.recorded,
            item.current,
        )


def _excused(
    drifts: tuple[Drift, ...],
    moved: Sequence[EnvironmentDrift],
    made: Collection[str],
    *,
    why: str,
) -> tuple[tuple[Drift, ...], tuple[str, ...]]:
    # What moved is in these stages' keys, so their hashes move by construction; a stage it does
    # not key is compared, and the numbers decide.
    keyed = _keyed_by(moved) & {*made}
    if not keyed:
        return drifts, ()
    kept = tuple(
        each
        for each in drifts
        if each.reproduced is None or each.path.removeprefix("artefacts.") not in keyed
    )
    return kept, (f"the hashes of {listed(sorted(keyed))}: {why}",)


def reproduce(
    directory: str | Path,
    *,
    store: Store | None = None,
    tolerance: float = DEFAULT_TOLERANCE,
    strict_environment: bool = False,
    upto: str | None = None,
    progress: Progress | None = None,
    cancel: CancelToken | None = None,
) -> Reproduction:
    """Re-run an archived run and compare every scalar it reported.

    Parameters
    ----------
    directory
        A run directory holding manifest.json, case.yaml and run.json.
    store
        Where the artefacts go; None runs into a temporary directory.
    tolerance
        Relative agreement every scalar must reach.
    upto
        Reproduce only up to this stage, which the record must have reached; ``None`` reproduces
        the record to its last stage.
    """
    where = Path(directory)
    manifest_path = where / MANIFEST_FILENAME
    if not manifest_path.is_file():
        raise ReproductionError(f"{manifest_path} is not there, so this is not a run directory.")
    manifest = read_manifest(manifest_path)

    case_path = where / CASE_FILENAME
    if not case_path.is_file():
        raise ReproductionError(f"{case_path} is not there, so this is not a run directory.")
    embedded = manifest.get("case")
    if isinstance(embedded, dict) and case_path.read_bytes().decode("utf-8") != embedded.get(
        "text"
    ):
        raise ReproductionError(
            f"{case_path} differs from the case text embedded in {manifest_path}. They are written "
            "from one string, so one of them has been edited since the run."
        )

    record = read_record(where)
    reached = _recorded_stages(record, where=where)
    last = _target_stage(upto, reached, where=where)
    copies = check_inputs(manifest, where=where)
    moved = check_extensions(manifest)
    drift = (*check_environment(manifest), *moved)
    _report_environment(drift, manifest_path=manifest_path, strict=strict_environment)

    with tempfile.TemporaryDirectory(prefix="nanopnp-reproduce-") as scratch:
        target = store if store is not None else Store(Path(scratch) / "store")
        session = Session(target, write=False, workspace=Path(scratch) / "work")
        try:
            case = Case.load(case_path, base=_recorded_directory(manifest))
        except EarlierSchemaError as error:
            said = solved_earlier(error.declared, SCHEMA)
            raise CaseValidationError(said, file=str(case_path)) from None
        result = session._walk(
            case,
            case_text=case.source.text,
            case_path=case.source.path,
            base=case.source.base,
            upto=last,
            progress=progress,
            cancel=cancel,
            resolved=resolve(case, base=case.source.base, corrections=copies),
        )
        solve = next((record for record in result.stages if record.name == "solve"), None)
        if solve is not None and solve.cached:
            raise ReproductionError(
                f"The solve was served from the store at {target.root} rather than re-entered. "
                "This reproduction then asserts only that a dictionary lookup is deterministic. "
                "Reproduce into a store that does not hold the run.",
                rule=("QR-08",),
            )
        if solve is None and result.stages and all(stage.cached for stage in result.stages):
            raise ReproductionError(
                f"Every stage up to {result.stages[-1].name!r} was served from the store at "
                f"{target.root} rather than re-entered. This reproduction then compares the "
                "record with itself. Reproduce into a store that does not hold the run.",
                rule=("QR-08",),
            )
        counters = _moved_counters(record, result)
        _report_environment(counters, manifest_path=manifest_path, strict=strict_environment)
        check_mesh(manifest, result, where=where, counters=counters)
        walked = reached if last is None else reached[: reached.index(last) + 1]
        made = {*walked, *result.artefacts}
        stage_drifts, unchecked = _excused(
            _compare_artefacts(record, result, walked),
            moved,
            made,
            why="the record of an extension the run used has moved, and it is in their keys",
        )
        stage_drifts, uncounted = _excused(
            stage_drifts,
            counters,
            made,
            why="a revision counter of the library has moved since the run, and it is in their "
            f"keys ({'; '.join(_counted(item) for item in counters)})",
        )
        stage_drifts, restated = _restated(stage_drifts, record, result)
        unchecked += uncounted + restated
        for each in unchecked:
            logger.warning("%s: %s", where, each)
        # A walk stopped short of the record's that did not run stage 7 records why it did not,
        # not what the record's stage 7 made, so its charge group has nothing to compare.
        charge_drifts: tuple[Drift, ...] = ()
        charge_worst: float | None = None
        if last is None or last == reached[-1] or "charge" in result.artefacts:
            was_charge = decode_floats(manifest.get("charge", {}))
            charge_drifts, charge_worst = compare(
                {"charge": was_charge if isinstance(was_charge, dict) else {}},
                {"charge": dict(result.manifest.charge)},
                tolerance=tolerance,
            )
        recorded: Mapping[str, Canonicalisable] = {}
        quantity_drifts: tuple[Drift, ...] = ()
        quantity_worst: float | None = None
        if "qoi" in result.artefacts:
            held = dict(record.quantities)
            if not held:
                raise ReproductionError(
                    f"{where / RUN_RECORD_FILENAME} records no quantities although the run "
                    "reached the qoi stage. There is no number for a reproduction to compare."
                )
            recorded = held
            quantity_drifts, quantity_worst = compare(
                recorded, result.quantities, tolerance=tolerance
            )
        # The solve's key covers its inputs, not the state it reached: the fields' norms are the
        # numbers a reproduction stopped at its solve compares.
        norm_drifts: tuple[Drift, ...] = ()
        norm_worst: float | None = None
        held_norms = dict(record.field_norms)
        if "solve" in result.artefacts and held_norms:
            norm_drifts, norm_worst = compare_norms(
                held_norms, result.field_norms, tolerance=tolerance
            )
        elif "solve" in result.artefacts:
            unchecked += (
                "the solve's state: the record was written before the solve recorded its "
                "fields' norms, so no number of the solve is compared",
            )
            logger.warning("%s: %s", where, unchecked[-1])
        drifts = stage_drifts + charge_drifts + quantity_drifts + norm_drifts
        found = [value for value in (charge_worst, quantity_worst, norm_worst) if value is not None]
        worst = max(found) if found else None

    reproduction = Reproduction(
        directory=where,
        manifest_hash=str(manifest.get("hash", "")),
        run=result,
        quantities=recorded,
        worst=worst,
        drifts=drifts,
        environment=(*drift, *counters),
        tolerance=tolerance,
        upto=last,
        unchecked=unchecked,
    )
    logger.info(
        "reproduced %s: %d quantities, worst relative difference %s",
        where,
        len(_flatten(dict(recorded))),
        "none compared" if worst is None else f"{worst:.3e}",
    )
    return reproduction
