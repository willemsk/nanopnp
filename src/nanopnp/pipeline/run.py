"""The pipeline driver: one case file to one run directory (FR-27, QR-08, IF-01)."""

from __future__ import annotations

import hashlib
import html
import json
import logging
import re
import shutil
import threading
import time
from collections.abc import Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass, field, replace
from functools import cached_property
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal, NamedTuple

import yaml

from nanopnp.core.documents import load_yaml
from nanopnp.core.errors import (
    EXIT_CASE,
    EXIT_GATE,
    InvalidValueError,
    MissingFileError,
    NanopnpError,
    UnknownNameError,
)
from nanopnp.core.hashing import (
    Canonicalisable,
    JSONValue,
    canonical,
    content_hash,
    decode_floats,
    file_hash,
)
from nanopnp.core.registry import Registry
from nanopnp.core.stages import (
    ArtefactHook,
    CancelToken,
    ContributesDeviations,
    Forecastable,
    MissingExtraError,
    NotBuilt,
    Progress,
    RecordsManifest,
    SolveHook,
    SolveReporting,
    Stage,
    StageDescription,
    StageHook,
    StageOption,
    check_cancelled,
    create,
    describe,
    draw,
    figure_target,
    report,
    walk_order,
)
from nanopnp.io.artefact import (
    FIELD_NORMS,
    Artefact,
    CaseArtefact,
    StageInputs,
    figure_html,
    summary_html,
)
from nanopnp.io.case import SCHEMA, CaseDocument, CaseValidationError, EarlierSchemaError
from nanopnp.io.case_paths import moved_inputs
from nanopnp.io.earlier import solved_earlier
from nanopnp.io.manifest import (
    CASE_FILENAME,
    MANIFEST_FILENAME,
    Manifest,
    ManifestHashError,
    ManifestRecord,
    build,
    merged,
)
from nanopnp.io.models import MODEL_KINDS, read_mapping
from nanopnp.io.project import (
    PROJECT_FILENAME,
    RUNS_FOLDER,
    STORE_FOLDER,
    SWEEPS_FOLDER,
    in_item_folder,
    item_folder,
)
from nanopnp.io.runs import (
    RUN_RECORD_FILENAME,
    RUN_SCHEMA,
    ArtefactRef,
    RunRecord,
    StageRecord,
    carried,
    held_record,
    read_record,
    write_record,
)
from nanopnp.io.store import Store, StoreError, atomic_write_bytes
from nanopnp.mesh.ingest import deployed_mesh
from nanopnp.numerics.measures import AXISYMMETRIC
from nanopnp.physics.registry import (
    case_model,
    declaration,
    terms_in_force,
    transport_model,
)
from nanopnp.pipeline.case import loads_case, resolve
from nanopnp.pipeline.checks import check_document
from nanopnp.pipeline.extension import INSTALLED_STAGES, FunctionStage
from nanopnp.pipeline.extension import walked as with_installed
from nanopnp.post.export import (
    SolutionFields,
    check_recorded,
    export_solution,
    restored,
    solution_fields,
)
from nanopnp.post.fields import FIELDS_FILENAME, write_solution_fields
from nanopnp.post.outputs import check_selection
from nanopnp.post.qoi import cis_referenced_bias
from nanopnp.post.sections import SECTION_CURRENTS, SectionCurrents, section_currents
from nanopnp.post.stage import membrane_band

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from matplotlib.axes import Axes
    from matplotlib.figure import Figure

    from nanopnp.io.defaults import ContributedDeviation
    from nanopnp.io.resolved import ResolvedCase

__all__ = [
    "CORRECTIONS_DIRNAME",
    "FORECAST_SCHEMA",
    "RUN_RECORD_FILENAME",
    "RUN_SCHEMA",
    "WALK_RECORDED",
    "Identity",
    "MissingUpstreamError",
    "RecordedRun",
    "RunResult",
    "StageRecord",
    "UnknownStageError",
    "case_project",
    "earlier_projects",
    "export_run",
    "held_corrections",
    "input_files",
    "keyed_walk",
    "moved_from",
    "offered",
    "open_run",
    "read_run",
    "recorded_base",
    "recorded_files",
    "resolve_recorded",
    "run_document",
    "selected_stages",
    "stage_inputs",
    "stored_upstream",
    "write_fields",
]

WALK_RECORDED: tuple[Registry[Any], ...] = (INSTALLED_STAGES,)
"""Every registry a walk takes an entry of without a case path, each named in the manifest."""

logger = logging.getLogger(__name__)

_RUN_KEY_SCHEMA = "nanopnp/run-key/v0.5"

_SECTIONS: dict[tuple[str, tuple[float, ...], bool], SectionCurrents] = {}
_SECTIONS_LOCK = threading.Lock()
_KEPT_SECTIONS = 8

FORECAST_SCHEMA = "nanopnp/forecast/v0.6"

_READ_BY: Mapping[str, tuple[str, ...]] = {
    "structure": ("structure", "trajectory"),
    "protonation": ("pqr",),
    "region": ("profile",),
    "mesh": ("mesh",),
    "charge": ("charge", "eps_r"),
}
"""The input files each stage reads, by role; every other is read as the case resolves."""

CORRECTIONS_DIRNAME = "corrections"
"""The folder of a run's directory that keeps the correction files its case names by path."""

EXPORT_DIRNAME = "export"
"""The folder of a run's directory its export goes to by default."""


class MissingUpstreamError(NanopnpError):
    """An upstream artefact is not in the store and only forbade computing it."""

    exit_code = EXIT_GATE


class UnknownStageError(NanopnpError):
    """The upto argument named a stage this run does not walk."""

    exit_code = EXIT_CASE


def _has_figure(artefact: Artefact) -> bool:
    return figure_target(artefact.schema) is not None


def _as_written(values: Mapping[str, Canonicalisable]) -> dict[str, JSONValue]:
    # The record holds what its file holds: a tuple as a list, a NumPy scalar as its number.
    found = decode_floats(json.loads(canonical(dict(values))))
    return found if isinstance(found, dict) else {}


def _nano(quantities: Mapping[str, Canonicalisable], key: str) -> float | None:
    value = quantities.get(key)
    if isinstance(value, bool) or not isinstance(value, int | float):
        return None
    return float(value) * 1e9


