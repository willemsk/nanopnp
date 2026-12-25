"""Score spike 5a: the records to tables, the brief's marks and its registered expectations."""

from __future__ import annotations

import argparse
import csv
import json
import logging
import math
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from lab import HALF_LENGTH_NM, PATH_V, RADIUS_NM, RESULTS

from nanopnp.core.constants import GAS_CONSTANT
from nanopnp.materials.electrolyte import Electrolyte

log = logging.getLogger("spike5a.score")

IONS = ("Na+", "Cl-")
SALTS_M = (0.1, 1.0)
LEVELS = ("level1", "level2", "level3", "level4")

SPREAD_CEILING = 0.01
SPREAD_SHARE = 0.1
SPREAD_GROWTH = 1.1
SPREAD_FLOOR = 0.005
REST_AGAINST_V1 = 3.0
REST_AGAINST_SOLID_FORCE = 1.0 / 3.0
REST_AGAINST_FLOW = 1.0e-2
OSMOTIC_SHARE = 0.1
ITERATIONS_AGAINST_V1 = 1.5
LOG_CURRENT, LOG_TRANSPORT, LOG_FLOW = 0.01, 0.005, 0.03

Key = tuple[str, float, str, str, float]


@dataclass
class Scores:
    """Every mark's rows and every expectation's, as they are read off the records."""

    points: Mapping[Key, Mapping[str, Any]]
    marks: list[dict[str, Any]] = field(default_factory=list)
    expectations: list[dict[str, Any]] = field(default_factory=list)

    def at(
        self, case: str, salt_M: float, mesh: str, model: str, bias_V: float = 0.0
    ) -> Mapping[str, Any]:
        """Return one point's record; a point that is absent or failed raises ``KeyError``."""
        point = self.points[(case, salt_M, mesh, model, bias_V)]
        if point["status"] != "ok" or point["warm_start"] not in ("warm", _start(bias_V)):
            raise KeyError(f"{case} {salt_M:g} M {mesh} {model} {bias_V:+g} V: {point['status']}")
        return point

    def mark(self, name: str, where: str, measure: str, value: float, bound: float) -> None:
        """Record one comparison of a mark: ``value`` at most ``bound``."""
        self.marks.append(
            {
                "mark": name,
                "where": where,
                "measure": measure,
                "value": value,
                "bound": bound,
                "passes": bool(value <= bound),
            }
        )

    def failed(self, name: str, where: str, problem: str) -> None:
        """Record a mark whose solve is missing: it fails."""
        self.marks.append(
            {
                "mark": name,
                "where": where,
                "measure": f"unmeasured: {problem}",
                "value": math.nan,
                "bound": math.nan,
                "passes": False,
            }
        )

    def expect(self, what: str, where: str, value: float, held: bool) -> None:
        """Record whether a registered expectation held at one place."""
        self.expectations.append(
            {"expectation": what, "where": where, "value": value, "held": bool(held)}
        )


def _start(bias_V: float) -> str:
    return "cold" if bias_V == 0.0 else "warm"


def _spread_marks(scores: Scores, name: str, case: str, meshes: Sequence[str]) -> None:
    for salt in SALTS_M:
        for ion in IONS:
            for mesh in meshes:
                where = f"{case} {salt:g} M {mesh} {ion}"
                try:
                    spread = scores.at(case, salt, mesh, "C")["spread"][ion]
                    v1 = scores.at(case, salt, mesh, "A")["spread"][ion]
                    before = scores.at(case, salt, "level3", "C")["spread"][ion]
                except KeyError as problem:
                    scores.failed(name, where, str(problem))
                    continue
                scores.mark(name, where, "spread", spread, SPREAD_CEILING)
                scores.mark(name, where, "spread over A's", spread / v1, SPREAD_SHARE)
                if mesh == "level4" and spread > SPREAD_FLOOR:
                    scores.mark(name, where, "spread over level3's", spread / before, SPREAD_GROWTH)


def _rest_marks(scores: Scores) -> None:
    for case, meshes in (("k1", LEVELS), ("k2", LEVELS[2:])):
        for salt in SALTS_M:
            before = None
            for mesh in meshes:
                where = f"{case} {salt:g} M {mesh}"
                try:
                    norm = scores.at(case, salt, mesh, "C")["velocity_l2"]
                    v1 = scores.at(case, salt, mesh, "A")["velocity_l2"]
                    scores.mark("S3", where, "rest norm over A's", norm / v1, REST_AGAINST_V1)
                    if before is not None:
                        # Falls: strictly below the level before.
                        share = norm / before
                        scores.mark("S3", where, "rest norm over the level before's", share, 1.0)
                        scores.marks[-1]["passes"] = share < 1.0
                    before = norm
                    if case == "k2":
                        solid = scores.at(case, salt, mesh, "C_S")["velocity_l2"]
                        scores.mark(
                            "S3",
                            where,
                            "rest norm over C_S's",
                            norm / solid,
                            REST_AGAINST_SOLID_FORCE,
                        )
                except KeyError as problem:
                    scores.failed("S3", where, str(problem))


