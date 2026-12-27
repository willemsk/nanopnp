"""Manufactured solutions for the coupled axisymmetric system (VER-18)."""

from __future__ import annotations

import math
from collections.abc import Callable, Collection, Mapping, Sequence
from dataclasses import dataclass
from functools import cached_property
from typing import TYPE_CHECKING, Any, TypeAlias

import sympy as sp

from nanopnp.core.errors import ComputedValueError, InvalidValueError, listed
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

if TYPE_CHECKING:
    import numpy as np

__all__ = [
    "AXIAL",
    "DENSITY",
    "PERMITTIVITY",
    "RADIAL",
    "VISCOSITY",
    "ConstantCoefficients",
    "ManufacturedSolution",
    "Symbolic",
    "assert_in_the_fits_range",
    "coefficient_names",
    "constant_coefficients",
    "convergence_rates",
    "diffusivity_name",
    "mobility_name",
    "to_coefficient_function",
    "weighted_l2_error",
]

Symbolic: TypeAlias = Any

RADIAL = sp.Symbol("r", real=True)

AXIAL = sp.Symbol("z", real=True)

_PROBE_CONCENTRATIONS = (0.5, 2.0)

DENSITY = "rho~"
"""The name of the mass density's coefficient, by which a manufactured solution lets it vary."""

VISCOSITY = "eta~"
"""The name of the viscosity's coefficient."""

PERMITTIVITY = "eps~_r"
"""The name of the electrolyte's relative permittivity."""


def diffusivity_name(species: str) -> str:
    """Return the name of one species' diffusivity coefficient."""
    return f"D~ of {species}"


def mobility_name(species: str) -> str:
    """Return the name of one species' mobility coefficient."""
    return f"mu~ of {species}"


def coefficient_names(species: Collection[str]) -> frozenset[str]:
    """Return the name of every coefficient a manufactured solution may let vary."""
    per_species = {f(name) for name in species for f in (diffusivity_name, mobility_name)}
    return frozenset({DENSITY, VISCOSITY, PERMITTIVITY} | per_species)


