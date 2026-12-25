"""A project's store: what its runs, sweeps and models keep in it, its size and its clean-up."""

from __future__ import annotations

import hashlib
from pathlib import Path

from nanopnp.api.case import Case
from nanopnp.api.project.folder import ProjectFolder, _json_object
from nanopnp.api.project.models import BUILD_UPTO, ProjectModels
from nanopnp.api.project.runs import ProjectRuns
from nanopnp.core.errors import NanopnpError
from nanopnp.io.case_paths import input_paths
from nanopnp.io.models import ModelKind
from nanopnp.io.project import RUNS_FOLDER, SWEEPS_FOLDER
from nanopnp.io.runs import RUN_RECORD_FILENAME, held_record, read_record
from nanopnp.io.store import StaleEntry, StoreUsage
from nanopnp.pipeline.case import resolve
from nanopnp.pipeline.run import keyed_walk, selected_stages
from nanopnp.sweep.run import MEMBERS_DIRNAME

__all__ = ["ProjectStorage"]

_REFUSED = (NanopnpError, ValueError, KeyError, OSError)


class ProjectStorage:
    """The artefacts a project's store holds, those the project keeps, and their clean-up."""

    def __init__(self, folder: ProjectFolder, models: ProjectModels) -> None:
        self._folder = folder
        self._models = models
        self._built: dict[tuple[str, str, str], tuple[str, frozenset[str]]] = {}

    def kept(self, holding: frozenset[str] = frozenset()) -> frozenset[str]:
        """Return the store digests a run record, a sweep member or a model's build names.

        Each comes with its inputs. ``holding`` adds the digests of a walk no record names, such
        as the one a window shows.
        """
        return self._kept(holding)

    def _kept(
        self, holding: frozenset[str], without: frozenset[Path] = frozenset()
    ) -> frozenset[str]:
        # ``without``: run and sweep folders read as though they were gone.
        folder = self._folder
        named: set[str] = set(holding)
        for kind, upto in BUILD_UPTO.items():
            for name in folder.names(kind):
                try:
                    case = self._models.build_case(kind, name)
                except _REFUSED:
                    continue
                named.update(self._built_stages(kind, name, upto, case))
        for name in folder.names("continuum"):
            try:
                case = self._models.charge_case(name)
            except _REFUSED:
                continue
            named.update(self._built_stages("continuum", name, "charge", case))
        for place in (folder.root / RUNS_FOLDER, folder.root / SWEEPS_FOLDER):
            if not place.is_dir():
                continue
            for path in place.rglob(RUN_RECORD_FILENAME):
                if not without.isdisjoint(path.parents):
                    continue
                # A record this version does not read names nothing: its run is treated as absent.
                record = held_record(path.parent)
                if record is not None:
                    named.update(entry.hash for entry in record.artefacts.values())
            for member in place.rglob(f"{MEMBERS_DIRNAME}/*.json"):
                if not without.isdisjoint(member.parents):
                    continue
                solution = _json_object(member).get("solution")
                if isinstance(solution, str):
                    named.add(solution)
        for run in ProjectRuns(folder).strays():
            # Not the project's until its user moves them, but no clean-up empties them first.
            named.update(entry.hash for entry in read_record(run).artefacts.values())
        return folder.store().inputs_closure(named)

    def usage(self, holding: frozenset[str] = frozenset()) -> StoreUsage:
        """Return the store's size, and the part of it the project's runs and sweeps keep."""
        return self._folder.store().usage(self.kept(holding))

    def clean(
        self,
        *,
        everything: bool = False,
        cap_bytes: int | None = None,
        holding: frozenset[str] = frozenset(),
    ) -> tuple[StaleEntry, ...]:
        """Remove stored results, least recently read first, and return what went.

        By default every result no run record, sweep member or ``holding`` names goes; with
        ``cap_bytes`` only as many of those as bring the store to that size; with
        ``everything`` every result, which a run rebuilds when it next needs it. Raises
        StoreBusy, removing nothing, while a walk in any program holds the store.
        """
        store = self._folder.store()
        if everything:
            return store.evict(keep=frozenset())
        return store.evict(keep=self.kept(holding), to_bytes=cap_bytes)

    def clear_deleted(self, *, holding: frozenset[str] = frozenset()) -> tuple[StaleEntry, ...]:
        """Remove the deleted studies' runs and sweeps, and the stored results they alone kept.

        Returns the stored results that went. A run that names no deleted study's file stays, and
        so does a run that another study's sweep names and a stored result that nothing named
        before. The names leave the project's list, so that a study may take them. Raises
        StoreBusy, removing nothing, while a walk in any program holds the store.
        """
        folder, runs = self._folder, ProjectRuns(self._folder)
        store = folder.store()
        with folder.changing() as file, store.cleaning():
            before = self.kept(holding)
            emptied = runs.remove_deleted()
            file.deleted = [name for name in file.deleted if name not in emptied]
            return store.evict_only(before - self.kept(holding))

    def deleted_bytes(self, holding: frozenset[str] = frozenset()) -> int:
        """Return what :meth:`clear_deleted` would free: the folders, and the results they keep."""
        runs = ProjectRuns(self._folder)
        sweeps = (sweep for each in runs.deleted() for sweep in each.sweeps)
        folders = frozenset((*runs.removable(), *sweeps))
        if not folders:
            return 0
        alone = self._kept(holding) - self._kept(holding, folders)
        files = (file for path in folders for file in path.rglob("*") if file.is_file())
        return self._folder.store().usage(alone).kept_bytes + sum(f.stat().st_size for f in files)

    def _built_stages(self, kind: ModelKind, name: str, upto: str, case: Case) -> frozenset[str]:
        # Keying stage 1 hashes the structure, so the identities are held until the model's
        # resolved text or one of its input files changes.
        try:
            stamp = hashlib.sha256(case.dumps().encode("utf-8"))
            for value in sorted(input_paths(case).values()):
                status = Path(value).stat()
                stamp.update(f"{value}\0{status.st_size}\0{status.st_mtime_ns}\0".encode())
            held = self._built.get((kind, name, upto))
            if held is not None and held[0] == stamp.hexdigest():
                return held[1]
            resolved = resolve(case, base=case.source.base)
            identities = keyed_walk(resolved, store=self._folder.store(), planned=set())
            walked = [
                identities[stage]
                for stage in selected_stages(resolved, upto)
                if stage in identities
            ]
        except _REFUSED:
            return frozenset()
        # A stage not built yet is keyed by a forecast, which its build replaces; the store holds
        # nothing of it to keep.
        found = frozenset(identity.hash for identity in walked if not identity.built)
        if not any(identity.built for identity in walked):
            self._built[kind, name, upto] = (stamp.hexdigest(), found)
        return found
