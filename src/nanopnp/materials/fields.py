"""The dielectric blend and the nearest-solid permittivity field (section 4.4)."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import TYPE_CHECKING

from nanopnp.core.errors import ComputedValueError, InvalidValueError
from nanopnp.core.typing import Expression, Mesh

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from collections.abc import Mapping


def blend(
    chi: Expression, solid_permittivity: Expression, fluid_permittivity: Expression
) -> Expression:
    """Return the dielectric blend ``chi * eps_p + (1 - chi) * eps_r,f(<c>)``.

    Parameters
    ----------
    chi
        The solid fraction, in [0, 1].
    solid_permittivity
        The piecewise solid branch; each solid blends towards its own ``eps_p``.
    """
    return chi * solid_permittivity + (1.0 - chi) * fluid_permittivity


@dataclass(frozen=True)
class SolidBlend:
    """The solid side of the blend in the electrolyte: ``chi``, ``grad(chi)`` and ``eps_p``.

    Parameters
    ----------
    gradient
        ``grad(chi)`` per mesh length unit.
    solid_permittivity
        The ``eps_p`` of :func:`nearest_solid_permittivity`, in the units of the fluid's.
    solid_gradient
        ``grad(eps_p)`` per mesh length unit, zero in each solid.
    """

    chi: Expression
    gradient: Expression
    solid_permittivity: Expression
    solid_gradient: Expression


def blend_gradient(
    solid: SolidBlend, fluid_permittivity: Expression, fluid_gradient: Expression | None
) -> Expression:
    """Return the blend's gradient, ``grad(chi eps_p + (1 - chi) eps_r,f)``, term by term.

    That is ``(1 - chi) grad eps_r,f + (eps_p - eps_r,f) grad chi + chi grad eps_p``.

    Parameters
    ----------
    fluid_gradient
        ``grad eps_r,f``, or None where it is zero.
    """
    step = (solid.solid_permittivity - fluid_permittivity) * solid.gradient
    step = step + solid.chi * solid.solid_gradient
    if fluid_gradient is None:
        return step
    return (1.0 - solid.chi) * fluid_gradient + step


def blend_sensitivity(
    solid: SolidBlend, sensitivity: Expression, sensitivity_gradient: Expression
) -> tuple[Expression, Expression]:
    """Return ``d eps_r / d c_i`` of the blend and its gradient, from the fluid's own pair.

    The solid branch does not depend on ``c_i``, so the blend's sensitivity is
    ``(1 - chi) d eps_r,f / d c_i``.
    """
    return (
        (1.0 - solid.chi) * sensitivity,
        (1.0 - solid.chi) * sensitivity_gradient - sensitivity * solid.gradient,
    )


_NEAREST_SOLID_CACHE = "_nanopnp_nearest_solid_permittivity"


@dataclass(frozen=True)
class _SolidBranch:
    value: Expression
    gradient: Expression


def nearest_solid_permittivity(mesh: Mesh, permittivities: Mapping[str, float]) -> Expression:
    """Return the ``eps_p`` the blend goes towards: each solid's own, elsewhere the nearest solid's.

    Outside the solids it is continuous and piecewise linear, each vertex taking the value of
    the solid element whose centroid is nearest.

    Raises
    ------
    InvalidValueError
        If no mesh material is in ``permittivities``, or the mesh holds a non-triangle cell.
    """
    return _solid_branch(mesh, permittivities).value


def nearest_solid_gradient(mesh: Mesh, permittivities: Mapping[str, float]) -> Expression:
    """Return ``grad(eps_p)`` of :func:`nearest_solid_permittivity`, zero in each solid.

    Raises
    ------
    InvalidValueError
        As :func:`nearest_solid_permittivity` does.
    """
    return _solid_branch(mesh, permittivities).gradient


def _solid_branch(mesh: Mesh, permittivities: Mapping[str, float]) -> _SolidBranch:
    key = tuple(sorted(permittivities.items()))
    cache: dict[tuple[tuple[str, float], ...], _SolidBranch] | None = getattr(
        mesh, _NEAREST_SOLID_CACHE, None
    )
    if cache is None:
        cache = {}
        setattr(mesh, _NEAREST_SOLID_CACHE, cache)
    found = cache.get(key)
    if found is None:
        found = _nearest_solid_branch(mesh, permittivities)
        cache[key] = found
    return found


def _nearest_solid_branch(mesh: Mesh, permittivities: Mapping[str, float]) -> _SolidBranch:
    import ngsolve as ngs
    import numpy as np
    from scipy.spatial import cKDTree

    names = mesh.GetMaterials()
    elements = mesh.ngmesh.Elements2D().NumPy()
    # `nodes` is as wide as the widest element (6.2.2608) or eight wide (6.2.2606), zero past a
    # triangle's three vertices, and a quad's fourth, numbered from one, is never zero
    nodes = np.asarray(elements["nodes"])
    if not bool(np.all(nodes[:, 3:] == 0)):
        raise InvalidValueError("The nearest-solid permittivity is taken over triangles only.")
    # Netgen numbers from one; NGSolve's element order is Elements2D order
    vertices = nodes[:, :3] - 1
    coordinates = np.asarray(mesh.ngmesh.Coordinates(), dtype=np.float64)[:, :2]
    centroids = coordinates[vertices].mean(axis=1)
    by_material = np.array([permittivities.get(name, np.nan) for name in names])
    own = by_material[np.asarray(elements["index"]) - 1]
    solid = np.isfinite(own)
    if not bool(solid.any()):
        raise InvalidValueError(
            f"No material of this mesh ({', '.join(sorted(set(names)))}) has a solid "
            "permittivity, so a solid fraction has no eps_p to blend towards. Set one "
            "in physics.solid_permittivities.",
            case_paths=("physics.solid_permittivities",),
            rule=("§4.4",),
        )
    solids = {name: permittivities[name] for name in dict.fromkeys(names) if name in permittivities}
    others = [name for name in dict.fromkeys(names) if name not in permittivities]
    zero = ngs.CF((0.0, 0.0))
    if not others:
        return _SolidBranch(mesh.MaterialCF(solids), mesh.MaterialCF(dict.fromkeys(solids, zero)))
    space = ngs.H1(mesh, order=1, definedon=mesh.Materials("|".join(map(re.escape, others))))
    if space.ndof != coordinates.shape[0]:
        raise ComputedValueError(
            f"A first-order H1 space on {mesh.nv} vertices has {space.ndof} degrees of "
            "freedom. The nearest-solid field sets them as the vertices."
        )
    _, nearest = cKDTree(centroids[solid]).query(coordinates)
    field = ngs.GridFunction(space, name="nearest_solid_permittivity")
    field.vec.FV().NumPy()[:] = own[solid][nearest]
    return _SolidBranch(
        mesh.MaterialCF(solids, default=field),
        mesh.MaterialCF(dict.fromkeys(solids, zero), default=ngs.grad(field)),
    )
