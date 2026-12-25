"""Score spike 5b: the records to tables, the brief's marks and its registered expectations."""

from __future__ import annotations

import argparse
import csv
import logging
import math
import statistics
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from lab import ANION, CATION, IONS, RESULTS, read_points
from run import P_CHARGE_C_M2, P_WALLS_NM, SALTS_M, pinned_configuration

from nanopnp.core.constants import FARADAY

log = logging.getLogger("spike5b.score")

SPREAD_CEILING = 0.01
REST_AGAINST_DIAGONAL = 1.5
U_CURRENT, U_TRANSPORT = 1.0e-3, 1.0e-3
SALT_FLUX = 0.01
ITERATIONS_AGAINST_DIAGONAL = 1.5
BIAS_AGAINST_V1, LEAST_BIAS_AGAINST_V1 = 1.5, 0.5
RESCUE_AGAINST_V1, RESCUE_AGAINST_DIAGONAL = 1.5, 1.2
COST = {"none": 2.5, "slcw": 3.0}

PATH_V = (0.0, 0.05, 0.10, 0.15, -0.05, -0.10, -0.15)
WALLS_NM = tuple(sorted(P_WALLS_NM, reverse=True))

Row = Mapping[str, Any]


class MissingRecordError(Exception):
    """A record a mark needs is absent, or its solve aborted."""


@dataclass
class Scores:
    """Every mark's rows and every expectation's, as they are read off the records."""

    rows: Sequence[Row]
    marks: list[dict[str, Any]] = field(default_factory=list)
    expectations: list[dict[str, Any]] = field(default_factory=list)

    def path(self, name: str) -> list[Row]:
        """Return a setup's points in the order they were solved; refuse a path that aborted."""
        found = [row for row in self.rows if row["setup"] == name]
        if not found:
            raise MissingRecordError(f"{name} has no record")
        for row in found:
            if row["status"] != "ok":
                where = f"{1000 * row['bias_V']:g} mV, {row['wall_charge_C_m2']} C/m2"
                raise MissingRecordError(f"{name} aborted at {where}: {row['error'][:160]}")
        return found

    def at(self, name: str, bias_V: float) -> Row:
        """Return a setup's one point at a bias."""
        for row in self.path(name):
            if math.isclose(row["bias_V"], bias_V, abs_tol=1e-9):
                return row
        raise MissingRecordError(f"{name} has no point at {bias_V:g} V")

    def mark(self, name: str, where: str, measure: str, value: float, bound: float) -> None:
        """Record one comparison of a mark: ``value`` at most ``bound``."""
        self._add(name, where, measure, value, bound, bool(value <= bound))

    def falls(self, name: str, where: str, measure: str, share: float) -> None:
        """Record a comparison that a quantity is strictly below its value a level before."""
        self._add(name, where, measure, share, 1.0, bool(share < 1.0))

    def least(self, name: str, where: str, measure: str, value: float, bound: float) -> None:
        """Record one comparison of a mark: ``value`` at least ``bound``."""
        self._add(name, where, f"{measure} (at least)", value, bound, bool(value >= bound))

    def tried(self, name: str, where: str, act: Callable[[], None]) -> None:
        """Score a part of a mark; a missing solve fails it."""
        try:
            act()
        except MissingRecordError as problem:
            self._add(name, where, f"unmeasured: {problem}", math.nan, math.nan, False)

    def within(self, uncertainty: float) -> None:
        """Give the last comparison its uncertainty, and say whether it is decided by more."""
        last = self.marks[-1]
        last["uncertainty"] = uncertainty
        last["decided"] = abs(last["value"] - last["bound"]) > uncertainty

    def _add(
        self, name: str, where: str, measure: str, value: float, bound: float, passes: bool
    ) -> None:
        self.marks.append(
            {
                "mark": name,
                "where": where,
                "measure": measure,
                "value": value,
                "bound": bound,
                "passes": passes,
                # Set where the measure has an uncertainty of its own: T1's two current routes.
                "uncertainty": None,
                "decided": None,
            }
        )

    def expect(self, what: str, where: str, value: float | str, held: bool) -> None:
        """Record whether a registered expectation held at one place."""
        self.expectations.append(
            {"expectation": what, "where": where, "value": value, "held": bool(held)}
        )


