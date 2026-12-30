"""A coupled model composed of registered terms: the rule, its refusals, the slots (VER-127)."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import fields, replace
from typing import cast

import ngsolve as ngs
import numpy as np
import pytest

from nanopnp.core.errors import InvalidValueError
from nanopnp.core.typing import Expression
from nanopnp.mesh.primitives import CylinderGeometry
from nanopnp.physics import registry
from nanopnp.physics.coupled import SOURCES, STABILISATION
from nanopnp.physics.coupled_model import CoupledModel
from nanopnp.physics.interface import ModelDeclaration
from nanopnp.physics.kernel import Contribution, KernelTerm
from nanopnp.physics.registry import MODELS, TERMS, composed, controls, declaration, with_term
from nanopnp.physics.terms import Term, Written, written
from tests.tier1.physics.test_kernel import _coupled_state, _slot_vectors
from tests.tier1.pipeline.test_extensions import _added

COUPLED = ("epnp-ns", "pnp-ns", "pnp")
NERNST_PLANCK = "Nernst\N{EN DASH}Planck"


@pytest.fixture(scope="module")
def mesh() -> ngs.Mesh:
    return CylinderGeometry(radius_nm=2.0, length_nm=4.0).generate(maxh_nm=0.4)


@pytest.fixture
def scoped(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    monkeypatch.setattr(registry, "_COUPLED_ARGUMENTS", dict(registry._COUPLED_ARGUMENTS))
    with MODELS.scoped(), TERMS.scoped():
        yield


def _shown(name: str) -> list[str]:
    return [term.name for term in declaration(name).terms]


def _without(name: str, *left_out: str) -> list[str]:
    return [each for each in _shown(name) if each not in left_out]


def _push(context: object, side: object) -> Expression:
    return ngs.CF((0.0, 1.0))


def _forced(name: str) -> KernelTerm:
    # One part in the flux and one in the force.
    return replace(_added(name), force=_push)


def _variant(name: str, of: str, *add: KernelTerm) -> None:
    builder, declared = registry.coupled_variant(name, of, add)
    registry.register_variant(name, of, builder, declared)


@pytest.mark.parametrize("name", COUPLED)
def test_ver127_a_list_of_every_displayed_term_is_the_registered_model(name: str) -> None:
    for order in (_shown(name), list(reversed(_shown(name)))):
        assert composed(name, order) is MODELS.get(name)
        built = registry.create(name, concentration_M=0.1, terms=order)
        assert all(
            mine is theirs
            for mine, theirs in zip(built.terms, declaration(name).kernel_terms, strict=True)
        )


@pytest.mark.parametrize("left_out", ["Advection", "Body force"])
def test_ver127_a_term_left_out_of_the_list_moves_its_own_slots_alone(
    mesh: ngs.Mesh, left_out: str
) -> None:
    model, space, state = _coupled_state(mesh)
    built = cast(
        "CoupledModel",
        registry.create(
            "epnp-ns",
            concentration_M=0.1,
            fluid=model.fluid,
            terms=list(reversed(_without("epnp-ns", left_out))),
        ),
    )
    names = [term.name for term in built.terms]
    assert names == [t.name for t in declaration("epnp-ns").kernel_terms if t.name != left_out]
    assert {STABILISATION, SOURCES, "Pressure constraint"} <= set(names)
    whole = _slot_vectors(model, space, state, model.terms_in_force())
    without = _slot_vectors(built, space, state, built.terms_in_force())
    (term,) = (each for each in model.terms if each.name == left_out)
    moved = {name for name in whole if name.split(":")[0] in term.slots}
    assert moved
    if model.splits_pressure is not built.splits_pressure:
        # Without the ions' force there is no osmotic pressure to balance: the unknown is whole.
        moved.add("momentum.pressure")
    for name, vector in whole.items():
        other = without.get(name, np.zeros_like(vector))
        if name in moved:
            assert np.max(np.abs(vector - other)) > 1.0e-8 * np.max(np.abs(vector)), name
        else:
            assert np.array_equal(vector, other), name


@pytest.mark.parametrize(
    ("left_out", "reason", "key"),
    [
        (("Poisson",), "main part of its equation", None),
        ((NERNST_PLANCK,), "main part of its equation", None),
        (("Momentum",), "main part of its equation", None),
        (("Velocity continuity",), "main part of its equation", None),
        (("Migration",), "switch of its own", "physics.migration"),
        (("Inertia",), "switch of its own", "physics.inertia"),
        (("Variable density",), "switch of its own", "physics.variable_density"),
        (("Density continuity",), "switch of its own", "physics.density_continuity"),
        (("Dielectric decrement",), "switch of its own", "physics.dielectric_gradient_forces"),
        (("Dielectric-gradient force",), "switch of its own", "physics.dielectric_gradient_forces"),
        (
            ("Dielectric decrement", "Dielectric-gradient force"),
            "switch of its own",
            "physics.dielectric_gradient_forces",
        ),
        (("Steric flux",), "correction governs it", "electrolyte.corrections.steric.model"),
        (("Corrections",), "adds nothing by itself", None),
    ],
)
def test_ver127_a_term_with_another_control_cannot_leave_the_list(
    left_out: tuple[str, ...], reason: str, key: str | None
) -> None:
    with pytest.raises(InvalidValueError, match=reason) as refused:
        composed("epnp-ns", _without("epnp-ns", *left_out))
    text = str(refused.value)
    assert all(f"leaves out the term {name!r}" in text for name in left_out)
    assert refused.value.case_paths == ("physics.terms", *([key] if key else []))
    assert key is None or key in text


def test_ver127_a_name_that_no_list_may_hold_is_refused() -> None:
    shown = _shown("epnp-ns")
    with pytest.raises(InvalidValueError, match="no term of 'epnp-ns' and no registered term"):
        composed("epnp-ns", [*shown, "Magnetism"])
    with pytest.raises(InvalidValueError, match="'Stabilisation', which every model keeps"):
        composed("epnp-ns", [*shown, STABILISATION])
    with pytest.raises(InvalidValueError, match="'Poisson' more than once"):
        composed("epnp-ns", [*shown, "Poisson"])
    with pytest.raises(InvalidValueError, match="'pb' takes no list of terms"):
        composed("pb", _shown("pb"))


def test_ver127_added_terms_follow_the_models_own_in_the_order_registered(scoped: None) -> None:
    first, second = _added("Second by name"), _added("First by name")
    TERMS.register(first.name, first)
    TERMS.register(second.name, second)
    own = declaration("pnp").kernel_terms
    made = composed("pnp", [second.name, *_shown("pnp"), first.name]).declaration
    assert made.kernel_terms == (*own, first, second)
    assert with_term("pnp", None, second.name, kept=True) == (*_shown("pnp"), second.name)
    both = with_term("pnp", [second.name, *_shown("pnp")], first.name, kept=True)
    assert both == (*_shown("pnp"), first.name, second.name)
    assert with_term("pnp", [*_shown("pnp"), first.name], first.name, kept=False) is None


def test_ver127_a_term_that_states_a_force_is_out_whole_while_the_flow_is_off(
    scoped: None, mesh: ngs.Mesh
) -> None:
    forced = _forced("Push")
    TERMS.register(forced.name, forced)
    with pytest.raises(InvalidValueError, match="needs the flow, which this model never solves"):
        composed("pnp", [*_shown("pnp"), forced.name])

    def in_force(name: str, **options: object) -> set[str]:
        model = registry.create(name, concentration_M=0.1, **options)
        return {term.name for term in registry.terms_in_force(model)}

    listed = [*_shown("pnp-ns"), forced.name]
    assert forced.name in in_force("pnp-ns", terms=listed)
    off = {"flow": False, "variable_density": True, "inertia": True}
    assert forced.name not in in_force("pnp-ns", terms=listed, **off)
    _variant("pnp-ns-pushed", "pnp-ns", forced)
    assert forced.name in in_force("pnp-ns-pushed")
    assert forced.name not in in_force("pnp-ns-pushed", **off)

    # Neither part is assembled: with the flow off the residual is the one without the term.
    fluid = "electrolyte"
    model = cast(
        "CoupledModel",
        registry.create("pnp-ns", concentration_M=0.1, fluid=fluid, terms=listed, **off),
    )
    plain = cast("CoupledModel", registry.create("pnp-ns", concentration_M=0.1, fluid=fluid, **off))
    space = model.space(mesh)
    state = ngs.GridFunction(space)
    for component in state.components:
        component.Set(1.0 + 0.2 * ngs.sin(ngs.y))
    with_term_listed = _slot_vectors(model, space, state, model.terms_in_force())
    without = _slot_vectors(plain, space, state, plain.terms_in_force())
    assert with_term_listed.keys() == without.keys()
    for name, vector in without.items():
        assert np.array_equal(with_term_listed[name], vector), name


def test_ver127_a_term_that_adds_to_no_slot_a_case_has_is_refused(scoped: None) -> None:
    stray = replace(_added("Stray"), drift=None, contributions=(Contribution("magnetic", _push),))
    mean = replace(_added("Mean"), drift=None, contributions=(Contribution("constraint", _push),))
    for term in (stray, mean):
        TERMS.register(term.name, term)
        with pytest.raises(InvalidValueError, match="an equation that this model does not have"):
            composed("epnp-ns", [*_shown("epnp-ns"), term.name])


def test_ver127_a_variant_is_refused_a_term_its_base_can_never_have_in_force(scoped: None) -> None:
    # Accepted, the model runs without the term, and only its absence from the record says so.
    with pytest.raises(InvalidValueError, match="which this model never solves") as refused:
        _variant("pnp-pushed", "pnp", _forced("Push"))
    said = str(refused.value)
    assert "'pnp-pushed' of 'pnp' cannot use the added term 'Push'" in said
    assert "pnp-ns" in said and "epnp-ns" in said
    assert "pnp-pushed" not in registry.MODELS.names()
    stray = replace(_added("Stray"), drift=None, contributions=(Contribution("magnetic", _push),))
    with pytest.raises(
        InvalidValueError, match=r"an equation that this model does not have\. Leave"
    ):
        _variant("pnp-ns-stray", "pnp-ns", stray)
    # A term that one setting alone keeps out is in the model.
    _variant("pnp-ns-pushed", "pnp-ns", _forced("Push"))
    assert "Push" in {term.name for term in declaration("pnp-ns-pushed").terms}


def test_ver127_a_variant_is_refused_a_name_the_registry_gives_to_another_term(
    scoped: None,
) -> None:
    term = _added("Extra")
    TERMS.register(term.name, term)
    with pytest.raises(InvalidValueError, match="name of another registered term"):
        _variant("pnp-other", "pnp", _added("Extra", case="another case"))
    _variant("pnp-same", "pnp", _added("Extra"))
    assert declaration("pnp-same").kernel_terms[-1] == term
    assert composed("pnp-same", _shown("pnp")).declaration.kernel_terms == (
        declaration("pnp").kernel_terms
    )


def _allowed(name: str, terms: list[str]) -> bool:
    try:
        composed(name, terms)
    except InvalidValueError:
        return False
    return True


def test_ver127_the_list_is_taken_exactly_where_the_controls_give_it(scoped: None) -> None:
    corrected = _added("Corrected")
    assert corrected.display is not None
    corrected = replace(
        corrected,
        display=replace(corrected.display, correction="electrolyte.corrections.steric.model"),
    )
    # The shipped terms that no other coupled model writes as another record.
    written = [term for name in COUPLED for term in declaration(name).kernel_terms]
    shipped = [
        term
        for term in declaration("epnp-ns").kernel_terms
        if term.display and all(term == each for each in written if each.name == term.name)
    ]
    assert {"Steric flux", "Advection", "Dielectric-gradient force"} <= {t.name for t in shipped}
    for term in (_added("Drift"), _forced("Push"), corrected, *shipped):
        TERMS.register(term.name, term)
    _variant("pnp-ns-more", "pnp-ns", _added("More"))
    for name in (*COUPLED, "pnp-ns-more"):
        shown, found = _shown(name), controls(name)
        names = [control.term.name for control in found]
        assert names == [*shown, *(each for each in TERMS.order() if each not in shown)]
        for control in found:
            listed = control.term.name in shown
            assert (control.path is None) is (control.by == "fixed") is bool(control.why)
            moved = with_term(name, None, control.term.name, kept=not listed)
            assert moved is not None
            assert _allowed(name, list(moved)) is (control.by == "list"), (name, control)
    by = {control.term.name: control for control in controls("pnp-ns-more")}
    assert by["More"].by == "list" and by["Push"].needs == ("physics.flow",)
    assert by["Drift"].needs == () and by["Body force"].needs == ()
    assert not {c.term.name: c for c in controls("pnp")}["Push"].fits


def test_ver127_the_momentum_keeps_its_force_where_a_package_writes_one_of_its_own() -> None:
    # Written as zero, the equation says that no force drives a flow the solve does drive.
    symbol = r"\mathbf{f}"
    own = Term("Weight", "PHY-08", rf"{symbol} = \varrho\, \mathbf{{g}}")
    records = [*(term for term in declaration("pnp-ns").terms if term.name != "Body force"), own]
    out = next(term for term in declaration("pnp-ns").terms if term.name == "Body force")

    def equations(*added: Term) -> dict[str, str]:
        every = [*(term for term in records if term is not own), out, *added]
        found = written(every, lambda term: term is not out)
        return {each.term.name: each.equation for each in found}

    assert equations()["Momentum"].endswith(r"= \mathbf{0}")
    assert equations(own)["Momentum"].endswith(rf"= {symbol}")
    assert equations(own)["Weight"] == own.equation
    # A symbol with an index is another symbol: it is not written zero with the force.
    other = Term("Push", "PHY-08", rf"{symbol}_2 = \varrho_2\, \mathbf{{g}}")
    assert equations(other)["Push"] == other.equation


@pytest.mark.parametrize(
    ("equation", "joins"),
    [
        (r"+ \varrho\, \mathbf{g}", "Body force"),
        (r"\mathbf{f} = \varrho\, \mathbf{g}", None),
        (r"\mathbf{f}_2 = \varrho\, \mathbf{g}", None),
        (r"+ \varrho\, \mathbf{g}", NERNST_PLANCK),
    ],
)
def test_ver127_the_momentum_names_every_force_however_its_package_writes_it(
    equation: str, joins: str | None
) -> None:
    # A force joined to the ions' equation, or under a symbol of its own, was applied by the solve
    # and nowhere to be seen: the momentum's right side read zero.
    own = Term("Weight", "PHY-08", equation, joins=joins)
    base = declaration("pnp-ns").terms

    def momentum(*out: str, forces: tuple[str, ...] = ("Body force", "Weight")) -> Written:
        found = written([*base, own], lambda term: term.name not in out, forces=forces)
        return next(each for each in found if each.term.name == "Momentum")

    both = momentum()
    assert both.equation.endswith(r"= \mathbf{f}")
    assert both.notes == ("The solve applies these forces here: Body force and Weight.",)
    alone = momentum("Body force")
    assert alone.equation.endswith(r"= \mathbf{f}")
    assert alone.notes == ("The solve applies this force here: Weight.",)
    none = momentum("Body force", "Weight")
    assert none.equation.endswith(r"= \mathbf{0}") and none.notes == ()


def test_ver127_a_composed_declaration_differs_in_its_terms_and_strategies_alone() -> None:
    for name in COUPLED:
        base = declaration(name)
        free = next(control.term.name for control in controls("pnp-ns") if control.by == "list")
        if free not in _shown(name):
            continue
        made = declaration(name, _without(name, free))
        assert made.strategies == ("none",)
        differs = {
            each.name
            for each in fields(ModelDeclaration)
            if getattr(made, each.name) != getattr(base, each.name)
        }
        assert differs == {"kernel_terms", "strategies"}
