"""The run record: one type, one reader and one writer of a run directory's ``run.json``."""

from __future__ import annotations

import json
from collections.abc import Mapping
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, model_validator

from nanopnp.core.errors import InvalidValueError, MissingFileError
from nanopnp.core.hashing import canonical, decode_floats
from nanopnp.io.case import said
from nanopnp.io.store import atomic_write_bytes

__all__ = [
    "RUN_RECORD_FILENAME",
    "RUN_SCHEMA",
    "ArtefactRef",
    "RunRecord",
    "RunRecordError",
    "StageRecord",
    "held_record",
    "read_record",
    "record_stamp",
    "write_record",
]

RUN_SCHEMA = "nanopnp/run/v0.8"

RUN_RECORD_FILENAME = "run.json"


class RunRecordError(InvalidValueError):
    """A run record is not one this version reads: not JSON, of another schema or ill-formed."""


class _Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", populate_by_name=True)


class StageRecord(_Frozen):
    """What one stage of a run produced, and whether it had to do the work.

    Parameters
    ----------
    cached
        Whether the store already held the artefact; a run with every stage cached did no physics.
    """

    name: str = Field(alias="stage")
    number: int
    schema_: str = Field(alias="schema")
    hash: str
    cached: bool
    seconds: float

    def summary(self) -> dict[str, JsonValue]:
        """Return this record as plain data, for the run record and the CLI."""
        return self.model_dump(by_alias=True)


class ArtefactRef(_Frozen):
    """Where the store holds one artefact of a run: its schema and its content hash."""

    schema_: str = Field(alias="schema")
    hash: str


class RunRecord(_Frozen):
    """What a run produced and where it is: the content of a run directory's ``run.json``.

    Parameters
    ----------
    directory
        The run directory the record was written in.
    store
        The root of the store holding the run's artefacts; None for the default store.
    files
        Every file stage 12 wrote, in the store.
    threads
        The thread count the solve ran with; None where it ran unpinned or was not reached.
    """

    schema_: str = Field(default=RUN_SCHEMA, alias="schema")
    case: str
    manifest: str
    directory: str
    store: str | None
    stages: tuple[StageRecord, ...]
    artefacts: dict[str, ArtefactRef]
    quantities: dict[str, JsonValue]
    field_norms: dict[str, JsonValue]
    files: tuple[str, ...]
    threads: int | None

    @model_validator(mode="after")
    def _this_schema(self) -> RunRecord:
        if self.schema_ != RUN_SCHEMA:
            raise ValueError(f"The schema must be {RUN_SCHEMA!r}. It is {self.schema_!r}.")
        return self

    def document(self) -> dict[str, JsonValue]:
        """Return the record as plain data, keyed as the file writes it."""
        return self.model_dump(by_alias=True)


def _refused_schema(found: object) -> str:
    return (
        f"The run record declares schema {found!r}. This version reads {RUN_SCHEMA!r} alone "
        "and converts no record of another schema (CHANGELOG.md, WP7.03). Run the case again."
    )


def read_record(
    directory: str | Path, *, document: Mapping[str, JsonValue] | None = None
) -> RunRecord:
    """Read the run record of ``directory``; it converts no record of another schema.

    Parameters
    ----------
    document
        The file's content already parsed and float-decoded by the caller, so it is read once.

    Raises
    ------
    MissingFileError
        The directory holds no ``run.json``.
    RunRecordError
        The file does not read, is not JSON, not an object, of another schema or not a run record.
    """
    path = Path(directory) / RUN_RECORD_FILENAME
    if document is None:
        if not path.is_file():
            raise MissingFileError(
                f"{path.parent} is not a run directory as nanopnp run writes it. It holds no "
                f"{RUN_RECORD_FILENAME}, the run record."
            )
        try:
            parsed = decode_floats(json.loads(path.read_text(encoding="utf-8")))
        except OSError as error:
            raise RunRecordError(f"The file does not read. {error}", file=str(path)) from None
        except (ValueError, OverflowError) as error:
            # A float that is not hexadecimal, or too large, is not the canonical encoding.
            raise RunRecordError(
                "The file is not JSON in the canonical encoding, so it is not a run record. "
                f"{error}",
                file=str(path),
            ) from None
        if not isinstance(parsed, dict):
            raise RunRecordError(
                f"The file holds a {type(parsed).__name__}. It must hold a run record.",
                file=str(path),
            )
        document = parsed
    found = document.get("schema")
    if found != RUN_SCHEMA:
        raise RunRecordError(_refused_schema(found), file=str(path))
    try:
        return RunRecord.model_validate(document)
    except ValidationError as error:
        first = error.errors()[0]
        where = ".".join(str(part) for part in first["loc"])
        raise RunRecordError(
            f"{where}: {said(first)} The file is not a run record as this version writes it.",
            file=str(path),
        ) from None


def held_record(directory: str | Path) -> RunRecord | None:
    """Return the run record of ``directory``; None where it holds none this version reads."""
    try:
        return read_record(directory)
    except (MissingFileError, RunRecordError):
        return None


def record_stamp(directory: str | Path) -> tuple[int, int, int] | None:
    """Return the time, size and inode of ``directory``'s run record; None where none stands.

    A record read under one stamp is current for as long as the stamp stays the same.
    """
    try:
        stat = (Path(directory) / RUN_RECORD_FILENAME).stat()
    except OSError:
        return None
    return stat.st_mtime_ns, stat.st_size, stat.st_ino


def write_record(directory: str | Path, record: RunRecord) -> Path:
    """Write ``record`` as ``directory``'s run record, atomically; return its path."""
    path = Path(directory) / RUN_RECORD_FILENAME
    atomic_write_bytes(path, canonical(record.document()) + b"\n")
    return path
