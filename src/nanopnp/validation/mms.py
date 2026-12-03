"""Manufactured solutions for the coupled axisymmetric system (VER-18)."""

from __future__ import annotations

import math
from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass
from functools import cached_property
from typing import Any, TypeAlias

import sympy as sp

from nanopnp.core.errors import ComputedValueError, InvalidValueError
from nanopnp.core.typing import Expression, Mesh, Option
from nanopnp.io.vocabulary import (
    POTENTIAL,
    PRESSURE,
    PRESSURE_MEAN,
    VELOCITY,
    concentration_field_name,
)
from nanopnp.materials.electrolyte import VALIDATED_STERIC_MODEL
from nanopnp.materials.forms import NUMPY_OPS
from nanopnp.numerics.measures import Measures
from nanopnp.physics.coefficients import (
    SATURATED_WALL_DISTANCE_NM,
    NondimensionalCoefficients,
)
from nanopnp.physics.interface import TransportModel

__all__ = [
    "AXIAL",
    "DENSITY",
    "RADIAL",
    "ConstantCoefficients",
    "ManufacturedSolution",
    "Symbolic",
    "constant_coefficients",
    "convergence_rates",
    "to_coefficient_function",
    "weighted_l2_error",
]

Symbolic: TypeAlias = Any

RADIAL = sp.Symbol("r", real=True)

AXIAL = sp.Symbol("z", real=True)

_PROBE_CONCENTRATIONS = (0.5, 2.0)

DENSITY = "rho~"
"""The one coefficient a manufactured solution may let vary: the mass density's."""


class _SympyOps:
    """Symbolic evaluation of a correction form, whose driver the caller keeps in its range."""

    def sqrt(self, x: Symbolic) -> Symbolic:
        return sp.sqrt(x)

    def exp(self, x: Symbolic) -> Symbolic:
        return sp.exp(x)

    def sinh(self, x: Symbolic) -> Symbolic:
        return sp.sinh(x)

    def cosh(self, x: Symbolic) -> Symbolic:
        return sp.cosh(x)

    def where_positive(
        self, condition: Symbolic, if_true: Symbolic, if_false: Symbolic
    ) -> Symbolic:
        return sp.Piecewise((if_true, condition > 0), (if_false, True))

    def clip(self, x: Symbolic, lower: float, upper: float | None) -> Symbolic:
        # The clip is the identity inside the fit's range, where the caller holds the driver.
        del lower, upper
        return x


_SYMPY_OPS = _SympyOps()


@dataclass(frozen=True)
class ConstantCoefficients:
    """The dimensionless material constants of a corrections-off model."""

    diffusivity: Mapping[str, float]
    mobility: Mapping[str, float]
    valence: Mapping[str, int]
    packing: Mapping[str, float]
    volume_ratio: Mapping[str, float]
    viscosity: float
    mass_density: float
    permittivity: float
    screening: float
    peclet: float
    reynolds: float


def constant_coefficients(
    model: TransportModel, *, varying: Collection[str] = frozenset()
) -> ConstantCoefficients:
    """Return the model's material constants, having checked that they are constant.

    Parameters
    ----------
    varying
        The coefficients whose check is skipped, by the names the message uses (``rho~``); the
        value returned for one is at the first probe concentration.

    Raises
    ------
    InvalidValueError
        If any coefficient varies with concentration, which means a correction is active.
    """
    probes = [_numeric_coefficients(model, value) for value in _PROBE_CONCENTRATIONS]
    reference, other = probes
    for name in model.species:
        _require_equal(reference.diffusivity(name), other.diffusivity(name), f"D~ of {name}", model)
        _require_equal(reference.mobility(name), other.mobility(name), f"mu~ of {name}", model)
    _require_equal(reference.viscosity(), other.viscosity(), "eta~", model)
    if DENSITY not in varying:
        _require_equal(reference.mass_density(), other.mass_density(), DENSITY, model)
    _require_equal(
        reference.relative_permittivity(), other.relative_permittivity(), "eps~_r", model
    )
    return ConstantCoefficients(
        diffusivity={name: float(reference.diffusivity(name)) for name in model.species},
        mobility={name: float(reference.mobility(name)) for name in model.species},
        valence={ion.name: ion.valence for ion in model.electrolyte.species},
        packing={name: float(value) for name, value in reference.packing_coefficients.items()},
        volume_ratio={name: reference.steric_volume_ratio(name) for name in model.species},
        viscosity=float(reference.viscosity()),
        mass_density=float(reference.mass_density()),
        permittivity=float(reference.relative_permittivity()),
        screening=reference.screening,
        peclet=reference.peclet,
        reynolds=reference.reynolds,
    )


