"""VER-35 (QR-08 end to end): a run directory back to the same numbers."""

from __future__ import annotations

import json
import logging
import math
from dataclasses import dataclass
from pathlib import Path

import pytest

from nanopnp import Case, Session
from nanopnp.api.reproduce import (
    DEFAULT_TOLERANCE,
    InputMovedError,
    ReproductionError,
    compare,
    compare_norms,
    reproduce,
)
from nanopnp.core.hashing import decode_floats
from nanopnp.geometry.pore import CylinderPore
from nanopnp.io.artefact import FIELD_NORMS
from nanopnp.io.store import Store
from nanopnp.mesh.primitives import mesh_cylinder_pore
from nanopnp.pipeline.run import RUN_RECORD_FILENAME
from nanopnp.validation.charged_tube import write_charged_tube

logger = logging.getLogger(__name__)

PORE = CylinderPore(pore_radius_nm=2.0, membrane_thickness_nm=6.0, reservoir_radius_nm=10.0)
MAXH_NM = 4.0
WALL_H_NM = 1.0
CASE = """
schema: nanopnp/case/v0.10
name: reproduction-probe
inputs:
  mesh:
    path: {mesh_path}
    format: vol
    groups: {{default: interface}}
electrolyte:
  species: [{{name: Na+, z: +1}}, {{name: Cl-, z: -1}}]
  concentration_M: 0.1
  temperature_K: 298.15
  parameters: willems2020_nacl
boundary_conditions:
  bias_V: 0.02
  ground: cis
physics:
  model: epnp-ns
  solid_permittivities: {{membrane: 3.2}}
numerics:
  continuation: default_ladder
  stabilisation: none
outputs: [current, transport_numbers, eof_rate]
"""


@dataclass
class Archived:
    directory: Path
    store: Store
    mesh_path: Path
    case_path: Path


@pytest.fixture(scope="module")
def archived(tmp_path_factory: pytest.TempPathFactory) -> Archived:
    work = tmp_path_factory.mktemp("reproduce")
    mesh_path = work / "pore.vol"
    mesh_cylinder_pore(PORE, maxh_nm=MAXH_NM, wall_h_nm=WALL_H_NM).ngmesh.Save(str(mesh_path))
    case_path = work / "case.yaml"
    case_path.write_text(CASE.format(mesh_path=mesh_path), encoding="utf-8")

    store = Store(work / "store")
    result = Session(store, workspace=work / "fields").run(Case.load(case_path))
    logger.info(
        "archived %s: %d stages, quantities %s, stabilisation %s",
        result.directory,
        len(result.stages),
        sorted(result.quantities),
        result.manifest.groups()["stabilisation"],
    )
    return Archived(
        directory=result.directory, store=store, mesh_path=mesh_path, case_path=case_path
    )


# QR-08
def test_ver35_the_run_directory_carries_what_a_reproduction_needs(archived: Archived) -> None:
    record = json.loads((archived.directory / RUN_RECORD_FILENAME).read_text(encoding="utf-8"))
    assert [entry["stage"] for entry in record["stages"]][-1] == "report"
    assert set(record["quantities"]) >= {"current_A", "transport_number", "eof_m3_s"}


def test_ver35_a_run_reproduces_into_a_fresh_store(archived: Archived) -> None:
    found = reproduce(archived.directory)
    solve = next(record for record in found.run.stages if record.name == "solve")
    store = found.run.store

    assert found.reproduced, [drift.summary() for drift in found.drifts]
    assert found.worst is not None
    assert found.worst <= DEFAULT_TOLERANCE
    assert not solve.cached, "the reproduction was served from a store, so it asserted nothing"
    assert store is not None and store.misses > 0
    logger.info(
        "reproduced %d quantities, worst relative difference %.3e, store %d hits / %d misses",
        len(found.quantities),
        found.worst,
        store.hits,
        store.misses,
    )


def test_ver35_reproducing_into_the_store_that_holds_the_run_is_refused(
    archived: Archived,
) -> None:
    with pytest.raises(ReproductionError) as refused:
        reproduce(archived.directory, store=archived.store)
    assert str(archived.store.root) in str(refused.value)
    assert "re-entered" in str(refused.value)


def test_ver35_an_input_whose_contents_moved_aborts_naming_it(
    archived: Archived, tmp_path: Path
) -> None:
    original = archived.mesh_path.read_bytes()
    try:
        archived.mesh_path.write_bytes(original + b"\n# edited\n")
        with pytest.raises(InputMovedError) as moved:
            reproduce(archived.directory)
        assert str(archived.mesh_path) in str(moved.value)
        assert "sha256" in str(moved.value)
    finally:
        archived.mesh_path.write_bytes(original)

    absent = tmp_path / "not-a-run"
    absent.mkdir()
    with pytest.raises(ReproductionError, match="not a run directory"):
        reproduce(absent)


