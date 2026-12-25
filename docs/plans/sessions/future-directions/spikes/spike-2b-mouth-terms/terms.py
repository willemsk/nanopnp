"""The two mouth terms of Spike 2b, W1 and W2, on the lumen of Spike 2's V3.

V3 is Spike 2's ``spike2/rom.py``, unchanged, and nothing is fitted. Run from the repository's
root::

    uv run python <folder>/terms.py check      # the brief's five checks, to results/checks.txt
    uv run python <folder>/terms.py evaluate   # the new design set, to results/rom.csv
"""

from __future__ import annotations

import argparse
import csv
import importlib.util
import logging
import math
import re
import shutil
import subprocess
import sys
import tempfile
import time
from collections.abc import Callable, Iterable
from dataclasses import dataclass, replace
from pathlib import Path
from types import ModuleType

import designs
import numpy as np
import rom

log = logging.getLogger("terms")

NAMES = ("V3", "W1", "W2")
INTERVALS = 4000  # of t = R/rho, the brief's trapezium rule
SPIKE2_COMMIT = "9e12d25"
SPIKE2_FOLDER = "docs/plans/sessions/future-directions/spikes/spike-2-1d-rom"

Pair = tuple[float, float]


@dataclass(frozen=True)
class Lumen:
    """V3's lumen in parts at unit axial field, in SI units, ions in the order Na+, Cl-.

    Parameters
    ----------
    migration, advection
        Each ion's migration conductance per length ``m_i``, and the charge ``a_i`` it carries in
        the flow, so that V3's ``g`` is ``m + a`` for the cation and ``m - a`` for the anion.
    flow
        The flow at unit field, ``q1``.
    enrichment
        The section's mean of each concentration over the bulk's.
    """

    migration: Pair
    advection: Pair
    flow: float
    enrichment: Pair
    bulk_conductivity: Pair
    screening_length: float


def lumen(design: rom.Design) -> Lumen:
    """Return V3's section integrals in parts, from V3's own code."""
    bulk = rom.V3.bulk(design.concentration_M)
    profile = rom.solve_profile(design, bulk, rom.V3.intervals)
    moving = rom.lumen(design, bulk, profile, rom.V3)
    # rom.lumen reads the potential for the flow alone, so a flat one leaves the migration.
    flat = replace(profile, potential=np.zeros_like(profile.potential))
    still = rom.lumen(design, bulk, flat, rom.V3)
    section = float(np.sum(profile.weight))
    return Lumen(
        migration=(still.cation, still.anion),
        advection=(moving.cation - still.cation, still.anion - moving.anion),
        flow=moving.flow_per_field,
        enrichment=(
            float(np.sum(profile.weight * profile.cation)) / section / design.concentration,
            float(np.sum(profile.weight * profile.anion)) / section / design.concentration,
        ),
        bulk_conductivity=bulk.conductivity(design.concentration),
        screening_length=1.0 / math.sqrt(bulk.screening * design.concentration),
    )


def mouth_factor(
    enrichment: float, radius: float, screening_length: float, intervals: int = INTERVALS
) -> float:
    """Return ``f``, the resistance of an ion's two mouths over that of uncharged ones.

    ``f = R int_R^inf exp(-psi) rho^-2 d rho`` is ``int_0^1 exp(-psi) dt`` in ``t = R/rho``, with
    ``psi = ln(enrichment)/2 t exp(-(R/t - R)/lambda)``, which vanishes at ``t = 0``.
    """
    t = np.arange(1, intervals + 1) / intervals
    cloud = 0.5 * math.log(enrichment) * t * np.exp(-(radius / screening_length) * (1.0 / t - 1.0))
    values = np.exp(-cloud)
    return float((0.5 + np.sum(values[:-1]) + 0.5 * values[-1]) / intervals)


def field_per_volt(parts: Lumen, length: float, radius: float) -> tuple[float, float]:
    """Return the field that drives the flow per volt applied, ``e``, and the lumen's share."""
    per_length = sum(parts.migration) + parts.advection[0] - parts.advection[1]
    in_lumen = length / per_length
    share = in_lumen / (in_lumen + 1.0 / (2.0 * radius * sum(parts.bulk_conductivity)))
    hydrodynamic = 1.0 / (1.0 + 3.0 * math.pi * radius / (8.0 * length))
    return share * hydrodynamic / length, share


def total_series(parts: Lumen, length: float, radius: float) -> float:
    """Return W1's conductance, one series for the total current."""
    per_length = sum(parts.migration) + parts.advection[0] - parts.advection[1]
    mouths = 1.0 / (2.0 * radius * sum(parts.bulk_conductivity))
    return 1.0 / (length / per_length + mouths)


