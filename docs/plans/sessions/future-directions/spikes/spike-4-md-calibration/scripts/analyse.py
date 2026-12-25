"""The estimates and marks of Spike 4 from the series the runtimes return.

``analyse.py g1|stress|g2|bulk|size|wall|all`` computes one stage once and writes it to
``results/analysis/``. Every window, range and rule here was committed before the first production
run.
"""

from __future__ import annotations

import csv
import json
import math
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

import numpy as np
import values as v

FOLDER = Path(__file__).resolve().parents[1]
RESULTS = FOLDER / "results"
QUANTUM_M = 1e-13  # the collective series is stored in steps of 0.0001 nm
NM2_PER_PS = 1e-6  # m2/s
BLOCK_PS = 2000
D_WINDOW = (20, 200)
WINDOWS = {"b1": (50, 300), "b01": (100, 500), "large": (5, 50)}
SHORT_WINDOW = (5, 50)
BIN_NM = 0.002
PEAK_HALF_WIDTH = 3  # bins on each side of the highest, for the parabola
TARGET_SE = {
    "D Na+": 0.03,
    "D Cl-": 0.03,
    "conductivity": 0.03,
    "transport number": 0.01,
    "permittivity": 0.03,
    "friction share": 0.02,
}
RELATIVE = {"D Na+", "D Cl-", "conductivity", "permittivity"}
STATE_POINT = ("D Na+", "D Cl-", "conductivity", "transport number", "permittivity")
VISCOSITY_TARGET = 0.05
CHEAP_H, RENTABLE_H = 50.0, 500.0
REPLICAS = {"water": 3, "b1": 5, "b01": 5, "large": 1}
LENGTH_NS = {"water": 10, "b1": 40, "b01": 40, "large": 20}


def read_npz(path: Path) -> dict[str, np.ndarray]:
    """Return an archive's arrays."""
    with np.load(path) as held:
        return {name: held[name] for name in held.files}


def replica(model: str, system: str, number: int) -> dict[str, np.ndarray]:
    """Return a whole replica, its jobs joined in order."""
    pieces = [
        read_npz(path)
        for path in sorted((RESULTS / "series").glob(f"{system}-{model}-r{number}-*.npz"))
    ]
    covered = [(int(p["from_ns"]), int(p["to_ns"])) for p in pieces]
    ends = [0, *(b for _, b in covered)]
    if [a for a, _ in covered] != ends[:-1] or ends[-1] != LENGTH_NS[system]:
        raise ValueError(f"{system}-{model}-r{number} covers {covered} ns")
    series = [np.cumsum(np.vstack([p["coll_first"], p["coll_steps"]]), axis=0) for p in pieces]
    whole = {"coll": np.concatenate(series) * QUANTUM_M}
    for name in ("msd_ions", "msd_water", "rdf", "dipole_mean", "dipole_square", "thermo"):
        whole[name] = np.concatenate([p[name] for p in pieces])
    for name in ("edge", "pairs", "waters", "lags", "water_lags"):
        whole[name] = pieces[0][name]
    return whole


def slope(lags: np.ndarray, curves: np.ndarray, window: tuple[int, int]) -> np.ndarray:
    """Return the least-squares slope of each curve over the grid's lags inside the window."""
    inside = (lags >= window[0]) & (lags <= window[1])
    x = lags[inside] - lags[inside].mean()
    return np.asarray(curves[..., inside] @ x / (x @ x))


def cross_displacements(coll: np.ndarray, lags: np.ndarray) -> np.ndarray:
    """Return ``<dR_i . dR_j>`` for ++, -- and +- in each block at each lag, in m2."""
    blocks = coll.reshape(-1, BLOCK_PS, 2, 3)
    found = np.empty((len(blocks), 3, len(lags)))
    for k, lag in enumerate(lags):
        step = blocks[:, lag:] - blocks[:, :-lag]
        for row, (i, j) in enumerate(((0, 0), (1, 1), (0, 1))):
            found[:, row, k] = (step[:, :, i] * step[:, :, j]).sum(-1).mean(1)
    return found


