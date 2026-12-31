"""QR-14, QR-12: an installed package's extension is found once a process, or refused by name."""

from __future__ import annotations

import ast
import contextlib
import functools
import importlib
import inspect
import os
import subprocess
import sys
from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass, replace
from importlib.metadata import EntryPoint
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest
from pydantic import BaseModel

import nanopnp
from nanopnp import Case, Session
from nanopnp.api import reproduce as reproduce_module
from nanopnp.api.reproduce import EnvironmentDrift, ReproductionError, check_extensions
from nanopnp.charge import fields
from nanopnp.core import extensions, plugins
from nanopnp.core.errors import EXIT_CASE, InvalidValueError, classify
from nanopnp.core.extensions import GROUP, ExtensionLoadError, ExtensionState
from nanopnp.core.paths import available_corrections
from nanopnp.geometry.region import RegionStage
from nanopnp.geometry.region import stage as region_module
from nanopnp.io import artefact as artefact_module
from nanopnp.io import resolved as resolved_module
from nanopnp.io.artefact import Artefact, SolutionArtefact, StructureArtefact
from nanopnp.io.case import CORRECTION_PROPERTIES, CaseDocument, ChargeForm, SuppliedCharge
from nanopnp.io.case_paths import field_at
from nanopnp.io.keying import key_parameters
from nanopnp.io.runs import read_record
from nanopnp.io.store import Store
from nanopnp.materials import models as corrections
from nanopnp.materials.electrolyte import NO_STERIC_MODEL, Electrolyte
from nanopnp.materials.forms import NUMPY_OPS, MathOps, Numeric
from nanopnp.mesh import meshers
from nanopnp.numerics import linear
from nanopnp.physics import nernst_planck, registry, stabilisation, steric
from nanopnp.physics.kernel import KernelTerm
from nanopnp.physics.terms import Term
from nanopnp.pipeline import case as case_module
from nanopnp.pipeline import extension
from nanopnp.pipeline import run as run_module
from nanopnp.pipeline.case import loads_case, resolve
from nanopnp.pipeline.checks import REGISTRIES
from nanopnp.pipeline.registrar import Registrar, handed_digest
from nanopnp.pipeline.run import WALK_RECORDED
from nanopnp.post import outputs
from nanopnp.solve.continuation import reads_wall
from nanopnp.structure.stage import structure_parameters
from nanopnp.sweep import forecast as forecast_module
from nanopnp_dev.ledger import CORRECTION_CASES, ESTIMATE_CASES, STERIC_CASES, read_ledger
from tests import REPOSITORY, TESTS

PACKAGE = "nanopnp-test-ext"
VERSION = "4.5.6"
QUICKSTART = REPOSITORY / "examples" / "01-quickstart" / "quickstart.case.yaml"
LEDGER = TESTS / "data" / "ledger.json"


@dataclass
class _Entry:
    name: str
    value: str
    function: Callable[[Registrar], object] | None
    group: str = GROUP

    @property
    def dist(self) -> SimpleNamespace:
        return SimpleNamespace(name=PACKAGE, version=VERSION)

    def load(self) -> Callable[[Registrar], object]:
        if self.function is None:
            return EntryPoint(self.name, self.value, self.group).load()  # type: ignore[no-any-return]
        return self.function


def _state(*functions: Callable[[Registrar], object] | None) -> ExtensionState:
    entries = [
        _Entry(f"e{index}", f"nanopnp_test_ext_absent:register{index}", function)
        for index, function in enumerate(functions)
    ]
    return ExtensionState(lambda: entries)  # type: ignore[arg-type,return-value]


def _raises(registrar: Registrar) -> None:
    registrar.written_for(Registrar.API_VERSION)
    raise RuntimeError("the extension's own failure")


def _taken(registrar: Registrar) -> None:
    registrar.written_for(Registrar.API_VERSION)
    registrar.solver("umfpack", linear.UmfpackSolver)


def _no_code(registrar: Registrar) -> None:
    registrar.written_for(Registrar.API_VERSION)
    registrar.solver("partial-umfpack", functools.partial(linear.UmfpackSolver))


def _later_version(registrar: Registrar) -> None:
    # Before v1.0 the interface is 0, so an extension still declaring the old 1 is refused.
    registrar.written_for(1)


def _door_first(registrar: Registrar) -> None:
    registrar.solver("early", linear.UmfpackSolver)


def _undeclared(registrar: Registrar) -> None:
    del registrar


REFUSALS: dict[str, tuple[Callable[[Registrar], object] | None, str]] = {
    "import": (None, "nanopnp_test_ext_absent"),
    "raises": (_raises, "the extension's own failure"),
    "taken": (_taken, "'umfpack' is already registered"),
    "no code": (_no_code, "has no code to key a result by"),
    "version": (
        _later_version,
        "written for extension interface 1, and this nanopnp provides 0",
    ),
    "door first": (
        _door_first,
        "solver called before registrar.written_for(0)",
    ),
    "undeclared": (_undeclared, "declared no interface version"),
}


