"""Spike 5b's models: the diagonal law and the coupled two-ion law, with a stabilised mode."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING

from nanopnp.core.errors import InvalidValueError
from nanopnp.io.case import UnsupportedCaseSection
from nanopnp.io.vocabulary import POTENTIAL
from nanopnp.materials.fields import blend_sensitivity
from nanopnp.physics import nernst_planck
from nanopnp.physics.backend import NGSOLVE_OPERATORS
from nanopnp.physics.coefficients import NondimensionalCoefficients
from nanopnp.physics.coupled import COUPLED_TERMS, DIELECTRIC_FORCE
from nanopnp.physics.coupled_model import CoupledModel
from nanopnp.physics.kernel import FLUX, Contribution, KernelTerm
from nanopnp.physics.registry import declaration
from nanopnp.physics.stabilisation import StreamlineStabilisation
from nanopnp.physics.terms import Term

if TYPE_CHECKING:
    from nanopnp import Registrar
    from nanopnp.core.typing import Expression, GridFunction, Mesh, Option
    from nanopnp.numerics.measures import Measures
    from nanopnp.physics.interface import ModelDeclaration
    from nanopnp.physics.kernel import Context, Drift, Side
    from nanopnp.physics.nernst_planck import ConcentrationVariables

BASE = "epnp-ns"

DIAGONAL = "spike5b-cplus"
"""C+: each ion's flux is ``-mu_i c_i grad(mu~_i)``, assembled once."""

COUPLED = "spike5b-s"
"""S: the fluxes ``-sum_j L_ij grad(mu~_j)``, with friction between the two ions."""

FRICTIONLESS = "spike5b-s0"
"""S0: S with the friction between the ions forced to zero, for the checks."""

STREAMLINE_CROSSWIND = "slcw"
"""The mode of the streamline and the crosswind terms, with no flow term."""

NERNST_PLANCK = "Nernst\N{EN DASH}Planck"
STERIC = "Steric flux"
DECREMENT = "Dielectric decrement"

Part = Callable[["Context", "Side", str], "Expression | None"]
"""One part of ``grad(mu~_i)`` beside the ideal ``grad(c~_i) / c~_i``."""


# -- the laws' coefficients ------------------------------------------------------------------------


@dataclass(frozen=True)
class DiagonalLaw(NondimensionalCoefficients):
    """The diagonal law's coefficients on one side of an assembly, each expression built once.

    The kernel compiles each integrand and evaluates a node once however often it is read, so an
    expression kept here is shared by every term of the side.
    """

    _kept: dict[str, Expression] = field(
        default_factory=dict, init=False, repr=False, compare=False
    )

    def kept(self, name: str, build: Callable[[], Expression]) -> Expression:
        """Return the expression kept as ``name``, built by ``build`` at its first reading."""
        if name not in self._kept:
            self._kept[name] = build()
        return self._kept[name]

    def mobility(self, species: str) -> Expression:
        """Return ``m~_i = mu_i V_T / D_0``, the law's data."""
        return self.kept(
            f"mobility {species}", lambda: NondimensionalCoefficients.mobility(self, species)
        )

    def diffusivity(self, species: str) -> Expression:
        """Return ``L_ii / c~_i``, the coefficient of row ``i`` on its own driving force.

        The diffusion, every drift, the stabilisation and the cell Peclet number read the row's
        diffusivity here, so all of them take the model's own.
        """
        return self.mobility(species)

    def relative_permittivity(self) -> Expression:
        """Return ``eps~_r`` in the electrolyte."""
        return self.kept(
            "permittivity", lambda: NondimensionalCoefficients.relative_permittivity(self)
        )

    @property
    def ions(self) -> tuple[str, str]:
        """Return the names of the cation and the anion of a 1:1 salt; refuse any other."""
        by_valence = {ion.valence: ion.name for ion in self.electrolyte.species}
        if sorted(by_valence) != [-1, 1] or len(self.electrolyte.species) != 2:
            raise InvalidValueError("The coupled law is written for one salt of two ions, z = +-1.")
        return by_valence[1], by_valence[-1]


