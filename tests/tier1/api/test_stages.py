"""VER-25: the stage protocol, the registry and the promises FR-27 makes."""

from __future__ import annotations

import importlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

from nanopnp.core.errors import InvalidValueError, NanopnpError
from nanopnp.core.stages import (
    STAGES,
    CancelFlag,
    Cancelled,
    check_cancelled,
    create,
    describe,
)
from nanopnp.io.artefact import Artefact, StageInputs
from nanopnp.io.store import READ_MARK
from nanopnp.pipeline.case import loads_case, resolve
from tests import REPOSITORY

MINIMAL = """
schema: nanopnp/case/v0.10
name: minimal
inputs: {mesh: {path: pore.vol, format: vol}}
electrolyte:
  species: [{name: Na+, z: +1}, {name: Cl-, z: -1}]
  concentration_M: 1.0
  parameters: willems2020_nacl
boundary_conditions: {bias_V: 0.1}
physics: {model: pnp-ns}
"""


def _in_subprocess(script: str) -> dict[str, object]:
    completed = subprocess.run(
        [sys.executable, "-c", script], capture_output=True, text=True, check=True
    )
    result: dict[str, object] = json.loads(completed.stdout)
    return result


# -- introspection ------------------------------------------------------------


def test_ver25_every_stage_describes_itself_without_importing_it() -> None:
    script = (
        "import sys, json;"
        "from nanopnp.core.stages import descriptions;"
        "names = [d.name for d in descriptions()];"
        "facts = {d.name: [d.summary()[k] for k in ('takes_workspace', 'takes_store',"
        " 'key_is_artefact', 'weight', 'needs_section', 'optional_inputs')]"
        " for d in descriptions()};"
        "print(json.dumps({'names': names, 'facts': facts,"
        " 'ngsolve': 'ngsolve' in sys.modules,"
        " 'solve': 'nanopnp.solve.stage' in sys.modules,"
        " 'materials': 'nanopnp.materials.stage' in sys.modules,"
        " 'charge': 'nanopnp.charge.stage' in sys.modules,"
        " 'mesh': 'nanopnp.mesh.ingest' in sys.modules,"
        " 'structure': 'nanopnp.structure.stage' in sys.modules,"
        " 'density': 'nanopnp.density.stage' in sys.modules,"
        " 'symmetry': 'nanopnp.symmetry.stage' in sys.modules,"
        " 'contour': 'nanopnp.geometry.contour' in sys.modules,"
        " 'region': 'nanopnp.geometry.region' in sys.modules,"
        " 'protonation': 'nanopnp.charge.protonation' in sys.modules,"
        " 'netgen': 'netgen' in sys.modules,"
        " 'numpy': 'numpy' in sys.modules,"
        " 'extras': sorted(m for m in ('MDAnalysis', 'gemmi', 'skimage', 'shapely',"
        " 'pdb2pqr', 'propka')"
        " if m in sys.modules),"
        " 'post': 'nanopnp.post.stage' in sys.modules}))"
    )
    reported = _in_subprocess(script)
    assert reported["names"] == [
        "structure",
        "density",
        "symmetry",
        "contour",
        "region",
        "mesh",
        "protonation",
        "charge",
        "materials",
        "case",
        "solve",
        "qoi",
        "report",
    ]
    assert reported["facts"]["solve"] == [True, False, False, 0.75, None, ["charge"]]
    assert reported["facts"]["structure"] == [True, False, False, 0.05, "structure", []]
    assert reported["facts"]["charge"][-1] == ["protonation", "region"]
    assert reported["ngsolve"] is False
    assert reported["structure"] is False
    assert reported["extras"] == []
    assert reported["density"] is False
    assert reported["symmetry"] is False
    assert reported["contour"] is False
    assert reported["region"] is False
    assert reported["netgen"] is False
    assert reported["numpy"] is False
    assert reported["solve"] is False
    assert reported["materials"] is False
    assert reported["charge"] is False
    assert reported["protonation"] is False
    assert reported["mesh"] is False
    assert reported["post"] is False


