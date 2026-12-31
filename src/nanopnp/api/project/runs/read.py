"""What the files of a run and of a sweep record, each read once while it stands."""

from __future__ import annotations

import dataclasses
import json
import logging
import shutil
from collections.abc import Callable, Hashable, Iterable, Iterator, Mapping
from contextlib import contextmanager
from dataclasses import dataclass
from functools import cache, partial
from pathlib import Path
from typing import Any, cast

import yaml

from nanopnp.api.project.folder import ProjectError, ProjectFolder, _body, _holds, _json_opened
from nanopnp.core.errors import NanopnpError
from nanopnp.core.hashing import Canonicalisable, canonical, decode_floats, file_hash
from nanopnp.io.case import CaseValidationError, FieldValue
from nanopnp.io.case_paths import block_paths, schema_default
from nanopnp.io.manifest import CASE_FILENAME, MANIFEST_FILENAME
from nanopnp.io.models import (
    MODEL_KINDS,
    OWNERS,
    Kind,
    ModelKind,
    _blocks,
    _is_default,
    _put,
    _value_in,
    leaves,
    owner_of,
    read_model_file,
)
from nanopnp.io.project import FOLDERS, PROJECT_FILENAME, in_item_folder, item_folder
from nanopnp.io.runs import RUN_RECORD_FILENAME
from nanopnp.io.stamps import KEPT_RUNS, Stamped, stamp_of
from nanopnp.io.store import atomic_write_bytes
from nanopnp.io.unknowns import DENSITY_CONTINUITY, LOG_VARIABLES
from nanopnp.pipeline.run import case_project, check_run, recorded_base
from nanopnp.sweep.collect import DATASET_FILENAME
from nanopnp.sweep.plan import read_plan
from nanopnp.sweep.run import MEMBERS_DIRNAME, member_from_row

logger = logging.getLogger(__package__)


# A model's values as a study merges them, and the digests of its file and of the one it follows.
type _Read = tuple[Mapping[str, Any], tuple[str, str | None]]

_REMOVED = ".removed"
# The suffix of a deleted study's run or sweep while it is deleted.


def rename_members(sweep: Path, named: Callable[[str], str]) -> None:
    """Write a sweep's member records and its dataset with each run folder as ``named`` gives it.

    Raises
    ------
    ProjectError
        If one of the files does not read; none is then written.
    """
    for write in _member_renames(sweep, named):
        write()


def _member_renames(sweep: Path, named: Callable[[str], str]) -> list[Callable[[], object]]:
    # Each file of the sweep is read here; each call returned writes one that changes.
    found: list[Callable[[], object]] = []
    for path in sorted((sweep / MEMBERS_DIRNAME).glob("*.json")):
        with _reading(path):
            raw = decode_floats(json.loads(path.read_bytes()))
            if not isinstance(raw, dict):
                continue
            member = member_from_row(raw)
        if member.directory is not None and named(member.directory) != member.directory:
            moved = dataclasses.replace(member, directory=named(member.directory))
            found.append(partial(moved.write, path.parent))
    dataset = sweep / DATASET_FILENAME
    if not dataset.is_file():
        return found
    before = dataset.read_bytes()
    with _reading(dataset):
        document = decode_floats(json.loads(before))
    rows = document.get("rows") if isinstance(document, dict) else None
    for row in rows if isinstance(rows, list) else ():
        if isinstance(row, dict) and isinstance(directory := row.get("directory"), str):
            row["directory"] = named(directory)
    after = canonical(cast("Canonicalisable", document)) + b"\n"
    if after != before:
        found.append(partial(atomic_write_bytes, dataset, after))
    return found


@contextmanager
def _reading(path: Path) -> Iterator[None]:
    try:
        yield
    except (KeyError, TypeError, ValueError) as error:
        raise ProjectError(
            f"{path.name} is not a record that this version reads, so the runs it names keep "
            "their folders. Restore the file, or delete the sweep's folder.",
            file=str(path),
            rule=("FR-32",),
        ) from error


def _written(directory: Path) -> float:
    # A record removed since it was listed sorts last.
    try:
        return (directory / RUN_RECORD_FILENAME).stat().st_mtime
    except OSError:
        return 0.0