@dataclass(frozen=True)
class FrictionLaw(DiagonalLaw):
    """The coupled law's coefficients: the closed inverse of the two friction equations.

    ``-c_+ grad(mu~_+) = a N_+ + x (c_- N_+ - c_+ N_-)`` and its mirror, with ``a`` and ``b`` the
    resistances to the solvent and ``x`` the friction between the ions over the driver.
    """

    def salt_diffusion(self) -> Expression:
        """Return ``D~_s = t_- D~_+ + t_+ D~_-``, from the fitted diffusivities."""
        cation, anion = self.ions

        def build() -> Expression:
            positive, negative = self.mobility(cation), self.mobility(anion)
            fitted = [NondimensionalCoefficients.diffusivity(self, name) for name in self.ions]
            return (negative * fitted[0] + positive * fitted[1]) / (positive + negative)

        return self.kept("salt diffusion", build)

    def friction(self) -> Expression:
        """Return ``xi~``, the share of the bulk's resistance that the two ions' friction holds."""
        cation, anion = self.ions

        def build() -> Expression:
            positive, negative = self.mobility(cation), self.mobility(anion)
            total = positive + negative
            return 1.0 / total - 2.0 * positive * negative / (total * total * self.salt_diffusion())

        return self.kept("friction", build)

    def resistances(self) -> tuple[Expression, Expression, Expression]:
        """Return ``a = 1 / D~_+0``, ``b = 1 / D~_-0`` and ``x = xi~ / <c~>``."""
        cation, anion = self.ions

        def total() -> Expression:
            return self.kept("total mobility", lambda: self.mobility(cation) + self.mobility(anion))

        def to_solvent(other: str) -> Expression:
            return 2.0 * self.mobility(other) / (total() * self.salt_diffusion())

        def between() -> Expression:
            # The driver is in mol/L and the concentrations are in units of c_0.
            return self.friction() / (self.driver_M / self.scales.concentration_M)

        return (
            self.kept("a", lambda: to_solvent(anion)),
            self.kept("b", lambda: to_solvent(cation)),
            self.kept("x", between),
        )

    def _determinant(self) -> Expression:
        cation, anion = self.ions
        c = self.concentrations

        def build() -> Expression:
            a, b, x = self.resistances()
            return a * b + x * (a * c[cation] + b * c[anion])

        return self.kept("determinant", build)

    def diffusivity(self, species: str) -> Expression:
        """Return ``L_ii / c~_i``, finite where the ion is absent."""
        cation, _ = self.ions

        def build() -> Expression:
            a, b, x = self.resistances()
            opposite = b if species == cation else a
            return (opposite + x * self.concentrations[species]) / self._determinant()

        return self.kept(f"own {species}", build)

    def coupling(self) -> Expression:
        """Return ``L_+- / (c~_+ c~_-)``, the same in both rows."""
        return self.kept("coupling", lambda: self.resistances()[2] / self._determinant())


@dataclass(frozen=True)
class FrictionlessLaw(FrictionLaw):
    """The coupled law's code with ``xi`` forced to zero and each ion's own mobility."""

    def resistances(self) -> tuple[Expression, Expression, Expression]:
        """Return ``1 / m~_+``, ``1 / m~_-`` and a friction multiplied by zero."""
        cation, anion = self.ions
        _, _, x = super().resistances()
        return (
            self.kept("a0", lambda: 1.0 / self.mobility(cation)),
            self.kept("b0", lambda: 1.0 / self.mobility(anion)),
            self.kept("x0", lambda: 0.0 * x),
        )


def _law(side: Side) -> DiagonalLaw:
    coefficients = side.coefficients
    if not isinstance(coefficients, DiagonalLaw):
        raise TypeError("a term of the spike was built on a model that is not the spike's")
    return coefficients


# -- the parts of each potential's gradient --------------------------------------------------------


def _electric(context: Context, side: Side, species: str) -> Expression:
    law = _law(side)
    valence = float(law.electrolyte.ion(species).valence)
    return valence * context.ops.grad(side.functions[POTENTIAL])