def _k1(salt: float, mesh: str, model: str, mode: str = "none") -> str:
    return f"k1-{salt:g}M-{mesh}-{model.replace('+', 'plus')}-{mode}"


def _p(wall_h_nm: float, charge: float, model: str, mode: str) -> str:
    name = model.replace("+", "plus")
    return f"p-0.5M-wall-{wall_h_nm:g}-charge{abs(charge):g}-{name}-{mode}"


def _r1(scores: Scores) -> None:
    for salt in SALTS_M:

        def act(salt: float = salt) -> None:
            norms = {}
            for mesh in ("working", "level3", "level4"):
                where = f"K1 {salt:g} M {mesh}"
                one, other = (scores.at(_k1(salt, mesh, model), 0.0) for model in ("S", "C+"))
                for ion in IONS:
                    scores.mark(
                        "R1", f"{where} {ion}", "spread", one["spread"][ion], SPREAD_CEILING
                    )
                norms[mesh] = one["velocity_l2"]
                ratio = one["velocity_l2"] / other["velocity_l2"]
                scores.mark("R1", where, "rest norm over C+'s", ratio, REST_AGAINST_DIAGONAL)
            share = norms["level4"] / norms["level3"]
            scores.falls("R1", f"K1 {salt:g} M level4", "rest norm over level3's", share)

        scores.tried("R1", f"K1 {salt:g} M", act)


def _r2(scores: Scores) -> None:
    for salt in SALTS_M:
        where = f"U {salt:g} M +50 mV"

        def act(salt: float = salt, where: str = where) -> None:
            one, v1 = (scores.at(f"u-{salt:g}M-working-{m}-none", 0.05) for m in ("S", "A"))
            apart = abs(one["current_A"] / v1["current_A"] - 1.0)
            scores.mark("R2", where, "current against A's, relative", apart, U_CURRENT)
            apart = abs(one["transport_number"] - v1["transport_number"])
            scores.mark("R2", where, "transport number against A's", apart, U_TRANSPORT)

        scores.tried("R2", where, act)


def salt_flux_mol_s(row: Row) -> float:
    """Return ``(I_Na - I_Cl) / 2F``, each ion's current taken by the reaction flux."""
    currents = row["reaction_currents_A"]
    return float((currents[CATION] - currents[ANION]) / (2.0 * FARADAY))


def _reversal(scores: Scores, model: str) -> Row:
    found = scores.path(f"k3-1M-working-{model.replace('+', 'plus')}-none")[-1]
    if not found.get("reversal"):
        raise MissingRecordError(f"the secant of {model} on K3 did not reach the reversal bias")
    return found


def _r3(scores: Scores) -> None:
    def act() -> None:
        one, v1 = (salt_flux_mol_s(_reversal(scores, model)) for model in ("S", "A"))
        measure = "salt flux at the reversal bias against A's, relative"
        scores.mark("R3", "K3", measure, abs(one / v1 - 1.0), SALT_FLUX)

    scores.tried("R3", "K3", act)


def _n1(scores: Scores) -> None:
    for salt in SALTS_M:
        where = f"K1 {salt:g} M working, 0 to +-150 mV"

        def act(salt: float = salt, where: str = where) -> None:
            totals = {}
            for model in ("S", "C+"):
                name = _k1(salt, "working", model)
                totals[model] = sum(scores.at(name, bias)["iterations"] for bias in PATH_V)
            measure = f"Newton iterations over C+'s ({totals['S']} against {totals['C+']})"
            ratio = totals["S"] / totals["C+"]
            scores.mark("N1", where, measure, ratio, ITERATIONS_AGAINST_DIAGONAL)

        scores.tried("N1", where, act)


@dataclass(frozen=True)
class Bias:
    """A mode's bias of the current, with what the two routes to each current leave open."""

    value: float
    uncertainty: float

    def over(self, other: Bias) -> tuple[float, float]:
        """Return the ratio to another bias and its uncertainty, the relative ones added."""
        ratio = self.value / other.value
        return ratio, ratio * (self.uncertainty / self.value + other.uncertainty / other.value)


