"""Collection of the members' records into one dataset, the rectification and the crossing."""

from __future__ import annotations

import csv
import itertools
import json
import logging
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any, cast

from nanopnp.core.errors import EXIT_GATE, InvalidValueError, MissingFileError, NanopnpError, listed
from nanopnp.core.hashing import Canonicalisable, canonical, decode_floats
from nanopnp.io.artefact import SWEEP_SCHEMA, SweepArtefact
from nanopnp.io.stamps import KEPT_RUNS, Stamped
from nanopnp.io.store import atomic_write_bytes
from nanopnp.post.mesh_error import FLOOR_TIMES_RTOL, MIN_GROWTH, estimate
from nanopnp.post.outputs import ALWAYS_KEYS
from nanopnp.sweep.plan import PLAN_FILENAME, SweepPlan, read_plan
from nanopnp.sweep.run import MEMBERS_DIRNAME, MemberResult, member_from_row

logger = logging.getLogger(__name__)

__all__ = [
    "DATASET_CSV",
    "DATASET_FILENAME",
    "SweepCollectionError",
    "collect",
    "read_dataset",
    "read_member",
    "read_members",
    "write_csv",
]

DATASET_FILENAME = "dataset.json"

DATASET_CSV = "dataset.csv"

CSV_NOTE = (
    "# derived export of dataset.json; the dataset is the artefact (SPECIFICATION.md 5.3.4). "
    "An empty quantity cell is a member that produced no number -- read the status column."
)


class SweepCollectionError(NanopnpError):
    """A dataset cannot be built from the members that ran."""

    exit_code = EXIT_GATE


def read_member(path: Path) -> MemberResult:
    """Read one member's record.

    Raises
    ------
    SweepCollectionError
        The file is not a member record this version reads.
    """
    try:
        raw = decode_floats(json.loads(path.read_text(encoding="utf-8")))
        if not isinstance(raw, dict):
            raise InvalidValueError(f"The file holds a {type(raw).__name__}, not a member record.")
        return member_from_row(raw)
    except (InvalidValueError, OSError, ValueError, KeyError, TypeError) as error:
        raise SweepCollectionError(
            f"{path} is not a readable member record: {str(error).rstrip('.')}. A member "
            "whose result cannot be read has not failed. Run it again rather than collecting "
            "around it."
        ) from None


_MEMBERS: Stamped[MemberResult] = Stamped(most=KEPT_RUNS)


def read_members(directory: Path) -> tuple[MemberResult, ...]:
    """Return every member record under a sweep directory, in index order.

    A member's file is read once while it stands, since a sweep of many points is asked for by
    each list of its runs.
    """
    listed = sorted((directory / MEMBERS_DIRNAME).glob("*.json"))
    found = [_MEMBERS(path, read_member) for path in listed]
    return tuple(sorted(found, key=lambda member: member.index))


def _rectification(
    plan: SweepPlan, rows: Mapping[int, MemberResult]
) -> tuple[list[dict[str, Canonicalisable]], list[str]]:
    from nanopnp.post.qoi import rectification_ratio, unresolved

    produced: list[dict[str, Canonicalisable]] = []
    notes: list[str] = []
    for pair in plan.pairs:
        forward_index, reverse_index = pair
        forward, reverse = rows.get(forward_index), rows.get(reverse_index)
        plus, minus = _current(forward), _current(reverse)
        if forward is None or reverse is None or plus is None or minus is None:
            notes.append(
                f"no rectification for points {forward_index} and {reverse_index}: "
                + ", ".join(
                    f"point {index} {_why(rows.get(index))}"
                    for index in (forward_index, reverse_index)
                )
            )
            continue
        plus_V, minus_V = _bias(forward), _bias(reverse)
        if plus_V is not None and minus_V is not None and plus_V < 0.0:
            # Under ground: trans the recorded bias is the cis-referenced one, the
            # negative of the assigned bias (post.qoi.cis_referenced_bias), so the
            # pair planned as (+V, -V) solved (-V, +V) in the current's convention.
            forward_index, reverse_index = reverse_index, forward_index
            forward, reverse = reverse, forward
            plus, minus = minus, plus
            plus_V, minus_V = minus_V, plus_V
        if plus_V is None or minus_V is None or plus_V <= 0.0 or plus_V + minus_V != 0.0:
            raise SweepCollectionError(
                f"The points {forward_index} and {reverse_index} were paired as opposite "
                f"biases, but the members recorded {plus_V} V and {minus_V} V. Their ratio "
                "compares two unrelated operating points."
            )
        between = f"no rectification for points {forward_index} and {reverse_index}: "
        records = [member.quantities or {} for member in (forward, reverse)]
        if any(record.get("routes_checked") is False for record in records):
            notes.append(f"{between}nothing drives an ion there, so its currents are round-off")
            continue
        if minus == 0.0:
            notes.append(
                f"no rectification for points {forward_index} and {reverse_index}: the reverse "
                "current is exactly zero, where the ratio is undefined"
            )
            continue
        carried = [record.get("currents_A") for record in records]
        if any(
            isinstance(each, Mapping)
            and unresolved({str(name): float(value) for name, value in each.items()})
            for each in carried
        ):
            # NUM-27
            notes.append(f"{between}the ions' currents cancel in a total too small to resolve")
            continue
        produced.append(
            {
                "forward": forward_index,
                "reverse": reverse_index,
                "forward_id": forward.point_id,
                "reverse_id": reverse.point_id,
                "bias_V": plus_V,
                "rectification": rectification_ratio(plus, minus),
            }
        )
    return produced, notes


