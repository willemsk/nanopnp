"""A case imported into a project as its models and study, and a project copied out whole."""

from __future__ import annotations

import copy
import dataclasses
import json
import logging
import os
import shutil
from collections.abc import Callable, Iterator, Mapping
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from nanopnp.api.case import Case
from nanopnp.api.project.folder import ProjectError, ProjectFolder, _body, _text, read_file
from nanopnp.api.project.inputs import (
    ProjectInputs,
    StagedInputs,
    is_staged,
    staging,
    sweep_csvs,
    sweep_pointing,
)
from nanopnp.api.project.runs import ProjectRuns, rename_members
from nanopnp.core.documents import load_yaml
from nanopnp.core.errors import NanopnpError
from nanopnp.core.hashing import file_hash
from nanopnp.io.case import SCHEMA
from nanopnp.io.case_paths import input_paths, moved_inputs, rewrite_inputs
from nanopnp.io.manifest import CASE_FILENAME, MANIFEST_FILENAME, Manifest
from nanopnp.io.models import (
    HEADER_KEYS,
    MODEL_KINDS,
    SCHEMAS,
    LibrarySource,
    ModelFile,
    Origin,
    read_model_file,
    split_case_layers,
)
from nanopnp.io.project import (
    ACTIONS_RECORD,
    FOLDERS,
    INPUTS_FOLDER,
    ITEM_KINDS,
    NAME_HINT,
    NOTEBOOKS_FOLDER,
    RENAMES_FILENAME,
    RUNS_FOLDER,
    STORE_FOLDER,
    SWEEPS_FOLDER,
    ItemKind,
    linked_record,
    new_identity,
    valid_name,
    write_project,
)
from nanopnp.io.results import RESULTS_FILENAME
from nanopnp.io.runs import RUN_RECORD_FILENAME, RunRecord, read_record, write_record
from nanopnp.io.store import LOCKS, Store, atomic_write_bytes
from nanopnp.pipeline.run import CORRECTIONS_DIRNAME, moved_from

__all__ = ["case_files", "export", "import_case", "importing", "model_files", "named_files"]

logger = logging.getLogger(__name__)

_RUN_FILES = ("case.yaml", "manifest.json", "run.json")


def import_case(
    folder: ProjectFolder,
    inputs: ProjectInputs,
    case: Case,
    name: str | None = None,
    *,
    link: bool = False,
) -> str:
    """Import a case as a study and the models it is made of; return the study's name.

    A case that names model files brings them along. Each input file is copied into
    ``inputs/``, or with ``link`` is left where it lies. The files are copied before the project
    is held, so another program saves to it meanwhile.

    Raises
    ------
    ProjectError
        If the name is not an item name, a deleted study of the name still has runs, a different
        file has an input's name, or the items written would resolve to another case than the
        one given.
    """
    label = name if name is not None else case.name
    if not valid_name(label):
        raise ProjectError(f"{label!r} is not an item name. {NAME_HINT} Name the study with name=.")
    with (
        staging(folder, () if link else _case_files(case)) as copies,
        importing(folder, inputs, copies, link=link) as importer,
    ):
        ProjectRuns(folder).refuse_deleted(label)
        record = case.models_record
        study = importer.split(case, label) if record is None else importer.carry(case, label)
        _verify(case, study, label)
    return label


def named_files(body: Mapping[str, Any], base: Path) -> list[Path]:
    """Return each input file a body names, a relative one beside ``base``."""
    return [base / value for value in input_paths(body).values()]


def model_files(file: ModelFile) -> list[Path]:
    """Return each input file a model's file and the files it follows name."""
    base = file.path.parent
    found = named_files(_body(file.path), base)
    # A fork's values are its source's too, which a copy from a library records.
    found += named_files(read_model_file(file.kind, file.path, rebase=False).body, base)
    if file.parent is not None:
        found += model_files(read_model_file(file.kind, file.parent))
    return found


