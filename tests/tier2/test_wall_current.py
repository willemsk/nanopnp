"""VER-97: the current each ion shows entering the pore's wall falls as its mesh is refined."""

from __future__ import annotations

import logging
from pathlib import Path

import pytest

from nanopnp import Case, Session, Store
from nanopnp.post.export import wall_current_shares

REPOSITORY = Path(__file__).resolve().parents[2]

CASE = REPOSITORY / "examples" / "02-charged-pore" / "epnpns.case.yaml"

SHIPPED_WALL_H_NM = 0.35

REFINED_WALL_H_NM = 0.1

# VER-97's mark: measured at the plan as falls of 4.3 for sodium and 2.9 for chloride.
LEAST_FALL = 2.0

logger = logging.getLogger(__name__)


def _shares(store: Store, wall_h_nm: float) -> dict[str, float]:
    case = Case.load(CASE).with_({"numerics.mesh.wall_h_nm": wall_h_nm})
    result = Session(store, write=False).run(case)
    wall = result.fields.wall_current_A
    assert wall is not None
    currents = result.quantities["currents_A"]
    assert isinstance(currents, dict)
    return wall_current_shares(wall, currents)


@pytest.mark.ci
def test_ver97_each_ions_current_into_the_wall_falls_with_the_walls_mesh(
    tmp_path: Path,
) -> None:
    # A flux missing a term the residual assembles, or the integral of another boundary's
    # current, keeps its share as the wall's mesh is refined.
    store = Store(tmp_path / "store")
    shipped = _shares(store, SHIPPED_WALL_H_NM)
    refined = _shares(store, REFINED_WALL_H_NM)
    logger.info(
        "wall current shares: %s at %s nm, %s at %s nm",
        shipped,
        SHIPPED_WALL_H_NM,
        refined,
        REFINED_WALL_H_NM,
    )
    assert shipped.keys() == refined.keys() == {"Na+", "Cl-"}
    for species in shipped:
        assert shipped[species] > 0.0 and refined[species] > 0.0, species
        assert shipped[species] >= LEAST_FALL * refined[species], (
            species,
            shipped[species],
            refined[species],
        )