# The study of each sweep's plan: a plan of many points is long, and every study asks for it.
_SWEPT: Stamped[object] = Stamped()


def _swept_by(plan: Path) -> object:
    # A plan that does not open now names no study, and is opened again at the next ask.
    try:
        return _SWEPT(plan, lambda path: _swept_study(_json_opened(path)))
    except OSError:
        return None


_FINER: Stamped[frozenset[int]] = Stamped()


def _finer_points(plan: Path) -> frozenset[int]:
    # The points of each ladder of meshes in a sweep that solve another mesh than its base case's.
    def read(path: Path) -> frozenset[int]:
        if not _json_opened(path).get("ladders"):
            return frozenset()
        held = read_plan(path)
        try:
            base = held.base_case()
        except (NanopnpError, OSError, ValueError):
            # The case moved or was edited. A mesh check starts at the case's own mesh.
            return frozenset(index for ladder in held.ladders for index in ladder[1:])
        own = base.numerics.mesh.size_scale
        return frozenset(
            index
            for ladder in held.ladders
            for index in ladder
            if held.case(index, base=base).numerics.mesh.size_scale != own
        )

    try:
        return _FINER(plan, read)
    except (NanopnpError, OSError, ValueError, LookupError, TypeError):
        return frozenset()


_VARIED: Stamped[str | None] = Stamped()


def _varied(plan: Path) -> str | None:
    # The study whose file a sweep varies, None where it varies another case.
    try:
        return _VARIED(plan, _varied_study)
    except OSError:
        return None


def _varied_study(plan: Path) -> str | None:
    # A plan over a copy of a study's file records the study; any other is known by its base.
    held = _json_opened(plan)
    if isinstance(study := held.get("study"), str):
        return study
    base = held.get("base")
    return _study_at(base.get("path")) if isinstance(base, dict) else None


def _solved_study(run: Path) -> str | None:
    # The study whose file a run's record names as its case, None where it names another file.
    case = _manifest_files(run / MANIFEST_FILENAME)[0].get("case")
    return None if case is None else _study_at(str(case[0]))


def _study_at(path: object) -> str | None:
    named = Path(str(path or ""))
    return named.stem if named.parent.name == FOLDERS["study"] else None


def remove_folder(folder: Path) -> None:
    """Remove a run's or a sweep's folder, which no reader finds half gone; a failure is logged."""
    # Hidden first, in one step, so that a stop partway leaves no run half read. A folder kept
    # elsewhere by a link loses the link alone.
    try:
        if folder.is_symlink():
            folder.unlink()
        else:
            hidden = folder.with_name(f".{folder.name}{_REMOVED}")
            folder.rename(hidden)
            shutil.rmtree(hidden, ignore_errors=True)
    except OSError as error:
        logger.warning("%s was not removed: %s", folder, error)


def _swept_study(plan: Mapping[str, Any]) -> object:
    if isinstance(study := plan.get("study"), str):
        return study
    base = plan.get("base")
    path = Path(str(base.get("path", ""))) if isinstance(base, dict) else Path()
    return path.stem if path.parent.name == FOLDERS["study"] else plan.get("name")


def _files(inputs: Mapping[str, Any]) -> dict[str, tuple[Path, str]]:
    # Each file a manifest's inputs record, by role, with its digest.
    files = inputs.get("files")
    return {
        role: (Path(str(entry["path"])), str(entry["sha256"]))
        for role, entry in (files.items() if isinstance(files, Mapping) else ())
    }


def _study_layer(
    recorded: Mapping[str, Any],
    kinds: frozenset[Kind],
    given: Iterable[str],
) -> dict[str, Any]:
    # What a run's study gave the case: the recorded value of each path no model of ``kinds`` owns,
    # and of each path ``given``, that the study overrode, writes or sweeps.
    layer: dict[str, Any] = {}
    shared = _shared_blocks()
    for path, value in leaves(recorded):
        owner = owner_of(path)
        if owner in kinds or (value is None and path in _blocks()):
            continue
        within = any(path.startswith(f"{block}.") for block in shared)
        if owner == "study" and within and _is_default(path, value):
            # The default of a block that a model may bring or drop whole; written here, it would
            # hold the block after its model dropped it.
            continue
        _put(layer, path, value)
    # A block goes before the values in it.
    for path in sorted(given):
        for leaf, value in _recorded_at(recorded, path):
            if value != {} or not _holds(layer, leaf):
                _put(layer, leaf, value)
    return layer


