"""The questions the independent check of Spike 2 raised, answered from the stored tables.

Written after the reference was scored, so nothing here carries a verdict. It solves nothing in
2D and changes no model, mark or stored result. Run from the repository's root::

    uv run python <folder>/after_check.py    # to results/after-check.txt
"""

from __future__ import annotations

import logging
import math
from collections.abc import Sequence
from dataclasses import replace

import numpy as np
import rom
import score
from numpy.typing import NDArray

log = logging.getLogger("after_check")

Array = NDArray[np.float64]
KEYS = ("concentration_M", "radius_nm", "thickness_nm", "wall_charge_C_m2")
SELECTIVE = 0.98  # the least t+ at which a pore is taken to pass one ion alone


def conductivities(concentration_M: Array) -> tuple[Array, Array]:
    """Return each ion's bulk conductivity in S/m, as V2 and V3 take it."""
    found = {c: rom.V3.bulk(c).conductivity(1e3 * c) for c in rom.CONCENTRATIONS_M}
    return (
        np.array([found[c][0] for c in concentration_M]),
        np.array([found[c][1] for c in concentration_M]),
    )


def total_series(table: score.Table) -> score.Table:
    """Return the table with V3's ``G`` from one series for the total current.

    ``G = [L/g + 1/(2 R kappa)]^-1`` with ``g`` and ``kappa`` summed over the ions, the series
    the brief gives the lumen's field. V3's transport number and flow are kept.
    """
    found = []
    for design in rom.designs():
        bulk = rom.V3.bulk(design.concentration_M)
        section = rom.lumen(design, bulk, rom.solve_profile(design, bulk), rom.V3)
        in_lumen = design.thickness / (section.cation + section.anion)
        mouths = 1.0 / (2.0 * design.radius * sum(bulk.conductivity(design.concentration)))
        found.append(1.0 / (in_lumen + mouths))
    conductance = np.array(found)
    bulk_only = table.models["V0"]["G"]
    mine = {**table.models["V3"], "G": conductance, "G/V0": conductance / bulk_only}
    return replace(table, models={**table.models, "V3": mine})


def ranges(table: score.Table) -> dict[str, NDArray[np.bool_]]:
    """Return the brief's two ranges."""
    return {
        "the whole set": np.ones_like(table.feasible),
        "1 nm and above": table.radius_nm >= 1.0,
    }


def marks_of(table: score.Table, title: str) -> list[str]:
    """Return V3's place in the table on both ranges, as ``score.py`` marks it."""
    lines = [title]
    for name, within in ranges(table).items():
        found = score.marks(table, "V3", within, 0.0)
        shown = "; ".join(f"{mark} {found.numbers[mark]}" for mark in ("M1", "M2", "M4", "M5"))
        failed = [mark for mark in ("M1", "M2", "M4", "M5") if not found.passed[mark]]
        lines.append(f"  {name}: {shown}; misses {', '.join(failed) or 'none'}")
    return lines


def errors_of(table: score.Table, title: str) -> list[str]:
    """Return the median and the extremes of ``ln(G/reference)`` at each concentration."""
    error = np.log(table.models["V3"]["G"] / table.reference["G"])
    lines = [f"{title}: ln(G/reference), median [least, greatest]"]
    ratio, most = np.exp(error), int(np.argmax(error))
    corner = (table.concentration_M == 0.01) & (table.radius_nm == 5.0)
    corner &= table.charge_C_m2 == -0.1
    lines += [
        f"  over the set: median of the magnitude {np.median(np.abs(error)):.3f}, "
        f"{np.mean(error > 0.0):.0%} of designs too high",
        "  G/reference at 0.01 M, R 5, -0.1 C/m2 and L of 4, 6, 12: "
        + ", ".join(f"{value:.2f}" for value in ratio[corner]),
        f"  the greatest, {ratio[most]:.2f}, at {table.concentration_M[most]:g} M, "
        f"R {table.radius_nm[most]:g}, L {table.thickness_nm[most]:g}, "
        f"{table.charge_C_m2[most]:g} C/m2",
    ]
    for c in rom.CONCENTRATIONS_M:
        for label, here in (
            ("every charge", table.concentration_M == c),
            ("-0.1 C/m2", (table.concentration_M == c) & (table.charge_C_m2 == -0.1)),
        ):
            e = error[here]
            lines.append(
                f"  {c:5g} M, {label:<12} {np.median(e):+.3f} [{e.min():+.3f}, {e.max():+.3f}]"
            )
    return lines


