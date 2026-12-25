"""The one comparison of Spike 3: each route against the reference, its marks and crossovers."""

from __future__ import annotations

import json
import logging
from collections.abc import Callable, Mapping, Sequence
from typing import Any

from blocked_pore import (
    BIASES_V,
    POSITIONS_NM,
    RATIOS,
    RESULTS,
    Condition,
    conditions_at,
    library_commit,
    read_table,
    start_logging,
    write_table,
)
from marks import (
    BlockadeMark,
    LandscapeMark,
    StepMark,
    crossover,
    inside_lumen,
    landscape,
    mark_blockade,
    mark_landscapes,
    mark_steps,
    worst,
)

logger = logging.getLogger(__name__)

FORCE_ROUTES = ("O1", "O2")
CURRENT_ROUTES = ("C1", "C2")
UNCHARGED = Condition(0.05, 0.0)

Row = Mapping[str, Any]


class Tables:
    """The reference's and the routes' rows, by ratio, condition and position."""

    def __init__(self, reference: Sequence[Row], routes: Sequence[Row]) -> None:
        self._reference = {self._key(row): row for row in reference if row["ratio"]}
        self._routes = {self._key(row): row for row in routes}

    @staticmethod
    def _key(row: Row) -> tuple[float, float, float, float]:
        return row["ratio"], row["bias_mV"], row["charge_e"], row["z_nm"]

    def reference(self, ratio: float, condition: Condition, z_nm: float) -> Row:
        return self._reference[ratio, condition.bias_V * 1e3, condition.charge_e, z_nm]

    def route(self, ratio: float, condition: Condition, z_nm: float) -> Row:
        return self._routes[ratio, condition.bias_V * 1e3, condition.charge_e, z_nm]

    def aborted(self, ratio: float, conditions: Sequence[Condition]) -> list[Row]:
        """Return the solves of a ratio that did not give what the marks read."""
        rows = [self.reference(ratio, each, z) for each in conditions for z in POSITIONS_NM]
        return [row for row in rows if row["status"] != "ok"]

    def curve(self, ratio: float, condition: Condition, name: str) -> list[float]:
        """Return one column of the routes' table, or the reference's force for ``F``, over z."""
        pick: Callable[..., Row] = self.reference if name.startswith("F") else self.route
        return [float(pick(ratio, condition, z)[f"{name}_pN"]) for z in POSITIONS_NM]


def _judge_force(
    tables: Tables, ratio: float, conditions: Sequence[Condition], route: str
) -> tuple[list[LandscapeMark], list[StepMark], bool]:
    reference = {
        each: landscape(POSITIONS_NM, tables.curve(ratio, each, "F")) for each in conditions
    }
    found = {each: landscape(POSITIONS_NM, tables.curve(ratio, each, route)) for each in conditions}
    landscapes, untested = mark_landscapes(POSITIONS_NM, reference, found)
    steps = mark_steps(
        {each: curve[-1] for each, curve in reference.items()},
        {each: curve[-1] for each, curve in found.items()},
    )
    return landscapes, steps, untested


def _judge_current(
    tables: Tables, ratio: float, conditions: Sequence[Condition], route: str
) -> list[BlockadeMark]:
    return [
        mark_blockade(
            each,
            z,
            float(tables.reference(ratio, each, z)["blockade"]),
            float(tables.route(ratio, each, z)[route]),
        )
        for each in conditions
        for z in POSITIONS_NM
        if inside_lumen(ratio, z)
    ]


def _verdict(tables: Tables, keep: Callable[[Condition], bool]) -> dict[str, Any]:
    """Return every ratio's state and the crossover of each route, on the conditions kept."""
    states: dict[str, dict[float, str]] = {name: {} for name in (*FORCE_ROUTES, *CURRENT_ROUTES)}
    untested: list[float] = []
    passed_over: list[float] = []
    for ratio in RATIOS:
        conditions = [each for each in conditions_at(ratio) if keep(each)]
        if tables.aborted(ratio, conditions):
            passed_over.append(ratio)
            continue
        for route in FORCE_ROUTES:
            landscapes, steps, flat = _judge_force(tables, ratio, conditions, route)
            states[route][ratio] = worst(each.state for each in [*landscapes, *steps])
        if flat:
            untested.append(ratio)
        for route in CURRENT_ROUTES:
            marks = _judge_current(tables, ratio, conditions, route)
            states[route][ratio] = worst(each.state for each in marks)
    return {
        "crossovers": {name: str(crossover(found)) for name, found in states.items()},
        "states": {name: {f"{r:g}": s for r, s in found.items()} for name, found in states.items()},
        "L1 held untested": untested,
        "not judged": passed_over,
    }


def _named(ratio: float, condition: Condition) -> dict[str, float]:
    return {
        "ratio": ratio,
        "bias_mV": condition.bias_V * 1e3,
        "charge_e": condition.charge_e,
    }


def _largest(first: Sequence[float], second: Sequence[float]) -> float:
    return max(abs(a - b) for a, b in zip(first, second, strict=True))