def _crossings(
    plan: SweepPlan, rows: Mapping[int, MemberResult]
) -> tuple[list[dict[str, Canonicalisable]], list[str]]:
    produced: list[dict[str, Canonicalisable]] = []
    notes: list[str] = []
    for line in plan.lines:
        read: list[tuple[int, float, float]] = []
        missing: list[str] = []
        for index in line:
            member = rows.get(index)
            current = _current(member)
            bias = None if member is None else _bias(member)
            if member is None or member.status != "ok" or current is None or bias is None:
                missing.append(f"point {index} {_why(member)}")
            else:
                read.append((index, bias, current))
        if missing:
            notes.append(f"no crossing on the line of points {listed(line)}: " + listed(missing))
            continue
        found = False
        for position, ((a, bias_a, current_a), (b, bias_b, current_b)) in enumerate(
            itertools.pairwise(read)
        ):
            if not current_a * current_b <= 0.0:
                continue
            if current_a == current_b:
                # Both zero: the line is flat there, and no one bias is its crossing.
                notes.append(
                    f"no crossing between points {a} and {b} on the line of points "
                    f"{listed(line)}: both "
                    "currents are exactly zero"
                )
                continue
            if current_a == 0.0 and position > 0:
                # The pair before ended on this zero and already gave its bias.
                continue
            found = True
            bias = (
                bias_a
                if current_a == 0.0
                else bias_a - current_a * (bias_b - bias_a) / (current_b - current_a)
            )
            produced.append({"line": list(line), "between": [a, b], "bias_V": bias})
        if not found:
            notes.append(
                f"no crossing on the line of points {listed(line)}: the current keeps its sign "
                "over its biases"
            )
    return produced, notes


def _mesh_errors(
    plan: SweepPlan, rows: Mapping[int, MemberResult]
) -> tuple[list[dict[str, Canonicalisable]], list[str]]:
    produced: list[dict[str, Canonicalisable]] = []
    notes: list[str] = []
    for ladder, rtol, order in zip(
        plan.ladders, plan.ladder_rtols, plan.ladder_element_orders, strict=True
    ):
        where = f"no mesh error on the ladder of points {listed(ladder)}"
        members = [rows.get(index) for index in ladder]
        missing = [
            f"point {index} {_why_uncounted(member)}"
            for index, member in zip(ladder, members, strict=True)
            if member is None
            or member.status != "ok"
            or member.elements is None
            or member.quantities is None
        ]
        if missing:
            notes.append(f"{where}: " + ", ".join(missing))
            continue
        counted = [member for member in members if member is not None]
        elements = [int(member.elements or 0) for member in counted]
        short = [
            (coarse, fine)
            for coarse, fine in itertools.pairwise(elements)
            if fine < MIN_GROWTH * coarse
        ]
        if short:
            coarse, fine = short[0]
            notes.append(
                f"{where}: its element count grows from {coarse} to {fine}, under {MIN_GROWTH} "
                "times, too little a step to read an order from"
            )
            continue
        floor = FLOOR_TIMES_RTOL * rtol
        quantities = _ladder_quantities(counted)
        if not quantities:
            notes.append(
                f"{where}: its members record no number to estimate; the case's outputs ask "
                "for none"
            )
        for name, values in quantities:
            try:
                found = estimate(values, elements, floor=floor, element_order=order)
            except InvalidValueError as error:
                notes.append(f"{where} for {name}: {error}")
                continue
            produced.append({"line": list(ladder), "quantity": name, **found.record()})
    return produced, notes


_BY_ION = frozenset({"currents_A", "pore_concentrations_M"})
"""The keys whose value is a number for each ion, by the ion's name."""