def _steric(context: Context, side: Side, species: str) -> Expression | None:
    law, form = _law(side), context.steric
    if form is None:
        return None
    return law.kept(f"steric {species}", lambda: form(side.variables, law, species))


def _driver_gradient(
    context: Context, law: DiagonalLaw, variables: ConcentrationVariables
) -> Expression:
    def build() -> Expression:
        weights = [context.ops.derivative(law.driver_M, c) for c in variables.values.values()]
        parts = [
            weight * gradient
            for weight, gradient in zip(weights, variables.gradients.values(), strict=True)
        ]
        return parts[0] + parts[1]

    return law.kept("driver gradient", build)


def _permittivity_slope(context: Context, law: DiagonalLaw) -> Expression:
    # The state enters the fitted permittivity through the driver alone, so one derivative in the
    # driver serves both ions.
    if law.permittivity_reads_wall:
        raise UnsupportedCaseSection(
            "The permittivity has a wall fit. The spike's decrement does not take its gradient."
        )
    return law.kept(
        "permittivity slope",
        lambda: context.ops.derivative(law.relative_permittivity(), law.driver_M),
    )


def _field_squared(context: Context, side: Side) -> Expression:
    def build() -> Expression:
        field = context.ops.grad(side.functions[POTENTIAL])
        return context.ops.dot(field, field)

    return _law(side).kept("field squared", build)


def _dielectric(context: Context, side: Side, species: str) -> Expression:
    law, ops, variables = _law(side), context.ops, side.variables

    def build() -> Expression:
        slope = _permittivity_slope(context, law)
        curvature = law.kept("permittivity curvature", lambda: ops.derivative(slope, law.driver_M))
        weight = ops.derivative(law.driver_M, variables.values[species])
        sensitivity = weight * slope
        gradient = weight * curvature * _driver_gradient(context, law, variables)
        if context.inputs.solid is not None:
            sensitivity, gradient = blend_sensitivity(context.inputs.solid, sensitivity, gradient)
        potential = side.functions[POTENTIAL]
        bending = law.kept(
            "bending", lambda: ops.apply(ops.hessian(potential), ops.grad(potential))
        )
        bracket = 2.0 * sensitivity * bending + _field_squared(context, side) * gradient
        return -1.0 / (2.0 * law.screening) * bracket

    return law.kept(f"dielectric {species}", build)


PARTS: Mapping[str, Part] = {NERNST_PLANCK: _electric, STERIC: _steric, DECREMENT: _dielectric}
"""Each part of a potential's gradient, by the term that brings it in force."""


# -- the terms -------------------------------------------------------------------------------------


def _own(part: Part) -> Drift:
    def drift(context: Context, side: Side, species: str) -> Expression | None:
        gradient = part(context, side, species)
        return None if gradient is None else side.coefficients.diffusivity(species) * gradient

    return drift


def _drag(context: Context, side: Side, species: str) -> Expression:
    law = _law(side)
    if not isinstance(law, FrictionLaw):
        raise TypeError("the ions' friction was built on a law without one")
    cation, anion = law.ions
    other = anion if species == cation else cation

    def build() -> Expression:
        # c~_j grad(mu~_j), which stays finite where the other ion is absent.
        names = {term.name for term in context.terms}
        concentration = side.variables.values[other]
        carried = side.variables.gradients[other]
        for name, part in PARTS.items():
            gradient = part(context, side, other) if name in names else None
            if gradient is not None:
                carried = carried + concentration * gradient
        return carried

    return law.coupling() * law.kept(f"drive {other}", build)


def _composition_force(context: Context, side: Side) -> Expression:
    law = _law(side)
    slope, gradient = (
        _permittivity_slope(context, law),
        _driver_gradient(context, law, side.variables),
    )
    force = -0.5 * _field_squared(context, side) * slope * gradient
    solid = context.inputs.solid
    return force if solid is None else (1.0 - solid.chi) * force