def ion_currents(
    parts: Lumen, length: float, radius: float, concentration: float, factors: Pair
) -> Pair:
    """Return W2's two currents per volt applied, the mouths scaled by ``factors``."""
    field, _ = field_per_volt(parts, length, radius)
    salt = rom.FARADAY * concentration * parts.flow * field  # what the flow carries of bulk salt
    found = []
    for sign, migration, advection, kappa, factor in zip(
        (1.0, -1.0),
        parts.migration,
        parts.advection,
        parts.bulk_conductivity,
        factors,
        strict=True,
    ):
        in_lumen = length / migration
        mouths = factor / (2.0 * radius * kappa)
        drops = 1.0 + sign * (advection * field * in_lumen + salt * mouths)
        found.append(drops / (in_lumen + mouths))
    return found[0], found[1]


def evaluate(name: str, design: rom.Design) -> rom.Prediction:
    """Return one model's observables for one design at +50 mV; all three share V3's flow."""
    if name == "V3":
        return rom.evaluate(rom.V3, design)
    length, radius = design.thickness, design.radius
    parts = lumen(design)
    field, share = field_per_volt(parts, length, radius)
    flow = parts.flow * field * rom.BIAS_V
    if name == "W1":
        return rom.Prediction(
            conductance_S=total_series(parts, length, radius),
            transport_number=_two_series(parts, length, radius),
            eof_m3_s=flow,
            lumen_share=share,
        )
    factors = tuple(mouth_factor(x, radius, parts.screening_length) for x in parts.enrichment)
    cation, anion = ion_currents(
        parts, length, radius, design.concentration, (factors[0], factors[1])
    )
    return rom.Prediction(
        conductance_S=cation + anion,
        transport_number=cation / (cation + anion),
        eof_m3_s=flow,
        lumen_share=share,
    )


def _two_series(parts: Lumen, length: float, radius: float) -> float:
    # V3's transport number, each ion's whole conductance in series with that ion's own mouths.
    signed = (parts.migration[0] + parts.advection[0], parts.migration[1] - parts.advection[1])
    cation, anion = (
        g / (length + g / (2.0 * radius * kappa))
        for g, kappa in zip(signed, parts.bulk_conductivity, strict=True)
    )
    return cation / (cation + anion)


def seconds_per_evaluation(name: str, sample: Iterable[rom.Design], repeats: int = 5) -> float:
    """Return the median time of one evaluation on one thread, each design's best of ``repeats``."""
    times = []
    for design in sample:
        best = math.inf
        for _ in range(repeats):
            started = time.perf_counter()
            evaluate(name, design)
            best = min(best, time.perf_counter() - started)
        times.append(best)
    return float(np.median(times))


# --- the brief's checks -----------------------------------------------------------------------


def _line(number: str, name: str, worst: float, limit: float) -> str:
    verdict = "pass" if worst <= limit else "FAIL"
    return f"{verdict}  {number:<4} {name:<78} {worst:9.2e} (limit {limit:g})"


def check_spike2() -> list[str]:
    """Return check 1: ``rom.py`` is Spike 2's, and its checks print Spike 2's lines."""

    def git(*words: str) -> str:
        done = subprocess.run(
            ["git", *words], cwd=designs.HERE, capture_output=True, text=True, check=True
        )
        return done.stdout.strip()

    lines = []
    files = ("rom.py", "score.py", "reference.py")
    stored = ("results/reference.csv", "results/rom.csv", "results/rom-checks.txt")
    for name in (*files, *stored):
        theirs = git("rev-parse", f"{SPIKE2_COMMIT}:{SPIKE2_FOLDER}/{name}")
        mine = git("hash-object", "--no-filters", str(designs.SPIKE2 / name))
        lines.append(_line("1", f"spike2/{name} is the blob {theirs[:12]}", theirs != mine, 0))
    with tempfile.TemporaryDirectory() as scratch:
        copy = Path(scratch) / "spike2"
        shutil.copytree(designs.SPIKE2, copy, ignore=shutil.ignore_patterns("__pycache__"))
        subprocess.run([sys.executable, str(copy / "rom.py"), "check"], check=True, cwd=scratch)
        printed = (copy / "results" / "rom-checks.txt").read_text(encoding="utf-8").splitlines()
    expected = (designs.SPIKE2 / "results" / "rom-checks.txt").read_text("utf-8").splitlines()
    kept = [
        [text for text in block if not text.startswith("info")] for block in (printed, expected)
    ]
    unlike = sum(a != b for a, b in zip(*kept, strict=True))
    lines.append(
        _line("1", f"rom.py's own {len(kept[1])} checks: lines unlike Spike 2's", unlike, 0)
    )
    lines += [
        f"note  1    here:    {a}\nnote  1    Spike 2: {b}"
        for a, b in zip(*kept, strict=True)
        if a != b
    ]
    return lines


