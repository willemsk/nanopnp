"""Tests the committed analysis on synthetic series whose answers are known, before any run.

A pair of correlated random walks with a chosen diffusion matrix stands for the ions' summed
positions, a Gaussian series for the dipole, and an exponential one for the stress.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import analyse as a
import numpy as np
import values as v


def walks(rng: np.random.Generator, slopes: np.ndarray, blocks: int) -> np.ndarray:
    """Return a collective series whose ``<dR_i . dR_j>`` grows with the given slopes, m2/s."""
    root = np.linalg.cholesky(slopes / 3 * 1e-12)  # each component, each picosecond
    steps = rng.normal(size=(blocks * a.BLOCK_PS, 3, 2)) @ root.T
    return np.cumsum(steps, axis=0).transpose(0, 2, 1).reshape(-1, 6)


def main() -> None:
    """Run every test and write what each returned."""
    rng = np.random.default_rng(4)
    found: dict[str, object] = {}
    molar, edge = 1.0, 3.2
    volume = edge**3 * 1e-27
    wanted = np.array([[1.10, 0.12], [0.12, 1.65]]) * 1e-9 * molar * 1e3 / (v.R * v.T_K)
    slopes = wanted * 6 * v.N_A**2 * v.K_B * v.T_K * volume
    rules = a.onsager_rules(molar)
    exact = {n: r(np.array([wanted[0, 0], wanted[1, 1], wanted[0, 1]])) for n, r in rules.items()}
    to_l = 1 / (6 * v.N_A**2 * v.K_B * v.T_K * volume) * 1e12
    lags = np.array([*range(1, 10), *range(10, 50, 5), *range(50, 501, 10)])
    pulls: dict[str, list[float]] = {name: [] for name in rules}
    for _ in range(12):
        curves = a.cross_displacements(walks(rng, slopes, 100), lags)
        blocks = a.slope(lags, curves, a.WINDOWS["b1"]) * to_l
        for name, rule in rules.items():
            value, error = a.jackknife(blocks, rule)
            pulls[name].append((value - exact[name]) / error)
    found["Onsager: mean and spread of (estimate - exact)/SE over 12 states"] = {
        name: [float(np.mean(p)), float(np.std(p, ddof=1))] for name, p in pulls.items()
    }

    # v1's own friction share comes back from v1's own coefficients
    fits = v.targets(molar)
    plus, minus = fits["transport number"], 1 - fits["transport number"]
    salt = minus * fits["D Na+"] + plus * fits["D Cl-"]
    total = fits["conductivity"] / v.FARADAY**2
    product = salt * molar * 1e3 * total / (2 * v.R * v.T_K)
    # L++ - L+- = t+ S and L-- - L+- = t- S with L++ L-- - L+-^2 = product
    cross = (product - plus * minus * total**2) / total
    found["v1's friction share, by the law and by the estimator"] = [
        v.friction_share(molar),
        rules["friction share"](np.array([plus * total + cross, minus * total + cross, cross])),
    ]

    epsilon, water_edge = 57.0, 3.5
    scale = (v.E * 1e-9) ** 2 / (3 * v.EPSILON_0 * water_edge**3 * 1e-27 * v.K_B * v.T_K)
    spread = math.sqrt((epsilon - 1) / scale / 3)
    decay = math.exp(-0.1 / 10.0)  # a relaxation of 10 ps, sampled every 0.1 ps
    parts = 300  # of 100 ps
    noise = rng.normal(size=(parts * 1000, 3)) * spread * math.sqrt(1 - decay**2)
    dipole = np.empty_like(noise)
    dipole[0] = rng.normal(size=3) * spread
    for k in range(1, len(noise)):
        dipole[k] = decay * dipole[k - 1] + noise[k]
    cut = dipole.reshape(parts, 1000, 3)
    run = {"dipole_mean": cut.mean(1), "dipole_square": (cut**2).mean(1), "edge": water_edge}
    found["permittivity, exact 57"] = a.permittivity([run])  # type: ignore[list-item]

    shape = np.exp(-(((np.arange(500) + 0.5) * a.BIN_NM - 0.2934) ** 2) / (2 * 0.012**2))
    centres = (np.arange(500) + 0.5) * a.BIN_NM
    found["peak, exact 0.2934 nm"] = a.peak(rng.poisson(2e6 * shape * centres**2).astype(float))

    grid = (np.arange(216) + 0.5) * 0.01
    profile = 5 * np.exp(-(((grid - 0.25) / 0.03) ** 2)) + 1.2 * np.exp(
        -(((grid - 0.48) / 0.05) ** 2)
    )
    found["first minimum of a double layer near 0.35 nm"] = a.first_minimum(profile + 0.05, 0.01)
    found["marks"] = [
        a.mark(1.0, 0.01, 1.05, 0.1)["mark"],
        a.mark(1.0, 0.01, 1.2, 0.1)["mark"],
        a.mark(1.0, 0.01, 1.1, 0.1)["mark"],
    ]
    found["targets at 0, 0.1 and 1 M"] = [v.targets(c) for c in (0.0, 0.1, 1.0)]
    text = json.dumps(found, indent=1) + "\n"
    folder = Path(__file__).resolve().parents[1] / "results" / "analysis"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "selftest.json").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
