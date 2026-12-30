"""A project's studies: made of one model of each kind, with their own values and variables."""

from __future__ import annotations

import copy
import time
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any

import yaml
from pydantic import JsonValue
from pydantic_core import to_jsonable_python

from nanopnp.api.agreed import agreed_key
from nanopnp.api.case import Case
from nanopnp.api.project import running
from nanopnp.api.project.folder import (
    ProjectError,
    ProjectFolder,
    _body,
    _changing,
    _corrected,
    _delete,
    _text,
)
from nanopnp.api.project.runs import DeletedStudy, ProjectRuns
from nanopnp.api.project.window import ProjectWindow
from nanopnp.core.documents import load_yaml
from nanopnp.core.errors import InvalidValueError, NanopnpError, UnknownNameError
from nanopnp.io.case import SCHEMA, CaseValidationError, FieldValue, refuse_earlier
from nanopnp.io.case_paths import (
    SEQUENCE_INDEX,
    UnknownCasePathError,
    schema_bounds,
    schema_default,
    value_at,
)
from nanopnp.io.models import (
    METADATA_KEYS,
    MODEL_KINDS,
    Kind,
    ModelKind,
    _put,
    _value_in,
    leaves,
    owner_of,
    read_model_file,
)
from nanopnp.io.project import FOLDERS
from nanopnp.io.runs import held_record
from nanopnp.io.store import _flush, atomic_write_bytes
from nanopnp.io.variables import field_unit
from nanopnp.physics.interface import LADDER_STRATEGY
from nanopnp.physics.registry import declaration
from nanopnp.pipeline.case import resolve
from nanopnp.pipeline.run import keyed_walk

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.project.running import RunKind
    from nanopnp.api.solver import RunEvent, SolveOutcome
    from nanopnp.api.sweep import Sweep
    from nanopnp.core.stages import CancelToken
    from nanopnp.io.runs import RunRecord
    from nanopnp.sweep.estimate import Estimate

__all__ = ["Preflight", "ProjectStudies", "StudyValue", "described"]

_CONTINUATION = "numerics.continuation"
_MODEL = "physics.model"
_TERMS = "physics.terms"


@dataclass(frozen=True)
class StudyValue:
    """One value a study shows: who owns it, its name, field, unit, range, and both its values.

    Parameters
    ----------
    kind
        The model that owns the field, or ``study`` for a key the study owns.
    name
        The name a model exposes the value under; the dotted path for any other value.
    low, high
        The exposed range, else the field's schema bounds; ``None`` where there is none.
    model
        The value the study's model gives the field; ``None`` for a key the study owns.
    study
        The study's own value or override, resolved; ``None`` where the study sets none.
    own
        Whether the study's value stands, which ``study`` alone does not say of one set to nothing.
    """

    kind: Kind
    name: str
    path: str
    unit: str
    low: float | None
    high: float | None
    model: JsonValue
    study: JsonValue
    own: bool

    @property
    def value(self) -> JsonValue:
        """The value the study runs with: its own where it sets one, else its model's."""
        return self.study if self.own else self.model


@dataclass(frozen=True)
class Preflight:
    """What a run of a study would do, as its files and the project's store stand.

    Parameters
    ----------
    builds
        The stages the run would build, in the order it walks them.
    reuses
        The stages whose result the store holds.
    timed
        The seconds the stages of ``builds`` took in the newest run that built them all, and
        that run's folder; ``None`` where no run did, or none is to build.
    own
        The case paths the study's file sets itself.
    outputs
        The outputs the study asks for.
    """

    builds: tuple[str, ...]
    reuses: tuple[str, ...]
    timed: tuple[float, Path] | None
    own: tuple[str, ...]
    outputs: tuple[str, ...]


