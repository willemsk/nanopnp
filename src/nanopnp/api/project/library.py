"""A project's library of models: its own, the user's, and the ones nanopnp ships."""

from __future__ import annotations

import copy
from collections.abc import Callable, Iterable, Mapping, Sequence
from contextlib import AbstractContextManager, nullcontext, suppress
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

from pydantic_core import to_jsonable_python

from nanopnp.api.project.folder import (
    ProjectError,
    ProjectFolder,
    _body,
    _changing,
    _delete,
    _holds,
    create_folder,
    discard_folder,
    open_folder,
)
from nanopnp.api.project.inputs import ProjectInputs, StagedInputs, staging
from nanopnp.api.project.models import ProjectModels, _listed
from nanopnp.api.project.studies import ProjectStudies
from nanopnp.api.project.transfer import (
    _followed,
    _Importer,
    importing,
    model_files,
    named_files,
)
from nanopnp.core.errors import NanopnpError
from nanopnp.core.paths import PRESETS_DIR, library_root
from nanopnp.io.case import FieldValue
from nanopnp.io.case_paths import input_paths, read_default, rewrite_inputs, schema_default
from nanopnp.io.models import (
    LIBRARY_SOURCES,
    MODEL_KINDS,
    SCHEMAS,
    LibrarySource,
    ModelKind,
    Origin,
    _put,
    _value_in,
    leaves,
    read_model_file,
)
from nanopnp.io.project import (
    INPUTS_FOLDER,
    ITEM_KINDS,
    PROJECT_FILENAME,
    valid_name,
    write_project,
)
from nanopnp.io.store import atomic_write_bytes

__all__ = ["LibraryModel", "ProjectLibrary", "Update"]

ModelSource = Literal["project", LibrarySource]
"""Where a model is kept: the project, the user's own library, or the models nanopnp ships."""

type Around = Callable[[], AbstractContextManager[object]]
"""What a call enters about its change alone, with the project held and its inputs copied."""

# What a refusal calls each library.
_CALLED: Mapping[LibrarySource, str] = {"user": "Your library", "presets": "nanopnp's own library"}


@dataclass(frozen=True)
class LibraryModel:
    """One model of the project, the user's library or the shipped models.

    Parameters
    ----------
    version
        A library's model's own, 0 where its file holds none; None for a model of the project.
    origin
        The source outside its folder the model was taken from, or None.
    newer
        Whether the source of a project's model has changed since it was taken.
    """

    source: ModelSource
    kind: ModelKind
    name: str
    version: int | None = None
    origin: Origin | None = None
    newer: bool = False

    def summary(self) -> dict[str, Any]:
        """Return this record as plain data."""
        return {
            "source": self.source,
            "kind": self.kind,
            "name": self.name,
            "version": self.version,
            "origin": None if self.origin is None else self.origin.summary(),
            "newer": self.newer,
        }


@dataclass(frozen=True)
class Update:
    """What the source of a taken model has changed since the model was taken.

    Parameters
    ----------
    version
        The source's version now.
    rows
        Each value the source changed, as its case path, its value when the model was taken, the
        project's now and the source's now, None where one holds none.
    """

    version: int
    rows: tuple[tuple[str, FieldValue, FieldValue, FieldValue], ...]

    def summary(self) -> dict[str, Any]:
        """Return this record as plain data."""
        keys = ("path", "taken", "here", "there")
        return {
            "version": self.version,
            "rows": [dict(zip(keys, row, strict=True)) for row in self.rows],
        }


