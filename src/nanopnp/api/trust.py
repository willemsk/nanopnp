"""What a stored run's record says of how far to trust it, gathered in one summary."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.api.results import RunData, _is_number, _manifest_groups
from nanopnp.core.errors import NanopnpError
from nanopnp.io.manifest import MANIFEST_FILENAME, UNVERIFIED
from nanopnp.io.project import SWEEPS_FOLDER
from nanopnp.io.runs import RUN_RECORD_FILENAME
from nanopnp.pipeline.run import check_run, project_of
from nanopnp.sweep.collect import DATASET_FILENAME, read_dataset

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.core.hashing import Canonicalisable

__all__ = ["TrustEntry", "TrustSummary", "trust_of", "trust_summary"]

NAMES_WIDTH = 72
"""The characters in which an entry's words name switches, terms or quantities; the rest are
counted. The first is always named."""


@dataclass(frozen=True)
class TrustEntry:
    """One piece of evidence on a run, as its record holds it.

    Parameters
    ----------
    name
        The entry's key: ``current_routes``, ``charge_conservation``, ``azimuthal_variance``,
        ``deviations``, ``unverified_terms``, ``mesh_error`` or ``run_class``.
    measured
        Whether the record holds it.
    values
        The record's own mapping, unchanged; for an entry that is not measured, the record's
        account of the stage that did not run, or None where it holds none.
    source
        The file and the path in it that ``values`` was read from, as ``<file>:<path>``; None
        where ``values`` is.
    words
        The entry in one line that starts with its short name. The finest detail is in ``values``.
    """

    name: str
    measured: bool
    values: Mapping[str, Canonicalisable] | None
    source: str | None
    words: str


@dataclass(frozen=True)
class TrustSummary:
    """Seven entries on how far to trust a run, each read from its record and none judged."""

    entries: tuple[TrustEntry, ...]

    def document(self) -> dict[str, Canonicalisable]:
        """Return each entry's ``measured``, ``values``, ``source`` and ``words`` by its name."""
        return {
            entry.name: {
                "measured": entry.measured,
                "values": None if entry.values is None else dict(entry.values),
                "source": entry.source,
                "words": entry.words,
            }
            for entry in self.entries
        }


def trust_of(
    quantities: Mapping[str, Canonicalisable],
    groups: Mapping[str, Canonicalisable],
    mesh_errors: Mapping[str, Sequence[Mapping[str, Canonicalisable]]],
) -> TrustSummary:
    """Return the trust summary of what a run's files hold.

    Parameters
    ----------
    quantities
        The run record's quantities.
    groups
        The manifest's groups.
    mesh_errors
        The mesh-error estimates of this run's own solve, by the name of the sweep that holds them.
    """
    return TrustSummary(
        (
            _current_routes(quantities),
            _charge_conservation(groups),
            _azimuthal_variance(groups),
            _deviations(groups),
            _unverified_terms(groups),
            _mesh_error(mesh_errors),
            _missing("run_class", "class", "not classed yet"),
        )
    )


def trust_summary(run: RunData, *, sweeps: str | Path | None = None) -> TrustSummary:
    """Return what a stored run's files say of how far to trust it.

    Nothing is computed or judged: what the files do not hold reads as not measured. A mesh error
    is given where the first point of its ladder is this run's own solve.

    Parameters
    ----------
    sweeps
        The folder whose sweeps are searched for a mesh error; the ``sweeps`` folder of the
        project that the run lies in where None. A sweep without a dataset that reads is passed
        over.

    Raises
    ------
    MissingFileError
        The run's folder lacks its record, its manifest or its case.
    RunRecordError
        The record is not one this version reads.
    ManifestHashError
        The run's files do not belong together, or one was edited after the run.
    """
    check_run(run.directory)
    if sweeps is None:
        project = project_of(run.directory)
        sweeps = None if project is None else project / SWEEPS_FOLDER
    solve = run.record.artefacts.get("solve")
    found = {} if sweeps is None or solve is None else _estimates(Path(sweeps), solve.hash)
    return trust_of(run.record.quantities, _manifest_groups(run), found)


def _estimates(sweeps: Path, solve: str) -> dict[str, tuple[Mapping[str, Canonicalisable], ...]]:
    found: dict[str, tuple[Mapping[str, Canonicalisable], ...]] = {}
    if not sweeps.is_dir():
        return found
    for folder in sorted(sweeps.iterdir(), key=lambda each: each.name):
        if folder.name.startswith("."):
            # A sweep on its way out, half deleted.
            continue
        try:
            summary = read_dataset(folder).summary
            solutions = {row["index"]: row.get("solution") for row in summary.get("rows", ())}
            matching = tuple(
                entry
                for entry in summary.get("mesh_error", ())
                if solutions.get(entry["line"][0]) == solve
            )
        except (NanopnpError, OSError, ValueError, LookupError, TypeError, AttributeError):
            # Planned, still running, damaged or of another version: it says nothing of this run.
            continue
        if matching:
            found[folder.name] = matching
    return found


def _within(value: object, *path: str) -> object:
    for key in path:
        if not isinstance(value, Mapping):
            return None
        value = value.get(key)
    return value


def _missing(name: str, title: str, reason: str) -> TrustEntry:
    said = f"{title}: not measured ({reason})"
    return TrustEntry(name=name, measured=False, values=None, source=None, words=said)


def _not_held(name: str, title: str, reason: str, group: object, path: str) -> TrustEntry:
    # A manifest gives a stage that did not run its own reason, which can take several lines: the
    # words then keep to the short one, and `values` holds the record's.
    entry = _missing(name, title, reason)
    if isinstance(group, Mapping) and group.get("status") == "not run":
        return replace(entry, values=group, source=f"{MANIFEST_FILENAME}:{path}")
    return entry