class ProjectStudies:
    """The studies of a project, each a case that pairs one model of each kind."""

    def __init__(self, folder: ProjectFolder) -> None:
        self._folder = folder

    def case(self, name: str) -> Case:
        """Read a study as the one case it resolves to."""
        return Case.load(self._folder.path("study", name))

    @_changing
    def new(self, name: str, molecular: str, continuum: str, physics: str) -> Path:
        """Create a study that pairs one model of each kind; return its file.

        It sets no value, except ``numerics.continuation: none`` over a physics model that
        admits no ladder, which could not run otherwise.

        Raises
        ------
        ProjectError
            If the name is not an item name or is taken, a deleted study of the name still has
            runs, or the project holds no such model.
        CaseValidationError
            If the three models form no case; nothing is written.
        """
        self._folder.free_name("study", name)
        ProjectRuns(self._folder).refuse_deleted(name)
        named = dict(zip(MODEL_KINDS, (molecular, continuum, physics), strict=True))
        paths = {kind: self._model_path(kind, model) for kind, model in named.items()}
        body = {"schema": SCHEMA, "name": name, "models": paths}
        return self._checked_study(name, body, new_physics=True)

    def clone(self, study: str, name: str) -> Path:
        """Copy a study and its sweep under a new name; return the copy's file.

        The copy names the same three models and holds the same values. It has no run. Its sweep
        varies the copy; one that varies another case still varies that case.

        Raises
        ------
        ProjectError
            If the project holds no such study, the new name is no item name or is taken, a
            deleted study of the new name still has runs, or the sweep's file does not read;
            nothing is written.
        CaseValidationError
            If the study is refused; nothing is written.
        """
        folder = self._folder
        # Held around the change too, so that one whose index is not saved is put back alone.
        with folder.locked():
            written: Path | None = None
            sweep: Path | None = None
            stood: bytes | None = None
            try:
                with folder.changing():
                    folder.free_name("study", name)
                    ProjectRuns(folder).refuse_deleted(name)
                    if study not in folder.names("study"):
                        raise ProjectError(f"The project holds no study {study!r}.")
                    body = {**_body(folder.path("study", study)), "name": name}
                    source = folder.sweep_file(study)
                    swept = _sweep_body(source)
                    target = folder.sweep_file(name)
                    stood = target.read_bytes() if target.is_file() else None
                    written = self._checked_study(name, body)
                    if swept is not None:
                        swept["name"] = name
                        if _varies(swept, source, folder.path("study", study)):
                            swept["base"] = f"../{FOLDERS['study']}/{name}.yaml"
                        sweep = target
                        target.parent.mkdir(parents=True, exist_ok=True)
                        atomic_write_bytes(target, _text(swept).encode("utf-8"))
                    elif stood is not None:
                        # What an earlier study of the name left would else be the copy's sweep.
                        folder.gone(target)
                    return written
            except BaseException:
                if written is not None:
                    written.unlink(missing_ok=True)
                if sweep is not None and stood is None:
                    sweep.unlink(missing_ok=True)
                elif sweep is not None and stood is not None:
                    atomic_write_bytes(sweep, stood)
                raise

    def delete(self, name: str, *, check: bool = False) -> DeletedStudy:
        """Delete a study, and return the runs and sweeps of its own, which all stay.

        Its file and its sweep's file go, and it leaves the open items, the current one and the
        saved dock. While runs of its own are kept, the project file lists it among the deleted
        ones, whose name no other study takes. ``ProjectStorage.clear_deleted`` removes the runs.
        With ``check``, nothing is deleted.

        Raises
        ------
        ProjectError
            If the project holds no such study.
        """
        if check:
            return self._deleting(name)
        folder = self._folder
        with folder.changing() as file:
            kept, files = self._deleting(name), self.files(name)
            ProjectWindow(folder).close_item(f"study/{name}")
            folder.names("study").remove(name)
            for path in files:
                folder.gone(path)
            if kept and name not in file.deleted:
                file.deleted.append(name)
        return kept

    def files(self, name: str) -> tuple[Path, ...]:
        """Return the files of a study alone: its own, and its sweep's where it has one."""
        found = (self._folder.path("study", name), self._folder.sweep_file(name))
        return tuple(path for path in found if path.is_symlink() or path.exists())

    def _deleting(self, name: str) -> DeletedStudy:
        if name not in self._folder.names("study"):
            raise ProjectError(f"The project holds no study {name!r}.")
        return ProjectRuns(self._folder).kept_of(name)

    @_changing
    def relist(self, gone: Iterable[str] = ()) -> None:
        """Bring the list of deleted studies in line with the studies the project holds.

        A name that is a study again leaves it, and each name of ``gone`` that is none and whose
        runs are kept joins it. It writes nothing where the list stands.
        """
        runs, file = ProjectRuns(self._folder), self._folder.file
        listed = [name for name in file.deleted if not runs.is_study(name)]
        listed += [
            name
            for name in dict.fromkeys(gone)
            if name not in listed and not runs.is_study(name) and runs.kept_of(name)
        ]
        file.deleted = listed

    @_changing
    def set_value(self, name: str, path: str, value: FieldValue) -> None:
        """Set one value of a study, or with ``None`` remove it; nothing is written if refused.

        ``models.<kind>`` takes the name of a model of the project. Any other path is the
        study's own key, or an override of the value its model gives. The study is written only
        when it reads as a case; a value its models cannot run with is a problem of the study
        (``Project.problems``), at its path. A study already refused for the value at ``path``
        and for another is written too, still refused for the other. A study that sets no
        ``numerics.continuation`` and is given a physics model that admits no ladder is given
        ``none`` with it; no later change of model removes that key.

        Raises
        ------
        ProjectError
            If the path is a file's header or a variable, the project holds no model of the
            name, or the study sets no such value to remove.
        CaseValidationError
            If the edited study is refused.
        """
        head = path.split(".", 1)[0]
        if head == "variables":
            raise ProjectError(
                f"{path} is a variable. Set it with set_variable.", case_paths=(path,)
            )
        if head in METADATA_KEYS and not path.startswith("models."):
            raise ProjectError(
                f"{path} is the study file's own. It is not a value to set.", case_paths=(path,)
            )
        body = _body(self._folder.path("study", name))
        if path.startswith("models.") and value is not None:
            kind = next((k for k in MODEL_KINDS if f"models.{k}" == path), None)
            if kind is None:
                raise ProjectError(
                    f"{path}: models: holds {', '.join(MODEL_KINDS)} only.", case_paths=(path,)
                )
            value = self._model_path(kind, str(value))
        if value is None:
            if not _delete(body, path):
                raise ProjectError(f"The study {name!r} sets no {path}.", case_paths=(path,))
        else:
            _put(body, path, value)
        given = path == "models.physics" and value is not None
        self._checked_study(name, body, edited=(path,), new_physics=given)

    def ladder_off(
        self, name: str, physics: str | None = None, terms: Sequence[str] | None = None
    ) -> bool:
        """Whether a study sets continuation off under a physics model that admits the ladder.

        ``physics`` is the name of a registered physics model, read in place of the study's own,
        and ``terms`` the list of terms it is composed of, or None for all of its own. A list
        the model refuses admits no ladder: what refuses the study says why.

        Raises
        ------
        CaseValidationError
            If ``physics`` is None and the study is refused.
        UnknownNameError
            If no physics model of the name is registered.
        """
        model = physics
        if model is None:
            shown = self.case(name).physics
            model, terms = shown.model, shown.terms
        own = _value_in(_body(self._folder.path("study", name)), _CONTINUATION)
        if own != "none" or LADDER_STRATEGY not in declaration(model).strategies:
            return False
        try:
            return LADDER_STRATEGY in declaration(model, terms).strategies
        except InvalidValueError:
            return False

    @_changing
    def set_variable(
        self,
        name: str,
        variable: str,
        *,
        value: float | None = None,
        expression: str | None = None,
        unit: str | None = None,
    ) -> None:
        """Define a variable of a study by its value or its expression; with neither, remove it.

        Without ``unit`` the variable keeps the one it has, and a new one is dimensionless.

        Raises
        ------
        ProjectError
            If both a value and an expression are given, or the study defines no such variable
            to remove.
        CaseValidationError
            If the edited study is refused: the name, the expression, the unit, or a field that
            reads the variable; nothing is written.
        """
        if value is not None and expression is not None:
            raise ProjectError(
                f"{variable} takes a value or an expression, not both. Give one of the two."
            )
        body = _body(self._folder.path("study", name))
        defined = body.get("variables")
        block: dict[str, Any] = dict(defined) if isinstance(defined, dict) else {}
        if value is None and expression is None:
            if block.pop(variable, None) is None:
                raise ProjectError(f"The study {name!r} defines no variable {variable!r}.")
        else:
            entry = {"value": value} if value is not None else {"expression": expression}
            if unit is None:
                held = block.get(variable)
                unit = held.get("unit") if isinstance(held, dict) else None
            block[variable] = {**entry, "unit": unit or "dimensionless"}
        head: dict[str, Any] = {key: body.pop(key) for key in ("schema", "name") if key in body}
        body.pop("variables", None)
        if block:
            head["variables"] = block
        self._checked_study(name, {**head, **body})

    def values(self, name: str) -> tuple[StudyValue, ...]:
        """Return the values a study shows: each model's exposed values, then the rest it sets.

        The exposed values come in model order, molecular, continuum then physics; then each
        key the study owns and sets; then each override of a value a model does not expose.

        Raises
        ------
        CaseValidationError
            If the study is refused.
        """
        return self._values(name, self.case(name))

    def preflight(
        self, name: str, *, read: Callable[[Path], RunRecord | None] = held_record
    ) -> Preflight:
        """Return what a run of the study would build and reuse; no stage runs.

        ``read`` reads each run folder's record.

        Raises
        ------
        NanopnpError
            If the study, or a stage's check of it, is refused, as its run would be.
        """
        case = self.case(name)
        walk = keyed_walk(
            resolve(case, base=case.source.base), store=self._folder.store(), planned=set()
        )
        builds = tuple(stage for stage, identity in walk.items() if identity.built)
        return Preflight(
            builds=builds,
            reuses=tuple(stage for stage, identity in walk.items() if not identity.built),
            timed=self._timed(name, builds, read),
            own=tuple(value.path for value in self._values(name, case) if value.own),
            outputs=tuple(case.outputs),
        )

    def _timed(
        self, name: str, builds: tuple[str, ...], read: Callable[[Path], RunRecord | None]
    ) -> tuple[float, Path] | None:
        if not builds:
            return None
        for run in ProjectRuns(self._folder).newest_first(name, read=read):
            record = read(run)
            stages = () if record is None else record.stages
            took = {each.name: each.took for each in stages if each.took is not None}
            if took.keys() >= set(builds):
                return sum(took[stage] for stage in builds), run
        return None

    def run(  # noqa: PLR0913
        self,
        name: str,
        *,
        what: RunKind = "study",
        time_limit_s: float | None = None,
        started: float | None = None,
        threads: int = 1,
        cancel: CancelToken | None = None,
        on_event: Callable[[RunEvent], None] | None = None,
        clock: Callable[[], float] = time.monotonic,
        agreed: str | None = None,
    ) -> SolveOutcome:
        """Run the study, its sweep or its mesh check in a process of its own, to its end.

        A script holds the call under ``if __name__ == "__main__":``, because the process
        imports the script again.

        At the time limit the run is cancelled, and has ended within 15 s. It then leaves no run
        folder; the stages that finished stay in the store. A cancelled sweep keeps the points
        that finished, in a dataset. A refused study, or a failed solve, is an outcome and is
        not raised.

        Parameters
        ----------
        what
            ``study``; ``sweep``, the sweep that the study's sweep file describes, one point at a
            time; or ``mesh-check``, the study on its own mesh and three finer ones.
        time_limit_s
            The longest the call may work, over 0; ``None`` sets no limit. It counts everything:
            the reading, the planning, each stage that builds, the solve and the writing.
        started
            The reading of ``clock`` that the limit counts from; this call's start by default.
        threads
            The threads of the solve's linear algebra.
        cancel
            Polled while the run goes on; set from another thread or from ``on_event``.
        on_event
            Called with each event of the run, in the calling thread.
        clock
            Gives the time in seconds.
        agreed
            The study's key, as :meth:`agreed_key` gives it for the same ``what``. Where the
            study has another as its process reads it, the run fails, and nothing is solved.

        Raises
        ------
        InvalidValueError
            The time limit is not over 0, there is no thread, or ``what`` is none of the three.
        """
        return running.run(
            self._folder,
            name,
            what=what,
            time_limit_s=time_limit_s,
            started=started,
            threads=threads,
            cancel=cancel,
            on_event=on_event,
            clock=clock,
            agreed=agreed,
        )

    def agreed_key(self, name: str, what: RunKind = "study") -> str:
        """Return the key of what a run of the study solves, which :meth:`run` takes back.

        It changes with each value of the study and with the bytes of each input file, and not
        with what the store holds. Of a sweep it is the hash of the sweep's plan.

        Raises
        ------
        InvalidValueError
            ``what`` is none of the three kinds of run.
        NanopnpError
            If the study or its sweep is refused, as its run would be.
        """
        running.check_kind(what)
        if what == "sweep":
            return self.plan_sweep(name).plan.hash
        return agreed_key(self.case(name))

    def plan_sweep(self, name: str) -> Sweep:
        """Plan the sweep that the study's sweep file describes; nothing is written.

        Raises
        ------
        ProjectError
            The study has no sweep file.
        SweepPlanError
            A point of it is not a case this version can run.
        """
        return running.plan_sweep(self._folder, name)

    def plan_mesh_check(self, name: str) -> Sweep:
        """Plan the study's solves on its own mesh and three finer ones; nothing is written.

        The dataset of the sweep holds the mesh error of each quantity.
        """
        return running.plan_mesh_check(self._folder, name)

    def sweep_estimate(self, name: str, sweep: Sweep, *, workers: int = 1) -> Estimate:
        """Return how long a planned sweep of the study will take, by the times on record.

        Parameters
        ----------
        workers
            The points run at once.
        """
        return running.sweep_estimate(self._folder, name, sweep, workers=workers)

    def _values(self, name: str, case: Case) -> tuple[StudyValue, ...]:
        record = case.models_record
        overrides = {
            path: (to_jsonable_python(model), to_jsonable_python(study))
            for path, (model, study) in (record.overrides.items() if record is not None else ())
        }
        found: list[StudyValue] = []
        files = {file.kind: file for file in record.files} if record is not None else {}
        for kind in MODEL_KINDS:
            for exposed in files[kind].exposed if kind in files else ():
                own = overrides.pop(exposed.path, None)
                found.append(
                    StudyValue(
                        kind,
                        exposed.name,
                        exposed.path,
                        exposed.unit,
                        exposed.low,
                        exposed.high,
                        _case_value(case, exposed.path, exposed.default) if own is None else own[0],
                        None if own is None else own[1],
                        own is not None,
                    )
                )
        shown = {value.path for value in found}
        for path, _ in leaves(_body(self._folder.path("study", name))):
            head = path.split(".", 1)[0]
            if head in METADATA_KEYS or head == "variables" or path in shown:
                continue
            if owner_of(path) == "study":
                own_value = to_jsonable_python(value_at(case, path))
                found.append(
                    StudyValue("study", path, path, *described(path), None, own_value, True)
                )
        for path, (model, study) in sorted(overrides.items()):
            found.append(
                StudyValue(owner_of(path), path, path, *described(path), model, study, True)
            )
        return tuple(found)

    def _model_path(self, kind: ModelKind, model: str) -> str:
        location = self._folder.path(kind, model)
        if model not in self._folder.names(kind) or not location.is_file():
            raise ProjectError(f"The project holds no {kind} model {model!r}.")
        return f"../{FOLDERS[kind]}/{model}.yaml"

    def _checked_study(
        self,
        name: str,
        body: Mapping[str, Any],
        *,
        edited: tuple[str, ...] = (),
        new_physics: bool = False,
    ) -> Path:
        # Read from the text, so that a refusal names the study's own file, and moved into place
        # only once it reads as a case, or where the paths ``edited`` put right one refused value of
        # several. With ``new_physics``, a study that sets no continuation takes the one its physics
        # model admits.
        location = self._folder.path("study", name)
        if location.is_file():
            refuse_earlier(_body(location), str(location))
        location.parent.mkdir(parents=True, exist_ok=True)
        if new_physics and _needs_none(body, location):
            switched = copy.deepcopy(dict(body))
            _put(switched, _CONTINUATION, "none")
            body = switched
        text = _text(body)
        try:
            Case.loads(text, base=location.resolve().parent, source=str(location))
        except CaseValidationError as error:
            if not _corrected(edited, lambda: Case.load(location), error):
                raise
        staged = location.with_name(f".{location.name}.staged")
        try:
            staged.write_bytes(text.encode("utf-8"))
            _flush(staged)
            staged.replace(location)
        finally:
            staged.unlink(missing_ok=True)
        self._folder.add_to_index("study", name)
        return location


