"""The 1D models of Spike 2: the baselines V0 and three indices, and the variants V1 to V3.

A variant is a radial Poisson-Boltzmann profile of an infinite cylinder, the axial Stokes flow
and the ions' conductances that follow from it, and a Maxwell-Hall access resistance at each
mouth. Nothing is fitted: every coefficient is read from the corrections file through
``nanopnp.materials``. Run from the repository's root::

    uv run python <folder>/rom.py check      # the closed forms, to results/rom-checks.txt
    uv run python <folder>/rom.py evaluate   # the design set, to results/rom.csv
"""

from __future__ import annotations

import argparse
import csv
import itertools
import logging
import math
import os
import time
from collections.abc import Callable, Iterable
from dataclasses import dataclass, replace
from functools import cached_property
from pathlib import Path

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_name, "1")  # one thread, set before NumPy loads

import numpy as np  # noqa: E402
from numpy.typing import NDArray  # noqa: E402
from scipy.integrate import quad  # noqa: E402
from scipy.linalg import solve_banded  # noqa: E402
from scipy.special import iv  # noqa: E402

from nanopnp.core.constants import FARADAY, VACUUM_PERMITTIVITY, thermal_voltage  # noqa: E402
from nanopnp.materials.corrections import load_corrections  # noqa: E402
from nanopnp.materials.electrolyte import (  # noqa: E402
    CorrectionChoice,
    CorrectionSwitches,
    Electrolyte,
)

log = logging.getLogger("rom")

RESULTS = Path(__file__).resolve().parent / "results"
PARAMETERS = "willems2020_nacl"
BIAS_V = 0.05

# The design set of the brief.
CONCENTRATIONS_M = (0.01, 0.03, 0.1, 0.3, 1.0)
RADII_NM = (0.5, 0.75, 1.0, 2.0, 3.5, 5.0)
THICKNESSES_NM = (4.0, 6.0, 12.0)
CHARGES_C_M2 = (-0.1, -0.03, -0.01, 0.0, 0.03)

# Radial intervals; doubling them moves no observable by 1e-3 of itself (the last check).
INTERVALS = 400
NEWTON_STEPS = 100
NEWTON_TOLERANCE = 1e-10

Array = NDArray[np.float64]


@dataclass(frozen=True)
class Design:
    """One charged cylindrical pore in one salt."""

    concentration_M: float
    radius_nm: float
    thickness_nm: float
    charge_C_m2: float

    @property
    def concentration(self) -> float:
        """The bulk concentration in mol/m3."""
        return self.concentration_M * 1e3

    @property
    def radius(self) -> float:
        """The pore's radius in m."""
        return self.radius_nm * 1e-9

    @property
    def thickness(self) -> float:
        """The membrane's thickness in m."""
        return self.thickness_nm * 1e-9


def designs() -> list[Design]:
    """Return the 450 designs of the factorial."""
    levels = itertools.product(CONCENTRATIONS_M, RADII_NM, THICKNESSES_NM, CHARGES_C_M2)
    return [Design(*level) for level in levels]


@dataclass(frozen=True)
class Prediction:
    """What one model says of one design, in SI units.

    Parameters
    ----------
    lumen_share
        The lumen's share of the resistance of the pore and its two mouths.
    """

    conductance_S: float
    transport_number: float
    eof_m3_s: float
    lumen_share: float
    wall_potential_V: float = 0.0
    cation_per_length_S_m: float = 0.0
    anion_per_length_S_m: float = 0.0


@dataclass(frozen=True)
class Bulk:
    """The bulk properties one variant takes at one concentration, ions in the order Na+, Cl-."""

    permittivity: float
    viscosity: float
    mobility: tuple[float, float]
    exponent_V: tuple[float, float]

    @property
    def screening(self) -> float:
        """Return ``F (1/V+ + 1/V-) / eps``, the squared inverse screening length per c0."""
        return FARADAY * sum(1.0 / voltage for voltage in self.exponent_V) / self.permittivity

    def conductivity(self, concentration: float) -> tuple[float, float]:
        """Return each ion's bulk conductivity in S/m."""
        cation, anion = self.mobility
        return FARADAY * cation * concentration, FARADAY * anion * concentration


