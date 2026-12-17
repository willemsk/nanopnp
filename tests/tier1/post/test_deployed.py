"""VER-60: the deployed charge, its element means and chi keep what the solve assembles."""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pytest

from nanopnp import Case, Session
from nanopnp.core.constants import ELEMENTARY_CHARGE
from nanopnp.io.store import Store
from nanopnp.pipeline.run import open_run
from nanopnp.post.deployed import (
    DeployedCoefficient,
    ElementMeans,
    deployed_coefficient,
    element_means,
)

DELTA_AND_SHELL = "{dielectric_transition_nm: 0.2, exclusion_offset_nm: 0.3}"


@pytest.fixture(scope="module")
def charged_run(tmp_path_factory: pytest.TempPathFactory, charged_tube) -> Path:
    work = tmp_path_factory.mktemp("deployed-charge")
    case = charged_tube.write(work / "case", charge_block=DELTA_AND_SHELL)
    return Session(Store(work / "store")).run(Case.load(case), upto="charge").directory


@pytest.fixture(scope="module")
def deployed(charged_run: Path) -> DeployedCoefficient:
    run = open_run(charged_run)
    return deployed_coefficient(
        run.resolved, run.artefacts.get("mesh"), run.artefacts.get("charge"), "charge"
    )


def _volumes_m3(vertices_nm: np.ndarray, triangles: np.ndarray) -> np.ndarray:
    # Each straight triangle's volume of revolution, 2 pi times its area times its mean r: a route
    # of its own, not the quadrature the means were taken with.
    corners = vertices_nm[triangles]
    edge_a, edge_b = corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0]
    area = 0.5 * np.abs(edge_a[:, 0] * edge_b[:, 1] - edge_a[:, 1] * edge_b[:, 0])
    return np.asarray(2.0 * math.pi * area * corners[:, :, 0].mean(axis=1) * 1e-27)


def _conservation(run: Path) -> dict[str, object]:
    record = json.loads((run / "run.json").read_text(encoding="utf-8"))
    entry = record["artefacts"]["charge"]
    artefact = Store(Path(record["store"])).get(entry["schema"], entry["hash"])
    assert artefact is not None
    return dict(artefact.summary["charge"]["conservation"])


def test_ver60_the_deployed_rho_integrates_to_the_record_s_q_mesh(
    charged_run: Path, deployed: DeployedCoefficient
) -> None:
    # A coefficient other than the one the solve assembles integrates to another charge.
    integral_C = (
        2.0
        * math.pi
        * 1e-27
        * deployed.measures.integrate(deployed.coefficient, deployed.mesh, what="the picture")
    )
    conservation = _conservation(charged_run)
    assert integral_C / ELEMENTARY_CHARGE == pytest.approx(conservation["q_mesh_e"], rel=1e-12)
    assert integral_C / ELEMENTARY_CHARGE == pytest.approx(
        conservation["q_net_e"],
        rel=conservation["consumer"]["tolerance"],  # type: ignore[index]
    )


def test_ver60_the_element_means_sum_to_q_mesh_and_read_back_whole(
    charged_run: Path, deployed: DeployedCoefficient, tmp_path: Path
) -> None:
    # A mean weighted otherwise than the measure, or a file that drops a key, shows a charge the
    # solve did not assemble.
    means = element_means(deployed)
    assert len(means.values) == len(means.triangles) == len(means.material)
    volumes = _volumes_m3(means.vertices_nm, means.triangles)
    mesh_e = float(np.dot(means.values, volumes)) / ELEMENTARY_CHARGE
    assert mesh_e == pytest.approx(_conservation(charged_run)["q_mesh_e"], rel=1e-12)
    assert means.largest == float(np.abs(means.values).max())

    read = ElementMeans.read(means.write(tmp_path / "charge.elements.npz"))
    for key in ("vertices_nm", "triangles", "values", "material"):
        np.testing.assert_array_equal(getattr(read, key), getattr(means, key))
    assert (read.materials, read.name, read.units) == (means.materials, means.name, means.units)
    assert not (tmp_path / "charge.elements.partial.npz").exists()


def test_ver60_the_deployed_chi_s_mean_over_protein_is_the_record_s(charged_run: Path) -> None:
    # A chi other than the one the solve derives, or one taken over the wrong material, has
    # another mean over the protein.
    import ngsolve as ngs

    run = open_run(charged_run)
    chi = deployed_coefficient(
        run.resolved, run.artefacts.get("mesh"), run.artefacts.get("charge"), "chi"
    )
    assert chi.units == "1"
    protein = chi.mesh.Materials("protein")
    mean = chi.measures.integrate(
        chi.coefficient, chi.mesh, definedon=protein, what="chi over protein"
    ) / chi.measures.integrate(ngs.CF(1.0), chi.mesh, definedon=protein)
    record = json.loads((charged_run / "run.json").read_text(encoding="utf-8"))
    entry = record["artefacts"]["charge"]
    artefact = Store(Path(record["store"])).get(entry["schema"], entry["hash"])
    assert artefact is not None
    recorded = {
        means["material"]: means["mean"] for means in artefact.summary["eps_r"]["material_means"]
    }
    assert mean == pytest.approx(recorded["protein"], rel=1e-12)
    assert 0.0 < recorded["protein"] < 1.0
