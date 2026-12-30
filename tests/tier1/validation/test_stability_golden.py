"""VER-62: the number-stability comparison asks the right question of each mesh."""

from __future__ import annotations

import importlib
import platform
import re
import sys

import pytest

from nanopnp_dev.stability import (
    CEILING,
    REFERENCE_ENVIRONMENT,
    SAFETY_FACTOR,
    SAME_MESH_TOLERANCE,
    FoldError,
    StabilityGolden,
    compare,
    fold,
    pin_drift,
)
from tests import REPOSITORY

MESH_A = "a" * 64
MESH_B = "b" * 64
MESH_C = "c" * 64
ELSEWHERE = "darwin-arm64/ASIMDHP"


def _record(mesh: str, current: float, where: str, walk: str = "walk") -> dict[str, object]:
    return {
        "schema": "nanopnp/golden/stability/v0.5",
        "walk": walk,
        "mesh_hash": mesh,
        "environment": where,
        "values": {"current_A": current.hex(), "q_mesh_e": (-60.0).hex()},
    }


def _golden(*records: dict[str, object]) -> StabilityGolden:
    golden = StabilityGolden.empty()
    for record in records:
        golden = fold(golden, record)
    return golden


def _values(current: float) -> dict[str, float]:
    return {"current_A": current, "q_mesh_e": -60.0}


def test_ver62_a_recorded_mesh_holds_round_off() -> None:
    golden = _golden(_record(MESH_A, 1.0e-10, REFERENCE_ENVIRONMENT))
    same = compare(golden, "walk", MESH_A, _values(1.0e-10 * (1 + 1e-9)), REFERENCE_ENVIRONMENT)
    assert same.mode == "same-mesh" and same.failure is None
    assert same.tolerance == SAME_MESH_TOLERANCE
    moved = compare(golden, "walk", MESH_A, _values(1.0e-10 * (1 + 1e-7)), ELSEWHERE)
    assert moved.mode == "same-mesh" and moved.failure is not None
    assert "a change moved a number" in moved.failure


def test_ver62_one_recorded_mesh_argues_no_mesh_moved_tolerance() -> None:
    golden = _golden(_record(MESH_A, 1.0e-10, REFERENCE_ENVIRONMENT))
    assert golden.walks["walk"].moved_tolerance is None
    verdict = compare(golden, "walk", MESH_B, _values(1.0e-10), ELSEWHERE)
    assert verdict.mode == "missing" and verdict.failure is not None
    assert '"environment": "darwin-arm64/ASIMDHP"' in verdict.failure


def test_ver62_mesh_moved_tolerance_is_the_safety_factor_on_the_spread() -> None:
    golden = _golden(
        _record(MESH_A, 1.0e-10, REFERENCE_ENVIRONMENT),
        _record(MESH_B, 1.0e-10 * (1 + 2e-5), ELSEWHERE),
    )
    walk = golden.walks["walk"]
    assert walk.reference_mesh == MESH_A
    assert walk.moved_tolerance == pytest.approx(SAFETY_FACTOR * 2e-5, rel=1e-6)
    inside = compare(golden, "walk", MESH_C, _values(1.0e-10 * (1 - 1e-4)), "win32-AMD64/X86_V3")
    assert inside.mode == "mesh-moved" and inside.failure is None
    outside = compare(golden, "walk", MESH_C, _values(1.0e-10 * (1 + 5e-4)), "win32-AMD64/X86_V3")
    assert outside.failure is not None and "unseen mesh" in outside.failure


def test_ver62_the_reference_environment_refuses_an_unseen_mesh() -> None:
    golden = _golden(
        _record(MESH_A, 1.0e-10, REFERENCE_ENVIRONMENT),
        _record(MESH_B, 1.0e-10 * (1 + 2e-5), ELSEWHERE),
    )
    verdict = compare(golden, "walk", MESH_C, _values(1.0e-10), REFERENCE_ENVIRONMENT)
    assert verdict.mode == "missing" and verdict.failure is not None
    assert "reference environment" in verdict.failure


def test_ver62_a_fold_from_the_reference_environment_becomes_the_reference_mesh() -> None:
    golden = _golden(
        _record(MESH_B, 1.0e-10, ELSEWHERE),
        _record(MESH_A, 1.0e-10 * (1 + 1e-6), REFERENCE_ENVIRONMENT),
    )
    assert golden.walks["walk"].reference_mesh == MESH_A


def test_ver62_fold_refuses_a_tolerance_above_the_ceiling() -> None:
    golden = _golden(_record(MESH_A, 1.0e-10, REFERENCE_ENVIRONMENT))
    drift = 2 * CEILING / SAFETY_FACTOR
    with pytest.raises(FoldError, match="above the ceiling"):
        fold(golden, _record(MESH_B, 1.0e-10 * (1 + drift), ELSEWHERE))