def mouths_of(table: score.Table) -> list[str]:
    """Return the reference's mouths over the two candidate terms, by charge."""
    kappa_cation, kappa_anion = conductivities(table.concentration_M)
    lines = [
        "The reference's mouths, the intercept of 1/G through 6 and 12 nm,",
        "over 1/(2R kappa) with kappa of both ions, and [over 1/(2R kappa+)] of Na+ alone;",
        f"* where t+ is {SELECTIVE} or more at all three thicknesses",
    ]
    single: list[tuple[float, float]] = []
    for charge in (-0.1, -0.03, 0.0):
        lines.append(f"  {charge:g} C/m2, R of " + ", ".join(f"{r:g}" for r in rom.RADII_NM))
        for c in rom.CONCENTRATIONS_M:
            shown = []
            for radius in rom.RADII_NM:
                here = (table.concentration_M == c) & (table.radius_nm == radius)
                here &= table.charge_C_m2 == charge
                resistance = 1.0 / table.reference["G"][here]
                at = dict(zip(table.thickness_nm[here], resistance, strict=True))
                mouths = at[6.0] - 6.0 * (at[12.0] - at[6.0]) / 6.0
                both = mouths * 2e-9 * radius * float((kappa_cation + kappa_anion)[here][0])
                alone = mouths * 2e-9 * radius * float(kappa_cation[here][0])
                selective = table.reference["t+"][here].min() >= SELECTIVE
                if selective:
                    single.append((both, alone))
                shown.append(f"{both:4.2f} [{alone:4.2f}]{'*' if selective else ' '}")
            lines.append(f"  {c:5g} M  " + "  ".join(shown))
    both_, alone_ = np.array(single).T
    lines.append(
        f"  over the {both_.size} selective cases: {both_.min():.2f} to {both_.max():.2f}, median "
        f"{np.median(both_):.2f}; [{alone_.min():.2f} to {alone_.max():.2f}, median "
        f"{np.median(alone_):.2f}]"
    )
    return lines


def _beyond(
    g: Array, t: Array, kappa: tuple[Array, Array], reservoir_nm: Array, *, by_ion: bool
) -> tuple[Array, Array]:
    # Adds 1/(pi kappa R_res), what two half-spaces hold beyond R_res, to each ion's resistance
    # or to the total's; returns G and t+ then.
    more = 1e9 / (math.pi * reservoir_nm)
    if not by_ion:
        return 1.0 / (1.0 / g + more / (kappa[0] + kappa[1])), t
    cation = 1.0 / (1.0 / (g * t) + more / kappa[0])
    anion = 1.0 / (1.0 / (g * (1.0 - t)) + more / kappa[1])
    return cation + anion, cation / (cation + anion)


