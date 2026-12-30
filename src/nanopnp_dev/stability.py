"""The number-stability golden: one walk's numbers against the meshes they were recorded on."""

from __future__ import annotations

import importlib
import json
import math
import platform
import sys
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from nanopnp.core.errors import EXIT_UNEXPECTED, NanopnpError, listed

SCHEMA = "nanopnp/golden/stability/v0.5"

SAME_MESH_TOLERANCE = 1e-8

SAFETY_FACTOR = 10.0

CEILING = 1e-3

REFERENCE_ENVIRONMENT = "linux-x86_64/X86_V3"


class MeshEntry(BaseModel):
    """One deployed mesh of a walk, and the walk's values on it."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    values: dict[str, str]
    seen_on: list[str] = Field(default_factory=list)

    def floats(self) -> dict[str, float]:
        """Return the values as floats."""
        return {name: float.fromhex(value) for name, value in self.values.items()}


class WalkGolden(BaseModel):
    """Every mesh recorded for one walk, and the tolerance their spread argues."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    reference_mesh: str
    moved_tolerance: float | None
    meshes: dict[str, MeshEntry]


class StabilityGolden(BaseModel):
    """The whole golden file."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_: Literal["nanopnp/golden/stability/v0.5"] = Field(alias="schema")
    same_mesh_tolerance: float
    safety_factor: float
    ceiling: float
    reference_environment: str
    walks: dict[str, WalkGolden]

    @classmethod
    def read(cls, path: Path) -> StabilityGolden:
        """Read and validate a golden file."""
        return cls.model_validate(json.loads(path.read_text(encoding="utf-8")))

    @classmethod
    def empty(cls) -> StabilityGolden:
        """Return a golden with no walk, at this module's constants."""
        return cls.model_validate(
            {
                "schema": SCHEMA,
                "same_mesh_tolerance": SAME_MESH_TOLERANCE,
                "safety_factor": SAFETY_FACTOR,
                "ceiling": CEILING,
                "reference_environment": REFERENCE_ENVIRONMENT,
                "walks": {},
            }
        )

    def write(self, path: Path) -> None:
        """Write the golden with walks and meshes sorted, so a diff shows only what moved."""
        document = self.model_dump(by_alias=True)
        document["walks"] = {
            walk: {**entry, "meshes": dict(sorted(entry["meshes"].items()))}
            for walk, entry in sorted(document["walks"].items())
        }
        path.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")


def environment() -> str:
    """Return ``<sys.platform>-<machine>/<highest NumPy SIMD target enabled>``."""
    # NumPy publishes these only on its private extension module; numpy.show_runtime
    # reads them from there too. Imported here, not at module scope (CLAUDE.md).
    umath = importlib.import_module("numpy._core._multiarray_umath")
    features: dict[str, bool] = umath.__cpu_features__
    enabled = [target for target in umath.__cpu_dispatch__ if features.get(target)]
    level = (enabled or list(umath.__cpu_baseline__) or ["none"])[-1]
    return f"{sys.platform}-{platform.machine()}/{level}"


def relative_drift(value: float, reference: float) -> float:
    """Return ``|value - reference| / |reference|``; a golden never holds zero."""
    return abs(value - reference) / abs(reference)


def spread(walk: WalkGolden) -> float:
    """Return the largest relative drift of any recorded mesh from the reference mesh."""
    reference = walk.meshes[walk.reference_mesh].floats()
    return max(
        (
            relative_drift(value, reference[name])
            for entry in walk.meshes.values()
            for name, value in entry.floats().items()
        ),
        default=0.0,
    )


def moved_tolerance(walk: WalkGolden, golden: StabilityGolden) -> float | None:
    """Return the mesh-moved tolerance a walk's recorded meshes argue, or ``None`` with one mesh."""
    if len(walk.meshes) < 2:
        return None
    return max(golden.safety_factor * spread(walk), golden.same_mesh_tolerance)


