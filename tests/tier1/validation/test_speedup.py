"""The speed study's ratios: what a timed run of another machine may not be compared with."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from nanopnp.validation import speedup

HERE = {"processor": "Xeon", "cores": 4, "memory_gib": 15.7}
THERE = {"processor": "Ryzen", "cores": 24, "memory_gib": 15.6}


def _timed(machine: dict[str, object], scale: float = 1.0) -> dict[str, object]:
    return {
        "machine": machine,
        "solve_s": 100.0 * scale,
        "peak_mb": 1000.0,
        "totals": {"linear": 60.0 * scale, "jacobian": 20.0 * scale, "residual": 10.0 * scale},
        "quantities": {"current_A": 1.0e-10},
        "factorisation": {"first_s": 4.0 * scale, "later_median_s": 2.0 * scale},
    }


def test_num21_a_solver_timed_on_another_machine_gets_no_speed_up() -> None:
    # The ratio of a 4-core machine's seconds to a 24-core one's read as the solver's speed-up.
    same = speedup.against_umfpack(_timed(HERE, 0.5), _timed({**HERE, "memory_gib": 15.5}))
    assert same["solve_s"] == pytest.approx(0.5) and "not_compared" not in same
    other = speedup.against_umfpack(_timed(HERE, 0.5), _timed(THERE))
    assert set(other) == {"not_compared", "machines", "quantities"}
    assert other["quantities"] == 0.0
    machines = other["machines"]
    assert isinstance(machines, dict)
    assert machines["pardiso"]["processor"] == "Xeon" and machines["whole"]["cores"] == 24


def test_num21_the_judgement_of_runs_of_two_machines_adopts_nothing() -> None:
    tube = {name: _timed(HERE) for name in ("plain", "fresh", "untasked")}
    assert "adopt_held" in speedup.judge(tube)
    for name in tube:
        found = speedup.judge({**tube, name: _timed(THERE)})
        assert "not_compared" in found, name
        assert not {"held_saving", "held_peak", "assembly_ratio", "adopt_held"} & set(found), name
    # An entry of a record written before the entries named their machine is of no known one.
    unnamed = {key: value for key, value in _timed(HERE).items() if key != "machine"}
    assert "not_compared" in speedup.judge({**tube, "fresh": unnamed})


def test_num21_a_new_whole_solve_replaces_the_ratios_that_stood_on_the_old_one(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    out = tmp_path / "record.json"
    pardiso = {**_timed(HERE, 0.5), "against_umfpack": {"solve_s": 0.5}}
    out.write_text(json.dumps({"whole": _timed(HERE), "pardiso": pardiso}), encoding="utf-8")
    monkeypatch.setattr(speedup, "measure_whole", lambda repository: _timed(THERE))
    monkeypatch.setattr(speedup, "_solve_environment", lambda repository: {})
    assert speedup.main(["whole", "--out", str(out)]) == 0
    kept = json.loads(out.read_text(encoding="utf-8"))["pardiso"]["against_umfpack"]
    assert "solve_s" not in kept and "not_compared" in kept
