"""The case of each run of the comparison, from the frozen case on a pore's committed files."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from nanopnp.api.case import Case
from nanopnp.core.paths import profile_file
from nanopnp.io.case.build import FieldValue
from nanopnp.validation.attribution import LADDER
from nanopnp_dev.comparison.sets import Model, Run, Settings
from nanopnp_dev.reference_files import CHARGE_FILE, check_case
from nanopnp_dev.reference_index import FOLDER
from nanopnp_dev.rest import CLASSICAL

__all__ = ["CLYA_AS", "REFERENCE_WALL_NM", "Pore", "case"]

# The reference mesh's largest element at the pore's wall, at every salt (section 7.4's NOTE).
REFERENCE_WALL_NM = 0.05


@dataclass(frozen=True)
class Pore:
    """A pore's committed inputs.

    Parameters
    ----------
    name
        The stem of the pore's file of marks and of its validated range.
    folder
        The folder of its reference files.
    """

    name: str
    folder: Path
    charge: Path
    profile: Path


CLYA_AS = Pore(
    name="clya-as",
    folder=FOLDER,
    charge=FOLDER / CHARGE_FILE,
    profile=profile_file("clya_reference_profile"),
)

_CORRECTIONS = "electrolyte.corrections"
_FITTED = ("diffusivity", "mobility", "viscosity")
_NO_STERIC: Mapping[str, FieldValue] = {f"{_CORRECTIONS}.steric.model": "none"}

_MODELS: Mapping[Model, Mapping[str, FieldValue]] = {
    "full": {},
    "classical": {
        "physics.model": CLASSICAL,
        **{
            f"{_CORRECTIONS}.{name}.model": "none" for name in (*_FITTED, "permittivity", "density")
        },
        **_NO_STERIC,
    },
    # The permittivity and the density have a fit in the concentration alone.
    "no-concentration": {
        **{f"{_CORRECTIONS}.{name}.concentration": False for name in _FITTED},
        **{f"{_CORRECTIONS}.{name}.model": "none" for name in ("permittivity", "density")},
    },
    "no-wall": {f"{_CORRECTIONS}.{name}.wall": False for name in _FITTED},
    "no-steric": _NO_STERIC,
}

_SETTINGS: Mapping[Settings, Mapping[str, FieldValue]] = {
    "default": {},
    "reference": {
        "numerics.stabilisation": LADDER[-1].stabilisation,
        "numerics.elements.u": LADDER[-1].velocity_element,
        "numerics.elements.p": LADDER[-1].pressure_element,
        "numerics.mesh.wall_h_nm": REFERENCE_WALL_NM,
    },
}


def case(run: Run, pore: Pore = CLYA_AS, *, size_scale: float = 1.0) -> Case:
    """Return the case of a run at the bias it starts from.

    Parameters
    ----------
    size_scale
        The factor on every element size of the mesh, above 1 for a quick trial alone.
    """
    edits: dict[str, FieldValue] = {
        "name": f"{pore.name}-{run.model}",
        "inputs.profile.path": str(pore.profile),
        "electrolyte.concentration_M": run.concentration_M,
        "boundary_conditions.bias_V": run.biases_V[run.origin],
        "numerics.mesh.size_scale": size_scale,
        **_MODELS[run.model],
        **_SETTINGS[run.settings],
    }
    if run.trans_M is not None:
        edits |= {
            "electrolyte.trans_concentration_M": run.trans_M,
            "outputs": ["reversal_potential"],
        }
    return check_case(pore.charge, pore.charge).with_(edits)
