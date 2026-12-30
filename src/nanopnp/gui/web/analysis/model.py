"""The runs that Analysis can show: their records, states, deviations and fields."""

from __future__ import annotations

import json
import math
import threading
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any, ClassVar

from nanopnp.api.project import Project, RunState
from nanopnp.api.results import RunData
from nanopnp.core.errors import NanopnpError
from nanopnp.core.hashing import decode_floats
from nanopnp.gui.web.fields import label_of
from nanopnp.gui.web.numbers import typeset
from nanopnp.gui.web.study import text_of
from nanopnp.io.manifest import MANIFEST_FILENAME
from nanopnp.io.runs import RunRecord
from nanopnp.io.stamps import KEPT_RUNS, Stamped
from nanopnp.plot.data import qoi_rows
from nanopnp.post.fields import FIELDS_FILENAME
from nanopnp.sweep.collect import SweepCollectionError, read_members

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.post.fields import SolutionFields

_KEPT_FIELDS = 4


@dataclass(frozen=True)
class RunChoice:
    """A run the explorer can show: a study's own run or a member of one of its sweeps.

    Parameters
    ----------
    sweep
        The sweep's folder name, or ``""`` for a run of the study itself.
    status
        ``ok``, or how a sweep's member ended.
    """

    directory: Path
    study: str
    label: str
    bias_V: float | None
    current_A: float | None
    sweep: str = ""
    status: str = "ok"
    conductance_S: float | None = None


def _number(value: object) -> float | None:
    return float(value) if isinstance(value, int | float) and math.isfinite(value) else None


def _json(path: Path) -> dict[str, Any]:
    # One that does not open raises, so that nothing keeps it as one that holds nothing.
    try:
        # A manifest writes a float that JSON cannot hold, as NaN, encoded.
        found = decode_floats(json.loads(path.read_text(encoding="utf-8")))
    except ValueError:
        return {}
    return found if isinstance(found, dict) else {}


def _bias_text(bias_V: float | None) -> str:
    return "no bias recorded" if bias_V is None else typeset(f"{bias_V * 1e3:+.4g} mV")


UNKNOWN_DEVIATIONS = (
    "The run's manifest is missing or does not count the deviations. It is not known whether a "
    "switch is away from the validated default."
)
"""The line shown for a run whose manifest does not count its deviations."""

# The tree of results counts each run's deviations, a sweep's points among them, at each read.
_DEVIATIONS: Stamped[list[str]] = Stamped(most=KEPT_RUNS)


