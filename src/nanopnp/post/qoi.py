"""Quantities of interest: current, transport number, EOF, rectification (FR-23)."""

from __future__ import annotations

import logging
import math
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass

from nanopnp.core.constants import FARADAY
from nanopnp.core.errors import EXIT_GATE, ComputedValueError, InvalidValueError, NanopnpError
from nanopnp.core.typing import AssembledForm, Expression, FESpace, GridFunction, Option, Vector
from nanopnp.io.vocabulary import concentration_field_name
from nanopnp.numerics.gates import FieldSampler
from nanopnp.numerics.measures import AXISYMMETRIC, TWO_PI, Measures
from nanopnp.physics import kernel
from nanopnp.physics.coefficients import species_concentrations_SI
from nanopnp.physics.coupled import STABILISATION, coupled_slots
from nanopnp.physics.interface import ModelSolution, TransportModel
from nanopnp.physics.registry import every_term, solves_transport, transport_model
from nanopnp.physics.stabilisation import TRANSPORT_SLOTS
from nanopnp.post.reaction_flux import boundary_reaction_flux

__all__ = [
    "ROUTE_AGREEMENT_TOLERANCE",
    "TRANSPORT_NUMBER_FLOOR",
    "TWO_PI",
    "QuantitiesOfInterest",
    "RouteAgreement",
    "RouteDisagreementError",
    "TermLoads",
    "cis_referenced_bias",
    "conductance",
    "current_densities",
    "extract",
    "indicator_currents",
    "indicator_eof",
    "reaction_flux_currents",
    "rectification",
    "rectification_ratio",
    "report_clamp_activations",
    "resolved_transport_number",
    "term_loads",
    "total_current",
    "transport_number",
    "unresolved",
]

logger = logging.getLogger(__name__)

# NUM-26's declared tolerance, relative: below the |RR - 1| of order 0.1 it protects.
ROUTE_AGREEMENT_TOLERANCE = 1.0e-3

# NUM-27's NOTE on unequal reservoirs: the route check holds the total to this fraction of the
# species currents, so a total below it is not resolved and t+ = I+/I has no value there.
TRANSPORT_NUMBER_FLOOR = ROUTE_AGREEMENT_TOLERANCE


class RouteDisagreementError(NanopnpError):
    """The two current routes disagree beyond tolerance, so no current is reported.

    ``numbers`` holds the relative difference first, and then the tolerance.
    """

    exit_code = EXIT_GATE
    criterion = "agreement of the two current routes"

    def __init__(
        self,
        message: str,
        *,
        relative_difference: float,
        tolerance: float,
        species: str = "",
        rule: Sequence[str] = (),
    ) -> None:
        measured = f"relative difference of {species}" if species else "relative difference"
        self.numbers = (
            (measured, relative_difference),
            ("tolerance", tolerance),
        )
        super().__init__(message, rule=rule)


def _coupled(solution: ModelSolution) -> TransportModel:
    return transport_model(solution)


def _check_indicator_matches(
    solution: ModelSolution, model: TransportModel, space: FESpace
) -> None:
    if space.mesh is not solution.space.mesh:
        raise InvalidValueError(
            "The indicator was built on a different mesh from the solution. grad(psi) is then "
            "evaluated outside its own domain, which returns a plausible number rather than "
            "raising."
        )
    order = int(space.globalorder)
    if order != model.order:
        raise InvalidValueError(
            f"The indicator is order {order}, but {model.name!r} solves at order {model.order}. "
            "grad(psi) is then represented in a coarser space than the flux it is integrated "
            "against. The two current routes then no longer test the same discretisation.",
            rule=("NUM-26",),
        )


def _functions(solution: ModelSolution) -> dict[str, Expression]:
    return {field.name: solution.component(field.name) for field in solution.model.fields}


def _context(
    solution: ModelSolution,
    model: TransportModel,
    measures: Measures,
    functions: Mapping[str, Expression],
    distance: Expression,
    *,
    tests: Mapping[str, Expression] | None = None,
) -> kernel.Context:
    return model.context(
        solution.space.mesh,
        measures,
        trial=functions,
        tests=tests,
        wall_distance_nm=distance,
        solid_fraction=solution.solid_fraction,
        solid_fraction_gradient=solution.solid_fraction_gradient,
    )