def _recorded_at(recorded: Mapping[str, Any], path: str) -> list[tuple[str, FieldValue]]:
    # The recorded values that a path the study sets stands for: one leaf, or of a block each
    # value away from its default. None within a block the case lacked, which the study has
    # written since the run.
    cursor: Any = recorded
    parts = path.split(".")
    for depth, part in enumerate(parts, start=1):
        here = ".".join(parts[:depth])
        if part not in cursor:
            return []
        cursor = cursor[part]
        if here not in _blocks():
            return [(here, cursor)]
        if cursor is None:
            return [(here, None)] if here == path else []
    inner = [(leaf, value) for leaf, value in _within(cursor, path) if not _is_default(leaf, value)]
    return [(path, {}), *inner]


def _within(block: FieldValue, path: str) -> list[tuple[str, FieldValue]]:
    whole: dict[str, Any] = {}
    _put(whole, path, block)
    return list(leaves(whole))


def _compare_shared(
    recorded: Mapping[str, Any],
    now: Mapping[str, Any],
    found: dict[str, tuple[FieldValue, FieldValue]],
) -> None:
    # An optional block the models share that came or went whole changes the case even where each
    # value in it is its default, which the comparison leaf by leaf passes over.
    for block in _shared_blocks():
        before, after = _value_in(recorded, block), _value_in(now, block)
        if (before is None) == (after is None):
            continue
        inside = [path for path in found if path.startswith(f"{block}.")]
        kept = [path for path in inside if not _is_default(path, found[path][0])]
        if after is None:
            for path in inside:
                if path not in kept:
                    del found[path]
        else:
            kept = inside
        if not kept:
            found[block] = (before, after)


@cache
def _shared_blocks() -> tuple[str, ...]:
    # The optional blocks of the case that no model owns whole and models hold values of.
    return tuple(
        path
        for path in block_paths()
        if owner_of(path) == "study" and schema_default(path) == (True, None) and _sharers(path)
    )


@cache
def _sharers(block: str) -> frozenset[ModelKind]:
    return frozenset(
        kind for path, kind in OWNERS.items() if path.startswith(f"{block}.") and kind != "study"
    )


# What a run's own files say of it, as far as the project is compared with them. The case is left
# out: only a run whose models moved needs it, and it is most of the time and the memory.
@dataclass(frozen=True)
class _Recorded:
    directory: Path
    written: Path
    store: Path
    base: Path | None
    files: Mapping[str, tuple[Path, str]]
    overrides: tuple[str, ...]
    case_hash: str
    states_unknown: bool
    density_continuity: bool


def _run_stamp(run: Path) -> Hashable:
    return tuple(
        stamp_of(run / name) for name in (RUN_RECORD_FILENAME, MANIFEST_FILENAME, CASE_FILENAME)
    )


def _read_recorded(run: Path) -> _Recorded:
    manifest, record = check_run(run)
    overrides = manifest.inputs.get("overrides")
    switches = manifest.solver.get("physics_switches")
    return _Recorded(
        directory=run,
        written=Path(record.directory),
        store=Path(record.store or ""),
        base=recorded_base(manifest.inputs),
        files=_files(manifest.inputs),
        overrides=tuple(overrides) if isinstance(overrides, Mapping) else (),
        case_hash=manifest.case_hash,
        states_unknown=LOG_VARIABLES.rpartition(".")[2] in manifest.solver,
        # A manifest without the key is of a version that did not have the term.
        density_continuity=isinstance(switches, Mapping)
        and bool(switches.get(DENSITY_CONTINUITY.rpartition(".")[2])),
    )


_RECORDED: Stamped[_Recorded] = Stamped(_run_stamp, most=KEPT_RUNS)