def case_files(case: Case) -> tuple[Path, ...]:
    """Return the files that a case reads, its own file aside.

    They are its input files, and the model files that it names with those they follow.
    """
    found = _case_files(case)
    record = case.models_record
    for file in () if record is None else record.files:
        found += _followed(file)
    return tuple(dict.fromkeys(path.resolve() for path in found))


def _followed(file: ModelFile) -> list[Path]:
    # A model's file and the files it follows.
    if file.parent is None:
        return [file.path]
    return [file.path, *_followed(read_model_file(file.kind, file.parent))]


def _case_files(case: Case) -> list[Path]:
    record = case.models_record
    if record is None:
        return named_files(_raw(case), _base(case))
    found = named_files(yaml.safe_load(case.dumps(study=True)), record.base)
    for file in record.files:
        found += model_files(file)
    return found


def _base(case: Case) -> Path:
    return case.source.base if case.source.base is not None else Path.cwd()


def _raw(case: Case) -> dict[str, Any]:
    raw = load_yaml(case.source.text) if case.source.text else None
    if isinstance(raw, dict):
        return raw
    dumped: dict[str, Any] = case.model_dump(by_alias=True, mode="json", exclude_defaults=True)
    return dumped


@contextmanager
def importing(
    folder: ProjectFolder, inputs: ProjectInputs, copies: StagedInputs, *, link: bool = False
) -> Iterator[_Importer]:
    """Yield what copies items and inputs into a project, held until its index is saved.

    An error inside, or a project file that cannot be saved, leaves the folder and the index as
    they were: each new item's file and each input copied is removed, and each file told to
    :meth:`_Importer.changes` has its text again.

    Parameters
    ----------
    copies
        The inputs, staged before any project is held.
    """
    importer = _Importer(folder, inputs, copies, link=link)
    with folder.locked():
        try:
            with folder.changing():
                yield importer
                folder.index()
        except BaseException:
            # The change under way put its index back itself.
            importer.undo()
            raise


def export(
    folder: ProjectFolder, runs: ProjectRuns, destination: str | Path, *, store: bool = False
) -> Path:
    """Copy the project, as readable files, to a missing or empty folder.

    Every input an item names, and every CSV of points a sweep names, is copied into the copy's
    ``inputs/`` at its path there, with the items and sweeps that name a linked one rewritten.
    Each run's record, resolved case and manifest come with its results, each at its path in the
    report it belongs to, and the copied record names the copy's files, its case the copy's
    inputs; the store comes only with ``store``. The record of an assistant's actions comes as it
    is. The copy is written beside the destination and moved into place whole, so a refused or
    failed export leaves nothing.

    Raises
    ------
    ProjectError
        If an input is missing, two inputs take one path, or the destination holds files.
    """
    root = folder.root
    target = Path(destination).expanduser().resolve()
    if target.exists() and (not target.is_dir() or any(target.iterdir())):
        raise ProjectError(
            f"{target} is not empty. A project cannot be exported to it. Use a missing or "
            "empty folder."
        )
    if target == root or root in target.parents:
        raise ProjectError("A project cannot be exported into itself.")
    plan = _export_plan(folder)
    partial = target.with_name(f"{target.name}.partial-{os.getpid()}")
    shutil.rmtree(partial, ignore_errors=True)
    try:
        _write_export(folder, runs, partial, target, plan, store=store)
        if target.exists():
            target.rmdir()
        partial.rename(target)
    except BaseException:
        shutil.rmtree(partial, ignore_errors=True)
        raise
    return target


