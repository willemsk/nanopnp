"""The record of the actions that an assistant took in a project, one line of JSON for each call."""

from __future__ import annotations

import contextlib
import json
import logging
import math
import os
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from pydantic_core import to_jsonable_python

from nanopnp.api.project import ACTIONS_RECORD, linked_record, project_lock
from nanopnp.core.errors import EXIT_GATE, InvalidValueError, NanopnpError

__all__ = [
    "ACTIONS_SCHEMA",
    "RECORD",
    "RecordWriteError",
    "append",
    "json_ready",
    "open_record",
    "read",
    "sendable",
]

logger = logging.getLogger(__name__)

ACTIONS_SCHEMA = "nanopnp/actions/v0.11"
"""The schema that each line names."""

RECORD = ACTIONS_RECORD
"""The record's file, from the project's folder."""

# Windows writes a line feed as two bytes through a descriptor that is not binary.
_FLAGS = (
    os.O_APPEND | os.O_CREAT | os.O_RDWR | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0)
)


class RecordWriteError(NanopnpError):
    """The disk took only a part of a line of the record."""

    exit_code = EXIT_GATE


def open_record(root: Path) -> int:
    """Return a descriptor that appends to a project's record, made where it is missing.

    Raises
    ------
    OSError
        If the record cannot be written, or there is no such folder.
    InvalidValueError
        If the record or its folder is a link.
    """
    # A project from someone else could name any file of the user's, which each call would then
    # write to.
    if (link := linked_record(root)) is not None:
        raise InvalidValueError(
            "The record of a project is not kept behind a link.", file=str(link)
        )
    path = root / RECORD
    path.parent.mkdir(exist_ok=True)
    return os.open(path, _FLAGS, 0o666)


def append(root: Path, descriptor: int, line: Mapping[str, object]) -> None:
    """Write one line to a project's record, whole or not at all, and close the descriptor.

    The project is held meanwhile, so that two programs do not write into one line.

    Raises
    ------
    OSError
        If the line cannot be written.
    RecordWriteError
        If only a part of it could be, which is taken back.
    ProjectBusyError
        If another program holds the project for too long.
    """
    try:
        text = json.dumps(
            json_ready(line),
            allow_nan=False,
            ensure_ascii=False,
            sort_keys=True,
        )
        # A lone surrogate has no UTF-8 form, and its escape is JSON's own.
        data = text.encode("utf-8", "backslashreplace") + b"\n"
        with project_lock(root):
            size = os.fstat(descriptor).st_size
            if size:
                # A stop within a write, or an edit by hand, can leave the last line without its
                # end, and this one would join it.
                os.lseek(descriptor, size - 1, os.SEEK_SET)
                if os.read(descriptor, 1) != b"\n":
                    data = b"\n" + data
            try:
                if os.write(descriptor, data) != len(data):
                    raise RecordWriteError(
                        "Only a part of the line was written. Free some disk space."
                    )
            except (OSError, RecordWriteError):
                with contextlib.suppress(OSError):
                    os.ftruncate(descriptor, size)
                raise
    finally:
        os.close(descriptor)


def read(root: Path) -> tuple[dict[str, Any], ...]:
    """Return the lines of a project's record in order, none where the project has no record.

    A line that does not read, as an edit by hand may leave one, is passed over and logged.
    """
    path = root / RECORD
    try:
        lines = path.read_bytes().split(b"\n")
    except FileNotFoundError:
        return ()
    found: list[dict[str, Any]] = []
    for number, line in enumerate(lines, start=1):
        if not line.strip():
            continue
        try:
            held = json.loads(line)
        except ValueError:
            held = None
        if isinstance(held, dict):
            found.append(held)
        else:
            logger.warning("Line %d of %s does not read, and is passed over.", number, path)
    return tuple(found)


def json_ready(value: Mapping[str, object]) -> dict[str, Any]:
    """Return data in JSON's own forms, a number that is not finite as a word.

    A lone surrogate in a key, which a model or a project's file may give, is written as its
    escape, so that two such keys stay two.
    """
    ready = _finite(to_jsonable_python(_keyed(value), serialize_unknown=True))
    assert isinstance(ready, dict)
    return ready


def sendable(words: str) -> str:
    """Return a text in a form that the protocol can send, each lone surrogate as U+FFFD."""
    # A file name that is not UTF-8 reads as a lone surrogate, which the protocol has no form for:
    # the library would end the server on it. Two that pair are one letter.
    return words.encode("utf-16-le", "surrogatepass").decode("utf-16-le", "replace")


def _escaped(key: object) -> object:
    return key.encode("utf-8", "backslashreplace").decode() if isinstance(key, str) else key


def _keyed(value: object) -> object:
    # The library takes a lone surrogate in a value and refuses it in a key.
    if isinstance(value, Mapping):
        return {_escaped(key): _keyed(held) for key, held in value.items()}
    return [_keyed(held) for held in value] if isinstance(value, (list, tuple)) else value


def _finite(value: object) -> object:
    # JSON has no form for a number that is not finite.
    if isinstance(value, dict):
        return {key: _finite(held) for key, held in value.items()}
    if isinstance(value, list):
        return [_finite(held) for held in value]
    if isinstance(value, float) and not math.isfinite(value):
        return str(value)
    return value