def bias_of_current(scores: Scores, wall: float, model: str, mode: str) -> Bias:
    """Return a mode's bias of the current on P at +50 mV.

    Its uncertainty is the sum of the two currents' route disagreements: how far the bias could
    move if each current were the other route's.
    """
    stabilised, plain = (
        scores.at(_p(wall, P_CHARGE_C_M2, model, each), 0.05) for each in (mode, "none")
    )
    share = stabilised["current_A"] / plain["current_A"]
    open_ = share * (stabilised["route_disagreement"] + plain["route_disagreement"])
    return Bias(abs(share - 1.0), abs(open_))


def _t1(scores: Scores, model: str) -> None:
    for mode in ("sl", "slcw"):

        def act(mode: str = mode) -> None:
            before: Bias | None = None
            for wall in WALLS_NM:
                where = f"P {wall:g} nm {mode}"
                ours, v1 = (bias_of_current(scores, wall, each, mode) for each in (model, "A"))
                ratio, open_ = ours.over(v1)
                scores.mark("T1", where, "bias over A's", ratio, BIAS_AGAINST_V1)
                scores.within(open_)
                if before is None:
                    scores.least("T1", where, "bias over A's", ratio, LEAST_BIAS_AGAINST_V1)
                    scores.within(open_)
                else:
                    ratio, open_ = ours.over(before)
                    scores.falls("T1", where, "bias over the level before's", ratio)
                    scores.within(open_)
                before = ours

        scores.tried("T1", f"P {mode}", act)


def _t2(scores: Scores, model: str, pinned: tuple[float, float] | None) -> None:
    if pinned is None:
        log.info("T2 is not testable: the pilot pinned no configuration")
        return
    wall, charge = pinned
    where = f"P {wall:g} nm {charge:g} C/m2 slcw"

    def act() -> None:
        totals = {
            each: sum(row["iterations"] for row in scores.path(_p(wall, charge, each, "slcw")))
            for each in (model, "A")
        }
        ours, v1 = totals[model], totals["A"]
        measure = f"Newton iterations over A's ({ours} against {v1})"
        scores.mark("T2", where, measure, ours / v1, RESCUE_AGAINST_V1)
        try:
            path = scores.path(_p(wall, charge, "C+", "slcw"))
        except MissingRecordError as problem:
            log.info("T2 is judged against A alone: the diagonal law shares it, %s", problem)
            return
        diagonal = sum(row["iterations"] for row in path)
        measure = f"Newton iterations over C+'s ({ours} against {diagonal})"
        scores.mark("T2", where, measure, ours / diagonal, RESCUE_AGAINST_DIAGONAL)

    scores.tried("T2", where, act)


def _containment(scores: Scores, model: str, pinned: tuple[float, float] | None) -> None:
    places = [(wall, P_CHARGE_C_M2) for wall in WALLS_NM] + ([pinned] if pinned else [])
    for wall, charge in places:
        where = f"P {wall:g} nm {charge:g} C/m2 slcw"

        def act(wall: float = wall, charge: float = charge, where: str = where) -> None:
            path = scores.path(_p(wall, charge, model, "slcw"))
            stray = sum(row["crosswind"][ion]["stray"] for row in path for ion in IONS)
            measure = "samples active at a cell Peclet number of at most 1"
            scores.mark("containment", where, measure, float(stray), 0.0)
            if math.isclose(wall, 0.8):
                active = sum(path[-1]["crosswind"][ion]["active"] for ion in IONS)
                scores.least("containment", where, "samples active", float(active), 1.0)

        scores.tried("containment", where, act)


def step_seconds(path: Iterable[Row]) -> float:
    """Return the median wall time of a Newton step, each solve's first left out.

    A solve's first step carries the building of its form.
    """
    return float(statistics.median(s for row in path for s in row["step_seconds"][1:]))


TIMED = (
    ("K1 0.1 M working", lambda model, mode: _k1(0.1, "working", model, mode)),
    ("P 0.2 nm", lambda model, mode: _p(0.2, P_CHARGE_C_M2, model, mode)),
)


