"""The trust summary of a run says what its record holds and reads the rest as not measured."""

from __future__ import annotations

import copy
import json
import shutil
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any

import pytest

from nanopnp.api.project import Project
from nanopnp.api.results import RunData
from nanopnp.api.sweep import plan_sweep
from nanopnp.api.trust import TrustEntry, TrustSummary, trust_of, trust_summary
from nanopnp.core.hashing import canonical, decode_floats
from nanopnp.io.artefact import SWEEP_SCHEMA
from nanopnp.io.manifest import ManifestHashError
from nanopnp.sweep.collect import DATASET_FILENAME
from nanopnp.sweep.plan import PLAN_FILENAME, write_plan
from tests.tier1.api.test_project_results import _Solved, solved

__all__ = ["solved"]

NAMES = (
    "current_routes",
    "charge_conservation",
    "azimuthal_variance",
    "deviations",
    "unverified_terms",
    "mesh_error",
    "run_class",
)
NOT_RUN = {"status": "not run", "reason": "the stage was left out"}

QUANTITIES: dict[str, Any] = {
    "current_A": 1.5e-10,
    "routes_checked": True,
    "route_agreement": {
        "indicator_A": 1.5e-10,
        "reaction_A": 1.50003e-10,
        "relative_difference": 2.0e-5,
        "scale_A": 1.6e-10,
    },
}
GROUPS: dict[str, Any] = {
    "charge": {
        "charge": {
            "source": "deposited",
            "conservation": {
                "q_net_e": -72.0,
                "q_grid_e": -71.9999,
                "q_mesh_e": -71.998,
                "consumer": {"relative_error": 2.6e-5, "tolerance": 1.0e-3},
                "quadrature_agreement": {"relative_error": 1.0e-6, "tolerance": 1.0e-4},
            },
        },
        "protonation": NOT_RUN,
    },
    "geometry_and_mesh": {
        "elements": 124,
        "reduction": {
            "n": 12,
            "maximum": {
                "raw_variance": {"value": 0.21, "r_nm": 1.7, "z_nm": -0.4},
                "cn_variance": {"value": 0.18, "r_nm": 1.8, "z_nm": -0.4},
                "non_cn_variance": {"value": 0.05, "r_nm": 2.6, "z_nm": 5.1},
            },
        },
    },
    "deviations": {
        "count": 2,
        "switches": [
            {"path": "physics.steric.model", "value": "none", "validated_default": "borukhov"}
        ],
        "contributed": [{"source": "a-package", "description": "It solves another form."}],
    },
    "solver": {
        "model": "epnp-ns",
        "terms": [
            {"name": "Poisson", "clause": "PHY-03", "verified_by": "VER-18"},
            {"name": "Reaction", "clause": "PHY-99", "verified_by": "unverified"},
        ],
    },
}
ESTIMATE: dict[str, Any] = {
    "line": [0, 1, 2, 3],
    "quantity": "current_A",
    "value": 1.5e-10,
    "order": 1.9,
    "estimate": 1.0e-13,
    "bar": 1.25e-13,
    "verdict": "asymptotic",
}
MESH_ERRORS: dict[str, Any] = {"pore-aaaa": [ESTIMATE], "pore-bbbb": [ESTIMATE]}


def _by_name(summary: TrustSummary) -> dict[str, TrustEntry]:
    assert tuple(entry.name for entry in summary.entries) == NAMES
    return {entry.name: entry for entry in summary.entries}


def test_ver136_a_each_entrys_values_are_the_mapping_it_was_read_from() -> None:
    # A value rounded, renamed or worked out again on the way would be a number of the summary's
    # own, and a source that names another place could not be checked.
    given = copy.deepcopy((QUANTITIES, GROUPS, MESH_ERRORS))
    summary = trust_of(QUANTITIES, GROUPS, MESH_ERRORS)
    found = _by_name(summary)
    assert given == (QUANTITIES, GROUPS, MESH_ERRORS)
    routes = found["current_routes"]
    assert routes.values == {
        "route_agreement": QUANTITIES["route_agreement"],
        "routes_checked": True,
    }
    assert routes.source == "run.json:quantities.route_agreement"
    charge = found["charge_conservation"]
    assert charge.values == GROUPS["charge"]["charge"]["conservation"]
    assert charge.source == "manifest.json:charge.charge.conservation"
    variance = found["azimuthal_variance"]
    assert variance.values == GROUPS["geometry_and_mesh"]["reduction"]["maximum"]
    assert variance.source == "manifest.json:geometry_and_mesh.reduction.maximum"
    deviations = found["deviations"]
    assert deviations.values == GROUPS["deviations"]
    assert deviations.source == "manifest.json:deviations"
    terms = found["unverified_terms"]
    assert terms.values == {"unverified": ["Reaction"], "terms": 2}
    assert terms.source == "manifest.json:solver.terms"
    mesh = found["mesh_error"]
    assert mesh.values == {
        "sweeps": [
            {"sweep": "pore-aaaa", "entries": [ESTIMATE]},
            {"sweep": "pore-bbbb", "entries": [ESTIMATE]},
        ]
    }
    assert mesh.source == "sweeps/pore-aaaa/dataset.json:mesh_error"
    assert "pore-bbbb" in mesh.words
    for name, entry in found.items():
        assert entry.measured == (name != "run_class")
        assert "\n" not in entry.words
        assert ("not measured" in entry.words) == (name == "run_class")
    assert summary.document() == {
        name: {
            "measured": entry.measured,
            "values": entry.values,
            "source": entry.source,
            "words": entry.words,
        }
        for name, entry in found.items()
    }


