"""VER-49 and VER-50 on the vendored 2WCD through stages 1 to 3; its polar hydrogens to stage 4."""

from __future__ import annotations

import json
import logging
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np
import pytest

from nanopnp import Case, Session
from nanopnp.density.map import PAYLOAD_NAME as DENSITY_PAYLOAD
from nanopnp.density.map import DensityMap
from nanopnp.geometry.contour import PAYLOAD_NAME as CONTOUR_PAYLOAD
from nanopnp.geometry.profile import load_profile
from nanopnp.geometry.region import distance_to_loop
from nanopnp.io.store import Store
from nanopnp.structure.ensemble import PAYLOAD_NAME as ENSEMBLE_PAYLOAD
from nanopnp.structure.ensemble import AlignedEnsemble
from nanopnp.symmetry.annular import annular_weights
from nanopnp.symmetry.reduce import PAYLOAD_NAME as REDUCED_PAYLOAD
from nanopnp.symmetry.reduce import ReducedMap

pytestmark = pytest.mark.nightly

if TYPE_CHECKING:
    from conftest import Prepared2WCD

logger = logging.getLogger(__name__)


def _case(tmp_path: Path, pdb: Path) -> Path:
    path = tmp_path / "2wcd.case.yaml"
    path.write_text(
        "schema: nanopnp/case/v0.10\n"
        "name: 2wcd-density\n"
        "structure:\n"
        f"  source: {{path: {pdb}}}\n"
        "  symmetry: {point_group: C12}\n"
        "geometry: {density: {atoms: as_loaded}}\n"
        "electrolyte:\n"
        "  species: [{name: Na+, z: +1}, {name: Cl-, z: -1}]\n"
        "  concentration_M: 0.15\n"
        "  parameters: willems2020_nacl\n"
        "boundary_conditions: {bias_V: 0.1}\n"
        "physics: {model: epnp-ns, solid_permittivities: {membrane: 3.2}}\n",
        encoding="utf-8",
    )
    return path


def test_ver49_ver50_2wcd_to_stage_three(
    prepared_2wcd: Prepared2WCD, seeded_2wcd: Callable[[Path], Path], tmp_path: Path
) -> None:
    result = Session(Store(seeded_2wcd(tmp_path / "store")), write=False).run(
        Case.load(_case(tmp_path, prepared_2wcd.path)), upto="symmetry"
    )
    seconds = {record.name: record.seconds for record in result.stages}
    logger.info("2WCD stage times: %s s", {name: round(s, 2) for name, s in seconds.items()})
    density_artefact = result.artefacts["density"]
    summary = density_artefact.summary
    assert summary["atoms"]["total"] == 26844  # type: ignore[index]
    assert summary["hydrogens"] == 0
    density = DensityMap.read(density_artefact.payload[DENSITY_PAYLOAD])
    reduced = ReducedMap.read(result.artefacts["symmetry"].payload[REDUCED_PAYLOAD])
    logger.info(
        "2WCD grid %s (z, y, x) at %.3f nm; reduction maxima %s",
        density.grid.shape,
        density.grid.spacing_nm,
        result.artefacts["symmetry"].summary["maximum"],
    )

    values = density.values.astype(np.float64)
    assert np.all(np.isfinite(values))
    assert values.min() >= 0.0
    assert values.max() <= 1.0

    weights = annular_weights(density.grid.half_width, density.grid.spacing_nm)
    binned = reduced.mean @ weights.areas_nm2
    direct = values.sum(axis=(1, 2)) * density.grid.spacing_nm**2
    occupied = direct > 0.0
    relative = np.abs(binned[occupied] - direct[occupied]) / direct[occupied]
    logger.info("conservation: worst relative slice error %.3g", float(relative.max()))
    assert relative.max() <= 1e-9

    excess = float(np.max(reduced.cn_variance - reduced.raw_variance))
    logger.info("Cn variance above the raw variance by at most %.3g", excess)
    assert excess <= 1e-4

    ensemble = AlignedEnsemble.read(result.artefacts["structure"].payload[ENSEMBLE_PAYLOAD])
    ca = ensemble.positions_nm[0][ensemble.name == "CA"].astype(np.float64)
    low, high = float(ca[:, 2].min()), float(ca[:, 2].max())
    margin = 0.1 * (high - low)
    central = (reduced.z_nm >= low + margin) & (reduced.z_nm <= high - margin)
    axis = reduced.mean[central, 0]
    logger.info(
        "axis mean over z in [%.2f, %.2f] nm: at most %.3g",
        low + margin,
        high - margin,
        float(axis.max()),
    )
    assert axis.max() < 0.25


