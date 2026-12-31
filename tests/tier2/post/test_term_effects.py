"""NUM-04 (§8.2.37 AM2): PHY-07's density continuity moving a compared quantity by 10⁻³."""

from __future__ import annotations

import contextlib
import json
import logging
import math
import shutil
from pathlib import Path

import pytest

from nanopnp import Case, Session
from nanopnp.cli import main
from nanopnp.io.store import Store
from nanopnp.mesh.ingest import deployed_mesh
from nanopnp.numerics.measures import AXISYMMETRIC
from nanopnp.physics.interface import ModelSolution
from nanopnp.post.indicator import axial_indicator
from nanopnp.post.qoi import cis_referenced_bias, extract
from nanopnp.post.stage import membrane_band
from nanopnp.validation.runs import ReopenedRun, reopen
from nanopnp_dev.terms import switched
from tests import REPOSITORY
from tests.tier2.mesh.test_axis_weight_order import _in_pore, _numbers

pytestmark = pytest.mark.slow

logger = logging.getLogger(__name__)

CASES = REPOSITORY / "docs" / "validation" / "cases"
FROZEN = tuple(sorted(path.name for path in CASES.glob("clya-*.case.yaml")))
EXAMPLE_02 = REPOSITORY / "examples" / "02-charged-pore" / "epnpns.case.yaml"

# RUL-7.09-3: a change this large in any compared quantity keeps REV-223 open.
MOVE = 1.0e-3


def _reference_mesh(path: Path) -> None:
    root_logger = logging.getLogger()
    handlers, level = list(root_logger.handlers), root_logger.level
    try:
        assert main(["mesh", "reference", "--out", str(path)]) == 0
    finally:
        for handler in list(root_logger.handlers):
            root_logger.removeHandler(handler)
        for handler in handlers:
            root_logger.addHandler(handler)
        root_logger.setLevel(level)


def _laid_out(name: str, root: Path) -> Path:
    # The frozen cases read the mesh at ../../sweeps/clya-reference.msh beside themselves.
    if name == EXAMPLE_02.name:
        folder = root / "example"
        shutil.copytree(EXAMPLE_02.parent, folder)
        return folder / name
    folder = root / "validation" / "cases"
    folder.mkdir(parents=True)
    shutil.copyfile(CASES / name, folder / name)
    (root / "sweeps").mkdir()
    _reference_mesh(root / "sweeps" / "clya-reference.msh")
    return folder / name


def _quantities(run: ReopenedRun, solution: ModelSolution, *, clya: bool) -> dict[str, float]:
    resolved = run.resolved
    order = int(resolved.model_options.get("order", AXISYMMETRIC.element_order))
    lower, upper = membrane_band(deployed_mesh(resolved, run.mesh).data)
    mesh = solution.space.mesh
    found = extract(
        solution,
        AXISYMMETRIC.at_order(order),
        axial_indicator(mesh, lower_nm=lower, upper_nm=upper, order=order),
        bias_V=cis_referenced_bias(resolved.bias_V, resolved.ground),
    )
    numbers = _numbers(found.summary())
    # VAL-17's in-pore averages are bounded by the ClyA profile's wall.
    if clya:
        in_pore = _in_pore(solution, run.scales)
        numbers.update({f"in_pore.{key}": value for key, value in in_pore.items()})
    return numbers


@pytest.mark.parametrize("name", [*FROZEN, EXAMPLE_02.name])
def test_num04_the_density_continuity_moves_no_compared_quantity_by_the_bound(
    name: str, tmp_path: Path
) -> None:
    path = _laid_out(name, tmp_path)
    store = Store(tmp_path / "store")
    with contextlib.chdir(path.parent):
        result = Session(store).run(Case.load(path))
        assert not result.manifest.deviations, result.manifest.deviations
        run = reopen(result.directory, store=store)
        assert run.solution.model.provenance["switches"]["density_continuity"] is True
        on = _quantities(run, run.solution, clya=name in FROZEN)
        solution = switched(run, density_continuity=False)
        assert solution.newton is not None and solution.newton.converged
        assert solution.model.provenance["switches"]["density_continuity"] is False
        off = _quantities(run, solution, clya=name in FROZEN)
    table = {}
    for key in sorted(off.keys() & on.keys()):
        a, b = off[key], on[key]
        relative = (b - a) / abs(a) if a else math.nan
        table[key] = {"off": a, "on": b, "relative": relative}
        logger.info(
            "AM2 %s %s: off %.9e, on %.9e, relative change %.3e%s",
            name,
            key,
            a,
            b,
            relative,
            "  MOVES" if abs(relative) >= MOVE else "",
        )
    record = tmp_path / f"am2-{name}.json"
    record.write_text(json.dumps(table, indent=1), "utf-8")
    logger.info("AM2 %s: every number is in %s", name, record)
    moved = sorted(key for key, row in table.items() if abs(row["relative"]) >= MOVE)
    assert not moved, f"{name}: {moved} change by {MOVE:g} or more; REV-223 reopens"