# Symbolic evaluation of a correction form on its positive branches, inside its range:
# assert_in_the_fits_range holds the driver in the fit's range and each recorded branch
# condition positive on the domain.
class _SympyOps:
    def __init__(self) -> None:
        self.conditions: list[Symbolic] = []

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
        # A Piecewise has no NGSolve form, so the positive branch is taken and its condition kept.
        del if_false
        self.conditions.append(condition)
        return if_true

    def clip(self, x: Symbolic, lower: float, upper: float | None) -> Symbolic:
        # The clip is the identity inside the fit's range, where the caller holds the driver.
        del lower, upper
        return x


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
        The coefficients whose check is skipped, by ``coefficient_names``; the value returned
        for one is at the first probe concentration.

    Raises
    ------
    InvalidValueError
        If any coefficient varies with concentration, which means a correction is active.
    """
    probes = [_numeric_coefficients(model, value) for value in _PROBE_CONCENTRATIONS]
    reference, other = probes
    pairs = [
        (reference.viscosity(), other.viscosity(), VISCOSITY),
        (reference.mass_density(), other.mass_density(), DENSITY),
        (reference.relative_permittivity(), other.relative_permittivity(), PERMITTIVITY),
    ]
    for name in model.species:
        pairs.append((reference.diffusivity(name), other.diffusivity(name), diffusivity_name(name)))
        pairs.append((reference.mobility(name), other.mobility(name), mobility_name(name)))
    for first, second, what in pairs:
        if what not in varying:
            _require_equal(first, second, what, model)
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
            f"correction is active on {model.name!r}. The manufactured sources take it as "
            f"constant. Set the correction to 'none', or name {what!r} among the varying "
            "coefficients."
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
        The coefficients that vary with the fields, by ``coefficient_names``: each one's fit is
        evaluated on the manufactured concentrations and ``wall_distance_nm``.
    wall_distance_nm
        ``d``, an expression in ``RADIAL`` and ``AXIAL`` or the saturated distance.
    radius_nm, length_nm
        The domain, ``0 <= r <= radius_nm`` and ``0 <= z <= length_nm``, on which the sources
        check each varying fit's range and branch; required where ``varying`` is not empty.
    """

    model: TransportModel
    potential: sp.Expr
    concentrations: Mapping[str, sp.Expr]
    velocity: tuple[sp.Expr, sp.Expr] | None = None
    pressure: sp.Expr | None = None
    varying: frozenset[str] = frozenset()
    wall_distance_nm: sp.Expr | float = SATURATED_WALL_DISTANCE_NM
    radius_nm: float | None = None
    length_nm: float | None = None

    def __post_init__(self) -> None:
        admitted = coefficient_names(self.model.species)
        unknown = sorted(self.varying - admitted)
        if unknown:
            raise InvalidValueError(
                f"The manufactured sources let {', '.join(sorted(admitted))} vary, not "
                f"{', '.join(unknown)}."
            )
        if self.varying:
            self._domain()
        missing = [name for name in self.model.species if name not in self.concentrations]
        if missing:
            raise InvalidValueError(
                f"There is no manufactured concentration for {', '.join(missing)}."
            )
        has_flow = self.velocity is not None and self.pressure is not None
        if has_flow != self.model.flow:
            raise InvalidValueError(
                f"{self.model.name!r} solves flow: {self.model.flow}, but manufactured velocity "
                f"and pressure were {'given' if has_flow else 'omitted'}."
            )

    @classmethod
    def polynomial(
        cls,
        model: TransportModel,
        *,
        varying: frozenset[str] = frozenset(),
        potential_amplitude: float = 0.30,
        wall_distance_nm: sp.Expr | float = SATURATED_WALL_DISTANCE_NM,
        radius_nm: float | None = None,
        length_nm: float | None = None,
    ) -> ManufacturedSolution:
        """Return a default manufactured set: even powers of ``r``, trigonometric in ``z``."""
        r, z = RADIAL, AXIAL
        potential = potential_amplitude * (1 + 0.50 * r**2 - 0.08 * r**4) * sp.cos(0.7 * z)
        concentrations: dict[str, sp.Expr] = {}
        for index, name in enumerate(model.species):
            amplitude = 0.18 - 0.05 * index
            radial = 1 + (-0.24 + 0.10 * index) * r**2 + (0.030 - 0.012 * index) * r**4
            axial = sp.sin(0.5 * z) if index % 2 == 0 else sp.cos(0.4 * z)
            concentrations[name] = 1 + amplitude * radial * axial
        if not model.flow:
            return cls(
                model=model,
                potential=potential,
                concentrations=concentrations,
                varying=varying,
                wall_distance_nm=wall_distance_nm,
                radius_nm=radius_nm,
                length_nm=length_nm,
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
            wall_distance_nm=wall_distance_nm,
            radius_nm=radius_nm,
            length_nm=length_nm,
        )

    @cached_property
    def constants(self) -> ConstantCoefficients:
        """Return the model's dimensionless material constants, cached."""
        return constant_coefficients(self.model, varying=self.varying)

    @cached_property
    def coefficients(self) -> NondimensionalCoefficients:
        """Return the corrected coefficients on the manufactured concentrations, in SymPy."""
        return self._symbolic_coefficients(dict(self.concentrations), _SympyOps())

    def _symbolic_coefficients(
        self, concentrations: Mapping[str, Symbolic], ops: _SympyOps
    ) -> NondimensionalCoefficients:
        return NondimensionalCoefficients(
            electrolyte=self.model.electrolyte,
            scales=self.model.scales,
            concentrations=concentrations,
            wall_distance_nm=self.wall_distance_nm,
            ops=ops,
        )

    def branch_conditions(self) -> tuple[sp.Expr, ...]:
        """Return the condition of each fit's branch that the sources take."""
        ops = _SympyOps()
        coefficients = self._symbolic_coefficients(dict(self.concentrations), ops)
        for name in self.model.species:
            coefficients.diffusivity(name)
            coefficients.mobility(name)
        coefficients.viscosity()
        coefficients.mass_density()
        coefficients.relative_permittivity()
        return tuple(dict.fromkeys(sp.sympify(condition) for condition in ops.conditions))

    def diffusivity(self, species: str) -> sp.Expr:
        """Return ``D~_i``, its fit on the manufactured fields where it varies."""
        if diffusivity_name(species) in self.varying:
            return sp.sympify(self.coefficients.diffusivity(species))
        return sp.Float(self.constants.diffusivity[species])

    def mobility(self, species: str) -> sp.Expr:
        """Return ``mu~_i``, its fit on the manufactured fields where it varies."""
        if mobility_name(species) in self.varying:
            return sp.sympify(self.coefficients.mobility(species))
        return sp.Float(self.constants.mobility[species])

    def viscosity(self) -> sp.Expr:
        """Return ``eta~``, its fit on the manufactured fields where it varies."""
        if VISCOSITY in self.varying:
            return sp.sympify(self.coefficients.viscosity())
        return sp.Float(self.constants.viscosity)

    def permittivity(self) -> sp.Expr:
        """Return ``eps~_r``, its fit on the manufactured fields where it varies."""
        if PERMITTIVITY in self.varying:
            return sp.sympify(self.coefficients.relative_permittivity())
        return sp.Float(self.constants.permittivity)

    def density(self) -> sp.Expr:
        """Return ``rho~``: 1 without the variable density, else the constant or the fit."""
        if not self.model.variable_density:
            return sp.Integer(1)
        if DENSITY in self.varying:
            return sp.sympify(self.coefficients.mass_density())
        return sp.Float(self.constants.mass_density)

    def permittivity_sensitivity(self, species: str) -> sp.Expr:
        """Return ``d eps~_r / d c~_i`` on the manufactured fields; zero where it is constant."""
        if PERMITTIVITY not in self.varying:
            return sp.Integer(0)
        symbols = {name: sp.Dummy(f"c_{name}", positive=True) for name in self.model.species}
        built = self._symbolic_coefficients(symbols, _SympyOps())
        derivative = sp.diff(sp.sympify(built.relative_permittivity()), symbols[species])
        return derivative.subs(
            {symbol: self.concentrations[name] for name, symbol in symbols.items()}
        )

    def excess_potential(self, species: str) -> sp.Expr:
        """Return ``mu~_ex,i = -|grad phi~|^2 (d eps~_r / d c~_i) / (2 S)``, the decrement's."""
        return (
            -_squared_gradient(self.potential)
            * self.permittivity_sensitivity(species)
            / (2 * self.constants.screening)
        )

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
        """Return the source term of each equation, as sympy expressions, keyed by field name.

        Raises
        ------
        ComputedValueError
            If a varying fit's driver leaves its range, or a branch condition its sign, on the
            domain: the sources then differ from the model's.
        """
        if self.varying:
            radius_nm, length_nm = self._domain()
            assert_in_the_fits_range(
                self.coefficients.driver_M,
                self.branch_conditions(),
                self.model.electrolyte.validity_M,
                radius_nm,
                length_nm,
            )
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
            if self._reduces:
                _assert_regular_on_axis(expression, name)
            else:
                _assert_bounded_near_axis(expression, name)
        return sources

    def source_functions(self, measures: Measures) -> Mapping[str, Expression]:
        """Return the source terms as NGSolve coefficient functions."""
        return {
            name: to_coefficient_function(value) for name, value in self.sources(measures).items()
        }

    def _domain(self) -> tuple[float, float]:
        if self.radius_nm is None or self.length_nm is None:
            raise InvalidValueError(
                f"The manufactured solution lets {', '.join(sorted(self.varying))} vary but has "
                "no domain. Give radius_nm and length_nm, on which its sources check each fit's "
                "range and branch."
            )
        return self.radius_nm, self.length_nm

    @property
    def _reduces(self) -> bool:
        # Cancellation does not finish on the Langevin permittivity, so only the density's
        # polynomial fit is reduced; the other sources are checked off the axis instead.
        return self.varying <= {DENSITY}

    def _reduce(self, expression: sp.Expr) -> sp.Expr:
        return sp.cancel(sp.together(expression)) if self._reduces else expression

    def _potential_source(self, axisymmetric: bool) -> sp.Expr:
        constants = self.constants
        permittivity = self.permittivity()
        flux = (
            permittivity * sp.diff(self.potential, RADIAL),
            permittivity * sp.diff(self.potential, AXIAL),
        )
        divergence = _divergence(flux, axisymmetric)
        return self._reduce(-divergence - constants.screening * self.ionic_charge_density())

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
        diffusivity = self.diffusivity(name)
        mobility = self.mobility(name)
        valence = constants.valence[name]
        bracket = [
            diffusivity * sp.diff(concentration, coordinate) for coordinate in (RADIAL, AXIAL)
        ]
        if self.model.migration:
            bracket = [
                term + valence * mobility * concentration * sp.diff(self.potential, coordinate)
                for term, coordinate in zip(bracket, (RADIAL, AXIAL), strict=True)
            ]
        if self.model.steric:
            named = self.model.electrolyte.switches.steric
            if named != VALIDATED_STERIC_MODEL:
                raise InvalidValueError(
                    "The manufactured source builds the "
                    f"{VALIDATED_STERIC_MODEL!r} steric flux only, and the model names {named!r}. "
                    "A convergence rate then tests another flux than the one solved."
                )
            steric = self._steric_flux(name, axisymmetric)
            bracket = [
                term + diffusivity * concentration * s
                for term, s in zip(bracket, steric, strict=True)
            ]
        if self.model.dielectric_gradient_forces:
            excess = self.excess_potential(name)
            bracket = [
                term + diffusivity * concentration * sp.diff(excess, coordinate)
                for term, coordinate in zip(bracket, (RADIAL, AXIAL), strict=True)
            ]
        if self.velocity is not None:
            bracket = [
                term - constants.peclet * component * concentration
                for term, component in zip(bracket, self.velocity, strict=True)
            ]
        flux = (-bracket[0], -bracket[1])
        return self._reduce(-_divergence(flux, axisymmetric))

    def _stress(self, axisymmetric: bool) -> tuple[sp.Expr, sp.Expr, sp.Expr, sp.Expr]:
        assert self.velocity is not None and self.pressure is not None
        viscosity = self.viscosity()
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
        permittivity = self.permittivity()
        squared_field = _squared_gradient(self.potential)
        components = []
        for divergence, component, coordinate in (
            (divergence_r, radial, RADIAL),
            (divergence_z, axial, AXIAL),
        ):
            source = -divergence + constants.screening * charge * sp.diff(
                self.potential, coordinate
            )
            if self.model.dielectric_gradient_forces:
                source = source + squared_field * sp.diff(permittivity, coordinate) / 2
            if self.model.inertia:
                convective = radial * sp.diff(component, RADIAL) + axial * sp.diff(component, AXIAL)
                source = source + constants.reynolds * density * convective
            components.append(self._reduce(source))
        return (components[0], components[1])

    def _continuity_source(self, axisymmetric: bool) -> sp.Expr:
        assert self.velocity is not None
        radial, axial = self.velocity
        divergence = sp.diff(radial, RADIAL) + sp.diff(axial, AXIAL)
        if axisymmetric:
            divergence = divergence + radial / RADIAL
        density = self.density()
        source = density * divergence
        # The density's transport, where the model assembles it.
        if getattr(self.model, "density_continuity", False):
            source = source + radial * sp.diff(density, RADIAL) + axial * sp.diff(density, AXIAL)
        return self._reduce(-source)