def test_ver35_a_library_difference_is_reported_and_only_fatal_when_asked(
    archived: Archived, monkeypatch: pytest.MonkeyPatch
) -> None:
    from nanopnp.api import reproduce as module

    # Captured before the patch: ``drifted`` reads through the same name it is
    # about to replace, so reaching for it through the module would recur.
    unpatched = module.environment

    def drifted() -> dict[str, object]:
        found = dict(unpatched())
        packages = dict(found["packages"])  # type: ignore[arg-type]
        packages["numpy"] = "0.0.0-not-a-release"
        found["packages"] = packages
        return found

    monkeypatch.setattr(module, "environment", drifted)

    reported = reproduce(archived.directory)
    assert reported.reproduced
    assert any(item.key == "packages.numpy" for item in reported.environment)

    with pytest.raises(ReproductionError, match="strict_environment"):
        reproduce(archived.directory, strict_environment=True)


# A record stopped before qoi was refused outright, or a stage key drifted unseen where no
# quantity is compared.
def test_ver35_a_run_stopped_at_its_charge_reproduces_to_that_stage(tmp_path: Path) -> None:
    case_path = write_charged_tube(tmp_path / "tube")
    made = Session(Store(tmp_path / "store"), workspace=tmp_path / "fields").run(
        Case.load(case_path), upto="charge"
    )
    record = json.loads((made.directory / RUN_RECORD_FILENAME).read_text(encoding="utf-8"))
    assert [entry["stage"] for entry in record["stages"]][-1] == "charge"
    assert "upto-charge" in made.directory.name

    found = reproduce(made.directory)
    assert found.reproduced, [drift.summary() for drift in found.drifts]
    assert found.upto == "charge"
    assert found.quantities == {}
    assert found.run.store is not None and found.run.store.misses > 0
    assert not any(stage.name == "solve" for stage in found.run.stages)
    assert {name: artefact.hash for name, artefact in found.run.artefacts.items()} == {
        name: entry["hash"] for name, entry in record["artefacts"].items()
    }
    assert reproduce(made.directory, upto="charge").reproduced

    with pytest.raises(ReproductionError) as past:
        reproduce(made.directory, upto="solve")
    assert "'solve'" in str(past.value)
    assert "'charge'" in str(past.value)

    # A stage whose key moved is named as a drift, though no quantity is compared.
    written = (made.directory / RUN_RECORD_FILENAME).read_text(encoding="utf-8")
    moved = json.loads(written)
    moved["artefacts"]["charge"]["hash"] = "0" * 64
    (made.directory / RUN_RECORD_FILENAME).write_text(json.dumps(moved), encoding="utf-8")
    try:
        drifted = reproduce(made.directory)
        assert not drifted.reproduced
        assert [drift.path for drift in drifted.drifts] == ["artefacts.charge"]
    finally:
        (made.directory / RUN_RECORD_FILENAME).write_text(written, encoding="utf-8")

    pqr = case_path.parent / "atoms.pqr"
    original = pqr.read_bytes()
    try:
        pqr.write_bytes(original + b"REMARK edited\n")
        with pytest.raises(InputMovedError) as moved:
            reproduce(made.directory)
        assert str(pqr) in str(moved.value)
    finally:
        pqr.write_bytes(original)


# A record stopped at its solve compared no number the solve made, so a Newton or assembly change
# that left every key alone still reported the run reproduced (REV-264).
@pytest.mark.ci
def test_qr08_a_run_stopped_at_its_solve_compares_each_fields_norms(tmp_path: Path) -> None:
    case_path = write_charged_tube(tmp_path / "tube")
    made = Session(Store(tmp_path / "store"), workspace=tmp_path / "fields").run(
        Case.load(case_path), upto="solve"
    )
    written = (made.directory / RUN_RECORD_FILENAME).read_text(encoding="utf-8")
    norms = decode_floats(json.loads(written)[FIELD_NORMS])
    assert isinstance(norms, dict) and len(norms) >= 2, norms
    for entry in norms.values():
        assert entry["l2"] > 0.0 and entry["gradient"] >= 0.0, entry
        assert any(key.startswith("integral") for key in entry), entry

    found = reproduce(made.directory)
    assert found.reproduced, [drift.summary() for drift in found.drifts]
    assert found.quantities == {}
    assert found.unchecked == ()
    assert found.worst is not None and found.worst <= DEFAULT_TOLERANCE
    logger.info("a solve-stopped record: field norms reproduced to %.3e", found.worst)

    name = min(norms)
    moved = json.loads(written)
    moved[FIELD_NORMS] = {
        **norms,
        name: {**norms[name], "gradient": norms[name]["gradient"] * 1.001},
    }
    (made.directory / RUN_RECORD_FILENAME).write_text(json.dumps(moved), encoding="utf-8")
    try:
        drifted = reproduce(made.directory)
        assert not drifted.reproduced
        assert [drift.path for drift in drifted.drifts] == [f"{FIELD_NORMS}.{name}.gradient"]
    finally:
        (made.directory / RUN_RECORD_FILENAME).write_text(written, encoding="utf-8")


