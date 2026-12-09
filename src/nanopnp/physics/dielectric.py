"""The relative permittivity over the whole domain, and the blend towards a solid (PHY-03)."""

from __future__ import annotations

import logging
from collections.abc import Mapping

from nanopnp.core.errors import InvalidValueError
from nanopnp.core.typing import Expression, Mesh
from nanopnp.materials.fields import (
    SolidBlend,
    blend,
    nearest_solid_gradient,
    nearest_solid_permittivity,
)
from nanopnp.mesh.primitives import PERMITTIVITY_EXEMPT

__all__ = [
    "relative_permittivity_field",
    "solid_blend",
    "solid_branch",
]

logger = logging.getLogger(__name__)


def relative_permittivity_field(
    mesh: Mesh,
    *,
    model_name: str,
    fluid: str,
    fluid_permittivity: Expression,
    permittivity_0: float,
    scale_permittivity: float,
    solid_permittivities: Mapping[str, float],
    solid_fraction: Expression | None = None,
) -> Expression:
    """Return the relative permittivity ``eps~_r`` over all of Omega.

    Parameters
    ----------
    solid_permittivities
        Per solid; a material that is neither fluid nor listed is reported and takes ion-free water.
    solid_fraction
        The supplied solid fraction, if any; it replaces the sharp split by a blend.
    """
    # eps_r,f^0 over the scale the fluid permittivity is divided by: 1 exactly.
    ion_free = permittivity_0 / scale_permittivity
    fluid_mask = mesh.Materials(fluid).Mask()
    off_fluid = {
        material for index, material in enumerate(mesh.GetMaterials()) if not fluid_mask[index]
    }
    unassigned = sorted(
        material
        for material in off_fluid
        if material not in solid_permittivities and material not in PERMITTIVITY_EXEMPT
    )
    if unassigned:
        logger.warning(
            "%r has no solid_permittivities entry for %s, so Poisson carries the "
            "ion-free water permittivity eps_r,f^0 there.",
            model_name,
            ", ".join(unassigned),
            extra={"rule": ("PHY-03",)},
        )
    named = {material: value / permittivity_0 for material, value in solid_permittivities.items()}
    # Every off-fluid material that is not a named solid is ion-free water.
    water_off_fluid = dict.fromkeys(sorted(off_fluid - set(named)), ion_free)
    sharp: Expression = mesh.MaterialCF({**water_off_fluid, **named}, default=fluid_permittivity)
    if solid_fraction is None:
        return sharp
    # The water branch: the fluid's value where the ions are, eps_r,f^0 where
    # they are not. The solid branch: each element's own eps_p, or its nearest
    # solid's where the transition reaches past the boundary. Written once, in
    # materials.fields: a second copy of the blend here is a second place for it
    # to drift.
    water = mesh.MaterialCF(dict.fromkeys(sorted(off_fluid), ion_free), default=fluid_permittivity)
    return blend(solid_fraction, solid_branch(mesh, solid_permittivities, permittivity_0), water)


def solid_branch(
    mesh: Mesh, solid_permittivities: Mapping[str, float], permittivity_0: float
) -> Expression:
    """Return the ``eps~_p`` a solid fraction blends towards, over ``eps_r,f^0``."""
    return nearest_solid_permittivity(mesh, _named(solid_permittivities, permittivity_0))


def _named(solid_permittivities: Mapping[str, float], permittivity_0: float) -> dict[str, float]:
    return {material: value / permittivity_0 for material, value in solid_permittivities.items()}


def solid_blend(
    mesh: Mesh,
    solid_fraction: Expression | None,
    gradient: Expression | None,
    *,
    solid_permittivities: Mapping[str, float],
    permittivity_0: float,
) -> SolidBlend | None:
    """Return what PHY-23's terms need of the blend in the electrolyte; None for the sharp split.

    Raises
    ------
    InvalidValueError
        If a solid fraction comes without its gradient.
    """
    if solid_fraction is None:
        return None
    if gradient is None:
        raise InvalidValueError(
            "A solid fraction was supplied without its gradient. The dielectric-gradient terms "
            "and the force split differentiate the blend chi eps_p + (1 - chi) eps_r,f. NGSolve "
            "differentiates a gridded chi to zero without an error. "
            "Pass solid_fraction_gradient beside solid_fraction.",
            rule=("PHY-23", "NUM-28"),
        )
    return SolidBlend(
        chi=solid_fraction,
        gradient=gradient,
        solid_permittivity=solid_branch(mesh, solid_permittivities, permittivity_0),
        solid_gradient=nearest_solid_gradient(mesh, _named(solid_permittivities, permittivity_0)),
    )
