"""VER-56: the physics-model interface is the only route to a model (FR-20, QR-14)."""

from __future__ import annotations

import ast
import math
import re
import subprocess
import sys
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import replace
from pathlib import Path
from typing import TYPE_CHECKING, Any, cast

import pytest
import yaml

import nanopnp
from nanopnp import Case, Session
from nanopnp.charge.stage import ResolvedFields, read_fields
from nanopnp.core.constants import thermal_voltage
from nanopnp.core.errors import InvalidValueError
from nanopnp.core.hashing import content_hash
from nanopnp.core.typing import Option
from nanopnp.geometry.pore import CylinderPore
from nanopnp.io.artefact import SOLUTION_SCHEMA
from nanopnp.io.case import CaseValidationError
from nanopnp.io.resolved import SOLVE_ALGORITHM_REVISION
from nanopnp.io.store import Store
from nanopnp.io.switches import SWITCHES
from nanopnp.materials.corrections import load_corrections
from nanopnp.materials.electrolyte import Electrolyte
from nanopnp.mesh.adapter import from_ngsolve, write_msh41
from nanopnp.mesh.ingest import MeshVocabularyError, deployed_mesh, ingest
from nanopnp.mesh.primitives import mesh_cylinder_pore
from nanopnp.mesh.sizing import case_debye_length_nm
from nanopnp.numerics.measures import AXISYMMETRIC, PLANAR, FixedCharge, Measures
from nanopnp.physics import registry, steric
from nanopnp.physics.coefficients import SATURATED_WALL_DISTANCE_NM
from nanopnp.physics.interface import ModelBuilder, ModelDeclaration, ModelSolution
from nanopnp.physics.single_field import ElectrostaticModel
from nanopnp.pipeline.case import loads_case, resolve
from nanopnp.pipeline.checks import options_at
from nanopnp.post import outputs
from nanopnp.solve.continuation import default_ladder
from nanopnp.solve.state import WALL_DISTANCE_ENTRY, ladder, restore

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.io.resolved import ResolvedCase
    from nanopnp.physics.coupled_model import CoupledModel
    from nanopnp.pipeline.run import RunResult

PACKAGE = Path(nanopnp.__file__).parent
TOOLS = PACKAGE.parent / "nanopnp_dev"
REPOSITORY = PACKAGE.parents[1]
QUICKSTART = REPOSITORY / "examples" / "01-quickstart" / "quickstart.case.yaml"

MODEL_CLASSES = frozenset({"CoupledModel", "ElectrostaticModel", "PoissonModel", "COUPLED_MODELS"})
"""Identifiers a layer outside ``physics/`` must not name (section 5.4.3 NOTE)."""

LADDER = ("solve/continuation.py", "default_ladder")
"""The one function outside ``physics/`` that names models (WP26 D14, section 6.5)."""

DECLARED_DEFAULTS = (
    ("io/case/solve.py", "Physics"),
    ("io/defaults.py", "_VALIDATED_DEFAULTS"),
    ("nanopnp_dev/rest.py", "CLASSICAL"),
    ("nanopnp_dev/rest.py", "FULL"),
)
"""Where a model's name is *written down* as data rather than dispatch: the schema's
default ``physics.model``, the validated default case every deviation is measured
against (FR-25), and the two models that the cases of VER-138's harness state.
Exempt from the literal rule only; none may compare with a model name or name a model class."""

SOLVE_HASHES = {
    "epnp-ns": "e322cc39848e3a363ec7465d33cb0677531b019ad90710c1fa5946bd24abc3fe",
    "pnp-ns": "bb18ba45eabe44c5e511a3d7aed44ed260ac11d1417e86352d718a9aec4151d9",
    "pnp": "ec8026303eee0cc7e8e250e4fd9d852284566fdc0d6e1a3e858f6d33d9852dba",
    "pb": "010e94e45e2c14177a2f6f2bd4b7bf493ec22dd452f6a8fade6c0c041eb8a5bc",
    "pb-linear": "25d834fea86e63d45546bf8475ec3fe2de43e99b3d35e50a068b16cd4181349a",
}
"""``content_hash(SOLUTION_SCHEMA, solve_provenance)`` of the quick-start variants,
re-recorded in WP42, again when the key gained
``field_floor_ratio`` and ``algorithm_revision`` (REV-71), at revision 2 (WP7.09),
each digest at revision 1 being the one before, and at revision 3 (WP12.01), each digest at
revision 2 being the one before once ``log_variables: true``, which the two models with the flow
now solve by default, is taken out of the model's options. ``epnp-ns``'s moved once more with the
default of the density continuity (WP12.02): it is the digest before once ``density_continuity:
true`` is taken out of the options.

The stage-10 key itself. Its inputs are the case's own values -- no float in it is
computed -- so the digest is the same on every platform."""

_PB = "e3e283c19d22981885507c78f84d525e032b48b4da15203f26dc3c19ce713137"
_PB_SINH = "9b707ed86894cf206ce882d1f6dc10077c6ee97e908fae648f0078112f5a53e5"
_EQUILIBRIUM = "074049c0d4d24f7aa92980824a0aff5ccb68e11c0ea2b51ba1dc6e42a33ccfc8"
_FLOW = "b1ebb610fde6118348150019ac8807ddf5f2b4bae00aedf3ea75d0f8e8ec8ac4"
_STERIC = "fd41bfa8da263e0534de41aadc2e099cd42014cf7bd84e7dc221eb856407c509"
_BIAS = tuple((f"5-ramp-bias-+{mV}mV", _EQUILIBRIUM) for mV in (10, 20, 30, 40, 50))
_SALT = ("9-salt-0.05946M", "9-salt-0.07071M", "9-salt-0.08409M", "9-salt-0.1M")
RUNG_HASHES: dict[str, tuple[tuple[str, str], ...]] = {
    "epnp-ns": (
        ("1-pb-linear", _PB),
        ("2-pb", _PB_SINH),
        ("3-equilibrium-pnp", _EQUILIBRIUM),
        *_BIAS,
        ("6-flow", _FLOW),
        ("7-corrections", "d50f117cd54c5c5dc8e75804c34dfbb92046d84725061d6ffdd840fcce826b4c"),
        ("8-steric", _STERIC),
        *((name, _STERIC) for name in _SALT),
    ),
    "pnp-ns": (
        ("1-pb-linear", _PB),
        ("2-pb", _PB_SINH),
        ("3-equilibrium-pnp", _EQUILIBRIUM),
        *_BIAS,
        ("6-flow", _FLOW),
        *((name, _FLOW) for name in _SALT),
    ),
}
"""Each rung's name and the digest of its model's provenance less ``scales``, on ``main``.

``scales`` is left out because it carries computed floats (``lambda_D``, ``Pe``,
``Re``) whose last bit is the platform's ``libm``; its concentration is asserted
separately. Recorded from a worktree of ``e58b2bf`` and confirmed equal on this
branch (WP26 Outcomes); re-recorded when the provenance's switches gained
``density_continuity``, each equal to the old digest with that key removed (WP7.09), and
in the same way when they gained ``migration`` (WP0.1127). Re-recorded when each coupled rung's
record gained ``pressure_unknown`` and its ions' logarithms (WP12.01): each equals the old digest
with that key removed, ``log_variables`` set back to false and, on the rungs without the flow, its
path taken out of the deviations. The two corrected rungs of ``epnp-ns`` moved again when the
density continuity became the default (WP12.02): each equals the old digest with that switch set
back to false."""