def test_ver25_session_stages_describe_without_importing() -> None:
    script = (
        "import sys, json;"
        "from nanopnp.api.session import Session;"
        "from nanopnp.core.stages import descriptions;"
        "info = Session().stages;"
        "same = [(i.name, i.number, i.title, i.inputs, i.outputs, i.schema) for i in info]"
        " == [(d.name, d.number, d.title, d.inputs, d.outputs, d.artefact_schema)"
        " for d in descriptions()];"
        "print(json.dumps({'same': same, 'count': len(info),"
        " 'loaded': sorted(m for m in sys.modules if m in {'ngsolve', 'nanopnp.solve.stage',"
        " 'nanopnp.materials.stage', 'nanopnp.charge.stage', 'nanopnp.mesh.ingest',"
        " 'nanopnp.geometry.region', 'nanopnp.geometry.contour'})}))"
    )
    found = _in_subprocess(script)
    assert found["same"] is True
    assert found["count"] == len(__import__("nanopnp.core.stages").core.stages.descriptions())
    assert found["loaded"] == []


def test_ver25_a_stage_description_matches_the_stage_it_describes() -> None:
    for name, entry in STAGES.items():
        module_name, _, attribute = entry.target.partition(":")
        stage = getattr(importlib.import_module(module_name), attribute)()
        assert stage.name == name
        assert stage.describe() == entry.description


def test_ver25_stage_descriptions_match_artefact_schemas() -> None:
    from nanopnp.io import artefact

    stage_to_schema = {
        "case": artefact.CASE_SCHEMA,
        "structure": artefact.STRUCTURE_SCHEMA,
        "density": artefact.DENSITY_SCHEMA,
        "symmetry": artefact.REDUCED_SCHEMA,
        "contour": artefact.PROFILE_ARTEFACT_SCHEMA,
        "region": artefact.REGION_SCHEMA,
        "mesh": artefact.MESH_ARTEFACT_SCHEMA,
        "protonation": artefact.PROTONATION_SCHEMA,
        "charge": artefact.FIELDS_SCHEMA,
        "materials": artefact.MATERIALS_SCHEMA,
        "solve": artefact.SOLUTION_SCHEMA,
        "qoi": artefact.QOI_SCHEMA,
        "report": artefact.REPORT_SCHEMA,
    }
    for stage_name, expected_schema in stage_to_schema.items():
        desc = describe(stage_name)
        assert desc.artefact_schema == expected_schema, (
            f"Stage {stage_name!r} artefact_schema {desc.artefact_schema!r} "
            f"differs from io.artefact constant {expected_schema!r}"
        )


# -- progress and cancellation ------------------------------------------------


def test_ver25_a_cancelled_token_raises_naming_where_it_stopped() -> None:
    flag = CancelFlag()
    check_cancelled(flag, "the solve")  # not set: nothing happens
    flag.cancel()
    with pytest.raises(Cancelled, match="the solve"):
        check_cancelled(flag, "the solve")


def test_ver25_cancellation_is_not_an_error_subclass_of_the_gates() -> None:
    from nanopnp.numerics.gates import GateViolationError

    assert not issubclass(Cancelled, GateViolationError)
    assert issubclass(Cancelled, NanopnpError)


# -- the materials stage, which needs no mesh ---------------------------------


def test_ver25_a_cancelled_stage_returns_no_artefact() -> None:
    flag = CancelFlag()
    flag.cancel()
    with pytest.raises(Cancelled):
        create("materials").run(StageInputs(resolved=resolve(loads_case(MINIMAL))), cancel=flag)