@dataclass(frozen=True)
class Variant:
    """One of V1 to V3, as the switches that make it.

    Parameters
    ----------
    corrected
        Whether the bulk properties are those at the bulk concentration, and each ion's
        exponent its own ``D/mu``; otherwise every property is that of infinite dilution.
    wall
        Whether the wall factors act on the mobilities and the viscosity in the lumen.
    local
        Whether their concentration factors are taken at the local mean concentration.
    """

    name: str
    corrected: bool = False
    wall: bool = False
    local: bool = False
    intervals: int = INTERVALS

    @cached_property
    def bulk_electrolyte(self) -> Electrolyte:
        """The electrolyte the bulk properties come from; no wall factor acts there."""
        if not self.corrected:
            return Electrolyte.from_parameter_file(
                PARAMETERS, switches=CorrectionSwitches.classical()
            )
        choice = CorrectionChoice(model=PARAMETERS, wall=False)
        return Electrolyte.from_parameter_file(
            PARAMETERS, switches=CorrectionSwitches(*(choice,) * 5)
        )

    @cached_property
    def lumen_electrolyte(self) -> Electrolyte:
        """The electrolyte whose factors act inside the section's integrals."""
        choice = CorrectionChoice(model=PARAMETERS, concentration=self.local, wall=self.wall)
        return Electrolyte.from_parameter_file(
            PARAMETERS, switches=CorrectionSwitches(mobility=choice, viscosity=choice)
        )

    def bulk(self, concentration_M: float) -> Bulk:
        """Return the bulk properties at one concentration."""
        salt = self.bulk_electrolyte
        far = np.inf  # the wall factors are off, so no distance enters
        cation, anion = (ion.name for ion in salt.species)
        mobility = tuple(float(salt.mobility(ion, concentration_M, far)) for ion in (cation, anion))
        diffusivity = tuple(
            float(salt.diffusivity(ion, concentration_M, far)) for ion in (cation, anion)
        )
        exponent = tuple(d / mu for d, mu in zip(diffusivity, mobility, strict=True))
        return Bulk(
            permittivity=VACUUM_PERMITTIVITY * float(salt.relative_permittivity(concentration_M)),
            viscosity=float(salt.viscosity(concentration_M, far)),
            mobility=(mobility[0], mobility[1]),
            exponent_V=(exponent[0], exponent[1]),
        )


V1 = Variant("V1")
V2 = Variant("V2", corrected=True)
V3 = Variant("V3", corrected=True, wall=True, local=True)
VARIANTS = (V1, V2, V3)


@dataclass(frozen=True)
class Profile:
    """The double layer of the infinite cylinder on its radial grid.

    ``weight`` is each node's control area over ``2 pi``, so ``2 pi sum(weight f)`` is the
    integral of ``f`` over the section.
    """

    r: Array
    weight: Array
    potential: Array
    cation: Array
    anion: Array


def radial_grid(radius: float, smallest: float, intervals: int) -> Array:
    """Return nodes from the axis to the wall, the steps at the wall resolving ``smallest``."""
    s = np.linspace(0.0, 1.0, intervals + 1)
    # A sinh map from the wall inwards: its first step is about smallest/50, or uniform.
    target = min(1.0, smallest / 50.0 * intervals / radius)
    stretch = _sinh_stretch(target)
    depth = s if stretch == 0.0 else np.sinh(stretch * s) / math.sinh(stretch)
    nodes = radius * (1.0 - depth[::-1])
    nodes[0] = 0.0
    return np.asarray(nodes)


def _sinh_stretch(target: float) -> float:
    # Solves b / sinh(b) = target by bisection.
    if target >= 1.0:
        return 0.0
    low, high = 0.0, 60.0
    for _ in range(60):
        middle = 0.5 * (low + high)
        if middle / math.sinh(middle) > target:
            low = middle
        else:
            high = middle
    return 0.5 * (low + high)