def _recorded(run: Path) -> _Recorded:
    # Checked once while the run's three files stand; one that refuses is read again each time.
    return _RECORDED(run, _read_recorded)


# The files a manifest records, by role, and the folder its case's paths were read against.
type _ManifestFiles = tuple[dict[str, tuple[Path, str]], Path | None]


def _read_files(manifest: Path) -> _ManifestFiles:
    inputs = _json_opened(manifest).get("inputs")
    inputs = inputs if isinstance(inputs, dict) else {}
    return _files(inputs), recorded_base(inputs)


_MANIFEST_FILES: Stamped[_ManifestFiles] = Stamped(most=KEPT_RUNS)


def _manifest_files(manifest: Path) -> _ManifestFiles:
    # One that does not open now names no file, and is opened again at the next ask.
    try:
        return _MANIFEST_FILES(manifest, _read_files)
    except OSError:
        return {}, None


# A file's digest, kept while its stamp stands: a trajectory takes seconds to hash.
_DIGESTS: Stamped[str] = Stamped()


def _stood_at(model: Path, base: Path | None) -> bool:
    # Whether the project a recorded model stands in, by its folders' names, is the one that the
    # run's case stood in.
    root = model.parents[2]
    of_case = case_project(base)
    if of_case is not None and (not of_case.is_dir() or (of_case / PROJECT_FILENAME).is_file()):
        return root == of_case
    # The case's folder names no project: one there still, in no project, is a file beside it.
    return not model.is_file() or (root / PROJECT_FILENAME).is_file()


# The project as the runs of one call are compared with it: each model, study and parameter set
# is read once for them all, however many recorded it.
class _Now:
    def __init__(self, folder: ProjectFolder) -> None:
        self._folder = folder
        self._places = {kind: (folder.root / item_folder(kind)).resolve() for kind in MODEL_KINDS}
        self._names: dict[tuple[ModelKind, str], str | None] = {}
        self._outside: dict[tuple[ModelKind, Path, Path | None], bool] = {}
        self._models: dict[tuple[ModelKind, Path], _Read | str] = {}
        self._digests: dict[Path, str | None] = {}
        self._paths: dict[str, frozenset[str]] = {}

    def named(self, kind: ModelKind, name: str) -> str | None:
        # The model that a name a run recorded stands for now.
        if (kind, name) not in self._names:
            self._names[kind, name] = self._folder.now_named(kind, name)
        return self._names[kind, name]

    def outside(self, kind: ModelKind, path: Path, base: Path | None) -> bool:
        # Whether a model file a run recorded is one beside the project, such as a shared one or
        # another project's that its study names by its path, and no model of the project or of
        # where the project stood. ``base`` is the folder the run read its case's paths against.
        asked = (kind, path, base)
        if asked not in self._outside:
            self._outside[asked] = path.parent != self._places[kind] and (
                not in_item_folder(kind, path) or not _stood_at(path, base)
            )
        return self._outside[asked]

    def model(self, kind: ModelKind, location: Path) -> _Read | str:
        # What a study merges of a model's file, with the digests of the file and of the model it
        # follows; or its refusal.
        if (kind, location) not in self._models:
            try:
                found = read_model_file(kind, location.resolve())
            except (CaseValidationError, OSError, ValueError) as error:
                self._models[kind, location] = str(error)
            else:
                parent = None if found.parent is None else file_hash(found.parent)
                self._models[kind, location] = (found.body, (found.sha256, parent))
        return self._models[kind, location]

    def digest(self, path: Path) -> str | None:
        # A file's digest, None where none stands.
        if path not in self._digests:
            self._digests[path] = _DIGESTS(path, file_hash) if path.is_file() else None
        return self._digests[path]

    def study_paths(self, study: str) -> frozenset[str]:
        # The case paths a study's file sets itself.
        if study not in self._paths:
            try:
                body = _body(self._folder.path("study", study)) if study else {}
            except (ProjectError, OSError, ValueError, yaml.YAMLError):
                body = {}
            self._paths[study] = frozenset(path for path, _ in leaves(body))
        return self._paths[study]