def _registered_names() -> frozenset[str]:
    return frozenset(registry.MODELS.names())


def _lines_of(tree: ast.Module, relative: str, scopes: tuple[tuple[str, str], ...]) -> set[int]:
    wanted = {name for path, name in scopes if path == relative}
    lines: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef | ast.ClassDef):
            names = {node.name}
        elif isinstance(node, ast.Assign | ast.AnnAssign):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            names = {target.id for target in targets if isinstance(target, ast.Name)}
        else:
            continue
        if names & wanted:
            lines.update(range(node.lineno, (node.end_lineno or node.lineno) + 1))
    return lines


def _docstrings(tree: ast.Module) -> set[int]:
    return {
        id(node.value)
        for node in ast.walk(tree)
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant)
    }


def _constants(node: ast.AST) -> Iterator[object]:
    if isinstance(node, ast.Constant):
        yield node.value
    elif isinstance(node, ast.Tuple | ast.List | ast.Set):
        for element in node.elts:
            yield from _constants(element)


def model_dispatch(source: str, relative: str, *, exempt: bool = True) -> list[str]:
    tree = ast.parse(source)
    ladder = _lines_of(tree, relative, (LADDER,)) if exempt else set()
    defaults = _lines_of(tree, relative, DECLARED_DEFAULTS) if exempt else set()
    documentation = _docstrings(tree)
    names = _registered_names()
    found: list[str] = []
    for node in ast.walk(tree):
        line = getattr(node, "lineno", None)
        if line in ladder:
            continue
        if isinstance(node, ast.Name) and node.id in MODEL_CLASSES:
            found.append(f"{relative}:{line}: names {node.id}")
        elif isinstance(node, ast.Attribute) and node.attr in MODEL_CLASSES:
            found.append(f"{relative}:{line}: names {node.attr}")
        elif isinstance(node, ast.ImportFrom):
            found += [
                f"{relative}:{line}: imports {alias.name}"
                for alias in node.names
                if alias.name in MODEL_CLASSES
            ]
        elif isinstance(node, ast.Compare):
            for operand in (node.left, *node.comparators):
                hits = sorted({value for value in _constants(operand) if value in names})
                found += [f"{relative}:{line}: compares with {hit!r}" for hit in hits]
        elif isinstance(node, ast.MatchValue):
            found += [
                f"{relative}:{line}: matches {value!r}"
                for value in _constants(node.value)
                if value in names
            ]
        elif (
            isinstance(node, ast.Constant)
            and node.value in names
            and id(node) not in documentation
            and line not in defaults
        ):
            found.append(f"{relative}:{line}: spells the model name {node.value!r}")
    return found


def test_ver56_no_layer_outside_physics_names_a_model_or_its_class() -> None:
    found: list[str] = []
    walked = {"library": 0, "tools": 0}
    for path in sorted((*PACKAGE.rglob("*.py"), *TOOLS.rglob("*.py"))):
        relative = path.relative_to(PACKAGE.parent).as_posix().removeprefix("nanopnp/")
        if relative.startswith("physics/"):
            continue
        walked["tools" if path.is_relative_to(TOOLS) else "library"] += 1
        found += model_dispatch(path.read_text(encoding="utf-8"), relative)
    assert walked["library"] > 50 and walked["tools"] > 10, f"the walk read too little: {walked}"
    assert not found, "\n".join(found)


def test_ver56_the_source_walk_fires_where_it_should() -> None:
    source = (PACKAGE / "physics" / "registry.py").read_text(encoding="utf-8")
    assert model_dispatch(source, "physics/registry.py")
    for snippet in (
        'if resolved.model == "pnp":\n    pass',
        'if model in ("epnp-ns", "pnp-ns"):\n    pass',
        "isinstance(model, CoupledModel)",
        "from nanopnp.physics.single_field import ElectrostaticModel",
        "import nanopnp.physics.single_field as m\nm.PoissonModel",
        'match name:\n    case "pb":\n        pass',
        'model = create("poisson", order=2)',
    ):
        assert model_dispatch(snippet, "snippet.py"), snippet
    assert not model_dispatch('"""The pnp model."""\nx = 1', "snippet.py")
    for relative, _ in (LADDER, *DECLARED_DEFAULTS):
        root = PACKAGE.parent if relative.startswith(f"{TOOLS.name}/") else PACKAGE
        source = (root / relative).read_text(encoding="utf-8")
        assert model_dispatch(source, relative, exempt=False), relative
        assert not model_dispatch(source, relative), relative


ELECTROSTATIC_PHYSICS = "{model: %s, flow: false, variable_density: false, inertia: false}"