# A field Newton resolves only to NUM-16's absolute floor, the flow at zero bias, drifted at
# round-off relative to its own tiny norm and failed a run that had reproduced.
def test_qr08_a_field_norm_under_the_floor_is_compared_against_the_floor() -> None:
    recorded = {"c": {"l2": 2.0, "integral": 1.0}, "u": {"l2": 1e-18, "integral_z": 1e-19}}
    jittered = {"c": {"l2": 2.0, "integral": 1.0}, "u": {"l2": 2e-18, "integral_z": -1e-19}}
    drifts, worst = compare_norms(recorded, jittered)
    assert drifts == (), drifts
    assert worst is not None and worst < 1e-9

    reversed_flow = {"c": {"l2": 2.0, "integral": 1.0}, "u": {"l2": 0.5, "integral_z": -0.2}}
    held = {"c": {"l2": 2.0, "integral": 1.0}, "u": {"l2": 0.5, "integral_z": 0.2}}
    drifts, _ = compare_norms(held, reversed_flow)
    assert [drift.path for drift in drifts] == [f"{FIELD_NORMS}.u.integral_z"]

    drifts, _ = compare_norms(held, {"c": held["c"]})
    assert sorted(drift.path for drift in drifts) == [
        f"{FIELD_NORMS}.u.integral_z",
        f"{FIELD_NORMS}.u.l2",
    ]


# QR-12
def test_ver35_compare_localises_a_drift_to_the_scalar_that_moved() -> None:
    recorded = {"currents_A": {"Na+": 1.0, "Cl-": 2.0}, "two_pi_included": True}
    reproduced = {"currents_A": {"Na+": 1.0, "Cl-": 2.0 * (1 + 1e-3)}, "two_pi_included": False}

    drifts, worst = compare(recorded, reproduced, tolerance=DEFAULT_TOLERANCE)
    paths = {drift.path for drift in drifts}
    assert paths == {"currents_A.Cl-", "two_pi_included"}
    assert worst == pytest.approx(1e-3, rel=1e-9)
    assert next(d for d in drifts if d.path == "two_pi_included").relative is None

    with pytest.raises(ReproductionError, match="produced no value for"):
        compare(recorded, {"currents_A": {"Na+": 1.0}}, tolerance=DEFAULT_TOLERANCE)


# A profile compared as one value failed a rebuild whose every number agreed to rounding.
def test_qr08_a_list_is_compared_number_by_number_and_a_shorter_one_is_a_drift() -> None:
    profile = {"potential_V": [0.01, 0.02], "peaks": [{"z_nm": 1.0, "potential_V": 0.02}]}
    rounded = {
        "potential_V": [0.01, 0.02 * (1 + 1e-14)],
        "peaks": [{"z_nm": 1.0, "potential_V": 0.02 * (1 + 1e-14)}],
    }
    drifts, worst = compare(profile, rounded, tolerance=DEFAULT_TOLERANCE)
    assert drifts == (), drifts
    assert worst is not None and 0.0 < worst < 1e-13

    moved = {"potential_V": [0.01, 0.0201], "peaks": []}
    drifts, worst = compare(profile, moved, tolerance=DEFAULT_TOLERANCE)
    assert [drift.path for drift in drifts] == ["peaks", "potential_V.1"]
    assert worst == pytest.approx(5e-3, rel=1e-9)


# Two current routes agree near rounding, so their gap's own last digits are noise: held relative
# to itself, the gap failed a rebuild solved on several threads whose currents agreed to 1e-15.
def test_qr08_a_route_agreements_gap_is_compared_by_how_far_it_moved() -> None:
    recorded = {"current_A": 1.0, "route_agreement": {"relative_difference": 1.99248e-10}}
    rounded = {"current_A": 1.0, "route_agreement": {"relative_difference": 1.99247e-10}}
    drifts, worst = compare(recorded, rounded, tolerance=DEFAULT_TOLERANCE)
    assert drifts == (), drifts
    assert worst is not None and worst < 1e-14

    parted = {"current_A": 1.0, "route_agreement": {"relative_difference": 2e-6}}
    drifts, _ = compare(recorded, parted, tolerance=DEFAULT_TOLERANCE)
    assert [drift.path for drift in drifts] == ["route_agreement.relative_difference"]


@pytest.mark.parametrize(
    ("recorded", "reproduced", "drifted"),
    [
        (1.0, math.nan, True),
        (math.nan, 1.0, True),
        (1.0, math.inf, True),
        (math.inf, 1.0, True),
        (math.nan, math.nan, False),
        (math.inf, math.inf, False),
    ],
)
def test_qr08_a_number_that_became_nan_has_not_reproduced(
    recorded: float, reproduced: float, drifted: bool
) -> None:
    drifts, worst = compare(
        {"current_A": recorded}, {"current_A": reproduced}, tolerance=DEFAULT_TOLERANCE
    )
    assert bool(drifts) is drifted
    assert worst == (math.inf if drifted else 0.0)
