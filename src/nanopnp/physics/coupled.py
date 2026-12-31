"""The coupled models' terms and slots: today's integrals of ``pnp``, ``pnp-ns`` and ``epnp-ns``."""

from __future__ import annotations

from collections.abc import Collection, Mapping, Sequence
from dataclasses import replace

from nanopnp.core.errors import UnknownNameError
from nanopnp.core.typing import Expression
from nanopnp.io.switches import Switch, governing
from nanopnp.io.vocabulary import (
    POTENTIAL,
    PRESSURE,
    PRESSURE_MEAN,
    VELOCITY,
    concentration_field_name,
)
from nanopnp.physics import flow, nernst_planck, poisson
from nanopnp.physics.kernel import FLUX, FORCE, Close, Context, Contribution, KernelTerm, Slot
from nanopnp.physics.operators import divergence, hoop, strain
from nanopnp.physics.poisson import dot_test_gradient, potential_slots, times_test
from nanopnp.physics.stabilisation import (
    CROSSWIND_BONUS_ORDER,
    FLOW_BONUS_ORDER,
    STREAMLINE_BONUS_ORDER,
    flow_contribution,
    transport_contribution,
)
from nanopnp.physics.terms import (
    CLASSICAL,
    EPNP_NS_TERMS,
    PORE_CHARGE_FORCE_RECORD,
    WITHOUT_FLOW,
    Term,
)

__all__ = [
    "BODY_FORCE",
    "COUPLED_TERMS",
    "DENSITY_CONTINUITY",
    "DIELECTRIC_DECREMENT",
    "DIELECTRIC_FORCE",
    "EPNP_NS",
    "MAXWELL_FORCES",
    "MIGRATION",
    "MOMENTUM",
    "PNP",
    "PNP_NS",
    "PORE_CHARGE_FORCE",
    "PRESSURE_CONSTRAINT",
    "SOURCES",
    "STABILISATION",
    "UNDRIVING",
    "VARIABLE_DENSITY",
    "applies_force",
    "coupled_slots",
    "equations_of",
    "slot_families",
    "switch_equation",
    "term",
    "variant",
]

BODY_FORCE = "Body force"
MIGRATION = "Migration"
MOMENTUM = "Momentum"
DIELECTRIC_FORCE = "Dielectric-gradient force"
PRESSURE_CONSTRAINT = "Pressure constraint"
STABILISATION = "Stabilisation"
SOURCES = "Sources"
VARIABLE_DENSITY = "Variable density"
DENSITY_CONTINUITY = flow.DENSITY_CONTINUITY
PORE_CHARGE_FORCE = "Pore-charge force"
DIELECTRIC_DECREMENT = "Dielectric decrement"


def _dot_test(total: Expression, context: Context) -> Expression:
    return context.ops.dot(total, context.tests[context.require_field()])


def _negated_flux(total: Expression, context: Context) -> Expression:
    return -dot_test_gradient(total, context)


def _identity(total: Expression, context: Context) -> Expression:
    del context
    return total


def _strain_of_test(total: Expression, context: Context) -> Expression:
    return context.ops.inner(total, strain(context.ops, context.tests[VELOCITY]))


def _hoop_of_test(total: Expression, context: Context) -> Expression:
    part = hoop(context.ops, context.geometry, context.tests[VELOCITY])
    if part is None:
        raise RuntimeError("the hoop slot was closed without a radial direction")
    return total * part


def _divergence_of_test(total: Expression, context: Context) -> Expression:
    return total * divergence(context.ops, context.geometry, context.tests[VELOCITY])


def _continuity_test(total: Expression, context: Context) -> Expression:
    return -context.tests[PRESSURE] * total


def _force_on_test(total: Expression, context: Context) -> Expression:
    return -context.ops.dot(total, context.tests[VELOCITY])


def _source_close(field: str) -> Close:
    return _dot_test if field == VELOCITY else times_test


