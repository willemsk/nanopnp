"""A finished run read back: its record checked, its case and its corrections found."""

from __future__ import annotations

import json
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

import yaml

from nanopnp.core.documents import load_yaml
from nanopnp.core.errors import MissingFileError
from nanopnp.core.hashing import Canonicalisable, decode_floats
from nanopnp.io.artefact import Artefact
from nanopnp.io.case import SCHEMA, CaseDocument, CaseValidationError, EarlierSchemaError
from nanopnp.io.case_paths import moved_inputs
from nanopnp.io.earlier import solved_earlier
from nanopnp.io.manifest import CASE_FILENAME, MANIFEST_FILENAME, Manifest, ManifestHashError
from nanopnp.io.models import MODEL_KINDS, read_mapping
from nanopnp.io.project import (
    PROJECT_FILENAME,
    RUNS_FOLDER,
    STORE_FOLDER,
    SWEEPS_FOLDER,
    in_item_folder,
    item_folder,
)
from nanopnp.io.runs import RUN_RECORD_FILENAME, RunRecord, StageRecord, read_record
from nanopnp.io.store import Store
from nanopnp.pipeline.case import loads_case, resolve
from nanopnp.pipeline.checks import check_document
from nanopnp.pipeline.run.result import CORRECTIONS_DIRNAME, RunResult

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.io.resolved import ResolvedCase


@dataclass(frozen=True)
class RecordedRun:
    """A run directory as written: its case, its manifest and its run record, without a store."""

    directory: Path
    document: CaseDocument
    manifest: Manifest
    record: RunRecord

    @property
    def stages(self) -> tuple[StageRecord, ...]:
        """The stages the run record lists, in walk order."""
        return self.record.stages

    @property
    def quantities(self) -> Mapping[str, Canonicalisable]:
        """The stage-11 quantities the run record lists; empty before stage 11."""
        return dict(self.record.quantities)


def _json_file(path: Path, what: str) -> dict[str, Canonicalisable]:
    if not path.is_file():
        raise MissingFileError(
            f"{path.parent} is not a run directory as nanopnp run writes it. It holds no "
            f"{path.name}, the {what}."
        )
    try:
        parsed = decode_floats(json.loads(path.read_text(encoding="utf-8")))
    except json.JSONDecodeError as error:
        raise ManifestHashError(f"{path} is not JSON, so it is not the {what}. {error}") from None
    if not isinstance(parsed, dict):
        raise ManifestHashError(f"{path} holds a {type(parsed).__name__}. It must hold the {what}.")
    return parsed


def read_run(
    directory: str | Path,
    *,
    project: Path | None = None,
    manifest_document: Mapping[str, Canonicalisable] | None = None,
    record_document: Mapping[str, Canonicalisable] | None = None,
) -> RecordedRun:
    """Read a run directory's case, manifest and run record.

    An input that the case names in a folder where the run's project stood earlier is read from the
    project, where it holds the file.

    Parameters
    ----------
    project
        The folder of the project that the run belongs to; the one above the run's where None.
    manifest_document, record_document
        The file's content already parsed and float-decoded by the caller, so it is read once.

    Raises
    ------
    MissingFileError
        The directory lacks ``run.json``, ``manifest.json`` or ``case.yaml``.
    RunRecordError
        The run record is not one this version reads.
    ManifestHashError
        The manifest does not reproduce its hash, the run record names another manifest, or
        ``case.yaml`` is not the case the manifest embeds.
    CaseValidationError
        The run's case is of an earlier release.
    """
    source = Path(directory)
    manifest, record = check_run(
        source, manifest_document=manifest_document, record_document=record_document
    )
    root = project_of(source) if project is None else project.resolve()
    earlier = [] if root is None else moved_from(root, source, manifest, record)
    name = str(source / CASE_FILENAME)
    try:
        document = _moved_case(manifest.case_text, earlier, root or source, name)
    except EarlierSchemaError as error:
        raise CaseValidationError(solved_earlier(error.declared, SCHEMA), file=name) from None
    return RecordedRun(directory=source, document=document, manifest=manifest, record=record)


