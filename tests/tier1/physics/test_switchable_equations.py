"""VER-131: the equations with every part that can be switched marked are the model's own."""

from __future__ import annotations

import re
from collections.abc import Iterator
from dataclasses import replace
from typing import Literal

import pytest
import yaml

from nanopnp.io.case import CASE_SCHEMA
from nanopnp.io.resolved import ResolvedCase
from nanopnp.physics.coupled import applies_force
from nanopnp.physics.equations import Mark, SwitchableEquation, switchable
from nanopnp.physics.kernel import KernelTerm
from nanopnp.physics.registry import TERMS, controls, declaration
from nanopnp.physics.terms import CORRECTED, EPNP_NS_TERMS, WITHOUT_FLOW, Term, symbols_in, written
from nanopnp.pipeline.case import loads_case, resolve
from tests.tier1.pipeline.test_extensions import _added

COUPLED = ("epnp-ns", "pnp-ns", "pnp")
SET = "willems2020_nacl"
NO_FLOW = {"flow": False, "variable_density": False, "inertia": False}
LEAF = "electrolyte.corrections"

# What willems2020_nacl fits: every property with the salt, and three of them near a wall.
FITTED = {
    "diffusivity": {"concentration", "wall"},
    "mobility": {"concentration", "wall"},
    "permittivity": {"concentration"},
    "viscosity": {"concentration", "wall"},
    "density": {"concentration"},
}
# The properties that each model reads corrected. One with no flow reads neither of the fluid's own.
READ = {
    "epnp-ns": set(FITTED),
    "pnp-ns": set(),
    "pnp": set(FITTED) - {"viscosity", "density"},
}

# The switches of the page *Equations and current* (RUL-0.1127-6, RUL-0.1127-8).
PAGE = {
    "physics.migration",
    "physics.flow",
    f"{LEAF}.steric.model",
    *(
        f"{LEAF}.{name}.{part}"
        for name, parts in FITTED.items()
        if name != "density"
        for part in parts
    ),
}


def _case(
    model: str = "epnp-ns",
    *,
    corrections: dict[str, object] | None = None,
    **physics: object,
) -> ResolvedCase:
    if model == "pnp":
        physics = {**NO_FLOW, **physics}
    law = {name: {"model": SET} for name in READ[model]}
    if law:
        law |= {"steric": {"model": "borukhov"}} | (corrections or {})
    document = {
        "schema": CASE_SCHEMA,
        "name": "equations",
        "geometry": {"pore": {"shape": "cylinder", "radius_nm": 2.0}},
        "electrolyte": {
            "species": [{"name": "Na+", "z": 1}, {"name": "Cl-", "z": -1}],
            "concentration_M": 0.15,
            "parameters": SET,
            "corrections": law,
        },
        "boundary_conditions": {"bias_V": 0.1},
        "physics": {"model": model, "solid_permittivities": {"membrane": 3.2}, **physics},
        "numerics": {"continuation": "none"},
    }
    return resolve(loads_case(yaml.safe_dump(document)))


def _marks(equations: tuple[SwitchableEquation, ...]) -> dict[str, Mark]:
    found: dict[str, Mark] = {}
    for equation in equations:
        for mark in equation.marks:
            assert found.setdefault(mark.id, mark) == mark
    return found


def _group(text: str, start: int) -> tuple[str, int]:
    # What the brace at start holds, and where its closing brace ends.
    assert text[start] == "{", text[start:]
    depth = 0
    for position in range(start, len(text)):
        depth += {"{": 1, "}": -1}.get(text[position], 0)
        if depth == 0:
            return text[start + 1 : position], position + 1
    raise AssertionError(text[start:])


def _without_marks(text: str) -> str:
    # The text with each part in the place of its mark, and no name.
    found = re.search(r"\\(htmlData|underset|overbrace)\{", text)
    if found is None:
        return text
    first, after = _group(text, found.end() - 1)
    if found[1] == "overbrace":
        assert text[after] == "^"
        kept = first
        _, after = _group(text, after + 1)
    else:
        kept, after = _group(text, after)
    return _without_marks(text[: found.start()] + kept + text[after:])