def coupled_slots(
    species: Sequence[str],
    fields: Collection[str],
    fixed_charge_rule: int | None,
    sources: Collection[str],
) -> tuple[Slot, ...]:
    """Return the coupled residual's slots in assembly order, those of absent fields left out.

    Parameters
    ----------
    fields
        The fields the model solves.
    fixed_charge_rule
        The fixed charge's own rule, or None for the estimated one.
    sources
        The fields a manufactured source is given for.
    """
    slots = list(potential_slots(fixed_charge_rule))
    for name in species:
        field = concentration_field_name(name)
        slots += [
            Slot(FLUX, field, "fluid", _negated_flux, species=name),
            Slot(
                "streamline",
                field,
                "fluid",
                _identity,
                extra_order=STREAMLINE_BONUS_ORDER,
                species=name,
            ),
            Slot(
                "crosswind",
                field,
                "fluid",
                _identity,
                extra_order=CROSSWIND_BONUS_ORDER,
                species=name,
            ),
        ]
    slots += [
        Slot("momentum.viscous", VELOCITY, "fluid", _strain_of_test),
        Slot("momentum.hoop", VELOCITY, "fluid", _hoop_of_test, singular=True),
        Slot("momentum.pressure", VELOCITY, "fluid", _divergence_of_test, singular=True),
        Slot("continuity", PRESSURE, "fluid", _continuity_test, singular=True),
        Slot(FORCE, VELOCITY, "fluid", _force_on_test),
        Slot("constraint", PRESSURE_MEAN, "fluid", _identity),
        Slot("flow.gls_momentum", VELOCITY, "fluid", _identity, extra_order=FLOW_BONUS_ORDER),
        Slot("flow.gls_pressure", PRESSURE, "fluid", _identity, extra_order=FLOW_BONUS_ORDER),
        Slot(
            "flow.grad_div",
            VELOCITY,
            "fluid",
            _identity,
            extra_order=FLOW_BONUS_ORDER,
            singular=True,
        ),
    ]
    slots += [
        Slot(
            "source",
            field,
            "omega" if field == POTENTIAL else "fluid",
            _source_close(field),
            per_field=True,
        )
        for field in fields
        if field in sources
    ]
    return tuple(slot for slot in slots if slot.test in fields)


def slot_families(species: Sequence[str], fields: Collection[str]) -> frozenset[str]:
    """Return the slot families of a coupled model that solves ``fields`` for ``species``.

    A term fits the model only where every family it adds to is among them.
    """
    return frozenset(slot.family for slot in coupled_slots(species, fields, None, ()))


def equations_of(term: KernelTerm) -> tuple[str, ...]:
    """Return the essential terms whose equations ``term`` adds to, in the models' order.

    A term adds to an equation where one of its slots takes the equation's test function; one that
    adds to no slot, as a density read by the others, adds to none.
    """
    every = (POTENTIAL, concentration_field_name("x"), VELOCITY, PRESSURE)
    tested = {slot.family: slot.test for slot in coupled_slots(("x",), every, None, ())}

    def fields(each: KernelTerm) -> set[str]:
        return {tested[family] for family in each.slots if family in tested}

    return tuple(
        each.name for each in COUPLED_TERMS if each.essential and fields(each) & fields(term)
    )


def applies_force(term: KernelTerm) -> bool:
    """Return whether a term adds to the force that the momentum's right side writes.

    A part of the momentum's left side, as the inertia, is written there and is no such force.
    """
    left = term.display is not None and term.display.joins == MOMENTUM and term.display.left
    return FORCE in term.slots and not left


def switch_equation(record: Switch) -> str | None:
    """Return the essential term whose equation a switch is set at, or None for one of no term.

    It is the momentum's where the switch changes the momentum, or changes no equation but a
    property: the flow's own switch, which such a switch needs, is set there too.
    """
    if not record.terms:
        return None
    changed = [
        name for each in COUPLED_TERMS if each.name in record.terms for name in equations_of(each)
    ]
    return MOMENTUM if MOMENTUM in changed or not changed else changed[0]


def _source(context: Context) -> Expression | None:
    source = context.inputs.sources.get(context.require_field())
    return None if source is None else -source