class _Importer:
    def __init__(
        self, folder: ProjectFolder, inputs: ProjectInputs, copies: StagedInputs, *, link: bool
    ) -> None:
        self.folder = folder
        self.inputs = inputs
        self.copies = copies
        self.link = link
        self.written: list[Path] = []
        self.replaced: dict[Path, bytes] = {}

    def changes(self, path: Path) -> None:
        # The caller is about to write ``path``, which an error puts back.
        if path in self.written or path in self.replaced:
            return
        if path.is_file():
            self.replaced[path] = path.read_bytes()
        else:
            self.written.append(path)

    def undo(self) -> None:
        for target in self.written:
            target.unlink(missing_ok=True)
        for target, held in self.replaced.items():
            atomic_write_bytes(target, held)
        self.copies.withdraw()

    def split(self, case: Case, label: str) -> Path:
        base = _base(case)
        layers = split_case_layers(
            _raw(case),
            pinned=frozenset(case.expressions),
            resolved=case.model_dump(by_alias=True, mode="json"),
        )
        paths: dict[str, str] = {}
        for kind in MODEL_KINDS:
            layer = layers[kind]
            self.rebase(layer, base, kind)
            taken = self.model_name(kind, label, {"schema": SCHEMAS[kind], "name": "", **layer})
            body = {"schema": SCHEMAS[kind], "name": taken, **layer}
            self.folder.put_item(kind, taken, body, self.written)
            paths[kind] = f"../{FOLDERS[kind]}/{taken}.yaml"
        study = layers["study"]
        self.rebase(study, base, "study")
        head: dict[str, Any] = {"schema": SCHEMA, "name": label, "models": paths}
        self.folder.put_item("study", label, {**head, **study}, self.written)
        return self.folder.path("study", label)

    def carry(self, case: Case, label: str) -> Path:
        record = case.models_record
        assert record is not None
        paths: dict[str, str] = {}
        for file in record.files:
            paths[file.kind] = self.copy_model(file)
        text = case.dumps(study=True)
        body: dict[str, Any] = yaml.safe_load(text)
        body["name"] = label
        body["models"] = paths
        self.rebase(body, record.base, "study")
        self.folder.put_item("study", label, body, self.written)
        return self.folder.path("study", label)

    def copy_model(self, file: ModelFile, *, origin: LibrarySource | None = None) -> str:
        # With ``origin``, the copy records the library it was taken from, its version and values.
        body = _body(file.path)
        if origin is not None:
            whole = read_model_file(file.kind, file.path, rebase=False)
            values = copy.deepcopy(dict(whole.body))
            self.rebase(values, file.path.parent, file.kind)
            record = Origin(origin, file.path.stem, file.version, values)
            head = {
                key: value
                for key, value in body.items()
                if key in HEADER_KEYS and key not in ("version", "origin")
            }
            rest = {key: value for key, value in body.items() if key not in HEADER_KEYS}
            body = {**head, "origin": record.summary(), **rest}
        self.rebase(body, file.path.parent, file.kind)
        if file.parent is not None:
            # A linked variant reads its parent beside it, so the parent comes along.
            parent = read_model_file(file.kind, file.parent)
            carried = self.copy_model(parent, origin=origin)
            body["variant_of"] = {**body["variant_of"], "model": Path(carried).name}
        elif file.variant_of is not None and not self.holds(file, file.variant_of.model):
            # A full copy reads nothing of its parent, and another project's model of that name is
            # not the one it was copied from: its changes would be differences from that one.
            del body["variant_of"]
        taken = self.model_name(file.kind, file.name, body)
        body["name"] = taken
        self.folder.put_item(file.kind, taken, body, self.written)
        return f"../{FOLDERS[file.kind]}/{taken}.yaml"

    def holds(self, file: ModelFile, parent: str) -> bool:
        # Whether the model a full copy names is a file of this project.
        location = (file.path.parent / parent).resolve()
        beside = (self.folder.root / FOLDERS[file.kind]).resolve()
        return location.parent == beside and location.is_file()

    def model_name(self, kind: ItemKind, wanted: str, body: Mapping[str, Any]) -> str:
        # An identical file under the name is reused; a different one takes the next free name.
        candidate, number = wanted, 1
        while True:
            existing = self.folder.path(kind, candidate)
            if not existing.is_file():
                return candidate
            if existing.read_text(encoding="utf-8") == _text({**body, "name": candidate}):
                return candidate
            number += 1
            candidate = f"{wanted}-{number}"

    def rebase(self, body: dict[str, Any], base: Path, kind: ItemKind) -> None:
        def move(_: str, value: str) -> str:
            source = Path(value)
            source = source if source.is_absolute() else base / source
            if self.link:
                return str(self.inputs.add(source, link=True))
            return self.inputs.path_for(kind, self.copies.place(source))

        rewrite_inputs(body, move)