def jackknife(blocks: np.ndarray, rule: Callable[[np.ndarray], float]) -> tuple[float, float]:
    """Return a rule of the blocks' mean and its delete-one-block standard error."""
    n = len(blocks)
    mean = blocks.mean(0)
    left_out = np.array([rule((n * mean - block) / (n - 1)) for block in blocks])
    return rule(mean), float(np.sqrt((n - 1) / n * ((left_out - left_out.mean()) ** 2).sum()))


def onsager_rules(molar: float) -> dict[str, Callable[[np.ndarray], float]]:
    """Return what is derived from (L++, L--, L+-), each in mol2/(J m s)."""
    c = molar * 1e3

    def sums(x: np.ndarray) -> float:
        return float(x[0] + x[1] - 2 * x[2])

    def plus(x: np.ndarray) -> float:
        return float((x[0] - x[2]) / sums(x))

    def salt(x: np.ndarray) -> float:
        return float(2 * v.R * v.T_K * (x[0] * x[1] - x[2] ** 2) / (c * sums(x)))

    def share(x: np.ndarray) -> float:
        # kappa RT/(F2 c D_s) with kappa = F2 (L++ + L-- - 2 L+-)
        return float(1 - 2 * plus(x) * (1 - plus(x)) * sums(x) * v.R * v.T_K / (c * salt(x)))

    return {
        "conductivity": lambda x: v.FARADAY**2 * sums(x),
        "transport number": plus,
        "salt diffusion": salt,
        "friction share": share,
        "L++": lambda x: float(x[0]),
        "L--": lambda x: float(x[1]),
        "L+-": lambda x: float(x[2]),
    }