@pytest.mark.parametrize("case", sorted(REFUSALS))
def test_qr14_a_failed_extension_is_refused_by_name_on_every_load(case: str) -> None:
    function, cause = REFUSALS[case]
    state = _state(function)
    for _ in range(2):
        with pytest.raises(ExtensionLoadError) as caught:
            state.load()
        message = str(caught.value)
        assert f"extension {PACKAGE} {VERSION} (e0 = nanopnp_test_ext_absent:register0)" in message
        assert cause in message
    assert state.failure() is caught.value
    assert classify(caught.value) == EXIT_CASE
    assert "partial-umfpack" not in linear.SOLVERS.names()
    assert "early" not in linear.SOLVERS.names()


READS: dict[str, Callable[[], object]] = {
    "physics names": registry.MODELS.names,
    "physics _registration": lambda: registry.declaration("pnp"),
    "physics solves_transport": lambda: registry.solves_transport(SimpleNamespace(name="pnp")),  # type: ignore[arg-type]
    "materials names": corrections.CORRECTION_MODELS.names,
    "materials _resolve": lambda: corrections.create("none", "density"),
    "steric names": steric.STERIC_MODELS.names,
    "steric form": lambda: steric.steric_form("borukhov"),
    "stabilisation names": stabilisation.STABILISATIONS.names,
    "stabilisation create": lambda: stabilisation.create("none"),
    "linear names": linear.SOLVERS.names,
    "linear create": lambda: linear.create_solver("umfpack"),
    "meshers names": meshers.MESHERS.names,
    "meshers create": lambda: meshers.create_mesher("netgen"),
    "outputs names": outputs.OUTPUTS.names,
    "outputs output": lambda: outputs.output("current"),
    "outputs provided": lambda: outputs.provided(registry.declaration("pnp")),
}


def test_qr12_every_read_of_a_registry_raises_the_kept_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    pnp = registry.declaration("pnp")
    state = _state(_raises)
    with pytest.raises(ExtensionLoadError):
        state.load()
    monkeypatch.setattr(extensions, "_STATE", state)
    reads = {**READS, "outputs provided": lambda: outputs.provided(pnp)}
    assert len(reads) == 16
    for read in reads.values():
        with pytest.raises(ExtensionLoadError):
            read()