def _verify(case: Case, study: Path, label: str) -> None:
    try:
        read = Case.load(study)
    except (NanopnpError, FileNotFoundError, ValueError) as error:
        raise ProjectError(f"The study written to {study} is not readable: {error}") from None
    before = _comparable(case)
    after = _comparable(read)
    before["name"] = after["name"] = label
    different = sorted(key for key in before if before[key] != after.get(key))
    if different:
        raise ProjectError(
            f"The items written for {case.name!r} do not resolve to the case given. They "
            f"differ in {', '.join(different)}."
        )


def _comparable(case: Case) -> dict[str, Any]:
    # An input is the same file when it has the same name: the copy is byte for byte.
    dumped: dict[str, Any] = case.model_dump(by_alias=True, mode="json")
    rewrite_inputs(dumped, lambda _, value: Path(value).name)
    return dumped


@dataclass(frozen=True)
class _Plan:
    items: dict[str, dict[str, Any] | None]
    inputs: dict[Path, str]
    # The text of each sweep file whose CSV the copy holds elsewhere, by its path in the project.
    sweeps: dict[str, str]


def _write_export(
    folder: ProjectFolder,
    runs: ProjectRuns,
    partial: Path,
    target: Path,
    plan: _Plan,
    *,
    store: bool,
) -> None:
    root = folder.root
    partial.mkdir(parents=True)
    # The copy is a project of its own, told from one that stood in its folder before.
    write_project(partial, read_file(root).model_copy(update={"identity": new_identity()}))
    for beside in (RESULTS_FILENAME, RENAMES_FILENAME):
        if (root / beside).is_file():
            shutil.copyfile(root / beside, partial / beside)
    # Behind a link lies a file that is not the project's, and the copy goes to someone else.
    if linked_record(root) is None and (root / ACTIONS_RECORD).is_file():
        (partial / ACTIONS_RECORD).parent.mkdir()
        shutil.copyfile(root / ACTIONS_RECORD, partial / ACTIONS_RECORD)
    for relative, body in plan.items.items():
        place = partial / relative
        place.parent.mkdir(parents=True, exist_ok=True)
        if body is None:
            shutil.copyfile(root / relative, place)
        else:
            place.write_bytes(_text(body).encode("utf-8"))
    for source, relative in plan.inputs.items():
        place = partial / relative
        place.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, place)
    notebooks = root / NOTEBOOKS_FOLDER
    for notebook in sorted(notebooks.glob("*.py")) if notebooks.is_dir() else []:
        (partial / NOTEBOOKS_FOLDER).mkdir(exist_ok=True)
        shutil.copyfile(notebook, partial / NOTEBOOKS_FOLDER / notebook.name)
    held = store and (root / STORE_FOLDER).is_dir()
    copied_store = target / STORE_FOLDER if held else None
    _export_runs(root, runs, partial, target, copied_store)
    sweeps = root / SWEEPS_FOLDER
    if sweeps.is_dir():
        shutil.copytree(sweeps, partial / SWEEPS_FOLDER)
        _moved_sweeps(root, partial, target)
        for relative, text in plan.sweeps.items():
            (partial / relative).write_bytes(text.encode("utf-8"))
    if held:
        shutil.copytree(
            root / STORE_FOLDER,
            partial / STORE_FOLDER,
            ignore=shutil.ignore_patterns(LOCKS),
        )


def _gathering(
    folder: ProjectFolder,
    kind: ItemKind,
    name: str,
    places: dict[str, Path],
    inputs: dict[Path, str],
) -> Callable[[str, str], str | None]:
    kept = (folder.root / INPUTS_FOLDER).resolve()

    def collect(_: str, value: str) -> str | None:
        resolved = folder.resolved(kind, value)
        if not resolved.is_file():
            raise ProjectError(f"{resolved} is named by {kind} {name!r}, and the file is missing.")
        inside = kept in resolved.parents
        relative = resolved.relative_to(kept).as_posix() if inside else resolved.name
        _take(places, f"{INPUTS_FOLDER}/{relative}", resolved)
        inputs[resolved] = f"{INPUTS_FOLDER}/{relative}"
        if inside:
            return None
        return folder.input_path(kind, folder.root / INPUTS_FOLDER / relative)

    return collect