def _shown(name: str, equation: str, defines: tuple[str, ...] | None = None) -> Term:
    display = next(each.display for each in COUPLED_TERMS if each.name == name)
    if display is None:
        raise InvalidValueError(f"The term {name!r} has no display record.")
    kept = display.defines if defines is None else defines
    return replace(display, equation=equation, note="", defines=kept)


def _flux_terms(coefficient: str, latex: str) -> dict[str, KernelTerm]:
    # ``latex`` is the row's coefficient on its own driving force, over c_i.
    return {
        NERNST_PLANCK: KernelTerm(
            NERNST_PLANCK,
            "PHY-04",
            _shown(
                NERNST_PLANCK,
                r"\begin{aligned} \nabla \cdot \mathbf{J}_i &= 0, \\ \mathbf{J}_i &= -\bigl["
                rf"{latex} \left( \nabla c_i + \tfrac{{z_i F}}{{R T}} c_i \nabla \phi \right)"
                r"<parts-below>\bigr] \end{aligned}",
            ),
            (Contribution(FLUX, nernst_planck.diffusion),),
            drift=_own(_electric),
            drift_text=f"{coefficient} z_i grad(phi~)",
        ),
        STERIC: KernelTerm(
            STERIC,
            "PHY-05",
            _shown(STERIC, rf"+ {latex}\, \beta_i\, c_i"),
            drift=_own(_steric),
            drift_text=f"{coefficient} beta_i",
        ),
        DECREMENT: KernelTerm(
            DECREMENT,
            "PHY-23",
            _shown(
                DECREMENT,
                rf"+ \tfrac{{1}}{{R T}} {latex}\, c_i \nabla \mu_i^{{\mathrm{{diel}}}}",
                defines=(
                    r"\mu_i^{\mathrm{diel}} = -\tfrac{1}{2} \varepsilon_0 (1 - \chi) "
                    r"\frac{\partial \varepsilon_{r,f}}{\partial c_i} |\nabla \phi|^2",
                ),
            ),
            drift=_own(_dielectric),
            drift_text=f"{coefficient} grad(mu~_ex,i)",
        ),
        DIELECTRIC_FORCE: KernelTerm(
            DIELECTRIC_FORCE,
            "PHY-23",
            _shown(DIELECTRIC_FORCE, r"+ \sum_i \mu_i^{\mathrm{diel}} \nabla c_i", defines=()),
            force=_composition_force,
        ),
    }


DRAG = KernelTerm(
    "Ion\N{EN DASH}ion friction",
    "PHY-04",
    Term(
        "Ion\N{EN DASH}ion friction",
        "PHY-04",
        r"+ L_{ij} \nabla \tilde{\mu}_j",
        joins=NERNST_PLANCK,
        defines=(r"L_{+-} = L_{-+} = \frac{x\, c_+ c_-}{a b + x (a c_+ + b c_-)}",),
    ),
    drift=_drag,
    drift_text="L_ij / c_i grad(mu~_j)",
)
"""The other ion's whole driving force in each ion's flux, over ``c~_i``."""


def _listed(replaced: Mapping[str, KernelTerm], *added: KernelTerm) -> tuple[KernelTerm, ...]:
    return (*(replaced.get(each.name, each) for each in COUPLED_TERMS), *added)


DIAGONAL_TERMS = _listed(_flux_terms("mu_i", r"\mu_i R T"))
COUPLED_LAW_TERMS = _listed(_flux_terms("L_ii / c_i", r"\tfrac{L_{ii}}{c_i}"), DRAG)


def _is_trial(functions: Mapping[str, Expression]) -> bool:
    import ngsolve as ngs

    return isinstance(functions[POTENTIAL], ngs.comp.ProxyFunction)


def _compiled(term: KernelTerm) -> KernelTerm:
    def folded(build: Callable[..., Expression | None]) -> Callable[..., Expression | None]:
        def compiled(*given: object) -> Expression | None:
            found = build(*given)
            return None if found is None else NGSOLVE_OPERATORS.compile(found)

        return compiled

    return replace(
        term,
        contributions=tuple(replace(each, build=folded(each.build)) for each in term.contributions),
        drift=None if term.drift is None else folded(term.drift),
        force=None if term.force is None else folded(term.force),
    )