def _slots(
    model: TransportModel, functions: Mapping[str, Expression]
) -> dict[tuple[str, str | None], kernel.Slot]:
    return {
        (slot.family, slot.species): slot
        for slot in coupled_slots(model.species, functions, None, ())
    }


def current_densities(solution: ModelSolution) -> dict[str, Expression]:
    """Return each species' current density in A/m^2, by the flux bracket the residual assembles.

    Each is ``z_i F`` times the species' flux, the negated sum of its flux slot's contributions
    with every term in force and no stabilisation, zero where no term adds to the slot; empty for
    a model that solves no transport.
    """
    import ngsolve as ngs

    if not solves_transport(solution.model) or not solution.model.species:
        return {}
    model = _coupled(solution)
    functions = _functions(solution)
    context = _context(
        solution,
        model,
        AXISYMMETRIC.at_order(model.order),
        functions,
        solution.wall_distance_nm,
    )
    slots = _slots(model, functions)
    densities: dict[str, Expression] = {}
    for name in model.species:
        flux = kernel.contributions(context.terms, slots[(kernel.FLUX, name)], context)
        if flux is None:
            # The residual assembles no flux for the species; a field per species keeps the
            # fields file's rule that each concentration has its density.
            densities[name] = ngs.CoefficientFunction((0.0, 0.0))
            continue
        valence = float(model.electrolyte.ion(name).valence)
        densities[name] = -(valence * FARADAY * model.scales.flux_mol_m2_s) * flux
    return densities


def _indicator_integrals(
    solution: ModelSolution,
    measures: Measures,
    indicator: GridFunction,
    families: Sequence[str],
    distance: Expression,
) -> dict[str, float]:
    model = _coupled(solution)
    mesh = solution.space.mesh
    functions = _functions(solution)
    context = _context(
        solution,
        model,
        measures,
        functions,
        distance,
        tests={concentration_field_name(name): indicator for name in model.species},
    )
    slots = _slots(model, functions)
    scale = measures.azimuthal_factor * model.scales.current_A
    currents: dict[str, float] = {}
    for name in model.species:
        valence = float(model.electrolyte.ion(name).valence)
        total = 0.0
        for family in families:
            slot = slots[(family, name)]
            integrand = kernel.integrand(context.terms, slot, context)
            if integrand is None:
                continue
            total += measures.integrate(
                integrand,
                mesh,
                singular=slot.singular,
                extra_order=slot.extra_order,
                definedon=context.fluid,
                what=f"the indicator {family} term of {name!r}",
            )
        currents[name] = valence * scale * total
    return currents


def indicator_currents(
    solution: ModelSolution,
    measures: Measures,
    indicator: GridFunction,
    *,
    wall_distance_nm: Expression | None = None,
    stabilisation: Mapping[str, float] | None = None,
) -> dict[str, float]:
    """Return the per-species current in amperes by the indicator form.

    Each species' current is its ``flux`` slot closed with ``psi`` in place of the test
    function, plus its stabilisation contribution.

    Parameters
    ----------
    stabilisation
        The per-species stabilisation contribution; defaults to measuring it here.

    Raises
    ------
    InvalidValueError
        If the indicator is not on this solution's mesh and element order.
    """
    model = _coupled(solution)
    _check_indicator_matches(solution, model, indicator.space)
    distance = solution.wall_distance_nm if wall_distance_nm is None else wall_distance_nm
    if stabilisation is None:
        stabilisation = stabilisation_currents(
            solution, measures, indicator, wall_distance_nm=distance
        )
    fluxes = _indicator_integrals(solution, measures, indicator, (kernel.FLUX,), distance)
    # The reaction flux carries the stabilisation term, so this route must.
    currents = {name: fluxes[name] + stabilisation[name] for name in model.species}
    logger.debug("indicator currents (A): %s", currents)
    return currents