@dataclass(frozen=True)
class Verdict:
    """One walk's comparison with the golden: which question was asked, and its answer."""

    walk: str
    mode: Literal["same-mesh", "mesh-moved", "missing"]
    tolerance: float | None
    drifts: dict[str, float]
    failure: str | None


def entry_for(walk: str, mesh_hash: str, values: Mapping[str, float], where: str) -> str:
    """Return the record :func:`fold` reads, as JSON, for a failing walk to print."""
    record = {
        "schema": SCHEMA,
        "walk": walk,
        "mesh_hash": mesh_hash,
        "environment": where,
        "values": {name: float(value).hex() for name, value in sorted(values.items())},
    }
    return json.dumps(record, indent=2, sort_keys=True)


def compare(
    golden: StabilityGolden,
    walk: str,
    mesh_hash: str,
    values: Mapping[str, float],
    where: str,
) -> Verdict:
    """Compare one walk's ``values`` on ``mesh_hash`` with the golden, within its tolerance."""
    printed = entry_for(walk, mesh_hash, values, where)
    record = golden.walks.get(walk)
    if record is None:
        return Verdict(
            walk,
            "missing",
            None,
            {},
            f"no number-stability golden for walk {walk!r}; after checking these values, "
            f"fold this record in with merge_number_stability.py:\n{printed}",
        )
    known = record.meshes.get(mesh_hash)
    if known is not None:
        mode: Literal["same-mesh", "mesh-moved"] = "same-mesh"
        tolerance = golden.same_mesh_tolerance
        reference = known.floats()
    elif where == golden.reference_environment:
        return Verdict(
            walk,
            "missing",
            None,
            {},
            f"{walk} on the reference environment {where}: the deployed mesh moved "
            f"({mesh_hash}, not one of the golden's {len(record.meshes)}), and here a "
            "change of mesh is a change of the code, not of the platform; investigate the "
            "mesh, then revert, or rule it and re-pin (section 8.2.7 G10)\n" + printed,
        )
    elif record.moved_tolerance is None:
        return Verdict(
            walk,
            "missing",
            None,
            {},
            f"{walk} on {where}: mesh {mesh_hash} is not in the golden, and the walk has one "
            "recorded mesh, so no measured spread to hold an unseen mesh to. After checking "
            "these values, fold this record in with merge_number_stability.py:\n" + printed,
        )
    else:
        mode = "mesh-moved"
        tolerance = record.moved_tolerance
        reference = record.meshes[record.reference_mesh].floats()
    if set(values) != set(reference):
        return Verdict(
            walk,
            mode,
            tolerance,
            {},
            f"{walk}: the walk computes {listed(sorted(values))}, the golden holds "
            f"{listed(sorted(reference))}",
        )
    drifts = {name: relative_drift(values[name], reference[name]) for name in sorted(values)}
    misses = [
        f"{name}: {values[name]!r} against {reference[name]!r}, drift {drift:.3e}"
        for name, drift in drifts.items()
        if not abs(values[name] - reference[name]) <= tolerance * abs(reference[name])
    ]
    failure = None
    if misses:
        question = (
            "on a recorded mesh, so a change moved a number"
            if mode == "same-mesh"
            else f"on an unseen mesh {mesh_hash}, beyond the spread measured between meshes"
        )
        failure = (
            f"{walk} on {where} moved beyond {tolerance:.3g} relative {question} (section "
            "8.2.7 G10): investigate, then revert, or rule it a deliberate fix that amends "
            "its clause and re-pins the golden in the same commit\n"
            + "\n".join(misses)
            + "\n"
            + printed
        )
    return Verdict(walk, mode, tolerance, drifts, failure)


class FoldError(NanopnpError):
    """A record or a bound that :func:`fold` or :func:`pin_drift` refuses, as each lists.

    Exit 1: raised only when the VER-62 golden's merge script folds a recorded walk in; no
    command of the CLI reads or writes the number-stability golden.
    """

    exit_code = EXIT_UNEXPECTED