@dataclass(frozen=True)
class RunResult:
    """One completed run: its artefacts, its manifest and where they were written."""

    directory: Path
    manifest: Manifest
    artefacts: Mapping[str, Artefact]
    stages: tuple[StageRecord, ...] = ()
    store: Store | None = None
    resolved: ResolvedCase | None = None

    def figure(self, stage: str, *, scale: float = 1.0) -> Figure | None:
        """Draw one stage's artefact with the walk's own inputs; None where it has no figure.

        ``scale`` multiplies the figure's width and height.

        Raises
        ------
        UnknownNameError
            The run holds no artefact of ``stage``.
        MissingExtraError
            Matplotlib is not installed.
        LostRecordError
            The stage is ``solve``, its case names a correction file by path, and the store lost
            the record of that file.
        """
        try:
            artefact = self.artefacts[stage]
        except KeyError:
            held = ", ".join(self.artefacts) or "none"
            raise UnknownNameError(
                f"This run holds no {stage!r} artefact. It holds {held}."
            ) from None
        inputs = None
        if self.resolved is not None and stage in walk_order():
            inputs = (
                _solve_inputs(self.resolved, self.artefacts)
                if stage == "solve"
                else StageInputs(
                    resolved=self.resolved, upstream=offered(stage, self.artefacts, own=False)
                )
            )
        return draw(artefact, inputs, scale=scale)

    def plot_field(
        self,
        quantity: str,
        *,
        zoom_nm: tuple[float, float] | Literal["lumen"] | None = None,
        relative: bool = False,
        halfrange: float | None = None,
        ax: Axes | None = None,
    ) -> Axes:
        """Draw one solved field over ``(r, z)``; a signed field is coloured about zero.

        Parameters
        ----------
        quantity
            A name from :meth:`field_choices`, or a key of the solved fields.
        zoom_nm
            The ``(r, |z|)`` window in nm, ``"lumen"`` for the close-up of the pore, or ``None``
            for the surroundings of the pore.
        relative
            Draw a concentration as ``log₁₀(c / c_bulk)``.
        halfrange
            The colour scale's reach either side of zero, in the panel's unit.

        Raises
        ------
        UnknownNameError
            The run did not reach the solve, or holds no such field.
        MissingExtraError
            Matplotlib is not installed.
        """
        from nanopnp.plot import data, panels

        fields = self.fields
        window = data.fields_lumen_nm(fields) if zoom_nm == "lumen" else zoom_nm
        return panels.plot_field(
            fields, quantity, ax=ax, zoom_nm=window, relative=relative, halfrange=halfrange
        )

    def plot_cutline(
        self,
        quantity: str,
        *,
        along: Literal["z", "r"] = "z",
        at_nm: float = 0.0,
        relative: bool = False,
        ax: Axes | None = None,
    ) -> Axes:
        """Draw one solved field along ``z`` at ``r = at_nm``, or along ``r`` at ``z = at_nm``.

        Raises
        ------
        UnknownNameError
            The run did not reach the solve, or holds no such field.
        InvalidValueError
            ``along`` is neither ``"z"`` nor ``"r"``.
        MissingExtraError
            Matplotlib is not installed.
        """
        from nanopnp.plot import panels

        if along == "z":
            return panels.plot_axial_cutline(
                self.fields, quantity, r_nm=at_nm, ax=ax, relative=relative
            )
        if along == "r":
            return panels.plot_radial_cutline(
                self.fields, quantity, z_nm=at_nm, ax=ax, relative=relative
            )
        raise InvalidValueError(f"The argument along is {along!r}. It must be 'z' or 'r'.")

    def field_choices(self, *, radial: bool = True) -> dict[str, str]:
        """Return the solved fields by label, each the ``quantity`` that :meth:`plot_field` takes.

        A model without flow offers neither velocity nor pressure; ``radial=False`` leaves out the
        radial velocity.

        Raises
        ------
        UnknownNameError
            The run did not reach the solve.
        """
        from nanopnp.plot import data

        return data.field_menu(self.fields, radial=radial)

    def quantity_rows(self) -> list[dict[str, str]]:
        """Return :attr:`quantities` as table rows of name, value and unit."""
        from nanopnp.plot import data

        return data.qoi_rows(self.quantities)

    def _repr_mimebundle_(self, include: object = None, exclude: object = None) -> dict[str, str]:
        rows: dict[str, Canonicalisable] = {
            f"{record.number:>2} {record.name}": f"{record.schema_} {record.hash[:8]}"
            f"{' cached' if record.cached else ''} {record.seconds:.1f} s"
            for record in self.stages
        }
        rows.update({f"quantity {name}": value for name, value in self.quantities.items()})
        text = f"run of {self.manifest.case_hash[:8]}: {len(self.stages)} stages"
        shown = "solve" if "solve" in self.artefacts else None
        shown = shown or next(
            (s.name for s in reversed(self.stages) if _has_figure(self.artefacts[s.name])), None
        )
        body = summary_html(rows)
        if shown is not None:
            try:
                figure = self.figure(shown)
            except MissingExtraError:
                return {"text/plain": text}
            except NanopnpError as error:
                # The table needs neither the store nor the case's files.
                figure, body = None, f"{body}<p>{html.escape(str(error))}</p>"
            if figure is not None:
                body += figure_html(figure)
        return {"text/plain": text, "text/html": body}

    @property
    def quantities(self) -> Mapping[str, Canonicalisable]:
        """The stage-11 summary: every scalar this run extracted; empty before stage 11."""
        qoi = self.artefacts.get("qoi")
        return dict(qoi.summary) if qoi is not None else {}

    @property
    def current_nA(self) -> float | None:
        """The stage-11 current in nA; None where the run reports none.

        Raises
        ------
        UnknownNameError
            The run did not reach stage 11, ``qoi``.
        """
        return _nano(self._qoi("current_nA"), "current_A")

    @property
    def conductance_nS(self) -> float | None:
        """The stage-11 conductance in nS; None at zero bias, with unequal reservoirs, or unasked.

        Raises
        ------
        UnknownNameError
            The run did not reach stage 11, ``qoi``.
        """
        return _nano(self._qoi("conductance_nS"), "conductance_S")

    def _qoi(self, wanted: str) -> Mapping[str, Canonicalisable]:
        qoi = self.artefacts.get("qoi")
        if qoi is None:
            held = ", ".join(self.artefacts) or "none"
            raise UnknownNameError(
                f"{wanted} is read from stage 11, 'qoi'. This run did not reach that stage. "
                f"It holds {held}."
            )
        return qoi.summary

    @cached_property
    def fields(self) -> SolutionFields:
        """The solved fields in SI at their nodes, restored once and kept.

        Raises
        ------
        UnknownNameError
            The run did not reach stage 10, ``solve``, or holds no resolved case.
        LostRecordError
            The case names a correction file by path, and the store lost the record of it.
        """
        solution = self.artefacts.get("solve")
        if solution is None:
            held = ", ".join(self.artefacts) or "none"
            raise UnknownNameError(
                "The fields are read from stage 10, 'solve'. This run did not reach that "
                f"stage. It holds {held}."
            )
        if self.resolved is None:
            raise UnknownNameError(
                "The fields are restored with the resolved case. This run has none."
            )
        return solution_fields(_solve_inputs(self.resolved, self.artefacts), solution)

    def section_currents(
        self, z_nm: Sequence[float] | None = None, *, by_term: bool = False
    ) -> SectionCurrents:
        """Return the current through sections between the membrane's faces, by the indicator form.

        The state is restored as :attr:`fields` restores it; the last answers are kept by the
        solve's hash and the sections.

        Parameters
        ----------
        z_nm
            The sections' heights, each strictly between the faces; None takes nine evenly
            inside them.
        by_term
            Whether to give the current of each term of each species' flux too.

        Raises
        ------
        UnknownNameError
            The run did not reach stage 10, ``solve``, or holds no resolved case.
        LostRecordError
            The case names a correction file by path, and the store lost the record of it.
        InvalidValueError
            A section at or beyond a face, or a model that solves no transport.
        """
        import numpy as np

        solution = self.artefacts.get("solve")
        if solution is None:
            held = ", ".join(self.artefacts) or "none"
            raise UnknownNameError(
                "The section currents are read from stage 10, 'solve'. This run did not reach "
                f"that stage. It holds {held}."
            )
        resolved = self.resolved
        if resolved is None:
            raise UnknownNameError(
                "The section currents are read with the resolved case. This run has none."
            )
        if not declaration(resolved.model).transport:
            raise InvalidValueError(
                f"The model {resolved.model} solves no transport, so no current passes a section.",
                rule=("NUM-24",),
            )
        inputs = _solve_inputs(resolved, self.artefacts)
        data = deployed_mesh(resolved, inputs.upstream.get("mesh"), solved=True).data
        if z_nm is None:
            lower, upper = membrane_band(data, fraction=1.0)
            heights = tuple(float(z) for z in np.linspace(lower, upper, SECTION_CURRENTS + 2)[1:-1])
        else:
            heights = tuple(float(z) for z in z_nm)
        key = (solution.hash, heights, by_term)
        with _SECTIONS_LOCK:
            kept = _SECTIONS.get(key)
        if kept is not None:
            return kept
        state, _ = restored(inputs, solution)
        order = int(resolved.model_options.get("order", AXISYMMETRIC.element_order))
        found = section_currents(
            state, AXISYMMETRIC.at_order(order), data, heights, order=order, by_term=by_term
        )
        bias_V = cis_referenced_bias(resolved.bias_V, resolved.ground)
        undriven = bias_V == 0.0 or transport_model(state).undriven
        found = replace(found, equilibrium=undriven and resolved.reservoir_ratio is None)
        with _SECTIONS_LOCK:
            _SECTIONS[key] = found
            while len(_SECTIONS) > _KEPT_SECTIONS:
                del _SECTIONS[next(iter(_SECTIONS))]
        return found

    @property
    def field_norms(self) -> dict[str, Canonicalisable]:
        """Each converged field's weighted norms and integrals; empty where no solve was reached."""
        solve = self.artefacts.get("solve")
        found = solve.summary.get(FIELD_NORMS) if solve is not None else None
        if not isinstance(found, Mapping):
            return {}
        decoded = decode_floats(dict(found))
        return dict(decoded) if isinstance(decoded, dict) else {}

    @property
    def threads(self) -> int | None:
        """The thread count the solve ran with; None where it ran unpinned or was not reached."""
        solve = self.artefacts.get("solve")
        found = solve.summary.get("threads") if solve is not None else None
        return found if isinstance(found, int) and not isinstance(found, bool) else None

    @property
    def files(self) -> tuple[Path, ...]:
        """Every file stage 12 wrote, in the store."""
        written = self.artefacts.get("report")
        if written is None:
            return ()
        return tuple(path for _, path in sorted(written.payload.items()))

    def record(self) -> RunRecord:
        """Return the run record: what this run produced, and where it is."""
        return RunRecord(
            case=self.manifest.case_hash,
            manifest=self.manifest.hash,
            directory=str(self.directory),
            store=str(self.store.root) if self.store is not None else None,
            stages=self.stages,
            artefacts={
                name: ArtefactRef(schema=artefact.schema, hash=artefact.hash)
                for name, artefact in sorted(self.artefacts.items())
            },
            quantities=_as_written(self.quantities),
            field_norms=_as_written(self.field_norms),
            files=tuple(str(path) for path in self.files),
            threads=self.threads,
        )

    def write(self) -> Path:
        """Write the manifest, the case, its own correction files and the run record.

        A stage taken from the store keeps the build time that the record written over held.
        Returns the run record's path.
        """
        copies = self._corrections()
        if copies:
            (self.directory / CORRECTIONS_DIRNAME).mkdir(parents=True, exist_ok=True)
        for name, held in copies.items():
            atomic_write_bytes(self.directory / CORRECTIONS_DIRNAME / name, held)
        self.manifest.write(self.directory)
        # Before the write below takes the standing record's place.
        record = carried(self.record(), held_record(self.directory))
        return write_record(self.directory, record)

    def _corrections(self) -> dict[str, bytes]:
        # As the run read them, by file name. Two files of one name are refused at stage 8, so
        # only a walk that stopped before it can hold them, and it keeps neither. Names that
        # differ in case alone are one file on Windows and macOS.
        read = {} if self.resolved is None else self.resolved.correction_contents
        names = [Path(path).name.casefold() for path in read]
        return {
            Path(path).name: held
            for path, held in read.items()
            if names.count(Path(path).name.casefold()) == 1
        }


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
    root = _project_of(source) if project is None else project.resolve()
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


