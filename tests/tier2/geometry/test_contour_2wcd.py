"""VER-51, VER-161: the vendored 2WCD through stage 4, and its outline drawn by a spline."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from shapely.geometry import LinearRing, Point

from nanopnp import Case, Session
from nanopnp.geometry.contour import (
    PAYLOAD_NAME,
    assemble_region,
    close_and_open,
    exterior,
    extract_loops,
    resample,
    taubin,
)
from nanopnp.geometry.profile import PIPELINE_SOURCE, load_profile, min_feature_size
from nanopnp.io.store import Store
from nanopnp.symmetry.reduce import PAYLOAD_NAME as REDUCED_PAYLOAD
from nanopnp.symmetry.reduce import ReducedMap

pytestmark = pytest.mark.nightly

if TYPE_CHECKING:
    from conftest import Prepared2WCD, Seed2WCD

logger = logging.getLogger(__name__)


def _case(
    tmp_path: Path, pdb: Path, *, contour: str = "", mesh: str = "", centre_z_nm: float = 0.0
) -> Path:
    path = tmp_path / "2wcd.case.yaml"
    path.write_text(
        "schema: nanopnp/case/v0.10\n"
        "name: 2wcd-contour\n"
        "structure:\n"
        f"  source: {{path: {pdb}}}\n"
        "  symmetry: {point_group: C12}\n"
        f"geometry: {{density: {{atoms: as_loaded}}, contour: {{{contour}}}, "
        f"membrane: {{centre_z_nm: {centre_z_nm}}}}}\n"
        "electrolyte:\n"
        "  species: [{name: Na+, z: +1}, {name: Cl-, z: -1}]\n"
        "  concentration_M: 0.15\n"
        "  parameters: willems2020_nacl\n"
        "boundary_conditions: {bias_V: 0.1}\n"
        "physics: {model: epnp-ns, solid_permittivities: {protein: 20.0, membrane: 3.2}}\n"
        f"numerics: {{mesh: {{{mesh}}}}}\n",
        encoding="utf-8",
    )
    return path


def test_ver51_2wcd_contour(
    prepared_2wcd: Prepared2WCD, seeded_2wcd: Seed2WCD, tmp_path: Path
) -> None:
    result = Session(Store(seeded_2wcd(tmp_path / "store")), write=False).run(
        Case.load(_case(tmp_path, prepared_2wcd.path)), upto="contour"
    )
    assert all(record.cached for record in result.stages if record.name != "case")
    seconds = {record.name: round(record.seconds, 2) for record in result.stages}
    logger.info("2WCD stage times: %s s", seconds)
    artefact = result.artefacts["contour"]
    summary = artefact.summary
    profile = load_profile(artefact.payload[PAYLOAD_NAME])
    assert profile.provenance.source == PIPELINE_SOURCE
    assert profile.is_clockwise
    assert profile.provenance.sha256 == summary["reduced_payload_digest"]
    assert min_feature_size(profile.as_array()) > 2 * 0.05

    conditioning = summary["conditioning"]
    band = summary["band"]
    logger.info(
        "2WCD contour: %d vertices, spacing %.4f nm, feature size %.4f nm, area %.4f nm^2",
        summary["vertex_count"],
        summary["min_vertex_spacing_nm"],
        summary["min_feature_size_nm"],
        -float(summary["signed_area_nm2"]),  # type: ignore[arg-type]
    )
    logger.info("2WCD conditioning steps: %s", conditioning["steps"])  # type: ignore[index]
    logger.info(
        "2WCD holes filled: %s; spacing step removed %s vertices; lumen change %s",
        summary["holes_filled"],
        conditioning["spacing_removed"],  # type: ignore[index]
        conditioning["lumen_change"],  # type: ignore[index]
    )
    logger.info(
        "2WCD band: r_c - R_p from %+.4f nm at z = %.2f to %+.4f nm at z = %.2f; constriction %s",
        band["low"]["value_nm"],  # type: ignore[index]
        band["low"]["z_nm"],  # type: ignore[index]
        band["high"]["value_nm"],  # type: ignore[index]
        band["high"]["z_nm"],  # type: ignore[index]
        summary["constriction"],
    )
    low, high = profile.extent_z_nm
    assert low < float(summary["constriction"]["z_nm"]) < high  # type: ignore[index, arg-type]
    assert artefact.inputs == {
        "structure": result.artefacts["structure"].hash,
        "symmetry": result.artefacts["symmetry"].hash,
    }
    assert pytest.approx(0.05) == summary["h_c_nm"]


def test_ver161_2wcds_spline_outline_keeps_its_wall_and_meshes_at_each_wall_size(
    prepared_2wcd: Prepared2WCD, seeded_2wcd: Seed2WCD, tmp_path: Path
) -> None:
    # The samples are as long as each other, and netgen missed the wall size on each edge alike.
    store = Store(seeded_2wcd(tmp_path / "store"))
    for wall_h_nm in (0.05, 0.045, 0.04, 0.035, 0.0272, 0.0225):
        case = _case(
            tmp_path,
            prepared_2wcd.path,
            contour="spline: true",
            mesh=f"wall_h_nm: {wall_h_nm}",
            centre_z_nm=seeded_2wcd.centre_z_nm,
        )
        made = Session(store, write=False).run(Case.load(case), upto="mesh").artefacts
        sizing = made["mesh"].summary["sizing"]
        logger.info(
            "2WCD spline at %.4f nm: %s elements, %s, rule %s",
            wall_h_nm,
            made["mesh"].summary["elements"],
            sizing["wall_statistics"],  # type: ignore[index]
            sizing.get("even_wall"),  # type: ignore[union-attr]
        )
        assert sizing["wall_statistics"]["mean_ratio"] <= 1.15  # type: ignore[index]

    summary = made["contour"].summary
    assert summary["min_feature_size_nm"] > 2 * 0.05
    outline = load_profile(made["contour"].payload[PAYLOAD_NAME]).as_array()
    reduced = ReducedMap.read(made["symmetry"].payload[REDUCED_PAYLOAD])
    body, _ = close_and_open(
        assemble_region(extract_loops(reduced.mean, reduced.r_nm, reduced.z_nm, 0.25)), 2 * 0.05
    )
    smoothed = LinearRing(taubin(resample(exterior(body), 0.05 / 2)))
    off = max(smoothed.distance(Point(vertex)) for vertex in outline)
    logger.info(
        "2WCD spline: %d vertices, feature size %.4f nm, %.5f nm off the smoothed points",
        len(outline),
        summary["min_feature_size_nm"],
        off,
    )
    assert off < 0.002
