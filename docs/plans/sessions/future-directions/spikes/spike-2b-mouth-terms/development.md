# Spike 2b — development of the two mouth terms on Spike 2's designs

**Status:** record of the parent session, 23 December 2026, kept beside the [brief](brief.md) so
that the session can test its own code against the numbers the brief quotes. The script ran once
in a scratch directory beside Spike 2's `rom.py`, `score.py` and `results/` as they stand on
`claude/spike-2-1d-rom` at `9e12d25`, on `nanopnp` at this branch's head. It solves nothing in 2D.
Every number here comes from designs whose reference was already seen, so none carries a verdict.
Planning only, not normative requirements: `SPECIFICATION.md` always governs.

## What it printed

```text
W1 the whole set   M1 0.975 / 0.907 / 0.629   M2 0.996 / 0.996 / 0.993
                   M4 1.00, 0.000; 1.00, 0.000; 1.00, 0.000; 1.00, 0.000
                   M5 +0.201 [+0.158, +0.253]
W1 1 nm and above  M1 0.975 / 0.843 / 0.629   M2 0.997 / 0.996 / 0.993
                   M4 1.00, 0.000; 1.00, 0.000; 1.00, 0.000; 1.00, 0.000
                   M5 +0.238 [+0.177, +0.309]
W1 ln(G/reference): median magnitude 0.112, 95th percentile 0.573, least -0.087,
                   greatest +1.182, too high 98%; t+ error, 95th percentile 0.065
W2 the whole set   M1 0.983 / 0.959 / 0.811   M2 0.995 / 0.996 / 0.993
                   M4 1.00, 0.000; 1.00, 0.000; 1.00, 0.000; 0.84, 0.004
                   M5 +0.209 [+0.164, +0.264]
W2 1 nm and above  M1 0.987 / 0.943 / 0.811   M2 0.996 / 0.996 / 0.993
                   M4 1.00, 0.000; 1.00, 0.000; 1.00, 0.000; 0.80, 0.011
                   M5 +0.250 [+0.188, +0.326]
W2 ln(G/reference): median magnitude 0.043, 95th percentile 0.399, least -0.208,
                   greatest +1.012, too high 88%; t+ error, 95th percentile 0.073
```

M1 reads pooled, median over scored cells and lowest scored cell; M4 reads recall and regret for
each of the four objectives in the brief's order; M5 reads the difference and its interval. The
lines are rewrapped from the script's output, and the numbers are unchanged. Two further values
fix the mouth factor: `spill(ln 100, 1 nm, 3 nm)` is 0.506228 and `spill(ln 0.01, 1 nm, 3 nm)` is
3.266831, and doubling the intervals moves the first by 1.2 × 10⁻⁹. At zero wall charge both
terms return V3's conductance on all 90 uncharged designs, to 4 × 10⁻¹⁶.

## What was tried and left out

Twelve other forms, in six groups, were scored on the same designs before these two were fixed,
and the brief registers none of them. They are listed so that the choice can be judged.

| Form | Why it was left out |
|---|---|
| Ion by ion with the spilled cloud alone, on V3's `g_i` | The lowest cell stays at 0.23: wide pores at 0.1 to 0.3 M rank badly, because each ion's advection is put in series with its own mouths |
| The same in three further forms: the cloud at the lumen's full potential, decaying without the factor `R/ρ`, and both | Each overshoots `G` at narrow pores and low salt, by 1.4 to 3.3 times |
| Bulk salt's advection taken out of each `g_i` and added to the transport number: without the cloud, and with it at the half and at the full potential | It ranks `G` well and gets `t₊` wrong by up to 0.33, since a depleted co-ion cannot carry bulk salt through the lumen |
| Bulk salt's advection credited in the mouths, on V3's `g_i`: without the cloud, and with it at the half and at the full potential | Sound in the mouths and still wrong in the lumen: the lowest cell is 0.30 to 0.45 |
| W2 without the spilled cloud | It meets M1 and predicts `G` at 0.01 M and −0.1 C/m² at 0.40 to 0.63 of the reference |
| W2 with the cloud at the lumen's full potential | It meets every mark on the whole set and is too high for 99 % of designs; the half is the choice with a reason |

## The script

