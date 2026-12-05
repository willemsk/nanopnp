"""NUM-18 and FR-17: the continuation trial at the envelope's corners (REV-283)."""

from __future__ import annotations

import json
import logging
import os
from dataclasses import replace
from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest
from test_envelope import (
    HARD_CORNER_SURFACE_CHARGE_C_M2,
    MAXH_NM,
    MEMBRANE_PERMITTIVITY,
    PORE,
    SURFACE_CHARGE_C_M2,
    _distance,
    _indicator,
)

from nanopnp import Case, Session
from nanopnp.core.errors import NanopnpError
from nanopnp.core.scaling import debye_length_nm
from nanopnp.io.store import Store
from nanopnp.mesh.primitives import mesh_cylinder_pore
from nanopnp.numerics.measures import AXISYMMETRIC
from nanopnp.physics.registry import solves_transport
from nanopnp.post import qoi
from nanopnp.solve.continuation import Rung, default_ladder, run_ladder
from nanopnp.validation.examples import copy_example, run_tagged

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

pytestmark = pytest.mark.slow

logger = logging.getLogger(__name__)

REPOSITORY = Path(__file__).resolve().parents[2]

# FR-17
CORNERS = ((0.005, -0.2), (0.005, 0.2), (5.0, -0.2), (5.0, 0.2))

# NUM-30: the wall layer the 3 M hard corner converged on, or a fifth of the Debye length.
WALL_CAP_NM = 0.035

# VER-62
QUANTITIES = ("current_A", "currents_A", "transport_number", "conductance_S", "eof_m3_s")

FAILED_RUNG = "The continuation failed on rung %r"


def _write(record: Mapping[str, Any], directory: Path) -> None:
    name = (
        f"{record['pore']}-{record['concentration_M']:g}M-{record['bias_V'] * 1e3:+.0f}mV-"
        f"{record['leg']}.json"
    )
    target = Path(os.environ.get("NANOPNP_TRIAL_RECORD") or directory)
    target.mkdir(parents=True, exist_ok=True)
    (target / name).write_text(json.dumps(record, indent=2, default=str), encoding="utf-8")
    logger.info("trial record %s: %s", name, json.dumps(record, default=str))


def _blank(pore: str, concentration_M: float, bias_V: float, leg: str) -> dict[str, Any]:
    return {
        "pore": pore,
        "concentration_M": concentration_M,
        "bias_V": bias_V,
        "leg": leg,
        "converged": False,
        "failed_rung": None,
        "error": None,
        "rungs": None,
        "iterations": None,
        "seconds": None,
        "minimum_damping": None,
        "unknowns": None,
        "quantities": None,
        "route_agreement": None,
    }


