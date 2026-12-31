"""The switch records: each on-off setting of the model, its case path and what it brings in."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Literal

from nanopnp.core.errors import UnknownNameError

__all__ = [
    "PRIMITIVE_MODES",
    "SWITCHES",
    "Conflict",
    "Relation",
    "Switch",
    "away",
    "conflicts",
    "continuity_by_default",
    "governing",
    "in_force",
    "log_by_default",
    "switch",
    "switch_at",
]


LOG_WHERE_FLOW = True
"""Whether a case that solves the flow solves for the logarithms of the ions by default."""

MASS_BY_DEFAULT = False
"""Whether a flow of varying density keeps its mass, rather than its volume, by default."""

PRIMITIVE_MODES = frozenset({"willems2020"})
"""The stabilisation modes whose ions stay primitive by default: those that admit equal orders.

A mode that an extension registers is not among them, whatever it admits."""


def log_by_default(*, flow: bool, stabilisation: str) -> bool:
    """Return whether a case that does not say otherwise solves for the ions' logarithms."""
    return LOG_WHERE_FLOW and flow and stabilisation not in PRIMITIVE_MODES


def continuity_by_default(*, flow: bool, variable_density: bool, density_fit: bool) -> bool:
    """Return whether a case that does not say otherwise solves the density continuity.

    Parameters
    ----------
    density_fit
        Whether the model has the term and a fit that moves the density applies.
    """
    return MASS_BY_DEFAULT and flow and variable_density and density_fit


@dataclass(frozen=True)
class Relation:
    """Another switch that one requires or excludes, and why."""

    switch: str
    why: str


@dataclass(frozen=True)
class Switch:
    """One switch of the model equations.

    Parameters
    ----------
    path
        The case leaf that sets it.
    default
        Its value in the validated model; any other value is a deviation in the manifest. Where
        ``by_rule`` is set it is the value without the flow alone, which :func:`conflicts` and
        :func:`in_force` read for a name that they are not given.
    terms
        The names of the display terms it brings in force; a term is in force only while every
        record naming it is true.
    requires
        The switches that must be true while this one is.
    excludes
        The switches that must be false while this one is true.
    on_ladder
        Whether the continuation ladder takes it as the case sets it; it holds each other switch
        at its default.
    by_rule
        Whether its default depends on the case, as :func:`log_by_default` and
        :func:`continuity_by_default` say.
    """

    name: str
    path: str
    default: bool
    terms: tuple[str, ...] = ()
    requires: tuple[Relation, ...] = ()
    excludes: tuple[Relation, ...] = ()
    on_ladder: bool = False
    by_rule: bool = False


@dataclass(frozen=True)
class Conflict:
    """A switch that is true while one it requires is false, or one it excludes is true."""

    switch: str
    kind: Literal["requires", "excludes"]
    other: str
    why: str

    def __str__(self) -> str:
        return f"{self.switch} {self.kind} {self.other}: {self.why}"


SWITCHES: tuple[Switch, ...] = (
    Switch(
        "flow",
        "physics.flow",
        True,
        (
            "Advection",
            "Momentum",
            "Inertia",
            "Velocity continuity",
            "Variable density",
            "Body force",
        ),
    ),
    Switch("migration", "physics.migration", True, ("Migration",)),
    Switch("variable_density", "physics.variable_density", True, ("Variable density",)),
    Switch("inertia", "physics.inertia", True, ("Inertia",)),
    Switch(
        "density_continuity",
        "physics.density_continuity",
        False,
        ("Density continuity",),
        requires=(
            Relation(
                "flow",
                # PHY-07
                "density continuity is a term of the flow's continuity row, and a model with "
                "no flow has no such row",
            ),
            Relation(
                "variable_density",
                "the term is u . grad(rho), and a constant density has no gradient",
            ),
        ),
        on_ladder=True,
        by_rule=True,
    ),
    Switch(
        "dielectric_gradient_forces",
        "physics.dielectric_gradient_forces",
        False,
        ("Dielectric decrement", "Dielectric-gradient force"),
        requires=(
            Relation(
                "flow",
                # PHY-23
                "the force on the fluid and the term in each ion's flux come in together, and "
                "a model with no flow has no force term",
            ),
        ),
    ),
    Switch(
        "log_variables",
        "numerics.log_variables",
        False,
        excludes=(
            Relation(
                "dielectric_gradient_forces",
                # PHY-23, NUM-02
                "the dielectric-gradient terms read the permittivity sensitivity "
                "d(eps~_r)/d(c~_i), which the log branch differentiates in w_i",
            ),
        ),
        on_ladder=True,
        by_rule=True,
    ),
)
"""Every switch, in the order a reader lists them."""


def switch(name: str) -> Switch:
    """Return the record of the switch called ``name``.

    Raises
    ------
    UnknownNameError
        If no record has the name; the message names the records.
    """
    for record in SWITCHES:
        if record.name == name:
            return record
    known = ", ".join(record.name for record in SWITCHES)
    raise UnknownNameError(f"No switch is called {name!r}. The switches are {known}.")


def switch_at(path: str) -> Switch | None:
    """Return the record a case path sets, or None where it sets no switch."""
    return next((record for record in SWITCHES if record.path == path), None)


def governing(term: str) -> tuple[Switch, ...]:
    """Return the records that name ``term``, with every switch they require, in record order."""
    named = {record.name for record in SWITCHES if term in record.terms}
    while True:
        wider = named | {
            relation.switch
            for record in SWITCHES
            if record.name in named
            for relation in record.requires
        }
        if wider == named:
            return tuple(record for record in SWITCHES if record.name in named)
        named = wider


def _value(record: Switch, values: Mapping[str, bool]) -> bool:
    return bool(values.get(record.name, record.default))


def in_force(term: str, values: Mapping[str, bool]) -> bool:
    """Return whether every record governing ``term`` is true; a missing name is at default."""
    return all(_value(record, values) for record in governing(term))


def conflicts(values: Mapping[str, bool]) -> tuple[Conflict, ...]:
    """Return each true record whose required switch is false or whose excluded switch is true."""
    found: list[Conflict] = []
    for record in SWITCHES:
        if not _value(record, values):
            continue
        found += [
            Conflict(record.name, "requires", relation.switch, relation.why)
            for relation in record.requires
            if not _value(switch(relation.switch), values)
        ]
        found += [
            Conflict(record.name, "excludes", relation.switch, relation.why)
            for relation in record.excludes
            if _value(switch(relation.switch), values)
        ]
    return tuple(found)


def away(
    values: Mapping[str, bool], *, stabilisation: str, density_fit: bool
) -> tuple[Switch, ...]:
    """Return the records ``values`` sets off their validated default.

    Parameters
    ----------
    stabilisation
        The stabilisation mode beside them, which the default of the ions' unknown follows.
    density_fit
        Whether the model has the density continuity and a fit that moves the density applies,
        which the default of that term follows.
    """
    flow = _value(switch("flow"), values)
    varies = _value(switch("variable_density"), values)
    defaults = {each.name: each.default for each in SWITCHES} | {
        "log_variables": log_by_default(flow=flow, stabilisation=stabilisation),
        "density_continuity": continuity_by_default(
            flow=flow, variable_density=varies, density_fit=density_fit
        ),
    }
    return tuple(
        each
        for each in SWITCHES
        if bool(values.get(each.name, defaults[each.name])) != defaults[each.name]
    )