def case_text(
    mesh: Path | str = "absent.msh",
    *,
    physics: str = "{model: epnp-ns, solid_permittivities: {membrane: 3.2}}",
    continuation: str = "none",
    outputs: str = "[current]",
    inputs: str = "",
    groups: str = "",
    name: str = "interface",
) -> str:
    mapping = f", groups: {groups}" if groups else ""
    return f"""
schema: nanopnp/case/v0.10
name: {name}
inputs:
  mesh: {{path: {mesh}, format: msh41{mapping}}}{inputs}
electrolyte:
  species: [{{name: Na+, z: +1}}, {{name: Cl-, z: -1}}]
  concentration_M: 0.1
  parameters: willems2020_nacl
boundary_conditions: {{bias_V: 0.05, ground: cis}}
physics: {physics}
numerics: {{continuation: {continuation}}}
outputs: {outputs}
"""


def _refusal(text: str) -> str:
    with pytest.raises(CaseValidationError) as raised:
        resolve(loads_case(text))
    return str(raised.value)


@pytest.mark.records
def test_ver56_every_registered_model_states_its_terms() -> None:
    defined: set[str] = set()
    for chapter in ("04-physics.md", "06-numerics.md"):
        text = (REPOSITORY / "specification" / chapter).read_text(encoding="utf-8")
        defined |= set(re.findall(r"^\*\*((?:PHY|NUM)-\d+)\.\*\*", text, flags=re.MULTILINE))
    assert {"PHY-03", "PHY-04", "PHY-21", "NUM-04"} <= defined
    for name in registry.MODELS.names():
        declared = registry.declaration(name)
        assert declared.terms, name
        for term in declared.terms:
            assert term.clause in defined, (name, term)
            assert term.equation.strip(), (name, term)
            for switch in term.switches:
                assert switch in {record.name for record in SWITCHES}, (name, term)
                assert True in declared.switches[switch], (name, term)
            if term.correction is not None:
                assert term.correction not in declared.unread, (name, term)
                assert options_at(term.correction), (name, term)


DECLARED_TERMS = {
    "epnp-ns": (
        ("Poisson", "PHY-03"),
        ("Nernst\N{EN DASH}Planck", "PHY-04"),
        ("Migration", "PHY-04"),
        ("Steric flux", "PHY-05"),
        ("Advection", "PHY-04"),
        ("Dielectric decrement", "PHY-23"),
        ("Momentum", "PHY-07"),
        ("Inertia", "NUM-04"),
        ("Velocity continuity", "NUM-04"),
        ("Variable density", "NUM-04"),
        ("Density continuity", "PHY-07"),
        ("Body force", "PHY-08"),
        ("Dielectric-gradient force", "PHY-23"),
        ("Corrections", "PHY-10"),
    ),
    "pnp-ns": (
        ("Poisson", "PHY-03"),
        ("Nernst\N{EN DASH}Planck", "PHY-04"),
        ("Migration", "PHY-04"),
        ("Advection", "PHY-04"),
        ("Momentum", "PHY-07"),
        ("Inertia", "NUM-04"),
        ("Velocity continuity", "NUM-04"),
        ("Body force", "PHY-08"),
        ("No corrections", "PHY-21"),
    ),
    "pnp": (
        ("Poisson", "PHY-03"),
        ("Nernst\N{EN DASH}Planck", "PHY-04"),
        ("Migration", "PHY-04"),
        ("Steric flux", "PHY-05"),
        ("Corrections", "PHY-10"),
    ),
    "pb": (("Poisson\N{EN DASH}Boltzmann", "PHY-21"),),
    "pb-linear": (("Linearised Poisson\N{EN DASH}Boltzmann", "PHY-21"),),
    "poisson": (("Poisson", "PHY-21"),),
}
"""Each registered model's display records, by name and clause, as section 5.4.4 lists them."""


# FR-40, section 5.4.4
def test_ver56_the_declared_terms_are_the_ones_the_built_model_assembles() -> None:
    assert sorted(registry.MODELS.names()) == sorted(DECLARED_TERMS)
    for name, table in DECLARED_TERMS.items():
        declared = registry.declaration(name)
        built = registry.create(name, concentration_M=0.1)
        assert built.terms == declared.kernel_terms, name
        shown = tuple(term.display for term in built.terms if term.display is not None)
        assert declared.terms == shown, name
        assert tuple((term.name, term.clause) for term in declared.terms) == table, name


def test_ver56_a_model_whose_list_is_not_its_declaration_is_refused() -> None:
    declared = registry.declaration("pnp")
    others = registry.declaration("epnp-ns").kernel_terms
    with (
        registered("mislisted", registry.coupled_builder("mislisted", others), declared),
        pytest.raises(InvalidValueError, match="Its declaration lists"),
    ):
        registry.create("mislisted")
    twice = (*declared.kernel_terms, declared.kernel_terms[0])
    builder = registry.coupled_builder("twice", twice)
    with pytest.raises(InvalidValueError, match="more than once"):
        registry.MODELS.register(
            "twice", registry.Model(builder, replace(declared, kernel_terms=twice))
        )
    assert "twice" not in registry.MODELS.names()


def test_ver56_a_term_left_out_of_the_list_is_not_assembled_whatever_its_switch() -> None:
    declared = registry.declaration("pnp")
    terms = tuple(term for term in declared.kernel_terms if term.name != "Steric flux")
    builder = registry.coupled_builder("pnp-without-steric", terms, flow=False)
    with registered("pnp-without-steric", builder, replace(declared, kernel_terms=terms)):
        without = cast("CoupledModel", registry.create("pnp-without-steric"))
    with_steric = cast("CoupledModel", registry.create("pnp"))
    assert without.electrolyte.switches.steric == with_steric.electrolyte.switches.steric != "none"
    assert "Steric flux" not in {term.name for term in without.terms_in_force()}
    assert "Steric flux" in {term.name for term in with_steric.terms_in_force()}
    assert with_steric.steric and not without.steric
    deviations = without.provenance["deviations_from_validated_default"]
    assert "electrolyte.corrections.steric.model" in deviations
    with pytest.raises(InvalidValueError, match="lists no term"):
        registry.create("pnp-ns", dielectric_gradient_forces=True)