def _held(
    name: str, title: str, values: Mapping[str, Canonicalisable], source: str, said: str
) -> TrustEntry:
    return TrustEntry(
        name=name, measured=True, values=values, source=source, words=f"{title}: {said}"
    )


def _figure(value: object, spec: str = ".3g") -> str:
    return f"{value:{spec}}" if _is_number(value) else "not recorded"


def _named(names: Sequence[str]) -> str:
    shown = 1
    while shown < len(names) and len(", ".join(names[: shown + 1])) <= NAMES_WIDTH:
        shown += 1
    more = len(names) - shown
    return ", ".join(names[:shown]) + (f" and {more} more" if more else "")


def _current_routes(quantities: Mapping[str, Canonicalisable]) -> TrustEntry:
    name, title = "current_routes", "current routes"
    held = quantities.get("route_agreement")
    if not isinstance(held, Mapping):
        off = quantities.get("routes_checked") is False
        return _missing(
            name, title, "the run did not compare them" if off else "no comparison is recorded"
        )
    values = {
        key: quantities[key] for key in ("route_agreement", "routes_checked") if key in quantities
    }
    said = f"differ by {_figure(held.get('relative_difference'), '.2g')}"
    scale = held.get("scale_A")
    if scale is not None:
        # Relative to another current than the reader would take it to be.
        said += f" of {_figure(scale)} A"
    return _held(name, title, values, f"{RUN_RECORD_FILENAME}:quantities.route_agreement", said)


def _charge_conservation(groups: Mapping[str, Canonicalisable]) -> TrustEntry:
    name, title = "charge_conservation", "charge"
    group = groups.get("charge")
    held = _within(group, "charge", "conservation")
    if not isinstance(held, Mapping):
        ran = _within(group, "status") != "not run"
        reason = "no check of it is recorded" if ran else "the run read no fixed charge"
        return _not_held(name, title, reason, group, "charge")
    net = held.get("q_net_e")
    # `z` prints a charge that rounds to zero without a sign.
    said = (
        f"grid {_figure(held.get('q_grid_e'), 'z.3f')} e, "
        f"mesh {_figure(held.get('q_mesh_e'), 'z.3f')} e, "
        f"{'no net declared' if net is None else f'net {_figure(net, ".6g")} e'}"
    )
    return _held(name, title, held, f"{MANIFEST_FILENAME}:charge.charge.conservation", said)


def _azimuthal_variance(groups: Mapping[str, Canonicalisable]) -> TrustEntry:
    name, title = "azimuthal_variance", "azimuthal variance"
    group = groups.get("geometry_and_mesh")
    held = _within(group, "reduction", "maximum")
    if not isinstance(held, Mapping):
        return _not_held(name, title, "no density map was reduced", group, "geometry_and_mesh")
    said = (
        f"at most {_figure(_within(held, 'raw_variance', 'value'))}, at "
        f"r = {_figure(_within(held, 'raw_variance', 'r_nm'))} nm, "
        f"z = {_figure(_within(held, 'raw_variance', 'z_nm'))} nm"
    )
    return _held(
        name, title, held, f"{MANIFEST_FILENAME}:geometry_and_mesh.reduction.maximum", said
    )


def _deviations(groups: Mapping[str, Canonicalisable]) -> TrustEntry:
    name, title = "deviations", "deviations"
    held = groups.get("deviations")
    if not isinstance(held, Mapping) or "count" not in held:
        return _missing(name, title, "the manifest holds no list of them")
    switches = [str(entry["path"]) for entry in held.get("switches", ())]
    contributed = [str(entry["source"]) for entry in held.get("contributed", ())]
    said = []
    if switches:
        noun = "switch" if len(switches) == 1 else "switches"
        said.append(f"{len(switches)} {noun} away from the validated default ({_named(switches)})")
    if contributed:
        said.append(f"{len(contributed)} from a package ({_named(contributed)})")
    return _held(name, title, held, f"{MANIFEST_FILENAME}:deviations", ", ".join(said) or "none")


def _unverified_terms(groups: Mapping[str, Canonicalisable]) -> TrustEntry:
    name, title = "unverified_terms", "unverified terms"
    terms = _within(groups.get("solver"), "terms")
    if not isinstance(terms, Sequence) or isinstance(terms, str):
        return _not_held(name, title, "the record lists no term", terms, "solver.terms")
    found = [str(term["name"]) for term in terms if term["verified_by"] == UNVERIFIED]
    values: dict[str, Canonicalisable] = {"unverified": [*found], "terms": len(terms)}
    said = f"{len(found) or 'none'} of {len(terms)}"
    if found:
        said += f" ({_named(found)})"
    return _held(name, title, values, f"{MANIFEST_FILENAME}:solver.terms", said)


def _mesh_error(mesh_errors: Mapping[str, Sequence[Mapping[str, Canonicalisable]]]) -> TrustEntry:
    name, title = "mesh_error", "mesh error"
    if not mesh_errors:
        return _missing(name, title, "no mesh check of this solve was found")
    first, *others = mesh_errors
    bars = [
        f"{entry['quantity']} ± {_figure(entry['bar'])} ({entry['verdict']})"
        for entry in mesh_errors[first]
    ]
    said = f"{_named(bars)}, from the sweep {first}"
    if others:
        said += f"; also in {', '.join(others)}"
    values: dict[str, Canonicalisable] = {
        "sweeps": [
            {"sweep": sweep, "entries": list(entries)} for sweep, entries in mesh_errors.items()
        ]
    }
    return _held(
        name, title, values, f"{SWEEPS_FOLDER}/{first}/{DATASET_FILENAME}:mesh_error", said
    )