def check_run(
    directory: str | Path,
    *,
    manifest_document: Mapping[str, Canonicalisable] | None = None,
    record_document: Mapping[str, Canonicalisable] | None = None,
) -> tuple[Manifest, RunRecord]:
    """Return a run directory's manifest and run record, checked as :func:`read_run` checks them.

    The case's text is compared with the manifest's and not validated, which takes most of
    :func:`read_run`'s time. It raises as :func:`read_run` does, but never for the case.
    """
    source = Path(directory)
    record = read_record(source, document=record_document)
    written = (
        _json_file(source / MANIFEST_FILENAME, "provenance manifest")
        if manifest_document is None
        else manifest_document
    )
    try:
        manifest = Manifest.from_document(written)
    except ManifestHashError as error:
        raise ManifestHashError(str(error), file=str(source / MANIFEST_FILENAME)) from None
    if record.manifest != manifest.hash:
        raise ManifestHashError(
            f"{source / RUN_RECORD_FILENAME} names manifest {record.manifest[:12]}, "
            f"but the manifest beside it is {manifest.hash[:12]}. The two files are of "
            "different runs. Use the files of one run."
        )
    case_path = source / CASE_FILENAME
    if not case_path.is_file():
        raise MissingFileError(
            f"{source} is not a run directory as nanopnp run writes it. It holds no "
            f"{CASE_FILENAME}, the case that the manifest records."
        )
    # The manifest's hash does not cover its case text, so the two copies are compared instead.
    text = case_path.read_bytes().decode("utf-8")
    if text != manifest.case_text:
        raise ManifestHashError(
            f"{case_path} differs from the case text in {source / MANIFEST_FILENAME}. The "
            "run writes both from one string, so someone edited one of them after the run. "
            "Restore the edited file."
        )
    return manifest, record


def _moved_case(text: str, earlier: Sequence[Path], project: Path, name: str) -> CaseDocument:
    # Each input that the case names in a folder where the project stood earlier is taken from the
    # project, where it holds the file. Any other input is read where the case names it.
    if not earlier:
        return loads_case(text, source=name)
    try:
        body = load_yaml(text)
    except yaml.YAMLError:
        # The case's own reader refuses it, and names its file.
        return loads_case(text, source=name)
    if isinstance(body, dict):
        # Each folder moves its own inputs in `body`, so none is skipped once one has moved any.
        moved = [moved_inputs(body, each, project) for each in earlier]
        if any(moved):
            return check_document(read_mapping(body, source=name), source=name)
    return loads_case(text, source=name)


def project_of(directory: Path) -> Path | None:
    """Return the folder of the project that a run's ``directory`` lies in; None for none."""
    # The project above a run's folder: by the path given first, since a runs folder may be a link
    # that leads out of its project.
    above = (*directory.absolute().parents, *directory.resolve().parents)
    found = next((each for each in above if (each / PROJECT_FILENAME).is_file()), None)
    return None if found is None else found.resolve()


def moved_from(project: Path, directory: Path, manifest: Manifest, record: RunRecord) -> list[Path]:
    """Return the folders under which a run's case may name the inputs of its moved ``project``.

    None where the run stands in the project where its record was written: its case names each
    input in its place, one of another project included, and an export names its copies anew.
    """
    written = Path(record.directory)
    here = directory.resolve()
    if here.is_relative_to(project) and written.resolve() == here:
        return []
    return earlier_projects(
        project,
        directory,
        written=written,
        store=record.store,
        base=recorded_base(manifest.inputs),
        files=recorded_files(manifest.inputs),
    )


def earlier_projects(
    project: Path,
    directory: Path,
    *,
    written: Path,
    store: str | Path | None,
    base: Path | None,
    files: Mapping[str, Path],
) -> list[Path]:
    """Return the folders that ``project`` may have stood in when it wrote a run, if not here.

    Parameters
    ----------
    directory
        The run's folder now.
    written, store
        The run's folder and its store, as the run record names them.
    base
        The directory that the run read its case's paths against (:func:`recorded_base`).
    files
        Each input file that the manifest records, by its role (:func:`recorded_files`).
    """
    # An export writes the record's folder anew and keeps the manifest's paths, and a record
    # written behind a linked runs folder names the link's target, so the paths of the store, the
    # case and the models are read too. A folder that a link leads to may stand in no project, so
    # one that is there without a project file is left out.
    linked = (project / RUNS_FOLDER).resolve()
    earlier: list[Path] = []
    behind: list[Path] = []
    here = directory.resolve()
    if here.is_relative_to(project):
        inside = here.relative_to(project).parts
        if written.parts[-len(inside) :] == inside:
            earlier.append(Path(*written.parts[: -len(inside)]))
    elif here.is_relative_to(linked):
        inside = (RUNS_FOLDER, *here.relative_to(linked).parts)
        if written.parts[-len(inside) :] == inside:
            behind.append(Path(*written.parts[: -len(inside)]))
    if store is not None and Path(store).name == STORE_FOLDER:
        behind.append(Path(store).parent)
    of_case = case_project(base)
    if of_case is not None:
        behind.append(of_case)
    earlier += [each for each in behind if not each.is_dir() or (each / PROJECT_FILENAME).is_file()]
    # Where the case names the project, a model of another folder is another project's.
    for kind in MODEL_KINDS if of_case is None else ():
        model = files.get(f"models.{kind}")
        if model is not None and in_item_folder(kind, model):
            root = model.parents[2]
            # One there still, in no project, is a file beside the project.
            if not model.is_file() or (root / PROJECT_FILENAME).is_file():
                earlier.append(root)
    return [each for each in dict.fromkeys(earlier) if each != project]


