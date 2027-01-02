"""The comparison's committed files: its record, its figure, its tables and the validated range."""

from __future__ import annotations

import math
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path
from typing import TYPE_CHECKING, Literal, NamedTuple

import yaml
from pydantic import BaseModel, ConfigDict, Field

from nanopnp.core.errors import InvalidValueError, listed
from nanopnp.core.hashing import file_hash
from nanopnp.core.paths import VALIDATION_DIR
from nanopnp.core.stages import MissingExtraError
from nanopnp.io.store import atomic_write_bytes
from nanopnp.validation.validated_range import ValidatedRange
from nanopnp_dev.comparison.accepted import Accepted, read_accepted
from nanopnp_dev.comparison.cases import Pore
from nanopnp_dev.comparison.judge import (
    Comparison,
    Table,
    Verdict,
    Word,
    from_shards,
    judge,
    validated_range,
)
from nanopnp_dev.comparison.marks import Marks
from nanopnp_dev.comparison.quantities import (
    AVERAGES,
    FLOWS,
    MARK_OF,
    POTENTIALS,
    RULES,
    significant,
)
from nanopnp_dev.comparison.sets import ABLATIONS, Key, Model, Settings, millivolts
from nanopnp_dev.comparison.shapes import Point, Shard
from nanopnp_dev.comparison.tables import Tables
from nanopnp_dev.reference_index import INDEX_FILE

if TYPE_CHECKING:
    from matplotlib.axes import Axes

__all__ = [
    "RECORD_SCHEMA",
    "Gap",
    "Record",
    "figure",
    "gaps",
    "make_record",
    "markdown",
    "marks_markdown",
    "moved",
    "read_record",
    "record_file",
    "rejudged",
    "write_files",
]

RECORD_SCHEMA: Literal["nanopnp/comparison-record/v0.11"] = "nanopnp/comparison-record/v0.11"

# The significant digits of a value of the record.
_DIGITS = 8

_FOLDER = Path(__file__).resolve().parents[3] / "docs" / "project"
_COLUMNS: tuple[tuple[str, Model, Settings], ...] = (
    ("full", "full", "default"),
    ("in the reference's settings", "full", "reference"),
    ("classical", "classical", "default"),
    *((name, name, "default") for name in ABLATIONS),
)


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)


class Solve(Point):
    """A solve of the record: our values, and each verdict on them with its difference."""

    verdicts: dict[Table, dict[str, tuple[Word, float | None]]]


class Record(_Strict):
    """The comparison's record, which holds our values and no published one.

    Parameters
    ----------
    inputs
        The digest of the marks' file and of the index of the reference files.
    seconds
        How long each shard took.
    accepted
        Each ruling that accepts misses, with their likely cause and whether a run has tested it.
    """

    schema_id: Literal["nanopnp/comparison-record/v0.11"] = Field(alias="schema")
    pore: str
    commit: str
    machine: dict[str, object]
    inputs: dict[str, str]
    seconds: dict[str, float]
    accepted: dict[str, str] = Field(default_factory=dict)
    solves: tuple[Solve, ...]

    def points(self) -> dict[Key, Point]:
        """Return the record's solves without their verdicts."""
        return {
            solve.key: Point.model_validate(solve.model_dump(exclude={"verdicts"}))
            for solve in self.solves
        }


def _verdicts_of(
    found: Iterable[Verdict],
) -> dict[tuple[str, float, float, bool], dict[Table, dict[str, tuple[Word, float | None]]]]:
    by_solve: dict[
        tuple[str, float, float, bool], dict[Table, dict[str, tuple[Word, float | None]]]
    ] = {}
    for one in found:
        gap = None if one.difference is None else significant(one.difference, 4)
        tables = by_solve.setdefault((one.model, *one.at, one.table == "reversal"), {})
        tables.setdefault(one.table, {})[one.quantity] = (one.verdict, gap)
    return by_solve