def test_fr27_a_function_stage_is_keyed_by_its_code_and_its_inputs(tmp_path: Path) -> None:
    from nanopnp.api.case import Case
    from nanopnp.api.session import Session
    from nanopnp.api.sweep import plan_sweep

    quickstart = REPOSITORY / "examples" / "01-quickstart" / "quickstart.case.yaml"
    case = Case.load(quickstart)

    def elements(mesh: Artefact) -> dict[str, object]:
        return {"keys": sorted(mesh.summary)}

    def edited(mesh: Artefact) -> dict[str, object]:
        return {"keys": sorted(mesh.summary), "extra": 1}

    session = Session(tmp_path / "store", write=False)
    assert session.register_stage(elements) == "elements"
    first = session.run(case, upto="elements")
    again = session.run(case, upto="elements")
    assert first.artefacts["elements"].summary["keys"]
    assert again.stages[-1].cached
    assert again.artefacts["elements"].hash == first.artefacts["elements"].hash
    assert [info.name for info in session.stages][-1] == "elements"

    session.register_stage(edited, name="elements")
    replaced = session.run(case, upto="elements")
    assert replaced.artefacts["elements"].hash != first.artefacts["elements"].hash
    assert len([info for info in session.stages if info.name == "elements"]) == 1

    other = Session(tmp_path / "store", write=False)
    assert "elements" not in [info.name for info in other.stages]
    assert "elements" not in other.run(case, upto="mesh").artefacts

    with pytest.raises(InvalidValueError, match="stage of the pipeline"):
        session.register_stage(elements, name="mesh")
    with pytest.raises(InvalidValueError, match="'nonsense'"):
        session.register_stage(lambda nonsense: {}, name="bad")
    session.register_stage(lambda mesh: [1], name="listing")
    with pytest.raises(InvalidValueError, match="mapping"):
        session.run(case, upto="listing")
    with pytest.raises(InvalidValueError, match="elements"):
        session.sweep(case, axis="bias_V", values=[0.0, 0.1], workers=2)
    # A planned sweep run by itself would leave the stage out in its workers, and say nothing.
    planned = plan_sweep(case, session=session, axis="bias_V", values=[0.0, 0.1], write=False)
    with pytest.raises(InvalidValueError, match="elements"):
        planned.run(workers=2)


def test_fr25_a_stage_of_ones_own_files_its_summary_in_the_manifest_group_it_names(
    tmp_path: Path,
) -> None:
    from nanopnp.api.case import Case
    from nanopnp.api.session import Session
    from nanopnp.io.manifest import STAGE_GROUPS, STAGES_KEY

    quickstart = REPOSITORY / "examples" / "01-quickstart" / "quickstart.case.yaml"
    case = Case.load(quickstart)

    def elements(mesh: Artefact) -> dict[str, object]:
        return {"keys": sorted(mesh.summary)}

    def unfiled(elements: Artefact) -> dict[str, object]:
        return {"count": len(elements.summary["keys"])}

    session = Session(tmp_path / "store", write=False)
    session.register_stage(elements, manifest_group="geometry_and_mesh")
    session.register_stage(unfiled)
    run = session.run(case, upto="unfiled")
    groups = run.manifest.groups()
    filed = groups["geometry_and_mesh"]
    assert isinstance(filed, dict)
    assert filed[STAGES_KEY] == {"elements": run.artefacts["elements"].summary}
    for group in STAGE_GROUPS[1:]:
        held = groups[group]
        assert isinstance(held, dict)
        assert STAGES_KEY not in held, group


def test_fr27_the_upstream_lookup_keys_own_stages_as_the_walk_does(tmp_path: Path) -> None:
    from nanopnp.api.case import Case
    from nanopnp.api.session import Session
    from nanopnp.pipeline.run import stored_upstream

    quickstart = REPOSITORY / "examples" / "01-quickstart" / "quickstart.case.yaml"
    case = Case.load(quickstart)

    def elements(mesh: Artefact) -> dict[str, object]:
        return {"keys": sorted(mesh.summary)}

    def tally(elements: Artefact) -> dict[str, object]:
        return {"count": len(elements.summary["keys"])}

    session = Session(tmp_path / "store", write=False)
    session.register_stage(elements)
    session.register_stage(tally)
    run = session.run(case, upto="tally")
    expected = {record.name: record.hash for record in run.stages if record.name != "tally"}
    assert "elements" in expected

    # A lookup reads: it may move a read mark, and it builds nothing.
    def held() -> list[Path]:
        return sorted(p for p in session.store.root.rglob("*") if p.name != READ_MARK)

    before = held()
    base = case.source.base
    for given in (None, resolve(case, base=base)):
        upstream = stored_upstream(
            case,
            store=session.store,
            feeding="tally",
            stages=session.own_stages,
            base=base,
            resolved=given,
        )
        assert {name: artefact.hash for name, artefact in upstream.items()} == expected
    assert held() == before
