"""Integration measures: the (r, z) half-plane, a planar 2D domain and a planar 3D domain."""

from __future__ import annotations

import math
from dataclasses import dataclass, replace
from typing import Literal, TypeAlias

from nanopnp.core.errors import ComputedValueError, InvalidValueError, NanopnpError
from nanopnp.core.typing import Expression, IntegralTerm, Mesh, Numeric, Option

Symmetry: TypeAlias = Literal["axisymmetric", "planar", "planar3d"]

_DIMENSION: dict[Symmetry, int] = {"axisymmetric": 2, "planar": 2, "planar3d": 3}

# The minimum order on a form carrying 1/r: SPECIFICATION.md NUM-07.
SINGULAR_MIN_ORDER = 3

NGSOLVE_INTEGRATE_ORDER = 5

# The azimuthal factor the axisymmetric forms leave out and the extraction restores.
TWO_PI = 2.0 * math.pi


def has_boundary(mesh: Mesh, pattern: str) -> bool:
    """Return whether the boundary-name regular expression ``pattern`` matches a boundary."""
    return bool(mesh.Boundaries(pattern).Mask().NumSet() != 0)


def _refusal(error: type[NanopnpError], message: str) -> NanopnpError:
    return error(message)


def require_boundary(
    mesh: Mesh, pattern: str, *, error: type[NanopnpError] = InvalidValueError
) -> None:
    """Raise ``error`` naming the mesh's boundaries if ``pattern`` matches none of them."""
    if not has_boundary(mesh, pattern):
        known = ", ".join(sorted(set(mesh.GetBoundaries())))
        raise _refusal(
            error, f"The mesh has no boundary matching {pattern!r}. Its boundaries are {known}."
        )


def _check_rule_order(rule_order: int, *, singular: bool, extra_order: int) -> None:
    if rule_order < SINGULAR_MIN_ORDER:
        raise InvalidValueError(
            f"rule_order is {rule_order}. It must be at least the minimum of {SINGULAR_MIN_ORDER}.",
            rule=("NUM-07",),
        )
    if singular:
        raise InvalidValueError("rule_order cannot be combined with singular=True.")
    if extra_order != 0:
        raise InvalidValueError(f"rule_order cannot be combined with extra_order={extra_order}.")


def _gradient_default_order(element_order: int) -> int:
    return 2 * max(element_order - 1, 1)