def _project_of(directory: Path) -> Path | None:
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


def write_fields(directory: str | Path, *, store: Store | None = None) -> Path:
    """Write a finished run's solved fields to its fields file and return the file's path.

    Whatever the directory held under that name is written over.

    Parameters
    ----------
    store
        Artefact store overriding the one the run record names.

    Raises
    ------
    UnknownNameError
        The run did not reach stage 10, ``solve``, or holds no resolved case.
    """
    opened = open_run(directory, store=store)
    fields = opened.fields
    solve = opened.artefacts["solve"]
    return write_solution_fields(fields, opened.directory / FIELDS_FILENAME, solve=solve.hash)


@dataclass
class _Walk:
    document: CaseDocument
    resolved: ResolvedCase
    store: Store
    arguments: Mapping[str, Mapping[str, StageOption]]
    workspace: Path | None
    only: bool
    artefacts: dict[str, Artefact] = field(default_factory=dict)
    records: list[StageRecord] = field(default_factory=list)
    contributed: list[ContributedDeviation] = field(default_factory=list)
    manifest_records: list[tuple[str, ManifestRecord]] = field(default_factory=list)
    records_manifest: bool = True
    base: Path | None = None
    scratch: Path | None = None
    held: bool = False
    overwrite_workspace: bool = False
    own: Mapping[str, FunctionStage] = field(default_factory=dict)
    mark: bool = True
    digests: dict[Path, str] = field(default_factory=dict)

    def hash_inputs(self, roles: Iterable[str]) -> None:
        # The case file is given by its own text, so no role here is it.
        files = input_files(self.resolved, None)
        for path in (files[role] for role in roles if role in files):
            if path.is_file():
                self.digests[path.resolve()] = file_hash(path)

    def describe(self, name: str) -> StageDescription:
        found = self.own.get(name)
        return found.describe() if found is not None else describe(name)

    def inputs(self, name: str, *, own: bool = False) -> StageInputs:
        return StageInputs(
            resolved=self.resolved,
            upstream=offered(name, self.artefacts, own=own, description=self.describe(name)),
        )

    def construct(self, name: str) -> Stage:
        if name in self.own:
            return self.own[name]
        extra = dict(self.arguments.get(name, {}))
        description = describe(name)
        if description.takes_store:
            extra["store"] = self.store
        if not description.takes_workspace:
            return create(name, **extra)
        root = self.workspace
        if root is None:
            if self.scratch is None:
                self.scratch = self.store.scratch(held=self.held)
            root = self.scratch
        directory = root / name
        directory.mkdir(parents=True, exist_ok=True)
        return create(
            name, workspace=directory, overwrite_workspace=self.overwrite_workspace, **extra
        )

    def keyed(self, name: str) -> Stage:
        # Built to compute a key only: no workspace, so no scratch directory is made.
        if name in self.own:
            return self.own[name]
        if self.describe(name).takes_store:
            return create(name, store=self.store)
        return create(name)

    def stored(self, name: str, key: Artefact) -> tuple[bool, Artefact | None]:
        if self.describe(name).key_is_artefact:
            return self.store.contains(key, mark=self.mark), key
        found = self.store.get(key.schema, key.hash, mark=self.mark)
        return found is not None, found