def make_record(
    shards: Mapping[str, Shard],
    marks: Marks,
    tables: Tables,
    pore: Pore,
    *,
    marks_path: Path,
    held: Mapping[Key, str] | None = None,
    accepted: Accepted | None = None,
) -> tuple[Record, Comparison, ValidatedRange]:
    """Return the record of the full set, its comparison, and the range that it validates.

    Our values are rounded first and judged then, so that the record judged again gives its own
    verdicts.

    Raises
    ------
    InvalidValueError
        If a file or a solve is missing.
    """
    accepted = read_accepted() if accepted is None else accepted
    whole = from_shards("full", shards, marks, tables, held=held, accepted=accepted)
    if whole.missing:
        raise InvalidValueError(
            f"The record was not written, because these are missing: {listed(whole.missing)}."
        )
    points = {
        point.key: point.model_copy(
            update={
                "values": {
                    name: significant(value, _DIGITS) for name, value in point.values.items()
                }
            }
        )
        for point in whole.points
    }
    found = judge("full", points, marks, tables, held=held, accepted=accepted)
    compared = whole.model_copy(update={"points": tuple(points.values()), "verdicts": tuple(found)})
    by_solve = _verdicts_of(found)
    record = Record(
        schema=RECORD_SCHEMA,
        pore=pore.name,
        commit=whole.commit,
        machine=next(iter(shards.values())).machine,
        inputs={path.name: file_hash(path) for path in (marks_path, pore.folder / INDEX_FILE)},
        seconds={name: round(shard.seconds, 1) for name, shard in shards.items()},
        accepted={
            ruling: cause
            for ruling, cause in accepted.causes().items()
            if any(one.item == ruling for one in found)
        },
        solves=tuple(
            Solve(
                **point.model_dump(),
                verdicts=by_solve[(key.model, *key.at, key.trans_M is not None)],
            )
            for key, point in points.items()
        ),
    )
    return record, compared, validated_range(compared, pore)


def rejudged(
    record: Record,
    marks: Marks,
    tables: Tables,
    *,
    held: Mapping[Key, str] | None = None,
    accepted: Accepted | None = None,
) -> list[str]:
    """Return in words each solve whose verdicts, judged again, are not the record's own."""
    again = _verdicts_of(
        judge("full", record.points(), marks, tables, held=held, accepted=accepted)
    )
    return [
        solve.key.words()
        for solve in record.solves
        if again[(solve.model, *solve.key.at, solve.trans_M is not None)] != solve.verdicts
    ]


def _units_apart(value: float, other: float) -> int:
    # In units of the last digit that a record holds of the larger one.
    largest = max(abs(value), abs(other))
    if largest == 0.0:
        return 0
    return round(abs(value - other) / 10.0 ** (math.floor(math.log10(largest)) + 1 - _DIGITS))


def moved(made: Record, earlier: Record) -> list[str]:
    """Return in words each result of an earlier record that a new one no longer gives.

    A value counts where it moves by more than one unit of its last digit, which two machines may
    round apart. The current at 0 mV between equal reservoirs is rounding alone, and a solve that
    the earlier record holds as refused has no value to move.
    """
    points, found = made.points(), []
    for key, before in earlier.points().items():
        now = points.get(key)
        if before.outcome != "solved":
            continue
        if now is None:
            found.append(f"{key.words()}: no such solve now")
            continue
        if now.outcome != "solved":
            found.append(f"{key.words()}: {now.outcome} now, {now.reason}")
            continue
        for name, value in before.values.items():
            if name == "current_A" and key.bias_V == 0.0 and key.trans_M is None:
                continue
            new = now.values.get(name)
            if new is None:
                found.append(f"{key.words()}: {name} {value:.{_DIGITS}g} before, none now")
            elif _units_apart(new, value) > 1:
                found.append(f"{key.words()}: {name} {value:.{_DIGITS}g} before, {new:.{_DIGITS}g}")
    return found


def record_file(pore: Pore) -> Path:
    """Return the path of a pore's committed record."""
    return _FOLDER / f"{pore.name}-comparison.json"


def read_record(path: Path) -> Record:
    """Read a committed record."""
    return Record.model_validate_json(path.read_bytes())