def _divergence(vector: Sequence[sp.Expr], axisymmetric: bool) -> sp.Expr:
    radial, axial = vector
    if axisymmetric:
        return sp.diff(RADIAL * radial, RADIAL) / RADIAL + sp.diff(axial, AXIAL)
    return sp.diff(radial, RADIAL) + sp.diff(axial, AXIAL)


def _squared_gradient(expression: sp.Expr) -> sp.Expr:
    return sp.diff(expression, RADIAL) ** 2 + sp.diff(expression, AXIAL) ** 2


_AXIS_PROBE_HEIGHTS = (0.0, 0.37, 1.13, 2.71)

_AXIS_PROBE_RADII = (1e-7, 1e-4)

_AXIS_GROWTH_LIMIT = 10.0

_AXIS_FLOOR = 1e-12


_DOMAIN_RADII = 41

_DOMAIN_HEIGHTS = 81


def assert_in_the_fits_range(
    driver: Symbolic,
    conditions: Sequence[Symbolic],
    validity_M: tuple[float, float],
    radius_nm: float,
    length_nm: float,
) -> None:
    """Raise unless the driver stays inside the fit's range and each condition positive.

    Both are evaluated on a grid of the domain ``0 <= r <= radius_nm``, ``0 <= z <= length_nm``.

    Parameters
    ----------
    driver
        The correction driver ``<c>`` in mol/L, an expression in ``RADIAL`` and ``AXIAL``.
    conditions
        Each fit branch's condition, positive where the sources' branch holds.
    validity_M
        The fit's range, open at both ends.

    Raises
    ------
    InvalidValueError
        If ``radius_nm`` or ``length_nm`` is not a positive finite length.
    ComputedValueError
        Naming the driver's range on the domain, or the first condition that is not positive,
        with the point where each is reached.
    """
    import numpy as np

    if not (0.0 < radius_nm < math.inf and 0.0 < length_nm < math.inf):
        raise InvalidValueError(
            f"The manufactured solution's domain, radius {radius_nm} nm and length {length_nm} "
            "nm, must have a positive finite size: a degenerate grid checks no fit's range."
        )
    radii, heights = np.meshgrid(
        np.linspace(0.0, radius_nm, _DOMAIN_RADII), np.linspace(0.0, length_nm, _DOMAIN_HEIGHTS)
    )

    def on_the_domain(expression: Symbolic) -> np.ndarray:
        evaluate = sp.lambdify((RADIAL, AXIAL), sp.sympify(expression), "numpy")
        return np.broadcast_to(np.asarray(evaluate(radii, heights), dtype=float), radii.shape)

    def at(values: np.ndarray, index: int, unit: str = "") -> str:
        where = np.unravel_index(index, values.shape)
        return (
            f"{values[where]:.4g}{unit} at r = {radii[where]:.3g} nm, z = {heights[where]:.3g} nm"
        )

    def extreme(values: np.ndarray, choose: Callable[[np.ndarray], np.intp]) -> int:
        # A NaN is reported where it lies, and fails every comparison below.
        unfinite = np.flatnonzero(~np.isfinite(values))
        return int(unfinite[0]) if unfinite.size else int(choose(values))

    lower, upper = validity_M
    drivers = on_the_domain(driver)
    smallest, largest = extreme(drivers, np.argmin), extreme(drivers, np.argmax)
    if not (lower < drivers.flat[smallest] and drivers.flat[largest] < upper):
        raise ComputedValueError(
            f"The fits' driver <c> spans {at(drivers, smallest, ' M')} to "
            f"{at(drivers, largest, ' M')} on the domain, outside the fits' range of {lower:g} to "
            f"{upper:g} M. The manufactured sources take each fit's clip as the identity, so they "
            "differ from the model's there. Lower the bulk concentration or the manufactured "
            "amplitude."
        )
    for condition in conditions:
        values = on_the_domain(condition)
        least = extreme(values, np.argmin)
        if not values.flat[least] > 0.0:
            raise ComputedValueError(
                f"A fit's branch condition, {condition} > 0, falls to {at(values, least)} on the "
                "domain. The manufactured sources take its positive branch, so they differ from "
                "the model's. Choose fields that keep the condition positive."
            )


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
                    f"The manufactured source for {name!r} is singular on the axis at z = "
                    f"{height}. A 1/r factor survived cancellation. A manufactured field then "
                    "usually has the wrong parity in r (see ManufacturedSolution)."
                )