def _export_plan(folder: ProjectFolder) -> _Plan:
    kept = (folder.root / INPUTS_FOLDER).resolve()
    inputs: dict[Path, str] = {}
    places: dict[str, Path] = {}
    items: dict[str, dict[str, Any] | None] = {}
    for kind in ITEM_KINDS:
        for name in folder.names(kind):
            location = folder.path(kind, name)
            relative = str(location.relative_to(folder.root))
            if not location.is_file():
                raise ProjectError(f"{location} is indexed, but the file does not exist.")
            body = _body(location)
            changed = rewrite_inputs(body, _gathering(folder, kind, name, places, inputs))
            items[relative] = body if changed else None
    sweeps = _sweeps_plan(folder, places, inputs)
    # A plugin's item is copied as it is, whether or not its plugin is installed: its inputs are
    # its plugin's to read, so none is gathered.
    for plugin_kind, names in folder.file.library.plugins.items():
        for name in names:
            location = folder.path(plugin_kind, name)
            if not location.is_file():
                raise ProjectError(f"{location} is indexed, but the file does not exist.")
            items[str(location.relative_to(folder.root))] = None
    # An input no item names goes at its own path, unless a linked input takes that path.
    for source in sorted(kept.rglob("*")) if kept.is_dir() else ():
        if source.is_file() and not is_staged(source):
            # Its place as listed: a link in inputs/ resolves outside the folder.
            place = f"{INPUTS_FOLDER}/{source.relative_to(kept).as_posix()}"
            _take(places, place, source.resolve())
            inputs.setdefault(source.resolve(), place)
    return _Plan(items=items, inputs=inputs, sweeps=sweeps)


def _sweeps_plan(
    folder: ProjectFolder, places: dict[str, Path], inputs: dict[Path, str]
) -> dict[str, str]:
    # Each sweep's CSV of points gathered into the copy's inputs, as an item's input is. One beside
    # the sweep files goes with them, at its own place.
    kept = (folder.root / INPUTS_FOLDER).resolve()
    beside = (folder.root / SWEEPS_FOLDER).resolve()
    texts: dict[str, str] = {}
    for study, named in sweep_csvs(folder).items():
        copies: dict[Path, Path] = {}
        for csv in named:
            if not csv.is_file():
                raise ProjectError(
                    f"{csv} is named by the sweep of the study {study!r}, and the file is missing."
                )
            if beside in csv.parents:
                copies[csv] = folder.root / SWEEPS_FOLDER / csv.relative_to(beside)
                continue
            inside = csv.relative_to(kept).as_posix() if kept in csv.parents else csv.name
            place = f"{INPUTS_FOLDER}/{inside}"
            _take(places, place, csv)
            inputs[csv] = place
            copies[csv] = folder.root / place
        text = sweep_pointing(folder, study, copies)
        if text is not None:
            texts[folder.sweep_file(study).relative_to(folder.root).as_posix()] = text
    return texts