def solve_profile(design: Design, bulk: Bulk, intervals: int = INTERVALS) -> Profile:
    """Solve the radial Poisson-Boltzmann equation by finite volumes and Newton's method."""
    c0, radius, sigma = design.concentration, design.radius, design.charge_C_m2
    v_cation, v_anion = bulk.exponent_V
    smallest = 1.0 / math.sqrt(bulk.screening * c0)
    if sigma != 0.0:
        # The Gouy-Chapman length, the layer's thickness at a high charge.
        smallest = min(smallest, bulk.permittivity * (v_cation + v_anion) / abs(sigma))
    r = radial_grid(radius, smallest, intervals)
    middle = 0.5 * (r[1:] + r[:-1])
    faces = np.concatenate(([0.0], middle, [radius]))
    weight = 0.5 * np.diff(faces**2)
    conduct = middle / np.diff(r)  # r / h at each inner face
    source = FARADAY * weight / bulk.permittivity
    wall = radius * sigma / bulk.permittivity

    # The section's own neutrality at a uniform potential, exact as the layers overlap.
    potential = np.full_like(
        r, 0.5 * (v_cation + v_anion) * math.asinh(sigma / (radius * FARADAY * c0))
    )
    band = np.zeros((3, r.size))
    band[0, 1:] = conduct
    band[2, :-1] = conduct
    stiffness = np.zeros_like(r)
    stiffness[:-1] -= conduct
    stiffness[1:] -= conduct
    for _ in range(NEWTON_STEPS):
        cation = c0 * np.exp(-potential / v_cation)
        anion = c0 * np.exp(potential / v_anion)
        flux = conduct * np.diff(potential)
        residual = source * (cation - anion)
        residual[:-1] += flux
        residual[1:] -= flux
        residual[-1] += wall
        band[1] = stiffness - source * (cation / v_cation + anion / v_anion)
        step = solve_banded((1, 1), band, -residual, check_finite=False)
        potential += step
        if np.max(np.abs(step)) < NEWTON_TOLERANCE * v_cation:
            break
    else:
        raise ArithmeticError(f"The profile of {design} did not converge.")
    return Profile(
        r=r,
        weight=weight,
        potential=potential,
        cation=c0 * np.exp(-potential / v_cation),
        anion=c0 * np.exp(potential / v_anion),
    )


@dataclass(frozen=True)
class Lumen:
    """The lumen per length: each ion's conductance and the flow at unit field."""

    cation: float
    anion: float
    flow_per_field: float


def lumen(design: Design, bulk: Bulk, profile: Profile, variant: Variant) -> Lumen:
    """Integrate the migration, the flow and the charge it carries over the section."""
    distance_nm = np.maximum(design.radius - profile.r, 0.0) * 1e9
    salt = variant.lumen_electrolyte
    mean_M = salt.average_concentration([profile.cation, profile.anion])
    cation, anion = (ion.name for ion in salt.species)
    mu_cation = _shape(salt.mobility(cation, mean_M, distance_nm), profile.r)
    mu_anion = _shape(salt.mobility(anion, mean_M, distance_nm), profile.r)
    eta = _shape(salt.viscosity(mean_M, distance_nm), profile.r)
    if not variant.local:
        # The lumen's electrolyte holds no concentration factor, so the bulk's enter here.
        mu_cation *= bulk.mobility[0] / salt.ion(cation).mobility_0
        mu_anion *= bulk.mobility[1] / salt.ion(anion).mobility_0
        eta *= bulk.viscosity / salt.viscosity_0
    # u(r) = -eps E int_r^R phi'/eta ds, summed inwards from no slip at the wall.
    shear = bulk.permittivity * np.diff(profile.potential) * 0.5 * (1.0 / eta[1:] + 1.0 / eta[:-1])
    velocity = np.zeros_like(profile.r)
    velocity[:-1] = -np.cumsum(shear[::-1])[::-1]
    area = 2.0 * math.pi * profile.weight
    return Lumen(
        cation=float(FARADAY * np.sum(area * profile.cation * (mu_cation + velocity))),
        anion=float(FARADAY * np.sum(area * profile.anion * (mu_anion - velocity))),
        flow_per_field=float(np.sum(area * velocity)),
    )