def write_files(
    record: Record, compared: Comparison, found: ValidatedRange, marks: Marks, pore: Pore
) -> list[Path]:
    """Write the record, the figure and the range where they are committed; return their paths."""
    path, drawn, drawn_range = (
        record_file(pore),
        record_file(pore).with_suffix(".svg"),
        VALIDATION_DIR / f"{pore.name}.yaml",
    )
    # A solve to a line, so that a later record's difference shows which ones moved.
    head = record.model_dump_json(by_alias=True, exclude={"solves"})
    solves = ",\n".join(
        solve.model_dump_json(exclude_defaults=True, exclude_none=True) for solve in record.solves
    )
    atomic_write_bytes(path, f'{head[:-1]},"solves":[\n{solves}\n]}}\n'.encode())
    figure(compared, found, marks, drawn)
    document = found.model_dump(mode="json", by_alias=True)
    text = yaml.safe_dump(document, sort_keys=False, width=100, default_flow_style=None)
    atomic_write_bytes(drawn_range, text.encode("utf-8"))
    return [path, drawn, drawn_range]


# --- what a gap belongs to -------------------------------------------------------------------


class Gap(NamedTuple):
    """One quantity's gap to the published value at one point, of each model to its own table."""

    concentration_M: float
    bias_V: float
    gaps: Mapping[str, float | None]


def gaps(
    name: str, points: Mapping[Key, Point], marks: Marks, tables: Tables, *, bias_V: float = 0.15
) -> list[Gap]:
    """Return a quantity's gaps at both signs of a bias, to say which part of the model they are of.

    A gap that the classical model shows too belongs to no correction. One that the run in the
    reference's settings closes belongs to the discretisation.
    """
    relative = RULES[MARK_OF[name]].kind == "relative"
    every = {**{point.key: point for point in marks.points}, **points}

    def gap(model: Model, settings: Settings, salt: float, bias: float) -> float | None:
        table = tables.flows[model] if name in FLOWS else tables.averages
        if name not in FLOWS and model != "full":
            return None
        paper = table.get((salt, bias), {}).get(name)
        ours = every.get(Key(model, settings, salt, bias))
        if paper is None or ours is None or name not in ours.values:
            return None
        difference = ours.values[name] - paper
        return difference / paper if relative else difference

    salts = sorted({key.concentration_M for key in points if key.model == "classical"})
    salts = salts or sorted({key.concentration_M for key in points})
    return [
        Gap(
            salt,
            bias,
            {words: gap(model, settings, salt, bias) for words, model, settings in _COLUMNS},
        )
        for salt in salts
        for bias in sorted({-bias_V, bias_V})
    ]


# --- the tables ------------------------------------------------------------------------------


def _table(head: Sequence[str], rows: Iterable[Sequence[str]]) -> list[str]:
    return [
        f"| {' | '.join(head)} |",
        "|" + "---|" * len(head),
        *(f"| {' | '.join(row)} |" for row in rows),
        "",
    ]


def _share(quantity: str) -> tuple[float, str]:
    # A relative difference is read in per cent, a potential in mV, and the rest in its unit.
    if quantity.startswith("potential") or quantity.endswith("potential_V"):
        return 1e3, " mV"
    if quantity.endswith("charge_e"):
        return 1.0, " e"
    if quantity in ("transport_number", "permeability_ratio"):
        return 1.0, ""
    return 100.0, " %"


def _amount(quantity: str, value: float | None) -> str:
    factor, unit = _share(quantity)
    return "" if value is None else f"{factor * value:.3g}{unit}"


def marks_markdown(marks: Marks) -> str:
    """Return the marks with their parts as a Markdown table."""

    def part(name: str, value: float) -> str:
        # Every part of a quantity with a floor is relative too, and only its floor has a unit.
        return f"{value:.4f}" if name == "transport_number" else f"{100 * value:.3g} %"

    rows = []
    for name, mark in marks.marks.items():
        times = "" if mark.bar_times == 1 else f"{mark.bar_times} x "
        rows.append(
            (
                name,
                part(name, mark.difference),
                f"{times}{part(name, mark.bar)}",
                part(name, mark.rounding + mark.versions + mark.continuity),
                part(name, mark.sum),
                part(name, mark.ceiling),
                f"**{part(name, mark.mark)}**",
                "" if mark.floor is None else _amount(name, mark.floor.floor),
            )
        )
    head = ("quantity", "settings", "mesh", "known", "sum", "fixed", "mark", "floor")
    held = f"{marks.both} of 15 points were solved in both settings"
    return "\n".join(
        [*_table(head, rows), f"{held}{', so the fixed marks hold' if marks.fixed else ''}.", ""]
    )