def test_ver62_fold_refuses_to_overwrite_or_to_hold_zero() -> None:
    golden = _golden(_record(MESH_A, 1.0e-10, REFERENCE_ENVIRONMENT))
    with pytest.raises(FoldError, match="--replace"):
        fold(golden, _record(MESH_A, 2.0e-10, REFERENCE_ENVIRONMENT))
    repinned = fold(golden, _record(MESH_A, 2.0e-10, REFERENCE_ENVIRONMENT), replace=True)
    assert repinned.walks["walk"].meshes[MESH_A].floats()["current_A"] == 2.0e-10
    with pytest.raises(FoldError, match="zero"):
        fold(golden, _record(MESH_B, 0.0, ELSEWHERE))


def test_ver62_a_known_mesh_gains_the_environment_that_deployed_it() -> None:
    golden = _golden(
        _record(MESH_A, 1.0e-10, REFERENCE_ENVIRONMENT),
        _record(MESH_A, 1.0e-10 * (1 + 1e-13), ELSEWHERE),
    )
    entry = golden.walks["walk"].meshes[MESH_A]
    assert entry.seen_on == sorted([REFERENCE_ENVIRONMENT, ELSEWHERE])
    assert entry.floats()["current_A"] == 1.0e-10
    assert golden.walks["walk"].moved_tolerance is None


def test_ver62_an_update_within_the_ceiling_becomes_the_reference_and_keeps_a_near_mesh() -> None:
    golden = _golden(_record(MESH_A, 1.0e-10, REFERENCE_ENVIRONMENT))
    update = _record(MESH_B, 1.0e-10 * (1 + 5e-5), REFERENCE_ENVIRONMENT)
    drift, quantity = pin_drift(golden, update)
    assert drift == pytest.approx(5e-5, rel=1e-6) and quantity == "current_A"
    walk = fold(golden, update, update=True).walks["walk"]
    assert walk.reference_mesh == MESH_B and set(walk.meshes) == {MESH_A, MESH_B}
    assert walk.meshes[MESH_B].floats()["current_A"] == 1.0e-10 * (1 + 5e-5)
    assert walk.moved_tolerance == pytest.approx(SAFETY_FACTOR * 5e-5, rel=1e-4)


def test_ver62_an_update_beyond_the_ceiling_is_held() -> None:
    golden = _golden(_record(MESH_A, 1.0e-10, REFERENCE_ENVIRONMENT))
    update = _record(MESH_B, 1.0e-10 * (1 + 2 * CEILING), REFERENCE_ENVIRONMENT)
    with pytest.raises(FoldError, match=r"current_A drifts .* The update is held"):
        fold(golden, update, update=True)
    with pytest.raises(FoldError, match="zero or not finite"):
        fold(golden, _record(MESH_B, 0.0, REFERENCE_ENVIRONMENT), update=True)


def test_ver62_an_update_drops_an_older_mesh_that_would_argue_past_the_ceiling() -> None:
    golden = _golden(
        _record(MESH_A, 1.0e-10, REFERENCE_ENVIRONMENT),
        _record(MESH_C, 1.0e-10 * (1 + 2e-5), ELSEWHERE),
    )
    drift = 5 * CEILING / SAFETY_FACTOR
    walk = fold(
        golden, _record(MESH_B, 1.0e-10 * (1 + drift), REFERENCE_ENVIRONMENT), update=True
    ).walks["walk"]
    assert walk.reference_mesh == MESH_B and set(walk.meshes) == {MESH_B}
    assert walk.moved_tolerance is None


def test_ver62_an_update_refuses_another_environment_or_an_unknown_walk() -> None:
    golden = _golden(_record(MESH_A, 1.0e-10, REFERENCE_ENVIRONMENT))
    with pytest.raises(FoldError, match="reference environment"):
        fold(golden, _record(MESH_B, 1.0e-10, ELSEWHERE), update=True)
    with pytest.raises(FoldError, match="no such walk"):
        fold(golden, _record(MESH_B, 1.0e-10, REFERENCE_ENVIRONMENT, walk="other"), update=True)


def test_ver62_an_update_on_a_held_mesh_keeps_round_off_and_stores_a_move() -> None:
    golden = _golden(
        _record(MESH_A, 1.0e-10, REFERENCE_ENVIRONMENT),
        _record(MESH_B, 1.0e-10 * (1 + 2e-5), ELSEWHERE),
    )
    stored = golden.walks["walk"].meshes[MESH_B].floats()["current_A"]
    same = fold(
        golden, _record(MESH_B, stored * (1 + 1e-13), REFERENCE_ENVIRONMENT), update=True
    ).walks["walk"]
    assert same.reference_mesh == MESH_B and set(same.meshes) == {MESH_A, MESH_B}
    assert same.meshes[MESH_B].floats()["current_A"] == stored
    assert same.meshes[MESH_B].seen_on == sorted([REFERENCE_ENVIRONMENT, ELSEWHERE])
    moved = fold(
        golden, _record(MESH_A, 1.0e-10 * (1 + 1e-6), REFERENCE_ENVIRONMENT), update=True
    ).walks["walk"]
    assert moved.reference_mesh == MESH_A
    assert moved.meshes[MESH_A].floats()["current_A"] == 1.0e-10 * (1 + 1e-6)
    elsewhere = fold(
        golden, _record(MESH_B, stored * (1 + 1e-6), REFERENCE_ENVIRONMENT), update=True
    ).walks["walk"]
    assert elsewhere.meshes[MESH_B].seen_on == [REFERENCE_ENVIRONMENT]