def _keying_walk(
    resolved: ResolvedCase, store: Store, stages: Mapping[str, FunctionStage] | None
) -> _Walk:
    return _Walk(
        document=resolved.document,
        resolved=resolved,
        store=store,
        arguments={},
        workspace=None,
        only=True,
        own=with_installed(stages),
    )


def _given(
    document: CaseDocument, resolved: ResolvedCase | None, base: Path | None
) -> ResolvedCase:
    if resolved is None:
        return resolve(document, base=base)
    if resolved.document is not document:
        raise InvalidValueError(
            f"The resolved case {resolved.name!r} was not resolved from the document "
            f"{document.name!r} passed with it."
        )
    return resolved


def offered(
    name: str,
    artefacts: Mapping[str, Artefact],
    *,
    own: bool = False,
    description: StageDescription | None = None,
) -> dict[str, Artefact]:
    """Return the artefacts a stage is handed: those its description declares."""
    declared = set((description or describe(name)).inputs) | ({name} if own else set())
    return {key: artefact for key, artefact in artefacts.items() if key in declared}


def _solve_inputs(resolved: ResolvedCase, artefacts: Mapping[str, Artefact]) -> StageInputs:
    check_recorded(resolved, artefacts)
    return StageInputs(resolved=resolved, upstream=offered("solve", artefacts, own=False))


def selected_stages(  # noqa: C901
    resolved: ResolvedCase,
    upto: str | None,
    *,
    stages: Mapping[str, FunctionStage] | None = None,
) -> tuple[str, ...]:
    """Return the stages this case runs: every one, or the inputs of upto and upto.

    Parameters
    ----------
    upto
        The stage to walk to, or None for every stage.
    stages
        Stages of one's own, which follow every stage of the pipeline and the installed ones.
    """
    own = with_installed(stages)

    def described(name: str) -> StageDescription:
        return own[name].describe() if name in own else describe(name)

    supplied = resolved.charge is not None or resolved.eps_r is not None or resolved.derives_eps_r
    deposits = resolved.deposits_charge
    dropped = set() if supplied or deposits else {"charge"}
    if (
        not deposits
        and not resolved.density_protonated
        and (upto != "protonation" or not resolved.protonates)
    ):
        # Protonation feeds nothing unless a deposition or the protonated density reads it,
        # and costs about a minute per frame, so it runs only as a walk's named target.
        dropped.add("protonation")
    order = (*walk_order(), *own)
    sections = type(resolved.document).model_fields
    absent: dict[str, str] = {}
    for name in order:
        section = described(name).needs_section
        if section is None:
            continue
        if section not in sections:
            # ``register`` cannot check this: ``core`` does not import the case
            # schema. Named here rather than left to ``getattr``, because every
            # walk reads every registered stage's section, whatever its target.
            raise InvalidValueError(
                f"The stage {name!r} declares needs_section {section!r}, which is not a top-level "
                f"case section. The sections are {', '.join(sorted(sections))}."
            )
        if getattr(resolved.document, section) is None:
            absent[name] = section
    dropped.update(absent)
    # A supplied profile is stage 4's output, so stages 2 to 4 do not run beside it.
    superseded = {"density", "symmetry", "contour"} if resolved.profile is not None else set()
    dropped.update(superseded)
    if not resolved.generates_mesh:
        dropped.add("region")
    # A stage whose case drops one of its required inputs has nothing to read.
    # One pass suffices: registration order is a dependency order, so an input
    # is decided before the stage reading it.
    unfed: dict[str, str] = {}
    for name in order:
        if name in dropped:
            continue
        description = described(name)
        for needed in description.inputs:
            if needed not in description.optional_inputs and needed in dropped:
                unfed[name] = needed
                dropped.add(name)
                break
    walked = tuple(name for name in order if name not in dropped)
    if upto is None:
        return walked
    if upto in walked:
        closure = {upto}
        # Stage 2 reads the protonation only under geometry.density.atoms: protonated; a walk
        # to it under as_loaded must not pay for a protonation that another stage may have kept.
        for name in reversed(walked[: walked.index(upto) + 1]):
            if name in closure:
                closure.update(
                    needed
                    for needed in described(name).inputs
                    if (name, needed) != ("density", "protonation") or resolved.density_protonated
                )
        return tuple(name for name in walked if name in closure)
    if upto in absent:
        raise UnknownStageError(
            f"Stage {upto!r} is registered, but case {resolved.name!r} has no "
            f"{absent[upto]}: section. There is nothing for the stage to read. Add the "
            "section, or choose another stage.",
            case_paths=(absent[upto],),
        )
    if upto in superseded:
        raise UnknownStageError(
            f"Stage {upto!r} is registered, but case {resolved.name!r} supplies "
            "inputs.profile, the output of stage 4. Stages 2 to 4 do not run. Remove "
            "inputs.profile, or choose another stage.",
            case_paths=("inputs.profile",),
        )
    if upto in unfed:
        raise UnknownStageError(
            f"Stage {upto!r} is registered, but case {resolved.name!r} does not walk "
            f"{unfed[upto]!r}. The stage requires it as an input, so there is nothing for "
            "the stage to read. Choose another stage."
        )
    if upto == "protonation":
        raise UnknownStageError(
            f"Stage 'protonation' is registered, but case {resolved.name!r} "
            + (
                "supplies inputs.charge. That input replaces what stage 7 makes of the "
                "protonation. Remove inputs.charge, or choose another stage."
                if resolved.charge is not None
                else "has no structure: section and supplies no inputs.pqr. There is nothing "
                "to protonate. Add one of them, or choose another stage."
            ),
            case_paths=(
                ("inputs.charge",) if resolved.charge is not None else ("structure", "inputs.pqr")
            ),
        )
    if upto == "region":
        raise UnknownStageError(
            f"Stage 'region' is registered, but case {resolved.name!r} supplies inputs.mesh. "
            "There is no region to assemble. Remove inputs.mesh, or choose another stage.",
            case_paths=("inputs.mesh",),
        )
    if upto in order:
        raise UnknownStageError(
            f"Stage {upto!r} is registered, but case {resolved.name!r} supplies neither "
            "inputs.charge nor inputs.eps_r, and it deposits no charge. There is nothing for "
            "the stage to read. Choose another stage.",
            case_paths=("inputs.charge", "inputs.eps_r"),
        )
    raise UnknownStageError(
        f"The pipeline has no stage {upto!r}. It walks {', '.join(walked)}. "
        "Choose one of these stages."
    )