def _ladder_quantities(members: Sequence[MemberResult]) -> list[tuple[str, list[float]]]:
    # Each number in every member, and each ion's of _BY_ION; never a key every run
    # writes, nor another nested record.
    records = [dict(member.quantities or {}) for member in members]
    found: list[tuple[str, list[float]]] = []
    for name in sorted(records[0]):
        if name in ALWAYS_KEYS:
            continue
        numbers = _numbers([record.get(name) for record in records])
        if numbers is not None:
            found.append((name, numbers))
            continue
        nested = [record.get(name) for record in records]
        mappings = [dict(value) for value in nested if isinstance(value, Mapping)]
        if name not in _BY_ION or len(mappings) != len(nested):
            continue
        for species in sorted(mappings[0]):
            by_ion = _numbers([mapping.get(species) for mapping in mappings])
            if by_ion is not None:
                found.append((f"{name}.{species}", by_ion))
    return found


def _numbers(values: Sequence[Canonicalisable]) -> list[float] | None:
    found = [_number(value) for value in values]
    numbers = [value for value in found if value is not None]
    return numbers if len(numbers) == len(found) else None


def _number(value: Canonicalisable) -> float | None:
    return float(value) if isinstance(value, int | float) and not isinstance(value, bool) else None


def _why_uncounted(member: MemberResult | None) -> str:
    if member is None or member.status != "ok":
        return _why(member)
    if member.quantities is None:
        return "recorded no quantities"
    return "recorded no element count"


def _current(member: MemberResult | None) -> float | None:
    if member is None or member.quantities is None:
        return None
    found = member.quantities.get("current_A")
    return float(found) if isinstance(found, int | float) else None


def _bias(member: MemberResult) -> float | None:
    if member.quantities is None:
        return None
    found = member.quantities.get("bias_V")
    return float(found) if isinstance(found, int | float) else None


def _why(member: MemberResult | None) -> str:
    if member is None:
        return "was never dispatched"
    if member.status != "ok":
        return f"exited {member.exit_class} ({member.status})"
    return "reported no current; its case did not ask for one"


def collect(
    plan: SweepPlan,
    directory: Path,
    *,
    members: Sequence[MemberResult] | None = None,
) -> SweepArtefact:
    """Assemble the dataset over one sweep's members and write it.

    Parameters
    ----------
    plan
        The plan the members were dispatched from; it supplies the point order.
    """
    found = tuple(members) if members is not None else read_members(directory)
    by_index = {member.index: member for member in found}
    unknown = sorted(set(by_index) - {point.index for point in plan.points})
    if unknown:
        raise SweepCollectionError(
            f"{directory} holds records for the points {listed(unknown)}, which this plan of "
            f"{len(plan.points)} points does not enumerate. The directory belongs to another "
            "sweep."
        )

    rows = [
        by_index[point.index].row()
        if point.index in by_index
        else _undispatched(point.index, point.point_id, point.assignments, point.wave)
        for point in plan.points
    ]
    ratios, notes = _rectification(plan, by_index) if plan.rectification else ([], [])
    counts: dict[str, int] = {}
    for row in rows:
        counts[str(row["status"])] = counts.get(str(row["status"]), 0) + 1

    summary: dict[str, Canonicalisable] = {
        "plan": plan.hash,
        "points": len(plan.points),
        "counts": dict(sorted(counts.items())),
        "exit_classes": _exit_classes(rows),
        "seconds": sum(float(row["seconds"]) for row in rows),
        "iterations": sum(int(row["iterations"] or 0) for row in rows),
        "uncached": sum(1 for row in rows if row["status"] == "ok" and not row["cached"]),
        "warnings": list(plan.warnings),
        "rectification": ratios,
        "rectification_notes": notes,
        "rows": rows,
    }
    samples = _samples(plan)
    if samples:
        # Only where the plan holds one, as the crossing's below.
        summary["sample"] = samples
    if plan.crossing:
        # Only where asked, so a dataset of a sweep that asks none keeps its keys.
        summary["reversal"], summary["reversal_notes"] = _crossings(plan, by_index)
    if plan.mesh_error:
        summary["mesh_error"], summary["mesh_error_notes"] = _mesh_errors(plan, by_index)
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / DATASET_FILENAME
    atomic_write_bytes(path, canonical({"schema": SWEEP_SCHEMA, **summary}) + b"\n")
    logger.info(
        "collected %d point(s) into %s: %s",
        len(rows),
        path,
        ", ".join(f"{count} {status}" for status, count in sorted(counts.items())),
    )
    return SweepArtefact(
        plan_hash=plan.hash,
        base_hash=plan.base_hash,
        name=plan.name,
        points=len(plan.points),
        payload={"dataset": path},
        summary=summary,
    )


