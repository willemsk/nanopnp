"""VER-93: a field's name set in the physics model keys nothing and reads each field by its name."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pytest
import yaml
from test_models import split_case

from nanopnp.api.case import Case
from nanopnp.api.session import Session
from nanopnp.io.artefact import CaseArtefact
from nanopnp.io.case import CaseValidationError
from nanopnp.io.models import read_case
from nanopnp.io.store import Store
from nanopnp.pipeline.case import loads_case, resolve
from nanopnp.pipeline.run import keyed_walk

NAMES = "  names: {phi: V, u: w, c_Na: sodium, j_Cl: J}\n"

STAGES = ("case", "mesh", "materials", "solve", "qoi", "report")


def renamed(text: str, names: str = NAMES) -> str:
    """Return the case ``text`` with ``names`` written in its physics block."""
    return text.replace("  model: epnp-ns\n", f"  model: epnp-ns\n{names}", 1)


@dataclass(frozen=True)
class Walked:
    store: Path
    twin: Path
    renamed: Path


@pytest.fixture(scope="module")
def walked(cylindrical_pore_case: Path, tmp_path_factory: pytest.TempPathFactory) -> Walked:
    root = tmp_path_factory.mktemp("names")
    store = root / "store"
    twin = Session(Store(store)).run(Case.load(cylindrical_pore_case))
    case = root / "renamed.case.yaml"
    case.write_text(renamed(cylindrical_pore_case.read_text(encoding="utf-8")), encoding="utf-8")
    again = Session(Store(store)).run(Case.load(case))
    assert {record.name for record in again.stages} == set(STAGES)
    assert all(record.cached for record in again.stages), "a renamed case rebuilt a stage"
    return Walked(store, twin.directory, again.directory)


def _keys(case: Case, store: Path) -> dict[str, str]:
    found = keyed_walk(resolve(case, base=case.source.base), store=Store(store), planned=set())
    return {name: found[name].hash for name in STAGES}


def test_ver93_a_a_renamed_case_and_its_study_key_every_stage_as_their_twin(
    walked: Walked, cylindrical_pore_case: Path, tmp_path: Path
) -> None:
    text = cylindrical_pore_case.read_text(encoding="utf-8")
    twin = _keys(Case.load(cylindrical_pore_case), walked.store)
    named = tmp_path / "inline" / "renamed.case.yaml"
    named.parent.mkdir()
    named.write_text(renamed(text), encoding="utf-8")
    assert Case.load(named).physics.names == {
        "phi": "V",
        "u": "w",
        "c_Na": "sodium",
        "j_Cl": "J",
    }
    assert _keys(Case.load(named), walked.store) == twin
    (tmp_path / "study").mkdir()
    study = Case.load(split_case(named, tmp_path / "study"))
    physics = yaml.safe_load((tmp_path / "study" / "physics.yaml").read_text(encoding="utf-8"))
    assert physics["physics"]["names"]["phi"] == "V", "the table is the physics model's"
    assert study.physics.names == Case.load(named).physics.names
    assert _keys(study, walked.store) == twin


def test_ver93_e_a_v06_case_and_physics_model_read_as_their_v08_twins(
    cylindrical_pore_case: Path, tmp_path: Path
) -> None:
    text = renamed(cylindrical_pore_case.read_text(encoding="utf-8"))
    assert "schema: nanopnp/case/v0.8\n" in text
    current = loads_case(text)
    earlier = loads_case(text.replace("nanopnp/case/v0.8", "nanopnp/case/v0.6"))
    assert earlier.model_dump() == current.model_dump()
    assert CaseArtefact(earlier).hash == CaseArtefact(current).hash

    named = tmp_path / "renamed.case.yaml"
    named.write_text(text, encoding="utf-8")
    study = split_case(named, tmp_path)
    upgraded = read_case(study)
    physics = tmp_path / "physics.yaml"
    model = physics.read_text(encoding="utf-8")
    assert "nanopnp/physics-model/v0.8" in model
    physics.write_text(model.replace("physics-model/v0.8", "physics-model/v0.6"), encoding="utf-8")
    written = study.read_text(encoding="utf-8")
    study.write_text(written.replace("nanopnp/case/v0.8", "nanopnp/case/v0.6"), encoding="utf-8")
    earlier_study = read_case(study)
    assert earlier_study.model_dump() == upgraded.model_dump()
    assert CaseArtefact(earlier_study).hash == CaseArtefact(upgraded).hash

    with pytest.raises(CaseValidationError, match="is retired") as refused:
        loads_case(text.replace("nanopnp/case/v0.8", "nanopnp/case/v0.5"))
    assert "nanopnp/case/v0.8" in str(refused.value)
