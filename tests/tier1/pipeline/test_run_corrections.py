"""FR-25, QR-08: a run keeps the correction files it read, and is calculated from its own copy."""

from __future__ import annotations

import shutil
from pathlib import Path

import numpy as np
import pytest

from nanopnp import Case, Session
from nanopnp.api.reproduce import InputMovedError, reproduce
from nanopnp.core.paths import correction_file
from nanopnp.gui.render import _resolved_run
from nanopnp.io.store import Store
from nanopnp.pipeline.run import CORRECTIONS_DIRNAME, export_run, open_run
from nanopnp.solve.state import StateMismatchError
from nanopnp.validation.runs import reopen

FITS = "fits.yaml"
NAMED = ("electrolyte.parameters", "electrolyte.corrections.diffusivity.model")


def _edit(path: Path) -> None:
    text = path.read_text("utf-8")
    edited = text.replace("1.334", "4.002")
    assert edited != text
    path.write_text(edited, "utf-8")


@pytest.fixture(scope="module")
def solved(cylindrical_pore_case: Path, tmp_path_factory: pytest.TempPathFactory) -> Path:
    # One run of a case that names its own parameter file, edited while its solve runs.
    folder = tmp_path_factory.mktemp("own-corrections")
    (folder / "store").mkdir()
    fits = folder / FITS
    shutil.copyfile(correction_file("willems2020_nacl"), fits)
    # The coarse mesh passes no wall correction's gate.
    values = {**dict.fromkeys(NAMED, str(fits)), "electrolyte.corrections.diffusivity.wall": False}
    text = Case.load(cylindrical_pore_case).with_(values).dumps()
    (folder / "case.yaml").write_text(text, "utf-8")

    def edit(name: str, *_: object) -> None:
        if name == "solve":
            _edit(fits)

    session = Session(Store(folder / "store"))
    run = session.run(Case.load(folder / "case.yaml"), on_artefact=edit)
    assert fits.read_bytes() != correction_file("willems2020_nacl").read_bytes()
    return run.directory


@pytest.fixture
def run(solved: Path, tmp_path: Path) -> Path:
    # A copy whose own files a test may change; its case still names the one folder's file.
    return Path(shutil.copytree(solved, tmp_path / "run"))


def _is_the_recorded_current(directory: Path, z_nm: float) -> None:
    # Each caller asks at its own height, since the last answers are kept by the solve's hash.
    opened = open_run(directory)
    recorded = opened.quantities["current_A"]
    assert isinstance(recorded, float)
    found = opened.section_currents((z_nm,)).total_A
    np.testing.assert_allclose(found, recorded, rtol=1e-6)


def test_fr25_a_run_whose_correction_file_was_edited_gives_its_own_section_current(
    run: Path,
) -> None:
    """Read with the edited file's coefficients, the run showed another current as its own."""
    kept = run / CORRECTIONS_DIRNAME / FITS
    assert kept.read_bytes() == correction_file("willems2020_nacl").read_bytes()
    _is_the_recorded_current(run, 0.5)
    assert reopen(run).resolved.electrolyte.parameter_file == str(kept.resolve())
    assert _resolved_run(run).electrolyte.parameter_file == str(kept.resolve())


def test_fr25_a_run_whose_correction_file_is_gone_still_opens(
    solved: Path, run: Path, tmp_path: Path
) -> None:
    fits = solved.parents[2] / FITS
    held = fits.read_bytes()
    fits.unlink()
    try:
        _is_the_recorded_current(run, 1.0)
        written = export_run(run, tmp_path / "out")
    finally:
        fits.write_bytes(held)
    assert tmp_path / "out" / CORRECTIONS_DIRNAME / FITS in written
    assert written[-1].read_bytes() == (run / CORRECTIONS_DIRNAME / FITS).read_bytes()


def test_fr25_a_copy_edited_in_the_run_folder_is_refused_and_not_calculated_with(
    run: Path,
) -> None:
    _edit(run / CORRECTIONS_DIRNAME / FITS)
    with pytest.raises(StateMismatchError, match=r"fits\.yaml has changed"):
        _ = open_run(run).fields
    with pytest.raises(StateMismatchError, match=r"fits\.yaml has changed"):
        reopen(run)
    with pytest.raises(InputMovedError, match=r"electrolyte\..* has moved"):
        reproduce(run)


def test_fr25_a_run_without_a_copy_is_refused_where_its_file_changed(run: Path) -> None:
    """A run of an earlier version keeps no copy, and its edited file is not its own."""
    shutil.rmtree(run / CORRECTIONS_DIRNAME)
    with pytest.raises(StateMismatchError, match=r"fits\.yaml has changed"):
        _ = open_run(run).fields
    with pytest.raises(InputMovedError, match=r"electrolyte\..* has moved"):
        reproduce(run)


def test_qr08_a_run_is_reproduced_with_its_own_correction_file(run: Path) -> None:
    """Refused, a run could not be solved again once its file was edited."""
    found = reproduce(run)
    assert found.reproduced, found.drifts
    assert found.worst is not None


def test_fr25_two_unread_files_of_one_name_are_kept_as_neither(tmp_path: Path) -> None:
    """Of a walk stopped before stage 8 refuses them, one file's text stood for the other's."""
    for name in ("a", "b"):
        (tmp_path / name).mkdir()
        shutil.copyfile(correction_file("willems2020_nacl"), tmp_path / name / FITS)
    _edit(tmp_path / "b" / FITS)
    case = Case.cylinder(concentration_M=0.1, bias_V=0.05).with_(
        {
            "electrolyte.parameters": str(tmp_path / "a" / FITS),
            "electrolyte.corrections.diffusivity.model": str(tmp_path / "b" / FITS),
        }
    )
    ran = Session(Store(tmp_path / "store")).run(case, upto="region")
    assert not (ran.directory / CORRECTIONS_DIRNAME).exists()
