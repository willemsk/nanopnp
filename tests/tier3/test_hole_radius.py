"""VER-163 (d): our probe's radius of 2WCD beside HOLE's, where HOLE is installed."""

from __future__ import annotations

import logging
from pathlib import Path

import numpy as np
import pytest

from nanopnp import Case, Session
from nanopnp.density.radii import KERNEL_RADII, resolve_radii
from nanopnp.geometry.probe import probe_radius_profile
from nanopnp.io.store import Store
from nanopnp.structure.ensemble import PAYLOAD_NAME, AlignedEnsemble
from nanopnp_dev.hole import PROGRAM_VARIABLE, SAMPLE_NM, mean_radius, program
from tests import REPOSITORY
from tests.conftest import Prepared2WCD

logger = logging.getLogger(__name__)

CASE = REPOSITORY / "examples" / "06-pdb-to-mesh" / "2wcd.case.yaml"


def test_ver163_fr08_holes_sphere_is_no_smaller_than_ours_on_the_axis(
    prepared_2wcd: Prepared2WCD, tmp_path: Path
) -> None:
    # HOLE may move its sphere off the axis and our probe may not, so a smaller one of HOLE's says
    # that the two read other atoms, other radii or another axis.
    hole = program()
    if hole is None:
        pytest.skip(f"HOLE is not installed, and ${PROGRAM_VARIABLE} names no program")
    case = Case.load(CASE).with_({"structure.source.path": str(prepared_2wcd.path)})
    result = Session(Store(tmp_path / "store"), write=False).run(case, upto="structure")
    atoms = AlignedEnsemble.read(result.artefacts["structure"].payload[PAYLOAD_NAME])
    radii_nm = resolve_radii(
        KERNEL_RADII["gaussian_vdw"],
        resname=atoms.resname,
        atom=atoms.name,
        chain=atoms.chain,
        resid=atoms.resid,
        icode=atoms.icode,
    ).radii_nm
    low, high = float(atoms.positions_nm[..., 2].min()), float(atoms.positions_nm[..., 2].max())
    z_nm = SAMPLE_NM * np.arange(np.ceil(low / SAMPLE_NM), np.floor(high / SAMPLE_NM) + 1)
    ours = probe_radius_profile(atoms.positions_nm, radii_nm, z_nm)
    narrow = int(np.argmin(ours))
    theirs, starts = mean_radius(atoms.positions_nm, radii_nm, z_nm, float(z_nm[narrow]), hole)
    above = theirs - ours
    found = int(np.argmin(theirs))
    logger.info(
        "HOLE's radius less ours: %.5f to %.5f nm over z = %.2f to %.2f nm, started at %s; "
        "constriction %.4f nm at %.2f nm, ours %.4f nm at %.2f nm",
        above.min(),
        above.max(),
        z_nm[0],
        z_nm[-1],
        starts,
        theirs[found],
        z_nm[found],
        ours[narrow],
        z_nm[narrow],
    )
    assert above.min() >= -0.001
    assert abs(theirs[found] - ours[narrow]) <= 0.05
