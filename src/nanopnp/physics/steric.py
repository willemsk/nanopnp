"""The registry of steric models: the form of the flux ``beta~_i`` (PHY-05, PHY-22)."""

from __future__ import annotations

from nanopnp.core.errors import InvalidValueError
from nanopnp.core.registry import Registry
from nanopnp.materials.electrolyte import NO_STERIC_MODEL
from nanopnp.physics.nernst_planck import StericForm, borukhov_flux

__all__ = ["STERIC_MODELS", "steric_form"]


def _admit(name: str, form: StericForm) -> None:
    if name == NO_STERIC_MODEL:
        raise InvalidValueError(
            f"{NO_STERIC_MODEL!r} is the off value of the steric correction, not a model."
        )


STERIC_MODELS: Registry[StericForm] = Registry(
    "steric model",
    door="steric_model",
    case_paths=("electrolyte.corrections.steric.model",),
    first=NO_STERIC_MODEL,
    admit=_admit,
)
"""The steric forms a case names at ``electrolyte.corrections.steric.model``."""


def steric_form(name: str) -> StericForm:
    """Return the form registered under a name."""
    return STERIC_MODELS.get(name)


STERIC_MODELS.register("borukhov", borukhov_flux)