def _shape(values: object, like: Array) -> Array:
    return np.array(np.broadcast_to(np.asarray(values, dtype=float), like.shape))


def evaluate(variant: Variant, design: Design) -> Prediction:
    """Return the variant's observables for one design at +50 mV."""
    bulk = variant.bulk(design.concentration_M)
    profile = solve_profile(design, bulk, variant.intervals)
    section = lumen(design, bulk, profile, variant)
    length, radius = design.thickness, design.radius
    kappa_cation, kappa_anion = bulk.conductivity(design.concentration)

    def series(per_length: float, kappa: float) -> float:
        # G = [L/g + 1/(2 R kappa)]^-1, written to stay finite as g passes zero.
        return per_length / (length + per_length / (2.0 * radius * kappa))

    cation = series(section.cation, kappa_cation)
    anion = series(section.anion, kappa_anion)
    total = cation + anion
    in_lumen = length / (section.cation + section.anion)
    share = in_lumen / (in_lumen + 1.0 / (2.0 * radius * (kappa_cation + kappa_anion)))
    field = BIAS_V / length * share
    # The mouths' hydrodynamic resistance in series with the lumen's.
    mouths = 1.0 / (1.0 + 3.0 * math.pi * radius / (8.0 * length))
    return Prediction(
        conductance_S=total,
        transport_number=cation / total,
        eof_m3_s=section.flow_per_field * field * mouths,
        lumen_share=share,
        wall_potential_V=float(profile.potential[-1]),
        cation_per_length_S_m=section.cation,
        anion_per_length_S_m=section.anion,
    )


def maxwell_hall(design: Design, bulk: Bulk) -> Prediction:
    """Return the bulk Maxwell-Hall conductance of an uncharged pore, with no flow."""
    cation, anion = bulk.conductivity(design.concentration)
    in_lumen = design.thickness / (math.pi * design.radius**2)
    mouths = 1.0 / (2.0 * design.radius)
    return Prediction(
        conductance_S=(cation + anion) / (in_lumen + mouths),
        transport_number=cation / (cation + anion),
        eof_m3_s=0.0,
        lumen_share=in_lumen / (in_lumen + mouths),
    )


def baseline(design: Design) -> Prediction:
    """Return V0: Maxwell-Hall at the mobilities of infinite dilution."""
    return maxwell_hall(design, V1.bulk(design.concentration_M))


def indices(design: Design) -> tuple[float, float, float]:
    """Return the one-line indices of G/V0, t+ and Q, in the design's own units."""
    dukhin = design.charge_C_m2 / (design.concentration_M * design.radius_nm)
    return abs(dukhin), -dukhin, -design.charge_C_m2 * design.radius_nm


# --- the checks -------------------------------------------------------------------------------


@dataclass(frozen=True)
class Check:
    """One check: the largest departure found, against its limit."""

    name: str
    variant: str
    worst: float
    limit: float
    where: str

    def line(self) -> str:
        """Return the check as one line of the output."""
        verdict = "pass" if self.worst <= self.limit else "FAIL"
        return (
            f"{verdict}  {self.variant:<13} {self.name:<62} "
            f"{self.worst:9.2e} (limit {self.limit:g}) at {self.where}"
        )


def _worst(
    name: str,
    variant: Variant,
    limit: float,
    cases: Iterable[Design],
    departure: Callable[[Variant, Design], float],
) -> Check:
    found = [(departure(variant, design), design) for design in cases]
    value, design = max(found, key=lambda pair: pair[0])
    where = (
        f"c {design.concentration_M:g} M, R {design.radius_nm:g} nm, L {design.thickness_nm:g} nm, "
        f"sigma {design.charge_C_m2:.3g} C/m2"
    )
    return Check(name, variant.name, value, limit, where)


def _uncharged(variant: Variant, design: Design) -> float:
    found = evaluate(variant, design)
    expected = maxwell_hall(design, variant.bulk(design.concentration_M))
    return max(
        abs(found.conductance_S / expected.conductance_S - 1.0),
        abs(found.transport_number / expected.transport_number - 1.0),
        abs(found.eof_m3_s),
    )


