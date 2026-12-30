"""The handle of a run directory: its artefacts, its report, its figures and its script."""

from __future__ import annotations

import html
import json
import threading
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from functools import cached_property
from pathlib import Path
from typing import TYPE_CHECKING, Literal

from nanopnp.core.errors import (
    EXIT_CASE,
    EXIT_GATE,
    InvalidValueError,
    NanopnpError,
    UnknownNameError,
)
from nanopnp.core.hashing import Canonicalisable, JSONValue, canonical, decode_floats
from nanopnp.core.stages import (
    MissingExtraError,
    StageDescription,
    describe,
    draw,
    figure_target,
    walk_order,
)
from nanopnp.io.artefact import FIELD_NORMS, Artefact, StageInputs, figure_html, summary_html
from nanopnp.io.manifest import Manifest
from nanopnp.io.runs import ArtefactRef, RunRecord, StageRecord, carried, held_record, write_record
from nanopnp.io.store import Store, atomic_write_bytes
from nanopnp.mesh.ingest import deployed_mesh
from nanopnp.numerics.measures import AXISYMMETRIC
from nanopnp.physics.registry import declaration, transport_model
from nanopnp.post.export import SolutionFields, check_recorded, restored, solution_fields
from nanopnp.post.qoi import cis_referenced_bias
from nanopnp.post.sections import SECTION_CURRENTS, SectionCurrents, section_currents
from nanopnp.post.stage import membrane_band

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from matplotlib.axes import Axes
    from matplotlib.figure import Figure

    from nanopnp.io.resolved import ResolvedCase

_SECTIONS: dict[tuple[str, tuple[float, ...], bool], SectionCurrents] = {}

_SECTIONS_LOCK = threading.Lock()

_KEPT_SECTIONS = 8

CORRECTIONS_DIRNAME = "corrections"
"""The folder of a run's directory that keeps the correction files its case names by path."""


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
    """One completed run: its artefacts, its manifest and where they were written.

    Parameters
    ----------
    replaced
        Whether ``directory`` was there before this run wrote it, as an earlier run of the same case
        leaves it.
    """

    directory: Path
    manifest: Manifest
    artefacts: Mapping[str, Artefact]
    stages: tuple[StageRecord, ...] = ()
    store: Store | None = None
    resolved: ResolvedCase | None = None
    replaced: bool = False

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