# PHY-21
def test_ver56_an_unhonoured_switch_is_refused_naming_model_key_and_values() -> None:
    message = _refusal(
        case_text(physics="{model: pnp, flow: true, solid_permittivities: {membrane: 3.2}}")
    )
    assert "'pnp'" in message and "physics.flow" in message
    assert "physics.flow must be false" in message
    assert "epnp-ns, pnp-ns" in message


# PHY-21
def test_ver56_solids_beside_a_model_without_them_are_refused() -> None:
    physics = "{model: pb, flow: false, variable_density: false, inertia: false, "
    message = _refusal(
        case_text(physics=physics + "solid_permittivities: {membrane: 3.2}}", outputs="[]")
    )
    assert "'pb'" in message and "physics.solid_permittivities" in message
    assert "poisson" in message


@pytest.mark.parametrize(
    ("model", "supplied"),
    [("pb", "charge"), ("pb-linear", "charge"), ("pb", "eps_r"), ("pb-linear", "eps_r")],
)
def test_phy24_a_supplied_field_beside_poisson_boltzmann_is_refused(
    model: str, supplied: str
) -> None:
    inputs = f"\n  {supplied}: {{path: field.yaml, format: field1}}"
    message = _refusal(
        case_text(physics=ELECTROSTATIC_PHYSICS % model, outputs="[]", inputs=inputs)
    )
    assert f"'{model}'" in message and f"inputs.{supplied}" in message
    assert "poisson" in message and "epnp-ns" in message


def _divalent() -> Electrolyte:
    salt = Electrolyte.from_parameter_file("willems2020_nacl")
    return replace(salt, species=(replace(salt.species[0], valence=2), salt.species[1]))


# PHY-21
def test_fr19_poisson_boltzmann_refuses_a_salt_that_is_not_symmetric_monovalent() -> None:
    divalent = _divalent()
    for name in ("pb", "pb-linear"):
        with pytest.raises(InvalidValueError, match=r"symmetric monovalent.*z = \+2"):
            registry.create(name, electrolyte=divalent)
    assert registry.create("poisson", electrolyte=divalent).name == "poisson"


# NUM-18
def test_fr19_the_ladder_initialisers_state_their_own_debye_length_for_any_salt() -> None:
    divalent = _divalent()
    stated = registry.create("pb", electrolyte=divalent, debye_length_nm=0.5)
    assert isinstance(stated, ElectrostaticModel)
    assert stated.debye_length_nm == 0.5
    with pytest.raises(InvalidValueError, match="finite and positive"):
        registry.create("pb-linear", debye_length_nm=0.0)
    mesh = mesh_cylinder_pore(CylinderPore(), maxh_nm=4.0)
    rungs = default_ladder(mesh, electrolyte=divalent, solid_permittivities={"membrane": 3.2})
    assert [rung.model.name for rung in rungs[:2]] == ["pb-linear", "pb"]


def test_ver56_building_a_model_while_resolving_imports_no_backend() -> None:
    script = f"""
import sys
from nanopnp.pipeline.case import loads_case, resolve
from nanopnp.pipeline.case import resolve
texts = {[case_text(), case_text(physics=ELECTROSTATIC_PHYSICS % "pb", outputs="[]")]!r}
texts.append({case_text(physics=ELECTROSTATIC_PHYSICS % "poisson", outputs="[]")!r})
for text in texts:
    resolve(loads_case(text))
print(sorted(name for name in ("ngsolve", "netgen") if name in sys.modules))
"""
    completed = subprocess.run(
        [sys.executable, "-c", script], capture_output=True, text=True, check=True
    )
    assert completed.stdout.strip() == "[]", completed.stderr


def _quickstart_variants() -> dict[str, str]:
    base = _with_supplied_mesh(QUICKSTART.read_text(encoding="utf-8"))
    corrections_block = (
        "  corrections:\n"
        "    diffusivity:  {model: willems2020_nacl}\n"
        "    mobility:     {model: willems2020_nacl}\n"
        "    viscosity:    {model: willems2020_nacl}\n"
        "    permittivity: {model: willems2020_nacl}\n"
        "    density:      {model: willems2020_nacl}\n"
        "    steric:       {model: borukhov}\n"
    )
    pnp_base = base.replace("    viscosity:    {model: willems2020_nacl}\n", "").replace(
        "    density:      {model: willems2020_nacl}\n", ""
    )
    electrostatic = (
        base.replace(corrections_block, "")
        .replace(
            "  solid_permittivities: {membrane: 3.2}\n",
            "  flow: false\n"
            "  variable_density: false\n"
            "  inertia: false\n"
            "  dielectric_gradient_forces: false\n",
        )
        .replace("continuation: default_ladder", "continuation: none")
        .replace("outputs: [current, transport_numbers, eof_rate]", "outputs: []")
    )
    return {
        "epnp-ns": base,
        "pnp-ns": base.replace(corrections_block, "").replace("model: epnp-ns", "model: pnp-ns"),
        "pnp": (
            pnp_base.replace(
                "model: epnp-ns",
                "model: pnp\n  flow: false\n  variable_density: false\n  inertia: false",
            )
            .replace("continuation: default_ladder", "continuation: none")
            .replace("eof_rate]", "rectification]")
        ),
        "pb": electrostatic.replace("model: epnp-ns", "model: pb"),
        "pb-linear": electrostatic.replace("model: epnp-ns", "model: pb-linear"),
    }


@pytest.mark.parametrize("model", sorted(SOLVE_HASHES))
def test_ver56_the_stage_ten_key_of_each_model_is_the_one_main_recorded(model: str) -> None:
    resolved = resolve(loads_case(_quickstart_variants()[model]))
    assert content_hash(SOLUTION_SCHEMA, resolved.solve_provenance) == SOLVE_HASHES[model]


