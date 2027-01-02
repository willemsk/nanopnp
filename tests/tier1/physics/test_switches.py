from __future__ import annotations

import re
from collections.abc import Mapping
from functools import partial
from itertools import product
from pathlib import Path

import ngsolve as ngs
import pytest
import yaml
from pydantic import BaseModel

from nanopnp import Case
from nanopnp.core.errors import InvalidValueError
from nanopnp.core.hashing import content_hash
from nanopnp.core.paths import correction_file
from nanopnp.io import switches
from nanopnp.io.artefact import CaseArtefact
from nanopnp.io.case import CaseDocument, CaseValidationError, dumps_case
from nanopnp.io.case_paths import read_default, schema_default
from nanopnp.io.defaults import VALIDATED_DEFAULT_CASE, deviations, mapping_changes, value_at
from nanopnp.io.switches import PRIMITIVE_MODES, SWITCHES, Switch, conflicts, in_force, switch_at
from nanopnp.io.vocabulary import POTENTIAL, PRESSURE, VELOCITY
from nanopnp.materials.electrolyte import Electrolyte
from nanopnp.mesh.primitives import CoupledBoundaries, CylinderGeometry
from nanopnp.numerics.measures import AXISYMMETRIC
from nanopnp.physics import kernel
from nanopnp.physics.coupled import COUPLED_TERMS
from nanopnp.physics.coupled_model import CoupledModel
from nanopnp.physics.registry import MODELS, case_model, declaration
from nanopnp.physics.stabilisation import equal_order_stabilisations
from nanopnp.physics.terms import EPNP_NS_TERMS
from nanopnp.pipeline.case import resolve
from nanopnp.pipeline.checks import case_unknowns
from nanopnp.solve.continuation import default_ladder

CORRECTIONS = ("diffusivity", "mobility", "viscosity", "permittivity", "density")
PHY23 = ("Dielectric decrement", "Dielectric-gradient force")

# Written by hand from section 4: the switches each display term of epnp-ns is assembled under.
UNDER: dict[str, tuple[str, ...]] = {
    "Poisson": (),
    "Nernst\N{EN DASH}Planck": (),
    "Migration": ("migration",),
    "Steric flux": (),
    "Advection": ("flow",),
    "Dielectric decrement": ("flow", "dielectric_gradient_forces"),
    "Momentum": ("flow",),
    "Inertia": ("flow", "inertia"),
    "Velocity continuity": ("flow",),
    "Variable density": ("flow", "variable_density"),
    "Density continuity": ("flow", "variable_density", "density_continuity"),
    "Body force": ("flow",),
    "Dielectric-gradient force": ("flow", "dielectric_gradient_forces"),
    "Corrections": (),
}


def _admitted() -> list[dict[str, bool]]:
    names = [record.name for record in SWITCHES]
    every = product((False, True), repeat=len(names))
    sets = [dict(zip(names, values, strict=True)) for values in every]
    return [values for values in sets if not conflicts(values)]


def test_ver82_phy23_both_terms_or_neither_in_every_admitted_set_of_switches() -> None:
    for record in SWITCHES:
        assert set(record.terms) & set(PHY23) in (set(), set(PHY23)), record.name
    assert [term.name for term in EPNP_NS_TERMS] == list(UNDER)
    admitted = _admitted()
    assert len(admitted) > len(SWITCHES), "the combinations must not be vacuous"
    for values in admitted:
        for name, under in UNDER.items():
            expected = all(values[switch] for switch in under)
            assert in_force(name, values) is expected, (name, values)
        assert in_force(PHY23[0], values) is in_force(PHY23[1], values), values


@pytest.fixture(scope="module")
def mesh() -> ngs.Mesh:
    return CylinderGeometry(radius_nm=2.0, length_nm=4.0).generate(maxh_nm=0.8)