def _drop(*path: str) -> Callable[[dict[str, Any]], None]:
    def dropped(document: dict[str, Any]) -> None:
        for key in path[:-1]:
            document = document[key]
        del document[path[-1]]

    return dropped


def _put(value: object, *path: str) -> Callable[[dict[str, Any]], None]:
    def put(document: dict[str, Any]) -> None:
        for key in path[:-1]:
            document = document[key]
        document[path[-1]] = value

    return put


@pytest.mark.parametrize(
    ("name", "change", "kept"),
    [
        ("current_routes", _drop("quantities", "route_agreement"), None),
        ("current_routes", _put({"routes_checked": False}, "quantities"), None),
        ("charge_conservation", _drop("groups", "charge"), None),
        ("charge_conservation", _put(None, "groups", "charge", "charge", "conservation"), None),
        ("charge_conservation", _put(NOT_RUN, "groups", "charge"), "charge"),
        ("azimuthal_variance", _drop("groups", "geometry_and_mesh", "reduction"), None),
        ("azimuthal_variance", _put(NOT_RUN, "groups", "geometry_and_mesh"), "geometry_and_mesh"),
        ("deviations", _drop("groups", "deviations"), None),
        ("unverified_terms", _drop("groups", "solver", "terms"), None),
        ("unverified_terms", _put(NOT_RUN, "groups", "solver", "terms"), "solver.terms"),
        ("mesh_error", _put({}, "mesh_errors"), None),
    ],
)
def test_ver136_b_what_the_record_lacks_reads_not_measured_and_nothing_else_does(
    name: str, change: Callable[[dict[str, Any]], None], kept: str | None
) -> None:
    # An absent check that reads as passed, or that takes another entry with it, would vouch for
    # what nobody checked. `kept` is where the manifest gives its own reason, which `values` holds.
    held = copy.deepcopy({"quantities": QUANTITIES, "groups": GROUPS, "mesh_errors": MESH_ERRORS})
    change(held)
    found = _by_name(trust_of(held["quantities"], held["groups"], held["mesh_errors"]))
    assert {each for each, entry in found.items() if not entry.measured} == {name, "run_class"}
    entry = found[name]
    assert "not measured" in entry.words
    if kept is None:
        assert (entry.values, entry.source) == (None, None)
    else:
        assert (entry.values, entry.source) == (NOT_RUN, f"manifest.json:{kept}")


def test_ver136_the_words_are_the_seven_short_lines_in_order() -> None:
    # A line that named no switch, term or sweep would leave its reader nothing to look up.
    assert [entry.words for entry in trust_of(QUANTITIES, GROUPS, MESH_ERRORS).entries] == [
        "current routes: differ by 2e-05 of 1.6e-10 A",
        "charge: grid -72.000 e, mesh -71.998 e, net -72 e",
        "azimuthal variance: at most 0.21, at r = 1.7 nm, z = -0.4 nm",
        "deviations: 1 switch away from the validated default (physics.steric.model), "
        "1 from a package (a-package)",
        "unverified terms: 1 of 2 (Reaction)",
        "mesh error: current_A ± 1.25e-13 (asymptotic), from the sweep pore-aaaa; "
        "also in pore-bbbb",
        "class: not measured (not classed yet)",
    ]
    plain = trust_of({}, {"deviations": {"count": 0, "switches": [], "contributed": []}}, {})
    assert plain.entries[3].words == "deviations: none"
    # Each name takes 28 characters: two fit, and every one left out is counted.
    many = [{**ESTIMATE, "quantity": f"q{index}"} for index in range(4)]
    assert _by_name(trust_of({}, {}, {"pore": many}))["mesh_error"].words == (
        "mesh error: q0 ± 1.25e-13 (asymptotic), q1 ± 1.25e-13 (asymptotic) and 2 more, "
        "from the sweep pore"
    )


def _solve_of(run: Path) -> str:
    solve = RunData.open(run).record.artefacts["solve"]
    assert solve is not None
    return solve.hash


