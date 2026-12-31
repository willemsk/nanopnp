"""A composed model from a case file: its key, its refusals and its record (VER-127)."""

from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path

import pytest

from nanopnp.io.case import CaseValidationError
from nanopnp.physics import flow, registry
from nanopnp.physics.registry import TERMS, case_model, declaration
from nanopnp.pipeline.case import loads_case, resolve
from nanopnp.pipeline.checks import selected_values
from nanopnp.pipeline.registrar import Registrar
from nanopnp.solve.state import restore
from tests.tier1.physics.test_model_interface import _run, case_text, pore_mesh
from tests.tier1.pipeline.test_extensions import PACKAGE, _added, isolated

__all__ = ["isolated", "pore_mesh"]

SWITCHES = {
    "epnp-ns": "",
    "pnp-ns": "",
    "pnp": ", flow: false, variable_density: false, inertia: false",
}
OTHER = "nanopnp-another-ext"


def _text(model: str, terms: object = "absent", **given: str) -> str:
    # JSON is YAML, so a name with any character is written whole.
    listed = "" if terms == "absent" else f", terms: {json.dumps(terms)}"
    physics = (
        f"{{model: {model}, solid_permittivities: {{membrane: 3.2}}{SWITCHES[model]}{listed}}}"
    )
    return case_text(physics=physics, **given)


def _shown(model: str) -> list[str]:
    return [term.name for term in declaration(model).terms]


def _without(model: str, *left_out: str) -> list[str]:
    return [each for each in _shown(model) if each not in left_out]


@pytest.mark.parametrize("model", list(SWITCHES))
def test_ver127_a_list_of_the_models_own_terms_keys_and_builds_as_the_model(model: str) -> None:
    # A list keyed apart from the model it names would solve every stored case again.
    plain = resolve(loads_case(_text(model)))
    for terms in (_shown(model), _shown(model)[::-1], None):
        listed = resolve(loads_case(_text(model, terms)))
        assert listed.model_options == plain.model_options
        assert listed.solve_provenance == plain.solve_provenance
        built = case_model(listed).terms
        assert all(a is b for a, b in zip(built, declaration(model).kernel_terms, strict=True))
        assert listed.declaration == plain.declaration


def test_ver127_an_unset_or_null_list_names_no_term_to_the_registries() -> None:
    for text in (_text("pnp"), _text("pnp", None)):
        assert selected_values(loads_case(text), TERMS) == []


def test_ver127_a_term_left_out_moves_the_solve_key_and_the_lists_order_does_not() -> None:
    keys = {
        name: resolve(loads_case(_text("epnp-ns", terms))).solve_provenance
        for name, terms in {
            "whole": "absent",
            "no advection": _without("epnp-ns", "Advection"),
            "no body force": _without("epnp-ns", "Body force"),
        }.items()
    }
    assert len({json.dumps(key, sort_keys=True) for key in keys.values()}) == 3
    turned = resolve(loads_case(_text("epnp-ns", _without("epnp-ns", "Advection")[::-1])))
    assert turned.solve_provenance == keys["no advection"]


@pytest.mark.parametrize(
    ("terms", "said"),
    [
        (_without("epnp-ns", "Poisson"), "leaves out the term 'Poisson'"),
        (_without("epnp-ns", "Inertia"), "set physics.inertia"),
        (_without("epnp-ns", "Density continuity"), "set physics.density_continuity"),
        (
            [*_shown("epnp-ns"), "Magnetism"],
            "names Magnetism, which is not a term. Use Advection, ",
        ),
        (
            [*_shown("epnp-ns"), "Stabilisation"],
            "names Stabilisation, which is not a term",
        ),
        ([*_shown("epnp-ns"), "Body fors"], "names “Body fors”, which is not a term"),
        ([*_shown("epnp-ns"), "Poisson"], "names Poisson more than once"),
        ([], "names no term"),
    ],
)
def test_ver127_a_case_whose_list_is_refused_says_the_term_and_the_remedy(
    terms: list[str], said: str
) -> None:
    with pytest.raises(CaseValidationError) as refused:
        resolve(loads_case(_text("epnp-ns", terms)))
    assert said in str(refused.value)
    assert "physics.terms" in refused.value.case_paths


def test_ver127_a_refused_lists_error_names_the_switch_to_set() -> None:
    text = _text("epnp-ns", _without("epnp-ns", "Inertia"))
    with pytest.raises(CaseValidationError) as refused:
        resolve(loads_case(text))
    assert refused.value.case_paths == ("physics.terms", "physics.inertia", "physics.model")