def _needs_none(body: Mapping[str, Any], location: Path) -> bool:
    # Read from the physics model's file, as a study still refused for another value forms no case.
    if _value_in(body, _CONTINUATION) is not None:
        return False
    model, terms = _value_in(body, _MODEL), _value_in(body, _TERMS)
    # A study that sets the list, null included, reads none of the file's.
    listed = _TERMS in dict(leaves(body))
    file = _value_in(body, "models.physics")
    try:
        if (model is None or not listed) and isinstance(file, str):
            own = read_model_file("physics", location.parent / file).body
            model = _value_in(own, _MODEL) if model is None else model
            terms = terms if listed else _value_in(own, _TERMS)
        if model is None:
            model = schema_default(_MODEL)[1]
        return LADDER_STRATEGY not in declaration(str(model), terms).strategies
    except (NanopnpError, OSError, TypeError, ValueError):
        # A file or a list of terms that is refused, or an installed package's model that is not
        # here: the study's problem, said there.
        return False


def _varies(swept: Mapping[str, Any], file: Path, study: Path) -> bool:
    # Whether a sweep's base is the study; one written by hand may vary another case.
    base = swept.get("base")
    return isinstance(base, str) and (file.parent / base).resolve() == study.resolve()


def _sweep_body(location: Path) -> dict[str, Any] | None:
    # A study's sweep as written, None where it has none.
    if not location.is_file():
        return None
    try:
        held = load_yaml(location.read_text(encoding="utf-8"))
    except (ValueError, yaml.YAMLError):
        held = None
    if not isinstance(held, dict):
        raise ProjectError(
            f"{location.name} cannot be read as a sweep, so the study is not copied. Repair "
            "the file first.",
            file=str(location),
        )
    return held


def _case_value(case: Case, path: str, absent: FieldValue) -> JsonValue:
    # A value whose block the case leaves out, such as the pH of a case without charge, is the
    # model's declared default.
    try:
        found: JsonValue = to_jsonable_python(value_at(case, path))
    except UnknownCasePathError:
        found = to_jsonable_python(absent)
    return found


def described(path: str) -> tuple[str, float | None, float | None]:
    """Return a field's unit and schema bounds; one that is not a number has neither."""
    generic = ".".join(SEQUENCE_INDEX if part.isdigit() else part for part in path.split("."))
    try:
        unit = field_unit(generic)
    except UnknownNameError:
        return "", None, None
    return unit, *schema_bounds(generic)
