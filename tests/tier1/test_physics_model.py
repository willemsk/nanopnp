"""A physics model edited in the Physics suite: the case it shows and a change of model."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml

from nanopnp.api.case import Case
from nanopnp.api.project import Project
from nanopnp.gui.web.physics import PhysicsModel
from nanopnp.gui.web.screens import SUITES
from nanopnp.io.case import CaseValidationError, FieldValue
from nanopnp.io.case_paths import schema_default
from nanopnp.io.models import leaves, owner_of
from nanopnp.io.store import Store
from nanopnp.io.switches import SWITCHES
from nanopnp.physics.registry import declaration, registered_models
from nanopnp.pipeline.case import resolve
from nanopnp.pipeline.run import keyed_walk
from nanopnp.validation.charged_tube import write_charged_tube

EXAMPLES = Path(__file__).resolve().parents[2] / "examples"
QUICKSTART = EXAMPLES / "01-quickstart" / "quickstart.case.yaml"

EDITS: tuple[tuple[str, FieldValue], ...] = (
    ("physics.inertia", False),
    ("numerics.elements.phi", "P1"),
    ("numerics.elements.c", "P1"),
    ("electrolyte.concentration_M", 0.5),
    ("electrolyte.corrections.viscosity.model", "none"),
    ("electrolyte.corrections.steric.a_ion_nm", 0.45),
    ("numerics.wall_distance.max_distance_nm", 8.0),
    ("boundary_conditions.bias_V", 0.1),
    ("boundary_conditions.ground", "trans"),
    ("boundary_conditions.wall_charge_C_m2", -0.01),
    ("physics.solid_permittivities", {"membrane": 4.0}),
    ("physics.names", {"phi": "V"}),
)
"""One value of each kind of field of the tools, each valid alone on the quick-start model."""

SHOWN = tuple(
    path
    for suite in SUITES
    if suite.id == "physics"
    for tool in suite.tools
    for path in (*tool.fields, *tool.parts, *tool.conditional)
)
"""Every value the tools show."""


@pytest.fixture
def paired(tmp_path: Path) -> Project:
    project = Project.create(tmp_path / "project")
    project.import_case(Case.load(QUICKSTART))
    project.import_case(Case.load(write_charged_tube(tmp_path / "tube")))
    return project


def _body(project: Project, name: str) -> dict[str, Any]:
    loaded = yaml.safe_load(project.path("physics", name).read_text(encoding="utf-8"))
    assert isinstance(loaded, dict)
    return loaded


def _dumped(case: Any, path: str) -> object:  # noqa: ANN401 - a case or a case document
    node: object = case.model_dump(mode="json", by_alias=True)
    for part in path.split("."):
        assert isinstance(node, dict), path
        node = node[part]
    return node


def _identities(case: Case, store: Store) -> dict[str, str]:
    walked = keyed_walk(resolve(case), store=store, planned=set())
    return {name: identity.hash for name, identity in walked.items()}


def test_fr39_a_physics_model_edited_in_the_suite_resolves_to_the_case_it_shows(
    paired: Project, tmp_path: Path
) -> None:
    store = Store(tmp_path / "store")
    for study in ("quickstart", "charged-tube"):
        own = paired.physics_case(study, study)
        assert own.dumps() == paired.study(study).dumps(), study
        assert _identities(own, store) == _identities(paired.study(study), store), study
        shown = PhysicsModel(paired, study, shown_in=study)
        resolved = shown.resolved()
        assert resolved is not None, study
        for path in SHOWN:
            assert shown.shown(path) == _dumped(resolved.document, path), (study, path)

    location = paired.path("study", "quickstart")
    written = yaml.safe_load(location.read_text(encoding="utf-8"))
    written["boundary_conditions"] = {"bias_V": 0.2}
    location.write_text(yaml.safe_dump(written, sort_keys=False), encoding="utf-8")
    assert paired.study("quickstart")["boundary_conditions.bias_V"] == 0.2
    other = paired.physics_case("charged-tube", "quickstart")
    for path, value in leaves(_body(paired, "charged-tube")):
        if owner_of(path) == "physics":
            assert _dumped(other, path) == value, path
    assert other["boundary_conditions.bias_V"] == 0.05
    assert other.models_record is not None
    assert other.models_record.overrides == {}
    within = PhysicsModel(paired, "charged-tube", shown_in="quickstart")
    assert within.within() == "quickstart"
    assert within.study_values() == {"boundary_conditions.bias_V": 0.2}

    for path, value in EDITS:
        paired.set_value("physics", "quickstart", path, value)
    edited = paired.physics_case("quickstart", "quickstart")
    for path, value in EDITS:
        assert _dumped(edited, path) == value, path
    model = PhysicsModel(paired, "quickstart")
    for path in SHOWN:
        assert model.shown(path) == _dumped(edited, path), path
    paired.choose_physics("quickstart", "pnp")
    shown = paired.physics_case("quickstart", "quickstart")
    assert shown["physics.model"] == "pnp"
    assert shown["physics.flow"] is False


def test_ver56_choosing_a_model_leaves_no_value_its_declaration_refuses(paired: Project) -> None:
    for start in ("quickstart", "charged-tube"):
        before = _body(paired, start)
        for model in registered_models():
            earlier = paired.choose_physics(start, model)
            declared = declaration(model)
            own = dict(leaves(_body(paired, start)))
            assert own["physics.model"] == model
            for record in SWITCHES:
                path = record.path
                value = own[path] if path in own else schema_default(path)[1]
                assert value in declared.switches[record.name], (start, model, record.name)
            for path, value in own.items():
                if path in declared.unread:
                    has_default, default = schema_default(path)
                    assert not has_default or value == default, (start, model, path)
            if not declared.solids:
                assert "physics.solid_permittivities" not in own, (start, model)
            if "surface_charge" not in declared.coefficients:
                assert "boundary_conditions.wall_charge_C_m2" not in own, (start, model)
            if model in ("epnp-ns", "pnp-ns"):
                resolve(paired.physics_case(start, start))
            for path, value in earlier.items():
                paired.set_value("physics", start, path, value)
            assert _body(paired, start) == before, (start, model)


def test_fr39_a_name_typed_in_variable_names_is_the_studys_table_and_a_clash_writes_nothing(
    paired: Project,
) -> None:
    table = {"phi": "V", "c_Na": "sodium"}
    paired.set_value("physics", "quickstart", "physics.names", table)
    assert resolve(paired.study("quickstart")).document.physics.names == table
    location = paired.path("physics", "quickstart")
    before = location.read_text(encoding="utf-8")
    with pytest.raises(CaseValidationError) as refused:
        paired.set_value("physics", "quickstart", "physics.names", {"phi": "V", "p": "V"})
    assert "physics.names" in refused.value.case_paths
    assert location.read_text(encoding="utf-8") == before