def stabilisation_currents(
    solution: ModelSolution,
    measures: Measures,
    indicator: GridFunction,
    *,
    wall_distance_nm: Expression | None = None,
) -> dict[str, float]:
    """Return each species' stabilisation contribution to the current, in amperes."""
    model = _coupled(solution)
    _check_indicator_matches(solution, model, indicator.space)
    distance = solution.wall_distance_nm if wall_distance_nm is None else wall_distance_nm
    contributions = _indicator_integrals(solution, measures, indicator, TRANSPORT_SLOTS, distance)
    logger.debug(
        "stabilisation currents in %r (A): %s", model.stabilisation_model.name, contributions
    )
    return contributions


@dataclass(frozen=True)
class TermLoads:
    """The current of each term of each ion's flux, as a vector over the indicators of a space.

    Parameters
    ----------
    space
        The space the indicators are in.
    loads
        By species and by the name of the term's part, the vector whose product with an
        indicator's is the current in amperes. The stabilisation has one of its own, where the
        model assembles it.
    """

    space: FESpace
    loads: Mapping[str, Mapping[str, Vector]]

    def currents(self, indicator: GridFunction) -> dict[str, dict[str, float]]:
        """Return each term's current through ``indicator``'s band, by species, in amperes.

        Raises
        ------
        InvalidValueError
            If the indicator is in another space than the vectors were assembled over.
        """
        space = indicator.space
        if space.mesh is not self.space.mesh or (space.ndof, space.globalorder) != (
            self.space.ndof,
            self.space.globalorder,
        ):
            raise InvalidValueError(
                "The indicator is not in the space that the terms' currents were assembled over. "
                "Build both on one mesh, at one element order, over the same domains.",
                rule=("NUM-24",),
            )
        return {
            species: {name: float(indicator.vec.InnerProduct(load)) for name, load in loads.items()}
            for species, loads in self.loads.items()
        }


def term_loads(
    solution: ModelSolution,
    measures: Measures,
    space: FESpace,
    *,
    wall_distance_nm: Expression | None = None,
) -> TermLoads:
    """Assemble the current of each term in force over ``space``, an indicator's own.

    Each term's is its own contribution to the flux slot, closed with the space's test function
    and integrated by the rule of :func:`indicator_currents`, whose value the terms' add up to.
    Only that sum is conserved from section to section; a term's own current is not.

    Raises
    ------
    InvalidValueError
        If the space is not on this solution's mesh and element order.
    ComputedValueError
        On a value that is not finite.
    """
    import ngsolve as ngs

    model = _coupled(solution)
    _check_indicator_matches(solution, model, space)
    functions = _functions(solution)
    context = _context(
        solution,
        model,
        measures,
        functions,
        solution.wall_distance_nm if wall_distance_nm is None else wall_distance_nm,
        tests={concentration_field_name(name): space.TestFunction() for name in model.species},
    )
    slots = _slots(model, functions)
    parts = kernel.part_names(every_term(model.name, context.terms))
    scale = measures.azimuthal_factor * model.scales.current_A

    def assembled(
        what: str, factor: float, pieces: Sequence[tuple[Expression, kernel.Slot]]
    ) -> Vector:
        form = ngs.LinearForm(space)
        for integrand, slot in pieces:
            order = measures.integration_order(singular=slot.singular, extra=slot.extra_order)
            form += measures.volume(integrand, rule_order=order, definedon=context.fluid)
        form.Assemble()
        form.vec.data = factor * form.vec
        if not math.isfinite(form.vec.Norm()):
            raise ComputedValueError(f"The current of {what} is not finite.", rule=("NUM-24",))
        return form.vec

    loads: dict[str, dict[str, Vector]] = {}
    for species in model.species:
        factor = scale * float(model.electrolyte.ion(species).valence)
        flux = slots[(kernel.FLUX, species)]
        found: dict[str, Vector] = {}
        for term in context.terms:
            integrand = kernel.term_integrand(term, flux, context)
            if integrand is not None:
                name = parts[term.name]
                found[name] = assembled(f"{name}, for {species},", factor, [(integrand, flux)])
        stabilising = [
            (integrand, slot)
            for slot in (slots[(family, species)] for family in TRANSPORT_SLOTS)
            if (integrand := kernel.integrand(context.terms, slot, context)) is not None
        ]
        if stabilising:
            found[STABILISATION] = assembled(
                f"the stabilisation, for {species},", factor, stabilising
            )
        loads[species] = found
    return TermLoads(space, loads)


