"""VER-96: a finished run's export holds its fields file's arrays and its case file."""

from __future__ import annotations

import json
from pathlib import Path

import meshio
import numpy as np
import pytest

from nanopnp import Case, Session
from nanopnp.api.results import RunData
from nanopnp.cli import main
from nanopnp.io.manifest import CASE_FILENAME
from nanopnp.io.store import Store, StoreError
from nanopnp.post.export import EXPORT_SCHEMA, OMEGA_STEM, OMEGA_W_STEM, read_export_metadata
from nanopnp.post.fields import SolutionFields

EXPORT_DIRNAME = "export"


@pytest.fixture(scope="module")
def walked(cylindrical_pore_case: Path, tmp_path_factory: pytest.TempPathFactory) -> RunData:
    store = tmp_path_factory.mktemp("export") / "store"
    result = Session(Store(store)).run(Case.load(cylindrical_pore_case))
    data = RunData.open(result.directory)
    data.write_fields()
    return data


@pytest.fixture(scope="module")
def exported(walked: RunData) -> tuple[Path, ...]:
    return walked.export()


def _fields(data: RunData) -> SolutionFields:
    fields = data.fields()
    assert fields is not None
    return fields


def _same_arrays(directory: Path, fields: SolutionFields) -> None:
    for stem, (_, _, values) in ((OMEGA_STEM, fields.whole), (OMEGA_W_STEM, fields.fluid)):
        grid = meshio.read(directory / f"{stem}.xdmf")
        held = set(grid.point_data)
        for key, expected in values.items():
            found = grid.point_data[key]
            if expected.ndim == 2:
                assert not found[:, 2].any(), key
                found = found[:, :2]
            np.testing.assert_array_equal(found, expected, err_msg=key)
        if stem == OMEGA_STEM:
            assert held == set(values), "the walked pore carries no fixed charge"
            assert set(grid.cell_data) == {"material_id", "eps_r"}
        else:
            assert held == {*values, "wall_distance_nm"}


def test_ver96_an_exported_run_holds_every_array_of_its_fields_file(
    walked: RunData, exported: tuple[Path, ...]
) -> None:
    # (a): an export sampled by another path than the fields file's, or missing the densities,
    # holds arrays a definition over the run does not read.
    fields = _fields(walked)
    assert {f"j_{species}_A_m2" for species in ("Na+", "Cl-")} <= set(fields.fluid[2])
    directory = walked.directory / EXPORT_DIRNAME
    assert {path.parent for path in exported} == {directory}
    _same_arrays(directory, fields)


def test_ver96_the_export_states_each_fields_order_and_branch_under_its_schema(
    walked: RunData, exported: tuple[Path, ...]
) -> None:
    # (b): an export that drops a field's order or branch is read as a quadratic of c by a
    # viewer, whatever the run solved.
    fields = _fields(walked)
    assert fields.wall_current_A is not None
    assert set(fields.wall_current_A) == {"Na+", "Cl-"}
    assert all(value > 0.0 for value in fields.wall_current_A.values())
    for stem, (_, _, values) in ((OMEGA_STEM, fields.whole), (OMEGA_W_STEM, fields.fluid)):
        heavy = next(path for path in exported if path.name == f"{stem}.h5")
        metadata = read_export_metadata(heavy)
        assert metadata.schema_ == EXPORT_SCHEMA
        assert metadata.wall_current_A == fields.wall_current_A
        assert {key: entry.model_dump() for key, entry in metadata.fields.items()} == {
            key: {"order": fields.info[key].order, "logarithmic": fields.info[key].logarithmic}
            for key in values
        }


def test_ver96_the_exported_case_file_is_the_run_folders_byte_for_byte(
    walked: RunData, exported: tuple[Path, ...]
) -> None:
    # (c): a case written again from its parsed document loses the comments and order the
    # author reads.
    case = next(path for path in exported if path.name == CASE_FILENAME)
    assert case.read_bytes() == (walked.directory / CASE_FILENAME).read_bytes()


def test_ver96_nanopnp_export_writes_the_same_files_and_refuses_a_store_without_the_solve(
    walked: RunData, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # (a): the command's export is the library's, and a store that lost the solve is named.
    out = tmp_path / "out"
    assert main(["export", str(walked.directory), "--out", str(out), "--json"]) == 0
    printed = json.loads(capsys.readouterr().out)
    written = [Path(path) for path in printed["export"]]
    shares = walked.wall_current_shares()
    assert shares.keys() == {"Na+", "Cl-"}
    assert printed["wall_current_share"] == shares
    assert {path.name for path in written} == {
        f"{OMEGA_STEM}.xdmf",
        f"{OMEGA_STEM}.h5",
        f"{OMEGA_W_STEM}.xdmf",
        f"{OMEGA_W_STEM}.h5",
        CASE_FILENAME,
    }
    _same_arrays(out, _fields(walked))

    empty = Store(tmp_path / "empty")
    with pytest.raises(StoreError, match="'solve'") as refused:
        walked.export(tmp_path / "refused", store=empty)
    for record in walked.record.stages:
        assert record.name in str(refused.value)
    assert not (tmp_path / "refused").exists()