_BUDGET_SCRIPT = """
import json, resource, sys
from nanopnp import Case, Session
from nanopnp.io.store import Store
result = Session(Store(sys.argv[2]), write=False).run(Case.load(sys.argv[1]), upto="symmetry")
print(json.dumps({
    "seconds": {record.name: record.seconds for record in result.stages},
    "peak_rss_GB": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6,
    "shape": result.artefacts["density"].summary["grid"]["shape_zyx"],
}))
"""


_CONTOUR_CASE = """\
schema: nanopnp/case/v0.10
name: 2wcd-polar-{atoms}-{tag}
structure:
  source: {{path: {pdb}}}
  symmetry: {{point_group: C12}}
geometry: {{density: {{grid_spacing_nm: {spacing}, atoms: {atoms}}}}}
{charge}electrolyte:
  species: [{{name: Na+, z: +1}}, {{name: Cl-, z: -1}}]
  concentration_M: 0.15
  parameters: willems2020_nacl
boundary_conditions: {{bias_V: 0.05, ground: cis}}
physics: {{model: epnp-ns, solid_permittivities: {{protein: 20.0, membrane: 3.2}}}}
"""

# Example 07's charge block, its defaults spelled out.
_CHARGE = "charge: {ph: 7.5, forcefield: CHARMM, titration: propka}\n"

POLAR_SPACINGS_NM = (0.05, 0.025)

# D9's mark: the default simplification tolerance, the contour's own resolution.
POLAR_MARK_NM = 0.02


def _profile_distance_nm(first: np.ndarray, second: np.ndarray) -> float:
    return max(
        float(distance_to_loop(first, second).max()),
        float(distance_to_loop(second, first).max()),
    )


@pytest.mark.slow
def test_ver49_aliased_polar_hydrogens_move_the_2wcd_profile_within_the_simplify_tolerance(
    prepared_2wcd: Prepared2WCD,
    seeded_protonated_2wcd: Callable[[Path], Path],
    tmp_path: Path,
) -> None:
    store = Store(seeded_protonated_2wcd(tmp_path / "store"))
    profiles: dict[tuple[str, float], np.ndarray] = {}
    for atoms in ("protonated", "as_loaded"):
        for spacing in POLAR_SPACINGS_NM:
            tag = f"{spacing:.3f}".replace(".", "p")
            case = tmp_path / f"{atoms}-{tag}.case.yaml"
            case.write_text(
                _CONTOUR_CASE.format(
                    pdb=prepared_2wcd.path,
                    spacing=spacing,
                    atoms=atoms,
                    tag=tag,
                    charge=_CHARGE if atoms == "protonated" else "",
                ),
                encoding="utf-8",
            )
            result = Session(store, write=False).run(Case.load(case), upto="contour")
            contour = result.artefacts["contour"]
            profiles[atoms, spacing] = load_profile(contour.payload[CONTOUR_PAYLOAD]).as_array()
            logger.info(
                "2WCD %s at %.3f nm: %d vertices, hydrogens %s; stage times %s s",
                atoms,
                spacing,
                contour.summary["vertex_count"],
                result.artefacts["density"].summary["hydrogens"],
                {record.name: round(record.seconds, 1) for record in result.stages},
            )

    coarse, fine = POLAR_SPACINGS_NM
    protonated = _profile_distance_nm(profiles["protonated", coarse], profiles["protonated", fine])
    as_loaded = _profile_distance_nm(profiles["as_loaded", coarse], profiles["as_loaded", fine])
    logger.info(
        "2WCD profile moved from %.3f to %.3f nm: protonated %.4f nm, as loaded %.4f nm, "
        "excess %.4f nm against %.3f nm",
        coarse,
        fine,
        protonated,
        as_loaded,
        protonated - as_loaded,
        POLAR_MARK_NM,
    )
    assert protonated - as_loaded <= POLAR_MARK_NM


@pytest.mark.slow
@pytest.mark.skipif(sys.platform == "win32", reason="ru_maxrss is POSIX")
def test_ver49_2wcd_budget(prepared_2wcd: Prepared2WCD, tmp_path: Path) -> None:
    completed = subprocess.run(
        [
            sys.executable,
            "-c",
            _BUDGET_SCRIPT,
            str(_case(tmp_path, prepared_2wcd.path)),
            str(tmp_path / "store"),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    measured = json.loads(completed.stdout.splitlines()[-1])
    logger.info(
        "2WCD budget: density %.1f s, symmetry %.1f s, peak RSS %.2f GB, grid %s (z, y, x)",
        measured["seconds"]["density"],
        measured["seconds"]["symmetry"],
        measured["peak_rss_GB"],
        measured["shape"],
    )