def indicator_eof(solution: ModelSolution, measures: Measures, indicator: GridFunction) -> float:
    """Return the electro-osmotic flow rate in m^3/s by the indicator form."""
    import ngsolve as ngs

    model = _coupled(solution)
    if not model.flow:
        raise InvalidValueError(
            f"{model.name!r} solves no flow block, so it has no Q_EOF to report. Enable the "
            "flow, or read the current only.",
            case_paths=("physics.model",),
        )
    _check_indicator_matches(solution, model, indicator.space)
    mesh = solution.space.mesh
    integral = measures.integrate(
        solution.velocity * ngs.grad(indicator),
        mesh,
        definedon=mesh.Materials(model.fluid),
        what="the indicator volumetric flow",
    )
    return measures.azimuthal_factor * model.scales.volumetric_flow_m3_s * integral


def reaction_flux_currents(
    solution: ModelSolution,
    boundary: str = "cis",
    *,
    measures: Measures,
    load_form: AssembledForm | None = None,
) -> dict[str, float]:
    """Return the per-species current in amperes by the reaction flux.

    Parameters
    ----------
    boundary
        The electrode the current is referenced to; cis by this module's sign convention.
    measures
        The measure the solution was solved under; it sets the restored azimuthal factor.

    Raises
    ------
    InvalidValueError
        If the solution carries no residual form, or its mesh is not of the measure's dimension.
    """
    measures.require_dimension(solution.space.mesh)
    model = _coupled(solution)
    if solution.residual is None:
        raise InvalidValueError(
            "This solution carries no residual form, so the reaction flux cannot be taken "
            "from it. Solve through the model's own solve, which records it.",
            rule=("NUM-25",),
        )
    names = [field.name for field in model.fields]
    scale = measures.azimuthal_factor * model.scales.current_A
    currents: dict[str, float] = {}
    for species in model.species:
        block = names.index(concentration_field_name(species))
        flux = boundary_reaction_flux(
            solution.residual,
            solution.state,
            boundary,
            component=block,
            load_form=load_form,
        )
        valence = float(model.electrolyte.ion(species).valence)
        currents[species] = valence * scale * flux
    logger.debug("reaction-flux currents (A) on %r: %s", boundary, currents)
    return currents


def total_current(currents: Mapping[str, float]) -> float:
    """Return the total ionic current, the sum of the per-species currents."""
    return math.fsum(currents.values())


def transport_number(currents: Mapping[str, float], cations: Iterable[str]) -> float:
    """Return the transport number ``t+ = I+ / (I+ + I-)``.

    Raises
    ------
    InvalidValueError
        If ``cations`` names an unknown species.
    ComputedValueError
        If the total current vanishes.
    """
    cation_A = _cation_current(currents, cations)
    total = total_current(currents)
    if total == 0.0:
        raise ComputedValueError("The transport number is undefined at zero total current.")
    return cation_A / total


def _cation_current(currents: Mapping[str, float], cations: Iterable[str]) -> float:
    named = list(cations)
    unknown = sorted(set(named) - set(currents))
    if unknown:
        raise InvalidValueError(
            f"There is no current for {', '.join(unknown)}. The currents are for "
            f"{', '.join(sorted(currents))}."
        )
    return math.fsum(currents[name] for name in named)


def resolved_transport_number(
    currents: Mapping[str, float],
    cations: Iterable[str],
    *,
    floor: float = TRANSPORT_NUMBER_FLOOR,
) -> float | None:
    """Return ``t+``, or None where the total is below ``floor`` of the summed species currents.

    For differing reservoirs, where the total vanishes at the reversal potential while each
    species still carries a current: there ``t+`` is a ratio over the solve's error in the total.

    Raises
    ------
    InvalidValueError
        If ``cations`` names an unknown species.
    """
    cation_A = _cation_current(currents, cations)
    if unresolved(currents, floor=floor):
        return None
    return cation_A / total_current(currents)


