"""Every published value that Spike 4 takes, with its source, and v1's targets."""

from __future__ import annotations

from nanopnp.materials.electrolyte import Electrolyte

K_B = 1.380649e-23  # J/K, exact in the SI
N_A = 6.02214076e23  # 1/mol, exact in the SI
E = 1.602176634e-19  # C, exact in the SI
EPSILON_0 = 8.8541878128e-12  # F/m, CODATA 2018
FARADAY = E * N_A
R = K_B * N_A
T_K = 298.15
YEH_HUMMER = 2.837297  # Yeh and Hummer, J. Phys. Chem. B 108, 15873 (2004): cubic box

# The viscosity in Yeh and Hummer's term, Pa s.
#   M, water: 0.855 mPa s, Gonzalez and Abascal, J. Chem. Phys. 132, 096101 (2010), as cited by Tazi
#     et al. (arXiv 1204.2501, page 6) and in arXiv 2307.01591 and 2312.02712.
#   M, 1 mol/kg: 0.97 mPa s, Blazquez, Conde and Vega, arXiv 2512.22571, Table IV.
#   O, water: 0.79 mPa s, the brief's. NOT CONFIRMED to two figures: the abstract of Ando, J. Chem.
#     Phys. 159, 101102 (2023), gives 10 % below experiment at 298 K, which is 0.80 of 0.89.
#   O, 1 mol/kg: OPC's times the measured ratio of 1.098, the brief's rule; v1's file gives
#     0.977/0.8904 = 1.0976 at 1 M.
#   0.1 mol/kg: the model's water value times 1.01, the brief's rule.
VISCOSITY = {
    ("M", "water"): 0.855e-3,
    ("M", "b1"): 0.97e-3,
    ("O", "water"): 0.79e-3,
    ("O", "b1"): 0.79e-3 * 1.098,
}
for _model in ("M", "O"):
    for _box in ("b01", "large"):
        VISCOSITY[_model, _box] = VISCOSITY[_model, "water"] * 1.01

# G1, the water: density in kg/m3, D corrected for the box in m2/s, relative permittivity.
#   M: 997.3(3) kg/m3 at 298.15 K, arXiv 2401.13149, Table 1, rounded to the brief's 997;
#     D 2.30 and 2.31, arXiv 2312.02712, table of TIP4P/2005 at 298 K with 0.855 mPa s, and
#     2.290(30), arXiv 2307.01591 (Tazi et al. give 2.49(6), which the brief does not take).
#     Permittivity 57: NOT CONFIRMED as printed. Tazi's geometry and the Kirkwood factor of 3.2
#     that arXiv 2506.00153 gives at ambient temperature make 58.6 of it, inside the band of 6 %.
#   O: 997(1) kg/m3 and 78.4(6), Izadi, Anandakrishnan and Onufriev, arXiv 1408.1679, Table 3.
#     D 2.38: NOT CONFIRMED. Table 3 gives 2.3(0.02) from its own box, without a correction for it.
G1 = {
    "M": {"density": 997.0, "D": 2.30e-9, "permittivity": 57.0},
    "O": {"density": 997.5, "D": 2.38e-9, "permittivity": 78.0},
}
G1_BANDS = {"density": 0.005, "D": 0.06, "permittivity": 0.06}
STRESS_VISCOSITY, STRESS_BAND = 0.855e-3, 0.15

# G2, model M at 1 mol/kg. Density 1035.2(5): arXiv 2401.13149, Table 1, row "Madrid". First peaks
# and D: arXiv 2512.22571, Tables III, VI and VII. The pair terms are read back on the runtime.
G2 = {
    "density": (1035.2, 0.003 * 1035.2),
    "peak Na-O": (0.212, 0.003),
    "peak Cl-O": (0.294, 0.003),
    "D Na+": (1.31e-9, 0.12 * 1.31e-9),
    "D Cl-": (1.59e-9, 0.12 * 1.59e-9),
}
# arXiv 2512.22571, Table II and Table I, in nm and kJ/mol.
PAIRS = {
    "O-O": (0.31589, 0.7749),
    "Na-O": (0.238725, 0.793388),
    "Cl-O": (0.407631, 0.061983),
    "Cl-Na": (0.258012, 1.438894),
    "Na-Na": (0.221737, 1.472356),
    "Cl-Cl": (0.469906, 0.076923),
}
FAR_NM = 1e3  # where v1's wall functions are one


def targets(molar: float) -> dict[str, float]:
    """Return v1's bulk properties at a molarity, in SI units."""
    fits = Electrolyte.from_parameter_file("willems2020_nacl")
    mobility = [float(fits.mobility(ion, molar, FAR_NM)) for ion in ("Na+", "Cl-")]
    return {
        "density": float(fits.mass_density(molar, FAR_NM)),
        "viscosity": float(fits.viscosity(molar, FAR_NM)),
        "permittivity": float(fits.relative_permittivity(molar, FAR_NM)),
        "conductivity": FARADAY * molar * 1e3 * sum(mobility),
        "transport number": mobility[0] / sum(mobility) if molar else float("nan"),
        "D Na+": float(fits.diffusivity("Na+", molar, FAR_NM)),
        "D Cl-": float(fits.diffusivity("Cl-", molar, FAR_NM)),
    }


def friction_share(molar: float) -> float:
    """Return the friction share that v1's fits imply, as Spike 5b's law defines it."""
    fits = targets(molar)
    plus = fits["transport number"]
    salt = (1 - plus) * fits["D Na+"] + plus * fits["D Cl-"]
    mobile = fits["conductivity"] * R * T_K / (FARADAY**2 * molar * 1e3)
    return 1 - 2 * plus * (1 - plus) * mobile / salt