def _sweep(
    solved: _Solved, folder: Path, lines: Mapping[int, str], *, plan_hash: str | None = None
) -> Path:
    # A sweep's folder as `collect` leaves it: a real plan, and a dataset whose ladders each start
    # at a row that names the solve given.
    project = Project.open(solved.root)
    plan = plan_sweep(
        project.studies.case(solved.study),
        session=project.session(),
        axis="boundary_conditions.bias_V",
        values=[0.0, 0.02],
        check_meshes=False,
        write=False,
    ).plan
    write_plan(plan, folder)
    summary = {
        "schema": SWEEP_SCHEMA,
        "plan": plan.hash if plan_hash is None else plan_hash,
        "rows": [
            {"index": index + offset, "solution": solve if offset == 0 else f"{index:03d}{offset}"}
            for index, solve in lines.items()
            for offset in range(4)
        ],
        "mesh_error": [
            {
                **ESTIMATE,
                "line": [index + offset for offset in range(4)],
                "bar": 1e-13 * (1 + index),
            }
            for index in lines
        ],
    }
    (folder / DATASET_FILENAME).write_bytes(canonical(summary) + b"\n")
    return folder


def _entries(folder: Path) -> list[dict[str, Any]]:
    held: Any = decode_floats(json.loads((folder / DATASET_FILENAME).read_bytes()))
    entries: list[dict[str, Any]] = held["mesh_error"]
    return entries


def test_ver136_c_a_mesh_error_is_read_for_the_run_whose_solve_starts_its_ladder(
    solved: _Solved, tmp_path: Path
) -> None:
    # Another bias's estimate shown with this run would give its number a bar it never had.
    first, second = RunData.open(solved.first), RunData.open(solved.second)
    both = _sweep(
        solved,
        tmp_path / "sweeps" / "both",
        {0: _solve_of(solved.second), 4: _solve_of(solved.first)},
    )
    for run, entry in ((second, _entries(both)[0]), (first, _entries(both)[1])):
        mesh = _by_name(trust_summary(run, sweeps=both.parent))["mesh_error"]
        assert mesh.measured
        assert mesh.values == {"sweeps": [{"sweep": "both", "entries": [entry]}]}
    other = _sweep(solved, tmp_path / "others" / "other", {0: _solve_of(solved.second)})
    assert not _by_name(trust_summary(first, sweeps=other.parent))["mesh_error"].measured
    assert not _by_name(trust_summary(first, sweeps=tmp_path / "none"))["mesh_error"].measured


def test_ver136_c_every_matching_sweep_is_named_and_an_unread_one_passed_over(
    solved: _Solved, tmp_path: Path
) -> None:
    # One planned or broken sweep would otherwise refuse the summary of every run of the project.
    root = Path(shutil.copytree(solved.root, tmp_path / "copy"))
    project = Project.open(root)
    run = root / solved.relative(solved.first)
    alone = trust_summary(RunData.open(run))
    held: Any = decode_floats(json.loads((run / "manifest.json").read_bytes()))
    record: Any = decode_floats(json.loads((run / "run.json").read_bytes()))
    assert alone == trust_of(record["quantities"], held, {})
    assert _by_name(alone)["current_routes"].measured

    solve = _solve_of(run)
    second = _sweep(solved, root / "sweeps" / "b", {0: solve})
    first = _sweep(solved, root / "sweeps" / "a", {0: solve, 4: "another"})
    (_sweep(solved, root / "sweeps" / "planned", {0: solve}) / DATASET_FILENAME).unlink()
    _sweep(solved, root / "sweeps" / "broken", {0: solve}, plan_hash="f" * 64)
    damaged = _sweep(solved, root / "sweeps" / "damaged", {0: solve}) / PLAN_FILENAME
    plan: Any = json.loads(damaged.read_bytes())
    del plan["warnings"]
    damaged.write_text(json.dumps(plan), encoding="utf-8")
    summary = trust_summary(RunData.open(run))
    assert summary == trust_of(
        record["quantities"], held, {"a": _entries(first)[:1], "b": _entries(second)}
    )
    mesh = _by_name(summary)["mesh_error"]
    assert mesh.values is not None
    assert [each["sweep"] for each in mesh.values["sweeps"]] == ["a", "b"]
    assert project.runs.trust(run) == project.runs.trust(solved.relative(solved.first)) == summary


def test_ver136_the_summary_refuses_a_run_whose_manifest_was_edited(
    solved: _Solved, tmp_path: Path
) -> None:
    # A deviation deleted from the manifest would read as a run on the validated defaults.
    edited = Path(shutil.copytree(solved.second, tmp_path / "edited"))
    held: Any = json.loads((edited / "manifest.json").read_bytes())
    assert held["deviations"]["switches"]
    held["deviations"].update(count=0, switches=[])
    (edited / "manifest.json").write_text(json.dumps(held), encoding="utf-8")
    with pytest.raises(ManifestHashError):
        trust_summary(RunData.open(edited))
