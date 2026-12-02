"""VER-89: the run record's one reader refuses another schema and reads its own back exactly."""

from __future__ import annotations

import json
import math
from typing import TYPE_CHECKING

import pytest

from nanopnp import Case, Session
from nanopnp.core.hashing import canonical, decode_floats
from nanopnp.io.runs import (
    RUN_RECORD_FILENAME,
    RUN_SCHEMA,
    RunRecordError,
    held_record,
    read_record,
    write_record,
)
from nanopnp.io.store import Store

if TYPE_CHECKING:
    from pathlib import Path

    from nanopnp.pipeline.run import RunResult


@pytest.fixture
def walked(cylindrical_pore_case: Path, tmp_path: Path) -> RunResult:
    session = Session(Store(tmp_path / "store"), workspace=tmp_path / "work")
    return session.run(Case.load(cylindrical_pore_case), upto="mesh")


def _rewrite(directory: Path, change: dict[str, object], drop: tuple[str, ...] = ()) -> bytes:
    path = directory / RUN_RECORD_FILENAME
    document = decode_floats(json.loads(path.read_text(encoding="utf-8")))
    assert isinstance(document, dict)
    document.update(change)
    for key in drop:
        del document[key]
    written = canonical(document) + b"\n"
    path.write_bytes(written)
    return written


# VER-89 (b)
def test_ver89_the_record_a_walk_writes_reads_back_equal(walked: RunResult) -> None:
    read = read_record(walked.directory)
    assert read == walked.record()
    assert read.schema_ == RUN_SCHEMA
    assert [stage.name for stage in read.stages] == ["case", "mesh"]
    assert held_record(walked.directory) == read


# VER-89 (b)
def test_ver89_a_nan_quantity_survives_the_canonical_encoding(
    walked: RunResult, tmp_path: Path
) -> None:
    record = walked.record()
    with_nan = record.model_copy(update={"quantities": {"current_A": math.nan, "count": 3}})
    copy = tmp_path / "copy"
    copy.mkdir()
    write_record(copy, with_nan)
    read = read_record(copy)
    assert math.isnan(read.quantities["current_A"])  # type: ignore[arg-type]
    assert read.quantities["count"] == 3
    assert read.model_copy(update={"quantities": {}}) == record.model_copy(
        update={"quantities": {}}
    )


# VER-89 (a)
@pytest.mark.parametrize(
    ("change", "drop", "names_schemas"),
    [
        ({"schema": "nanopnp/run/v0.5"}, (), True),
        ({}, ("schema",), True),
        ({"label": "an unknown key"}, (), False),
    ],
    ids=["an-earlier-schema", "no-schema", "an-unknown-key"],
)
def test_ver89_the_reader_refuses_a_record_it_does_not_define_and_converts_nothing(
    walked: RunResult, change: dict[str, object], drop: tuple[str, ...], names_schemas: bool
) -> None:
    written = _rewrite(walked.directory, change, drop)
    with pytest.raises(RunRecordError) as refused:
        read_record(walked.directory)
    assert refused.value.file == str(walked.directory / RUN_RECORD_FILENAME)
    if names_schemas:
        found = change.get("schema")
        assert repr(found) in refused.value.message
        assert repr(RUN_SCHEMA) in refused.value.message
        assert "Run the case again" in refused.value.message
    else:
        assert "label" in refused.value.message
    assert (walked.directory / RUN_RECORD_FILENAME).read_bytes() == written
    assert held_record(walked.directory) is None