def _folded(text: str, driver: str = "average") -> str:
    # The text as `written` gives it: each property's factors folded into its corrected value.
    text = _without_marks(text).replace(r"\\[1.3em]", r"\\")
    for corrected in CORRECTED.values():
        if corrected.varying:
            symbol, varying = re.escape(corrected.symbol), corrected.varying
            if driver == "ionic_strength":
                varying = varying.replace(r"\langle c \rangle", "I")
            text = re.sub(rf"{symbol}\^0(\\, {symbol}\^[cw])+", lambda _, v=varying: v, text)
    return text


def _switched(note: str) -> str:
    # The note that `written` gives of the forces in force, as it reads where they switch.
    found = re.fullmatch(r"The solve applies (this force|these forces) here: (.*)\.", note)
    if found is None:
        return note
    what = {"this force": "this force", "these forces": "each of these forces"}[found[1]]
    return f"The solve applies {what} here while it is switched on: {found[2]}."


@pytest.fixture
def scoped() -> Iterator[None]:
    with TERMS.scoped():
        yield


@pytest.mark.parametrize("model", COUPLED)
def test_ver131_every_control_has_a_mark_and_every_mark_a_control(model: str) -> None:
    marks = _marks(switchable(_case(model)))
    terms = {
        mark.on if mark.path == "physics.terms" else mark.name: mark
        for mark in marks.values()
        if mark.kind != "factor"
    }
    offered = {control.term.name: control for control in controls(model) if control.fits}
    for name, control in offered.items():
        if control.by == "fixed":
            continue
        mark = terms.pop(name)
        assert (mark.kind, mark.path) == ("switch", control.path), name
        assert set(control.needs) <= set(mark.needs), name
        assert mark.on != mark.off
    # What is left is the main part of an equation: fixed, or solved only while its field is.
    for name, mark in terms.items():
        assert mark.kind == "fixed" or mark.path == "physics.flow", name
    if "physics.flow" in {mark.path for mark in terms.values()}:
        assert {name for name, mark in terms.items() if mark.path} == {
            "Momentum",
            "Velocity continuity",
        }


@pytest.mark.parametrize("model", COUPLED)
def test_ver131_a_factor_is_marked_only_where_the_parameter_file_has_the_fit(model: str) -> None:
    marks = _marks(switchable(_case(model)))
    found = {mark.path: mark for mark in marks.values() if mark.kind == "factor"}
    assert set(found) == {f"{LEAF}.{name}.{part}" for name in READ[model] for part in FITTED[name]}
    assert all((mark.on, mark.off, mark.place) == (True, False, "below") for mark in found.values())
    if model == "epnp-ns":
        assert found[f"{LEAF}.diffusivity.wall"].within == (
            "diffusion",
            "steric-flux",
            "dielectric-decrement",
        )
        assert found[f"{LEAF}.mobility.wall"].within == ("migration",)
        assert found[f"{LEAF}.viscosity.wall"].within == ("momentum",)
        assert found[f"{LEAF}.permittivity.concentration"].within == ("poisson",)


@pytest.mark.parametrize(
    ("model", "constant", "driver"),
    [
        ("epnp-ns", (), "average"),
        ("epnp-ns", (), "ionic_strength"),
        ("epnp-ns", ("mobility",), "average"),
        ("epnp-ns", ("diffusivity", "mobility", "density"), "average"),
        ("pnp", (), "average"),
        ("pnp", ("diffusivity",), "ionic_strength"),
        ("pnp-ns", (), "average"),
    ],
)
def test_ver131_with_the_marks_removed_the_equations_are_the_models(
    model: str, constant: tuple[str, ...], driver: Literal["average", "ionic_strength"]
) -> None:
    corrections = {name: {"model": "none"} for name in constant}
    resolved = _case(model, corrections=corrections)
    # A case takes the ionic strength for no salt of two monovalent ions, and none other ships.
    electrolyte = replace(resolved.electrolyte, driver=driver)
    found = switchable(replace(resolved, electrolyte=electrolyte))
    kernel = [control.term for control in controls(model) if control.fits]
    plain = written(
        [term.display for term in kernel if term.display is not None],
        lambda term: True,
        constant=(set(FITTED) - READ[model]) | set(constant),
        driver=driver,
        forces=[term.name for term in kernel if applies_force(term)],
    )
    assert [(each.title, each.clause) for each in found] == [
        (each.term.name, each.term.clause) for each in plain
    ]
    varying = READ[model] - set(constant)
    symbol = CORRECTED["permittivity"].symbol
    for marked, each in zip(found, plain, strict=True):
        assert _folded(marked.equation, driver) == each.equation
        defines = [_folded(text, driver) for text in marked.defines]
        # The one line that `written` has not: the permittivity's own factor.
        own = [text for text in defines if text == rf"{symbol} = {symbol}^0\, {symbol}^c"]
        assert len(own) == (each.term.name == "Poisson" and "permittivity" in varying)
        assert [text for text in defines if text not in own] == list(each.defines)
        # Each force switches here, so its line has to hold whichever of them is off.
        assert {_switched(note) for note in each.notes} <= set(marked.notes)