def density(model: str, system: str) -> tuple[float, float]:
    """Return the density in kg/m3 over the second nanosecond, its error from 100 ps blocks."""
    held = read_npz(RESULTS / "equil" / f"equil-{model}-{system}.npz")
    volumes = held["volume_nm3"].astype(float)
    blocks = volumes[len(volumes) // 2 :].reshape(10, -1).mean(1)
    mass = float(held["mass_g_mol"]) * 1e-3 / v.N_A
    value = mass / (blocks.mean() * 1e-27)
    return value, float(value * blocks.std(ddof=1) / math.sqrt(10) / blocks.mean())


def permittivity(runs: list[dict[str, np.ndarray]]) -> tuple[float, float]:
    """Return the water's relative permittivity, pooled, with the blocks' jackknife."""
    parts = BLOCK_PS // 100
    rows = np.concatenate(
        [
            np.hstack([r["dipole_mean"], r["dipole_square"]]).reshape(-1, parts, 6).mean(1)
            for r in runs
        ]
    ).astype(float)
    volume = float(runs[0]["edge"]) ** 3 * 1e-27
    scale = (v.E * 1e-9) ** 2 / (3 * v.EPSILON_0 * volume * v.K_B * v.T_K)
    return jackknife(rows, lambda m: float(1 + scale * (m[3:].sum() - (m[:3] ** 2).sum())))


def box_term(model: str, system: str, edge_nm: float) -> float:
    """Return Yeh and Hummer's correction in m2/s."""
    eta = v.VISCOSITY[model, system]
    return v.YEH_HUMMER * v.K_B * v.T_K / (6 * math.pi * eta * edge_nm * 1e-9)


def self_diffusion(
    runs: list[dict[str, np.ndarray]], name: str, term: float, row: int | None = None
) -> tuple[float, float, list[float]]:
    """Return a corrected ``D`` in m2/s, its standard error and each replica's own value."""
    lags = runs[0]["water_lags" if row is None else "lags"]
    each = []
    for run in runs:
        curves = run[name] if row is None else run[name][:, row]
        each.append(slope(lags, curves, D_WINDOW) / 6 * NM2_PER_PS + term)
    blocks = np.concatenate(each)
    error = blocks.std(ddof=1) / math.sqrt(len(blocks))
    return float(blocks.mean()), float(error), [float(e.mean()) for e in each]


def mark(value: float, error: float, target: float, band: float) -> dict[str, Any]:
    """Return the difference from a target and whether it holds, fails or is undecided."""
    low, high = value - target - 2 * error, value - target + 2 * error
    if -band <= low and high <= band:
        verdict = "holds"
    elif low > band or high < -band:
        verdict = "fails"
    else:
        verdict = "undecided"
    return {"value": value, "se": error, "target": target, "band": band, "mark": verdict}


def peak(histogram: np.ndarray) -> float:
    """Return the first peak of a distance distribution, by a parabola through its top, in nm."""
    centres = (np.arange(len(histogram)) + 0.5) * BIN_NM
    shell = histogram / centres**2
    top = int(np.argmax(shell[: int(0.4 / BIN_NM)]))
    near = slice(top - PEAK_HALF_WIDTH, top + PEAK_HALF_WIDTH + 1)
    a, b, _ = np.polyfit(centres[near] - centres[top], shell[near], 2)
    return float(centres[top] - b / (2 * a))


def water(model: str) -> dict[str, Any]:
    """Return G1 for one model."""
    runs = [replica(model, "water", k) for k in range(REPLICAS["water"])]
    term = box_term(model, "water", float(runs[0]["edge"]))
    d, d_error, each = self_diffusion(runs, "msd_water", term)
    found = {
        "density": density(model, "water"),
        "D": (d, d_error),
        "permittivity": permittivity(runs),
    }
    marks = {
        name: mark(*found[name], v.G1[model][name], v.G1_BANDS[name] * v.G1[model][name])
        for name in found
    }
    failed = any(m["mark"] == "fails" for m in marks.values())
    return {
        "marks": marks,
        "D of each replica": each,
        "box correction": term,
        "temperature": temperature(runs),
        "set-up": "fails" if failed else "goes on",
    }


def temperature(runs: list[dict[str, np.ndarray]]) -> float:
    """Return the mean kinetic temperature in K."""
    return float(np.concatenate([r["thermo"][:, 0] for r in runs]).mean())


def stress() -> dict[str, Any]:
    """Return the Green-Kubo viscosity of model M's water, in its two families."""
    runs = [read_npz(RESULTS / "series" / f"stress-M-r{k}.npz") for k in range(3)]
    curves = np.concatenate([r["curves"] for r in runs]).astype(float)
    scale = float(runs[0]["edge"]) ** 3 * 1e-27 / (v.K_B * v.T_K)
    step = float(runs[0]["step_ps"]) * 1e-12
    blocks = scale * step * (curves.sum(-1) - (curves[..., 0] + curves[..., -1]) / 2)
    n = len(blocks)

    def over(columns: slice) -> tuple[float, float]:
        series = blocks[:, columns].mean(1)
        return float(series.mean()), float(series.std(ddof=1) / math.sqrt(n))

    off, normal, every = over(slice(0, 3)), over(slice(3, 5)), over(slice(0, 5))
    mean = (off[0] + normal[0]) / 2
    joint = math.hypot(off[1], normal[1])
    agree = abs(off[0] - normal[0]) <= 2 * joint
    close = abs(mean / v.STRESS_VISCOSITY - 1) <= v.STRESS_BAND
    length_ns = n * 0.2
    return {
        "blocks": n,
        "off-diagonals": off,
        "normal-stress differences": normal,
        "five components": every,
        "mean of the two families": mean,
        "families agree": agree,
        "within 15 %": close,
        "t*_ns": length_ns * (every[1] / every[0] / VISCOSITY_TARGET) ** 2,
        "valid": agree and close,
    }


def salt(model: str, system: str) -> dict[str, Any]:
    """Return every estimate of a salt state, its marks against v1 and its lengths ``t*``."""
    runs = [replica(model, system, k) for k in range(REPLICAS[system])]
    edge = float(runs[0]["edge"])
    volume = edge**3 * 1e-27
    molar = float(runs[0]["pairs"]) / v.N_A / volume * 1e-3
    lags = runs[0]["lags"]
    curves = np.concatenate([cross_displacements(r["coll"], lags) for r in runs])
    to_l = 1 / (6 * v.N_A**2 * v.K_B * v.T_K * volume) * 1e12
    rules = onsager_rules(molar)
    term = box_term(model, system, edge)
    found: dict[str, tuple[float, float]] = {}
    scatter: dict[str, list[float]] = {}
    for row, ion in enumerate(("D Na+", "D Cl-")):
        value, error, scatter[ion] = self_diffusion(runs, "msd_ions", term, row)
        found[ion] = (value, error)
    short = {}
    per_replica = LENGTH_NS[system] // 2
    for window, into in ((WINDOWS[system], found), (SHORT_WINDOW, short)):
        blocks = slope(lags, curves, window) * to_l
        for name, rule in rules.items():
            into[name] = jackknife(blocks, rule)
            if into is found:
                scatter[name] = [
                    rule(blocks[k * per_replica : (k + 1) * per_replica].mean(0))
                    for k in range(len(runs))
                ]
    found["permittivity"] = permittivity(runs)
    scatter["permittivity"] = [permittivity([r])[0] for r in runs]
    if system != "large":
        found["density"] = density(model, system)
    d_water, d_water_error, _ = self_diffusion(runs, "msd_water", term)
    total = LENGTH_NS[system] * len(runs)
    needed = {}
    for name, wanted in TARGET_SE.items():
        value, error = found[name]
        needed[name] = total * (error / (abs(value) if name in RELATIVE else 1.0) / wanted) ** 2
    nernst_einstein = (
        v.FARADAY**2 * molar * 1e3 / (v.R * v.T_K) * (found["D Na+"][0] + found["D Cl-"][0])
    )
    return {
        "molar": molar,
        "edge_nm": edge,
        "temperature": temperature(runs),
        "estimates": found,
        "over 5 to 50 ps": short,
        "conductivity, charges as simulated": [
            x * (0.75**2 if model == "M" else 1.0) for x in found["conductivity"]
        ],
        "Nernst-Einstein conductivity": nernst_einstein,
        "each replica": scatter,
        "D of water": [d_water, d_water_error],
        "box correction": term,
        "t*_ns": needed,
        "targets": v.targets(molar) | {"friction share": v.friction_share(molar)},
        "contact pairs per cation": contact(runs, molar),
    }


def contact(runs: list[dict[str, np.ndarray]], molar: float) -> float:
    """Return how many anions lie within 0.36 nm of a cation, on average."""
    counted = sum(r["rdf"][:, 2, : int(0.36 / BIN_NM)].sum() for r in runs)
    frames = sum(len(r["rdf"]) for r in runs) * BLOCK_PS / 2
    return float(counted / frames / float(runs[0]["pairs"]))


def bands(system: str) -> dict[str, tuple[bool, float]]:
    """Return the calibration's bands: whether each is relative, and its size."""
    dilute = system == "b01"
    found = {
        "density": (True, 0.005),
        "D Na+": (True, 0.10),
        "D Cl-": (True, 0.10),
        "conductivity": (True, 0.15 if dilute else 0.10),
        "transport number": (False, 0.05 if dilute else 0.04),
    }
    if dilute:
        found["permittivity"] = (True, 0.10)
    return found


def calibration(states: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Return a model's marks at both concentrations and its class."""
    marks = {}
    for system, state in states.items():
        for name, (relative, size) in bands(system).items():
            target = state["targets"][name]
            band = size * target if relative else size
            marks[f"{name}, {system}"] = mark(*state["estimates"][name], target, band)
    transport = {k: m["mark"] for k, m in marks.items() if not k.startswith("permittivity")}
    failed = [k for k, m in transport.items() if m == "fails"]
    open_ones = [k for k, m in transport.items() if m == "undecided"]
    if failed:
        verdict, names = "not calibrated", failed
    elif open_ones:
        verdict, names = "undecided", open_ones
    elif marks["permittivity, b01"]["mark"] == "holds":
        verdict, names = "calibrated", []
    else:
        verdict, names = "calibrated for transport", ["permittivity, b01"]
    return {"marks": marks, "class": verdict, "decided by": names, "undecided": open_ones}


def set_up_salt() -> dict[str, Any]:
    """Return G2: model M at 1 mol/kg against its paper."""
    runs = [replica("M", "b1", k) for k in range(REPLICAS["b1"])]
    term = box_term("M", "b1", float(runs[0]["edge"]))
    found = {"density": density("M", "b1")}
    counts = np.concatenate([r["rdf"] for r in runs]).astype(float)
    for row, name in enumerate(("peak Na-O", "peak Cl-O")):
        found[name] = jackknife(counts[:, row], peak)
    for row, name in enumerate(("D Na+", "D Cl-")):
        found[name] = self_diffusion(runs, "msd_ions", term, row)[:2]
    marks = {name: mark(*found[name], *v.G2[name]) for name in v.G2}
    table = json.loads((RESULTS / "jobs" / "check.check.json").read_text())["M-fast"]
    worst = max(
        abs(table[pair][k] / wanted[k] - 1) for pair, wanted in v.PAIRS.items() for k in (0, 1)
    )
    failed = worst > 1e-6 or any(m["mark"] == "fails" for m in marks.values())
    return {
        "marks": marks,
        "largest relative error of a pair term": worst,
        "set-up": "fails" if failed else "goes on",
    }


def box_size() -> dict[str, Any]:
    """Return the test of the dilute box: the 8 nm run against the 5.1 nm replicas."""
    small, large = salt("M", "b01"), salt("M", "large")
    found = {}
    for name in ("conductivity", "D Na+", "D Cl-"):
        source = "over 5 to 50 ps" if name == "conductivity" else "estimates"
        (a, a_error), (b, b_error) = small[source][name], large[source][name]
        joint = math.hypot(a_error, b_error)
        found[name] = {
            "5.1 nm": [a, a_error],
            "8 nm": [b, b_error],
            "difference": b - a,
            "joint_se": joint,
            "relative": (b - a) / a,
            "agree": abs(b - a) <= 2 * joint,
        }
    return found


def first_minimum(counts: np.ndarray, bin_nm: float) -> float | None:
    """Return the first minimum after the first peak of a density profile within 0.6 nm.

    The profile is smoothed over five bins. The peak is the first bin that no bin within 0.03 nm
    exceeds and that passes the profile's mean beyond 1.2 nm; the minimum is the first bin after it
    that no bin within 0.03 nm undercuts.
    """
    smooth = np.convolve(counts, np.ones(5) / 5, mode="same")
    reach = round(0.03 / bin_nm)
    far = smooth[int(1.2 / bin_nm) :].mean()
    top = None
    for k in range(reach, round(0.6 / bin_nm)):
        near = smooth[k - reach : k + reach + 1]
        if top is None:
            if smooth[k] == near.max() and smooth[k] > far:
                top = k
        elif smooth[k] == near.min():
            return (k + 0.5) * bin_nm
    return None


def wall() -> dict[str, Any]:
    """Return the compensated shares and the distortion."""
    from plan import WALL_REPLICAS

    per_block = None
    profiles: dict[str, np.ndarray] = {}
    for variant in ("W1", "W2p", "W2"):
        paths = [RESULTS / "series" / f"wall-{variant}-r{k}.npz" for k in range(WALL_REPLICAS)]
        if not all(path.exists() for path in paths):
            continue
        runs = [read_npz(path) for path in paths]
        per_block = BLOCK_PS // int(runs[0]["part_ps"])
        profile = np.concatenate([r["profile"] for r in runs]).astype(float)
        half = profile.shape[-1] // 2
        folded = profile[..., :half] + profile[..., ::-1][..., :half]
        profiles[variant] = folded.reshape(-1, per_block, 3, half).sum(1) / (2 * BLOCK_PS)
        bin_nm, slit, waters = (
            float(runs[0]["bin_nm"]),
            float(runs[0]["slit_nm"]),
            int(runs[0]["waters"]),
        )
        del slit, waters
    edge = first_minimum(profiles["W2p"][:, 1].mean(0), bin_nm)
    reach = 0.5 if edge is None else edge
    inside = round(reach / bin_nm + 0.5) if edge is not None else round(reach / bin_nm)
    face = {"W1": 18.0, "W2p": 18.0, "W2": 13.5}
    shares, blocks = {}, {}
    for variant, counts in profiles.items():
        charge = 0.75 * (counts[:, 1, :inside] - counts[:, 2, :inside]).sum(-1) / face[variant]
        blocks[variant] = charge
        shares[variant] = [
            float(charge.mean()),
            float(charge.std(ddof=1) / math.sqrt(len(charge))),
        ]
    (a, a_error), (b, b_error) = shares["W1"], shares["W2p"]
    d = a / b - 1
    error = math.hypot(a_error / b, a * b_error / b**2)
    if abs(d) - 2 * error > 0.15:
        verdict = "distorts"
    elif abs(d) + 2 * error < 0.15:
        verdict = "does not distort at this charge"
    else:
        verdict = "undecided"
    found: dict[str, Any] = {
        "range_nm": reach,
        "minimum found": edge is not None,
        "share": shares,
        "distortion": d,
        "distortion_se": error,
        "verdict": verdict,
        "each replica": {
            name: [float(x) for x in charge.reshape(WALL_REPLICAS, -1).mean(1)]
            for name, charge in blocks.items()
        },
    }
    if "W2" in shares:
        c, c_error = shares["W2"]
        found["W1 less W2, over W2"] = [
            a / c - 1,
            math.hypot(a_error / c, a * c_error / c**2),
        ]
    write_profiles(profiles, bin_nm)
    return found


def write_profiles(profiles: dict[str, np.ndarray], bin_nm: float) -> None:
    """Write the folded mean density profiles in 1/nm3."""
    area = (24 * 0.3165) ** 2
    with (RESULTS / "analysis" / "wall-profiles.csv").open("w", newline="") as handle:
        table = csv.writer(handle, lineterminator="\n")
        names = [f"{kind} {variant}" for variant in profiles for kind in ("O", "Na+", "Cl-")]
        table.writerow(["distance_nm", *names])
        columns = np.concatenate([p.mean(0) for p in profiles.values()]) / (area * bin_nm)
        for k in range(columns.shape[1]):
            table.writerow([f"{(k + 0.5) * bin_nm:.3f}", *(f"{x:.5g}" for x in columns[:, k])])


def costs(states: dict[str, dict[str, Any]], speed: dict[str, float]) -> dict[str, Any]:
    """Return the T4-hours and classes of each state, from ``t*`` and the ns per T4-hour."""
    found = {}
    for name, state in states.items():
        needed = state["t*_ns"]
        point = max(needed[p] for p in STATE_POINT) / speed[name]
        friction = needed["friction share"] / speed[name]
        found[name] = {
            "ns_per_t4_hour": speed[name],
            "state point_h": point,
            "state point": cost_class(point),
            "decided by": max(STATE_POINT, key=lambda p: needed[p]),
            "friction_h": friction,
            "friction": cost_class(friction),
        }
    return found


def cost_class(hours: float) -> str:
    """Return the brief's class of a cost in T4-hours."""
    return "cheap" if hours <= CHEAP_H else "rentable" if hours <= RENTABLE_H else "cluster"


def write(name: str, value: object) -> None:
    """Write one stage's result."""
    folder = RESULTS / "analysis"
    folder.mkdir(parents=True, exist_ok=True)
    text = json.dumps(value, indent=1) + "\n"
    (folder / f"{name}.json").write_text(text)
    print(name, text)


def production_speeds() -> dict[str, float]:
    """Return the ns per T4-hour of each salt state and of the stress runs, as they ran."""
    return dict(json.loads((RESULTS / "speeds.json").read_text())["ns_per_t4_hour"])


def bulk() -> None:
    """Write the salt states of both models, their calibration and their costs."""
    for model in ("M", "O"):
        states = {system: salt(model, system) for system in ("b1", "b01")}
        write(f"bulk-{model}", states)
        write(f"calibration-{model}", calibration(states))
        speed = production_speeds()
        write(f"cost-{model}", costs(states, {s: speed[f"{model}-{s}"] for s in states}))


def main() -> None:
    """Run the stages named on the command line."""
    for stage in sys.argv[1:]:
        if stage in ("g1", "all"):
            for model in ("M", "O"):
                write(f"g1-{model}", water(model))
        if stage in ("stress", "all"):
            write("stress", stress())
        if stage in ("g2", "all"):
            write("g2", set_up_salt())
        if stage in ("bulk", "all"):
            bulk()
        if stage in ("size", "all"):
            write("size", box_size())
        if stage in ("wall", "all"):
            write("wall", wall())


if __name__ == "__main__":
    main()