def _debye(variant: Variant, design: Design, wall_potential_V: float) -> tuple[Design, float, Bulk]:
    # The design at the charge whose Debye-Hueckel wall potential is the one asked for.
    bulk = variant.bulk(design.concentration_M)
    kappa = math.sqrt(bulk.screening * design.concentration)
    ratio = _bessel_ratio(1, kappa * design.radius) / _bessel_ratio(0, kappa * design.radius)
    charge = bulk.permittivity * kappa * wall_potential_V * ratio
    return replace(design, charge_C_m2=charge), kappa, bulk


def _bessel_ratio(order: int, x: float) -> float:
    # I_n(x) exp(-x); the asymptotic series where SciPy's I_n overflows.
    if x < 500.0:
        return float(iv(order, x)) * math.exp(-x)
    mu = 4.0 * order**2
    return (1.0 - (mu - 1.0) / (8.0 * x)) / math.sqrt(2.0 * math.pi * x)


def _bessel_profile(variant: Variant, design: Design) -> float:
    target = -0.05 * thermal_voltage()
    charged, kappa, bulk = _debye(variant, design, target)
    profile = solve_profile(charged, bulk, variant.intervals)
    expected = target * iv(0, kappa * profile.r) / iv(0, kappa * charged.radius)
    return float(np.max(np.abs(profile.potential / expected - 1.0)))


def _smoluchowski(variant: Variant, design: Design) -> float:
    bulk = variant.bulk(design.concentration_M)
    screening_nm = 1e9 / math.sqrt(bulk.screening * design.concentration)
    wide = replace(design, radius_nm=1000.0 * screening_nm)
    charged, _, _ = _debye(variant, wide, -0.05 * thermal_voltage())
    profile = solve_profile(charged, bulk, variant.intervals)
    flow = lumen(charged, bulk, profile, variant).flow_per_field
    zeta = float(profile.potential[-1])
    expected = -math.pi * wide.radius**2 * bulk.permittivity * zeta / bulk.viscosity
    return abs(flow / expected - 1.0)


def _wall_factor(variant: Variant, design: Design) -> float:
    # int 2 pi r [1 - exp(-P1 (R - r + P2))] dr, the ion wall factor over the section.
    fit = load_corrections(PARAMETERS).ion_wall_function.coefficients
    rate, offset, radius = fit["P1"], fit["P2"], design.radius_nm
    lost = math.exp(-rate * offset) * (radius / rate - (1.0 - math.exp(-rate * radius)) / rate**2)
    area = math.pi * (radius**2 - 2.0 * lost) * 1e-18
    bulk = variant.bulk(design.concentration_M)
    kappa_cation, kappa_anion = bulk.conductivity(design.concentration)
    found = evaluate(variant, design)
    return max(
        abs(found.cation_per_length_S_m / (kappa_cation * area) - 1.0),
        abs(found.anion_per_length_S_m / (kappa_anion * area) - 1.0),
    )


def _wall_viscosity(variant: Variant, design: Design) -> float:
    # Swapping the two integrals, Q/E = -pi eps int s^2 phi'(s) / eta(s) ds, by quadrature on
    # the Debye-Hueckel profile, whose mean concentration is the bulk's to first order.
    target = -0.05 * thermal_voltage()
    charged, kappa, bulk = _debye(variant, design, target)
    salt, radius = variant.lumen_electrolyte, charged.radius

    def integrand(s: float) -> float:
        slope = target * kappa * float(iv(1, kappa * s) / iv(0, kappa * radius))
        eta = float(salt.viscosity(charged.concentration_M, (radius - s) * 1e9))
        return -math.pi * bulk.permittivity * s**2 * slope / eta

    # In units of the radius, so that quad's absolute tolerance does not end it early.
    expected = radius * quad(lambda x: 1e30 * integrand(x * radius), 0.0, 1.0, epsrel=1e-9)[0]
    profile = solve_profile(charged, bulk, variant.intervals)
    return abs(1e30 * lumen(charged, bulk, profile, variant).flow_per_field / expected - 1.0)