def test_ver131_a_registered_term_appears_by_its_name(scoped: None) -> None:
    added = _added("Extra drift")
    TERMS.register(added.name, added)
    listed = [term.name for term in declaration("epnp-ns").terms]
    for resolved, offered in (
        (_case(terms=[*listed, added.name]), {"paths": PAGE}),
        (_case(), {"paths": PAGE, "terms": ["Extra drift"]}),
        (_case(), {}),
    ):
        found = switchable(resolved, **offered)  # type: ignore[arg-type]
        mark = _marks(found)["extra-drift"]
        assert (mark.name, mark.path, mark.on) == ("Extra drift", "physics.terms", "Extra drift")
        (fluxes,) = [each for each in found if each.title == "Nernst\N{EN DASH}Planck"]
        assert mark in fluxes.marks
        assert r"\htmlData{name=extra-drift}{\;\text{Extra drift}\;}" in fluxes.equation
    assert "extra-drift" not in _marks(switchable(_case(), paths=PAGE))


def _extra_force() -> KernelTerm:
    return KernelTerm(
        "Extra force",
        "PHY-08",
        Term("Extra force", "PHY-08", "+ g", joins="Body force", defines=("g = 0",)),
        force=lambda context, side: None,
    )


def test_ver131_a_force_on_water_that_no_state_solves_is_left_out(scoped: None) -> None:
    added = _extra_force()
    TERMS.register(added.name, added)
    listed = [term.name for term in declaration("epnp-ns").terms]
    resolved = _case(terms=[*listed, added.name], **NO_FLOW)
    assert "extra-force" not in _marks(switchable(resolved, paths={"physics.migration"}))
    marks = _marks(switchable(resolved, paths={"physics.flow"}))
    assert marks["extra-force"].needs == ("physics.flow",)


def test_ver131_a_factors_holders_all_stand_in_the_equations() -> None:
    # A page finds a factor's holders by these ids, and folds it where all are off.
    marks = _marks(switchable(_case(corrections={"permittivity": {"model": "none"}})))
    assert marks["diffusivity-wall"].within == ("diffusion", "steric-flux")
    for mark in marks.values():
        assert set(mark.within) <= set(marks), mark.name


def test_ver131_a_terms_name_does_not_move_with_the_terms_offered(scoped: None) -> None:
    # The currents by term are keyed by this name, in states with the package's term and without.
    added = _added("Diffusion")
    TERMS.register(added.name, added)
    for offered in ([], [added.name]):
        marks = _marks(switchable(_case(), paths=PAGE, terms=offered))
        (main,) = [
            mark
            for mark in marks.values()
            if mark.why.startswith("It is the main part") and mark.place == "above"
        ]
        assert main.name == "Nernst\N{EN DASH}Planck", offered