def _t4(scores: Scores, model: str) -> None:
    for where, name in TIMED:
        for mode, bound in COST.items():

            def act(
                where: str = where,
                name: Callable[[str, str], str] = name,
                mode: str = mode,
                bound: float = bound,
            ) -> None:
                ours, diagonal = (
                    step_seconds(scores.path(name(each, mode))) for each in (model, "C+")
                )
                measure = f"median step over C+'s ({ours:.3g} s against {diagonal:.3g} s)"
                scores.mark("T4", f"{where} {mode}", measure, ours / diagonal, bound)

            scores.tried("T4", f"{where} {mode}", act)


def _expectations(scores: Scores, pinned: tuple[float, float] | None) -> None:
    flux, bias = {}, {}
    for model in ("A", "C+", "S"):
        point = _reversal(scores, model)
        flux[model], bias[model] = salt_flux_mol_s(point), 1000.0 * point["bias_V"]
    below = 1.0 - flux["C+"] / flux["A"]
    what = "C+'s salt flux at its reversal bias is more than 10 % below A's (share below)"
    scores.expect(what, "K3", below, below > 0.10)
    lower = bias["A"] - bias["S"]
    what = "S's reversal bias is 0.5 to 1.5 mV below A's (mV below)"
    scores.expect(what, "K3", lower, 0.5 <= lower <= 1.5)
    if pinned is None:
        return
    wall, charge = pinned
    where = f"P {wall:g} nm {charge:g} C/m2"
    for model in ("S", "C+"):
        last = [row for row in scores.rows if row["setup"] == _p(wall, charge, model, "none")][-1]
        scores.expect(
            "S and C+ under none abort at the pinned configuration, as A does",
            f"{where} {model}",
            last.get("error", "converged")[:120],
            last["status"] == "aborted",
        )
    last = [row for row in scores.rows if row["setup"] == _p(wall, charge, "S", "sl")][-1]
    scores.expect(
        "S under sl converges at the pinned configuration",
        where,
        last.get("error", "converged")[:120],
        last["status"] == "ok",
    )


# -- the tables ------------------------------------------------------------------------------------


def write_table(rows: Iterable[Mapping[str, Any]], path: Path) -> None:
    """Write rows as CSV, six significant digits a number."""
    rows = list(rows)
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: f"{v:.6g}" if isinstance(v, float) else v for k, v in row.items()})


def _flat(row: Row) -> dict[str, Any]:
    def ion(name: str, which: str) -> Any:  # noqa: ANN401 - a record's cell
        return (row.get(name) or {}).get(which)

    law, peclet = row.get("law") or {}, row.get("peclet") or {}
    crosswind = row.get("crosswind") or {}
    steps = row.get("step_seconds") or []
    kept = ("setup", "case", "concentration_M", "mesh", "model", "mode", "bias_V")
    solved = ("warm_start", "elements", "iterations", "newton_seconds", "forced_steps")
    measured = ("current_A", "transport_number", "eof_m3_s", "velocity_l2")
    return {
        **{name: row.get(name) for name in (*kept, "wall_charge_C_m2", "status", *solved)},
        "median_step_s": statistics.median(steps[1:]) if len(steps) > 1 else None,
        **{name: row.get(name) for name in measured},
        **{f"reaction current A {each}": ion("reaction_currents_A", each) for each in IONS},
        **{f"spread {each}": ion("spread", each) for each in IONS},
        **{f"wall concentration M {each}": ion("wall_concentration_M", each) for each in IONS},
        "near_wall_current_share": row.get("near_wall_current_share"),
        "route_disagreement": row.get("route_disagreement"),
        "least_wall_distance_nm": (row.get("wall_distance") or {}).get("minimum_nm"),
        "largest_cell_peclet": peclet.get("maximum"),
        "least_friction": law.get("least_friction"),
        "least_eigenvalue": law.get("least_eigenvalue"),
        **{f"crosswind active {each}": (crosswind.get(each) or {}).get("active") for each in IONS},
        **{f"crosswind stray {each}": (crosswind.get(each) or {}).get("stray") for each in IONS},
        "manifest": row.get("manifest"),
        "error": row.get("error"),
    }