def osmotic_flow_m3_s() -> float:
    """Return the brief's ``Q_Pi`` for K3."""
    electrolyte = Electrolyte.from_parameter_file("willems2020_nacl")
    pressure = 2.0 * GAS_CONSTANT * electrolyte.temperature_K * 0.85e3
    radius, length = RADIUS_NM * 1e-9, 2.0 * HALF_LENGTH_NM * 1e-9
    poiseuille = math.pi * radius**4 / (8.0 * electrolyte.viscosity_0 * length)
    return pressure * poiseuille / (1.0 + 3.0 * math.pi * radius / (8.0 * length))


def _guards(scores: Scores) -> None:
    for salt in SALTS_M:
        where = f"k1 {salt:g} M working"
        try:
            rest = scores.at("k1", salt, "working", "C")["velocity_l2"]
            driven = scores.at("k1", salt, "working", "C", 0.05)["velocity_l2"]
            measure = "rest norm over the norm at +50 mV"
            scores.mark("G2", where, measure, rest / driven, REST_AGAINST_FLOW)
        except KeyError as problem:
            scores.failed("G2", where, str(problem))
    osmotic = osmotic_flow_m3_s()
    for mesh in ("working", "level3"):
        where = f"k3 {mesh}"
        try:
            flow = abs(scores.at("k3", 1.0, mesh, "C")["eof_m3_s"])
            scores.mark("G3", where, "flow rate over Q_Pi", flow / osmotic, OSMOTIC_SHARE)
        except KeyError as problem:
            scores.failed("G3", where, str(problem))


def _newton(scores: Scores) -> None:
    for salt in SALTS_M:
        where = f"k1 {salt:g} M working, 0 to +-150 mV"
        try:
            paths = {
                model: [scores.at("k1", salt, "working", model, bias) for bias in PATH_V]
                for model in ("C", "A")
            }
        except KeyError as problem:
            scores.failed("N1", where, str(problem))
            continue
        totals = {model: sum(p["iterations"] for p in path) for model, path in paths.items()}
        forced = sum(point["forced_steps"] for point in paths["C"])
        scores.mark(
            "N1",
            where,
            f"Newton iterations over A's ({totals['C']} against {totals['A']})",
            totals["C"] / totals["A"],
            ITERATIONS_AGAINST_V1,
        )
        scores.mark("N1", where, "points not converged or restarted cold", 0.0, 0.0)
        log.info("N1 %s: %d steps of C forced at the least damping", where, forced)


def _log_branch(scores: Scores) -> None:
    where = "k1 0.1 M working"
    try:
        one = scores.at("k1", 0.1, "working", "C_L", 0.05)
        other = scores.at("k1", 0.1, "working", "C", 0.05)
        rest = scores.at("k1", 0.1, "working", "C_L")
        v1 = scores.at("k1", 0.1, "working", "A")
    except KeyError as problem:
        scores.failed("L1", where, str(problem))
        return
    for measure, value, bound in (
        ("current, relative", _relative(one, other, "current_A"), LOG_CURRENT),
        (
            "transport number, absolute",
            abs(one["transport_number"] - other["transport_number"]),
            LOG_TRANSPORT,
        ),
        ("flow, relative", _relative(one, other, "eof_m3_s"), LOG_FLOW),
    ):
        scores.mark("L1", f"{where} +50 mV", measure, value, bound)
    for ion in IONS:
        spread = rest["spread"][ion]
        scores.mark("L1", f"{where} {ion}", "spread", spread, SPREAD_CEILING)
        share = spread / v1["spread"][ion]
        scores.mark("L1", f"{where} {ion}", "spread over A's", share, SPREAD_SHARE)


def _relative(one: Mapping[str, Any], other: Mapping[str, Any], name: str) -> float:
    return abs(one[name] - other[name]) / abs(other[name])


def _expectations(scores: Scores) -> None:
    for case, meshes in (("k1", ("working", *LEVELS)), ("k2", LEVELS[2:])):
        for salt in SALTS_M:
            for ion in IONS:
                for model, what in (("A", "A's spread exceeds S1's ceiling"), ("E", "E's does")):
                    for mesh in meshes:
                        value = scores.at(case, salt, mesh, model)["spread"][ion]
                        where = f"{case} {salt:g} M {mesh} {ion}"
                        scores.expect(what, where, value, value > SPREAD_CEILING)
                first, last = (
                    scores.at(case, salt, mesh, "A")["spread"][ion]
                    for mesh in (LEVELS[0] if case == "k1" else LEVELS[2], LEVELS[3])
                )
                # "Does not fall": within a tenth, the growth S1 allows C.
                scores.expect(
                    "A's spread does not fall with the mesh (last level over first)",
                    f"{case} {salt:g} M {ion}",
                    last / first,
                    last * SPREAD_GROWTH >= first,
                )
    for salt in SALTS_M:
        for mesh in LEVELS[2:]:
            solid, v1 = (scores.at("k2", salt, mesh, m)["velocity_l2"] for m in ("C_S", "A"))
            what = "C_S's rest norm on K2 is more than three times A's"
            scores.expect(what, f"k2 {salt:g} M {mesh}", solid / v1, solid > 3.0 * v1)
        coarse, fine = (scores.at("k2", salt, mesh, "B")["velocity_l2"] for mesh in LEVELS[2:])
        what = "B's rest norm on K2 does not fall with the mesh (level4 over level3)"
        scores.expect(what, f"k2 {salt:g} M", fine / coarse, fine >= coarse)