def test_ver131_a_part_that_the_page_does_not_switch_says_why() -> None:
    marks = _marks(switchable(_case(), paths=PAGE, terms=["Advection"]))
    by_kind = {
        kind: {mark.name for mark in marks.values() if mark.kind == kind}
        for kind in ("switch", "held", "fixed", "factor")
    }
    assert by_kind["switch"] == {
        "Migration",
        "Steric flux",
        "Advection",
        "Momentum",
        "Velocity continuity",
    }
    assert by_kind["held"] == {
        "Inertia",
        "Variable density",
        "Density continuity",
        "Body force",
        "Density, salt",
    }
    assert by_kind["fixed"] == {"Poisson", "Diffusion", "Corrections"}
    assert len(by_kind["factor"]) == 7
    for mark in marks.values():
        assert bool(mark.why) == (mark.kind in ("held", "fixed")), mark.name
    # RUL-0.1127-9: what stands under the name of the one flux that has no button.
    assert marks["diffusion"].why == (
        "It is the main part of its equation, which cannot be solved without it."
    )
    assert marks["advection"].needs == ("physics.flow",)


@pytest.mark.parametrize("model", COUPLED)
def test_ver131_each_symbol_is_explained_once_and_where_it_is_first_written(model: str) -> None:
    lines = switchable(_case(model))
    texts = [_without_marks(" ".join((line.equation, *line.defines))) for line in lines]
    given = [tex for line in lines for tex, _ in line.symbols]
    assert len(given) == len(set(given))
    for symbol in symbols_in(texts):
        first = next(at for at, text in enumerate(texts) if symbol in symbols_in([text]))
        explained = dict(lines[first].symbols)
        noted = f"${symbol.tex}$ is " in " ".join(lines[first].notes)
        # The superscript 0 stands on some property before the law of the corrections writes it.
        assert symbol.tex == "X^0" or noted or explained[symbol.tex] == symbol.meaning
    first = next(at for at, text in enumerate(texts) if "^0" in text)
    assert "infinite dilution" in dict(lines[first].symbols)["X^0"]


def test_ver131_each_shipped_record_holds_the_part_that_it_names_once() -> None:
    for term in (*EPNP_NS_TERMS, *WITHOUT_FLOW.values(), *declaration("pnp-ns").terms):
        assert not term.own or term.equation.count(term.own) == 1, term.name


def test_ver131_a_force_whose_host_is_left_out_is_marked_in_its_place() -> None:
    kept = [term.name for term in declaration("epnp-ns").terms if term.name != "Body force"]
    forces = {"dielectric_gradient_forces": True}
    found = switchable(_case(terms=kept, **forces), paths=PAGE)
    (force,) = [each for each in found if each.title == "Dielectric-gradient force"]
    assert [mark.place for mark in force.marks] == ["title"]
    assert _folded(force.equation).startswith(r"\mathbf{f} = - \tfrac{1}{2}")
    # What it defines leaves with it.
    assert force.defines[0].startswith(r"\htmlData{part=dielectric-gradient-force}{")


def test_ver131_of_two_forces_whose_host_is_left_out_each_is_marked_alone(scoped: None) -> None:
    added = _extra_force()
    TERMS.register(added.name, added)
    kept = [term.name for term in declaration("epnp-ns").terms if term.name != "Body force"]
    forces = {"dielectric_gradient_forces": True}
    offered = {*PAGE, "physics.dielectric_gradient_forces"}
    found = switchable(_case(terms=[*kept, added.name], **forces), paths=offered)
    (both,) = [each for each in found if each.title == "Dielectric-gradient force"]
    assert [mark.id for mark in both.marks] == ["dielectric-gradient-force", "extra-force"]
    assert _folded(both.equation).startswith(r"\mathbf{f} = - \tfrac{1}{2}")
    assert both.equation.startswith(r"\mathbf{f} = ")
    first = both.equation.index("{part=dielectric-gradient-force}")
    text, _ = _group(both.equation, first + len("{part=dielectric-gradient-force}"))
    assert "extra-force" not in text


def test_ver131_a_name_with_latex_of_its_own_is_written_as_text(scoped: None) -> None:
    named = replace(
        _added("Extra"),
        name=r"Drift_2 & \alpha^~",
        display=Term(r"Drift_2 & \alpha^~", "PHY-04", "+ 0", joins="Nernst\N{EN DASH}Planck"),
    )
    TERMS.register(named.name, named)
    found = " ".join(each.equation for each in switchable(_case()))
    assert r"\text{Drift\_2 \& \textbackslash{}alpha\textasciicircum{}\textasciitilde{}}" in found
    assert "name=drift-2-alpha" in found