def test_qr14_the_group_is_read_once_and_a_registrar_may_read_a_registry(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    seen: list[tuple[str, ...]] = []

    def reads(registrar: Registrar) -> None:
        registrar.written_for(Registrar.API_VERSION)
        seen.append(linear.SOLVERS.names())

    calls: list[int] = []
    entries = [_Entry("reader", "nanopnp_test_ext:reads", reads)]

    def listed() -> Iterable[Any]:
        calls.append(1)
        return entries

    state = ExtensionState(listed)
    monkeypatch.setattr(extensions, "_STATE", state)
    linear.SOLVERS.names()
    registry.MODELS.names()
    assert calls == [1]
    assert seen == [linear.SOLVERS.names()]
    assert state.failure() is None


VERIFIED_BY: dict[str, dict[str, str]] = {
    "epnp-ns": {
        "Poisson": "VER-18",
        "Nernst\N{EN DASH}Planck": "VER-16",
        "Migration": "VER-16",
        "Steric flux": "VER-18",
        "Advection": "VER-18",
        "Dielectric decrement": "VER-98",
        "Momentum": "VER-18",
        "Inertia": "VER-18",
        "Velocity continuity": "VER-18",
        "Variable density": "VER-18",
        "Density continuity": "VER-18",
        "Body force": "VER-18",
        "Dielectric-gradient force": "VER-98",
        "Corrections": "VER-99",
        "Pressure constraint": "VER-18",
        "Stabilisation": "VER-42",
        "Sources": "VER-18",
    },
    "pnp-ns": {
        "Poisson": "VER-18",
        "Nernst\N{EN DASH}Planck": "VER-16",
        "Migration": "VER-16",
        "Advection": "VER-18",
        "Momentum": "VER-18",
        "Inertia": "VER-18",
        "Velocity continuity": "VER-18",
        "Body force": "VER-18",
        "No corrections": "VER-17",
        "Pressure constraint": "VER-18",
        "Stabilisation": "VER-42",
        "Sources": "VER-18",
    },
    "pnp": {
        "Poisson": "VER-18",
        "Nernst\N{EN DASH}Planck": "VER-16",
        "Migration": "VER-16",
        "Steric flux": "VER-18",
        "Corrections": "VER-99",
        "Stabilisation": "VER-42",
        "Sources": "VER-18",
    },
    "pb": {"Poisson\N{EN DASH}Boltzmann": "VER-12"},
    "pb-linear": {"Linearised Poisson\N{EN DASH}Boltzmann": "VER-13"},
    "poisson": {"Poisson": "VER-56"},
}


def test_fr45_every_shipped_term_states_its_analytic_case() -> None:
    found = {
        name: {term.name: term.verified_by for term in registry.declaration(name).kernel_terms}
        for name in registry.MODELS.names()
    }
    assert found == VERIFIED_BY


def test_fr45_no_shipped_term_reads_unverified() -> None:
    unverified = [
        (name, term.name)
        for name in registry.MODELS.names()
        for term in registry.declaration(name).kernel_terms
        if not term.verified_by
    ]
    assert not unverified


def test_fr45_each_shipped_correction_and_steric_form_states_its_cases() -> None:
    assert set(CORRECTION_CASES) == set(available_corrections())
    for name, by_property in CORRECTION_CASES.items():
        assert set(by_property) == set(CORRECTION_PROPERTIES), name
        assert all(by_property.values()), name
    assert set(STERIC_CASES) == set(steric.STERIC_MODELS.names()) - {NO_STERIC_MODEL}
    assert all(STERIC_CASES.values())


def test_fr45_the_ledger_measures_every_stated_case_and_no_other() -> None:
    stated = {
        term.verified_by
        for name in registry.MODELS.names()
        for term in registry.declaration(name).kernel_terms
    }
    stated |= {
        case
        for by_property in CORRECTION_CASES.values()
        for cases in by_property.values()
        for case in cases
    }
    stated |= {case for cases in STERIC_CASES.values() for case in cases}
    stated |= set(ESTIMATE_CASES)
    measured = {each.case for each in read_ledger(LEDGER).measurements}
    assert not stated - measured, f"stated but not measured: {sorted(stated - measured)}"
    assert not measured - stated, f"measured but stated by nothing: {sorted(measured - stated)}"


def _added(name: str, case: str = "a test of my own") -> KernelTerm:
    return KernelTerm(
        name,
        "PHY-04",
        Term(name, "PHY-04", r"+ 0", joins="Nernst\N{EN DASH}Planck"),
        drift=nernst_planck.migration_drift,
        drift_text="z_i mu_i grad(phi~)",
        verified_by=case,
    )


@pytest.fixture
def isolated(monkeypatch: pytest.MonkeyPatch) -> Iterator[ExtensionState]:
    state = ExtensionState(list)
    monkeypatch.setattr(extensions, "_STATE", state)
    monkeypatch.setattr(registry, "_COUPLED_ARGUMENTS", dict(registry._COUPLED_ARGUMENTS))
    with registry.MODELS.scoped(), registry.TERMS.scoped():
        yield state


def _declared() -> Registrar:
    registrar = Registrar(PACKAGE, VERSION, "e = nanopnp_test_ext:register")
    registrar.written_for(Registrar.API_VERSION)
    return registrar


def _summary(context: object) -> object:
    return {"studies": []}


def _rename(context: object, name: str) -> object:
    return name


def test_fr40_a_workbench_plugin_is_recorded_keyed_by_its_handlers(
    isolated: ExtensionState, tmp_path: Path
) -> None:
    with plugins.WORKBENCH_PLUGINS.scoped():
        _declared().workbench_plugin(
            "probe", tmp_path, api=0, reads={"summary": _summary}, writes={"rename": _rename}
        )
        (plugin,) = plugins.WORKBENCH_PLUGINS.items()
    assert plugin[1].package == PACKAGE and plugin[1].folder == tmp_path
    assert set(plugin[1].reads) == {"summary"} and set(plugin[1].writes) == {"rename"}
    (made,) = isolated.registrations()
    assert (made.kind, made.name) == ("workbench_plugin", "probe")
    assert made.digest == handed_digest(_summary, _rename)


def test_fr40_a_variant_appends_its_terms_to_a_coupled_model(isolated: ExtensionState) -> None:
    _declared().variant("pnp-extra", of="pnp", add=(_added("Extra drift"),))
    declared = registry.declaration("pnp-extra")
    assert [term.name for term in declared.kernel_terms] == [
        *(term.name for term in registry.declaration("pnp").kernel_terms),
        "Extra drift",
    ]
    assert declared.strategies == ("none",)
    model = registry.create("pnp-extra", classical=True)
    assert "Extra drift" in [term.name for term in registry.terms_in_force(model)]
    (recorded,) = isolated.registrations()
    assert (recorded.kind, recorded.name, recorded.package) == ("model", "pnp-extra", PACKAGE)
    assert len(recorded.digest) == 64


def test_ver127_the_term_door_keeps_one_term_a_name(isolated: ExtensionState) -> None:
    registrar = _declared()
    with pytest.raises(InvalidValueError, match="no display record"):
        registrar.term(replace(_added("Bare"), display=None))
    with pytest.raises(InvalidValueError, match="the name of another term"):
        registrar.term(_added("Advection"))
    with pytest.raises(InvalidValueError, match="the name of another term"):
        registrar.term(_added("Stabilisation"))
    misnamed = replace(_added("Mine"), name="Yours")
    with pytest.raises(InvalidValueError, match="One term has one name"):
        registrar.term(misnamed)
    with pytest.raises(InvalidValueError, match="One term has one name"):
        registrar.variant("pnp-misnamed", of="pnp", add=(misnamed,))
    registrar.term(_added("Mine"))
    with pytest.raises(InvalidValueError, match="'Mine' is already registered"):
        registrar.term(_added("Mine"))
    (recorded,) = isolated.registrations()
    assert (recorded.kind, recorded.name, recorded.package) == ("term", "Mine", PACKAGE)
    assert recorded.digest == handed_digest(nernst_planck.migration_drift)
    assert registry.TERMS.order() == ("Mine",)


@pytest.mark.parametrize("first", ["term", "variant"])
def test_ver127_one_term_may_come_singly_and_in_a_variant_in_either_order(
    isolated: ExtensionState, first: str
) -> None:
    registrar = _declared()
    doors: dict[str, Callable[[str], None]] = {
        "term": lambda case: registrar.term(_added("Both", case)),
        "variant": lambda case: registrar.variant(
            "pnp-both", of="pnp", add=(_added("Both", case),)
        ),
    }
    second = "variant" if first == "term" else "term"
    doors[first]("one case")
    with pytest.raises(InvalidValueError, match="name of another"):
        doors[second]("another case")
    doors[second]("one case")
    assert {each.kind for each in isolated.registrations()} == {"term", "model"}


PNP_CASE = """
schema: nanopnp/case/v0.10
name: interface
inputs:
  mesh: {path: absent.msh, format: msh41}
electrolyte:
  species: [{name: Na+, z: +1}, {name: Cl-, z: -1}]
  concentration_M: 0.1
  parameters: willems2020_nacl
boundary_conditions: {bias_V: 0.05, ground: cis}
physics: {model: pnp, flow: false, variable_density: false, inertia: false,
  solid_permittivities: {membrane: 3.2}}
numerics: {continuation: none}
outputs: [current]
"""


def _registration(kind: str, name: str, digest: str) -> extensions.Registration:
    return extensions.Registration(kind, name, PACKAGE, VERSION, "e = nanopnp_test_ext:r", digest)


def test_fr25_a_selected_registration_is_named_in_the_provenance_and_keys_the_solve(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(extensions, "_STATE", ExtensionState(list))
    plain = resolve(loads_case(PNP_CASE))
    assert plain.extensions == ()
    assert "extensions" not in plain.provenance

    extensions.record(_registration("mesher", "elsewhere", "0" * 64))
    extensions.record(_registration("model", "pnp", "a" * 64))
    first = resolve(loads_case(PNP_CASE))
    assert [each.kind for each in first.extensions] == ["model"]
    assert first.provenance["extensions"] == [first.extensions[0].summary()]
    assert first.solve_provenance != plain.solve_provenance

    monkeypatch.setattr(extensions, "_STATE", ExtensionState(list))
    extensions.record(_registration("model", "pnp", "b" * 64))
    second = resolve(loads_case(PNP_CASE))
    assert second.solve_provenance != first.solve_provenance


def _drift(context: object) -> int:
    return 1


def _edited_drift(context: object) -> int:
    return 2


class _Mesher:
    def settings(self) -> int:
        return 1


class _EditedMesher:
    def settings(self) -> int:
        return 2


class _Stabilisation:
    tau = 0.5

    @property
    def parameters(self) -> dict[str, float]:
        return {"tau": 0.5}


class _EditedProperty(_Stabilisation):
    @property
    def parameters(self) -> dict[str, float]:
        return {"tau": 0.7}


class _EditedConstant(_Stabilisation):
    tau = 0.7


def _build(*, alpha: float = 0.3) -> float:
    return alpha


def _edited_build(*, alpha: float = 0.5) -> float:
    return alpha


def _species(name: str) -> bool:
    return name in {"Na+", "K+", "Cl-", "Li+", "Ca2+", "Mg2+"}


def test_qr08_an_edited_function_or_method_changes_the_digest_and_a_partial_is_refused() -> None:
    assert handed_digest(_drift) != handed_digest(_edited_drift)
    assert handed_digest(_Mesher) != handed_digest(_EditedMesher)
    assert handed_digest(_drift) == handed_digest(_drift)
    digests = {handed_digest(each) for each in (_Stabilisation, _EditedProperty, _EditedConstant)}
    assert len(digests) == 3
    assert handed_digest(_build) != handed_digest(_edited_build)
    with pytest.raises(InvalidValueError, match="has no code to key a result by"):
        handed_digest(functools.partial(_drift))


def test_qr08_a_digest_is_the_same_in_every_process() -> None:
    source = inspect.getsource(_species)
    program = (
        "import sys; from nanopnp.pipeline.extension import code_digest; "
        f"exec({source!r}); sys.stdout.write(code_digest(_species))"
    )
    found = {
        subprocess.run(
            [sys.executable, "-c", program],
            env=dict(os.environ, PYTHONHASHSEED=seed),
            capture_output=True,
            text=True,
            check=True,
        ).stdout
        for seed in ("1", "2", "3")
    }
    assert len(found) == 1


def test_fr45_the_manifest_lists_each_term_in_force_with_its_case(tmp_path: Path) -> None:
    run = Session(tmp_path / "store", write=False).run(Case.load(QUICKSTART), upto="case")
    terms = {each["name"]: each["verified_by"] for each in run.manifest.solver["terms"]}
    in_force = {
        name: case or "unverified"
        for name, case in VERIFIED_BY["epnp-ns"].items()
        # PHY-23's two terms are off by default; the case is unstabilised and pins no pressure.
        if name
        not in {
            "Dielectric decrement",
            "Dielectric-gradient force",
            "Pressure constraint",
            "Stabilisation",
        }
    }
    assert terms == in_force
    assert "unverified" not in terms.values()


def _built_with_a_door() -> list[tuple[str, str]]:
    # Every registry a module of the package builds at module scope with a door, by AST.
    root = Path(nanopnp.__file__).resolve().parent
    found: list[tuple[str, str]] = []
    for path in sorted(root.rglob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in tree.body:
            value = node.value if isinstance(node, ast.Assign | ast.AnnAssign) else None
            if not (
                isinstance(value, ast.Call)
                and isinstance(value.func, ast.Name)
                and value.func.id == "Registry"
                and any(keyword.arg == "door" for keyword in value.keywords)
            ):
                continue
            target = node.targets[0] if isinstance(node, ast.Assign) else node.target
            assert isinstance(target, ast.Name)
            module = ".".join(("nanopnp", *path.relative_to(root).with_suffix("").parts))
            found.append((module, target.id))
    return found


def _recorded_kinds() -> set[str]:
    source = Path(inspect.getfile(Registrar)).read_text(encoding="utf-8")
    return {
        node.args[0].value
        for node in ast.walk(ast.parse(source))
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "_record"
        and node.args
        and isinstance(node.args[0], ast.Constant)
    }


def test_fr25_every_registry_with_a_door_is_read_by_the_case_check_and_the_record() -> None:
    built = _built_with_a_door()
    recorded = (*REGISTRIES, *WALK_RECORDED)
    assert len(built) == len(recorded)
    for module, name in built:
        assert getattr(importlib.import_module(module), name) in recorded, (module, name)
    kinds = _recorded_kinds()
    for each in recorded:
        assert each.door in kinds, each.noun
        for path in each.case_paths:
            field_at(path)


def _selecting(document: BaseModel, path: str, value: str) -> BaseModel:
    head, _, rest = path.partition(".")
    child = getattr(document, head)
    listed = isinstance(child, list) or (not rest and head == "terms")
    new = _selecting(child, rest, value) if rest else [value] if listed else value
    return document.model_copy(update={head: new})


def _register_through(registrar: Registrar, door: str, name: str) -> None:
    pnp = registry.declaration("pnp")
    doors: dict[str, Callable[[], None]] = {
        "model": lambda: registrar.model(
            name, registry.coupled_builder(name, pnp.kernel_terms, flow=False), pnp
        ),
        "term": lambda: registrar.term(_added(name)),
        "correction_model": lambda: registrar.correction_model(
            name, corrections.CORRECTION_MODELS.get("none")
        ),
        "steric_model": lambda: registrar.steric_model(name, steric.steric_form("borukhov")),
        "stabilisation": lambda: registrar.stabilisation(name, stabilisation.NoStabilisation),
        "solver": lambda: registrar.solver(name, linear.UmfpackSolver),
        "mesher": lambda: registrar.mesher(name, meshers.NetgenMesher),
        "output": lambda: registrar.output(name, needs={"transport"}),
        "pore_shape": lambda: registrar.pore_shape(
            name, lambda parameters, thickness_nm: [], parameters=("radius_nm",)
        ),
        "charge_form": lambda: registrar.charge_form(
            name, fields.CHARGE_FORMS.get("uniform").builder
        ),
    }
    doors[door]()


@pytest.mark.parametrize("door", [each.door for each in REGISTRIES])
def test_fr25_an_extension_selected_at_each_registry_path_is_in_the_case_record(
    monkeypatch: pytest.MonkeyPatch, door: str
) -> None:
    monkeypatch.setattr(extensions, "_STATE", ExtensionState(list))
    (chosen,) = [each for each in REGISTRIES if each.door == door]
    name = f"probe-{door.replace('_', '-')}"
    document = loads_case(QUICKSTART.read_text(encoding="utf-8"))
    if door == "charge_form":
        # The quick-start case supplies no charge, so a form of the library's stands in first.
        form = ChargeForm(
            name="gaussian_ring",
            quantity="areal_charge_density",
            origin_nm=(0.0, 0.0),
            spacing_nm=(0.1, 0.1),
            shape=(2, 2),
        )
        inputs = document.inputs.model_copy(update={"charge": SuppliedCharge(form=form)})
        document = document.model_copy(update={"inputs": inputs})
    with contextlib.ExitStack() as stack:
        for each in REGISTRIES:
            stack.enter_context(each.scoped())
        _register_through(_declared(), door, name)
        selected = _selecting(document, chosen.case_paths[0], name)
        found = {(each.kind, each.name) for each in case_module._extensions(selected)}
    assert (door, name) in found


def _elements(mesh: Artefact) -> dict[str, object]:
    return {"keys": sorted(mesh.summary)}


@pytest.fixture
def installed_stage(monkeypatch: pytest.MonkeyPatch) -> Iterator[str]:
    monkeypatch.setattr(extensions, "_STATE", ExtensionState(list))
    with extension.INSTALLED_STAGES.scoped():
        _declared().stage(_elements, name="elements")
        yield "elements"


def test_fr27_an_installed_stage_is_in_every_walk_and_the_forecasts_order(
    installed_stage: str, tmp_path: Path
) -> None:
    case = Case.load(QUICKSTART)
    document = loads_case(QUICKSTART.read_text(encoding="utf-8"))
    resolved = resolve(document, base=QUICKSTART.parent)
    store = Store(tmp_path / "store")
    assert installed_stage in run_module.selected_stages(resolved, None)
    assert installed_stage in run_module._keying_walk(resolved, store, None).own
    assert installed_stage in Session(store.root, write=False).run(case, upto="elements").artefacts
    assert "mesh" in run_module.stage_inputs(document, installed_stage, store=store).upstream
    assert forecast_module._order([{"mesh": None, installed_stage: None}], None) == [
        "mesh",
        installed_stage,
    ]


def test_fr25_an_installed_stage_a_run_walks_is_named_in_its_manifest_and_keys_no_solve(
    installed_stage: str, tmp_path: Path
) -> None:
    run = Session(tmp_path / "store", write=False).run(Case.load(QUICKSTART), upto="elements")
    named = [(each["kind"], each["name"]) for each in run.manifest.inputs["extensions"]]
    assert named == [("stage", installed_stage)]
    assert resolve(loads_case(QUICKSTART.read_text(encoding="utf-8"))).extensions == ()


def test_fr27_an_installed_stage_walks_before_a_sessions_own_which_reads_it(
    installed_stage: str, tmp_path: Path
) -> None:
    def tally(elements: Artefact) -> dict[str, object]:
        return {"count": len(elements.summary["keys"])}

    session = Session(tmp_path / "store", write=False)
    session.register_stage(tally)
    names = [info.name for info in session.stages]
    assert names[-2:] == [installed_stage, "tally"]
    assert session.own_stages["tally"].number == 1 + next(
        info.number for info in session.stages if info.name == installed_stage
    )
    with pytest.raises(InvalidValueError, match="installed package"):
        session.register_stage(_elements, name=installed_stage)


@dataclass(frozen=True)
class _NearWall:
    name: str = "near-wall"

    @property
    def parameters(self) -> dict[str, float]:
        return {"depth": 0.9}

    @property
    def provenance(self) -> dict[str, str]:
        return {"model": self.name}

    def evaluate(
        self, c_avg_M: Numeric, wall_distance_nm: Numeric, ops: MathOps = NUMPY_OPS
    ) -> Numeric:
        return 1.0 - 0.9 * ops.exp(-wall_distance_nm)


@dataclass(frozen=True)
class _Declares(_NearWall):
    use_wall: bool = True


def _near_wall(*_: object) -> _NearWall:
    return _NearWall()


def _reads(*_: object) -> _NearWall:
    return _Declares("reads")


def _ignores(*_: object) -> _NearWall:
    return _Declares("ignores", use_wall=False)


def test_fr16_a_model_that_does_not_say_whether_it_reads_the_wall_is_given_the_distance(
    isolated: ExtensionState,
) -> None:
    """Handed a constant distance, a wall model answers as if in the bulk, 83 % too high."""
    with corrections.CORRECTION_MODELS.scoped():
        for name, builder in (("near-wall", _near_wall), ("reads", _reads), ("ignores", _ignores)):
            _declared().correction_model(name, builder)
        kinds = ("diffusivity", "mobility", "viscosity", "permittivity")

        def electrolyte(name: str) -> Electrolyte:
            chosen: dict[str, object] = {
                f"electrolyte.corrections.{each}.model": "none" for each in kinds
            }
            chosen["electrolyte.corrections.density.model"] = name
            chosen["electrolyte.corrections.density.wall"] = name != "ignores"
            return resolve(
                Case.cylinder(concentration_M=0.1, bias_V=0.05).with_(chosen)
            ).electrolyte

        said = {name: electrolyte(name) for name in ("near-wall", "reads", "ignores", "none")}
        assert {name: reads_wall(each) for name, each in said.items()} == {
            "near-wall": True,
            "reads": True,
            "ignores": False,
            "none": False,
        }
        # A solve an earlier version made of such a model is not served again; no other key moves.
        undeclared = {
            name: each.identity.get("wall_reading_undeclared") for name, each in said.items()
        }
        assert undeclared == {
            "near-wall": ["density"],
            "reads": None,
            "ignores": None,
            "none": None,
        }


def test_fr27_the_stage_door_refuses_a_pipeline_stages_name(isolated: ExtensionState) -> None:
    # An installed stage under a pipeline stage's name would stand in for it in every walk.
    with (
        extension.INSTALLED_STAGES.scoped(),
        pytest.raises(InvalidValueError, match="stage of the pipeline"),
    ):
        _declared().stage(_elements, name="mesh")


def test_qr08_a_reproduction_reports_an_extension_that_moved_and_refuses_one_absent(
    isolated: ExtensionState,
) -> None:
    with linear.SOLVERS.scoped():
        _declared().solver("probe-solver", linear.UmfpackSolver)
        loaded = extensions.used("solver", "probe-solver")
        assert loaded is not None
        same = loaded.summary()

        def manifest(**moved: str) -> dict[str, object]:
            return {"inputs": {"extensions": [{**same, **moved}]}}

        assert check_extensions(manifest()) == ()
        (version,) = check_extensions(manifest(version="9.9.9"))
        assert version.key == "extensions.solver.probe-solver"
        (digest,) = check_extensions(manifest(digest="0" * 64))
        assert digest.current == {
            "package": PACKAGE,
            "version": VERSION,
            "digest": loaded.digest,
        }
        with pytest.raises(ReproductionError, match=f"'absent' of {PACKAGE} {VERSION}"):
            check_extensions(manifest(name="absent"))


def test_qr08_a_moved_extension_excuses_only_the_hashes_its_record_keys(
    installed_stage: str,
) -> None:
    # Excusing every stage would hide a region or a mesh that drifted for another reason.
    def moved(kind: str, name: str) -> EnvironmentDrift:
        return EnvironmentDrift(key=f"extensions.{kind}.{name}", recorded={}, current={})

    solver = reproduce_module._keyed_by([moved("solver", "probe-solver")])
    assert {"solve", "qoi", "report"} <= solver
    assert solver.isdisjoint({"case", "region", "mesh", "charge", "materials", installed_stage})
    shape = reproduce_module._keyed_by([moved("pore_shape", "cone")])
    assert {"region", "mesh", "solve", installed_stage} <= shape
    assert reproduce_module._keyed_by([moved("stage", installed_stage)]) == {installed_stage}


# -- a library counter that moved a key (REV-p1033-1) --------------------------

CHANNEL_CASE = """
schema: nanopnp/case/v0.10
name: channel
structure:
  source: {{path: '{path}'}}
  symmetry: {{{symmetry}}}
electrolyte:
  species: [{{name: Na+, z: +1}}, {{name: Cl-, z: -1}}]
  concentration_M: 0.1
  parameters: willems2020_nacl
boundary_conditions: {{bias_V: 0.1}}
physics: {{model: epnp-ns, solid_permittivities: {{membrane: 3.2}}}}
"""


def _counted_artefacts(tmp_path: Path) -> dict[str, tuple[str, str, Artefact]]:
    # Each stage whose key holds a counter, by a name: its stage, its counter and its artefact.
    atoms = tmp_path / "pore.pdb"
    atoms.write_text("ATOM", encoding="utf-8")
    found: dict[str, tuple[str, str, Artefact]] = {}
    for name, symmetry in {
        "c1": "point_group: C1",
        "cavity": "point_group: C12, axis: cavity",
    }.items():
        text = CHANNEL_CASE.format(path=atoms, symmetry=symmetry)
        structure = resolve(loads_case(text), base=tmp_path).structure
        assert structure is not None
        made = StructureArtefact(parameters=structure_parameters(structure))
        found[name] = ("structure", "channel_axis_revision", made)
    resolved = resolve(case_module.load_case(QUICKSTART), base=QUICKSTART.parent)
    region = RegionStage()._idealised_key(resolved)
    found["cylinder"] = ("region", "cylinder_revision", region)
    solve = SolutionArtefact(
        parameters=resolved.solve_provenance, inputs={"mesh": "a" * 64, "materials": "b" * 64}
    )
    found["solve"] = ("solve", "algorithm_revision", solve)
    return found


def _with(artefact: Artefact, **moved: object) -> Artefact:
    parameters = {**artefact.parameters, **moved}
    kept = {name: value for name, value in parameters.items() if value is not None}
    return Artefact(schema=artefact.schema, parameters=kept, inputs=artefact.inputs)


def test_qr08_a_key_a_counter_alone_moved_gives_the_counters_recorded_value(
    tmp_path: Path,
) -> None:
    # Told by the stages' names alone, a stage whose other parameters drifted would be forgiven.
    for name, (stage, counter, made) in _counted_artefacts(tmp_path).items():
        present = made.parameters[counter]
        assert isinstance(present, int), name
        now = _with(made, **{counter: present + 2})
        for earlier in (None, *range(1, present + 2)):
            recorded = _with(made, **{counter: earlier}).hash
            found = reproduce_module.moved_counter(stage, now, recorded, upstream={})
            assert found is not None, (name, earlier)
            assert found.key == f"revisions.{stage}.{counter}", name
            assert (found.recorded, found.current) == (earlier, present + 2), name
        also = _with(made, **{counter: present, "another": 1}).hash
        later = _with(made, **{counter: present + 3}).hash
        for hidden in (also, later, now.hash):
            assert reproduce_module.moved_counter(stage, now, hidden, upstream={}) is None, name


def test_qr08_a_counters_stage_is_told_over_an_upstream_key_that_moved_too(tmp_path: Path) -> None:
    # Read as it is, a solve over a moved region would be a drift no counter explains.
    _, counter, made = _counted_artefacts(tmp_path)["solve"]
    earlier = replace(_with(made, **{counter: 1}), inputs={**made.inputs, "mesh": "c" * 64})
    put_back = {"a" * 64: "c" * 64}
    found = reproduce_module.moved_counter("solve", made, earlier.hash, upstream=put_back)
    assert found is not None and found.recorded == 1
    assert reproduce_module.moved_counter("solve", made, earlier.hash, upstream={}) is None
    unmoved = replace(_with(made), inputs=earlier.inputs)
    assert reproduce_module.moved_counter("solve", made, unmoved.hash, upstream=put_back) is None


def test_qr08_a_run_older_than_two_counters_reproduces_by_its_numbers(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A raised counter read as a drift though every number agreed, so that no run made before it
    # could be shown to reproduce.
    ran = Session(Store(tmp_path / "store"), workspace=tmp_path / "work").run(Case.load(QUICKSTART))
    was = {
        "region": region_module.CYLINDER_REVISION,
        "solve": resolved_module.SOLVE_ALGORITHM_REVISION,
    }
    monkeypatch.setattr(region_module, "CYLINDER_REVISION", was["region"] + 1)
    monkeypatch.setattr(resolved_module, "SOLVE_ALGORITHM_REVISION", was["solve"] + 1)

    found = reproduce_module.reproduce(ran.directory)
    recorded = {entry.name: entry.hash for entry in ran.stages}
    for stage in ("region", "mesh", "solve", "qoi"):
        assert found.run.artefacts[stage].hash != recorded[stage], stage
    assert found.reproduced, [drift.summary() for drift in found.drifts]
    assert found.quantities and dict(found.quantities) == dict(ran.quantities)
    assert found.worst is not None and found.worst <= reproduce_module.DEFAULT_TOLERANCE
    moved = {item.key: (item.recorded, item.current) for item in found.environment}
    assert moved == {
        "revisions.region.cylinder_revision": (was["region"], was["region"] + 1),
        "revisions.solve.algorithm_revision": (was["solve"], was["solve"] + 1),
    }
    (said,) = found.unchecked
    for counter in ("cylinder_revision", "algorithm_revision"):
        assert counter in said

    # The mesh's content hash still decides, and its refusal names the counter that keys a mesh.
    manifest = {"geometry_and_mesh": {"generated": True, "content_hash": "a" * 64}}
    with pytest.raises(reproduce_module.InputMovedError) as refused:
        reproduce_module.check_mesh(
            manifest, found.run, where=ran.directory, counters=found.environment
        )
    assert f"cylinder_revision of the stage region, from {was['region']}" in str(refused.value)
    assert "algorithm_revision" not in str(refused.value)

    # A stage that no counter keys is still compared exactly.
    excused = reproduce_module._keyed_by(found.environment)
    assert {"region", "mesh", "solve", "qoi", "report"} <= excused
    assert excused.isdisjoint({"case", "structure", "protonation"})
    with pytest.raises(ReproductionError, match="cylinder_revision"):
        reproduce_module.reproduce(ran.directory, upto="region", strict_environment=True)


def test_qr08_a_run_whose_hash_left_out_a_stated_default_reproduces_by_its_numbers(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A study's and a sweep's run write their case whole. One recorded while
    # physics.density_continuity was false by the schema states it, and its hash left it out.
    def earlier(document: CaseDocument) -> dict[str, Any]:
        found = key_parameters(document)
        assert found["physics"].pop("density_continuity") is False
        return found

    case = Case.load(QUICKSTART).with_({"physics.density_continuity": False})
    with monkeypatch.context() as patched:
        patched.setattr(artefact_module, "key_parameters", earlier)
        ran = Session(Store(tmp_path / "store"), workspace=tmp_path / "work").run(case)
    found = reproduce_module.reproduce(ran.directory)
    recorded = {entry.name: entry.hash for entry in ran.stages}
    moved = {name for name, made in found.run.artefacts.items() if made.hash != recorded[name]}
    assert moved == {"case", "qoi", "report"}
    assert found.reproduced, [drift.summary() for drift in found.drifts]
    assert found.quantities and found.worst is not None
    (said,) = found.unchecked
    assert "states physics.density_continuity: false" in said

    # Only a key that the statement alone moved is excused.
    record = read_record(ran.directory)
    solve = record.artefacts["solve"].model_copy(update={"hash": "a" * 64})
    other = record.model_copy(update={"artefacts": {**record.artefacts, "solve": solve}})
    drifts = reproduce_module._compare_artefacts(other, found.run, [])
    assert {each.path for each in reproduce_module._restated(drifts, other, found.run)[0]} == {
        "artefacts.solve",
        "artefacts.qoi",
        "artefacts.report",
    }