def _shift(scores: Scores) -> list[dict[str, Any]]:
    rows = []
    for salt in SALTS_M:
        for bias in (-0.15, -0.05, 0.05, 0.15):
            v1 = scores.at(_k1(salt, "working", "A"), bias)
            for model in ("A", "C+", "S"):
                one = scores.at(_k1(salt, "working", model), bias)
                counter, reference = (row["wall_concentration_M"][CATION] for row in (one, v1))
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
                        "near_wall_current_share": one["near_wall_current_share"],
                    }
                )
    return rows


def _k3(scores: Scores) -> list[dict[str, Any]]:
    v1 = _reversal(scores, "A")
    rows = []
    for model in ("A", "C+", "S"):
        rest = scores.at(f"k3-1M-working-{model.replace('+', 'plus')}-none", 0.0)
        found = _reversal(scores, model)
        base = scores.at("k3-1M-working-A-none", 0.0)
        rows.append(
            {
                "model": model,
                "reversal_bias_mV": 1000.0 * found["bias_V"],
                "salt_flux_mol_s": salt_flux_mol_s(found),
                "salt_flux_shift_%": 100.0 * (salt_flux_mol_s(found) / salt_flux_mol_s(v1) - 1.0),
                "salt_flux_at_zero_bias_mol_s": salt_flux_mol_s(rest),
                "salt_flux_at_zero_bias_shift_%": 100.0
                * (salt_flux_mol_s(rest) / salt_flux_mol_s(base) - 1.0),
                "current_at_zero_bias_nA": 1e9 * sum(rest["reaction_currents_A"].values()),
            }
        )
    return rows


def _modes(scores: Scores, models: Sequence[str]) -> list[dict[str, Any]]:
    # The bias of the current and of the transport number in T1, with their observed rates.
    rows = []
    for model in models:
        for mode in ("sl", "slcw"):
            before: dict[str, float] | None = None
            for wall in WALLS_NM:
                stabilised, plain = (
                    scores.at(_p(wall, P_CHARGE_C_M2, model, each), 0.05) for each in (mode, "none")
                )
                apart = {
                    "current": abs(stabilised["current_A"] / plain["current_A"] - 1.0),
                    "transport": abs(stabilised["transport_number"] - plain["transport_number"]),
                }
                rates = {
                    name: math.log2(before[name] / value) if before else None
                    for name, value in apart.items()
                }
                rows.append(
                    {
                        "model": model,
                        "mode": mode,
                        "wall_h_nm": wall,
                        "current_none_nA": 1e9 * plain["current_A"],
                        "bias_of_current_%": 100.0 * apart["current"],
                        "uncertainty_%": 100.0
                        * bias_of_current(scores, wall, model, mode).uncertainty,
                        "route_disagreement_none": plain["route_disagreement"],
                        "route_disagreement": stabilised["route_disagreement"],
                        "rate_current": rates["current"],
                        "bias_of_transport_number": apart["transport"],
                        "rate_transport_number": rates["transport"],
                    }
                )
                before = apart
    return rows


def _rescue(
    scores: Scores, models: Sequence[str], pinned: tuple[float, float] | None
) -> list[dict[str, Any]]:
    if pinned is None:
        return []
    wall, charge = pinned
    rows = []
    for model in models:
        for mode in ("none", "sl", "slcw"):
            path = [row for row in scores.rows if row["setup"] == _p(wall, charge, model, mode)]
            if not path:
                continue
            last = path[-1]
            rows.append(
                {
                    "model": model,
                    "mode": mode,
                    "status": last["status"],
                    "last_wall_charge_C_m2": last["wall_charge_C_m2"],
                    "last_bias_mV": 1000.0 * last["bias_V"],
                    "iterations": sum(row.get("iterations", 0) for row in path),
                    "largest_cell_peclet": (last.get("peclet") or {}).get("maximum"),
                    "current_A": last.get("current_A"),
                    "error": last.get("error", "")[:160],
                }
            )
    return rows