def read_dataset(directory: Path) -> SweepArtefact:
    """Read a collected dataset back, with the plan beside it.

    Raises
    ------
    MissingFileError
        The directory lacks ``dataset.json`` or ``plan.json``.
    SweepCollectionError
        The dataset is not of this schema, or was collected from another plan.
    """
    source = Path(directory)
    path = source / DATASET_FILENAME
    for needed in (path, source / PLAN_FILENAME):
        if not needed.is_file():
            raise MissingFileError(
                f"{source} is not a sweep directory as nanopnp sweep writes it: it holds no "
                f"{needed.name}."
            )
    plan = read_plan(source / PLAN_FILENAME)
    parsed = decode_floats(json.loads(path.read_text(encoding="utf-8")))
    if not isinstance(parsed, dict) or parsed.get("schema") != SWEEP_SCHEMA:
        found = parsed.get("schema") if isinstance(parsed, dict) else type(parsed).__name__
        raise SweepCollectionError(
            f"{path} declares the schema {found!r}. This build reads {SWEEP_SCHEMA!r}."
        )
    summary = {key: value for key, value in parsed.items() if key != "schema"}
    if summary.get("plan") != plan.hash:
        raise SweepCollectionError(
            f"{path} was collected from the plan {str(summary.get('plan'))[:12]}, but the plan "
            f"beside it is {plan.hash[:12]}. The dataset belongs to another sweep. Collect it "
            "again."
        )
    return SweepArtefact(
        plan_hash=plan.hash,
        base_hash=plan.base_hash,
        name=plan.name,
        points=len(plan.points),
        payload={"dataset": path},
        summary=summary,
    )


def _samples(plan: SweepPlan) -> list[Canonicalisable]:
    # Each sampled axis's recipe, from which its points are drawn again (FR-25).
    axes = cast("Sequence[Mapping[str, Any]]", plan.document.get("axes", ()))
    return [{"axis": axis["name"], **axis["sample"]} for axis in axes if "sample" in axis]


def _undispatched(
    index: int, point_id: str, assignments: Mapping[str, Canonicalisable], wave: int
) -> dict[str, Canonicalisable]:
    row = MemberResult(
        index=index,
        point_id=point_id,
        assignments=assignments,
        wave=wave,
        status="not_dispatched",
    ).row()
    row["exit_class"] = None
    return row


def _exit_classes(rows: Sequence[Mapping[str, Canonicalisable]]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for row in rows:
        if row["status"] == "ok" or row["exit_class"] is None:
            continue
        key = str(row["exit_class"])
        counts[key] = counts.get(key, 0) + 1
    return dict(sorted(counts.items()))


CSV_COLUMNS: tuple[str, ...] = (
    "status",
    "index",
    "id",
    "wave",
    "exit_class",
    "cached",
    "seconds",
    "iterations",
    "route_agreement",
    "warm_start",
    "min_wall_distance_nm",
)


def write_csv(artefact: SweepArtefact, directory: Path) -> Path:
    """Write the flat CSV export beside the dataset and return its path."""
    rows = artefact.summary.get("rows", [])
    assignments = sorted({path for row in rows for path in dict(row["assignments"])})
    # Scalars only. A flat table has one cell per quantity, and a quantity that
    # is a mapping or a list -- the per-species currents, the indicator band --
    # would be rendered as its ``repr`` and read back as a string. Those live in
    # the dataset, which is the artefact; this is the export.
    quantities = sorted(
        {
            name
            for row in rows
            if row["quantities"] is not None
            for name, value in dict(row["quantities"]).items()
            if isinstance(value, bool | int | float | str) or value is None
        }
    )
    path = directory / DATASET_CSV
    with path.open("w", encoding="utf-8", newline="") as handle:
        handle.write(f"{CSV_NOTE}\n")
        writer = csv.writer(handle)
        writer.writerow([*CSV_COLUMNS, *assignments, *quantities])
        for row in rows:
            values = dict(row["quantities"] or {})
            wall = dict(row["wall_distance"] or {})
            warm = dict(row["warm_start"] or {})
            writer.writerow(
                [
                    row["status"],
                    row["index"],
                    row["id"],
                    row["wave"],
                    "" if row["exit_class"] is None else row["exit_class"],
                    row["cached"],
                    f"{float(row['seconds']):.3f}",
                    "" if row["iterations"] is None else row["iterations"],
                    "" if row["route_agreement"] is None else row["route_agreement"],
                    warm.get("status", ""),
                    wall.get("minimum_nm", ""),
                    *[dict(row["assignments"]).get(path, "") for path in assignments],
                    *["" if row["status"] != "ok" else values.get(name, "") for name in quantities],
                ]
            )
    logger.info("wrote %s", path)
    return path