def _contributed(stage: Stage, inputs: StageInputs) -> tuple[ContributedDeviation, ...]:
    if not isinstance(stage, ContributesDeviations):
        return ()
    return stage.deviations(inputs)


def _slice(progress: Progress | None, low: float, high: float, name: str) -> Progress | None:
    if progress is None:
        return None

    def scaled(fraction: float, message: str) -> None:
        progress(low + (high - low) * min(1.0, max(0.0, fraction)), f"{name}: {message}")

    return scaled


def _resolve_stage(  # noqa: PLR0913
    walk: _Walk,
    stage: Stage,
    name: str,
    inputs: StageInputs,
    key: Artefact,
    *,
    substitute: bool,
    progress: Progress | None,
    cancel: CancelToken | None,
    on_solve: SolveHook | None = None,
) -> Artefact:
    if on_solve is not None and isinstance(stage, SolveReporting):
        stage = stage.with_solve_hook(on_solve)
    if walk.describe(name).key_is_artefact:
        # The key is the whole artefact. Running the stage as well would be its
        # whole work twice for an artefact that carries no file, so the key is
        # the answer; it still goes into the store, so the run record points
        # somewhere.
        if walk.store.contains(key):
            walk.store.hits += 1
            return key
        walk.store.misses += 1
        return walk.store.put(key)
    if substitute:
        _, found = walk.stored(name, key)
        if found is None:
            raise MissingUpstreamError(
                f"Stage {name!r} produces {key.schema} {key.short_hash}. It is not in the "
                f"store at {walk.store.root}, and 'only' refuses to compute it. Run the "
                f"pipeline through {name!r} first, or remove 'only'."
            )
        walk.store.hits += 1
        return found
    return walk.store.get_or_compute(
        key, lambda: stage.run(inputs, progress=progress, cancel=cancel)
    )


def input_files(resolved: ResolvedCase, case_path: Path | None) -> dict[str, Path]:
    """Return the run's input files by role, keeping only files that exist as paths."""
    files: dict[str, Path] = {}
    if case_path is not None:
        files["case"] = case_path.resolve()
    for role, supplied in (
        ("mesh", resolved.mesh),
        ("profile", resolved.profile),
        ("charge", resolved.charge),
        ("eps_r", resolved.eps_r),
        ("pqr", resolved.pqr),
    ):
        if supplied is not None and supplied.path is not None:
            files[role] = supplied.path
    files.update(resolved.correction_files)
    record = resolved.document.models_record
    if record is not None:
        for model_file in record.files:
            files[f"models.{model_file.kind}"] = model_file.path
            if model_file.parent is not None:
                files[f"models.{model_file.kind}.parent"] = model_file.parent
    if resolved.structure is not None:
        files["structure"] = resolved.structure.spec.source.path
        trajectory = resolved.structure.spec.ensemble.trajectory
        if trajectory is not None:
            files["trajectory"] = trajectory
    return files


def _extension_records(walk: _Walk) -> list[dict[str, str]]:
    # The case's registrations and each installed stage walked, by kind and name (section 5.3.3).
    stages = [INSTALLED_STAGES.used(name) for name in walk.artefacts]
    found = [*walk.resolved.extensions, *(each for each in stages if each is not None)]
    return [each.summary() for each in sorted(found, key=lambda each: (each.kind, each.name))]


def _manifest(walk: _Walk, *, case_text: str, case_path: Path | None) -> Manifest:
    case = walk.artefacts.get("case")
    record = walk.document.models_record
    written = walk.document.variables_record
    # Each stage states its own record, read from its own artefact: a manifest that recomputed
    # what a stage did could report a mode or a start the run did not use.
    records = merged(walk.manifest_records)
    return build(
        walk.document,
        case_text=case_text,
        case_hash=case.hash if case is not None else CaseArtefact(walk.document).hash,
        records=records,
        input_files=input_files(walk.resolved, case_path),
        base=walk.base,
        overrides=None if record is None else record.overrides,
        variables=None if written is None else written.manifest(walk.document),
        upstream=dict(walk.artefacts),
        charge_reason=None if "charge" in walk.artefacts else _charge_reason(walk),
        protonation_reason=None if "protonation" in walk.artefacts else _protonation_reason(walk),
        electrolyte=walk.resolved.electrolyte,
        contributed_deviations=tuple(walk.contributed),
        extensions=_extension_records(walk),
        digests=walk.digests,
        terms=[
            (term.name, term.clause, term.verified_by)
            for term in terms_in_force(case_model(walk.resolved))
        ],
    )


