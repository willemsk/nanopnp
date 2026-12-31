"""VAL-16 and VER-157 at Tier 3: the committed charge file against the 50 frames it holds."""

from __future__ import annotations

import logging
from pathlib import Path

import pytest

from nanopnp.core.paths import REFERENCE_DATA_VARIABLE, reference_file
from nanopnp_dev.paper import FRAMES
from nanopnp_dev.reference_files import CHARGE_FILE, measure
from nanopnp_dev.reference_index import FOLDER

logger = logging.getLogger(__name__)

ARCHIVED = [reference_file(name) for name in FRAMES]

pytestmark = pytest.mark.skipif(
    any(path is None for path in ARCHIVED),
    reason=f"prod5_protein_aligned_100ps_50..99.pdb.pqr are not in ${REFERENCE_DATA_VARIABLE}",
)


def test_val16_the_charge_file_gives_the_charge_and_the_current_of_the_frames(
    tmp_path: Path,
) -> None:
    assert ARCHIVED[0] is not None
    record = measure(ARCHIVED[0].parent, FOLDER / CHARGE_FILE, tmp_path / "store")
    logger.info("the charge file against the frames: %s", record)
    rows = record["rows"]
    assert isinstance(rows, list)
    assert [row for row in rows if not row["passes"]] == []