def unresolved(currents: Mapping[str, float], *, floor: float = TRANSPORT_NUMBER_FLOOR) -> bool:
    """Return whether the total is at most ``floor`` of the summed species currents."""
    summed = math.fsum(abs(value) for value in currents.values())
    return abs(total_current(currents)) <= floor * summed


def rectification_ratio(current_plus_A: float, current_minus_A: float) -> float:
    """Return the rectification ratio ``RR = |I(+V)| / |I(-V)|``."""
    if current_minus_A == 0.0:
        raise ComputedValueError("The rectification ratio is undefined at zero reverse current.")
    return abs(current_plus_A) / abs(current_minus_A)


def cis_referenced_bias(bias_V: float, ground: str) -> float:
    """Return a case's bias as the current convention reads it, ``phi_trans - phi_cis``."""
    if ground == "cis":
        return bias_V
    if ground == "trans":
        return -bias_V
    raise InvalidValueError(
        f"ground={ground!r} must be 'cis' or 'trans'.",
        case_paths=("boundary_conditions.ground",),
    )


def conductance(current_A: float, bias_V: float) -> float:
    """Return the chord conductance ``G = I / V_bias`` in siemens; refuse a zero bias."""
    if bias_V == 0.0:
        raise InvalidValueError("The conductance is undefined at zero bias.")
    return current_A / bias_V


@dataclass(frozen=True)
class RouteAgreement:
    """How far apart the indicator and reaction-flux currents are on one solution."""

    indicator_A: float
    reaction_A: float
    scale_A: float | None = None
    """The current the difference is relative to; None takes the larger of the two."""

    @property
    def relative_difference(self) -> float:
        """Return ``|I_psi - I_reaction|`` over the scale, or 0 if it vanishes."""
        if not (math.isfinite(self.indicator_A) and math.isfinite(self.reaction_A)):
            return math.inf
        scale = (
            max(abs(self.indicator_A), abs(self.reaction_A))
            if self.scale_A is None
            else self.scale_A
        )
        if scale == 0.0:
            return 0.0
        return abs(self.indicator_A - self.reaction_A) / scale

    def check(self, tolerance: float = ROUTE_AGREEMENT_TOLERANCE) -> None:
        """Assert that the two current routes agree; RouteDisagreementError otherwise."""
        difference = self.relative_difference
        # ``not <=`` so that NaN fails the gate.
        if not difference <= tolerance:
            # Referencing the reaction flux to trans negates it exactly.
            opposite = (
                # NUM-25
                " They are opposite in sign and close in magnitude. That is what a reaction "
                "flux referenced to the *other* electrode looks like. psi is 1 on cis, "
                "so take the reaction flux on cis too."
                if self.indicator_A * self.reaction_A < 0.0
                else ""
            )
            raise RouteDisagreementError(
                f"The indicator current is {self.indicator_A:.6e} A, and the reaction flux is "
                f"{self.reaction_A:.6e} A. Their relative difference is "
                f"{difference:.3e}, against a declared tolerance of {tolerance:.3e}. One of the "
                f"two is wrong.{opposite} A difference of this size can manufacture or erase the "
                "rectification signal.",
                relative_difference=difference,
                tolerance=tolerance,
                rule=("NUM-24", "NUM-25", "NUM-23", "RSK-03"),
            )
        logger.debug("current routes agree to %.3e", difference)

    def summary(self) -> dict[str, float]:
        """Return the pair and their difference, for the manifest."""
        record = {
            "indicator_A": self.indicator_A,
            "reaction_A": self.reaction_A,
            "relative_difference": self.relative_difference,
        }
        if self.scale_A is not None:
            record["scale_A"] = self.scale_A
        return record