def _short_of_stage_7(walk: _Walk) -> str:
    order = walk_order()
    if walk.records and "charge" in order:
        target = str(walk.records[-1].name)
        if target in order and order.index(target) > order.index("charge"):
            return f"the walk to {target!r} does not read stage 7, so it did not run it"
    return "the walk stopped before stage 7"


def _protonation_reason(walk: _Walk) -> str:
    resolved = walk.resolved
    if not resolved.protonates and not resolved.density_protonated:
        return (
            "this case supplies inputs.charge, which replaces what stage 7 makes of a protonation"
            if resolved.charge is not None
            else "this case carries no structure: section and supplies no inputs.pqr"
        )
    if not resolved.deposits_charge and not resolved.density_protonated:
        return (
            f"physics.model {resolved.model!r} declares no fixed_charge, so nothing deposits a "
            "protonation; it runs only when a walk names it, as `nanopnp stage protonation`"
        )
    return _short_of_stage_7(walk)


def _charge_reason(walk: _Walk) -> str:
    resolved = walk.resolved
    if (
        resolved.deposits_charge
        or resolved.charge is not None
        or resolved.eps_r is not None
        or resolved.derives_eps_r
    ):
        return _short_of_stage_7(walk)
    if resolved.protonates:
        return (
            f"physics.model {resolved.model!r} declares no fixed_charge, so stage 7 deposits "
            "nothing, and the case supplies neither inputs.charge nor inputs.eps_r"
        )
    return (
        "this run supplied neither inputs.charge nor inputs.eps_r and carries no structure: "
        "section and no inputs.pqr, so stage 7 had nothing to deposit or read"
    )


def run_document(  # noqa: PLR0913
    document: CaseDocument,
    *,
    case_text: str,
    case_path: Path | None = None,
    base: Path | None = None,
    store: Store | None = None,
    upto: str | None = None,
    only: bool = False,
    arguments: Mapping[str, Mapping[str, StageOption]] | None = None,
    workspace: Path | None = None,
    overwrite_workspace: bool = False,
    write: bool = True,
    progress: Progress | None = None,
    cancel: CancelToken | None = None,
    on_stage: StageHook | None = None,
    on_solve: SolveHook | None = None,
    on_artefact: ArtefactHook | None = None,
    stages: Mapping[str, FunctionStage] | None = None,
    resolved: ResolvedCase | None = None,
) -> RunResult:
    """Walk the pipeline for one validated case and return what it produced.

    Parameters
    ----------
    case_text
        The case file verbatim, embedded in the manifest.
    case_path
        Where the case was read from; ``None`` for a case assembled in memory.
    base
        The directory a relative path of the case is read against; the working directory when
        ``None``.
    upto
        Stop after this stage; ``None`` walks the whole pipeline.
    only
        Take every upstream payload-writing stage from the store, aborting naming it if absent.
    arguments
        Per-stage constructor arguments, by stage name; none enters an artefact key.
    workspace
        Directory for the file-writing stages; a fresh one under ``store`` when ``None``.
    overwrite_workspace
        Let the stages replace files an earlier run left in ``workspace``; refused otherwise.
    write
        Whether to write the run directory.
    progress
        Called with a monotone fraction in [0, 1] and a message.
    cancel
        Checked before every stage and threaded into each of them.
    on_stage
        Called before each stage with its name and its position in the walk.
    on_solve
        Called with each continuation rung and accepted Newton step of the solve.
    on_artefact
        Called after each stage with its artefact's schema, hash and whether the store held it.
    stages
        Stages of one's own, by name, walked after every stage of the pipeline.
    resolved
        The document already resolved against ``base``, so it is not resolved again; another
        document's is refused.

    Raises
    ------
    MissingUpstreamError
        If ``only`` is set and an upstream artefact is not in the store.
    nanopnp.post.outputs.SelectionError
        If the walk reaches the quantities and ``outputs`` names one that no single run gives.
    nanopnp.core.stages.Cancelled
        If ``cancel`` turns true; no run directory is written.
    """
    target = store if store is not None else Store()
    walk = _Walk(
        document=document,
        resolved=_given(document, resolved, base),
        base=base,
        store=target,
        arguments=dict(arguments or {}),
        workspace=Path(workspace) if workspace is not None else None,
        only=only,
        overwrite_workspace=overwrite_workspace,
        own=with_installed(stages),
    )
    if "qoi" in selected_stages(walk.resolved, upto, stages=walk.own):
        # The stage refuses the same words, after a solve that may take hours.
        check_selection(walk.resolved.outputs)
    # Taken before they are read: a file edited while the solve runs is not the one it read.
    late = {role for roles in _READ_BY.values() for role in roles}
    walk.hash_inputs(role for role in input_files(walk.resolved, None) if role not in late)
    read = walk.resolved.correction_digests
    walk.digests |= {Path(path).resolve(): digest for path, digest in read.items()}
    if case_path is not None and document.models_record is None:
        # The run folder's case.yaml is this text, and a reproduction hashes that file.
        text = case_text.encode("utf-8")
        walk.digests[case_path.resolve()] = hashlib.sha256(text).hexdigest()
    elif case_path is not None and case_path.is_file():
        walk.digests[case_path.resolve()] = file_hash(case_path)
    try:
        with target.using() as walk.held:
            return _walk(
                walk,
                upto=upto,
                case_text=case_text,
                case_path=case_path,
                write=write,
                progress=progress,
                cancel=cancel,
                on_stage=on_stage,
                on_solve=on_solve,
                on_artefact=on_artefact,
            )
    finally:
        if walk.scratch is not None:
            # Store.put copied every payload a stage wrote here into the store,
            # and every artefact the walk holds points there, so nothing reads
            # this directory once the walk is over. Left behind, it doubled every
            # mesh, field export and solution on disk, once per sweep member.
            shutil.rmtree(walk.scratch, ignore_errors=True)


def stored_upstream(
    document: CaseDocument,
    *,
    store: Store,
    feeding: str = "solve",
    base: Path | None = None,
    stages: Mapping[str, FunctionStage] | None = None,
    resolved: ResolvedCase | None = None,
) -> dict[str, Artefact]:
    """Return the artefacts a walk hands feeding, read from the store without running a stage.

    Parameters
    ----------
    store
        Where the payload-writing stages' artefacts are looked up.
    base
        The directory a relative path of the case is read against.
    stages
        Stages of one's own, keyed as the walk keys them.
    resolved
        The document already resolved against ``base``, so it is not resolved again; another
        document's is refused.
    """
    walk = _keying_walk(_given(document, resolved, base), store, stages)
    for name in selected_stages(walk.resolved, feeding, stages=walk.own)[:-1]:
        # Built as the walk builds it: a mesh named by its store hash is keyed from the store.
        key = walk.keyed(name).key(walk.inputs(name))
        if walk.describe(name).key_is_artefact:
            walk.artefacts[name] = key
            continue
        _, found = walk.stored(name, key)
        if found is None:
            raise MissingUpstreamError(
                f"Stage {name!r} of case {document.name!r} produces {key.schema} "
                f"{key.short_hash}. It is not in the store at {store.root}. Run the pipeline "
                f"through {name!r} first."
            )
        walk.artefacts[name] = found
    return walk.artefacts


