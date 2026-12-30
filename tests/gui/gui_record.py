"""What a tool's section *Record* holds against the stages the store holds (VER-125 (c))."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime
from typing import Any

from nanopnp.io.artefact import Artefact

type Rows = dict[str, str]


def _leaves(value: object) -> int:
    if isinstance(value, Mapping) and value:
        return sum(_leaves(entry) for key, entry in value.items() if key != "payload_digest")
    if isinstance(value, list | tuple) and value and all(isinstance(e, Mapping) for e in value):
        return sum(_leaves(entry) for entry in value)
    return 1


def recorded(form: Any, stored: Mapping[str, Artefact]) -> dict[str, Rows]:  # noqa: ANN401
    """Return each stage's rows by name, once the form's last section holds ``stored`` whole.

    ``stored`` are the stages the tool's build stores, by name, as the store holds them.
    """
    record = form["sections"][-1]
    assert (record["title"], record["folds"], record["folded"]) == ("Record", True, True)
    assert [table["id"] for table in record["tables"]] == [f"record-{stage}" for stage in stored]
    found = {}
    for table, (stage, artefact) in zip(record["tables"], stored.items(), strict=True):
        rows = [(row["label"], *row["lines"]) for row in table["rows"]]
        built, held, *figures = rows
        assert artefact.created_at is not None
        when = datetime.fromisoformat(artefact.created_at).astimezone()
        assert (built, held) == (
            ("Built", when.isoformat(timespec="seconds")),
            ("Stored as", artefact.hash[: len(artefact.short_hash)]),
        )
        assert len(figures) == _leaves(artefact.summary)
        assert len({name for name, _ in figures}) == len(figures)
        found[stage] = dict(figures)
    return found


def unrecorded(form: Any) -> bool:  # noqa: ANN401
    """Return whether a form has no section *Record*."""
    return all(section["title"] != "Record" for section in form["sections"])