def _display(name: str) -> Term:
    for term in EPNP_NS_TERMS:
        if term.name == name:
            return term
    raise UnknownNameError(f"EPNP_NS_TERMS holds no display term {name!r}.")


_NERNST_PLANCK = "Nernst\N{EN DASH}Planck"

COUPLED_TERMS: tuple[KernelTerm, ...] = (
    KernelTerm(
        "Poisson",
        "PHY-03",
        _display("Poisson"),
        (
            Contribution("poisson.stiffness", poisson.permittivity_flux),
            Contribution("poisson.mobile_charge", poisson.mobile_charge),
            Contribution("poisson.fixed_charge", poisson.fixed_charge),
            Contribution("poisson.surface_charge", poisson.surface_charge),
        ),
        verified_by="VER-18",
        essential=True,
    ),
    KernelTerm(
        _NERNST_PLANCK,
        "PHY-04",
        _display(_NERNST_PLANCK),
        (Contribution(FLUX, nernst_planck.diffusion),),
        verified_by="VER-16",
        essential=True,
    ),
    KernelTerm(
        MIGRATION,
        "PHY-04",
        _display(MIGRATION),
        drift=nernst_planck.migration_drift,
        drift_text="z_i mu_i grad(phi~)",
        verified_by="VER-16",
    ),
    KernelTerm(
        "Steric flux",
        "PHY-05",
        _display("Steric flux"),
        drift=nernst_planck.steric_drift,
        drift_text="D_i beta_i",
        verified_by="VER-18",
    ),
    KernelTerm(
        "Advection",
        "PHY-04",
        _display("Advection"),
        drift=nernst_planck.advection_drift,
        drift_text="- Pe u~",
        verified_by="VER-18",
    ),
    KernelTerm(
        DIELECTRIC_DECREMENT,
        "PHY-23",
        _display(DIELECTRIC_DECREMENT),
        drift=nernst_planck.decrement_drift,
        drift_text="D_i grad(mu~_ex,i)",
        verified_by="VER-98",
    ),
    KernelTerm(
        "Momentum",
        "PHY-07",
        _display("Momentum"),
        (
            Contribution("momentum.viscous", flow.viscous_stress),
            Contribution("momentum.hoop", flow.hoop_stress),
            Contribution("momentum.pressure", flow.pressure),
        ),
        verified_by="VER-18",
        essential=True,
    ),
    KernelTerm(
        "Inertia", "NUM-04", _display("Inertia"), force=flow.inertia_force, verified_by="VER-18"
    ),
    KernelTerm(
        "Velocity continuity",
        "NUM-04",
        _display("Velocity continuity"),
        (Contribution("continuity", flow.continuity),),
        verified_by="VER-18",
        essential=True,
    ),
    KernelTerm(VARIABLE_DENSITY, "NUM-04", _display(VARIABLE_DENSITY), verified_by="VER-18"),
    KernelTerm(
        DENSITY_CONTINUITY,
        "PHY-07",
        _display(DENSITY_CONTINUITY),
        (Contribution("continuity", flow.density_continuity),),
        verified_by="VER-18",
    ),
    KernelTerm(
        BODY_FORCE, "PHY-08", _display(BODY_FORCE), force=flow.ionic_force, verified_by="VER-18"
    ),
    KernelTerm(
        DIELECTRIC_FORCE,
        "PHY-23",
        _display(DIELECTRIC_FORCE),
        force=flow.dielectric_force,
        verified_by="VER-98",
    ),
    KernelTerm("Corrections", "PHY-10", _display("Corrections"), verified_by="VER-99"),
    KernelTerm(
        PRESSURE_CONSTRAINT,
        "NUM-04",
        contributions=(Contribution("constraint", flow.pressure_constraint),),
        verified_by="VER-18",
    ),
    KernelTerm(
        STABILISATION,
        "NUM-11",
        contributions=(
            Contribution("streamline", transport_contribution("streamline")),
            Contribution("crosswind", transport_contribution("crosswind")),
            Contribution("flow.gls_momentum", flow_contribution("flow.gls_momentum")),
            Contribution("flow.gls_pressure", flow_contribution("flow.gls_pressure")),
            Contribution("flow.grad_div", flow_contribution("flow.grad_div")),
        ),
        verified_by="VER-42",
    ),
    KernelTerm(
        SOURCES, "VER-18", contributions=(Contribution("source", _source),), verified_by="VER-18"
    ),
)
"""The coupled models' terms: ``EPNP_NS_TERMS``' records in order, then three of the kernel's."""