def stage_inputs(
    document: CaseDocument,
    stage: str,
    *,
    store: Store | None = None,
    base: Path | None = None,
    stages: Mapping[str, FunctionStage] | None = None,
    resolved: ResolvedCase | None = None,
    cancel: CancelToken | None = None,
) -> StageInputs:
    """Return what a walk hands ``stage``, building the stages it reads as the walk builds them.

    Writes no run directory; the stages' artefacts go into ``store`` as a walk's do.

    Parameters
    ----------
    base
        The directory a relative path of the case is read against.
    stages
        Stages of one's own, built as the walk builds them.
    resolved
        The document already resolved against ``base``, so it is not resolved again; another
        document's is refused.

    Raises
    ------
    UnknownStageError
        If this case does not walk ``stage``.
    nanopnp.core.stages.Cancelled
        If ``cancel`` turns true.
    """
    target = store if store is not None else Store()
    walk = _Walk(
        document=document,
        resolved=_given(document, resolved, base),
        store=target,
        arguments={},
        workspace=None,
        only=False,
        own=with_installed(stages),
        records_manifest=False,
    )
    try:
        with target.using() as walk.held:
            for name in selected_stages(walk.resolved, stage, stages=walk.own)[:-1]:
                check_cancelled(cancel, f"stage {name!r}")
                _build_stage(
                    walk, name, substitute=False, progress=None, cancel=cancel, on_solve=None
                )
            return walk.inputs(stage)
    finally:
        if walk.scratch is not None:
            # As in run_document: every payload is in the store by now.
            shutil.rmtree(walk.scratch, ignore_errors=True)


class Identity(NamedTuple):
    """What a forecast knows of one stage: the hash it keys by, and whether a walk builds it."""

    hash: str
    built: bool


class _NotBuiltPayload(Mapping[str, Path]):
    # The payload of an artefact no stage has built: any read of it is a forecast's question.

    def __init__(self, stage: str) -> None:
        self._stage = stage

    def _refuse(self) -> NotBuilt:
        return NotBuilt(self._stage)

    def __getitem__(self, key: str) -> Path:
        raise self._refuse()

    def __contains__(self, key: object) -> bool:
        raise self._refuse()

    def __iter__(self) -> Iterator[str]:
        raise self._refuse()

    def __len__(self) -> int:
        raise self._refuse()


def keyed_walk(
    resolved: ResolvedCase,
    *,
    store: Store,
    stages: Mapping[str, FunctionStage] | None = None,
    planned: set[str],
    upto: str | None = None,
    looked: dict[tuple[str, str], tuple[bool, Artefact | None]] | None = None,
) -> dict[str, Identity]:
    """Return each stage's identity for ``resolved``, running none of them.

    A stage is built unless the store or an earlier point of the same forecast holds its
    hash. ``planned`` collects the hashes the forecast builds, across points. With ``upto``,
    only that stage and its inputs are keyed, so a later stage's check does not refuse. ``looked``
    keeps what the store was found to hold of each hash, across points, so that each is read once.
    """
    # A forecast reads nothing, so it leaves the order a clean-up removes entries in alone: the
    # stages it builds read through the same unmarked store.
    walk = _keying_walk(resolved, store.unmarked(), stages)
    walk.mark = False
    identities: dict[str, Identity] = {}
    for name in selected_stages(resolved, upto, stages=walk.own):
        description = walk.describe(name)
        stage = walk.keyed(name)
        inputs = walk.inputs(name)
        try:
            key = stage.key(inputs)
        except NotBuilt:
            digest = _forecast_digest(name, stage, description, inputs, resolved, identities)
            built = digest not in planned
            planned.add(digest)
            identities[name] = Identity(digest, built)
            walk.artefacts[name] = Artefact(
                schema=description.artefact_schema,
                parameters={"forecast": digest},
                payload=_NotBuiltPayload(name),
            )
            continue
        entry = (key.schema, key.hash)
        if looked is None or entry not in looked:
            found = walk.stored(name, key)
            if looked is not None:
                looked[entry] = found
        else:
            found = looked[entry]
        held, stored = found
        walk.artefacts[name] = stored if stored is not None else _standing_in(key, name)
        built = not held and key.hash not in planned
        if not held:
            planned.add(key.hash)
        identities[name] = Identity(key.hash, built)
    return identities


def _forecast_digest(
    name: str,
    stage: Stage,
    description: StageDescription,
    inputs: StageInputs,
    resolved: ResolvedCase,
    identities: Mapping[str, Identity],
) -> str:
    # A stage that forecasts itself names everything its key reads; any other is
    # taken to read its case and every input it declares.
    if isinstance(stage, Forecastable):
        parameters: Mapping[str, Canonicalisable] = stage.forecast_parameters(inputs)
        read: dict[str, str] = {}
    else:
        case = identities.get("case")
        parameters = {"case": case.hash if case else CaseArtefact(resolved.document).hash}
        read = {
            needed: identities[needed].hash for needed in description.inputs if needed in identities
        }
    return content_hash(FORECAST_SCHEMA, {"stage": name, "parameters": dict(parameters)}, read)


def _standing_in(key: Artefact, name: str) -> Artefact:
    return Artefact(
        schema=key.schema,
        parameters=key.parameters,
        inputs=key.inputs,
        payload=_NotBuiltPayload(name),
    )