def _record_floats(record: Mapping[str, object]) -> dict[str, float]:
    values: Mapping[str, str] = record["values"]  # type: ignore[assignment]
    floats = {name: float.fromhex(value) for name, value in values.items()}
    zero = sorted(
        name for name, value in floats.items() if value == 0.0 or not math.isfinite(value)
    )
    if zero:
        raise FoldError(
            f"{record['walk']}: {zero} are zero or not finite. A golden cannot hold them."
        )
    return floats


def _largest_drift(values: Mapping[str, float], reference: Mapping[str, float]) -> float:
    return max((relative_drift(values[name], reference[name]) for name in values), default=0.0)


def pin_drift(golden: StabilityGolden, record: Mapping[str, object]) -> tuple[float, str]:
    """Return the largest relative drift of a record from its walk's pin, and its quantity.

    Raises
    ------
    FoldError
        If the golden holds no such walk, the record holds a zero or a value that is not finite,
        or its quantities are not the reference mesh's.
    """
    walk = str(record["walk"])
    existing = golden.walks.get(walk)
    if existing is None:
        raise FoldError(f"{walk}: the golden holds no such walk, so an update has no pin to move.")
    reference = existing.meshes[existing.reference_mesh].floats()
    values = _record_floats(record)
    if set(values) != set(reference):
        raise FoldError(
            f"{walk}: the record holds {listed(sorted(values))}, the reference mesh "
            f"{listed(sorted(reference))}."
        )
    return max(
        ((relative_drift(values[name], reference[name]), name) for name in sorted(values)),
        default=(0.0, ""),
    )


def _check_reference(golden: StabilityGolden, record: Mapping[str, object], what: str) -> None:
    where = record["environment"]
    if where != golden.reference_environment:
        raise FoldError(
            f"{record['walk']}: {what} is recorded on the reference environment "
            f"{golden.reference_environment}, not on {where}."
        )


def _alone(
    golden: StabilityGolden, record: Mapping[str, object], ruled: str, *, otherwise: bool
) -> StabilityGolden:
    # The record as its walk's one mesh. A walk with no pin, and quantities that are not the
    # pin's, are refused; no drift is.
    if otherwise:
        raise FoldError(
            f"{record['walk']}: the ruled re-pin of {ruled} is neither an update nor a replacement."
        )
    _check_reference(golden, record, "a ruled re-pin")
    pin_drift(golden, record)
    mesh = str(record["mesh_hash"])
    values = dict(record["values"])  # type: ignore[call-overload]
    entry = MeshEntry(values=values, seen_on=[str(record["environment"])])
    walk = WalkGolden(reference_mesh=mesh, moved_tolerance=None, meshes={mesh: entry})
    return golden.model_copy(update={"walks": {**golden.walks, str(record["walk"]): walk}})


