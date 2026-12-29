"""VER-89: the run record's one reader refuses another schema, reads its own back, and is alone."""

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
    carried,
    held_record,
    read_record,
    write_record,
)
from nanopnp.io.store import Store
from nanopnp_dev.modularity import RECORD_USE_EXEMPT, record_uses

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


# VER-123 (g)
def test_ver123_a_cached_stage_keeps_its_build_time_and_takes_no_other_stages(
    walked: RunResult,
) -> None:
    built = walked.record()
    assert [stage.took for stage in built.stages] == [stage.seconds for stage in built.stages]
    found = built.model_copy(
        update={
            "stages": tuple(
                stage.model_copy(update={"cached": True, "seconds": 0.001})
                for stage in built.stages
            )
        }
    )
    seconds = [stage.seconds for stage in built.stages]
    again = carried(found, built)
    assert [stage.took for stage in again.stages] == seconds
    # A third run in the folder, over the second's record.
    assert [stage.took for stage in carried(found, again).stages] == seconds
    assert carried(built, again) == built

    case, mesh = built.stages
    other = built.model_copy(update={"stages": (case, mesh.model_copy(update={"hash": "0" * 64}))})
    assert [stage.took for stage in carried(found, other).stages] == [case.seconds, None]
    assert [stage.took for stage in carried(found, None).stages] == [None, None]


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


ALLOWED = '''\
"""Every use here tests, lists, times or names run.json."""

from __future__ import annotations

from pathlib import Path

from nanopnp.io.runs import RUN_RECORD_FILENAME

__all__ = ["RUN_RECORD_FILENAME"]

_FILES = ("case.yaml", "manifest.json", "run.json")


def listed(root: Path) -> list[Path]:
    found = root.rglob(RUN_RECORD_FILENAME)
    return [d for d in found if (d.parent / RUN_RECORD_FILENAME).is_file()]


def timed(d: Path) -> float:
    return (d / RUN_RECORD_FILENAME).stat().st_mtime


def named(d: Path, name: str) -> str:
    if name == RUN_RECORD_FILENAME or name in (RUN_RECORD_FILENAME, "manifest.json"):
        return f"{d / RUN_RECORD_FILENAME} holds no {RUN_RECORD_FILENAME}"
    return str((d / "run.json").exists())
'''

FORBIDDEN = """\
from __future__ import annotations

import json
from pathlib import Path

from nanopnp.io import runs
from nanopnp.io.runs import RUN_RECORD_FILENAME

KEYED = {RUN_RECORD_FILENAME: 1}


def parsed(d: Path) -> object:
    return json.loads((d / RUN_RECORD_FILENAME).read_text(encoding="utf-8"))


def opened(d: Path) -> object:
    return (d / "run.json").open()


def renamed(t: Path) -> Path:
    return t.with_name(RUN_RECORD_FILENAME)


def joined(d: Path) -> str:
    return Path(f"{d}/{RUN_RECORD_FILENAME}").read_text(encoding="utf-8")


class Reader:
    def via(self, d: Path) -> bytes:
        return (d / runs.RUN_RECORD_FILENAME).read_bytes()
"""

READER = """\
from __future__ import annotations

import json
from pathlib import Path

RUN_RECORD_FILENAME = "run.json"


def read(d: Path) -> object:
    return json.loads((d / RUN_RECORD_FILENAME).read_text(encoding="utf-8"))
"""


# VER-89 (c)
def test_ver89_a_use_of_the_record_name_outside_its_reader_is_found_at_its_function(
    tmp_path: Path,
) -> None:
    sources = {"allowed.py": ALLOWED, "forbidden.py": FORBIDDEN, "io/runs.py": READER}
    sources["nanopnp_dev/tool.py"] = FORBIDDEN
    found = record_uses(
        tmp_path,
        sources,
        listed={"forbidden.py:renamed": "names its sibling", "gone.py:nothing": "no use"},
    )
    assert found.uses == (
        "forbidden.py:<module>",
        "forbidden.py:joined",
        "forbidden.py:opened",
        "forbidden.py:parsed",
        "forbidden.py:via",
        "nanopnp_dev/tool.py:<module>",
        "nanopnp_dev/tool.py:joined",
        "nanopnp_dev/tool.py:opened",
        "nanopnp_dev/tool.py:parsed",
        "nanopnp_dev/tool.py:renamed",
        "nanopnp_dev/tool.py:via",
    )
    assert found.stale == ("gone.py:nothing",)


# VER-89 (c)
def test_ver89_only_the_reader_opens_the_run_record_by_name() -> None:
    found = record_uses(tools=True)
    assert not found.uses, "\n".join(found.uses)
    assert not found.stale
    assert all(reason.strip() for reason in RECORD_USE_EXEMPT.values())