def _rung_rows(rungs: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    rows = []
    for rung in rungs:
        newton = rung.get("newton") or {}
        rows.append(
            {
                "name": rung["rung"],
                "stage": rung["stage"],
                "iterations": int(newton.get("iterations", 0)),
                "seconds": rung["seconds"],
                "minimum_damping": float(newton.get("minimum_damping_used", 1.0)),
            }
        )
    return rows


def _on_log_branch(rungs: Sequence[Rung]) -> tuple[Rung, ...]:
    return tuple(
        replace(rung, model=replace(rung.model, log_variables=True))
        if solves_transport(rung.model)
        else rung
        for rung in rungs
    )


@pytest.mark.parametrize("corner", CORNERS, ids=lambda corner: f"{corner}")
@pytest.mark.parametrize(
    "charge_C_m2", [SURFACE_CHARGE_C_M2, HARD_CORNER_SURFACE_CHARGE_C_M2], ids=["0.02", "0.05"]
)
def test_num18_the_trial_path_converges_at_each_tube_corner(
    corner: tuple[float, float], charge_C_m2: float, tmp_path: Path
) -> None:
    concentration_M, bias_V = corner
    wall_h_nm = min(WALL_CAP_NM, debye_length_nm(concentration_M) / 5.0)
    mesh = mesh_cylinder_pore(PORE, maxh_nm=MAXH_NM, wall_h_nm=wall_h_nm)
    pore = f"tube{charge_C_m2:g}"
    converged: dict[str, bool] = {}
    current: list[str] = []
    for leg in ("build", "target", "target-log"):
        rungs = default_ladder(
            mesh,
            concentration_M=concentration_M,
            bias_V=bias_V,
            surface_charge_C_m2=charge_C_m2,
            solid_permittivities=MEMBRANE_PERMITTIVITY,
            wall_distance_nm=_distance(mesh),
            corrections_at="build" if leg == "build" else "target",
        )
        if leg == "target-log":
            rungs = _on_log_branch(rungs)
        record = _blank(pore, concentration_M, bias_V, leg)
        current.clear()
        try:
            result = run_ladder(rungs, on_rung=lambda _index, rung: current.append(rung.name))
        except NanopnpError as error:
            record["failed_rung"] = current[-1] if current else None
            record["error"] = f"{type(error).__name__}: {error}"
        else:
            quantities = qoi.extract(result.solution, AXISYMMETRIC, _indicator(mesh), bias_V=bias_V)
            summary = quantities.summary()
            record.update(
                converged=True,
                rungs=_rung_rows([rung.summary() for rung in result.rungs]),
                iterations=result.iterations,
                seconds=result.seconds,
                minimum_damping=result.minimum_damping_used,
                unknowns=result.solution.space.ndof,
                quantities={name: summary[name] for name in QUANTITIES},
                route_agreement=(
                    None
                    if quantities.agreement is None
                    else quantities.agreement.relative_difference
                ),
            )
        converged[leg] = bool(record["converged"])
        _write(record, tmp_path)
    assert converged["target"], f"{pore} at {concentration_M} M, {bias_V:+} V: {converged}"


@pytest.fixture(scope="module")
def prepared(tmp_path_factory: pytest.TempPathFactory) -> Path:
    example = copy_example(
        REPOSITORY / "examples" / "07-pdb-to-charged-run",
        tmp_path_factory.mktemp("examples"),
        repository=REPOSITORY,
    )
    run_tagged(example, "run", only=("../06-pdb-to-mesh/prepare.py",))
    return example


@pytest.mark.parametrize("corner", CORNERS, ids=lambda corner: f"{corner}")
def test_num18_the_trial_path_converges_on_the_protein_pore_where_the_ladder_does(
    corner: tuple[float, float],
    prepared: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    concentration_M, bias_V = corner
    case = Case.load(prepared / "2wcd.case.yaml").with_(
        {"electrolyte.concentration_M": concentration_M, "boundary_conditions.bias_V": bias_V}
    )
    converged: dict[str, bool] = {}
    for leg in ("build", "target"):
        if leg == "target":
            monkeypatch.setattr(
                "nanopnp.solve.state.default_ladder",
                partial(default_ladder, corrections_at="target"),
            )
        record = _blank("2wcd", concentration_M, bias_V, leg)
        caplog.clear()
        # Each leg its own store and workspace: the structure stage refuses a used workspace.
        session = Session(
            Store(tmp_path / leg / "store"), workspace=tmp_path / leg / "work", write=False
        )
        try:
            with caplog.at_level(logging.ERROR, logger="nanopnp.solve.continuation"):
                solved = session.run(case, upto="solve")
        except NanopnpError as error:
            failures = [entry for entry in caplog.records if str(entry.msg).startswith(FAILED_RUNG)]
            record["failed_rung"] = failures[-1].args[0] if failures else None  # type: ignore[index]
            record["error"] = f"{type(error).__name__}: {error}"
        else:
            ladder = solved.artefacts["solve"].summary
            record.update(
                converged=True,
                rungs=_rung_rows(ladder["rungs"]),  # type: ignore[arg-type]
                iterations=ladder["iterations"],
                seconds=ladder["seconds"],
                minimum_damping=ladder["minimum_damping_used"],
                unknowns=None,
                elements=ladder["mesh"]["elements"],  # type: ignore[index]
            )
            # The climb has returned; a refusal of the quantities is recorded beside it.
            try:
                quantities = session.run(case).quantities
            except NanopnpError as error:
                record["error"] = f"{type(error).__name__}: {error}"
            else:
                agreement = quantities.get("route_agreement")
                record.update(
                    quantities={name: quantities.get(name) for name in QUANTITIES},
                    route_agreement=(
                        agreement.get("relative_difference")
                        if isinstance(agreement, dict)
                        else None
                    ),
                )
        converged[leg] = bool(record["converged"])
        _write(record, tmp_path)
    if converged["build"]:
        assert converged["target"], f"2wcd at {concentration_M} M, {bias_V:+} V: {converged}"