def fold(
    golden: StabilityGolden,
    record: Mapping[str, object],
    *,
    replace: bool = False,
    update: bool = False,
    bound: float | None = None,
    ruled: str | None = None,
) -> StabilityGolden:
    """Return ``golden`` with one recorded walk folded in, its tolerance re-derived.

    Parameters
    ----------
    replace
        Store the record's values on a known mesh whose values differ.
    update
        Re-pin the walk on a dependency update: the record, from the reference environment and
        within the ceiling of the pin, becomes the reference mesh, and each other mesh that would
        argue a tolerance above the ceiling leaves.
    bound
        With ``update``, the largest relative drift from the pin the update may carry; the walk
        then keeps the record's mesh alone, a re-pin of a changed algorithm on its one mesh.
    ruled
        The author's ruling on this move. The walk keeps the record's mesh alone, at any drift from
        the pin.

    Raises
    ------
    FoldError
        If a known mesh's values differ without ``replace``, ``update`` or ``ruled``, the record of
        an update or a ruled re-pin is not the reference environment's, an update drifts beyond the
        ceiling or the bound, a bound is given without ``update`` or above the ceiling, a ruled
        re-pin is also another kind of re-pin, or the tolerance exceeds the ceiling.
    """
    if record.get("schema") != SCHEMA:
        raise FoldError(f"The record's schema is {record.get('schema')!r}. It must be {SCHEMA!r}.")
    walk = str(record["walk"])
    mesh_hash = str(record["mesh_hash"])
    where = str(record["environment"])
    values = dict(record["values"])  # type: ignore[call-overload]
    _record_floats(record)
    if bound is not None and not update:
        raise FoldError(f"{walk}: a bound of {bound:g} is taken by an update alone.")
    if bound is not None and not 0.0 < bound <= golden.ceiling:
        raise FoldError(
            f"{walk}: a bound of {bound:g} is refused. A bound lies above zero and within the "
            f"ceiling {golden.ceiling:g}."
        )
    if ruled is not None:
        return _alone(golden, record, ruled, otherwise=update or replace)
    if update:
        _check_reference(golden, record, "an update")
        drift, quantity = pin_drift(golden, record)
        if drift > golden.ceiling:
            raise FoldError(
                f"{walk}: {quantity} drifts {drift:.3e} from its pin, above the ceiling "
                f"{golden.ceiling:g}. The update is held."
            )
        if bound is not None and drift > bound:
            raise FoldError(
                f"{walk}: {quantity} drifts {drift:.3e} from its pin, above the bound {bound:g}."
            )
    existing = golden.walks.get(walk)
    meshes = dict(existing.meshes) if existing else {}
    known = meshes.get(mesh_hash)
    seen = sorted({*(known.seen_on if known else []), where})
    if known is not None and not replace:
        # Another environment on a recorded mesh: it must hold that mesh's values at
        # round-off, and the values first recorded stay the ones asserted.
        recorded = known.floats()
        moved = sorted(
            name
            for name, value in values.items()
            if name not in recorded
            or not abs(float.fromhex(value) - recorded[name])
            <= golden.same_mesh_tolerance * abs(recorded[name])
        )
        if not moved and set(recorded) == set(values):
            values = dict(known.values)
        elif update:
            # The update's values were computed here alone, not where the old ones were.
            seen = [where]
        else:
            raise FoldError(
                f"{walk} mesh {mesh_hash}: {moved or 'the quantities'} differ beyond "
                f"{golden.same_mesh_tolerance:g}. Pass --replace to re-pin."
            )
    meshes[mesh_hash] = MeshEntry(values=values, seen_on=seen)
    if existing is None or where == golden.reference_environment:
        reference = mesh_hash
    else:
        reference = existing.reference_mesh
    if any(set(entry.values) != set(values) for entry in meshes.values()):
        raise FoldError(f"{walk}: its meshes hold different quantities.")
    if update:
        # An older mesh the new pin has drifted from would argue a tolerance above the
        # ceiling; it leaves, and a platform that deploys it prints its record again.
        pinned = meshes[reference].floats()
        meshes = {
            mesh: entry
            for mesh, entry in meshes.items()
            if golden.safety_factor * _largest_drift(entry.floats(), pinned) <= golden.ceiling
            and (bound is None or mesh == reference)
        }
    draft = WalkGolden(reference_mesh=reference, moved_tolerance=None, meshes=meshes)
    tolerance = moved_tolerance(draft, golden)
    if tolerance is not None and tolerance > golden.ceiling:
        raise FoldError(
            f"{walk}: the mesh {mesh_hash} drifts {spread(draft):.3e} from the reference mesh. "
            f"It argues a mesh-moved tolerance of {tolerance:.3e}, above the ceiling "
            f"{golden.ceiling:g}. That is no wobble of the mesh. Investigate it."
        )
    walks = dict(golden.walks)
    walks[walk] = draft.model_copy(update={"moved_tolerance": tolerance})
    return golden.model_copy(update={"walks": walks})