class ProjectLibrary:
    """The models a project may use: its own, the user's library's and the shipped ones.

    The user's library is a project folder that holds models and no study, in the user's nanopnp
    folder, in the folder the user's settings name or at ``$NANOPNP_LIBRARY``. The shipped models
    are read and never written.
    """

    def __init__(
        self,
        folder: ProjectFolder,
        inputs: ProjectInputs,
        models: ProjectModels,
        studies: ProjectStudies,
    ) -> None:
        self._folder = folder
        self._inputs = inputs
        self._models = models
        self._studies = studies

    def models(self, source: ModelSource | None = None) -> tuple[LibraryModel, ...]:
        """Return the models of one source, or of all three, the project's first.

        A model whose file is refused is listed with no origin, and refused where it is used.

        Raises
        ------
        ProjectError
            If the project file of the user's library is refused.
        """
        sources: Sequence[ModelSource] = (
            ("project", *LIBRARY_SOURCES) if source is None else (source,)
        )
        return tuple(model for each in sources for model in self._listed(each))

    def take(
        self,
        source: LibrarySource,
        kind: ModelKind,
        name: str,
        *,
        study: str | None = None,
        around: Around = nullcontext,
    ) -> str:
        """Copy a library's model into the project with its inputs; return the name it has there.

        The copy records its source, the source's version and its values, by which
        :meth:`update` later says what the source changed. The same model taken again is the
        one the project holds; where the project holds a different one of its name, the copy
        takes the next free name, as ``<name>-2``. A fork brings the model it follows.

        Parameters
        ----------
        study
            A study that names the copy from then on, in the same change.
        around
            Entered about the change, so that a caller reads what stands before and after it.

        Raises
        ------
        ProjectError
            If the library holds no such model, the project holds a different input file of
            one's name, or it holds no such study; nothing is then written.
        CaseValidationError
            If the model's file is refused, or the study with it; nothing is then written.
        """
        library = self._opened(source)
        if library is None or name not in library.names(kind):
            raise ProjectError(f"{_CALLED[source]} holds no {kind} model {name!r}.")
        if study is not None and study not in self._folder.names("study"):
            raise ProjectError(f"The project holds no study {study!r}.")
        self._refuse_itself(library)
        found = read_model_file(kind, library.path(kind, name))
        with (
            staging(self._folder, model_files(found)) as copies,
            importing(self._folder, self._inputs, copies) as importer,
            around(),
        ):
            taken = Path(importer.copy_model(found, origin=source)).stem
            if study is not None:
                importer.changes(self._folder.path("study", study))
                self._studies.set_value(study, f"models.{kind}", taken)
        return taken

    def differences(
        self, kind: ModelKind, name: str, other: str, *, source: ModelSource = "project"
    ) -> tuple[tuple[str, FieldValue, FieldValue], ...]:
        """Return each value in which a model of ``source`` differs from one of the project.

        Each row is the case path, the value of the project's model ``name`` and that of
        ``other``. A fork is read with its source's values, and a value a model leaves out as
        the case file's default, None where there is none. An input is compared by its path.

        Raises
        ------
        ProjectError
            If the project holds no model ``name``, or the source no model ``other``.
        CaseValidationError
            If either model's file is refused.
        """
        self._models._held(kind, name)
        folder = self._folder if source == "project" else self._opened(source)
        if folder is None or other not in folder.names(kind):
            called = "The project" if source == "project" else _CALLED[source]
            raise ProjectError(f"{called} holds no {kind} model {other!r}.")
        here = read_model_file(kind, self._folder.path(kind, name), rebase=False).body
        there = read_model_file(kind, folder.path(kind, other), rebase=False).body
        if folder is not self._folder:
            there = self._as_taken(kind, there)
        paths = dict.fromkeys(path for body in (here, there) for path, _ in leaves(body))
        rows = ((path, _read_at(here, path), _read_at(there, path)) for path in paths)
        return tuple(row for row in rows if row[1] != row[2])

    def save(
        self,
        kind: ModelKind,
        name: str,
        *,
        as_name: str | None = None,
        replace: bool = False,
        around: Around = nullcontext,
    ) -> Path:
        """Save a model of the project to the user's library with its inputs; return its file.

        The saved model holds every value itself, a fork's with its source's. It is version 1,
        or with ``replace`` one more than the model it replaces. The project's model records the
        saved one as its source. The library is made at the first save.

        Parameters
        ----------
        as_name
            The name in the library; the model's own when None.
        replace
            Whether to replace a model of that name in the library.
        around
            Entered about the change of the library, which is held too. A library that this save
            makes stands by then, with its project file alone.

        Raises
        ------
        ProjectError
            If the project holds no such model, the name is refused or is taken without
            ``replace``, or the library holds a different input file of one's name.
        CaseValidationError
            If the model's file, or the one it replaces, is refused.

        A save that fails for any reason leaves the library and the project as they were.
        """
        wanted = name if as_name is None else as_name
        root = library_root()
        # Held for a moment, to read the model as it is now.
        with self._folder.changing():
            self._models._held(kind, name)
            location = self._folder.path(kind, name)
            found = read_model_file(kind, location, rebase=False)
            library = self._opened("user")
            self._refuse_itself(library)
        existed = root.is_dir()
        made = False
        try:
            if library is None:
                library = create_folder(root, "library")
                made = True
            # Copied before the project and the library are held.
            with staging(library, named_files(found.body, location.parent)) as copies:
                return self._save(
                    library, copies, kind, name, wanted, replace=replace, around=around
                )
        except BaseException:
            # Another program may have saved to the library since it was made here: it then stays.
            if made and discard_folder(root) and not existed:
                with suppress(OSError):
                    root.rmdir()
            raise

    @_changing
    def _save(
        self,
        library: ProjectFolder,
        copies: StagedInputs,
        kind: ModelKind,
        name: str,
        wanted: str,
        *,
        replace: bool,
        around: Around,
    ) -> Path:
        self._models._held(kind, name)
        location = self._folder.path(kind, name)
        found = read_model_file(kind, location, rebase=False)
        exposes = _listed(location, _body(location))
        values = copy.deepcopy(dict(found.body))
        held = location.read_bytes()
        with library.locked():
            # A first save of another program that failed took its library away, still empty, after
            # this save opened it.
            gone = not (library.root / PROJECT_FILENAME).is_file()
            if gone and not any(library.names(each) for each in ITEM_KINDS):
                library.root.mkdir(parents=True, exist_ok=True)
                write_project(library.root, library.file)
        try:
            # The library is held from the look at the name, so that no other save takes it, until
            # the project's model names the saved one.
            with (
                library.locked(),
                around(),
                importing(library, ProjectInputs(library), copies) as importer,
            ):
                # A fork put there by hand is checked against the saved values as the others are.
                library.index()
                version = 1
                if not valid_name(wanted):
                    library.free_name(kind, wanted)
                elif not library.path(kind, wanted).is_file():
                    # A name the index holds whose file was removed by hand is free again.
                    pass
                elif replace:
                    version += read_model_file(kind, library.path(kind, wanted)).version
                else:
                    raise ProjectError(
                        f"Your library already holds a {kind} model named {wanted}. Choose "
                        "another name, or replace the model."
                    )
                importer.rebase(values, location.parent, kind)
                importer.changes(library.path(kind, wanted))
                written = ProjectModels(library)._checked_write(
                    kind,
                    wanted,
                    {
                        "schema": SCHEMAS[kind],
                        "name": wanted,
                        "version": version,
                        **({} if exposes is None else {"exposes": exposes}),
                        **values,
                    },
                )
                taken = self._as_taken(kind, found.body)
                self._record(kind, name, Origin("user", wanted, version, taken))
        except BaseException:
            if location.read_bytes() != held:
                atomic_write_bytes(location, held)
            raise
        return written

    def update(self, kind: ModelKind, name: str) -> Update | None:
        """Return what the source of a taken model changed since it was taken, or None.

        It is None where the model was taken from no library, where the source is gone, and where
        the source holds the values it had. A source renamed in its library is still the source. A
        value edited in the project is no change of the source's, and neither are the contents of
        an input file under its old name.

        Raises
        ------
        ProjectError
            If the project holds no such model.
        CaseValidationError
            If the model's file or its source's is refused.
        """
        self._models._held(kind, name)
        found = read_model_file(kind, self._folder.path(kind, name), rebase=False)
        origin = found.origin
        location = None if origin is None else self._source(kind, origin)
        if origin is None or location is None:
            return None
        source = read_model_file(kind, location, rebase=False)
        there = self._as_taken(kind, source.body)
        paths = dict.fromkeys(path for body in (there, origin.values) for path, _ in leaves(body))
        rows = tuple(
            (path, _value_in(origin.values, path), _value_in(found.body, path), now)
            for path in paths
            if (now := _value_in(there, path)) != _value_in(origin.values, path)
        )
        return Update(source.version, rows) if rows else None

    def updates(self) -> tuple[tuple[LibraryModel, ...], dict[str, str]]:
        """Return the project's models whose source has changed, and why any could not be read.

        The second holds a sentence for each refusal: under a library's name where the library is
        refused, whether or not a model was taken from it, and under ``<kind>/<name>`` where a
        model of the project, or the one it was taken from, is.
        """
        refused: dict[str, str] = {}
        for source in LIBRARY_SOURCES:
            try:
                self._opened(source)
            except (NanopnpError, ValueError, OSError) as error:
                refused[source] = str(error)
        return tuple(model for model in self._listed("project", refused) if model.newer), refused

    def take_update(
        self,
        kind: ModelKind,
        name: str,
        paths: Iterable[str] | None = None,
        *,
        around: Around = nullcontext,
    ) -> None:
        """Write what :meth:`update` lists into the project's model: every row, or those named.

        Every other value stays as it is, one edited in the project among them. A row that
        names another input file brings that file into the project. The model then records the
        written values as taken, and the source's version once no row is left.

        Parameters
        ----------
        around
            Entered about the change, and not where the update lists nothing to write.

        Raises
        ------
        ProjectError
            If the project holds no such model, a path is no row of the update, or the project
            holds a different input file of one's name; nothing is then written.
        CaseValidationError
            If the updated model is refused; nothing is then written.
        """
        named = None if paths is None else list(paths)
        # Held for a moment, to read the model as it is now; the inputs are copied after that.
        with self._folder.changing():
            source, _, chosen = self._chosen(kind, name, named)
            if source is None or not chosen:
                return
            body = read_model_file(kind, source, rebase=False).body
            sources = _inputs_at(body, source.parent, chosen)
        with (
            staging(self._folder, sources) as copies,
            importing(self._folder, self._inputs, copies) as importer,
            around(),
        ):
            self._write_update(importer, kind, name, named)

    def source_files(
        self, kind: ModelKind, name: str, paths: Iterable[str] | None = None
    ) -> tuple[Path, ...]:
        """Return the files of the user's library that a taken model is read from.

        They are its source's file, those that the source follows and the inputs they name. It is
        empty where the model was taken from no library, its source is gone, or its source is a
        shipped model.

        Parameters
        ----------
        paths
            Values that :meth:`update` lists: of the inputs, only those at these values, which
            :meth:`take_update` reads.

        Raises
        ------
        ProjectError
            If the project holds no such model.
        CaseValidationError
            If the model's file or its source's is refused.
        """
        self._models._held(kind, name)
        origin = read_model_file(kind, self._folder.path(kind, name), rebase=False).origin
        if origin is None or origin.library != "user":
            return ()
        location = self._source(kind, origin)
        if location is None:
            return ()
        source = read_model_file(kind, location, rebase=False)
        inputs = (
            model_files(source)
            if paths is None
            else _inputs_at(source.body, location.parent, list(paths))
        )
        return tuple(dict.fromkeys(each.resolve() for each in (*_followed(source), *inputs)))

    def _chosen(
        self, kind: ModelKind, name: str, paths: Sequence[str] | None
    ) -> tuple[Path | None, Update | None, list[str]]:
        # The source's file, what it changed, and the rows of it to write.
        update = self.update(kind, name)
        listed = [] if update is None else [path for path, *_ in update.rows]
        chosen = listed if paths is None else list(dict.fromkeys(paths))
        unknown = [path for path in chosen if path not in listed]
        if unknown:
            raise ProjectError(
                f"The update of {kind} model {name!r} lists no {' and no '.join(unknown)}.",
                case_paths=tuple(unknown),
            )
        if update is None:
            return None, None, []
        origin = read_model_file(kind, self._folder.path(kind, name), rebase=False).origin
        assert origin is not None
        return self._source(kind, origin), update, chosen

    def _write_update(
        self, importer: _Importer, kind: ModelKind, name: str, paths: Sequence[str] | None
    ) -> None:
        location, update, chosen = self._chosen(kind, name, paths)
        if location is None or update is None or not chosen:
            return
        listed = {path: there for path, _, _, there in update.rows}
        body = _body(self._folder.path(kind, name))
        origin = Origin(**body["origin"])
        found = read_model_file(kind, self._folder.path(kind, name), rebase=False).body
        source = read_model_file(kind, location, rebase=False).body
        brought: dict[str, Any] = {}
        for path in chosen:
            if listed[path] is not None:
                _put(brought, path, copy.deepcopy(_value_in(source, path)))
        importer.rebase(brought, location.parent, kind)
        values: dict[str, FieldValue] = {}
        defaults: list[str] = []
        taken = copy.deepcopy(dict(origin.values))
        for path in chosen:
            value = _value_in(brought, path)
            if value is not None:
                values[path] = value
                _put(taken, path, listed[path])
                continue
            _delete(taken, path)
            if not _holds(found, path):
                continue
            # A fork that lost its own value would read its source's; the default is written
            # there instead, and a value with none follows the source again.
            if schema_default(path)[0]:
                defaults.append(path)
            elif _holds(body, path):
                values[path] = None
        edited = self._models._edited(kind, name, values, defaults=defaults)
        version = update.version if len(chosen) == len(update.rows) else origin.version
        edited["origin"] = Origin(origin.library, origin.name, version, taken).summary()
        importer.changes(self._folder.path(kind, name))
        self._models._checked_write(kind, name, edited)

    def _refuse_itself(self, library: ProjectFolder | None) -> None:
        # By the folder and not its path: a library folder may be a link to where it is kept.
        if library is not None and library.root.samefile(self._folder.root):
            raise ProjectError(
                "The project is your own library. A model is copied from it, or saved to it, by "
                "another project."
            )

    def _listed(
        self, source: ModelSource, refused: dict[str, str] | None = None
    ) -> list[LibraryModel]:
        # `refused` gains each model that is refused, but for those of a library that it names.
        folder = self._folder if source == "project" else self._opened(source)
        found: list[LibraryModel] = []
        for kind in MODEL_KINDS if folder is not None else ():
            assert folder is not None
            for name in folder.names(kind):
                version, origin, newer = 0, None, False
                try:
                    read = read_model_file(kind, folder.path(kind, name))
                    version, origin = read.version, read.origin
                    newer = source == "project" and self.update(kind, name) is not None
                except (NanopnpError, ValueError, OSError) as error:
                    if refused is not None and (origin is None or origin.library not in refused):
                        refused[f"{kind}/{name}"] = str(error)
                shown = None if source == "project" else version
                found.append(LibraryModel(source, kind, name, shown, origin, newer))
        return found

    def _opened(self, source: LibrarySource) -> ProjectFolder | None:
        # Its index is completed in memory: a library is read here, and only a save writes one.
        root = PRESETS_DIR if source == "presets" else library_root()
        return open_folder(root) if (root / PROJECT_FILENAME).is_file() else None

    def _source(self, kind: ModelKind, origin: Origin) -> Path | None:
        library = self._opened(origin.library)
        name = None if library is None else library.now_named(kind, origin.name)
        return None if library is None or name is None else library.path(kind, name)

    def _as_taken(self, kind: ModelKind, body: Mapping[str, Any]) -> dict[str, Any]:
        # A model's values with each input at the place a copy of it takes in the project, so that
        # two readings of one source compare whatever folder each was written for.
        values = copy.deepcopy(dict(body))
        inputs = self._folder.root / INPUTS_FOLDER
        rewrite_inputs(
            values, lambda _, value: self._folder.input_path(kind, inputs / Path(value).name)
        )
        return values

    def _record(self, kind: ModelKind, name: str, origin: Origin) -> None:
        body = _body(self._folder.path(kind, name))
        head: dict[str, Any] = {key: body.pop(key) for key in ("schema", "name") if key in body}
        body.pop("origin", None)
        body.pop("version", None)
        self._models._checked_write(kind, name, {**head, "origin": origin.summary(), **body})


def _inputs_at(body: Mapping[str, Any], base: Path, rows: Sequence[str]) -> list[Path]:
    # Each input that a body names at one of these values of an update, or below one.
    return [
        base / value
        for path, value in input_paths(body).items()
        if any(path == row or path.startswith(f"{row}.") for row in rows)
    ]


def _read_at(body: Mapping[str, Any], path: str) -> FieldValue:
    # The value a case built of the body reads at the path: the body's, else the default.
    found = _value_in(body, path)
    if found is not None:
        return found
    unset = read_default(path, lambda other: _value_in(body, other))[1]
    default: FieldValue = to_jsonable_python(unset)
    return default