def case_project(base: Path | None) -> Path | None:
    """Return the project that a run's case stood in, by the names of its folders alone, or None.

    Parameters
    ----------
    base
        The directory that the run read its case's paths against (:func:`recorded_base`).
    """
    # A study's own folder, or that of a sweep, whose points are read beside its base case.
    if base is not None and base.name == item_folder("study"):
        return base.parent
    if base is not None and base.parent.name == SWEEPS_FOLDER:
        return base.parents[1]
    return None


def recorded_files(inputs: Mapping[str, Canonicalisable]) -> dict[str, Path]:
    """Return each file a run read, by its role in the manifest's Inputs group, as recorded."""
    files = inputs.get("files")
    return {
        role: Path(str(entry["path"]))
        for role, entry in (files.items() if isinstance(files, Mapping) else ())
        if isinstance(entry, Mapping)
    }


def recorded_base(inputs: Mapping[str, Canonicalisable]) -> Path | None:
    """Return the directory a run read its case's relative paths against, or None if unrecorded.

    Parameters
    ----------
    inputs
        A manifest's Inputs group, as :attr:`Manifest.inputs` or its document holds it.
    """
    files = inputs.get("files")
    record = files.get("case") if isinstance(files, Mapping) else None
    if isinstance(record, Mapping):
        return Path(str(record["path"])).parent
    # A sweep's member is a case held in memory, read beside the sweep's base case.
    base = inputs.get("base")
    return Path(str(base)) if base is not None else None


def held_corrections(
    directory: Path, inputs: Mapping[str, Canonicalisable] | None
) -> dict[str, Path]:
    """Return a run's own copy of each correction file its case names by path, by case key.

    A file the run keeps no copy of, as a run of an earlier version, is left out.

    Parameters
    ----------
    inputs
        A manifest's Inputs group, as :attr:`Manifest.inputs` or its document holds it.
    """
    files = inputs.get("files") if inputs is not None else None
    held: dict[str, Path] = {}
    for role, record in files.items() if isinstance(files, Mapping) else ():
        if not role.startswith("electrolyte.") or not isinstance(record, Mapping):
            continue
        # The path is written as the system the run was made on writes it.
        name = re.split(r"[\\/]", str(record["path"]))[-1]
        copy = directory / CORRECTIONS_DIRNAME / name
        if copy.is_file():
            held[role] = copy
    return held


def resolve_recorded(recorded: RecordedRun) -> ResolvedCase:
    """Resolve a recorded run's case as the run did, with the run's own correction files.

    The user's file is read only where the run keeps no copy of it.
    """
    return resolve(
        recorded.document,
        base=recorded_base(recorded.manifest.inputs),
        corrections=held_corrections(recorded.directory, recorded.manifest.inputs),
    )


def open_run(
    directory: str | Path, *, store: Store | None = None, project: Path | None = None
) -> RunResult:
    """Return a finished run with its artefacts from the store and its resolved case.

    An artefact the store no longer holds is left out of ``artefacts``. A correction file the
    case names by path is read from the run's own copy where it keeps one.

    Parameters
    ----------
    store
        Artefact store overriding the one the run record names.
    project
        The folder of the project that the run belongs to, as :func:`read_run` takes it.
    """
    recorded = read_run(directory, project=project)
    configured = recorded.record.store
    holding = store if store is not None else Store(configured or None)
    artefacts: dict[str, Artefact] = {}
    for name, entry in recorded.record.artefacts.items():
        found = holding.get(entry.schema_, entry.hash)
        if found is not None:
            artefacts[name] = found
    return RunResult(
        directory=recorded.directory,
        manifest=recorded.manifest,
        artefacts=artefacts,
        stages=recorded.stages,
        store=holding,
        resolved=resolve_recorded(recorded),
    )
