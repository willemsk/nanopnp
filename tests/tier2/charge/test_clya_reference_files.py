"""VER-157 — the committed charge file and the pore's region, on the case that VAL-16 gates."""

from __future__ import annotations

import logging
from collections.abc import Callable
from pathlib import Path

import ngsolve as ngs
import numpy as np
import pytest
from scipy.special import erfc

from nanopnp import Session
from nanopnp.charge.fields import (
    CONSERVATION_TOL,
    PLANE_SMOOTHING_NM,
    ChargeField,
    default_planes,
    load_field,
)
from nanopnp.core.constants import ELEMENTARY_CHARGE
from nanopnp.io.store import Store
from nanopnp.mesh.adapter import from_ngsolve
from nanopnp.pipeline.case import resolve
from nanopnp.post.deployed import DeployedCoefficient, deployed_coefficient
from nanopnp.post.pore import PoreQuadrature, pore_quadrature
from nanopnp_dev.reference_files import CHARGE_FILE, PORE_FILE, WALL_FILE, check_case
from nanopnp_dev.reference_index import FOLDER, read

logger = logging.getLogger(__name__)

NET_CHARGE_E = -72.0
PLANES = 12


@pytest.fixture(scope="module")
def deployed(tmp_path_factory: pytest.TempPathFactory) -> DeployedCoefficient:
    # The reference's outline and the committed file, whose case takes no frame.
    case = check_case(Path("no-frames.pqr"), FOLDER / CHARGE_FILE)
    root = tmp_path_factory.mktemp("clya")
    result = Session(Store(root / "store"), workspace=root / "work").run(case, upto="charge")
    resolved = resolve(case, base=case.source.base)
    return deployed_coefficient(resolved, result.artefacts["mesh"], None, "charge")


@pytest.fixture(scope="module")
def pore(deployed: DeployedCoefficient) -> PoreQuadrature:
    return pore_quadrature(from_ngsolve(deployed.mesh))


@pytest.fixture(scope="module")
def field() -> ChargeField:
    return load_field(FOLDER / CHARGE_FILE)


@pytest.fixture(scope="module")
def on_mesh_e(deployed: DeployedCoefficient) -> Callable[[object], float]:
    def integral(weight: object) -> float:
        density = deployed.coefficient * weight * 2.0 * ngs.pi * ngs.x
        return float(ngs.Integrate(density, deployed.mesh, order=8)) * 1e-27 / ELEMENTARY_CHARGE

    return integral


def test_ver157_the_pore_is_the_references_to_a_thousandth(pore: PoreQuadrature) -> None:
    # A region that takes in the fluid beside the pore's outer face, or stops short of a mouth,
    # still gives plausible averages.
    volume = float(read(PORE_FILE).values["volume_nm3"][0])
    assert volume == pytest.approx(384.0264, abs=5e-5)
    logger.info("VER-157 the pore: %.4f nm3 against %.4f", pore.volume_nm3, volume)
    assert pore.volume_nm3 == pytest.approx(volume, rel=1e-3)


def test_ver157_the_walls_layer_is_the_references(pore: PoreQuadrature) -> None:
    layer = float(read(WALL_FILE).values["volume_nm3"][0])
    assert layer == pytest.approx(129.5239, abs=5e-5)
    logger.info("VER-157 the wall's layer: %.4f nm3 against %.4f", pore.layer_nm3, layer)
    assert pore.layer_nm3 == pytest.approx(layer, rel=5e-3)


def test_ver157_the_mesh_holds_the_frames_net_charge(
    on_mesh_e: Callable[[object], float],
) -> None:
    held = on_mesh_e(1.0)
    logger.info("VER-157 the charge on the mesh: %.6f e", held)
    assert held == pytest.approx(NET_CHARGE_E, rel=CONSERVATION_TOL)


def test_ver157_the_charge_below_each_height_is_the_files(
    field: ChargeField, on_mesh_e: Callable[[object], float]
) -> None:
    # The map placed at another height, or turned end for end, keeps its whole charge.
    planes = default_planes(field)
    assert len(planes) == PLANES
    z_nm = field.grid.z_nm
    found, held = [], []
    for plane in planes:
        found.append(on_mesh_e(0.5 * (1.0 - ngs.erf((ngs.y - plane) / PLANE_SMOOTHING_NM))))
        below = 0.5 * erfc((z_nm - plane) / PLANE_SMOOTHING_NM)
        held.append(field.grid.integral(z_weight=below) / ELEMENTARY_CHARGE)
    assert np.ptp(held) > 0.9 * abs(NET_CHARGE_E)
    worst = float(np.max(np.abs(np.subtract(found, held)))) / abs(NET_CHARGE_E)
    logger.info("VER-157 the worst height: %.2e of the whole charge", worst)
    assert worst < CONSERVATION_TOL
