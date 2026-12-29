"""VER-64: stage conformance, the protocol every stage meets and the facts the walk reads."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest

from nanopnp import Case, Session
from nanopnp.core import stages
from nanopnp.core.errors import UnknownNameError
from nanopnp.core.stages import (
    StageDescription,
    create,
    describe,
    walk_order,
)
from nanopnp.io.artefact import Artefact, StageInputs
from nanopnp.io.case import Density, Geometry
from nanopnp.io.resolved import ResolvedCase
from nanopnp.io.store import Store
from nanopnp.pipeline.case import load_case, loads_case, resolve
from nanopnp.pipeline.run import (
    UnknownStageError,
    offered,
    selected_stages,
)
from nanopnp_dev.modularity import (
    STAGE_KEY,
    STAGE_RUN,
    stage_conformance,
    stage_sets,
    undeclared_reads,
)
from tests import REPOSITORY

ROOT = REPOSITORY

QUICKSTART = ROOT / "examples" / "01-quickstart" / "quickstart.case.yaml"

EXAMPLES = ROOT / "examples"


def _shipped_cases() -> dict[str, ResolvedCase]:
    profile = load_case(EXAMPLES / "06-pdb-to-mesh" / "from-profile.case.yaml")
    pqr = load_case(EXAMPLES / "07-pdb-to-charged-run" / "from-pqr.case.yaml")
    pqr_profile = profile.model_copy(
        update={"inputs": profile.inputs.model_copy(update={"pqr": pqr.inputs.pqr})}
    )
    classical = EXAMPLES / "02-charged-pore" / "classical.case.yaml"
    supplied_charge = resolve(
        loads_case(_with_supplied_mesh(classical.read_text(encoding="utf-8")))
    )
    resupplied = load_case(EXAMPLES / "07-pdb-to-charged-run" / "resupplied.case.yaml")
    as_loaded = resupplied.model_copy(
        update={
            "geometry": Geometry(density=Density(atoms="as_loaded")),
        }
    )
    return {
        "quickstart": resolve(load_case(QUICKSTART)),
        "structure-as-loaded": resolve(as_loaded),
        "supplied-charge": supplied_charge,
        "profile": resolve(profile),
        "pqr-profile": resolve(pqr_profile),
        "structure": resolve(pqr),
    }


WALK = (
    "case",
    "structure",
    "protonation",
    "density",
    "symmetry",
    "contour",
    "region",
    "mesh",
    "charge",
    "materials",
    "solve",
    "qoi",
    "report",
)


def _description(**facts: object) -> StageDescription:
    fields: dict[str, object] = {
        "name": "external",
        "number": 13,
        "title": "External",
        "inputs": ("case", "solve"),
        "outputs": (),
        "artefact_schema": "external/v1",
        "takes_workspace": False,
        "takes_store": False,
        "key_is_artefact": False,
        "weight": 0.1,
        "needs_section": None,
        "optional_inputs": (),
    }
    fields.update(facts)
    return StageDescription(**fields)  # type: ignore[arg-type]


@pytest.fixture
def scratch_registry() -> Iterator[None]:
    with stages.STAGES.scoped():
        yield


def register(description: StageDescription, target: str) -> None:
    stages.STAGES.register(description.name, stages.StageEntry(description, target))


# -- the protocol -------------------------------------------------------------


def test_ver64_every_registered_stage_conforms_to_the_protocol() -> None:
    measured = stage_conformance()
    assert {stage.name for stage in measured} == set(walk_order())
    for stage in measured:
        assert stage.conforms, stage
        assert stage.key_signature == STAGE_KEY
        assert stage.run_signature == STAGE_RUN
    for name in walk_order():
        assert create(name).name == name


def test_ver64_the_walk_writes_no_stage_set_of_its_own() -> None:
    assert stage_sets() == ()


# -- the facts ----------------------------------------------------------------


def test_ver64_a_key_that_is_its_artefact_is_what_run_returns() -> None:
    document = load_case(QUICKSTART)
    declared = [name for name in walk_order() if describe(name).key_is_artefact]
    assert declared == ["case", "materials"]
    for name in declared:
        stage = create(name)
        inputs = StageInputs(resolved=resolve(document))
        keyed, ran = stage.key(inputs).meta(), stage.run(inputs).meta()
        keyed.pop("created_at")
        ran.pop("created_at")
        assert keyed == ran, name
        assert keyed["payload"] == {}, name
        assert keyed["summary"], name


# VER-62
def test_ver64_each_optional_input_is_one_a_case_drops() -> None:
    walks = {name: selected_stages(case, None) for name, case in _shipped_cases().items()}
    tail = ("materials", "solve", "qoi", "report")
    assert walks == {
        "quickstart": ("case", "region", "mesh", *tail),
        "supplied-charge": ("case", "mesh", "charge", *tail),
        "profile": ("case", "region", "mesh", *tail),
        "pqr-profile": ("case", "protonation", "region", "mesh", "charge", *tail),
        "structure": WALK,
        "structure-as-loaded": (
            "case",
            "structure",
            "density",
            "symmetry",
            "contour",
            "region",
            "mesh",
            "charge",
            *tail,
        ),
    }
    declared = {
        (name, optional) for name in walk_order() for optional in describe(name).optional_inputs
    }
    assert declared == {
        ("region", "contour"),
        ("mesh", "region"),
        ("protonation", "structure"),
        ("density", "protonation"),
        ("charge", "protonation"),
        ("charge", "region"),
        # Stage 7's artefact, which a case with no field drops.
        ("solve", "charge"),
        ("qoi", "charge"),
        ("report", "charge"),
    }
    for name, optional in declared:
        assert optional in describe(name).inputs, (name, optional)
        assert any(name in walk and optional not in walk for walk in walks.values()), (
            f"no case walks {name!r} without {optional!r}"
        )


def test_ver64_a_stage_whose_case_drops_a_required_input_is_not_walked(
    scratch_registry: None,
) -> None:
    register(_description(inputs=("case", "contour")), "nanopnp.external:ExternalStage")
    profile = _shipped_cases()["profile"]
    assert "external" not in selected_stages(profile, None)
    with pytest.raises(
        UnknownStageError, match=r"does not walk 'contour'\. The stage requires it as an input"
    ):
        selected_stages(profile, "external")
    assert selected_stages(_shipped_cases()["structure"], None) == (*WALK, "external")


def test_ver64_a_stage_walks_without_an_optional_input_its_case_drops(
    scratch_registry: None,
) -> None:
    register(
        _description(inputs=("case", "contour"), optional_inputs=("contour",)),
        "nanopnp.external:ExternalStage",
    )
    assert selected_stages(_shipped_cases()["profile"], None)[-1] == "external"


# -- the registry's refusals and the walk's order -----------------------------


def test_ver64_the_walk_is_registration_order_with_the_case_first() -> None:
    assert walk_order() == WALK
    assert walk_order() != tuple(d.name for d in stages.descriptions())


def test_ver64_a_stage_registered_later_is_walked_after_the_rest(
    scratch_registry: None,
) -> None:
    register(_description(), "nanopnp.external:ExternalStage")
    assert walk_order() == (*WALK, "external")
    assert describe("external").summary()["weight"] == 0.1


# -- a stage reads what it declares, and a walk to it runs what it reads --


STAGES = Path(stages.__file__)


def test_ver64_no_stage_reads_an_input_it_does_not_declare() -> None:
    assert [read.describe() for read in undeclared_reads()] == []


def test_ver64_a_read_reached_through_a_module_function_is_seen() -> None:
    text = STAGES.read_text(encoding="utf-8")
    current = 'inputs=("case", "charge", "mesh", "solve"),'
    assert text.count(current) == 1
    sources = {"core/stages.py": text.replace(current, 'inputs=("case", "solve"),')}
    named = {(read.stage, read.name) for read in undeclared_reads(sources=sources)}
    assert named == {("qoi", "mesh"), ("qoi", "charge")}


def test_ver64_a_stage_whose_module_is_a_package_is_read_in_its_parts() -> None:
    package = "nanopnp.density.stage"
    sources = {
        "density/stage/__init__.py": f"from {package}.whole import DensityStage\n",
        "density/stage/whole.py": (
            f"from {package}.read import _mesh\n"
            f"from {package}.base import Base\n\n\n"
            "class DensityStage(Base):\n"
            "    def run(self, inputs, *, progress, cancel):\n"
            "        return _mesh(inputs)\n"
        ),
        "density/stage/base.py": (
            f"from {package}.read import _solve\n\n\n"
            "class Base:\n"
            "    def describe(self): ...\n\n"
            "    def key(self, inputs):\n"
            '        return _solve(inputs), inputs.require("materials")\n'
        ),
        "density/stage/read.py": (
            'def _mesh(inputs):\n    return inputs.require("mesh")\n\n\n'
            'def _solve(inputs):\n    return inputs.require("solve")\n'
        ),
    }
    found = {stage.name: stage for stage in stage_conformance(sources=sources)}
    assert found["density"].conforms
    reads = undeclared_reads(sources=sources)
    assert {(read.stage, read.name, read.path, read.line) for read in reads} == {
        ("density", "mesh", "density/stage/read.py", 2),
        ("density", "materials", "density/stage/base.py", 8),
        ("density", "solve", "density/stage/read.py", 6),
    }


def test_ver64_each_stage_is_handed_exactly_its_declared_inputs() -> None:
    produced = {name: object() for name in walk_order()}
    for name in walk_order():
        handed = offered(name, produced)  # type: ignore[arg-type]
        assert set(handed) == set(describe(name).inputs) - {"case_path"}, name
        assert set(offered(name, produced, own=True)) == {*handed, name}  # type: ignore[arg-type]


def test_ver64_a_walk_to_a_stage_runs_its_input_closure_in_walk_order() -> None:
    structure = _shipped_cases()["structure"]
    assert structure.deposits_charge
    assert selected_stages(structure, "protonation") == ("case", "structure", "protonation")
    assert selected_stages(structure, "materials") == ("case", "materials")
    assert "charge" in selected_stages(structure, "solve")
    assert selected_stages(structure, "contour") == WALK[: WALK.index("contour") + 1]
    assert selected_stages(structure, "mesh") == WALK[: WALK.index("mesh") + 1]
    assert selected_stages(structure, None) == WALK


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


# -- the optional members -----------------------------------------------------


def test_ver64_each_optional_member_a_stage_defines_has_its_protocols_signature() -> None:
    from nanopnp.core.stages import (
        ContributesDeviations,
        Forecastable,
        RecordsManifest,
        SolveReporting,
    )

    found = {stage.name: dict(stage.optional) for stage in stage_conformance()}
    recorded = {"manifest_record": "(inputs)"}
    assert {name: members for name, members in found.items() if members} == {
        "structure": recorded,
        "density": recorded,
        "symmetry": recorded,
        "contour": recorded,
        "region": recorded,
        "protonation": recorded,
        "charge": {"deviations": "(inputs)", **recorded},
        "mesh": {"deviations": "(inputs)", "forecast_parameters": "(inputs)", **recorded},
        "solve": {"deviations": "(inputs)", "with_solve_hook": "(hook)", **recorded},
        "qoi": recorded,
    }
    protocols = {
        "deviations": ContributesDeviations,
        "with_solve_hook": SolveReporting,
        "forecast_parameters": Forecastable,
        "manifest_record": RecordsManifest,
    }
    for name in walk_order():
        stage = create(name)
        for member, protocol in protocols.items():
            assert isinstance(stage, protocol) == (member in found[name]), (name, member)

    text = (ROOT / "src/nanopnp/charge/stage/stage.py").read_text(encoding="utf-8")
    current = "def deviations(self, inputs: StageInputs)"
    assert text.count(current) == 1
    sources = {"charge/stage/stage.py": text.replace(current, "def deviations(self)")}
    broken = {stage.name: stage for stage in stage_conformance(sources=sources)}
    assert not broken["charge"].conforms
    assert broken["mesh"].conforms


# -- what a stage is handed ---------------------------------------------------


def _stand_in(name: str) -> Artefact:
    return Artefact(schema=describe(name).artefact_schema, parameters={"stand_in": name})


@pytest.mark.parametrize(
    ("stage", "missing"),
    [
        ("solve", "mesh"),
        ("solve", "materials"),
        ("charge", "mesh"),
        ("qoi", "solve"),
        ("qoi", "case"),
        ("report", "solve"),
        ("report", "case"),
    ],
)
def test_ver64_a_stage_handed_less_than_it_reads_refuses_naming_the_artefact(
    cylindrical_pore_case: Path, stage: str, missing: str
) -> None:
    resolved = (
        _shipped_cases()["supplied-charge"]
        if stage == "charge"
        else resolve(load_case(cylindrical_pore_case))
    )
    optional = describe(stage).optional_inputs
    upstream = {
        name: _stand_in(name)
        for name in describe(stage).inputs
        if name != missing and name not in optional
    }
    with pytest.raises(UnknownNameError, match=f"needs the {missing!r} artefact"):
        create(stage).key(StageInputs(resolved=resolved, upstream=upstream))


def _transport_free(case: Case) -> Case:
    return case.with_(
        **{
            "physics.model": "pnp",
            "physics.flow": False,
            "physics.variable_density": False,
            "physics.inertia": False,
            "physics.dielectric_gradient_forces": False,
            "numerics.continuation": "none",
            "outputs": ["current"],
            "electrolyte.corrections": {
                name: {"model": "none"}
                for name in ("diffusivity", "mobility", "viscosity", "permittivity", "density")
            }
            | {"steric": {"model": "none"}},
        }
    )


@pytest.mark.parametrize("mesh", ["supplied", "generated"])
def test_ver64_the_inputs_a_session_hands_key_the_stage_as_the_walk_builds_it(
    cylindrical_pore_case: Path, tmp_path: Path, mesh: str
) -> None:
    case = _transport_free(
        Case.load(cylindrical_pore_case)
        if mesh == "supplied"
        else Case.cylinder(concentration_M=0.1, bias_V=0.02, maxh_nm=4.0, wall_h_nm=1.0)
    )
    session = Session(Store(tmp_path / "store"))
    key = create("solve").key(session.inputs(case, "solve"))
    assert not (tmp_path / "store" / "runs").exists()
    built = session.run(case, upto="solve").artefacts["solve"]
    assert key.hash == built.hash