def _build_stage(
    walk: _Walk,
    name: str,
    *,
    substitute: bool,
    progress: Progress | None,
    cancel: CancelToken | None,
    on_solve: SolveHook | None,
) -> StageRecord:
    started = time.perf_counter()
    hits = walk.store.hits
    stage = walk.construct(name)
    inputs = walk.inputs(name)
    artefact = _resolve_stage(
        walk,
        stage,
        name,
        inputs,
        stage.key(inputs),
        substitute=substitute,
        progress=progress,
        cancel=cancel,
        on_solve=on_solve,
    )
    walk.artefacts[name] = artefact
    # After the artefact is recorded, and on inputs rebuilt so that the
    # stage's own artefact is present under its own name: a stage that
    # already wrote what it found into its parameters answers from there
    # rather than reading and gating its input a second time.
    own = walk.inputs(name, own=True)
    walk.contributed.extend(_contributed(stage, own))
    if walk.records_manifest and isinstance(stage, RecordsManifest):
        walk.manifest_records.append((name, stage.manifest_record(own)))
        # Refused at the stage that clashes, not after every later stage has run.
        merged(walk.manifest_records)
    record = StageRecord(
        stage=name,
        number=walk.describe(name).number,
        schema=artefact.schema,
        hash=artefact.hash,
        cached=walk.store.hits > hits,
        seconds=time.perf_counter() - started,
    )
    walk.records.append(record)
    logger.info(
        "stage %s %s %s in %.3f s",
        name,
        artefact.short_hash,
        "from the store" if record.cached else "computed",
        record.seconds,
    )
    return record


def _walk(  # noqa: PLR0913
    walk: _Walk,
    *,
    upto: str | None,
    case_text: str,
    case_path: Path | None,
    write: bool,
    progress: Progress | None,
    cancel: CancelToken | None,
    on_stage: StageHook | None,
    on_solve: SolveHook | None,
    on_artefact: ArtefactHook | None,
) -> RunResult:
    document = walk.document
    stages = selected_stages(walk.resolved, upto, stages=walk.own)
    weights = [walk.describe(name).weight for name in stages]
    total = sum(weights)
    offsets = [sum(weights[:index]) / total for index in range(len(stages) + 1)]

    for index, name in enumerate(stages):
        check_cancelled(cancel, f"stage {name!r}")
        low, high = offsets[index], offsets[index + 1]
        if on_stage is not None:
            on_stage(name, index, len(stages))
        report(progress, low, f"stage {name}")
        walk.hash_inputs(_READ_BY.get(name, ()))
        record = _build_stage(
            walk,
            name,
            substitute=walk.only and index < len(stages) - 1,
            progress=_slice(progress, low, high, name),
            cancel=cancel,
            on_solve=on_solve,
        )
        if on_artefact is not None:
            # After ``_resolve_stage`` has put the artefact in the store or found
            # it there, so a reader told this hash can read the entry at once.
            # Handed the record's values, never a key: the hook cannot reach one.
            artefact = walk.artefacts[name]
            on_artefact(name, artefact.schema, artefact.hash, record.cached)
    report(progress, 1.0, f"{len(stages)} stages complete")

    manifest = _manifest(walk, case_text=case_text, case_path=case_path)
    # A truncated walk is another record of the same case; it must not replace the
    # run record a complete walk wrote, because QR-08 reproduces from that one.
    # Complete when it walks every stage this case walks. Reaching the last one is
    # not enough: a walk runs its target's input closure, so a target
    # walked last that reads only some of the stages before it is still truncated.
    complete = stages == selected_stages(walk.resolved, None, stages=walk.own)
    result = RunResult(
        directory=walk.store.run_directory(
            document.name,
            _run_key(manifest, document.physics.names),
            upto=None if complete else stages[-1],
        ),
        manifest=manifest,
        artefacts=dict(walk.artefacts),
        stages=tuple(walk.records),
        store=walk.store,
        resolved=walk.resolved,
    )
    if write:
        result.write()
        logger.info("run %r written to %s", document.name, result.directory)
    return result


def _run_key(manifest: Manifest, names: Mapping[str, str] | None = None) -> str:
    # The case hash does not cover input file contents; a regenerated file at the same path
    # must not overwrite the earlier run. Nor does it cover an installed extension's code.
    files = manifest.inputs.get("files")
    digests: dict[str, Canonicalisable] = {}
    if isinstance(files, Mapping):
        digests = {role: record["sha256"] for role, record in sorted(files.items())}
    keyed: dict[str, Canonicalisable] = {"case": manifest.case_hash, "files": digests}
    used = manifest.inputs.get("extensions")
    if used:
        # Only where there is one, so no run of a case without an extension moves.
        keyed["extensions"] = used
    if names:
        # The case's hash leaves the table out, so a renamed case built in memory would
        # otherwise write over its twin's folder; only where there is one, as above.
        keyed["names"] = dict(names)
    return content_hash(_RUN_KEY_SCHEMA, keyed)


def export_run(
    directory: str | Path, out: str | Path | None = None, *, store: Store | None = None
) -> tuple[Path, ...]:
    """Export a finished run's solved fields and its case file; return the files written.

    The fields are restored from the store and written as stage 12 writes them; the case file and
    the correction files it names by path are the run folder's, byte for byte.

    Parameters
    ----------
    out
        The folder written into; the run's ``export`` folder where None.
    store
        Artefact store overriding the one the run record names.

    Raises
    ------
    UnknownNameError
        The run did not reach stage 10, ``solve``.
    StoreError
        The store no longer holds the run's solve.
    InvalidValueError
        ``out`` is a file.
    """
    opened = open_run(directory, store=store)
    solve = opened.artefacts.get("solve")
    if solve is None:
        reached = ", ".join(record.name for record in opened.stages) or "none"
        where = opened.store.root if opened.store is not None else None
        if "solve" not in {record.name for record in opened.stages}:
            raise UnknownNameError(
                f"The run in {opened.directory} did not reach stage 10, 'solve', so it has no "
                f"fields to export. Its record reached {reached}."
            )
        raise StoreError(
            f"The store at {where} no longer holds the 'solve' artefact of the run in "
            f"{opened.directory}. Its record reached {reached}. Point --store at the store the "
            "run used, or run it again."
        )
    if opened.resolved is None:
        raise UnknownNameError("The fields are restored with the resolved case. This run has none.")
    target = opened.directory / EXPORT_DIRNAME if out is None else Path(out)
    if target.exists() and not target.is_dir():
        raise InvalidValueError(
            "The export's target is a file, not a folder to export a run's fields into. "
            "Give a folder.",
            file=str(target),
        )
    written = export_solution(_solve_inputs(opened.resolved, opened.artefacts), solve, target)
    source = opened.directory / CASE_FILENAME
    case = target / CASE_FILENAME
    # An export into the run's own folder holds its case file already.
    if not (case.exists() and case.samefile(source)):
        shutil.copyfile(source, case)
    copies: list[Path] = []
    kept = held_corrections(opened.directory, opened.manifest.inputs)
    for held in dict.fromkeys(kept.values()):
        copy = target / CORRECTIONS_DIRNAME / held.name
        copy.parent.mkdir(exist_ok=True)
        if not (copy.exists() and copy.samefile(held)):
            shutil.copyfile(held, copy)
        copies.append(copy)
    return (*written.paths(), case, *copies)
