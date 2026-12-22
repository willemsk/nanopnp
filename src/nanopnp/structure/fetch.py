"""A deposited structure fetched by its PDB ID from the databank's file server."""

from __future__ import annotations

import gzip
import http.client
import os
import re
import urllib.error
import urllib.request
import zlib
from pathlib import Path
from typing import IO, Literal

from nanopnp.core.errors import EXIT_CASE, NanopnpError
from nanopnp.core.paths import structure_server

__all__ = ["FETCH_LIMIT_BYTES", "FETCH_TIMEOUT_S", "FetchError", "fetch_structure", "fetched_name"]

FETCH_TIMEOUT_S = 30.0
"""How long a fetch waits on the server, in seconds, for each step of the download."""

FETCH_LIMIT_BYTES = 1 << 30
"""The largest file a fetch takes, 1 GiB compressed, so that a wrong answer fills no disk."""

PDB_ID = re.compile(r"[0-9][A-Za-z0-9]{3}")

_CHUNK = 1 << 20


class FetchError(NanopnpError):
    """A structure was not fetched: its ID does not read, or the databank gave no file."""

    exit_code = EXIT_CASE


def fetched_name(pdb_id: str, form: Literal["cif", "pdb"] = "cif") -> str:
    """Return the name a fetched entry is written under, as ``2wcd.cif.gz``."""
    return f"{pdb_id.lower()}.{form}.gz"


def _whole_gzip(path: Path) -> bool:
    try:
        with gzip.open(path, "rb") as handle:
            while handle.read(_CHUNK):
                pass
    except (OSError, EOFError, zlib.error):
        return False
    return True


def _take(answer: IO[bytes], handle: IO[bytes], entry: str) -> None:
    taken = 0
    while block := answer.read(_CHUNK):
        taken += len(block)
        if taken > FETCH_LIMIT_BYTES:
            raise FetchError(
                f"The databank's file for {entry} is larger than {FETCH_LIMIT_BYTES / 2**30:g} "
                "GiB, the limit of a download. Nothing was written. Download the file with "
                "another program, then add it by hand."
            )
        handle.write(block)


def fetch_structure(
    pdb_id: str, directory: str | Path, *, form: Literal["cif", "pdb"] = "cif"
) -> Path:
    """Download a deposited entry into ``directory`` and return the file, ``<id>.<form>.gz``.

    The entry is the databank's file as deposited, not a biological assembly, read from
    ``$NANOPNP_STRUCTURE_SERVER`` or RCSB's server. The file is written whole or not at all; a
    file of that name with the same bytes is returned as it is.

    Raises
    ------
    FetchError
        If the ID is not four characters, a digit then three letters or digits; the databank
        holds no such entry or does not answer; its answer breaks off, is larger than
        ``FETCH_LIMIT_BYTES`` or is not a gzip file; or another file holds the name in
        ``directory``.
    """
    if not PDB_ID.fullmatch(pdb_id):
        raise FetchError(
            "A PDB ID is four characters, a digit then three letters or digits, such as 2WCD."
        )
    if form not in ("cif", "pdb"):
        raise FetchError(f"A structure is fetched as cif or pdb, not as {form}.")
    entry = pdb_id.upper()
    folder = Path(directory)
    target = folder / fetched_name(pdb_id, form)
    folder.mkdir(parents=True, exist_ok=True)
    staged = folder / f".{target.name}.{os.getpid()}.partial"
    address = f"{structure_server()}/{entry}.{form}.gz"
    try:
        try:
            with (
                urllib.request.urlopen(address, timeout=FETCH_TIMEOUT_S) as answer,
                staged.open("wb") as handle,
            ):
                _take(answer, handle, entry)
        except urllib.error.HTTPError as error:
            if error.code == 404:
                raise FetchError(f"The databank holds no entry {entry}.") from error
            raise FetchError(
                f"The databank refused the download: it answered {error.code} {error.reason}. "
                "Check the connection, or add the file by hand."
            ) from error
        except (urllib.error.URLError, OSError) as error:
            reason = getattr(error, "reason", None) or error
            raise FetchError(
                f"The databank did not answer: {reason}. Check the connection, or add the "
                "file by hand."
            ) from error
        except http.client.HTTPException as error:
            raise FetchError(
                f"The databank's answer for {entry} broke off or is not HTTP. Nothing was "
                "written. Try again, or add the file by hand."
            ) from error
        if not _whole_gzip(staged):
            raise FetchError(
                f"The databank's answer for {entry} is not a whole gzip file. Nothing was "
                "written. Try again, or add the file by hand."
            )
        if target.is_file():
            if target.read_bytes() == staged.read_bytes():
                return target
            raise FetchError(
                f"{target.name} is already in {folder} and differs from the databank's {entry}. "
                "Rename or remove it, then fetch again."
            )
        staged.replace(target)
    finally:
        staged.unlink(missing_ok=True)
    return target