def _state_context(mesh: ngs.Mesh, model: CoupledModel) -> kernel.Context:
    space = model.space(
        mesh,
        CoupledBoundaries(
            potential="wall|end",
            concentration="wall|end",
            velocity="wall|end",
            velocity_axis="axis",
        ),
    )
    state = ngs.GridFunction(space)
    r, z = ngs.x, ngs.y
    values = {
        POTENTIAL: 0.3 * ngs.sin(0.7 * z) * (1.0 + 0.1 * r * r),
        "c_Na+": 1.0 + 0.2 * ngs.cos(0.5 * z) * (1.0 - 0.05 * r * r),
        "c_Cl-": 1.0 - 0.15 * ngs.sin(0.4 * z) * (1.0 + 0.05 * r * r),
        VELOCITY: ngs.CF((0.02 * r * ngs.cos(0.3 * z), 0.04 * (1.0 - 0.1 * r * r))),
        PRESSURE: 0.01 * ngs.sin(0.6 * z) * (1.0 + 0.2 * r * r),
    }
    for field, component in zip(model.fields, state.components, strict=True):
        component.Set(values[field.name])
    functions = dict(zip((f.name for f in model.fields), state.components, strict=True))
    return model.context(mesh, AXISYMMETRIC, trial=functions)


def test_ver82_phy23_the_model_assembles_both_terms_with_the_switch_and_neither_without(
    mesh: ngs.Mesh,
) -> None:
    electrolyte = Electrolyte.from_parameter_file()
    on = CoupledModel(
        electrolyte=electrolyte,
        concentration_M=0.1,
        fluid="electrolyte",
        dielectric_gradient_forces=True,
    )
    assert {term.name for term in on.terms_in_force()} >= set(PHY23)
    context = _state_context(mesh, on)
    by_name = {term.name: term for term in COUPLED_TERMS}
    decrement, force = by_name[PHY23[0]], by_name[PHY23[1]]
    assert decrement.drift is not None and force.force is not None
    for species in on.species:
        assert decrement.drift(context, context.trial, species) is not None, species
    assert force.force(context, context.trial) is not None

    off = CoupledModel(electrolyte=electrolyte, concentration_M=0.1, fluid="electrolyte")
    assert not {term.name for term in off.terms_in_force()} & set(PHY23)

    with pytest.raises(InvalidValueError, match="flow"):
        CoupledModel(electrolyte=electrolyte, flow=False, dielectric_gradient_forces=True)
    with pytest.raises(InvalidValueError, match="log branch"):
        CoupledModel(electrolyte=electrolyte, dielectric_gradient_forces=True, log_variables=True)
    for partner in ("flow", "variable_density"):
        with pytest.raises(InvalidValueError, match=partner):
            CoupledModel(electrolyte=electrolyte, density_continuity=True, **{partner: False})  # type: ignore[arg-type]


def _assigned(document: CaseDocument, path: str, value: object) -> CaseDocument:
    def set_in(block: BaseModel, parts: list[str]) -> BaseModel:
        head, *rest = parts
        inner = value if not rest else set_in(getattr(block, head), rest)
        return block.model_copy(update={head: inner})

    result = set_in(document, path.split("."))
    assert isinstance(result, CaseDocument)
    return result


