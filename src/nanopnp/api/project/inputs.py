"""A project's input files: copied into its ``inputs/`` or linked where they lie."""

from __future__ import annotations

import logging
import os
import re
import secrets
import shutil
import time
from collections.abc import Callable, Iterable, Iterator, Mapping
from contextlib import contextmanager, suppress
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from nanopnp.api.project.folder import ProjectError, ProjectFolder, _body, _text
from nanopnp.core.hashing import file_hash
from nanopnp.io.case_paths import input_paths, rewrite_inputs
from nanopnp.io.project import INPUTS_FOLDER, ItemKind
from nanopnp.io.store import STALE_STAGING_SECONDS, _flush, atomic_write_bytes
from nanopnp.structure.fetch import fetch_structure
from nanopnp.sweep.document import linked_axes, linked_files

__all__ = [
    "ProjectInputs",
    "StagedInputs",
    "is_staged",
    "staging",
    "sweep_csvs",
    "sweep_pointing",
]

logger = logging.getLogger(__name__)

_STAGED = re.compile(r"\..+\.\d+(\.[0-9a-f]{8})?\.partial")
# A copy under way: the input's name, the program's id and a token; an earlier release wrote none.


def is_staged(path: Path) -> bool:
    """Return whether a file of ``inputs/`` is a copy under way, or one a killed program left."""
    return _STAGED.fullmatch(path.name) is not None


@dataclass(frozen=True)
class _Copy:
    # A source's hash and its copy, or None where a file has its name in ``inputs/`` already.
    digest: str
    partial: Path | None


class StagedInputs:
    """Input files copied into ``inputs/`` under hidden names, each given its own name later.

    A copy may take minutes and a rename does not, so :meth:`stage` runs before the project is
    held and :meth:`place` while it is.
    """

    def __init__(self, folder: ProjectFolder) -> None:
        self._inputs = folder.root / INPUTS_FOLDER
        self._copies: dict[Path, _Copy] = {}
        # The hash of each file of ``inputs/`` compared with, and its size and time at the hash.
        self._hashed: dict[Path, tuple[tuple[int, int], str]] = {}
        self._partials: list[Path] = []
        self._placed: list[Path] = []

    def stage(self, path: str | Path) -> None:
        """Copy a file and take its hash; a missing file is left for :meth:`place` to refuse."""
        source = Path(path).expanduser().resolve()
        target = self._inputs / source.name
        if source in self._copies or not source.is_file():
            return
        if target.is_file():
            if target.resolve() != source:
                self._hash(target)
                self._copies[source] = _Copy(file_hash(source), None)
            return
        self._inputs.mkdir(parents=True, exist_ok=True)
        token = secrets.token_hex(4)
        partial = target.with_name(f".{target.name}.{os.getpid()}.{token}.partial")
        self._partials.append(partial)
        shutil.copyfile(source, partial)
        # On the disk before it takes its name: an input a power cut empties keeps the name.
        _flush(partial)
        self._copies[source] = _Copy(file_hash(partial), partial)

    def place(self, path: str | Path) -> Path:
        """Give a file's copy its own name in ``inputs/`` and return it; the project is held.

        A file not staged before is copied now.

        Raises
        ------
        ProjectError
            If the file is absent, or a different file already has its name in ``inputs/``.
        """
        source = Path(path).expanduser().resolve()
        target = self._inputs / source.name
        if source not in self._copies and not source.is_file():
            raise ProjectError(f"{source} is not a file. It cannot be an input.")
        if target.is_file() and target.resolve() == source:
            return target
        self.stage(source)
        copy = self._copies[source]
        if target.is_file():
            if self._hash(target) == copy.digest:
                return target
            raise ProjectError(
                f"inputs/{source.name} is a different file from {source}. Rename one of them."
            )
        if copy.partial is None:
            # The file that had the name went since the source was compared with it.
            del self._copies[source]
            self.stage(source)
            copy = self._copies[source]
            assert copy.partial is not None
        copy.partial.replace(target)
        self._placed.append(target)
        self._copies[source] = _Copy(copy.digest, None)
        self._hashed[target] = (_stamp(target), copy.digest)
        return target

    def withdraw(self) -> None:
        """Remove each file this object placed, and no other."""
        while self._placed:
            self._placed.pop().unlink(missing_ok=True)

    def discard(self) -> None:
        """Remove each copy that did not take its name."""
        while self._partials:
            self._partials.pop().unlink(missing_ok=True)

    def clear(self) -> None:
        """Remove the copies a killed program left, known by their age."""
        for left in self._inputs.glob(".*.partial"):
            with suppress(OSError):  # another program cleared it first
                if is_staged(left) and time.time() - left.stat().st_mtime > STALE_STAGING_SECONDS:
                    left.unlink()
                    logger.info("removed %s, which a killed copy left", left)

    def _hash(self, target: Path) -> str:
        # Taken again only where the file changed since, so that a long one is read once.
        stamp = _stamp(target)
        held = self._hashed.get(target)
        if held is None or held[0] != stamp:
            held = self._hashed[target] = (stamp, file_hash(target))
        return held[1]