def _numeric_coefficients(model: TransportModel, value: float) -> NondimensionalCoefficients:
    return NondimensionalCoefficients(
        electrolyte=model.electrolyte,
        scales=model.scales,
        concentrations={name: value for name in model.species},
        wall_distance_nm=SATURATED_WALL_DISTANCE_NM,
        ops=NUMPY_OPS,
    )


def _require_equal(first: float, second: float, what: str, model: TransportModel) -> None:
    if not math.isclose(float(first), float(second), rel_tol=1e-12, abs_tol=0.0):
        raise InvalidValueError(
            f"{what} varies with concentration ({first:.6g} against {second:.6g}), so a "
            f"correction is active on {model.name!r}. The manufactured sources of VER-18 assume "
            "constant transport coefficients; build the model with every correction set to 'none'"
        )


@dataclass(frozen=True)
class ManufacturedSolution:
    """Exact fields and the source terms that make them a solution.

    Parameters
    ----------
    potential
        ``phi~(r, z)`` as a sympy expression in ``RADIAL`` and ``AXIAL``.
    velocity
        ``(u~_r, u~_z)``, or ``None`` for a model with no flow.
    pressure
        ``p~(r, z)``, or ``None`` for a model with no flow.
    varying
        The coefficients that vary with the fields: empty, or ``rho~`` alone, whose fit is
        evaluated on the manufactured concentrations.
    """

    model: TransportModel
    potential: sp.Expr
    concentrations: Mapping[str, sp.Expr]
    velocity: tuple[sp.Expr, sp.Expr] | None = None
    pressure: sp.Expr | None = None
    varying: frozenset[str] = frozenset()

    def __post_init__(self) -> None:
        unknown = sorted(self.varying - {DENSITY})
        if unknown:
            raise InvalidValueError(
                f"the manufactured sources let {DENSITY!r} alone vary, not {', '.join(unknown)}"
            )
        missing = [name for name in self.model.species if name not in self.concentrations]
        if missing:
            raise InvalidValueError(f"no manufactured concentration for {', '.join(missing)}")
        has_flow = self.velocity is not None and self.pressure is not None
        if has_flow != self.model.flow:
            raise InvalidValueError(
                f"{self.model.name!r} solves flow: {self.model.flow}, but manufactured velocity "
                f"and pressure were {'given' if has_flow else 'omitted'}"
            )

    @classmethod
    def polynomial(
        cls, model: TransportModel, *, varying: frozenset[str] = frozenset()
    ) -> ManufacturedSolution:
        """Return a default manufactured set: even powers of ``r``, trigonometric in ``z``."""
        r, z = RADIAL, AXIAL
        potential = 0.30 * (1 + 0.50 * r**2 - 0.08 * r**4) * sp.cos(0.7 * z)
        concentrations: dict[str, sp.Expr] = {}
        for index, name in enumerate(model.species):
            amplitude = 0.18 - 0.05 * index
            radial = 1 + (-0.24 + 0.10 * index) * r**2 + (0.030 - 0.012 * index) * r**4
            axial = sp.sin(0.5 * z) if index % 2 == 0 else sp.cos(0.4 * z)
            concentrations[name] = 1 + amplitude * radial * axial
        if not model.flow:
            return cls(
                model=model, potential=potential, concentrations=concentrations, varying=varying
            )
        velocity = (
            0.10 * r * (1 - 0.15 * r**2) * sp.sin(0.6 * z),
            0.20 * (1 + 0.12 * r**2 - 0.020 * r**4) * sp.cos(0.3 * z),
        )
        pressure = 0.05 * (1 + 0.30 * r**2) * sp.sin(0.4 * z)
        return cls(
            model=model,
            potential=potential,
            concentrations=concentrations,
            velocity=velocity,
            pressure=pressure,
            varying=varying,
        )

    @cached_property
    def constants(self) -> ConstantCoefficients:
        """Return the model's dimensionless material constants, cached."""
        return constant_coefficients(self.model, varying=self.varying)

    @cached_property
    def coefficients(self) -> NondimensionalCoefficients:
        """Return the corrected coefficients on the manufactured concentrations, in SymPy."""
        return NondimensionalCoefficients(
            electrolyte=self.model.electrolyte,
            scales=self.model.scales,
            concentrations=dict(self.concentrations),
            wall_distance_nm=SATURATED_WALL_DISTANCE_NM,
            ops=_SYMPY_OPS,
        )

    def density(self) -> sp.Expr:
        """Return ``rho~``: 1 without the variable density, else the constant or the fit."""
        if not self.model.variable_density:
            return sp.Integer(1)
        if DENSITY in self.varying:
            return sp.sympify(self.coefficients.mass_density())
        return sp.Float(self.constants.mass_density)

    def expressions(self) -> Mapping[str, Symbolic]:
        """Return the exact fields by model field name, as sympy expressions."""
        exact: dict[str, Symbolic] = {POTENTIAL: self.potential}
        for name, value in self.concentrations.items():
            exact[concentration_field_name(name)] = value
        if self.velocity is not None and self.pressure is not None:
            exact[VELOCITY] = self.velocity
            exact[PRESSURE] = self.pressure
        return exact

    def coefficient_functions(self) -> Mapping[str, Expression]:
        """Return the exact fields as NGSolve coefficient functions."""
        return {name: to_coefficient_function(value) for name, value in self.expressions().items()}

    def ionic_charge_density(self) -> sp.Expr:
        """Return ``sum_i z_i c~_i``, the dimensionless mobile charge."""
        constants = self.constants
        return sum(
            constants.valence[name] * self.concentrations[name] for name in self.model.species
        )

    def sources(self, measures: Measures) -> Mapping[str, Symbolic]:
        """Return the source term of each equation, as sympy expressions, keyed by field name."""
        axisymmetric = measures.is_axisymmetric
        sources: dict[str, Symbolic] = {POTENTIAL: self._potential_source(axisymmetric)}
        for name in self.model.species:
            sources[concentration_field_name(name)] = self._species_source(name, axisymmetric)
        if self.model.flow:
            sources[VELOCITY] = self._momentum_source(axisymmetric)
            sources[PRESSURE] = self._continuity_source(axisymmetric)
            if self.model.pressure_constraint:
                sources[PRESSURE_MEAN] = self.pressure
        for name, expression in sources.items():
            _assert_regular_on_axis(expression, name)
        return sources

    def source_functions(self, measures: Measures) -> Mapping[str, Expression]:
        """Return the source terms as NGSolve coefficient functions."""
        return {
            name: to_coefficient_function(value) for name, value in self.sources(measures).items()
        }

    def _potential_source(self, axisymmetric: bool) -> sp.Expr:
        constants = self.constants
        permittivity = constants.permittivity
        flux = (
            permittivity * sp.diff(self.potential, RADIAL),
            permittivity * sp.diff(self.potential, AXIAL),
        )
        divergence = _divergence(flux, axisymmetric)
        return _reduce(-divergence - constants.screening * self.ionic_charge_density())

    def _steric_flux(self, name: str, axisymmetric: bool) -> tuple[sp.Expr, sp.Expr]:
        del axisymmetric
        constants = self.constants
        occupied = sum(
            constants.packing[other] * self.concentrations[other] for other in self.model.species
        )
        ratio = constants.volume_ratio[name]
        gradient = [
            sum(
                constants.packing[other] * sp.diff(self.concentrations[other], coordinate)
                for other in self.model.species
            )
            for coordinate in (RADIAL, AXIAL)
        ]
        return (
            ratio * gradient[0] / (1 - occupied),
            ratio * gradient[1] / (1 - occupied),
        )

    def _species_source(self, name: str, axisymmetric: bool) -> sp.Expr:
        constants = self.constants
        concentration = self.concentrations[name]
        diffusivity = constants.diffusivity[name]
        mobility = constants.mobility[name]
        valence = constants.valence[name]
        bracket = [
            diffusivity * sp.diff(concentration, coordinate)
            + valence * mobility * concentration * sp.diff(self.potential, coordinate)
            for coordinate in (RADIAL, AXIAL)
        ]
        if self.model.steric:
            named = self.model.electrolyte.switches.steric
            if named != VALIDATED_STERIC_MODEL:
                raise InvalidValueError(
                    f"the manufactured source builds the {VALIDATED_STERIC_MODEL!r} steric flux "
                    f"only; the model names {named!r}, so a convergence rate would test a "
                    "different flux from the one solved"
                )
            steric = self._steric_flux(name, axisymmetric)
            bracket = [
                term + diffusivity * concentration * s
                for term, s in zip(bracket, steric, strict=True)
            ]
        if self.velocity is not None:
            bracket = [
                term - constants.peclet * component * concentration
                for term, component in zip(bracket, self.velocity, strict=True)
            ]
        flux = (-bracket[0], -bracket[1])
        return _reduce(-_divergence(flux, axisymmetric))

    def _stress(self, axisymmetric: bool) -> tuple[sp.Expr, sp.Expr, sp.Expr, sp.Expr]:
        assert self.velocity is not None and self.pressure is not None
        viscosity = self.constants.viscosity
        radial, axial = self.velocity
        pressure = self.pressure
        hoop = -pressure + 2 * viscosity * radial / RADIAL if axisymmetric else sp.Integer(0)
        return (
            -pressure + 2 * viscosity * sp.diff(radial, RADIAL),
            viscosity * (sp.diff(radial, AXIAL) + sp.diff(axial, RADIAL)),
            -pressure + 2 * viscosity * sp.diff(axial, AXIAL),
            hoop,
        )

    def _momentum_source(self, axisymmetric: bool) -> tuple[sp.Expr, sp.Expr]:
        assert self.velocity is not None
        constants = self.constants
        s_rr, s_rz, s_zz, s_tt = self._stress(axisymmetric)
        radial, axial = self.velocity
        divergence_r = _divergence((s_rr, s_rz), axisymmetric)
        if axisymmetric:
            divergence_r = divergence_r - s_tt / RADIAL
        divergence_z = _divergence((s_rz, s_zz), axisymmetric)

        density = self.density()
        charge = self.ionic_charge_density()
        components = []
        for divergence, component, coordinate in (
            (divergence_r, radial, RADIAL),
            (divergence_z, axial, AXIAL),
        ):
            source = -divergence + constants.screening * charge * sp.diff(
                self.potential, coordinate
            )
            if self.model.inertia:
                convective = radial * sp.diff(component, RADIAL) + axial * sp.diff(component, AXIAL)
                source = source + constants.reynolds * density * convective
            components.append(_reduce(source))
        return (components[0], components[1])

    def _continuity_source(self, axisymmetric: bool) -> sp.Expr:
        assert self.velocity is not None
        radial, axial = self.velocity
        divergence = sp.diff(radial, RADIAL) + sp.diff(axial, AXIAL)
        if axisymmetric:
            divergence = divergence + radial / RADIAL
        density = self.density()
        source = density * divergence
        # PHY-07's density continuity, where the model assembles it.
        if getattr(self.model, "density_continuity", False):
            source = source + radial * sp.diff(density, RADIAL) + axial * sp.diff(density, AXIAL)
        return _reduce(-source)