def _landscape_rows(tables: Tables, ratio: float) -> list[dict[str, Any]]:
    conditions = conditions_at(ratio)
    rows = []
    for route in FORCE_ROUTES:
        landscapes, _, untested = _judge_force(tables, ratio, conditions, route)
        for mark in landscapes:
            forces = tables.curve(ratio, mark.condition, "F")
            found = tables.curve(ratio, mark.condition, route)
            rows.append(
                {"route": route}
                | _named(ratio, mark.condition)
                | {
                    "reference_size_kT": mark.size_kT,
                    "reference_step_kT": landscape(POSITIONS_NM, forces)[-1],
                    "route_step_kT": landscape(POSITIONS_NM, found)[-1],
                    "difference_kT": mark.difference_kT,
                    "at_z_nm": mark.at_nm,
                    "mark_kT": mark.mark_kT,
                    "L1": mark.state,
                    "untested": int(untested),
                    "largest_force_difference_pN": _largest(found, forces),
                    "largest_reference_force_pN": max(abs(each) for each in forces),
                }
            )
    return rows


def _step_rows(tables: Tables, ratio: float) -> list[dict[str, Any]]:
    return [
        {
            "route": route,
            "ratio": ratio,
            "reading": mark.reading,
            "reference_kT": mark.reference_kT,
            "route_kT": mark.route_kT,
            "L2": mark.state,
        }
        for route in FORCE_ROUTES
        for mark in _judge_force(tables, ratio, conditions_at(ratio), route)[1]
    ]


def _blockade_rows(tables: Tables, ratio: float) -> list[dict[str, Any]]:
    rows = []
    for route in CURRENT_ROUTES:
        for mark in _judge_current(tables, ratio, conditions_at(ratio), route):
            rows.append(
                {"route": route}
                | _named(ratio, mark.condition)
                | {
                    "z_nm": mark.z_nm,
                    "reference_blockade": mark.reference,
                    "route_blockade": mark.route,
                    "difference": mark.difference,
                    "mark": mark.mark,
                    "L3": mark.state,
                }
            )
    return rows


def _mouth_rows(tables: Tables, ratio: float) -> list[dict[str, Any]]:
    return [
        _named(ratio, each)
        | {"z_nm": z, "reference_blockade": tables.reference(ratio, each, z)["blockade"]}
        | {route: tables.route(ratio, each, z)[route] for route in CURRENT_ROUTES}
        for each in conditions_at(ratio)
        for z in POSITIONS_NM
        if not inside_lumen(ratio, z)
    ]


def _part_rows(tables: Tables, ratio: float) -> list[dict[str, Any]]:
    """Return the flow's part and the charge's, each against the routes', at +50 mV."""
    flow = tables.curve(ratio, UNCHARGED, "F")
    rows = [
        _part("flow", name, ratio, UNCHARGED, flow, tables.curve(ratio, UNCHARGED, f"flow_{name}"))
        for name in FORCE_ROUTES
    ]
    for each in conditions_at(ratio):
        if each.bias_V != UNCHARGED.bias_V or each == UNCHARGED:
            continue
        whole = tables.curve(ratio, each, "F")
        charge = [a - b for a, b in zip(whole, flow, strict=True)]
        for name, column in (("O1, O2", "charge"), ("diagnostic", "charge_diagnostic")):
            found = tables.curve(ratio, each, column)
            rows.append(_part("charge", name, ratio, each, charge, found))
    return rows


def _part(
    part: str,
    route: str,
    ratio: float,
    condition: Condition,
    reference: Sequence[float],
    found: Sequence[float],
) -> dict[str, Any]:
    curve, other = landscape(POSITIONS_NM, reference), landscape(POSITIONS_NM, found)
    middle = POSITIONS_NM.index(0.0)
    return (
        {"part": part, "route": route}
        | _named(ratio, condition)
        | {
            "reference_step_kT": curve[-1],
            "route_step_kT": other[-1],
            "largest_landscape_difference_kT": _largest(curve, other),
            "largest_force_difference_pN": _largest(reference, found),
            "reference_at_centre_pN": reference[middle],
            "route_at_centre_pN": found[middle],
        }
    )


def main() -> None:
    """Compare each route once, and write every table and the verdict."""
    start_logging()
    tables = Tables(read_table(RESULTS / "reference.csv"), read_table(RESULTS / "routes.csv"))
    judged = [ratio for ratio in RATIOS if not tables.aborted(ratio, conditions_at(ratio))]
    for name, rows_of in (
        ("marks-landscape", _landscape_rows),
        ("marks-steps", _step_rows),
        ("marks-blockade", _blockade_rows),
        ("mouths", _mouth_rows),
        ("parts", _part_rows),
    ):
        write_table(RESULTS / f"{name}.csv", [row for r in judged for row in rows_of(tables, r)])
    verdict = {
        "nanopnp_commit": library_commit(),
        "all conditions": _verdict(tables, lambda each: True),
    }
    for bias in BIASES_V:
        verdict[f"{bias * 1e3:+.0f} mV alone"] = _verdict(
            tables, lambda each, bias=bias: each.bias_V == bias
        )
    (RESULTS / "verdict.json").write_text(json.dumps(verdict, indent=2) + "\n")
    logger.info("%s", json.dumps(verdict["all conditions"]))


if __name__ == "__main__":
    main()