@dataclass(frozen=True)
class Measures:
    """Volume and surface measures for one symmetry and one element order.

    Parameters
    ----------
    weight_extra_order
        The orders that a non-singular axisymmetric form gains for the ``r`` weight.
    """

    symmetry: Symmetry = "axisymmetric"
    element_order: int = 2
    # NGSolve's order estimate does not see the r weight;
    # knowledge/06-numerics-fem/02-axisymmetric-weak-forms.md#22-quadrature-verified-experimentally.
    weight_extra_order: int = 1

    def __post_init__(self) -> None:
        if self.symmetry not in _DIMENSION:
            raise InvalidValueError(
                f"The symmetry is {self.symmetry!r}. It must be one of {', '.join(_DIMENSION)}."
            )
        if self.weight_extra_order < 0:
            raise InvalidValueError(
                f"weight_extra_order is {self.weight_extra_order}. It adds orders for the r "
                "weight and cannot remove any.",
                rule=("NUM-07",),
            )

    def at_order(self, order: int) -> Measures:
        """Return these measures at finite-element order ``order``."""
        return replace(self, element_order=order)

    @property
    def is_axisymmetric(self) -> bool:
        """Whether integrals carry the ``r`` weight."""
        return self.symmetry == "axisymmetric"

    @property
    def dimension(self) -> int:
        """The dimension of the mesh this symmetry integrates over."""
        return _DIMENSION[self.symmetry]

    def require_dimension(self, mesh: Mesh) -> None:
        """Raise ``InvalidValueError`` if ``mesh`` is not of this symmetry's dimension."""
        if int(mesh.dim) != self.dimension:
            raise InvalidValueError(
                f"The {self.symmetry} measure integrates over a {self.dimension}D mesh. "
                f"This mesh is {int(mesh.dim)}D."
            )

    @property
    def coordinate_names(self) -> tuple[str, ...]:
        """Names of the mesh's coordinates, one a dimension, for diagnostics naming a location."""
        if self.is_axisymmetric:
            return ("r", "z")
        return ("x", "y", "z")[: self.dimension]

    @property
    def azimuthal_factor(self) -> float:
        """The factor that makes this measure's integral three-dimensional: 2π, or 1 in 3D.

        Raises
        ------
        InvalidValueError
            Under the planar 2D measure, whose integral is per unit depth.
        """
        if self.is_axisymmetric:
            return TWO_PI
        if self.symmetry == "planar3d":
            return 1.0
        raise InvalidValueError(
            f"The {self.symmetry} measure's integral is per unit depth, so it has no "
            "three-dimensional quantity to report. Extract under the axisymmetric or "
            "the planar 3D measure.",
            rule=("NUM-27",),
        )

    @property
    def radial_weight(self) -> Numeric:
        """The ``r`` weight itself: the radial coordinate, or 1 in planar geometry."""
        if not self.is_axisymmetric:
            return 1.0
        import ngsolve as ngs

        return ngs.x

    def _form_bonus(self, *, singular: bool, extra: int) -> int:
        bonus = self.bonus_order(singular=singular, extra=extra)
        if self.is_axisymmetric and not singular:
            bonus += self.weight_extra_order
        return bonus

    def bonus_order(self, *, singular: bool = False, extra: int = 0) -> int:
        """Return the quadrature bonus for one term; ``singular`` marks a ``1/r`` factor."""
        bonus = extra
        if singular:
            # The bonus alone must reach the minimum: NGSolve's own estimate is unknowable
            # here and can be 2 for a quotient
            # (knowledge/06-numerics-fem/09-ngsolve-traps-found-by-implementing.md).
            bonus = max(bonus, SINGULAR_MIN_ORDER)
        return bonus

    def integration_order(self, *, singular: bool = False, extra: int = 0) -> int:
        """Return the order integrate evaluates at, never coarser than ngsolve.Integrate."""
        base = max(_gradient_default_order(self.element_order), NGSOLVE_INTEGRATE_ORDER)
        return base + self.bonus_order(singular=singular, extra=extra)

    def volume(
        self,
        integrand: Expression,
        *,
        singular: bool = False,
        extra_order: int = 0,
        rule_order: int | None = None,
        **kwargs: Option,
    ) -> IntegralTerm:
        """Return the weighted volume integral term of ``integrand``, with the ``r`` weight.

        Raises
        ------
        InvalidValueError
            For a direct ``bonus_intorder``, or an invalid ``rule_order``.
        """
        import ngsolve as ngs

        if "bonus_intorder" in kwargs:
            raise InvalidValueError(
                "Pass extra_order, not bonus_intorder, so that the 1/r guarantee holds."
            )
        if rule_order is not None:
            _check_rule_order(rule_order, singular=singular, extra_order=extra_order)
            # Every element type a project mesh holds, SEGM and TET included: a missing one
            # falls back to NGSolve's estimate. Prisms, pyramids and hexahedra are not meshed.
            intrules = {
                kind: ngs.IntegrationRule(kind, rule_order)
                for kind in (ngs.SEGM, ngs.TRIG, ngs.QUAD, ngs.TET)
            }
            return integrand * self.radial_weight * ngs.dx(intrules=intrules, **kwargs)
        bonus = self._form_bonus(singular=singular, extra=extra_order)
        return integrand * self.radial_weight * ngs.dx(bonus_intorder=bonus, **kwargs)

    def surface(
        self,
        integrand: Expression,
        *,
        singular: bool = False,
        extra_order: int = 0,
        **kwargs: Option,
    ) -> IntegralTerm:
        """Return the weighted surface integral term; the axis conditions are natural."""
        import ngsolve as ngs

        if "bonus_intorder" in kwargs:
            raise InvalidValueError(
                "Pass extra_order, not bonus_intorder, so that the 1/r guarantee holds."
            )
        bonus = self._form_bonus(singular=singular, extra=extra_order)
        return integrand * self.radial_weight * ngs.ds(bonus_intorder=bonus, **kwargs)

    def integrate(
        self,
        integrand: Expression,
        mesh: Mesh,
        *,
        singular: bool = False,
        extra_order: int = 0,
        rule_order: int | None = None,
        what: str = "integral",
        **kwargs: Option,
    ) -> float:
        """Evaluate a weighted integral.

        Raises
        ------
        InvalidValueError
            On a mesh of another dimension than the symmetry's, or an invalid ``rule_order``.
        ComputedValueError
            On a non-finite value.
        """
        import ngsolve as ngs

        self.require_dimension(mesh)
        if rule_order is not None:
            _check_rule_order(rule_order, singular=singular, extra_order=extra_order)
            order = rule_order
        else:
            order = self.integration_order(singular=singular, extra=extra_order)
        value = float(ngs.Integrate(integrand * self.radial_weight, mesh, order=order, **kwargs))
        if not math.isfinite(value):
            raise ComputedValueError(
                f"{what} evaluated to {value} at integration order {order}"
                f"{' (singular form)' if singular else ''}. A 1/r factor sampled on the axis is "
                "the usual cause.",
                rule=("NUM-07",),
            )
        return value


AXISYMMETRIC = Measures(symmetry="axisymmetric", element_order=2)

PLANAR = Measures(symmetry="planar", element_order=2)

PLANAR_3D = Measures(symmetry="planar3d", element_order=2)


@dataclass(frozen=True)
class FixedCharge:
    """A fixed-charge density and the integration rule it is assembled with.

    Parameters
    ----------
    density
        Dimensionless where a model takes it, SI before scaling.
    """

    density: Expression
    rule_order: int | None

    def scaled(self, factor: Numeric) -> FixedCharge:
        """Return the density times ``factor``, with the same rule."""
        return FixedCharge(density=factor * self.density, rule_order=self.rule_order)