def reservoir_of(table: score.Table) -> list[str]:
    """Return the test of the reservoir's estimate on the pilot, and its count over the set."""
    rows = score._read(score.RESULTS / "reference.csv")
    solved: dict[tuple[float, ...], dict[float, dict[str, str]]] = {}
    for row in rows:
        if row["phase"] == "refined" and float(row["size_scale"]) == 1.0:
            key = tuple(float(row[name]) for name in KEYS)
            solved.setdefault(key, {})[float(row["reservoir_nm"])] = row
    pairs = [(key, *(found[r] for r in sorted(found))) for key, found in solved.items()]
    pairs = [pair for pair in pairs if len(pair) == 3]
    g, t, near, moved = np.array(
        [
            (
                float(one["conductance_S"]),
                float(one["transport_number"]),
                float(one["reservoir_nm"]),
                float(two["conductance_S"]) / float(one["conductance_S"]) - 1.0,
            )
            for _, one, two in pairs
        ]
    ).T
    kappa = conductivities(np.array([key[0] for key, _, _ in pairs]))
    # Doubling removes half of what lies beyond, hence twice the radius in the estimate.
    lines = ["What a doubled reservoir moves G by, over the refined pilot's sweeps"]
    selective = t >= SELECTIVE
    for label, by_ion in (("ion by ion", True), ("the total", False)):
        guess = _beyond(g, t, kappa, 2.0 * near, by_ion=by_ion)[0] / g - 1.0
        ratio = moved[selective] / guess[selective]
        lines.append(
            f"  {label:<10}: rms error {100 * np.sqrt(np.mean((moved - guess) ** 2)):.3f} % of G "
            f"over {g.size} solves; measured/estimated at t+ of {SELECTIVE} or more: median "
            f"{np.median(ratio):.2f}, {ratio.min():.2f} to {ratio.max():.2f} ({ratio.size} solves)"
        )

    reservoir = {
        tuple(float(row[name]) for name in KEYS): float(row["reservoir_nm"])
        for row in rows
        if row["phase"] == "factorial"
    }
    designs = list(
        zip(
            table.concentration_M,
            table.radius_nm,
            table.thickness_nm,
            table.charge_C_m2,
            strict=True,
        )
    )
    far = np.array([reservoir[tuple(map(float, design))] for design in designs])
    kappa = conductivities(table.concentration_M)
    g, t = table.reference["G"], table.reference["t+"]
    lines.append("The same estimate, ion by ion, over the 450 designs")
    for label, radius in (("doubled reservoir", 2.0 * far), ("infinite reservoir", far)):
        change = _beyond(g, t, kappa, radius, by_ion=True)[0] / g - 1.0
        worst = int(np.argmin(change))
        c, r, thick, charge = designs[worst]
        beyond = change < -0.01
        lines.append(
            f"  {label:<18}: {int(beyond.sum())} designs beyond 1 %, "
            f"worst {100 * change[worst]:.2f} % at {c:g} M, R {r:g}, L {thick:g}, {charge:g} C/m2; "
            f"those beyond: c0 of "
            f"{sorted({float(x) for x in table.concentration_M[beyond]})} M, sigma of "
            f"{sorted({float(x) for x in table.charge_C_m2[beyond]})} C/m2"
        )
    spot = designs.index((0.01, 2.0, 12.0, -0.1))
    change = _beyond(g, t, kappa, 2.0 * far, by_ion=True)[0] / g - 1.0
    lines.append(f"  at 0.01 M, R 2, L 12, -0.1 C/m2, doubled: {100 * change[spot]:.2f} %")
    infinite, number = _beyond(g, t, kappa, far, by_ion=True)
    reference = {
        **table.reference,
        "G": infinite,
        "G/V0": infinite / table.models["V0"]["G"],
        "t+": number,
    }
    lines += marks_of(replace(table, reference=reference), "V3, every design so corrected")
    return lines


def admission_of(table: score.Table) -> list[str]:
    """Return V3's fourth objective with the admission read on ``G``/V0."""
    models = {name: {**found, "G": found["G/V0"]} for name, found in table.models.items()}
    other = replace(
        table, models=models, reference={**table.reference, "G": table.reference["G/V0"]}
    )
    lines = ["The fourth objective, admitting on G/V0 instead of G: mean recall, largest regret"]
    for name, within in ranges(table).items():
        shown = []
        for model in score.VARIANTS:
            found = score.filtered(other, model, "t+", True, within)
            recall = float(np.mean([outcome.recall for outcome in found]))
            shown.append(f"{model} {recall:.2f}, {max(o.regret for o in found):.3f}")
        lines.append(f"  {name}: {'; '.join(shown)}")
    return lines


def write(lines: Sequence[str]) -> None:
    """Print the lines and write them to the results."""
    (score.RESULTS / "after-check.txt").write_text(
        "\n".join(line.rstrip() for line in lines) + "\n", encoding="utf-8"
    )
    for line in lines:
        log.info(line)


def main() -> None:
    """Answer every question and write ``results/after-check.txt``."""
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    table = score.load()
    total = total_series(table)
    write(
        [
            "Written after the reference was scored: nothing below carries a verdict.",
            "",
            *marks_of(table, "V3 as scored"),
            *marks_of(total, "V3 with one series for the total current (outside the brief)"),
            "",
            *errors_of(table, "V3 as scored"),
            *errors_of(total, "One series for the total current"),
            "",
            *mouths_of(table),
            "",
            *reservoir_of(table),
            "",
            *admission_of(table),
        ]
    )


if __name__ == "__main__":
    main()
