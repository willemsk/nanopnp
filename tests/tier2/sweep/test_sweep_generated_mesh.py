"""VER-37, VER-162 (Tier 2): a sweep over generated meshes warm-starts and checks them first."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from nanopnp.api.case import Case
from nanopnp.api.session import Session
from nanopnp.api.sweep import plan_sweep, run_plan
from nanopnp.core.stages import Cancelled, StageName, describe
from nanopnp.geometry.profile import (
    PROFILE_SCHEMA,
    PoreProfile,
    ProfileProvenance,
    min_feature_size,
    min_vertex_spacing,
    signed_area,
    write_profile,
)
from nanopnp.geometry.region import RegionRecord
from nanopnp.io.resolved import ResolvedCase
from nanopnp.io.store import Store
from nanopnp.mesh import stage as mesh_stage
from nanopnp.mesh.generate import GeneratedMesh, WallSizeGateError
from nanopnp.numerics.gates import GateViolationError
from nanopnp.sweep.forecast import forecast
from nanopnp.sweep.plan import plan_from_document, write_plan
from nanopnp.sweep.run import MemberResult

BASE = """\
schema: nanopnp/case/v0.10
name: generated-sweep
inputs:
  profile: {{path: {path}}}
geometry: {{reservoir: {{radius_nm: 30.0}}}}
electrolyte:
  species: [{{name: Na+, z: +1}}, {{name: Cl-, z: -1}}]
  concentration_M: 1.0
boundary_conditions: {{bias_V: 0.02, ground: cis}}
physics: {{model: pnp-ns, solid_permittivities: {{protein: 20.0, membrane: 3.2}}}}
numerics: {{mesh: {{size_scale: 20.0}}}}
outputs: [current]
"""

SWEEP = """\
schema: nanopnp/sweep/v0.5
name: generated
base: base.yaml
axes:
  - name: bias
    path: boundary_conditions.bias_V
    origin: 0
    values: [0.02, 0.04]
"""


def _write_parallelogram(path: Path) -> Path:
    points = [(2.0, -3.0), (3.0, -3.0), (6.0, 3.0), (5.0, 3.0)]
    array = np.asarray(points, dtype=np.float64)
    profile = PoreProfile.model_validate(
        {
            "schema": PROFILE_SCHEMA,
            "name": "parallelogram",
            "provenance": ProfileProvenance(
                source="test",
                citation="tests/tier2/test_sweep_generated_mesh.py",
                sha256="0" * 64,
                vertex_count=len(points),
                min_vertex_spacing_nm=min_vertex_spacing(array),
                min_feature_size_nm=min_feature_size(array),
                signed_area_nm2=signed_area(array),
            ).model_dump(),
            "vertices": points,
        }
    )
    return write_profile(profile, path)


@pytest.fixture(scope="module")
def members(tmp_path_factory: pytest.TempPathFactory) -> tuple[MemberResult, ...]:
    work = tmp_path_factory.mktemp("generated-sweep")
    profile = _write_parallelogram(work / "profile.yaml")
    (work / "base.yaml").write_text(BASE.format(path=profile), encoding="utf-8")
    (work / "sweep.yaml").write_text(SWEEP, encoding="utf-8")
    plan = plan_from_document(work / "sweep.yaml")
    directory = work / "sweep"
    write_plan(plan, directory)
    return run_plan(plan, directory, session=Session(Store(work / "store")))


def test_ver37_a_generated_mesh_sweep_warm_starts_from_its_parent(
    members: tuple[MemberResult, ...],
) -> None:
    by_index = {member.index: member for member in members}
    assert all(member.status == "ok" for member in members), [m.error for m in members]
    root, child = dict(by_index[0].warm_start or {}), dict(by_index[1].warm_start or {})
    assert root["status"] == "cold"
    assert child["status"] == "warm", child
    assert by_index[1].iterations is not None and by_index[0].iterations is not None
    assert by_index[1].iterations < by_index[0].iterations


# -- the wall distance, gated when the sweep is planned -----------------------

FITTED = BASE.replace(
    "  concentration_M: 1.0\n",
    """\
  concentration_M: 1.0
  parameters: willems2020_nacl
  corrections:
    diffusivity: {{model: willems2020_nacl}}
    mobility: {{model: willems2020_nacl}}
    viscosity: {{model: willems2020_nacl}}