def _write(rows: Iterable[Mapping[str, Any]], path: Path) -> None:
    rows = list(rows)
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: f"{v:.6g}" if isinstance(v, float) else v for k, v in row.items()})


def _flat(point: Mapping[str, Any]) -> dict[str, Any]:
    def ion(name: str, which: str) -> Any:  # noqa: ANN401 - a record's cell
        return (point.get(name) or {}).get(which)

    iterations, seconds = point.get("iterations"), point.get("newton_seconds")
    return {
        **{
            name: point.get(name)
            for name in ("case", "concentration_M", "mesh", "model", "bias_V", "status")
        },
        **{
            name: point.get(name)
            for name in (
                "warm_start",
                "elements",
                "iterations",
                "newton_seconds",
                "forced_steps",
                "current_A",
                "transport_number",
                "eof_m3_s",
                "velocity_l2",
            )
        },
        "seconds_per_iteration": seconds / iterations if iterations else None,
        **{f"spread {which}": ion("spread", which) for which in IONS},
        **{
            f"current density rms A/m2 {which}": ion("current_density_rms_A_m2", which)
            for which in IONS
        },
        **{f"flux L2 {which}": ion("flux_l2", which) for which in IONS},
        **{f"wall concentration M {which}": ion("wall_concentration_M", which) for which in IONS},
        "manifest": point.get("manifest"),
        "error": point.get("error"),
    }


def _shift(scores: Scores) -> list[dict[str, Any]]:
    rows = []
    for salt in SALTS_M:
        for bias in (-0.15, -0.05, 0.05, 0.15):
            v1 = scores.at("k1", salt, "working", "A", bias)
            for model in ("A", "B", "C", "E", "C_D"):
                one = scores.at("k1", salt, "working", model, bias)
                counter, reference = (p["wall_concentration_M"]["Na+"] for p in (one, v1))
                rows.append(
                    {
                        "concentration_M": salt,
                        "bias_mV": 1000.0 * bias,
                        "model": model,
                        "current_nA": 1e9 * one["current_A"],
                        "current_shift_%": 100.0 * (one["current_A"] / v1["current_A"] - 1.0),
                        "transport_number": one["transport_number"],
                        "transport_number_shift": one["transport_number"] - v1["transport_number"],
                        "flow_nm3_ns": 1e18 * one["eof_m3_s"],
                        "flow_shift_%": 100.0 * (one["eof_m3_s"] / v1["eof_m3_s"] - 1.0),
                        "wall_Na_M": counter,
                        "wall_Na_shift_%": 100.0 * (counter / reference - 1.0),
                    }
                )
    return rows


def main() -> None:
    """Read every record under ``--work`` and write the tables and the marks to ``results/``."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, required=True)
    given = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    loaded = [
        point
        for path in sorted((given.work / "records").glob("*.json"))
        for point in json.loads(path.read_text(encoding="utf-8"))
    ]
    scores = Scores(
        {(p["case"], p["concentration_M"], p["mesh"], p["model"], p["bias_V"]): p for p in loaded}
    )
    _write((_flat(point) for point in loaded), RESULTS / "runs.csv")
    _spread_marks(scores, "S1", "k1", ("working", "level3", "level4"))
    _spread_marks(scores, "S2", "k2", ("level3", "level4"))
    _rest_marks(scores)
    _guards(scores)
    _newton(scores)
    _log_branch(scores)
    _write(scores.marks, RESULTS / "marks.csv")
    _expectations(scores)
    _write(scores.expectations, RESULTS / "expectations.csv")
    _write(_shift(scores), RESULTS / "shift.csv")
    for name in ("S1", "S2", "S3", "G2", "G3", "N1", "L1"):
        rows = [row for row in scores.marks if row["mark"] == name]
        log.info("%s %s", name, "holds" if all(row["passes"] for row in rows) else "FAILS")
        for row in rows:
            log.info(
                "  %-5s %-28s %-46s %.4g (at most %.4g)",
                "ok" if row["passes"] else "FAIL",
                row["where"],
                row["measure"],
                row["value"],
                row["bound"],
            )
    for row in scores.expectations:
        log.info("%-5s %s, %s: %.4g", row["held"], row["expectation"], row["where"], row["value"])


if __name__ == "__main__":
    main()