def _export_runs(
    root: Path, runs: ProjectRuns, partial: Path, target: Path, store: Path | None
) -> None:
    base = root / RUNS_FOLDER
    if not base.is_dir():
        return
    for study in sorted(p for p in base.iterdir() if p.is_dir()):
        # Only the runs listed: one an earlier version recorded is treated as absent.
        for run in runs.of(study.name):
            record = read_record(run)
            relative = Path(RUNS_FOLDER, study.name, run.name)
            place = partial / relative
            place.mkdir(parents=True, exist_ok=True)
            for name in _RUN_FILES:
                if (run / name).is_file():
                    shutil.copyfile(run / name, place / name)
            if (run / CORRECTIONS_DIRNAME).is_dir():
                shutil.copytree(run / CORRECTIONS_DIRNAME, place / CORRECTIONS_DIRNAME)
            _moved_case(root, run, record, place, partial, target)
            files: list[str] = []
            for entry in record.files:
                result = _result_here(root, run, record, Path(entry))
                if result is None:
                    logger.warning(
                        "The copy of the run %s lacks its result %s. The file is gone from the "
                        "project's store. Rebuild the run, then export again.",
                        relative.as_posix(),
                        Path(entry).name,
                    )
                    continue
                inside = Path("results", _report_path(record, Path(entry), run))
                (place / inside).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(result, place / inside)
                files.append(str(target / relative / inside))
            copied = record.model_copy(
                update={
                    "directory": str(target / relative),
                    "files": tuple(files),
                    "store": str(store) if store is not None else None,
                }
            )
            # A study's newest run is its record's time, so the copy keeps the original's.
            written = (run / RUN_RECORD_FILENAME).stat()
            os.utime(write_record(place, copied), ns=(written.st_atime_ns, written.st_mtime_ns))


def _result_here(root: Path, run: Path, record: RunRecord, result: Path) -> Path | None:
    # A project moved or copied since the run holds the result in its own store or run folder,
    # under the place the record names from the old one.
    for was, now in ((record.store, root / STORE_FOLDER), (record.directory, run)):
        if was is not None and result.is_relative_to(was):
            own = now / result.relative_to(was)
            if own.is_file():
                return own
    return result if result.is_file() else None


def _moved_case(
    root: Path, run: Path, record: RunRecord, place: Path, partial: Path, target: Path
) -> None:
    # The copy's case names each input copied into it at its place in the copy, in case.yaml and
    # in the case its manifest embeds alike, which the run reader requires to match; the manifest's
    # hash covers neither, and its Inputs group keeps the original's paths and hashes. A project
    # moved since the run finds its inputs named where it stood.
    if not (run / MANIFEST_FILENAME).is_file() or not (run / CASE_FILENAME).is_file():
        return
    manifest = Manifest.from_document(json.loads((run / MANIFEST_FILENAME).read_bytes()))
    here = root.resolve()
    stood = (here, *moved_from(here, run, manifest, record))
    body = load_yaml(manifest.case_text)
    if isinstance(body, dict):
        # Each folder moves its own inputs in `body`, so none is skipped once one has moved any.
        moved = [moved_inputs(body, each, target, where=partial) for each in stood]
        if any(moved):
            text = yaml.safe_dump(body, sort_keys=False, allow_unicode=True)
            dataclasses.replace(manifest, case_text=text).write(place)


def _moved_sweeps(root: Path, copied: Path, target: Path) -> None:
    # Each member's run folder named at its place in the copy, in its member record and in its
    # sweep's dataset alike; a folder outside the project, or a run the copy left out, is kept.
    base = root.resolve()

    def moved(directory: str) -> str:
        if not Path(directory).is_absolute():
            return directory
        try:
            place = Path(directory).resolve().relative_to(base)
        except ValueError:
            return directory
        if not (copied / place / RUN_RECORD_FILENAME).is_file():
            return directory
        return str(target / place)

    for sweep in sorted(p for p in (copied / SWEEPS_FOLDER).iterdir() if p.is_dir()):
        rename_members(sweep, moved)


def _take(places: dict[str, Path], place: str, source: Path) -> None:
    held = places.setdefault(place, source)
    if held != source and file_hash(held) != file_hash(source):
        raise ProjectError(
            f"{held} and {source} both go to {place} in the copy. Rename one before you export."
        )


def _report_path(record: RunRecord, result: Path, run: Path) -> str:
    # A result's path in the stored report it belongs to, or in the run's results/ of a copy that
    # carries no store, so two of one name stay apart.
    report = record.artefacts.get("report")
    store = record.store
    if report is not None and store is not None:
        location = Store(store).location(report.schema_, report.hash)
        if location in result.parents:
            return result.relative_to(location).as_posix()
    results = run / "results"
    if results in result.parents:
        return result.relative_to(results).as_posix()
    return result.name
