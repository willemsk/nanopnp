"""QR-14, QR-12: an installed package's extension is found once a process, or refused by name."""

from __future__ import annotations

import functools
import inspect
import os
import subprocess
import sys
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from importlib.metadata import EntryPoint
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from nanopnp import Case, Session
from nanopnp.core import extensions
from nanopnp.core.errors import EXIT_CASE, InvalidValueError, classify
from nanopnp.core.extensions import GROUP, ExtensionLoadError, ExtensionState
from nanopnp.materials import models as corrections
from nanopnp.mesh import meshers
from nanopnp.numerics import linear
from nanopnp.physics import nernst_planck, registry, stabilisation, steric
from nanopnp.physics.kernel import KernelTerm
from nanopnp.physics.terms import Term
from nanopnp.pipeline.case import loads_case, resolve
from nanopnp.pipeline.registrar import Registrar, handed_digest
from nanopnp.post import outputs

PACKAGE = "nanopnp-test-ext"
VERSION = "4.5.6"
QUICKSTART = (
    Path(__file__).resolve().parents[2] / "examples" / "01-quickstart" / "quickstart.case.yaml"
)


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
    registrar.written_for(Registrar.API_VERSION + 1)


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
        f"written for extension interface {Registrar.API_VERSION + 1}; this nanopnp provides "
        f"{Registrar.API_VERSION}",
    ),
    "door first": (
        _door_first,
        f"solver called before registrar.written_for({Registrar.API_VERSION})",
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
    assert "partial-umfpack" not in linear.registered_solvers()
    assert "early" not in linear.registered_solvers()


READS: dict[str, Callable[[], object]] = {
    "physics registered_models": registry.registered_models,
    "physics _registration": lambda: registry.declaration("pnp"),
    "physics solves_transport": lambda: registry.solves_transport(SimpleNamespace(name="pnp")),  # type: ignore[arg-type]
    "materials registered_models": corrections.registered_models,
    "materials _resolve": lambda: corrections.create("none", "density"),
    "steric registered": steric.registered_steric_models,
    "steric form": lambda: steric.steric_form("borukhov"),
    "stabilisation registered": stabilisation.registered_stabilisations,
    "stabilisation create": lambda: stabilisation.create("none"),
    "linear registered": linear.registered_solvers,
    "linear create": lambda: linear.create_solver("umfpack"),
    "meshers registered": meshers.registered_meshers,
    "meshers create": lambda: meshers.create_mesher("netgen"),
    "outputs registered": outputs.registered_outputs,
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
        seen.append(linear.registered_solvers())

    calls: list[int] = []
    entries = [_Entry("reader", "nanopnp_test_ext:reads", reads)]

    def listed() -> Iterable[Any]:
        calls.append(1)
        return entries

    state = ExtensionState(listed)
    monkeypatch.setattr(extensions, "_STATE", state)
    linear.registered_solvers()
    registry.registered_models()
    assert calls == [1]
    assert seen == [linear.registered_solvers()]
    assert state.failure() is None


VERIFIED_BY: dict[str, dict[str, str]] = {
    "epnp-ns": {
        "Poisson": "VER-18",
        "Nernst\N{EN DASH}Planck": "VER-16",
        "Steric flux": "VER-18",
        "Advection": "VER-18",
        "Dielectric decrement": "",
        "Momentum": "VER-18",
        "Inertia": "VER-18",
        "Velocity continuity": "VER-18",
        "Variable density": "",
        "Body force": "VER-18",
        "Dielectric-gradient force": "",
        "Corrections": "VER-03",
        "Pressure constraint": "VER-18",
        "Stabilisation": "VER-42",
        "Sources": "VER-18",
    },
    "pnp-ns": {
        "Poisson": "VER-18",
        "Nernst\N{EN DASH}Planck": "VER-16",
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
        "Steric flux": "VER-18",
        "Corrections": "VER-03",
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
        for name in registry.registered_models()
    }
    assert found == VERIFIED_BY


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
def isolated(monkeypatch: pytest.MonkeyPatch) -> ExtensionState:
    state = ExtensionState(list)
    monkeypatch.setattr(extensions, "_STATE", state)
    monkeypatch.setattr(registry, "_REGISTRY", dict(registry._REGISTRY))
    monkeypatch.setattr(registry, "_COUPLED_ARGUMENTS", dict(registry._COUPLED_ARGUMENTS))
    return state


def _declared() -> Registrar:
    registrar = Registrar(PACKAGE, VERSION, "e = nanopnp_test_ext:register")
    registrar.written_for(Registrar.API_VERSION)
    return registrar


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


PNP_CASE = """
schema: nanopnp/case/v0.6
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
    with pytest.raises((TypeError, InvalidValueError), match="has no code to key a result by"):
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
    assert terms["Variable density"] == "unverified"