def _rest_modes(scores: Scores, models: Sequence[str]) -> list[dict[str, Any]]:
    rows = []
    for salt in SALTS_M:
        for mesh in ("working", "level3", "level4"):
            for model in models:
                for mode in ("none", "sl", "slcw"):
                    try:
                        one = scores.at(_k1(salt, mesh, model, mode), 0.0)
                    except MissingRecordError as problem:
                        log.info("%s", problem)
                        continue
                    rows.append(
                        {
                            "concentration_M": salt,
                            "mesh": mesh,
                            "model": model,
                            "mode": mode,
                            **{f"spread {ion}": one["spread"][ion] for ion in IONS},
                            "rest_norm": one["velocity_l2"],
                        }
                    )
    return rows


def _own_distance(scores: Scores) -> list[dict[str, Any]]:
    # A on P with the ruled exact wall distance, against the unpatched program's own field.
    rows = []
    for wall in WALLS_NM[1:]:
        ruled = scores.at(_p(wall, P_CHARGE_C_M2, "A", "none"), 0.05)
        name = _p(wall, P_CHARGE_C_M2, "A", "none").replace("p-0.5M", "p-own-0.5M", 1)
        own = scores.at(name, 0.05)
        rows.append(
            {
                "wall_h_nm": wall,
                "current_exact_distance_A": ruled["current_A"],
                "current_program_field_A": own["current_A"],
                "current_shift_%": 100.0 * (ruled["current_A"] / own["current_A"] - 1.0),
                "transport_number_shift": ruled["transport_number"] - own["transport_number"],
                "least_distance_exact_nm": ruled["wall_distance"]["minimum_nm"],
                "least_distance_program_nm": own["wall_distance"]["minimum_nm"],
            }
        )
    return rows


def _timing(timed: Scores) -> list[dict[str, Any]]:
    rows = []
    for where, name in TIMED:
        for mode in ("none", "slcw"):
            v1 = step_seconds(timed.path(name("A", mode)))
            for model in ("A", "C+", "S", "M"):
                try:
                    path = timed.path(name(model, mode))
                except MissingRecordError:
                    continue
                seconds = step_seconds(path)
                rows.append(
                    {
                        "where": where,
                        "mode": mode,
                        "model": model,
                        "median_step_s": seconds,
                        "over_A": seconds / v1,
                        "steps": sum(len(row["step_seconds"]) - 1 for row in path),
                    }
                )
    return rows


def main() -> None:
    """Read every record under ``--work`` and write the tables and the marks to ``results/``."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--timed", type=Path, required=True)
    given = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    pinned = pinned_configuration(given.work)
    scores = Scores(read_points(given.work / "records"))
    timed = Scores(read_points(given.timed / "records"))
    RESULTS.mkdir(exist_ok=True)
    write_table((_flat(row) for row in (*scores.rows, *timed.rows)), RESULTS / "runs.csv")
    for score in (_r1, _r2, _r3, _n1):
        score(scores)
    _t1(scores, "S")
    _t2(scores, "S", pinned)
    _containment(scores, "S", pinned)
    _t4(timed, "S")
    scores.marks += timed.marks
    write_table(scores.marks, RESULTS / "marks.csv")
    _expectations(scores, pinned)
    write_table(scores.expectations, RESULTS / "expectations.csv")
    models = ("A", "C+", "S")
    write_table(_shift(scores), RESULTS / "shift.csv")
    write_table(_k3(scores), RESULTS / "k3.csv")
    write_table(_modes(scores, models), RESULTS / "modes.csv")
    write_table(_rescue(scores, models, pinned), RESULTS / "rescue.csv")
    write_table(_rest_modes(scores, models), RESULTS / "rest-modes.csv")
    write_table(_own_distance(scores), RESULTS / "own-distance.csv")
    write_table(_timing(timed), RESULTS / "timing.csv")
    for name in dict.fromkeys(row["mark"] for row in scores.marks):
        rows = [row for row in scores.marks if row["mark"] == name]
        log.info("%s %s", name, "holds" if all(row["passes"] for row in rows) else "FAILS")
        for row in rows:
            passed = "ok" if row["passes"] else "FAIL"
            log.info(
                "  %-5s %-34s %-60s %.4g (bound %.4g)",
                passed,
                row["where"],
                row["measure"],
                row["value"],
                row["bound"],
            )
    for row in scores.expectations:
        log.info("%-5s %s, %s: %s", row["held"], row["expectation"], row["where"], row["value"])


if __name__ == "__main__":
    main()