@pytest.mark.parametrize("record", SWITCHES, ids=lambda record: record.name)
def test_ver82_fr25_each_switch_off_its_default_is_a_deviation_of_the_case_and_the_model(
    record: Switch,
) -> None:
    # The two defaults by a rule are true here, since the validated case solves the flow and a
    # density that its fit moves.
    default = record.by_rule or record.default
    document = _assigned(VALIDATED_DEFAULT_CASE, record.path, not default)
    found = {deviation.path: deviation for deviation in deviations(document)}
    # The forces take the ions off their logarithms, which is a second deviation.
    refuses = record.name == "dielectric_gradient_forces"
    expected = {record.path, "numerics.log_variables"} if refuses else {record.path}
    assert set(found) == expected
    assert found[record.path].value is (not default)
    assert found[record.path].validated is default

    electrolyte = Electrolyte.from_parameter_file()
    # Without the flow each rule reads as false, and without a varying density the second does.
    options = {
        "log_variables": not refuses and record.name != "flow",
        "density_continuity": record.name not in {"flow", "variable_density"},
        record.name: not default,
    }
    model = CoupledModel(electrolyte=electrolyte, **options)  # type: ignore[arg-type]
    assert model.provenance["deviations_from_validated_default"] == sorted(expected)
    validated = CoupledModel(electrolyte=electrolyte, log_variables=True, density_continuity=True)
    assert validated.provenance["deviations_from_validated_default"] == []
    # A model built directly states neither, and says so.
    bare = CoupledModel(electrolyte=electrolyte)
    assert bare.provenance["deviations_from_validated_default"] == sorted(
        each.path for each in SWITCHES if each.by_rule
    )


def test_ver82_the_records_are_the_schemas_and_every_declarations() -> None:
    names = [record.name for record in SWITCHES]
    assert len(set(names)) == len(names)
    terms = {term.name for term in COUPLED_TERMS}
    for record in SWITCHES:
        # A default that follows a rule is no value of the schema, so that a stated one is told.
        held = None if record.by_rule else record.default
        assert schema_default(record.path) == (True, held), record.path
        assert value_at(VALIDATED_DEFAULT_CASE, record.path) is held, record.path
        # Each rule reads the validated model, which solves the flow and a density with a fit.
        read = record.by_rule or record.default
        validated = partial(value_at, VALIDATED_DEFAULT_CASE)
        assert read_default(record.path, validated) == (True, read), record.path
        # A file that states nothing names no fit of the density.
        bare = read and record.name != "density_continuity"
        assert read_default(record.path, {}.get) == (True, bare), record.path
        assert set(record.terms) <= terms, record.name
        for relation in (*record.requires, *record.excludes):
            assert relation.switch in names, (record.name, relation)
    assert deviations(VALIDATED_DEFAULT_CASE) == ()
    for model in MODELS.names():
        assert sorted(declaration(model).switches) == sorted(names), model


# Recorded on the tree before the key existed (WP6.11's plan, item 2), and again where the
# schema's identifier, which the hash covers, moved (WP0.1127): under the old one it is as it was.
DEFAULT_CASE_HASH = "28623c439ebeabf45a561a9e9835f7fe20e3eadb3acca51f5735556932112173"


@pytest.mark.parametrize(
    "path", ["numerics.log_variables", "physics.density_continuity", "physics.migration"]
)
def test_ver82_an_unset_key_moves_no_case_hash_and_no_model_option(path: str) -> None:
    assert CaseArtefact(VALIDATED_DEFAULT_CASE).hash == DEFAULT_CASE_HASH
    single = VALIDATED_DEFAULT_CASE.model_copy(update={"charge": None, "geometry": None})
    single = _assigned(single, "numerics.continuation", "none")
    block, name = path.split(".")
    default = value_at(VALIDATED_DEFAULT_CASE, path)
    record = switch_at(path)
    assert record is not None
    assert name not in CaseArtefact(single).parameters[block]
    for value in (False, True):
        document = _assigned(single, path, value)
        parameters = CaseArtefact(document).parameters
        assert (name in parameters[block]) is (value is not default)
        options = resolve(document).model_options
        # Whatever an unset key reads as, a solve's key holds the value that is not the record's.
        assert (name in options) is (value is not record.default)
        if name in options:
            assert options[name] is value