_WORDS: tuple[Word, ...] = ("pass", "miss", "accepted", "refused", "held", "missing", "shown")


def _accepted_markdown(compared: Comparison, accepted: Accepted) -> list[str]:
    causes, lines = accepted.causes(), []
    taken = [one for one in compared.verdicts if one.verdict == "accepted"]
    for ruling in sorted({one.item for one in taken if one.item}):
        mine = sorted(
            (one for one in taken if one.item == ruling),
            key=lambda one: (one.table, one.quantity, one.at),
        )
        lines += [f"Misses that {ruling} accepts, which fail nothing: {len(mine)}.", ""]
        lines += [f"Likely cause: {causes[ruling]}", ""] if ruling in causes else []
        lines += _table(
            ("quantity", "c (M)", "bias", "difference", "allowed"),
            (
                (
                    one.quantity,
                    f"{one.concentration_M:g}",
                    millivolts(one.bias_V),
                    _amount(one.quantity, one.difference),
                    _amount(one.quantity, one.allowed),
                )
                for one in mine
            ),
        )
    return lines


def markdown(
    compared: Comparison, marks: Marks, tables: Tables, *, accepted: Accepted | None = None
) -> str:
    """Return the verdicts' counts, each failure and miss, and each model's gaps as Markdown."""
    failures = compared.failures()
    lines = [
        f"The set {compared.set} on the commit {compared.commit}: "
        + (f"{len(failures)} failures." if failures else "no failure."),
        "",
        *(f"- {words}" for words in failures),
        *([""] if failures else []),
    ]
    groups: dict[tuple[Table, str], list[Verdict]] = {}
    for one in compared.verdicts:
        groups.setdefault((one.table, one.quantity), []).append(one)
    rows = []
    for (table, quantity), found in groups.items():
        counts = [sum(one.verdict == word for one in found) for word in _WORDS]
        judged = [one for one in found if one.verdict in ("pass", "miss", "accepted")]
        worst = max(judged, key=lambda one: one.share, default=None)
        far = (
            ("", "", "")
            if worst is None
            else (
                _amount(quantity, worst.difference),
                _amount(quantity, worst.allowed),
                f"{worst.concentration_M:g} M, {millivolts(worst.bias_V)}",
            )
        )
        rows.append((table, quantity, *(str(count or "") for count in counts), *far))
    lines += _table(("table", "quantity", *_WORDS, "furthest out", "allowed", "at"), rows)
    lines += _accepted_markdown(compared, read_accepted() if accepted is None else accepted)
    missed = [one for one in compared.verdicts if one.table == "measured" and one.verdict == "miss"]
    if missed:
        lines += ["Measured currents that the program misses, which fail nothing:", ""]
        lines += _table(
            ("c (M)", "bias", "difference", "allowed"),
            (
                (
                    f"{one.concentration_M:g}",
                    millivolts(one.bias_V),
                    _amount(one.quantity, one.difference),
                    _amount(one.quantity, one.allowed),
                )
                for one in missed
            ),
        )
    recorded = [one for one in compared.verdicts if one.table == "reversal" and one.ours]
    if recorded:
        lines += _table(
            ("recorded", "ours", "ours less the measured"),
            (
                (
                    one.quantity,
                    _amount(one.quantity, one.ours),
                    _amount(one.quantity, one.difference),
                )
                for one in recorded
            ),
        )
    points = {point.key: point for point in compared.points}
    off_zero = (*(name for name in FLOWS if MARK_OF[name] == name), *AVERAGES)
    for name in (*off_zero, *POTENTIALS):
        bias = 0.0 if name in POTENTIALS else 0.15
        found_gaps = gaps(name, points, marks, tables, bias_V=bias)
        lines += [f"The gap of `{name}` to the paper, each model against its own table:", ""]
        lines += _table(
            ("c (M)", "bias", *(words for words, _, _ in _COLUMNS)),
            (
                (
                    f"{gap.concentration_M:g}",
                    millivolts(gap.bias_V),
                    *(_amount(name, value) for value in gap.gaps.values()),
                )
                for gap in found_gaps
            ),
        )
    return "\n".join(lines)