def _check_species_routes(
    indicator: Mapping[str, float],
    reaction: Mapping[str, float],
    *,
    tolerance: float,
    scale_A: float | None = None,
) -> None:
    scale = abs(math.fsum(indicator.values())) if scale_A is None else scale_A
    if scale == 0.0:
        return
    for species, value in indicator.items():
        other = reaction[species]
        difference = abs(value - other) / scale
        # ``not <=`` so that a NaN route fails.
        if not difference <= tolerance:
            raise RouteDisagreementError(
                f"The two current routes disagree on {species!r}. The indicator gives "
                f"{value:.6e} A and the reaction flux {other:.6e} A. The "
                f"difference is {difference:.3e} of "
                f"{'the total' if scale_A is None else 'the scale'} current, against a declared "
                f"tolerance of {tolerance:.3e}. The totals can still agree. Two per-species "
                "errors that cancel leave the current right and the transport number wrong.",
                relative_difference=difference,
                tolerance=tolerance,
                species=species,
                rule=("NUM-24", "NUM-25", "NUM-27"),
            )


@dataclass(frozen=True)
class QuantitiesOfInterest:
    """The quantities of one converged solution, in SI units."""

    bias_V: float
    currents_A: Mapping[str, float]
    current_A: float
    transport_number: float | None
    conductance_S: float | None
    eof_m3_s: float | None
    agreement: RouteAgreement | None
    stabilisation_currents_A: Mapping[str, float] | None = None

    clamp_activations: int | None = None

    def summary(self) -> dict[str, Option]:
        """Return every quantity, for logs and the provenance manifest."""
        record: dict[str, Option] = {
            "bias_V": self.bias_V,
            "currents_A": dict(self.currents_A),
            "current_A": self.current_A,
            "transport_number": self.transport_number,
            "conductance_S": self.conductance_S,
            "eof_m3_s": self.eof_m3_s,
            "stabilisation_currents_A": (
                None
                if self.stabilisation_currents_A is None
                else dict(self.stabilisation_currents_A)
            ),
            "clamp_activations": self.clamp_activations,
            "two_pi_included": True,
            # FR-25: a skipped NUM-26 check is a switch away from the default.
            "routes_checked": self.agreement is not None,
        }
        if self.agreement is not None:
            record["route_agreement"] = self.agreement.summary()
        return record