@pytest.mark.usefixtures("isolated")
def test_ver127_a_solve_stored_with_half_a_term_is_not_reused_once_the_term_is_out() -> None:
    # Before the fit was read, a variant kept such a term's drift with the flow off.
    registrar = Registrar(PACKAGE, "1.0", "e = ext:register")
    registrar.written_for(Registrar.API_VERSION)
    push = replace(_added("Push"), force=flow.ionic_force)
    registrar.variant("pnp-ns-pushed", of="pnp-ns", add=(push,))
    registrar.variant("pnp-ns-more", of="pnp-ns", add=(_added("More"),))

    def key(name: str) -> dict[str, object]:
        # The flow off keeps the term out of ``pnp-ns``, whose density is constant already.
        text = _text("pnp").replace("model: pnp,", f"model: {name},")
        text = text.replace("variable_density: false", "variable_density: true")
        return resolve(loads_case(text)).solve_provenance

    assert key("pnp-ns-pushed")["unfit_terms"] == ["Push"]
    assert "unfit_terms" not in key("pnp-ns-more")


def test_ver127_a_list_on_a_model_of_one_field_is_refused() -> None:
    physics = "{model: pb, flow: false, variable_density: false, inertia: false, terms: [Poisson]}"
    with pytest.raises(CaseValidationError, match="'pb' takes no list of terms") as refused:
        resolve(loads_case(case_text(physics=physics, outputs="[]")))
    assert refused.value.case_paths == ("physics.terms", "physics.model")


def test_ver127_a_list_beside_the_ladder_is_refused_and_no_other_model_is_offered() -> None:
    text = _text("epnp-ns", _without("epnp-ns", "Advection"), continuation="default_ladder")
    with pytest.raises(CaseValidationError) as refused:
        resolve(loads_case(text))
    assert refused.value.case_paths == ("numerics.continuation", "physics.terms")
    said = str(refused.value)
    assert "Set numerics.continuation: none, or remove physics.terms." in said
    assert not any(repr(name) in said or f" {name} " in said for name in registry.MODELS.names())
    whole = _text("epnp-ns", _shown("epnp-ns"), continuation="default_ladder")
    assert resolve(loads_case(whole)).continuation == "default_ladder"


@pytest.mark.usefixtures("isolated")
def test_ver127_the_case_names_the_package_of_each_term_its_list_adds_and_of_no_other() -> None:
    for package, name in ((PACKAGE, "Mine"), (OTHER, "Theirs"), (OTHER, "Unused")):
        registrar = Registrar(package, "1.0", "e = ext:register")
        registrar.written_for(Registrar.API_VERSION)
        registrar.term(_added(name))
        if name == "Theirs":
            registrar.variant("pnp-theirs", of="pnp", add=(_added(name),))

    def named(text: str) -> list[tuple[str, str, str]]:
        found = resolve(loads_case(text)).extensions
        return [(each.kind, each.name, each.package) for each in found]

    both = _text("pnp", ["Theirs", *_shown("pnp"), "Mine"])
    assert named(both) == [("term", "Mine", PACKAGE), ("term", "Theirs", OTHER)]
    assert resolve(loads_case(both)).model_options["terms"] == [*_shown("pnp"), "Mine", "Theirs"]
    assert named(_text("pnp")) == named(_text("pnp", _shown("pnp"))) == []
    # A variant holds the term already: its own list keys as the variant does.
    variant = _text("pnp").replace("model: pnp,", "model: pnp-theirs,")
    listed = variant.replace("{model:", f"{{terms: {json.dumps(_shown('pnp-theirs'))}, model:")
    assert named(variant) == named(listed) == [("model", "pnp-theirs", OTHER)]
    assert (
        resolve(loads_case(variant)).solve_provenance
        == resolve(loads_case(listed)).solve_provenance
    )


@pytest.mark.usefixtures("isolated")
def test_ver127_a_composed_run_records_its_terms_and_restores_its_model(
    pore_mesh: Path, tmp_path: Path
) -> None:
    registrar = Registrar(PACKAGE, "1.0", "e = ext:register")
    registrar.written_for(Registrar.API_VERSION)
    registrar.term(_added("Mine"))
    terms = [*_without("epnp-ns", "Advection"), "Mine"]
    text = _text("epnp-ns", terms, mesh=pore_mesh, groups="{default: interface}")
    result = _run(text, tmp_path)
    solver = result.manifest.solver
    resolved = resolve(loads_case(text))
    in_force = [term.name for term in registry.terms_in_force(case_model(resolved))]
    assert [each["name"] for each in solver["terms"]] == in_force
    assert "Mine" in in_force and "Advection" not in in_force
    contributed = [
        each for each in result.manifest.contributed_deviations if each.source == "physics.terms"
    ]
    assert len(contributed) == 1
    assert "leaves out Advection and adds Mine" in contributed[0].description
    (extension,) = result.manifest.inputs["extensions"]
    assert (extension["kind"], extension["name"]) == ("term", "Mine")
    restored = restore(Path(result.artefacts["solve"].payload["state"]), resolved=resolved)
    assert restored.model.terms == case_model(resolved).terms


def test_ver127_a_list_equal_to_the_models_own_contributes_no_deviation(
    pore_mesh: Path, tmp_path: Path
) -> None:
    text = _text("pnp", _shown("pnp"), mesh=pore_mesh, groups="{default: interface}")
    assert _run(text, tmp_path).manifest.contributed_deviations == ()