# --- the figure ------------------------------------------------------------------------------

_COLOURS: Mapping[Word, str] = {
    "pass": "C2",
    "miss": "C3",
    "refused": "0.2",
    "held": "0.2",
    "shown": "0.7",
}


def _scatter(ax: Axes, found: Sequence[Verdict], factor: float) -> None:
    from matplotlib import colormaps

    salts = sorted({one.concentration_M for one in found})
    shades = colormaps["viridis"]
    for place, salt in enumerate(salts):
        at = [one for one in found if one.concentration_M == salt and one.difference is not None]
        ax.plot(
            [1e3 * one.bias_V for one in at],
            [factor * (one.difference or 0.0) for one in at],
            "o",
            ms=2.5,
            color=shades(place / max(len(salts) - 1, 1)),
            label=f"{salt:g} M",
        )
    ax.axhline(0.0, color="0.5", lw=0.6)
    ax.set_xlabel("bias (mV)")


def _map(ax: Axes, found: ValidatedRange) -> None:
    for grid, marker, size in ((found.published, "s", 5.0), (found.measured, "|", 5.0)):
        for line in grid.lines:
            for bias, verdict in zip(line.biases_V, line.verdicts, strict=True):
                ax.plot(
                    1e3 * bias,
                    line.concentration_M,
                    marker,
                    ms=size,
                    mfc="none",
                    color=_COLOURS[verdict],
                )
    ax.set_yscale("log")
    ax.set_xlabel("bias (mV)")
    ax.set_ylabel("salt (M)")
    ax.set_title(
        "Passes (green), misses (red), refused (black):\n"
        "squares, the paper; ticks, the measurements"
    )


def figure(compared: Comparison, found: ValidatedRange, marks: Marks, path: Path) -> Path:
    """Draw how far the full model stands from the paper and the measurements, and where it passes.

    Raises
    ------
    MissingExtraError
        If Matplotlib is not installed.
    """
    try:
        from matplotlib import rc_context
        from matplotlib.figure import Figure
    except ImportError as error:  # pragma: no cover - the plot extra is installed in development
        raise MissingExtraError(
            "The comparison's figure needs Matplotlib: install the 'plot' extra.",
            name="matplotlib",
        ) from error

    def of(table: Table, quantity: str) -> list[Verdict]:
        return [
            one
            for one in compared.verdicts
            if (one.table, one.quantity) == (table, quantity) and one.allowed is not None
        ]

    with rc_context({"svg.hashsalt": RECORD_SCHEMA, "font.size": 8}):
        drawn = Figure(figsize=(10, 7.5), layout="constrained")
        axes = drawn.subplots(2, 2)
        for ax, name, words in (
            (axes[0][0], "current_A", "current"),
            (axes[0][1], "eof_m3_s", "water flow"),
        ):
            _scatter(ax, of("VAL-16", name), 100.0)
            for sign in (-1, 1):
                ax.axhline(sign * 100 * marks.marks[name].mark, color="C3", lw=0.8, ls="--")
            ax.set_ylabel(f"{words} over the paper's, less one (%)")
            ax.set_title("Against the paper, and the mark")
        drawn.legend(*axes[0][0].get_legend_handles_labels(), loc="outside upper center", ncols=11)
        measured = [
            one.model_copy(update={"difference": (one.difference or 0.0) / (one.allowed or 1.0)})
            for one in of("measured", "current_A")
            if one.difference is not None
        ]
        _scatter(axes[1][0], measured, 1.0)
        for sign in (-1, 1):
            axes[1][0].axhline(sign, color="C3", lw=0.8, ls="--")
        axes[1][0].set_ylabel("difference over what is allowed")
        axes[1][0].set_title("Against the measured currents")
        axes[1][0].legend(ncols=3, fontsize=6)
        _map(axes[1][1], found)
        path.parent.mkdir(parents=True, exist_ok=True)
        drawn.savefig(path, metadata={"Date": None})
    return path