def _grid(variant: Variant, design: Design) -> float:
    found = evaluate(variant, design)
    finer = evaluate(replace(variant, intervals=2 * variant.intervals), design)
    flow = 0.0 if finer.eof_m3_s == 0.0 else abs(found.eof_m3_s / finer.eof_m3_s - 1.0)
    return max(
        abs(found.conductance_S / finer.conductance_S - 1.0),
        abs(found.transport_number - finer.transport_number),
        flow,
    )


def checks() -> list[Check]:
    """Run every check the brief asks for before any comparison, and one on the radial grid."""
    everything = designs()
    uncharged = [design for design in everything if design.charge_C_m2 == 0.0]
    sections = [design for design in uncharged if design.thickness_nm == THICKNESSES_NM[0]]
    salts = [design for design in sections if design.radius_nm == RADII_NM[0]]
    plain = (V1, V2, replace(V3, name="V3, factors off", wall=False, local=False))
    found = []
    for variant in plain:
        found += [
            _worst(
                "zero charge: G, t+ and Q of Maxwell-Hall", variant, 0.01, uncharged, _uncharged
            ),
            _worst(
                "wall at 0.05 V_T: the Debye-Hueckel Bessel profile, pointwise",
                variant,
                0.01,
                sections,
                _bessel_profile,
            ),
            _worst(
                "wall at 0.05 V_T, R = 1,000 screening lengths: Smoluchowski's Q",
                variant,
                0.01,
                salts,
                _smoluchowski,
            ),
        ]
    found += [
        _worst(name, V3, 0.01, sections, departure)
        for name, departure in (
            ("zero charge: each g_i, the integral of the wall factor", _wall_factor),
            ("wall at 0.05 V_T: Q at the wall's viscosity, by quadrature", _wall_viscosity),
        )
    ]
    found += [
        _worst("the radial grid doubled: G and Q relative, t+ absolute", v, 1e-3, everything, _grid)
        for v in VARIANTS
    ]
    return found


# --- the design set ---------------------------------------------------------------------------


def seconds_per_evaluation(variant: Variant, sample: Iterable[Design], repeats: int = 5) -> float:
    """Return the median time of one evaluation on one thread, each design's best of ``repeats``."""
    times = []
    for design in sample:
        best = math.inf
        for _ in range(repeats):
            started = time.perf_counter()
            evaluate(variant, design)
            best = min(best, time.perf_counter() - started)
        times.append(best)
    return float(np.median(times))


def write_designs(path: Path) -> None:
    """Evaluate every model on the design set and write one row per design."""
    rows = []
    for design in designs():
        row: dict[str, float] = {
            "concentration_M": design.concentration_M,
            "radius_nm": design.radius_nm,
            "thickness_nm": design.thickness_nm,
            "wall_charge_C_m2": design.charge_C_m2,
        }
        models = {"V0": baseline(design), **{v.name: evaluate(v, design) for v in VARIANTS}}
        for name, found in models.items():
            row[f"{name}_G_S"] = found.conductance_S
            row[f"{name}_t_plus"] = found.transport_number
            row[f"{name}_Q_m3_s"] = found.eof_m3_s
            row[f"{name}_lumen_share"] = found.lumen_share
        row["index_G"], row["index_t_plus"], row["index_Q"] = indices(design)
        rows.append(row)
    with path.open("w", encoding="utf-8", newline="") as sink:
        writer = csv.DictWriter(sink, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows({key: f"{value:.12g}" for key, value in row.items()} for row in rows)
    log.info("wrote %d designs to %s", len(rows), path)


def main() -> None:
    """Run the command named on the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("check", "evaluate"))
    options = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    RESULTS.mkdir(exist_ok=True)
    if options.command == "evaluate":
        write_designs(RESULTS / "rom.csv")
        return
    lines = [check.line() for check in checks()]
    lines += [
        f"info  {variant.name:<13} median time of one evaluation on one thread "
        f"{1e3 * seconds_per_evaluation(variant, designs()[::7]):.2f} ms"
        for variant in VARIANTS
    ]
    (RESULTS / "rom-checks.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    for line in lines:
        log.info(line)


if __name__ == "__main__":
    main()