def test_ver56_the_stage_ten_key_moves_with_the_algorithm_revision(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    resolved = resolve(loads_case(_quickstart_variants()["epnp-ns"]))
    before = content_hash(SOLUTION_SCHEMA, resolved.solve_provenance)
    revision = SOLVE_ALGORITHM_REVISION + 1
    monkeypatch.setattr("nanopnp.io.resolved.SOLVE_ALGORITHM_REVISION", revision)
    assert content_hash(SOLUTION_SCHEMA, resolved.solve_provenance) != before
    assert resolved.provenance["algorithm_revision"] == revision


# NUM-14, PHY-07
def test_ver56_a_solve_whose_grad_div_left_the_density_out_is_not_taken_from_the_store() -> None:
    # Before grad-div penalised the whole residual, such a case solved another equation under the
    # key it would have now.
    def held(mode: str, kept: bool) -> object:
        text = _quickstart_variants()["epnp-ns"].replace("continuation: default_ladder", "")
        document = yaml.safe_load(text)
        document["numerics"] |= {"continuation": "none", "stabilisation": mode}
        document["physics"]["density_continuity"] = kept
        return resolve(loads_case(yaml.safe_dump(document))).solve_provenance.get("grad_div")

    assert held("willems2020", True) == "whole residual"
    for mode, kept in (("willems2020", False), ("supg", True), ("none", True)):
        assert held(mode, kept) is None, (mode, kept)


def test_ver56_a_registered_steric_model_moves_the_solve_key(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    with steric.STERIC_MODELS.scoped():
        steric.STERIC_MODELS.register("borukhov-copy", steric.steric_form("borukhov"))
        text = _quickstart_variants()["epnp-ns"]
        base = resolve(loads_case(text)).solve_provenance
        copy = resolve(
            loads_case(
                text.replace(
                    "steric:       {model: borukhov", "steric:       {model: borukhov-copy"
                )
            )
        ).solve_provenance
        assert copy["electrolyte"]["steric_model"] == "borukhov-copy"
        assert {**copy, "electrolyte": {**copy["electrolyte"], "steric_model": None}} == {
            **base,
            "electrolyte": {**base["electrolyte"], "steric_model": None},
        }
        assert content_hash(SOLUTION_SCHEMA, copy) != content_hash(SOLUTION_SCHEMA, base)


def test_ver56_each_model_provides_the_outputs_its_declaration_needs(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    transported = [
        "pore_averages",
        "pore_charge",
        "pore_potential",
        "reversal_crossing",
        "reversal_potential",
        "slope_conductance",
        "transport_numbers",
    ]
    flowing = [
        "analyte_force",
        "current",
        "eof_rate",
        "fields",
        "mesh_error",
        *sorted(["rectification", *transported]),
        "water_conductance",
    ]
    offered = {name: list(outputs.provided(registry.declaration(name))) for name in SOLVE_HASHES}
    assert offered == {
        "epnp-ns": flowing,
        "pnp-ns": flowing,
        "pnp": ["current", "fields", "mesh_error", *sorted(["rectification", *transported])],
        "pb": ["fields", "mesh_error"],
        "pb-linear": ["fields", "mesh_error"],
    }
    assert list(outputs.provided(registry.declaration("poisson"))) == ["fields", "mesh_error"]
    with outputs.OUTPUTS.scoped():
        outputs.OUTPUTS.register(
            "probe", outputs.Output(name="probe", needs=frozenset({"transport"}))
        )
        assert "probe" in outputs.provided(registry.declaration("pnp"))
        assert "probe" not in outputs.provided(registry.declaration("pb"))
        refusal = _refusal(case_text(physics=ELECTROSTATIC_PHYSICS % "pb", outputs="[probe]"))
        assert "probe" in refusal
        assert "'pb'" in refusal


# NUM-16
def test_ver56_the_stage_ten_key_moves_with_the_field_floor() -> None:
    resolved = resolve(loads_case(_quickstart_variants()["epnp-ns"]))
    looser = replace(resolved, newton=replace(resolved.newton, field_floor_ratio=1.0e-3))
    assert looser.solve_provenance["newton"]["field_floor_ratio"] == 1.0e-3
    assert content_hash(SOLUTION_SCHEMA, looser.solve_provenance) != content_hash(
        SOLUTION_SCHEMA, resolved.solve_provenance
    )


@pytest.mark.parametrize("model", sorted(RUNG_HASHES))
def test_ver56_every_ladder_rung_builds_the_model_main_built(model: str) -> None:
    resolved = resolve(loads_case(_quickstart_variants()[model]))
    mesh = mesh_cylinder_pore(CylinderPore(), maxh_nm=4.0)
    empty = ResolvedFields(charge=None, conservation=None, eps_r=None, material_means=())
    rungs = ladder(resolved, mesh, AXISYMMETRIC, SATURATED_WALL_DISTANCE_NM, empty)
    found = tuple(
        (
            rung.name,
            content_hash(
                SOLUTION_SCHEMA,
                {key: value for key, value in rung.model.provenance.items() if key != "scales"},
            ),
        )
        for rung in rungs
    )
    assert found == RUNG_HASHES[model]
    assert rungs[-1].model.name == model
    assert rungs[-1].model.scales.concentration_M == pytest.approx(0.1, rel=1e-12)


LISTED = "listed-pnp"


@contextmanager
def registered(name: str, builder: ModelBuilder, declared: ModelDeclaration) -> Iterator[str]:
    with registry.MODELS.scoped():
        registry.MODELS.register(name, registry.Model(builder, declared))
        yield name


@pytest.fixture
def listed_model() -> Iterator[str]:
    declared = registry.declaration("pnp")
    builder = registry.coupled_builder(LISTED, declared.kernel_terms, flow=False)
    with registered(LISTED, builder, declared) as name:
        yield name


@pytest.fixture(scope="module")
def pore_mesh(tmp_path_factory: pytest.TempPathFactory) -> Path:
    generated = mesh_cylinder_pore(
        CylinderPore(pore_radius_nm=2.0, membrane_thickness_nm=6.0, reservoir_radius_nm=10.0),
        maxh_nm=4.0,
        wall_h_nm=0.35,
        check_quality=False,
    )
    return write_msh41(from_ngsolve(generated), tmp_path_factory.mktemp("pore") / "pore.msh")


def _run(text: str, directory: Path) -> RunResult:
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / "case.yaml"
    path.write_text(text, encoding="utf-8")
    return Session(Store(directory / "store"), workspace=directory / "work").run(Case.load(path))


def _state(result: RunResult) -> dict[str, np.ndarray]:
    import numpy as np

    with np.load(result.artefacts["solve"].payload["state"], allow_pickle=False) as archive:
        return {name: archive[name] for name in archive.files if name.startswith("field.")}


# FR-20, QR-14
def test_ver56_a_registered_list_of_terms_runs_from_a_case_file_to_stage_twelve(
    listed_model: str, pore_mesh: Path, tmp_path: Path
) -> None:
    import numpy as np

    physics = (
        "{model: %s, flow: false, variable_density: false, "
        "inertia: false, solid_permittivities: {membrane: 3.2}}"
    )
    texts = {
        name: case_text(
            pore_mesh,
            physics=physics % name,
            outputs="[current, transport_numbers, fields]",
            groups="{default: interface}",
            name=f"interface-{name}",
        )
        for name in ("pnp", listed_model)
    }
    runs = {name: _run(text, tmp_path / name) for name, text in texts.items()}

    reference, listed = runs["pnp"], runs[listed_model]
    assert [record.name for record in listed.stages][-3:] == ["solve", "qoi", "report"]
    assert listed.artefacts["qoi"].summary == reference.artefacts["qoi"].summary
    assert listed.artefacts["report"].summary["exports"] == ["fields"]
    states = {name: _state(run) for name, run in runs.items()}
    assert sorted(states["pnp"]) == sorted(states[listed_model])
    for field, values in states["pnp"].items():
        assert np.array_equal(values, states[listed_model][field]), field

    restored = restore(
        Path(listed.artefacts["solve"].payload["state"]),
        resolved=resolve(loads_case(texts[listed_model])),
    )
    assert restored.model.name == listed_model
    assert restored.model.terms == registry.declaration("pnp").kernel_terms


# VER-71
def test_ver56_pnp_ns_beside_corrections_it_overrides_runs_and_restores(
    pore_mesh: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import numpy as np

    quickstart = (
        _with_supplied_mesh(QUICKSTART.read_text(encoding="utf-8"))
        .replace("model: epnp-ns", "model: pnp-ns")
        .replace("path: pore.msh", f"path: {pore_mesh}")
    )
    with pytest.raises(CaseValidationError) as raised:
        resolve(loads_case(quickstart))
    message = str(raised.value)
    assert "physics.model 'pnp-ns' does not read 6 keys that this case sets" in message
    for prop in ("diffusivity", "mobility", "viscosity", "permittivity", "density"):
        assert f"electrolyte.corrections.{prop}.model: willems2020_nacl" in message
    assert "electrolyte.corrections.steric.model: borukhov" in message

    classical = quickstart.replace("{model: willems2020_nacl}", "{model: none}").replace(
        "{model: borukhov}", "{model: none}"
    )
    assert classical.count("{model: none}") == 6
    monkeypatch.setattr(
        "nanopnp.pipeline.checks.blocks._check_unread", lambda document, model=None: None
    )
    texts = {
        "ladder": quickstart,
        "classical": classical,
        "single": classical.replace("continuation: default_ladder", "continuation: none"),
    }
    runs = {name: _run(text, tmp_path / name) for name, text in texts.items()}
    for name, result in runs.items():
        state = Path(result.artefacts["solve"].payload["state"])
        with np.load(state, allow_pickle=False) as archive:
            assert WALL_DISTANCE_ENTRY not in archive.files, name
        restore(state, resolved=resolve(loads_case(texts[name])))
    assert runs["ladder"].artefacts["qoi"].summary == runs["classical"].artefacts["qoi"].summary
    ladder_qoi = runs["ladder"].artefacts["qoi"].summary
    single_qoi = runs["single"].artefacts["qoi"].summary
    assert ladder_qoi["current_A"] == pytest.approx(single_qoi["current_A"], rel=1e-12)


def test_ver56_rerecorded_models_have_bit_identical_fingerprints(
    pore_mesh: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import netgen.occ as occ
    import ngsolve as ngs
    import numpy as np

    from tests.tier1.pipeline.test_case_leaves import fingerprint

    def equal(a: tuple[object, ...], b: tuple[object, ...]) -> bool:
        return (
            a[0] == b[0]
            and all(
                x.shape == y.shape and np.array_equal(x, y)  # type: ignore[union-attr]
                for x, y in zip(a[1:], b[1:], strict=True)
            )
        )

    face = occ.Rectangle(2.0, 8.0).Face()
    face.name = "electrolyte"
    for edge in face.edges:
        r, z = edge.center[0], edge.center[1]
        if abs(r) < 1e-9:
            edge.name = "axis"
        elif abs(r - 2.0) < 1e-9:
            edge.name = "wall"
        else:
            edge.name = "cis" if abs(z) < 1e-9 else "trans"
    fluid = ngs.Mesh(occ.OCCGeometry(face, dim=2).GenerateMesh(maxh=1.0))
    fluid_mesh = pore_mesh.parent / "fluid_for_pb.msh"
    write_msh41(from_ngsolve(fluid), fluid_mesh)

    monkeypatch.setattr(
        "nanopnp.pipeline.checks.blocks._check_unread", lambda document, model=None: None
    )
    base_text = _with_supplied_mesh(QUICKSTART.read_text(encoding="utf-8"))
    base_pore = base_text.replace("path: pore.msh", f"path: {pore_mesh}")
    base_fluid = base_text.replace("path: pore.msh", f"path: {fluid_mesh}")
    variants_pore = {
        k: v.replace("path: pore.msh", f"path: {pore_mesh}")
        for k, v in _quickstart_variants().items()
    }
    variants_fluid = {
        k: v.replace("path: pore.msh", f"path: {fluid_mesh}")
        for k, v in _quickstart_variants().items()
    }

    u_pnp_ns = yaml.safe_load(base_pore.replace("model: epnp-ns", "model: pnp-ns"))
    e_pnp_ns = yaml.safe_load(variants_pore["pnp-ns"])
    assert equal(fingerprint(u_pnp_ns), fingerprint(e_pnp_ns))

    u_pnp = yaml.safe_load(
        base_pore.replace(
            "model: epnp-ns",
            "model: pnp\n  flow: false\n  variable_density: false\n  inertia: false",
        )
        .replace("continuation: default_ladder", "continuation: none")
        .replace("eof_rate]", "rectification]")
    )
    e_pnp = yaml.safe_load(variants_pore["pnp"])
    assert equal(fingerprint(u_pnp), fingerprint(e_pnp))

    pb_model_str = (
        "model: pb\n"
        "  flow: false\n"
        "  variable_density: false\n"
        "  inertia: false\n"
        "  dielectric_gradient_forces: false"
    )
    u_pb = yaml.safe_load(
        base_fluid.replace("model: epnp-ns", pb_model_str)
        .replace("  solid_permittivities: {membrane: 3.2}\n", "")
        .replace("continuation: default_ladder", "continuation: none")
        .replace("outputs: [current, transport_numbers, eof_rate]", "outputs: []")
    )
    u_pb["inputs"]["mesh"]["groups"] = {}
    e_pb = yaml.safe_load(variants_fluid["pb"])
    e_pb["inputs"]["mesh"]["groups"] = {}
    assert equal(fingerprint(u_pb), fingerprint(e_pb))

    pb_lin_model_str = (
        "model: pb-linear\n"
        "  flow: false\n"
        "  variable_density: false\n"
        "  inertia: false\n"
        "  dielectric_gradient_forces: false"
    )
    u_pb_lin = yaml.safe_load(
        base_fluid.replace("model: epnp-ns", pb_lin_model_str)
        .replace("  solid_permittivities: {membrane: 3.2}\n", "")
        .replace("continuation: default_ladder", "continuation: none")
        .replace("outputs: [current, transport_numbers, eof_rate]", "outputs: []")
    )
    u_pb_lin["inputs"]["mesh"]["groups"] = {}
    e_pb_lin = yaml.safe_load(variants_fluid["pb-linear"])
    e_pb_lin["inputs"]["mesh"]["groups"] = {}
    assert equal(fingerprint(u_pb_lin), fingerprint(e_pb_lin))


def _slab(path: Path, *, membrane: tuple[float, float] | None) -> Path:
    import netgen.occ as occ
    import ngsolve as ngs

    radius, length = 4.0, 10.0
    if membrane is None:
        faces = [occ.Rectangle(radius, length).Face()]
        faces[0].name = "electrolyte"
    else:
        lower, upper = membrane
        faces = [
            occ.Rectangle(radius, lower).Face(),
            occ.MoveTo(0.0, lower).Rectangle(radius, upper - lower).Face(),
            occ.MoveTo(0.0, upper).Rectangle(radius, length - upper).Face(),
        ]
        for face, material in zip(faces, ("electrolyte", "membrane", "electrolyte"), strict=True):
            face.name = material
    shape = occ.Glue(faces) if len(faces) > 1 else faces[0]
    for edge in shape.edges:
        r, z = edge.center[0], edge.center[1]
        if abs(r) < 1e-9:
            edge.name = "axis"
        elif abs(z) < 1e-9:
            edge.name = "trans"
        elif abs(z - length) < 1e-9:
            edge.name = "cis"
        elif abs(r - radius) < 1e-9:
            inside = membrane is not None and membrane[0] < z < membrane[1]
            edge.name = "membrane_outer" if inside else "wall"
        else:
            edge.name = "membrane"
    mesh = ngs.Mesh(occ.OCCGeometry(shape, dim=2).GenerateMesh(maxh=0.15))
    return write_msh41(from_ngsolve(mesh), path)


RING_CENTRE_NM = (2.0, 4.0)
RING_WIDTH_NM = 0.3
RING_CHARGE_E = -3.0e7
"""A ring of ``rho = q/(pi w^2) exp(-|x - x0|^2/w^2)`` read as a *volume* density.

``q`` is chosen so the peak, about 1.7e7 C m^-3, is of the order of the charge
scale ``eps_0 eps_r,f^0 V_T / a^2`` (1.8e7 C m^-3): large enough that the
solution with it differs from the one without it, which is asserted, so the
comparison below is not met by a vanishing source. Its radially weighted integral
is ``2 pi r0 q`` in the grid's metres, which ``q_net_e`` states."""


def _field_document(path: Path) -> Path:
    r0, z0 = RING_CENTRE_NM
    q_net_e = 2.0 * math.pi * r0 * 1e-9 * RING_CHARGE_E
    path.write_text(
        f"""
schema: nanopnp/field/v0.5
name: volume-ring
quantity: volume_charge_density
units: C/m^3
q_net_e: {q_net_e!r}
provenance: {{source: analytic}}
form:
  name: gaussian_ring
  parameters:
    {{centre_r_nm: {r0}, centre_z_nm: {z0}, width_nm: {RING_WIDTH_NM}, charge_e: {RING_CHARGE_E}}}
  origin_nm: [0.0, 0.0]
  spacing_nm: [0.01, 0.01]
  shape: [450, 900]
""",
        encoding="utf-8",
    )
    return path


def _direct(
    text: str,
    *,
    debye_length_nm: float | None = None,
    charged: bool = True,
) -> tuple[ResolvedCase, ModelSolution]:
    resolved = resolve(loads_case(text))
    mesh = deployed_mesh(resolved, None).mesh
    model = registry.create(
        resolved.model,
        electrolyte=resolved.electrolyte,
        concentration_M=resolved.concentration_M,
        **resolved.model_options,
    )
    keywords: dict[str, Any] = {
        "potential_values": mesh.BoundaryCF(
            {"cis": 0.0, "trans": resolved.bias_V / thermal_voltage(resolved.temperature_K)}
        )
    }
    if debye_length_nm is not None:
        keywords["debye_length_nm"] = debye_length_nm
    if charged and resolved.charge is not None:
        charge = read_fields(resolved).charge
        assert charge is not None
        keywords["fixed_charge"] = charge.assemble(model.scales)
    return resolved, model.solve(mesh, AXISYMMETRIC, **keywords)


def _relative(case: np.ndarray, direct: np.ndarray) -> float:
    import numpy as np

    return float(np.max(np.abs(case - direct)) / np.max(np.abs(direct)))


# VER-56
def test_fr19_pb_linear_from_a_case_file_equals_the_api_solve(tmp_path: Path) -> None:
    import numpy as np

    mesh = _slab(tmp_path / "slab.msh", membrane=None)
    text = case_text(mesh, physics=ELECTROSTATIC_PHYSICS % "pb-linear", outputs="[fields]")
    run = _run(text, tmp_path / "run")
    assert run.artefacts["qoi"].summary == {"bias_V": 0.05}
    assert run.artefacts["report"].summary["exports"] == ["fields"]

    document = loads_case(text)
    eps_r0 = load_corrections(document.electrolyte.parameters).solvent.permittivity.eps_r0
    debye_nm = case_debye_length_nm(document, permittivity_0=eps_r0)
    _, direct = _direct(text, debye_length_nm=debye_nm)
    assert direct.model.scales.debye_length_nm == pytest.approx(debye_nm, rel=1e-12)
    case_state = _state(run)["field.potential"]
    assert _relative(case_state, np.asarray(direct.state.vec.FV().NumPy())) < 1e-12


# PHY-20
def test_ver56_poisson_with_solids_and_a_supplied_charge_equals_the_api_solve(
    tmp_path: Path,
) -> None:
    import numpy as np

    mesh = _slab(tmp_path / "slab.msh", membrane=(6.5, 8.0))
    field = _field_document(tmp_path / "field.yaml")
    physics = (
        "{model: poisson, flow: false, variable_density: false, inertia: false, "
        "solid_permittivities: {membrane: 3.2}}"
    )
    inputs = f"\n  charge: {{path: {field}, format: field1}}"
    text = case_text(mesh, physics=physics, outputs="[fields]", inputs=inputs)
    run = _run(text, tmp_path / "run")
    assert run.artefacts["report"].summary["exports"] == ["fields"]

    _, direct = _direct(text)
    _, uncharged = _direct(text, charged=False)
    case_state = _state(run)["field.potential"]
    charged_state = np.asarray(direct.state.vec.FV().NumPy())
    assert _relative(case_state, charged_state) < 1e-12
    assert _relative(np.asarray(uncharged.state.vec.FV().NumPy()), charged_state) > 1e-3


def test_ver56_a_model_without_solids_is_refused_a_generated_mesh() -> None:
    text = case_text(physics=ELECTROSTATIC_PHYSICS % "pb", outputs="[]").replace(
        "mesh: {path: absent.msh, format: msh41}", "profile: {path: absent.yaml}"
    )
    message = _refusal(text)
    assert "'pb'" in message and "inputs.mesh" in message and "poisson" in message


def test_ver56_the_mesh_gate_refuses_a_solid_under_a_model_without_solids(
    pore_mesh: Path,
) -> None:
    text = case_text(
        pore_mesh,
        physics=ELECTROSTATIC_PHYSICS % "pb",
        outputs="[]",
        groups="{default: interface}",
    )
    resolved = resolve(loads_case(text))
    assert resolved.mesh is not None
    with pytest.raises(
        MeshVocabularyError, match="cannot be posed on a mesh with a solid"
    ) as raised:
        ingest(resolved.mesh, resolved)
    assert "'pb'" in str(raised.value) and "'membrane'" in str(raised.value)


def _with_supplied_mesh(case: str) -> str:
    """Return an example case text with its declared pore replaced by a supplied mesh file."""
    declared = (
        "geometry:\n  pore: {shape: cylinder, radius_nm: 2}\n  membrane: {thickness_nm: 6}\n"
        "  reservoir: {radius_nm: 10}\n\n"
    )
    supplied = "  mesh:\n    path: pore.msh\n    format: msh41\n    groups: {default: interface}\n"
    assert declared in case, "the example no longer declares its pore this way"
    text = case.replace(declared, "").replace("  mesh: {maxh_nm: 4, wall_h_nm: 0.35}\n", "")
    if "\ninputs:\n" in text:
        return text.replace("\ninputs:\n", f"\ninputs:\n{supplied}", 1)
    return text.replace("\nelectrolyte:\n", f"\ninputs:\n{supplied}\nelectrolyte:\n", 1)


_SINGULAR_SLOTS = 3
"""The flow's integrals that take the 1/r floor: hoop strain, pressure and continuity."""


def _orders(
    monkeypatch: pytest.MonkeyPatch, name: str, measures: Measures, **supplied: FixedCharge
) -> list[int | str]:
    import ngsolve as ngs

    found: list[int | str] = []

    def recorded(measure: Callable[..., object]) -> Callable[..., object]:
        def called(**kwargs: Option) -> object:
            found.append("rule" if "intrules" in kwargs else int(kwargs["bonus_intorder"]))
            return measure(**kwargs)

        return called

    model = registry.create(name, concentration_M=0.1)
    space = model.space(mesh_cylinder_pore(CylinderPore(), maxh_nm=4.0))
    with monkeypatch.context() as patched:
        patched.setattr(ngs, "dx", recorded(ngs.dx))
        patched.setattr(ngs, "ds", recorded(ngs.ds))
        model.residual_form(
            space, measures.at_order(model.order), surface_charge=ngs.CF(1.0), **supplied
        )
    return found


@pytest.mark.parametrize("name", registry.MODELS.names())
def test_num07_every_axisymmetric_integral_of_every_model_gains_one_order_for_the_weight(
    monkeypatch: pytest.MonkeyPatch, name: str
) -> None:
    default = _orders(monkeypatch, name, AXISYMMETRIC)
    estimated = _orders(monkeypatch, name, replace(AXISYMMETRIC, weight_extra_order=0))
    pairs = list(zip(default, estimated, strict=True))
    kept = [pair for pair in pairs if pair[0] == pair[1]]
    flow = True in registry.declaration(name).switches["flow"]
    assert kept == [(3, 3)] * (_SINGULAR_SLOTS if flow else 0)
    assert {pair for pair in pairs if pair not in kept} == {(1, 0)}


def test_num07_a_charge_on_a_rule_of_its_own_and_a_planar_form_gain_no_order(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import ngsolve as ngs

    charge = FixedCharge(density=ngs.CF(1.0), rule_order=8)
    assert _orders(monkeypatch, "poisson", AXISYMMETRIC, fixed_charge=charge) == [1, "rule", 1]
    assert set(_orders(monkeypatch, "pb", PLANAR)) == {0}