def _divergence(vector: Sequence[sp.Expr], axisymmetric: bool) -> sp.Expr:
    radial, axial = vector
    if axisymmetric:
        return sp.diff(RADIAL * radial, RADIAL) / RADIAL + sp.diff(axial, AXIAL)
    return sp.diff(radial, RADIAL) + sp.diff(axial, AXIAL)


_AXIS_PROBE_HEIGHTS = (0.0, 0.37, 1.13, 2.71)


def _reduce(expression: sp.Expr) -> sp.Expr:
    return sp.cancel(sp.together(expression))


def _assert_regular_on_axis(expression: Symbolic, name: str) -> None:
    for item in expression if isinstance(expression, tuple) else (expression,):
        evaluate = sp.lambdify((RADIAL, AXIAL), item, "math")
        for height in _AXIS_PROBE_HEIGHTS:
            try:
                value = float(evaluate(0.0, height))
            except ZeroDivisionError:
                value = math.nan
            if not math.isfinite(value):
                raise ComputedValueError(
                    f"the manufactured source for {name!r} is singular on the axis at z = "
                    f"{height}; a 1/r factor survived cancellation, which usually means a "
                    "manufactured field has the wrong parity in r (see ManufacturedSolution)"
                )


def to_coefficient_function(expression: Symbolic) -> Expression:
    """Return a sympy expression as an NGSolve coefficient function in ``(x, y)``.

    A tuple is returned as a vector coefficient function.
    """
    import ngsolve as ngs

    if isinstance(expression, tuple):
        return ngs.CF(tuple(to_coefficient_function(item) for item in expression))
    namespace = {
        "sin": ngs.sin,
        "cos": ngs.cos,
        "tan": ngs.tan,
        "exp": ngs.exp,
        "log": ngs.log,
        "sqrt": ngs.sqrt,
        "sinh": ngs.sinh,
        "cosh": ngs.cosh,
        "atan": ngs.atan,
    }
    evaluate = sp.lambdify((RADIAL, AXIAL), expression, modules=[namespace, "math"], cse=True)
    return ngs.CF(evaluate(ngs.x, ngs.y)).Compile()