""",
).replace("model: pnp-ns", "model: epnp-ns")


def _fitted_sweep(work: Path, *, sizes: list[float], biases: list[float]) -> Path:
    work.mkdir(parents=True, exist_ok=True)
    profile = _write_parallelogram(work / "profile.yaml")
    (work / "base.yaml").write_text(FITTED.format(path=profile), encoding="utf-8")
    (work / "sweep.yaml").write_text(
        "schema: nanopnp/sweep/v0.5\nname: gated\nbase: base.yaml\naxes:\n"
        f"  - {{name: size, path: numerics.mesh.size_scale, values: {sizes}}}\n"
        f"  - {{name: bias, path: boundary_conditions.bias_V, values: {biases}}}\n",
        encoding="utf-8",
    )
    return work / "sweep.yaml"


def _meshes(store: Store) -> int:
    folder = store.root / "artefacts" / describe(StageName.MESH).artefact_schema.replace("/", "-")
    return len(list(folder.glob("*/*/meta.json")))


def test_ver162_num34_a_generated_mesh_with_a_negative_wall_distance_stops_the_plan(
    tmp_path: Path,
) -> None:
    sweep = _fitted_sweep(tmp_path, sizes=[20.0], biases=[0.02, 0.04])
    store = Store(tmp_path / "store")
    with pytest.raises(GateViolationError) as caught:
        plan_from_document(sweep, store=store)
    assert caught.value.value < -1e-3
    assert caught.value.location is not None
    assert str(caught.value).startswith("The mesh of point 0 (")


def test_ver162_two_biases_on_one_mesh_build_it_once_and_both_members_find_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    sweep = _fitted_sweep(tmp_path, sizes=[5.0], biases=[0.02, 0.04])
    store = Store(tmp_path / "store")
    made: list[object] = []
    generate = mesh_stage.generate

    def counted(record: RegionRecord, resolved: ResolvedCase, directory: Path) -> GeneratedMesh:
        made.append(resolved)
        return generate(record, resolved, directory)

    monkeypatch.setattr(mesh_stage, "generate", counted)
    unbuilt = plan_from_document(sweep)
    case = Case.load(tmp_path / "base.yaml")
    unwritten = plan_sweep(
        case, session=Session(store), axis="bias_V", values=[0.02, 0.04], write=False
    ).plan
    unchecked = plan_from_document(sweep, store=store, check_meshes=False)
    assert [plan.meshes_left for plan in (unbuilt, unwritten, unchecked)] == [1, 1, 0]
    assert not made and not (store.root / "artefacts").exists()

    plan = plan_from_document(sweep, store=store)
    assert (len(made), _meshes(store)) == (1, 1)
    assert (plan.meshes_left, len(plan.wall_distance)) == (0, 1)
    assert plan.hash == unbuilt.hash == unchecked.hash
    assert forecast(plan, store=store).reused["mesh"] == 2


def test_ver162_a_mesh_that_cannot_be_built_fails_its_own_point_alone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    sweep = _fitted_sweep(tmp_path, sizes=[5.0, 4.0], biases=[0.02])
    store = Store(tmp_path / "store")
    generate = mesh_stage.generate

    def refusing(record: RegionRecord, resolved: ResolvedCase, directory: Path) -> GeneratedMesh:
        if resolved.document.numerics.mesh.size_scale == 4.0:
            raise WallSizeGateError("mean size", "1.3 h", "1.15 h", "on the wall")
        return generate(record, resolved, directory)

    monkeypatch.setattr(mesh_stage, "generate", refusing)
    plan = plan_from_document(sweep, store=store)
    assert (plan.meshes_left, len(plan.wall_distance)) == (1, 1)
    *_, warning = plan.warnings
    assert "mean size" in warning and "size_scale = 4.0" in warning
    directory = tmp_path / "sweep"
    write_plan(plan, directory)
    members = run_plan(plan, directory, session=Session(store))
    assert [member.status for member in members] == ["ok", "failed"]


def test_ver162_a_cancel_ends_the_planning_before_the_next_mesh(tmp_path: Path) -> None:
    # Planning would otherwise mesh every remaining point after the user had stopped it.
    _fitted_sweep(tmp_path, sizes=[5.0, 4.0], biases=[0.02])
    store = Store(tmp_path / "store")

    def between() -> None:
        if _meshes(store):
            raise Cancelled("stopped")

    with pytest.raises(Cancelled):
        plan_sweep(
            Case.load(tmp_path / "base.yaml"),
            session=Session(store),
            axis="numerics.mesh.size_scale",
            values=[5.0, 4.0],
            between=between,
        )
    assert _meshes(store) == 1
