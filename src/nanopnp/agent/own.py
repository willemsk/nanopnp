"""The files that the user's own settings folder holds for a project, out of the project's reach."""

from __future__ import annotations

import hashlib
import logging
import os
import sys
from contextlib import suppress
from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from nanopnp.api.project import atomic_write_bytes, project_lock
from nanopnp.core.documents import load_yaml
from nanopnp.core.errors import InvalidValueError
from nanopnp.core.paths import config_root

if sys.platform == "darwin":
    import fcntl

__all__ = ["Own", "named", "own_file", "read_own", "write_own"]

logger = logging.getLogger(__name__)


class Own(BaseModel):
    """What such a file holds for one project."""

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)

    schema_: str = Field(alias="schema")
    project: str
    """The project's folder, so that the file holds for no other project."""


def named(root: str | Path) -> str:
    """Return a project's folder as its own files name it, whichever way the path was typed."""
    folder = str(Path(root).resolve())
    if sys.platform == "darwin":
        # A path there may be typed in any case of its letters, and resolving it keeps them. This
        # gives the path as the disk holds it, and a folder that is gone has none.
        with suppress(OSError):
            opened = os.open(folder, os.O_RDONLY)
            try:
                return os.fsdecode(fcntl.fcntl(opened, fcntl.F_GETPATH, bytes(1024)).rstrip(b"\0"))
            finally:
                os.close(opened)
    return folder


def own_file(root: str | Path, folder: str, suffix: str) -> Path:
    """Return a project's own file or folder in a folder of the user's settings, there or not.

    It is named by the project's path, so a project that is moved or copied has none.
    """
    digest = hashlib.sha256(named(root).encode("utf-8", "surrogateescape")).hexdigest()
    return config_root() / folder / f"{digest[:16]}{suffix}"


def read_own[Held: Own](root: str | Path, file: Path, model: type[Held], what: str) -> Held | None:
    """Return what a project's own file holds; None where there is none or it does not read.

    Parameters
    ----------
    root
        The project's folder.
    file
        The project's own file, from :func:`own_file`.
    model
        What the file holds.
    what
        What a warning calls it, such as ``budget``.

    Raises
    ------
    OSError
        If the file is there and the disk does not give it.
    """
    with project_lock(root):
        try:
            text = file.read_text(encoding="utf-8")
        except FileNotFoundError:
            return None
        except UnicodeDecodeError as error:
            logger.warning("The %s in %s does not read, so none is set: %s", what, file, error)
            return None
    try:
        held = model.model_validate(load_yaml(text))
    except ValidationError as error:
        places = {".".join(map(str, each["loc"])) for each in error.errors()}
        logger.warning(
            "The %s in %s does not read, so none is set. Look at: %s",
            what,
            file,
            ", ".join(sorted(places)) or "the whole file",
        )
        return None
    except (yaml.YAMLError, InvalidValueError) as error:
        logger.warning("The %s in %s does not read, so none is set: %s", what, file, error)
        return None
    if held.project != named(root):
        logger.warning(
            "The %s in %s is for the project in %s, so none is set.", what, file, held.project
        )
        return None
    return held


def write_own(file: Path, held: Own) -> None:
    """Write a project's own file, with its folder where that is missing.

    Raises
    ------
    OSError
        If the file cannot be written.
    """
    file.parent.mkdir(parents=True, exist_ok=True)
    payload = held.model_dump(mode="json", by_alias=True, exclude_none=True)
    atomic_write_bytes(file, yaml.safe_dump(payload, sort_keys=False).encode("utf-8"))