# -- the models and the mode -----------------------------------------------------------------------


@dataclass(frozen=True)
class DiagonalModel(CoupledModel):
    """C+: ``epnp-ns`` with the diagonal law's coefficients and terms."""

    name: str = DIAGONAL
    terms: tuple[KernelTerm, ...] = DIAGONAL_TERMS

    def coefficients(
        self, variables: ConcentrationVariables, wall_distance_nm: Expression
    ) -> NondimensionalCoefficients:
        """Return the diagonal law's coefficients for a state."""
        return DiagonalLaw(self.electrolyte, self.scales, variables.values, wall_distance_nm)

    def context(
        self, mesh: Mesh, measures: Measures, *, trial: Mapping[str, Expression], **given: Option
    ) -> Context:
        """Return the kernel context of one assembly; on a finished state, its terms compiled.

        The kernel compiles what a solve integrates. The quantities, the current densities and
        the cell Peclet number evaluate their expressions as trees, which walk a shared part once
        for every path to it.
        """
        found = super().context(mesh, measures, trial=trial, **given)
        if _is_trial(trial):
            return found
        return replace(found, terms=tuple(_compiled(term) for term in found.terms))

    def cell_peclet(
        self, state: GridFunction, measures: Measures, wall_distance_nm: Expression, **given: Option
    ) -> dict[str, Expression]:
        """Return ``Pe_K`` per species, compiled; its diffusivity and wind are the model's own."""
        found = super().cell_peclet(state, measures, wall_distance_nm, **given)
        return {name: NGSOLVE_OPERATORS.compile(value) for name, value in found.items()}


@dataclass(frozen=True)
class FrictionModel(DiagonalModel):
    """S: ``epnp-ns`` with the coupled law's coefficients and terms."""

    name: str = COUPLED
    terms: tuple[KernelTerm, ...] = COUPLED_LAW_TERMS

    def coefficients(
        self, variables: ConcentrationVariables, wall_distance_nm: Expression
    ) -> NondimensionalCoefficients:
        """Return the coupled law's coefficients for a state."""
        return FrictionLaw(self.electrolyte, self.scales, variables.values, wall_distance_nm)


@dataclass(frozen=True)
class FrictionlessModel(FrictionModel):
    """S0: S's terms on coefficients whose friction is forced to zero."""

    name: str = FRICTIONLESS

    def coefficients(
        self, variables: ConcentrationVariables, wall_distance_nm: Expression
    ) -> NondimensionalCoefficients:
        """Return the coupled law's coefficients for a state, without its friction."""
        return FrictionlessLaw(self.electrolyte, self.scales, variables.values, wall_distance_nm)


@dataclass(frozen=True)
class StreamlineCrosswind(StreamlineStabilisation):
    """``slcw``: the streamline and the crosswind terms on the transport rows, and no flow term."""

    crosswind: bool = True

    @property
    def name(self) -> str:
        """Registered name of the mode."""
        return STREAMLINE_CROSSWIND


def _declared(terms: tuple[KernelTerm, ...], title: str) -> ModelDeclaration:
    base = declaration(BASE)
    # The kernel hands a term the solid blend under this switch alone, so the law always takes it.
    switches = {**base.switches, "dielectric_gradient_forces": (True,), "log_variables": (False,)}
    return replace(base, switches=switches, kernel_terms=terms, strategies=("none",), title=title)


def register(registrar: Registrar) -> None:
    """Register the spike's three models and its stabilised mode."""
    registrar.written_for(0)
    registrar.model(DIAGONAL, DiagonalModel, _declared(DIAGONAL_TERMS, "Diagonal law"))
    registrar.model(COUPLED, FrictionModel, _declared(COUPLED_LAW_TERMS, "Coupled two-ion law"))
    registrar.model(
        FRICTIONLESS, FrictionlessModel, _declared(COUPLED_LAW_TERMS, "Coupled law, no friction")
    )
    registrar.stabilisation(STREAMLINE_CROSSWIND, StreamlineCrosswind)