def check_uncharged() -> list[str]:
    """Return check 2: at zero wall charge both terms return V3."""
    lines = []
    for title, chosen in (("factorial", designs.factorial()), ("block", designs.block())):
        uncharged = [design for design in chosen if design.charge_C_m2 == 0.0]
        found = [{name: evaluate(name, design) for name in NAMES} for design in uncharged]
        for name in ("W1", "W2"):
            departure = max(abs(f[name].conductance_S / f["V3"].conductance_S - 1) for f in found)
            text = f"zero charge, {len(found)} designs of the {title}: G of {name} over V3's"
            lines.append(_line("2", text, departure, 1e-9))
        departure = max(abs(f["W2"].transport_number - f["V3"].transport_number) for f in found)
        text = f"zero charge, {len(found)} designs of the {title}: t+ of W2 less V3's"
        lines.append(_line("2", text, departure, 1e-9))
    return lines


def check_bulk_salt() -> list[str]:
    """Return check 3: a flow of bulk salt adds to each ion and nothing to the current."""
    lines = []
    everything = [*designs.factorial(), *designs.block()]
    for scale in (0.3, -2.0, 40.0):
        worst = 0.0
        for design in everything:
            length, radius, c0 = design.thickness, design.radius, design.concentration
            whole = lumen(design)
            # An arbitrary flow, in units of the section times the cation's bulk mobility.
            mobility = whole.bulk_conductivity[0] / (rom.FARADAY * c0)
            flow = scale * math.pi * radius**2 * mobility
            carried = rom.FARADAY * c0 * flow
            parts = replace(whole, advection=(carried, carried), flow=flow)
            field, _ = field_per_volt(parts, length, radius)
            currents = ion_currents(parts, length, radius, c0, (1.0, 1.0))
            for sign, current, migration, kappa in zip(
                (1.0, -1.0), currents, parts.migration, parts.bulk_conductivity, strict=True
            ):
                series = 1.0 / (length / migration + 1.0 / (2.0 * radius * kappa))
                size = abs(series) + abs(carried * field)
                worst = max(worst, abs(current - series - sign * carried * field) / size)
        text = f"bulk salt's flow, q1 of {scale:g} pi R^2 mu+: each ion, {len(everything)} designs"
        lines.append(_line("3", text, worst, 1e-12))
    return lines


def check_mouth_factor() -> list[str]:
    """Return check 4: the mouth factor at three points, and its quadrature."""
    lines = [_line("4", "f at an enrichment of 1", abs(mouth_factor(1.0, 1e-9, 3e-9) - 1.0), 1e-5)]
    for enrichment, expected in ((100.0, 0.506228), (0.01, 3.266831)):
        found = mouth_factor(enrichment, 1e-9, 3e-9)
        text = f"f at an enrichment of {enrichment:g}: {found:.6f} against {expected}"
        lines.append(_line("4", text, abs(found - expected), 1e-5))
    worst, everything = 0.0, [*designs.factorial(), *designs.block()]
    for design in everything:
        parts = lumen(design)
        for enrichment in parts.enrichment:
            given = (enrichment, design.radius, parts.screening_length)
            worst = max(worst, abs(mouth_factor(*given) - mouth_factor(*given, 2 * INTERVALS)))
    text = f"f with the intervals doubled, both ions of {len(everything)} designs"
    lines.append(_line("4", text, worst, 1e-4))
    return lines


def _spike2_score() -> ModuleType:
    # Under its own name, because this folder has a score.py too.
    spec = importlib.util.spec_from_file_location("spike2_score", designs.SPIKE2 / "score.py")
    if spec is None or spec.loader is None:
        raise ImportError("spike2/score.py cannot be read.")
    module = importlib.util.module_from_spec(spec)
    sys.modules["spike2_score"] = module
    spec.loader.exec_module(module)
    return module