def term(name: str) -> KernelTerm:
    """Return the coupled term named ``name``; refuse a name, naming the terms."""
    for each in COUPLED_TERMS:
        if each.name == name:
            return each
    known = ", ".join(each.name for each in COUPLED_TERMS)
    raise UnknownNameError(f"There is no coupled term {name!r}. The terms are {known}.")


def variant(
    terms: Sequence[KernelTerm],
    *,
    without: Collection[str] = (),
    displays: Mapping[str, Term] | None = None,
    cases: Mapping[str, str] | None = None,
) -> tuple[KernelTerm, ...]:
    """Return ``terms`` without those named, each one ``displays`` names written as its record.

    A rebuilt term takes the record's name, clause and display and keeps its own contributions,
    drift and force; a term ``cases`` names takes that analytic case.
    """
    shown = dict(displays or {})
    verified = dict(cases or {})
    unknown = (set(without) | set(shown) | set(verified)) - {each.name for each in terms}
    if unknown:
        raise UnknownNameError(f"The list to vary holds no term {', '.join(sorted(unknown))}.")
    return tuple(
        _rebuilt(each, shown.get(each.name), verified.get(each.name))
        for each in terms
        if each.name not in without
    )


def _rebuilt(each: KernelTerm, record: Term | None, case: str | None) -> KernelTerm:
    if record is not None:
        each = replace(each, name=record.name, clause=record.clause, display=record)
    if case is not None:
        each = replace(each, verified_by=case)
    return each


MAXWELL_FORCES: tuple[KernelTerm, ...] = (
    term(BODY_FORCE),
    term(DIELECTRIC_FORCE),
    KernelTerm(
        PORE_CHARGE_FORCE,
        "NUM-28",
        PORE_CHARGE_FORCE_RECORD,
        force=flow.pore_charge_force,
        verified_by="VER-22",
    ),
)
"""The force densities in the Maxwell stress's divergence, which the force split subtracts.

The pore charge's is in no model's list of terms: the momentum does not carry it.
"""


EPNP_NS: tuple[KernelTerm, ...] = COUPLED_TERMS
"""``epnp-ns``'s terms: every coupled term."""

PNP_NS: tuple[KernelTerm, ...] = variant(
    COUPLED_TERMS,
    without=(
        "Steric flux",
        DIELECTRIC_DECREMENT,
        VARIABLE_DENSITY,
        DENSITY_CONTINUITY,
        DIELECTRIC_FORCE,
    ),
    displays=CLASSICAL,
    cases={"Corrections": "VER-17"},
)
"""``pnp-ns``'s terms: the coupled ones without the corrections' own, written classically."""

PNP: tuple[KernelTerm, ...] = variant(
    COUPLED_TERMS,
    without=(
        *(
            each.name
            for each in COUPLED_TERMS
            if any(record.name == "flow" for record in governing(each.name))
        ),
        PRESSURE_CONSTRAINT,
    ),
    displays=WITHOUT_FLOW,
)
"""``pnp``'s terms: the coupled ones without each term the flow brings in."""

UNDRIVING: frozenset[str] = frozenset(each.name for each in (*EPNP_NS, *PNP_NS, *PNP)) - {
    MIGRATION,
    DIELECTRIC_DECREMENT,
    DIELECTRIC_FORCE,
}
"""The library's terms that drive no ion and no water where each ion is at its bulk concentration.

A term outside it, as each that a package registers, counts as driving a current. No case gives a
manufactured source, so the sources are among them.
"""