# NUM-02 as a table: each model at each value of the flow it admits, under each mode.
LOG_BY_DEFAULT = {
    ("epnp-ns", True, "none"): True,
    ("epnp-ns", True, "supg"): True,
    ("epnp-ns", True, "willems2020"): False,
    ("epnp-ns", False, "none"): False,
    ("epnp-ns", False, "supg"): False,
    ("epnp-ns", False, "willems2020"): False,
    ("pnp-ns", True, "none"): True,
    ("pnp-ns", True, "supg"): True,
    ("pnp-ns", True, "willems2020"): False,
    ("pnp-ns", False, "none"): False,
    ("pnp-ns", False, "supg"): False,
    ("pnp-ns", False, "willems2020"): False,
    ("pnp", False, "none"): False,
    ("pnp", False, "supg"): False,
    ("pnp", False, "willems2020"): False,
    ("pb", False, "none"): False,
    ("pb-linear", False, "none"): False,
    ("poisson", False, "none"): False,
}


def _set(document: CaseDocument, values: Mapping[str, object]) -> CaseDocument:
    for path, value in values.items():
        document = _assigned(document, path, value)
    return document


def _single(**values: object) -> CaseDocument:
    # One rung, which takes every switch as it is set.
    plain = VALIDATED_DEFAULT_CASE.model_copy(update={"charge": None, "geometry": None})
    unset = {"numerics.elements.phi": None, "numerics.elements.c": None}
    return _set(plain, {"numerics.continuation": "none", **unset, **values})


def _log_deviates(document: CaseDocument) -> bool:
    found = deviations(document, unknowns=case_unknowns(document))
    return "numerics.log_variables" in {each.path for each in found}


def test_ver82_num02_an_unset_unknown_is_the_logarithm_where_the_model_solves_the_flow() -> None:
    honoured = {
        (name, flow) for name in MODELS.names() for flow in declaration(name).switches["flow"]
    }
    assert {(name, flow) for name, flow, _mode in LOG_BY_DEFAULT} == honoured
    for (name, flow, mode), expected in LOG_BY_DEFAULT.items():
        beside = {"physics.model": name, "physics.flow": flow, "numerics.stabilisation": mode}
        document = _single(**beside)
        assert case_unknowns(document).log_variables is expected, (name, flow, mode)
        assert not _log_deviates(document), (name, flow, mode)
        read = read_default("numerics.log_variables", beside.get)
        assert read == (True, expected), (name, flow, mode)
        for value in (False, True):
            stated = _assigned(document, "numerics.log_variables", value)
            assert case_unknowns(stated).log_variables is value, (name, flow, mode)
            assert _log_deviates(stated) is (value is not expected), (name, flow, mode)


def test_ver82_the_modes_that_keep_primitive_ions_are_those_that_admit_equal_orders() -> None:
    assert set(equal_order_stabilisations()) == PRIMITIVE_MODES


@pytest.mark.parametrize("mode", ["none", "supg", "willems2020"])
def test_ver82_the_case_and_its_model_agree_on_the_unknown_and_its_deviation(mode: str) -> None:
    for value in (None, False, True):
        document = _single(
            **{"numerics.stabilisation": mode, "numerics.log_variables": value},
        )
        resolved = resolve(document)
        model = case_model(resolved).provenance
        assert model["switches"]["log_variables"] is resolved.unknowns.log_variables
        listed = "numerics.log_variables" in model["deviations_from_validated_default"]
        assert listed is _log_deviates(document), (mode, value)


