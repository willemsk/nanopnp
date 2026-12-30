"""What a stored run's record says of how far to trust it, gathered in one summary."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.api.results import RunData, _is_number, _manifest_groups
from nanopnp.core.errors import NanopnpError
from nanopnp.io.manifest import MANIFEST_FILENAME, UNVERIFIED
from nanopnp.io.project import SWEEPS_FOLDER
from nanopnp.io.runs import RUN_RECORD_FILENAME
from nanopnp.pipeline.run import project_of
from nanopnp.sweep.collect import DATASET_FILENAME, read_dataset

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.core.hashing import Canonicalisable

__all__ = ["TrustEntry", "TrustSummary", "trust_of", "trust_summary"]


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
        The record's own mapping, unchanged; None where it is not measured.
    source
        The file and the path in it that the entry was read from, as ``<file>:<path>``; None
        where the record holds nothing there.
    words
        The entry in one line.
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
            _missing("run_class", "Class", "runs are not classed yet"),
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
        The run's folder holds no manifest.
    ManifestHashError
        The manifest does not read.
    """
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
        except (NanopnpError, OSError, ValueError):
            # Planned, still running, or of another version: it says nothing of this run.
            continue
        solutions = {row["index"]: row.get("solution") for row in summary.get("rows", ())}
        matching = tuple(
            entry
            for entry in summary.get("mesh_error", ())
            if solutions.get(entry["line"][0]) == solve
        )
        if matching:
            found[folder.name] = matching
    return found


def _within(value: object, *path: str) -> object:
    for key in path:
        if not isinstance(value, Mapping):
            return None
        value = value.get(key)
    return value


def _why(*groups: object, otherwise: str) -> str:
    # The reason of the first group that the manifest holds as a stage that did not run.
    for group in groups:
        if isinstance(group, Mapping) and group.get("status") == "not run":
            return str(group.get("reason") or otherwise)
    return otherwise


def _missing(name: str, title: str, reason: str) -> TrustEntry:
    said = f"{title}: not measured ({reason})"
    return TrustEntry(name=name, measured=False, values=None, source=None, words=said)


def _held(
    name: str, title: str, values: Mapping[str, Canonicalisable], source: str, said: str
) -> TrustEntry:
    return TrustEntry(
        name=name, measured=True, values=values, source=source, words=f"{title}: {said}"
    )


def _figure(value: object) -> str:
    return f"{value:.6g}" if _is_number(value) else "not recorded"


def _current_routes(quantities: Mapping[str, Canonicalisable]) -> TrustEntry:
    name, title = "current_routes", "Two routes to the current"
    held = quantities.get("route_agreement")
    if not isinstance(held, Mapping):
        off = quantities.get("routes_checked") is False
        return _missing(
            name,
            title,
            "the run did not compare them" if off else "the run records no comparison of them",
        )
    values = {
        key: quantities[key] for key in ("route_agreement", "routes_checked") if key in quantities
    }
    scale = held.get("scale_A")
    of = "of the larger" if scale is None else f"of {_figure(scale)} A"
    said = (
        f"{_figure(held.get('indicator_A'))} A and {_figure(held.get('reaction_A'))} A, "
        f"{_figure(held.get('relative_difference'))} {of} apart"
    )
    return _held(name, title, values, f"{RUN_RECORD_FILENAME}:quantities.route_agreement", said)


def _charge_conservation(groups: Mapping[str, Canonicalisable]) -> TrustEntry:
    name, title = "charge_conservation", "Charge conservation"
    group = groups.get("charge")
    held = _within(group, "charge", "conservation")
    if not isinstance(held, Mapping):
        return _missing(
            name, title, _why(group, otherwise="the run records no check of a fixed charge")
        )
    net = held.get("q_net_e")
    said = (
        f"{_figure(held.get('q_mesh_e'))} e on the mesh and {_figure(held.get('q_grid_e'))} e on "
        f"the grid, {_figure(_within(held, 'consumer', 'relative_error'))} of the grid's apart; "
        f"{'no total declared' if net is None else f'{_figure(net)} e declared'}"
    )
    return _held(name, title, held, f"{MANIFEST_FILENAME}:charge.charge.conservation", said)


def _azimuthal_variance(groups: Mapping[str, Canonicalisable]) -> TrustEntry:
    name, title = "azimuthal_variance", "Azimuthal variance"
    reduction = _within(groups.get("geometry_and_mesh"), "reduction")
    held = _within(reduction, "maximum")
    if not isinstance(held, Mapping):
        return _missing(name, title, _why(reduction, otherwise="the run reduced no density map"))
    said = (
        f"at most {_figure(_within(held, 'raw_variance', 'value'))}, at "
        f"r = {_figure(_within(held, 'raw_variance', 'r_nm'))} nm and "
        f"z = {_figure(_within(held, 'raw_variance', 'z_nm'))} nm; the part with the pore's "
        f"symmetry at most {_figure(_within(held, 'cn_variance', 'value'))}, the rest at most "
        f"{_figure(_within(held, 'non_cn_variance', 'value'))}"
    )
    return _held(
        name, title, held, f"{MANIFEST_FILENAME}:geometry_and_mesh.reduction.maximum", said
    )


def _deviations(groups: Mapping[str, Canonicalisable]) -> TrustEntry:
    name, title = "deviations", "Deviations from the validated defaults"
    held = groups.get("deviations")
    if not isinstance(held, Mapping) or "count" not in held:
        return _missing(name, title, "the manifest holds no list of them")
    named = [str(entry["path"]) for entry in held.get("switches", ())]
    named += [str(entry["source"]) for entry in held.get("contributed", ())]
    said = f"{held['count']} ({', '.join(named)})" if named else "none"
    return _held(name, title, held, f"{MANIFEST_FILENAME}:deviations", said)


def _unverified_terms(groups: Mapping[str, Canonicalisable]) -> TrustEntry:
    name, title = "unverified_terms", "Terms with no analytic case"
    terms = _within(groups.get("solver"), "terms")
    if not isinstance(terms, Sequence) or isinstance(terms, str):
        return _missing(
            name,
            title,
            _why(terms, groups.get("solver"), otherwise="the manifest lists no term of the model"),
        )
    found: list[Canonicalisable] = [
        str(term["name"]) for term in terms if term["verified_by"] == UNVERIFIED
    ]
    values: dict[str, Canonicalisable] = {"unverified": found, "terms": len(terms)}
    said = f"{len(found)} of {len(terms)}" if found else f"none of {len(terms)}"
    if found:
        said += f" ({', '.join(str(each) for each in found)})"
    return _held(name, title, values, f"{MANIFEST_FILENAME}:solver.terms", said)


def _mesh_error(mesh_errors: Mapping[str, Sequence[Mapping[str, Canonicalisable]]]) -> TrustEntry:
    name, title = "mesh_error", "Mesh error"
    if not mesh_errors:
        return _missing(name, title, "no mesh check of this solve was found")
    first, *others = mesh_errors
    said = "; ".join(
        f"{entry['quantity']} {_figure(entry['value'])} ± {_figure(entry['bar'])} "
        f"({entry['verdict']})"
        for entry in mesh_errors[first]
    )
    said += f", from the sweep {first}"
    if others:
        said += f"; also estimated by {', '.join(others)}"
    values: dict[str, Canonicalisable] = {
        "sweeps": [
            {"sweep": sweep, "entries": list(entries)} for sweep, entries in mesh_errors.items()
        ]
    }
    return _held(
        name, title, values, f"{SWEEPS_FOLDER}/{first}/{DATASET_FILENAME}:mesh_error", said
    )
