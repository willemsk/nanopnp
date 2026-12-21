"""A project's input files: copied into its ``inputs/`` or linked where they lie."""

from __future__ import annotations

import os
import shutil
from collections.abc import Callable
from pathlib import Path
from typing import Literal

from nanopnp.api.project.folder import ProjectError, ProjectFolder, _changing
from nanopnp.core.hashing import file_hash
from nanopnp.io.case_paths import input_paths, rewrite_inputs
from nanopnp.io.project import INPUTS_FOLDER, ItemKind
from nanopnp.structure.fetch import fetch_structure

__all__ = ["ProjectInputs"]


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
        if not source.is_file():
            raise ProjectError(f"{source} is not a file. It cannot be an input.")
        if link:
            return source
        target = self._folder.root / INPUTS_FOLDER / source.name
        if target.is_file():
            if target.resolve() == source or file_hash(target) == file_hash(source):
                return target
            raise ProjectError(
                f"inputs/{source.name} is a different file from {source}. Rename one of them."
            )
        target.parent.mkdir(parents=True, exist_ok=True)
        # Copied whole before it takes its name: half a file, as a full disk leaves, would be the
        # different file that refuses the next try.
        partial = target.with_name(f".{target.name}.{os.getpid()}.partial")
        try:
            shutil.copyfile(source, partial)
            partial.replace(target)
        finally:
            partial.unlink(missing_ok=True)
        return target

    def fetch(self, pdb_id: str, *, form: Literal["cif", "pdb"] = "cif") -> Path:
        """Download a deposited entry by its PDB ID into ``inputs/`` and return the file.

        Raises
        ------
        FetchError
            If the ID does not read, the databank gives no whole file, or a different file
            already has its name in ``inputs/``.
        """
        return fetch_structure(pdb_id, self._folder.root / INPUTS_FOLDER, form=form)

    def linked(self) -> tuple[Path, ...]:
        """Return each input file an item names that lies outside the project's ``inputs/``."""
        kept = (self._folder.root / INPUTS_FOLDER).resolve()
        found: dict[Path, None] = {}
        for kind, _, body in self._folder.bodies():
            for value in input_paths(body).values():
                resolved = self._folder.resolved(kind, value)
                if kept not in resolved.parents:
                    found[resolved] = None
        return tuple(sorted(found))

    @_changing
    def embed(self, path: str | Path) -> Path:
        """Copy a linked input into ``inputs/`` and make each item that names it name the copy."""
        wanted = Path(path).expanduser().resolve()
        copy = self.add(wanted)
        for kind, name, body in self._folder.bodies():
            changed = rewrite_inputs(body, self._pointing(kind, wanted, copy))
            if changed:
                self._folder.write_item(kind, name, body)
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