def extract(  # noqa: PLR0913
    solution: ModelSolution,
    measures: Measures,
    indicator: GridFunction,
    *,
    bias_V: float,
    boundary: str = "cis",
    wall_distance_nm: Expression | None = None,
    load_form: AssembledForm | None = None,
    tolerance: float = ROUTE_AGREEMENT_TOLERANCE,
    check_routes: bool = True,
    equal_reservoirs: bool = True,
) -> QuantitiesOfInterest:
    """Return every quantity of one converged solution, in SI units.

    Parameters
    ----------
    bias_V
        Bias phi_trans - phi_cis, in volts; at zero bias the conductance and t+ are None, and so
        they are where the model has no term that drives a current between equal reservoirs.
    check_routes
        Whether to check the second route; False skips it, a recorded deviation.
    equal_reservoirs
        False where the reservoirs differ: the current at zero bias is then no round-off, the
        routes are checked relative to the largest species current too, ``G`` is None, and t+
        is None where the total is at most :data:`TRANSPORT_NUMBER_FLOOR` of the summed
        species currents.

    Without migration, a term that still drives a current may carry both ions and next to no net
    current, so the routes are checked and t+ is reported as where the reservoirs differ, and ``G``
    is None where that total is not resolved.

    Raises
    ------
    RouteDisagreementError
        If the routes disagree beyond tolerance.
    """
    model = _coupled(solution)
    # Measured once: it enters the currents and is also reported, as section 7.4 subtracts it.
    stabilisation = stabilisation_currents(
        solution, measures, indicator, wall_distance_nm=wall_distance_nm
    )
    currents = indicator_currents(
        solution,
        measures,
        indicator,
        wall_distance_nm=wall_distance_nm,
        stabilisation=stabilisation,
    )
    current = total_current(currents)

    # With nothing to drive a current both routes are round-off, so their relative difference is of
    # order one.
    equilibrium = equal_reservoirs and (bias_V == 0.0 or model.undriven)
    # The total vanishes at E_rev, or under a force on the water, while each species carries one.
    by_species = not equal_reservoirs or not model.migration
    scale_A = (
        max(abs(current), *(abs(value) for value in currents.values())) if by_species else None
    )
    agreement: RouteAgreement | None = None
    if check_routes and equilibrium:
        # NUM-26 for the route check, NUM-24 for the indicator
        logger.info(
            "%s: the route check is not applied, both currents being round-off "
            "(%.3e A by the domain indicator).",
            "Zero bias" if bias_V == 0.0 else "Nothing drives an ion",
            current,
        )
    elif check_routes:
        reaction = reaction_flux_currents(
            solution, boundary, measures=measures, load_form=load_form
        )
        agreement = RouteAgreement(
            indicator_A=current, reaction_A=total_current(reaction), scale_A=scale_A
        )
        agreement.check(tolerance)
        # Two errors that cancel in the sum would pass the total and invert the transport number.
        _check_species_routes(currents, reaction, tolerance=tolerance, scale_A=scale_A)

    clamped = report_clamp_activations(solution, measures)

    cations = [ion.name for ion in model.electrolyte.species if ion.valence > 0]
    if equilibrium:
        transport: float | None = None
    elif by_species:
        transport = resolved_transport_number(currents, cations)
    else:
        transport = transport_number(currents, cations)
    chord = equal_reservoirs and not equilibrium and not (by_species and unresolved(currents))
    return QuantitiesOfInterest(
        bias_V=bias_V,
        currents_A=currents,
        current_A=current,
        transport_number=transport,
        conductance_S=conductance(current, bias_V) if chord else None,
        eof_m3_s=indicator_eof(solution, measures, indicator) if model.flow else None,
        agreement=agreement,
        stabilisation_currents_A=stabilisation,
        clamp_activations=clamped,
    )


def report_clamp_activations(solution: ModelSolution, measures: Measures) -> int:
    """Log every clamp activation over a converged solution and return the count.

    Parameters
    ----------
    solution
        A converged solution of a coupled model.
    """
    model = _coupled(solution)
    sampler = FieldSampler.shared(
        solution.space.mesh, coordinates=measures.coordinate_names, materials=model.fluid
    )
    variables = model.concentration_variables(_functions(solution))
    concentrations_SI = species_concentrations_SI(model.scales, variables.values)
    sampled = [sampler.evaluate(concentrations_SI[name]) for name in model.species]
    coordinates = [tuple(map(float, point)) for point in sampler.points]
    return model.electrolyte.report_clamp_activations(sampled, coordinates=coordinates)


def rectification(forward: QuantitiesOfInterest, reverse: QuantitiesOfInterest) -> float:
    """Return the rectification ratio of a matched pair of opposite biases.

    Raises
    ------
    ComputedValueError
        If either total is round-off or too small beside the species currents to resolve.
    """
    if not forward.bias_V > 0.0:
        raise InvalidValueError(
            f"The biases are forward={forward.bias_V} V and reverse={reverse.bias_V} V. "
            "'forward' must be the positive bias. RR is |I(+V)|/|I(-V)|, so a swapped pair "
            "returns the reciprocal and inverts the rectification direction with no other "
            "symptom."
        )
    if not forward.bias_V * reverse.bias_V < 0.0:
        raise InvalidValueError(
            f"The biases are {forward.bias_V} V and {reverse.bias_V} V. A rectification ratio "
            "compares opposite biases."
        )
    for point in (forward, reverse):
        # A transport number is None under a bias only where nothing drives the current or its
        # total is unresolved.
        if point.transport_number is None or unresolved(point.currents_A):
            raise ComputedValueError(
                f"The current at {point.bias_V} V is {point.current_A:.3e} A. It is round-off, or "
                "too small beside the currents of the ions to resolve, so a rectification ratio "
                "of it means nothing.",
                rule=("NUM-27",),
            )
    return rectification_ratio(forward.current_A, reverse.current_A)