def weighted_l2_error(
    computed: Expression,
    exact: Expression,
    mesh: Mesh,
    measures: Measures,
    *,
    extra_order: int = 3,
    what: str = "field",
    **kwargs: Option,
) -> float:
    """Return the relative ``r``-weighted L2 error of one field."""
    import ngsolve as ngs

    difference = computed - exact
    error = measures.integrate(
        ngs.InnerProduct(difference, difference),
        mesh,
        extra_order=extra_order,
        what=f"{what} error",
        **kwargs,
    )
    scale = measures.integrate(
        ngs.InnerProduct(exact, exact),
        mesh,
        extra_order=extra_order,
        what=f"{what} norm",
        **kwargs,
    )
    if not scale > 0.0:  # NaN fails too
        raise ComputedValueError(
            f"the exact {what} has zero norm, so a relative error is undefined"
        )
    return math.sqrt(error / scale)


def convergence_rates(errors: Sequence[float], sizes: Sequence[float]) -> list[float]:
    """Return the observed convergence rate between successive refinements.

    Raises
    ------
    InvalidValueError
        If fewer than two levels are given.
    ComputedValueError
        If an error has reached zero.
    """
    if len(errors) != len(sizes) or len(errors) < 2:
        raise InvalidValueError(
            f"need at least two matched levels, got {len(errors)} errors and {len(sizes)} sizes"
        )
    if any(not error > 0.0 for error in errors):  # NaN fails too
        raise ComputedValueError(
            f"a refinement level reported a non-positive error: {list(errors)}"
        )
    return [
        math.log(errors[index] / errors[index + 1]) / math.log(sizes[index] / sizes[index + 1])
        for index in range(len(errors) - 1)
    ]