def _stamp(path: Path) -> tuple[int, int]:
    found = path.stat()
    return found.st_size, found.st_mtime_ns


@contextmanager
def staging(folder: ProjectFolder, sources: Iterable[str | Path]) -> Iterator[StagedInputs]:
    """Copy files beside their places in a project's ``inputs/`` before the project is held.

    At the end each copy that did not take its name is removed.
    """
    copies = StagedInputs(folder)
    copies.clear()
    try:
        for source in sources:
            copies.stage(source)
        yield copies
    finally:
        copies.discard()


def sweep_csvs(folder: ProjectFolder) -> dict[str, tuple[Path, ...]]:
    """Return the CSVs of points that each study's sweep names, there or not, by study."""
    found = {study: linked_files(folder.sweep_file(study)) for study in folder.names("study")}
    return {study: named for study, named in found.items() if named}


def sweep_pointing(folder: ProjectFolder, study: str, copies: Mapping[Path, Path]) -> str | None:
    """Return the text of a study's sweep file with its CSVs named at their copies.

    ``copies`` gives each file its place in the project. None where the sweep's names stand.
    """
    source = folder.sweep_file(study)
    body = _body(source)
    changed = False
    for axis in linked_axes(body):
        named = axis["csv"]
        copy = copies.get((source.parent / named).resolve())
        if copy is None:
            continue
        place = copy.relative_to(source.parent, walk_up=True).as_posix()
        if place != named:
            axis["csv"] = place
            changed = True
    return _text(body) if changed else None


class ProjectInputs:
    """The files a project's items read: those in its ``inputs/`` and those linked outside."""

    def __init__(self, folder: ProjectFolder) -> None:
        self._folder = folder

    def add(self, path: str | Path, *, link: bool = False) -> Path:
        """Copy a file into ``inputs/`` and return the copy, or with ``link`` return the file.

        Raises
        ------
        ProjectError
            If the file is absent, or a different file already has its name in ``inputs/``.
        """
        source = Path(path).expanduser().resolve()
        if link:
            if not source.is_file():
                raise ProjectError(f"{source} is not a file. It cannot be an input.")
            return source
        with staging(self._folder, [source]) as copies, self._folder.locked():
            return copies.place(source)

    def fetch(
        self,
        pdb_id: str,
        *,
        form: Literal["cif", "pdb"] | None = None,
        assembly: int | None = None,
        source: Literal["rcsb", "opm"] = "rcsb",
    ) -> Path:
        """Download an entry by its PDB ID into ``inputs/`` and return the file.

        It is the entry as deposited, one of its biological assemblies, or OPM's file of it,
        placed in its membrane, as :func:`nanopnp.structure.fetch.fetch_structure` says.

        Raises
        ------
        FetchError
            If the ID does not read, the source gives no whole file, or a different file
            already has its name in ``inputs/``.
        """
        return fetch_structure(
            pdb_id,
            self._folder.root / INPUTS_FOLDER,
            form=form,
            assembly=assembly,
            source=source,
        )

    def linked(self) -> tuple[Path, ...]:
        """Return each input file an item names that lies outside the project's ``inputs/``.

        A CSV of points that a study's sweep names is one.
        """
        kept = (self._folder.root / INPUTS_FOLDER).resolve()
        found: dict[Path, None] = {}
        for kind, _, body in self._folder.bodies():
            for value in input_paths(body).values():
                resolved = self._folder.resolved(kind, value)
                if kept not in resolved.parents:
                    found[resolved] = None
        for named in sweep_csvs(self._folder).values():
            found.update(dict.fromkeys(each for each in named if kept not in each.parents))
        return tuple(sorted(found))

    def embed(self, path: str | Path) -> Path:
        """Copy a linked input into ``inputs/`` and make each item that names it name the copy.

        A study's sweep that names it as its CSV of points names the copy too.
        """
        wanted = Path(path).expanduser().resolve()
        with staging(self._folder, [wanted]) as copies, self._folder.changing():
            copy = copies.place(wanted)
            for kind, name, body in self._folder.bodies():
                changed = rewrite_inputs(body, self._pointing(kind, wanted, copy))
                if changed:
                    self._folder.write_item(kind, name, body)
            for study in sweep_csvs(self._folder):
                text = sweep_pointing(self._folder, study, {wanted: copy})
                if text is not None:
                    atomic_write_bytes(self._folder.sweep_file(study), text.encode("utf-8"))
        return copy

    def path_for(self, kind: ItemKind, target: Path) -> str:
        """Return the path by which an item of ``kind`` names a file of the project's inputs."""
        return self._folder.input_path(kind, target)

    def _pointing(
        self, kind: ItemKind, wanted: Path, copy: Path
    ) -> Callable[[str, str], str | None]:
        def point(_: str, value: str) -> str | None:
            if self._folder.resolved(kind, value) == wanted:
                return self._folder.input_path(kind, copy)
            return None

        return point