def test_ver62_a_bounded_update_refuses_a_drift_past_the_bound_and_keeps_one_mesh() -> None:
    golden = _golden(
        _record(MESH_A, 1.0e-10, REFERENCE_ENVIRONMENT),
        _record(MESH_C, 1.0e-10 * (1 + 2e-7), ELSEWHERE),
    )
    with pytest.raises(FoldError, match=r"current_A drifts 2\.000e-06 .* above the bound 1e-06"):
        fold(
            golden,
            _record(MESH_B, 1.0e-10 * (1 + 2e-6), REFERENCE_ENVIRONMENT),
            update=True,
            bound=1e-6,
        )
    walk = fold(
        golden,
        _record(MESH_B, 1.0e-10 * (1 + 5e-7), REFERENCE_ENVIRONMENT),
        update=True,
        bound=1e-6,
    ).walks["walk"]
    assert walk.reference_mesh == MESH_B and set(walk.meshes) == {MESH_B}
    assert walk.moved_tolerance is None


def test_ver62_a_ruled_record_past_the_ceiling_is_stored_alone_and_only_as_ruled() -> None:
    golden = _golden(
        _record(MESH_A, 1.0e-10, REFERENCE_ENVIRONMENT),
        _record(MESH_C, 1.0e-10 * (1 + 2e-7), ELSEWHERE),
    )
    current = 1.0e-10 * (1 + 20 * CEILING)
    for mesh in (MESH_B, MESH_A):
        far = _record(mesh, current, REFERENCE_ENVIRONMENT)
        for options in ({}, {"update": True}, {"replace": True}):
            with pytest.raises(FoldError):
                fold(golden, far, **options)
        walk = fold(golden, far, ruled="RUL-1.01-1").walks["walk"]
        assert walk.reference_mesh == mesh and set(walk.meshes) == {mesh}
        assert walk.meshes[mesh].floats() == _values(current)
        assert walk.meshes[mesh].seen_on == [REFERENCE_ENVIRONMENT]
        assert walk.moved_tolerance is None


def test_ver62_a_ruled_record_needs_the_reference_environment_and_the_pins_quantities() -> None:
    golden = _golden(_record(MESH_A, 1.0e-10, REFERENCE_ENVIRONMENT))
    near = _record(MESH_B, 1.0e-10, REFERENCE_ENVIRONMENT)
    with pytest.raises(FoldError, match="a ruled re-pin is recorded on the reference environment"):
        fold(golden, _record(MESH_B, 1.0e-10, ELSEWHERE), ruled="RUL-1.01-1")
    with pytest.raises(FoldError, match="neither an update nor a replacement"):
        fold(golden, near, ruled="RUL-1.01-1", update=True)
    with pytest.raises(FoldError, match="no such walk"):
        fold(golden, {**near, "walk": "other"}, ruled="RUL-1.01-1")
    with pytest.raises(FoldError, match="zero or not finite"):
        fold(golden, _record(MESH_B, 0.0, REFERENCE_ENVIRONMENT), ruled="RUL-1.01-1")
    lacking = {**near, "values": dict(list(near["values"].items())[:1])}
    with pytest.raises(FoldError, match="the record holds"):
        fold(golden, lacking, ruled="RUL-1.01-1")


@pytest.mark.skipif(
    f"{sys.platform}-{platform.machine()}" != REFERENCE_ENVIRONMENT.partition("/")[0],
    reason="the cap sets the mesh of the reference environment's platform alone",
)
def test_ver62_ci_caps_numpy_at_the_reference_level_under_the_names_it_dispatches() -> None:
    workflow = (REPOSITORY / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    [names] = re.findall(r'^  NPY_DISABLE_CPU_FEATURES: "(.+)"$', workflow, re.MULTILINE)
    cap = names.split()
    umath = importlib.import_module("numpy._core._multiarray_umath")
    # NumPy only warns of a name it does not dispatch, and pyproject.toml lets that warning through.
    assert set(cap) <= set(umath.__cpu_dispatch__)
    left = [
        level for level in (*umath.__cpu_baseline__, *umath.__cpu_dispatch__) if level not in cap
    ]
    assert left[-1] == REFERENCE_ENVIRONMENT.partition("/")[2]