class AnalysisModel:
    """What the Analysis suite reads of a project: its runs, their records and their fields."""

    # Shared by every model of the server: a fields file read once serves each page.
    _fields: ClassVar[dict[tuple[Path, int, str], SolutionFields]] = {}
    _lock: ClassVar[threading.Lock] = threading.Lock()

    def __init__(self, project: Project) -> None:
        self.project = project

    def studies(self) -> tuple[str, ...]:
        """Return the project's studies."""
        return tuple(self.project.items("study"))

    def choices(self, study: str) -> tuple[RunChoice, ...]:
        """Return a study's runs, newest first, then its sweeps' members in their order."""
        found: list[RunChoice] = []
        for directory in self.project.runs.newest_first(study):
            record = self.record(directory)
            held: Mapping[str, Any] = {} if record is None else record.quantities
            bias = _number(held.get("bias_V"))
            found.append(
                RunChoice(
                    directory,
                    study,
                    f"Run {directory.name[:8]}, {_bias_text(bias)}",
                    bias,
                    _number(held.get("current_A")),
                    conductance_S=_number(held.get("conductance_S")),
                )
            )
        for sweep in self.project.runs.sweeps(study):
            try:
                members = read_members(sweep)
            except SweepCollectionError:
                continue
            for member in members:
                if member.directory is None:
                    continue
                directory = self.project.runs.member(sweep, member.directory)
                quantities = member.quantities or {}
                bias = _number(quantities.get("bias_V"))
                found.append(
                    RunChoice(
                        directory,
                        study,
                        f"Sweep {sweep.name}, point {member.index + 1}, {_bias_text(bias)}",
                        bias,
                        _number(quantities.get("current_A")),
                        sweep=sweep.name,
                        status=member.status,
                        conductance_S=_number(quantities.get("conductance_S")),
                    )
                )
        return tuple(found)

    def record(self, run: Path) -> RunRecord | None:
        """Return a run's record, or None where the run holds none this version reads."""
        data = RunData.held(run)
        return None if data is None else data.record

    def state(self, run: Path) -> RunState:
        """Return whether a run's solve is in the store, cleaned from it, or never reached."""
        return self.project.runs.state(run)

    def quantity_rows(self, run: Path) -> list[dict[str, str]]:
        """Return a run's quantities of interest as rows of quantity, value and unit."""
        record = self.record(run)
        return [] if record is None else qoi_rows(record.quantities, zeros=True)

    def deviations(self, run: Path) -> list[str]:
        """Return each switch the run set away from its validated default, and each a stage made.

        The list is empty only where the manifest counts no deviation.
        """
        try:
            return list(_DEVIATIONS(run / MANIFEST_FILENAME, self._deviations))
        except OSError:
            # Opened again at the next ask.
            return [UNKNOWN_DEVIATIONS]

    @staticmethod
    def _deviations(manifest: Path) -> list[str]:
        found = _json(manifest).get("deviations")
        if not isinstance(found, dict) or not isinstance(found.get("count"), int):
            # Unread is not none: "None" would credit the run's numbers to the validated model.
            return [UNKNOWN_DEVIATIONS]
        switches = found.get("switches")
        contributed = found.get("contributed")
        lines = [
            f"{label_of(str(switch.get('path')))}: {text_of(switch.get('value'))}, "
            f"validated default {text_of(switch.get('validated_default'))}"
            for switch in (switches if isinstance(switches, list) else ())
            if isinstance(switch, dict)
        ]
        lines += [
            f"{entry.get('source')}: {entry.get('description')}"
            for entry in (contributed if isinstance(contributed, list) else ())
            if isinstance(entry, dict)
        ]
        count = found["count"]
        if count > len(lines):
            lines.append(f"{count - len(lines)} more counted in the manifest and not described")
        return lines

    def solve_hash(self, run: Path) -> str | None:
        """Return the hash of the solve a run's record names, or None."""
        record = self.record(run)
        solve = None if record is None else record.artefacts.get("solve")
        return None if solve is None else solve.hash

    def fields(self, run: Path, *, write: bool = False) -> SolutionFields | None:
        """Return a run's fields from its fields file, or None while it is not written.

        A file written from another solve than the record names is not this run's, and reads
        as not written. The last four read are kept.

        Parameters
        ----------
        write
            Write the fields file first where it reads as not written, from the project's store
            or else the one the run's record names; None where neither holds the solve.
        """
        data = RunData.held(run)
        named = None if data is None else data.record.artefacts.get("solve")
        if data is None or named is None:
            return None
        path = run / FIELDS_FILENAME
        key = _stamped(path, named.hash)
        if key is not None:
            with self._lock:
                if key in self._fields:
                    return self._fields[key]
        fields = data.fields()
        if fields is None and write:
            try:
                fields = self.project.results.fields(run)
            except NanopnpError:
                return None
            key = _stamped(path, named.hash)
        if fields is None or key is None:
            return None
        with self._lock:
            self._fields[key] = fields
            while len(self._fields) > _KEPT_FIELDS:
                self._fields.pop(next(iter(self._fields)))
        return fields


def _stamped(path: Path, solve: str) -> tuple[Path, int, str] | None:
    # A fields file is kept by its time and the solve it is of; None while it is not written.
    try:
        return (path, path.stat().st_mtime_ns, solve)
    except OSError:
        return None