def development_lines() -> list[str]:
    """Return what development.md prints, from this file's models and Spike 2's scorer."""
    score = _spike2_score()
    table = score.load()
    old = rom.designs()
    ranges = {"the whole set": np.ones_like(table.feasible), "1 nm and above": table.radius_nm >= 1}
    lines = []
    for name in ("W1", "W2"):
        found = [evaluate(name, design) for design in old]
        g = np.array([prediction.conductance_S for prediction in found])
        t = np.array([prediction.transport_number for prediction in found])
        # The scorer knows V3 alone, so the term takes its place, with V3's flow.
        mine = {**table.models["V3"], "G": g, "G/V0": score._tidy(g / table.models["V0"]["G"])}
        placed = replace(table, models={**table.models, "V3": {**mine, "t+": score._tidy(t)}})
        for title, within in ranges.items():
            shown = score.marks(placed, "V3", within, 0.0).numbers
            lines.append(
                f"{name} {title}: " + ", ".join(f"{m} {shown[m]}" for m in ("M1", "M2", "M4", "M5"))
            )
        error = np.log(g / table.reference["G"])
        off = np.abs(t - table.reference["t+"])
        lines.append(
            f"{name} ln(G/reference): median magnitude {np.median(np.abs(error)):.3f}, "
            f"95th percentile {np.percentile(np.abs(error), 95):.3f}, least {error.min():+.3f}, "
            f"greatest {error.max():+.3f}, too high {np.mean(error > 0):.0%}; "
            f"t+ error, 95th percentile {np.percentile(off, 95):.3f}"
        )
    return lines


def _numbers(text: str) -> list[float]:
    # Every value printed: not the digits of a name, a radius or a percentile's order.
    text = re.sub(r"\b[MW]\d|t\+|1 nm|95th", " ", text)
    return [float(found) for found in re.findall(r"[-+]?\d+(?:\.\d+)?", text)]


def check_development() -> list[str]:
    """Return check 5: development.md's numbers on Spike 2's designs, each to 0.002."""
    text = (designs.HERE / "development.md").read_text(encoding="utf-8")
    printed = re.search(r"```text\n(.*?)```", text, re.S)
    if printed is None:
        raise ValueError("development.md holds no printed output.")
    lines = development_lines()
    expected, found = _numbers(printed.group(1)), _numbers("\n".join(lines))
    worst = max(abs(a - b) for a, b in zip(expected, found, strict=True))
    checked = [_line("5", f"development.md's {len(expected)} printed numbers", worst, 0.002)]
    uncharged = [design for design in rom.designs() if design.charge_C_m2 == 0.0]
    departure = max(
        abs(evaluate(name, d).conductance_S / evaluate("V3", d).conductance_S - 1.0)
        for d in uncharged
        for name in ("W1", "W2")
    )
    title = f"G over V3's on Spike 2's {len(uncharged)} uncharged designs"
    return [*checked, _line("5", title, departure, 0.002), *(f"note  5    {x}" for x in lines)]


CHECKS: tuple[Callable[[], list[str]], ...] = (
    check_spike2,
    check_uncharged,
    check_bulk_salt,
    check_mouth_factor,
    check_development,
)


# --- the design set ---------------------------------------------------------------------------


def write_designs(path: Path) -> None:
    """Evaluate every model on the factorial and the block, one row per design."""
    rows = []
    for title, chosen in (("factorial", designs.factorial()), ("block", designs.block())):
        for design in chosen:
            row: dict[str, object] = {
                "phase": title,
                "concentration_M": design.concentration_M,
                "radius_nm": design.radius_nm,
                "thickness_nm": design.thickness_nm,
                "wall_charge_C_m2": design.charge_C_m2,
            }
            models = {"V0": rom.baseline(design), **{n: evaluate(n, design) for n in NAMES}}
            for name, found in models.items():
                row[f"{name}_G_S"] = found.conductance_S
                row[f"{name}_t_plus"] = found.transport_number
                row[f"{name}_Q_m3_s"] = found.eof_m3_s
                row[f"{name}_lumen_share"] = found.lumen_share
            row["index_G"], row["index_t_plus"], row["index_Q"] = rom.indices(design)
            rows.append(row)
    with path.open("w", encoding="utf-8", newline="") as sink:
        writer = csv.DictWriter(sink, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(
            {k: v if isinstance(v, str) else f"{v:.12g}" for k, v in row.items()} for row in rows
        )
    log.info("wrote %d designs to %s", len(rows), path)


def main() -> None:
    """Run the command named on the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("check", "evaluate"))
    options = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    designs.RESULTS.mkdir(exist_ok=True)
    if options.command == "evaluate":
        write_designs(designs.RESULTS / "rom.csv")
        return
    lines = [line for check in CHECKS for line in check()]
    sample = designs.factorial()[::7]
    lines += [
        f"info       {name}: median time of one evaluation on one thread "
        f"{1e3 * seconds_per_evaluation(name, sample):.2f} ms"
        for name in NAMES
    ]
    (designs.RESULTS / "checks.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    for line in lines:
        log.info(line)


if __name__ == "__main__":
    main()