```python
"""Spike 2b, development on Spike 2's seen designs: the two mouth terms on V3's lumen.

Run beside Spike 2's rom.py, score.py and results/ at 9e12d25:
    uv run python terms.py
"""

import math
from dataclasses import replace

import numpy as np
import rom
import score

F = rom.FARADAY


def spill(log_enrichment: float, radius: float, screening_length: float) -> float:
    """Return f = R int_R^inf exp(-psi) rho^-2 d rho, with t = R/rho on 4,000 equal intervals."""
    t = np.linspace(0.0, 1.0, 4001)
    rho = radius / t[1:]
    psi = 0.5 * log_enrichment * t[1:] * np.exp(-(rho - radius) / screening_length)
    return float(np.trapezoid(np.concatenate(([1.0], np.exp(-psi))), t))


def lumen(design: rom.Design) -> dict[str, object]:
    """Return V3's lumen in parts: migration, advection at unit field, flow at unit field."""
    v3 = rom.V3
    bulk = v3.bulk(design.concentration_M)
    p = rom.solve_profile(design, bulk)
    distance_nm = np.maximum(design.radius - p.r, 0.0) * 1e9
    salt = v3.lumen_electrolyte
    mean_M = salt.average_concentration([p.cation, p.anion])
    cation, anion = (ion.name for ion in salt.species)
    mu_c = rom._shape(salt.mobility(cation, mean_M, distance_nm), p.r)
    mu_a = rom._shape(salt.mobility(anion, mean_M, distance_nm), p.r)
    eta = rom._shape(salt.viscosity(mean_M, distance_nm), p.r)
    shear = bulk.permittivity * np.diff(p.potential) * 0.5 * (1.0 / eta[1:] + 1.0 / eta[:-1])
    u = np.zeros_like(p.r)
    u[:-1] = -np.cumsum(shear[::-1])[::-1]
    area = 2.0 * math.pi * p.weight
    section = math.pi * design.radius**2
    return {
        "kappa": bulk.conductivity(design.concentration),
        "m": (float(F * np.sum(area * p.cation * mu_c)), float(F * np.sum(area * p.anion * mu_a))),
        "a": (float(F * np.sum(area * p.cation * u)), float(F * np.sum(area * p.anion * u))),
        "q1": float(np.sum(area * u)),
        "mean": (
            float(np.sum(area * p.cation)) / section / design.concentration,
            float(np.sum(area * p.anion)) / section / design.concentration,
        ),
        "screening_length": 1.0 / math.sqrt(bulk.screening * design.concentration),
    }


def terms(design: rom.Design) -> tuple[float, float, float, float]:
    """Return W1's G and t+ and W2's G and t+, per volt."""
    x = lumen(design)
    length, radius = design.thickness, design.radius
    (k_c, k_a), (m_c, m_a), (a_c, a_a) = x["kappa"], x["m"], x["a"]
    g_c, g_a = m_c + a_c, m_a - a_a
    in_lumen = length / (g_c + g_a)
    plain = 1.0 / (2.0 * radius * (k_c + k_a))
    # W1: one series for the total current; t+ from V3's two series.
    w1 = 1.0 / (in_lumen + plain)
    v3_c = 1.0 / (length / g_c + 1.0 / (2.0 * radius * k_c))
    v3_a = 1.0 / (length / g_a + 1.0 / (2.0 * radius * k_a))
    # W2: each ion's migration in series with its own mouths; advection given by the flow.
    share = in_lumen / (in_lumen + plain)
    hydrodynamic = 1.0 / (1.0 + 3.0 * math.pi * radius / (8.0 * length))
    e = share * hydrodynamic / length
    lam = x["screening_length"]
    r_c = spill(math.log(x["mean"][0]), radius, lam) / (2.0 * radius * k_c)
    r_a = spill(math.log(x["mean"][1]), radius, lam) / (2.0 * radius * k_a)
    carried = F * design.concentration * x["q1"] * e
    i_c = (1.0 + a_c * e * length / m_c + carried * r_c) / (length / m_c + r_c)
    i_a = (1.0 - a_a * e * length / m_a - carried * r_a) / (length / m_a + r_a)
    return w1, v3_c / (v3_c + v3_a), i_c + i_a, i_c / (i_c + i_a)


def main() -> None:
    table = score.load()
    found = np.array([terms(design) for design in rom.designs()])
    bulk_only = table.models["V0"]["G"]
    ranges = {"the whole set": np.ones_like(table.feasible), "1 nm and above": table.radius_nm >= 1}
    for name, g, t in (("W1", found[:, 0], found[:, 1]), ("W2", found[:, 2], found[:, 3])):
        mine = {**table.models["V3"], "G": g, "G/V0": score._tidy(g / bulk_only)}
        mine["t+"] = score._tidy(t)
        placed = replace(table, models={**table.models, "V3": mine})
        for title, within in ranges.items():
            marks = score.marks(placed, "V3", within, 0.0)
            print(name, title, {k: marks.numbers[k] for k in ("M1", "M2", "M4", "M5")})
        error = np.log(g / table.reference["G"])
        print(
            f"{name} ln(G/reference): median magnitude {np.nanmedian(np.abs(error)):.3f}, "
            f"95th percentile {np.nanpercentile(np.abs(error), 95):.3f}, "
            f"least {np.nanmin(error):+.3f}, greatest {np.nanmax(error):+.3f}, "
            f"too high {np.mean(error[np.isfinite(error)] > 0):.0%}; "
            f"t+ error, 95th percentile "
            f"{np.nanpercentile(np.abs(t - table.reference['t+']), 95):.3f}"
        )


if __name__ == "__main__":
    main()
```