def test_ver82_the_rule_moves_no_solve_key_of_a_model_without_the_flow(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def keys() -> tuple[str, str]:
        still = resolve(_single(**{"physics.flow": False})).solve_provenance
        moving = resolve(_single()).solve_provenance
        return content_hash("key", still), content_hash("key", moving)

    ruled = keys()
    monkeypatch.setattr(switches, "LOG_WHERE_FLOW", False)
    without = keys()
    assert ruled[0] == without[0]
    assert ruled[1] != without[1]


# PHY-07 as a table: each model at each value of the flow and of the varying density that it
# admits, beside the parts of the density's correction that are on; the shipped set fits the
# concentration alone.
FITTED, UNFITTED, NONE = (True, True), (False, True), None
MASS_KEPT: dict[tuple[str, bool, bool, tuple[bool, bool] | None], bool] = {
    ("epnp-ns", True, True, FITTED): True,
    ("epnp-ns", True, True, UNFITTED): False,
    ("epnp-ns", True, True, NONE): False,
    ("epnp-ns", True, False, FITTED): False,
    ("epnp-ns", False, True, FITTED): False,
    ("epnp-ns", False, False, FITTED): False,
    ("pnp-ns", True, True, NONE): False,
    ("pnp-ns", False, True, NONE): False,
    ("pnp", False, False, NONE): False,
}
CONTINUITY = "physics.density_continuity"


def _dense(key: tuple[str, bool, bool, tuple[bool, bool] | None]) -> CaseDocument:
    model, flow, varying, fit = key
    classical = {
        f"electrolyte.corrections.{name}.model": "none"
        for name in (*CORRECTIONS, "steric")
        if model == "pnp-ns" or (model == "pnp" and name in {"viscosity", "density"})
    }
    density = "electrolyte.corrections.density"
    concentration, wall = fit or (True, True)
    return _single(
        **{
            "physics.model": model,
            "physics.flow": flow,
            "physics.variable_density": varying,
            "physics.inertia": model != "pnp",
            **classical,
            f"{density}.concentration": concentration,
            f"{density}.wall": wall,
            **({f"{density}.model": "none"} if fit is None else {}),
        }
    )


def _continuity_deviates(document: CaseDocument) -> bool:
    found = deviations(document, unknowns=case_unknowns(document))
    return CONTINUITY in {each.path for each in found}


@pytest.mark.parametrize("key", MASS_KEPT, ids=lambda key: "-".join(map(str, key)))
def test_ver82_phy07_an_unset_continuity_keeps_the_mass_where_a_fit_moves_the_density(
    key: tuple[str, bool, bool, tuple[bool, bool] | None],
) -> None:
    # Two readers that part would record a run of one balance as one of the other.
    kept, document = MASS_KEPT[key], _dense(key)
    admitted = {
        (name, flow, varying)
        for name in ("epnp-ns", "pnp-ns", "pnp")
        for flow, varying in product(
            declaration(name).switches["flow"], declaration(name).switches["variable_density"]
        )
    }
    assert {each[:3] for each in MASS_KEPT} == admitted

    def solved(document: CaseDocument) -> dict[str, object]:
        resolved = resolve(document)
        model = case_model(resolved).provenance
        assert model["switches"]["density_continuity"] is resolved.unknowns.density_continuity
        listed = CONTINUITY in model["deviations_from_validated_default"]
        assert listed is _continuity_deviates(document)
        return dict(resolved.solve_provenance)

    unset = solved(document)
    assert case_unknowns(document).density_continuity is kept
    assert not _continuity_deviates(document)
    assert unset["model_options"].get("density_continuity", False) is kept  # type: ignore[attr-defined]
    # Stated off, it is solved as every case was before the rule, under the same key.
    off = _assigned(document, CONTINUITY, False)
    assert _continuity_deviates(off) is kept
    assert "density_continuity" not in solved(off)["model_options"]  # type: ignore[operator]
    on = _assigned(document, CONTINUITY, True)
    if kept:
        assert solved(on) == unset
    else:
        # Beside no gradient of the density, or in a model without the term, it would be recorded
        # and never assembled.
        with pytest.raises(CaseValidationError, match=re.escape(CONTINUITY)):
            resolve(on)


def test_ver82_phy07_a_correction_file_is_read_beside_its_case_and_not_where_one_works(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Another file of that name in the working directory refused the case, or gave it the
    # default of a density that it does not have.
    held = yaml.safe_load(correction_file("willems2020_nacl").read_text("utf-8"))
    (tmp_path / "case").mkdir()
    (tmp_path / "case" / "mine.yaml").write_text(yaml.safe_dump(held), "utf-8")
    monkeypatch.chdir(tmp_path)
    document = _assigned(_single(), "electrolyte.corrections.density.model", "mine.yaml")
    (tmp_path / "case" / "case.yaml").write_text(dumps_case(document), "utf-8")
    del held["solvent"]["density"]["fc"]
    for other in ("schema: no-correction-file", yaml.safe_dump(held)):
        (tmp_path / "mine.yaml").write_text(other, "utf-8")
        case = Case.load(tmp_path / "case" / "case.yaml")
        assert resolve(case, base=case.source.base).unknowns.density_continuity


def test_ver82_num02_a_permittivity_file_is_read_beside_its_case_and_not_where_one_works(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Another file of that name in the working directory refused a case that asks for the force on
    # an analyte, or solved its ions' logarithms beside a fit that refuses them.
    held = yaml.safe_load(correction_file("willems2020_nacl").read_text("utf-8"))
    (tmp_path / "case").mkdir()
    (tmp_path / "case" / "mine.yaml").write_text(yaml.safe_dump(held), "utf-8")
    monkeypatch.chdir(tmp_path)
    forced = _single(outputs=["current", "analyte_force"])
    document = _assigned(forced, "electrolyte.corrections.permittivity.model", "mine.yaml")
    (tmp_path / "case" / "case.yaml").write_text(dumps_case(document), "utf-8")
    del held["solvent"]["permittivity"]["fc"]
    for other in ("schema: no-correction-file", yaml.safe_dump(held)):
        (tmp_path / "mine.yaml").write_text(other, "utf-8")
        case = Case.load(tmp_path / "case" / "case.yaml")
        assert not case_unknowns(case).log_variables
        solved = resolve(case, base=case.source.base).unknowns
        assert (solved.log_variables, solved.c) == (False, "P3")


def test_ver82_phy22_a_model_that_lists_no_density_continuity_refuses_it_on() -> None:
    electrolyte = Electrolyte.from_parameter_file()
    without = tuple(term for term in COUPLED_TERMS if term.name != "Density continuity")
    with pytest.raises(InvalidValueError, match="lists no term 'Density continuity'"):
        CoupledModel(electrolyte=electrolyte, terms=without, density_continuity=True)
    kept = CoupledModel(electrolyte=electrolyte, terms=without, log_variables=True)
    assert CONTINUITY not in kept.provenance["deviations_from_validated_default"]


def test_ver82_num18_the_ladder_keeps_the_mass_in_its_corrected_rungs_alone(
    mesh: ngs.Mesh,
) -> None:
    # The first rung with the flow has a constant density: the term there is a deviation of a run
    # that the case never asked for.
    rungs = default_ladder(mesh, bias_V=0.05, log_variables=True, density_continuity=True)
    flowing = {rung.name: rung.model.provenance for rung in rungs if rung.stage >= 6}
    held = {name: made["switches"]["density_continuity"] for name, made in flowing.items()}
    assert held["6-flow"] is False and set(held.values()) == {False, True}
    assert all(held[rung.name] for rung in rungs if rung.stage >= 7)
    for name, made in flowing.items():
        assert CONTINUITY not in made["deviations_from_validated_default"], name


FORCES = "physics.dielectric_gradient_forces"
FORCED: dict[str, dict[str, object]] = {
    "dielectric forces": {FORCES: True},
    "analyte": {"outputs": ["current", "analyte_force"]},
}
"""What each kind of case that refuses logarithms asks for."""


@pytest.mark.parametrize("kind", FORCED)
def test_ver82_num02_a_case_that_refuses_logarithms_and_states_nothing_takes_third_order(
    kind: str,
) -> None:
    unset = _single(**FORCED[kind])
    resolved = resolve(unset)
    solved = resolved.unknowns
    assert (solved.log_variables, solved.phi, solved.c) == (False, "P3", "P3")
    assert resolved.model_options["order"] == 3
    assert case_model(resolved).provenance["elements"]["concentration"] == 3
    # The default is the logarithm, so the case is away from it though it states nothing.
    assert _log_deviates(unset)
    assert (
        "numerics.log_variables"
        in (case_model(resolved).provenance["deviations_from_validated_default"])
    )

    # Any of the three keys, stated, is the case's own choice.
    orders = {"numerics.elements.phi": "P2", "numerics.elements.c": "P2"}
    for stated in ({"numerics.log_variables": False}, orders):
        chosen = case_unknowns(_set(unset, stated))
        assert (chosen.log_variables, chosen.phi, chosen.c) == (False, "P2", "P2"), stated
    # Logarithms, stated, are refused, and the message gives both parts of the way out.
    with pytest.raises(CaseValidationError) as raised:
        resolve(_assigned(unset, "numerics.log_variables", True))
    message = str(raised.value)
    assert "numerics.log_variables: false" in message
    assert "numerics.elements.phi and numerics.elements.c at P3" in message
    # A mode whose ions are primitive by default keeps its order beside them.
    kept = case_unknowns(_assigned(unset, "numerics.stabilisation", "willems2020"))
    assert (kept.log_variables, kept.log_default, kept.phi) == (False, False, "P2")


def test_ver82_a_force_on_an_analyte_refuses_logarithms_only_beside_a_fit() -> None:
    fit = "electrolyte.corrections.permittivity"
    asked = _single(outputs=["current", "analyte_force"])
    assert not case_unknowns(asked).log_variables
    unfitted = _set(asked, {f"{fit}.concentration": False, f"{fit}.wall": False})
    solved = case_unknowns(unfitted)
    assert (solved.log_variables, solved.phi) == (True, "P2")


@pytest.mark.parametrize("kind", FORCED)
def test_ver82_an_unset_order_keys_as_the_stated_one_only_where_it_reads_so(
    monkeypatch: pytest.MonkeyPatch, kind: str
) -> None:
    orders = {"numerics.elements.phi": "P2", "numerics.elements.c": "P2"}
    pairs = {
        "plain": (_single(), _single(**orders)),
        kind: (_single(**FORCED[kind]), _single(**FORCED[kind], **orders)),
    }
    same = {
        name: CaseArtefact(unset).hash == CaseArtefact(stated).hash
        for name, (unset, stated) in pairs.items()
    }
    assert same == {"plain": True, kind: False}
    ruled = {name: CaseArtefact(stated).hash for name, (_unset, stated) in pairs.items()}
    monkeypatch.setattr(switches, "LOG_WHERE_FLOW", False)
    for name, (unset, stated) in pairs.items():
        # Without the rule every unset order reads as P2; a case that states its orders keeps its
        # hash whatever the rule says.
        assert CaseArtefact(unset).hash == CaseArtefact(stated).hash == ruled[name]


def test_ver82_a_models_changes_are_told_from_what_its_unset_keys_read() -> None:
    def changed(numerics: dict[str, object], **physics: object) -> dict[str, object]:
        body = {"physics": {"model": "epnp-ns", **physics}, "numerics": numerics}
        return {each.path: each.default for each in mapping_changes(body)}

    log = "numerics.log_variables"
    assert changed({}) == {}
    assert changed({"log_variables": True}) == {}
    assert changed({"log_variables": False}) == {log: True}
    assert changed({"log_variables": True}, flow=False) == {"physics.flow": True, log: False}
    assert changed({"elements": {"phi": "P2", "c": "P2"}}) == {}
    # A model file whose density has no fit is not said to be away from a rule it does not follow.
    fitted = {"density": {"model": "willems2020_nacl"}}
    for corrections, kept in ((fitted, True), ({}, False)):
        body = {
            "physics": {"model": "epnp-ns", "density_continuity": False},
            "electrolyte": {"corrections": corrections},
        }
        found = {each.path: each.default for each in mapping_changes(body)}
        assert found.get(CONTINUITY) is (True if kept else None)
    third = changed({"elements": {"phi": "P3", "c": "P3"}})
    assert third == {"numerics.elements.phi": "P2", "numerics.elements.c": "P2"}
