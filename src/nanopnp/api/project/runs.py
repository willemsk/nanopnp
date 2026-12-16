"""A project's runs and sweeps, their solves, and the comparisons of two runs."""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal

import yaml
from pydantic import JsonValue, ValidationError

from nanopnp.api.project.folder import (
    ProjectError,
    ProjectFolder,
    _body,
    _first_error,
    _json_object,
    _text,
)
from nanopnp.api.reproduce import Reproduction, reproduce
from nanopnp.io.project import COMPARISON_SCHEMA, RUNS_FOLDER, SWEEPS_FOLDER, ComparisonFile
from nanopnp.io.runs import RUN_RECORD_FILENAME, held_record, read_record
from nanopnp.io.store import Store, atomic_write_bytes
from nanopnp.sweep.plan import PLAN_FILENAME

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.core.stages import CancelToken, Progress

__all__ = ["ProjectRuns", "RunState"]

RunState = Literal["solved", "removed", "unsolved"]
"""A run's solve: in the store, recorded but cleaned from the store, or never reached."""


class ProjectRuns:
    """The runs and sweeps a project's studies recorded, and the comparisons between runs."""

    def __init__(self, folder: ProjectFolder) -> None:
        self._folder = folder

    def of(self, study: str) -> tuple[Path, ...]:
        """Return the run directories of one study whose record this version reads.

        A run an earlier version recorded is not listed until its study is run again.
        """
        base = self._folder.root / RUNS_FOLDER / study
        if not base.is_dir():
            return ()
        return tuple(sorted(d for d in base.iterdir() if held_record(d) is not None))

    def newest_first(self, study: str) -> tuple[Path, ...]:
        """Return a study's runs by their record's time, the newest first.

        Two records of one time keep the order of their folders' names.
        """
        return tuple(sorted(self.of(study), key=_written, reverse=True))

    def sweeps(self, study: str) -> tuple[Path, ...]:
        """Return the sweep directories of one study, each holding its plan."""
        base = self._folder.root / SWEEPS_FOLDER
        if not base.is_dir():
            return ()
        return tuple(
            sorted(
                folder
                for folder in base.iterdir()
                if (folder / PLAN_FILENAME).is_file()
                and _json_object(folder / PLAN_FILENAME).get("name") == study
            )
        )

    def member(self, sweep: Path, directory: str | Path) -> Path:
        """Return the run folder a sweep's member names.

        A relative folder is read under the sweep. An absolute one that ends in
        ``runs/<folder>/<run>`` is read as the project's own run of that place where that holds a
        run record, since a project moved or copied by hand keeps its members' old folders; any
        other is read as written.
        """
        named = Path(directory)
        if not named.is_absolute():
            return sweep / named
        parts = named.parts
        if len(parts) >= 3 and parts[-3] == RUNS_FOLDER:
            own = self._folder.root / RUNS_FOLDER / parts[-2] / parts[-1]
            if held_record(own) is not None:
                return own
        return named

    def state(self, run: str | Path) -> RunState:
        """Return whether a run's solve is in the store, cleaned from it, or never reached.

        The project's store is read first, then the store the record names: a project moved
        or copied keeps its store and its records' old folder.

        Raises
        ------
        MissingFileError
            The run's folder holds no run record.
        RunRecordError
            The run's record is not one this version reads.
        """
        record = read_record(self._run_folder(run))
        solve = record.artefacts.get("solve")
        if solve is None:
            return "unsolved"
        named = record.store
        stores = [self._folder.store(), *([Store(Path(named))] if named else [])]
        found = any(
            store.get(solve.schema_, solve.hash, mark=False) is not None for store in stores
        )
        return "solved" if found else "removed"

    def rebuild(
        self,
        run: str | Path,
        *,
        progress: Progress | None = None,
        cancel: CancelToken | None = None,
    ) -> Reproduction:
        """Walk a run's recorded case again into the project's store; return what moved.

        Every scalar the record holds is compared at the reproduction's tolerance; a drift is
        returned, not raised.

        Raises
        ------
        ReproductionError
            The run's files disagree, or its solve was served from the store.
        InputMovedError
            An input it read has changed.
        """
        return reproduce(
            self._run_folder(run), store=self._folder.store(), progress=progress, cancel=cancel
        )

    def new_comparison(self, name: str, first: str | Path, second: str | Path) -> Path:
        """Create a comparison of two of the project's runs; return its file.

        Raises
        ------
        ProjectError
            If the name is not an item name or is taken, or either folder is no run of the
            project.
        """
        self._folder.free_name("comparison", name)
        runs = (self._run_name(first), self._run_name(second))
        document = ComparisonFile(schema=COMPARISON_SCHEMA, name=name, runs=runs)
        return self._write_comparison(name, document.model_dump(by_alias=True, mode="json"))

    def comparison(self, name: str) -> ComparisonFile:
        """Read a comparison.

        Raises
        ------
        ProjectError
            If its file is missing or is not a comparison of this release.
        """
        location = self._folder.path("comparison", name)
        if not location.is_file():
            raise ProjectError(f"The project holds no comparison {name!r}.")
        try:
            return ComparisonFile.model_validate(_body(location))
        except ProjectError:
            raise
        except (ValidationError, ValueError, yaml.YAMLError) as error:
            raise ProjectError(_first_error(error), file=str(location)) from None

    def set_comparison(self, name: str, **values: JsonValue) -> ComparisonFile:
        """Set values of a comparison, as its file names them; nothing is written if refused.

        ``runs`` takes two run folders, absolute or relative to the project.

        Raises
        ------
        ProjectError
            If the comparison is missing, a key is not one of its file's, or a value is refused.
        """
        body = self.comparison(name).model_dump(by_alias=True, mode="json")
        if "runs" in values and isinstance(values["runs"], list | tuple):
            values["runs"] = [self._run_name(str(run)) for run in values["runs"]]
        for key in values:
            if key in ("schema", "name"):
                raise ProjectError(f"{key} is the comparison file's own. It is not a value to set.")
        body.update(values)
        self._write_comparison(name, body)
        return self.comparison(name)

    def _run_folder(self, run: str | Path) -> Path:
        folder = Path(run)
        folder = folder if folder.is_absolute() else self._folder.root / folder
        if not (folder / RUN_RECORD_FILENAME).is_file():
            raise ProjectError(f"{folder} holds no {RUN_RECORD_FILENAME}. It is not a run.")
        return folder

    def _run_name(self, run: str | Path) -> str:
        root = self._folder.root
        folder = self._run_folder(run).resolve()
        if root not in folder.parents:
            raise ProjectError(f"{folder} is not a run of the project at {root}.")
        return folder.relative_to(root).as_posix()

    def _write_comparison(self, name: str, body: Mapping[str, Any]) -> Path:
        # Read back before it is written: a file its reader refuses would hide the comparison.
        text = _text(body)
        try:
            ComparisonFile.model_validate(yaml.safe_load(text))
        except (ValidationError, ValueError) as error:
            raise ProjectError(f"The comparison {name!r}: {_first_error(error)}") from None
        location = self._folder.path("comparison", name)
        location.parent.mkdir(parents=True, exist_ok=True)
        atomic_write_bytes(location, text.encode("utf-8"))
        names = self._folder.names("comparison")
        if name not in names:
            names.append(name)
            self._folder.write()
        return location


def _written(directory: Path) -> float:
    # A record removed since it was listed sorts last.
    try:
        return (directory / RUN_RECORD_FILENAME).stat().st_mtime
    except OSError:
        return 0.0
