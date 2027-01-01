"""The published and the measured values that the comparison is judged against."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from nanopnp_dev.comparison.quantities import POTENTIALS, lowest_potentials
from nanopnp_dev.comparison.sets import Model
from nanopnp_dev.reference_files import PORE_FILE, PROFILE_FILE, WALL_FILE
from nanopnp_dev.reference_index import (
    FOLDER,
    Point,
    Table,
    point,
    read,
    read_measured,
    read_published,
)

__all__ = ["Tables", "read_tables"]

_MODEL_FILES: Mapping[Model, str] = {
    "classical": "currents-pnp-ns.csv",
    "no-concentration": "currents-no-concentration.csv",
    "no-wall": "currents-no-wall.csv",
    "no-steric": "currents-no-steric.csv",
}
_SWITCHES = (
    "density_correction",
    "permittivity_correction",
    "viscosity_correction",
    "mobility_correction",
    "wall_correction",
    "steric_correction",
)


@dataclass(frozen=True)
class Tables:
    """The committed tables, each by salt and bias, in our quantities and units.

    Parameters
    ----------
    flows
        Each model's current, conductance, transport number and water flow, off zero bias.
    averages
        The full model's mean concentrations and mobile charges, and at zero bias the lowest
        averaged potential in each part of the pore.
    measured
        The measured currents and their standard deviations.
    """

    flows: Mapping[Model, Mapping[Point, Mapping[str, float]]]
    averages: Mapping[Point, Mapping[str, float]]
    measured: Mapping[Point, Mapping[str, float]]


def _full_rows(table: Table) -> dict[Point, int]:
    import numpy as np

    # The table holds the classical model's rows beside the full model's.
    values = table.values
    full = np.all([values[name] == 1.0 for name in _SWITCHES], axis=0)
    return {
        point(float(values["concentration_M"][row]), float(values["bias_V"][row])): int(row)
        for row in np.flatnonzero(full)
    }


def _averages(folder: Path) -> dict[Point, dict[str, float]]:
    import numpy as np

    pore, wall = read(PORE_FILE, folder), read(WALL_FILE, folder)
    walls = _full_rows(wall)
    found: dict[Point, dict[str, float]] = {}
    for at, row in _full_rows(pore).items():
        # Moles over a volume in nm^3, in mol/L.
        litres = float(pore.values["volume_nm3"][row]) * 1e-24
        whole = float(pore.values["charge_e"][row])
        layer = float(wall.values["charge_e"][walls[at]])
        found[at] = {
            "cation_mean_M": float(pore.values["cation_mol"][row]) / litres,
            "anion_mean_M": float(pore.values["anion_mol"][row]) / litres,
            "pore_charge_e": whole,
            "pore_wall_charge_e": layer,
            "pore_bulk_charge_e": whole - layer,
        }
    profile = read(PROFILE_FILE, folder).values
    for salt in np.unique(profile["concentration_M"]):
        own = profile["concentration_M"] == salt
        lowest = lowest_potentials(
            profile["z_nm"][own].tolist(), profile["potential_V"][own].tolist()
        )
        found[point(float(salt), 0.0)] |= dict(zip(POTENTIALS, lowest, strict=True))
    return found


def read_tables(folder: Path = FOLDER) -> Tables:
    """Read a pore's committed tables.

    Raises
    ------
    MissingFileError, InvalidValueError
        If a file is absent, or is not the one that its index describes.
    """
    return Tables(
        flows={
            "full": read_published(folder),
            **{model: read_published(folder, name) for model, name in _MODEL_FILES.items()},
        },
        averages=_averages(folder),
        measured=read_measured(folder),
    )