def _assert_bounded_near_axis(expression: Symbolic, name: str) -> None:
    # An unreduced source is 0/0 on the axis: a surviving 1/r factor grows a thousandfold
    # between the two radii, a regular source does not grow.
    for item in expression if isinstance(expression, tuple) else (expression,):
        evaluate = sp.lambdify((RADIAL, AXIAL), item, "math")
        for height in _AXIS_PROBE_HEIGHTS:
            near, far = (float(evaluate(radius, height)) for radius in _AXIS_PROBE_RADII)
            bound = _AXIS_GROWTH_LIMIT * max(abs(far), _AXIS_FLOOR)
            if not (math.isfinite(far) and abs(near) <= bound):  # NaN fails too
                raise ComputedValueError(
                    f"The manufactured source for {name!r} grows towards the axis at z = "
                    f"{height}: {near:.3g} at r = {_AXIS_PROBE_RADII[0]:g} against {far:.3g} at "
                    f"r = {_AXIS_PROBE_RADII[1]:g}. A 1/r factor survives. A manufactured field "
                    "then usually has the wrong parity in r (see ManufacturedSolution)."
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
            f"The exact {what} has zero norm, so a relative error is undefined."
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
            "A rate needs at least two matched levels. There are "
            f"{len(errors)} errors and {len(sizes)} sizes."
        )
    if any(not error > 0.0 for error in errors):  # NaN fails too
        raise ComputedValueError(
            f"A refinement level reported a non-positive error. The errors are {listed(errors)}."
        )
    return [
        math.log(errors[index] / errors[index + 1]) / math.log(sizes[index] / sizes[index + 1])
        for index in range(len(errors) - 1)
    ]
