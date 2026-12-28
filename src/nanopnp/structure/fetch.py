"""A deposited structure fetched by its PDB ID from the databank's file server, or from OPM's."""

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
from nanopnp.core.paths import opm_server, structure_server

__all__ = [
    "FETCH_LIMIT_BYTES",
    "FETCH_TIMEOUT_S",
    "OPM_CITE",
    "OPM_SUFFIX",
    "FetchError",
    "fetch_structure",
    "fetched_name",
]

FETCH_TIMEOUT_S = 30.0
"""How long a fetch waits on the server, in seconds, for each step of the download."""

FETCH_LIMIT_BYTES = 1 << 30
"""The largest file a fetch takes, 1 GiB as sent, so that a wrong answer fills no disk."""

OPM_SUFFIX = ".opm.pdb.gz"
"""The ending of the name a file from OPM is written under."""

OPM_CITE = (
    "Cite the OPM database where you use its structure: Lomize et al., Nucleic Acids Research "
    "40, D370-D376 (2012), doi:10.1093/nar/gkr703."
)
"""The sentence that asks the user of a file from OPM to cite the database's paper."""

PDB_ID = re.compile(r"[0-9][A-Za-z0-9]{3}")

# The records a PDB file may open with; OPM's opens with a REMARK that gives the membrane's
# half-thickness.
_PDB_RECORDS = frozenset(
    b"HEADER OBSLTE TITLE SPLIT CAVEAT COMPND SOURCE KEYWDS EXPDTA NUMMDL MDLTYP AUTHOR REVDAT "
    b"SPRSDE JRNL REMARK DBREF SEQRES CRYST1 ORIGX1 SCALE1 MTRIX1 MODEL ATOM HETATM".split()
)

_CHUNK = 1 << 20


class FetchError(NanopnpError):
    """A structure was not fetched: its ID does not read, or the databank gave no file."""

    exit_code = EXIT_CASE


def _form(
    form: Literal["cif", "pdb"] | None, assembly: int | None, source: Literal["rcsb", "opm"]
) -> Literal["cif", "pdb"]:
    # The format fetched, with every choice that the source does not hold refused first.
    if source not in ("rcsb", "opm"):
        raise FetchError(f"A structure is fetched from rcsb or opm, not from {source}.")
    if form not in (None, "cif", "pdb"):
        raise FetchError(f"A structure is fetched as cif or pdb, not as {form}.")
    if assembly is not None:
        if source == "opm":
            raise FetchError(
                "OPM holds one file for each entry, so it has no assembly to choose. Leave the "
                "assembly out, or fetch it from RCSB."
            )
        if assembly < 1:
            raise FetchError(
                f"The assemblies of an entry are numbered from 1, and {assembly} was asked for. "
                "Give 1 for the first."
            )
        if form == "pdb":
            raise FetchError("A biological assembly is fetched as cif alone. Leave the format out.")
    if source == "opm" and form == "cif":
        raise FetchError("OPM holds PDB files alone. Leave the format out, or fetch from RCSB.")
    return form or ("pdb" if source == "opm" else "cif")


def fetched_name(
    pdb_id: str,
    form: Literal["cif", "pdb"] | None = None,
    *,
    assembly: int | None = None,
    source: Literal["rcsb", "opm"] = "rcsb",
) -> str:
    """Return the name a fetched entry is written under, as ``2wcd.cif.gz``.

    An assembly is ``2wcd-assembly1.cif.gz``, and a file from OPM ``2wcd.opm.pdb.gz``.

    Raises
    ------
    FetchError
        If the source does not hold what is asked, as :func:`fetch_structure` says.
    """
    form = _form(form, assembly, source)
    if source == "opm":
        return f"{pdb_id.lower()}{OPM_SUFFIX}"
    copies = "" if assembly is None else f"-assembly{assembly}"
    return f"{pdb_id.lower()}{copies}.{form}.gz"


def _whole_gzip(path: Path) -> bool:
    try:
        with gzip.open(path, "rb") as handle:
            while handle.read(_CHUNK):
                pass
    except (OSError, EOFError, zlib.error):
        return False
    return True


def _opens_as_pdb(path: Path) -> bool:
    with gzip.open(path, "rb") as handle:
        return handle.read(6).strip() in _PDB_RECORDS


def _same(one: Path, other: Path, *, plain: bool) -> bool:
    # A file compressed here is compared by what it holds: two builds of zlib may not agree on
    # the bytes of the archive.
    if not plain:
        return one.read_bytes() == other.read_bytes()
    try:
        return gzip.decompress(one.read_bytes()) == gzip.decompress(other.read_bytes())
    except (OSError, EOFError, zlib.error):
        return False


def _broken_off(who: str, what: str) -> str:
    return (
        f"{who}'s answer for {what} broke off or is not HTTP. Nothing was "
        "written. Try again, or add the file by hand."
    )


def _take(answer: IO[bytes], handle: IO[bytes] | gzip.GzipFile, who: str, what: str) -> None:
    taken = 0
    while block := answer.read(_CHUNK):
        taken += len(block)
        if taken > FETCH_LIMIT_BYTES:
            raise FetchError(
                f"{who}'s file for {what} is larger than {FETCH_LIMIT_BYTES / 2**30:g} "
                "GiB, the limit of a download. Nothing was written. Download the file with "
                "another program, then add it by hand."
            )
        handle.write(block)
    # A read by blocks ends in silence where the connection closes short of the length promised. The
    # answer of a mirror's file:// address promises none.
    if getattr(answer, "length", None):
        raise FetchError(_broken_off(who, what))


def _download(address: str, staged: Path, who: str, what: str, *, plain: bool) -> None:
    with (
        urllib.request.urlopen(address, timeout=FETCH_TIMEOUT_S) as answer,
        staged.open("wb") as handle,
    ):
        if not plain:
            _take(answer, handle, who, what)
            return
        with gzip.GzipFile(filename="", mode="wb", fileobj=handle, mtime=0) as archive:
            _take(answer, archive, who, what)


def _absent(entry: str, assembly: int | None, source: str) -> str:
    if source == "opm":
        return (
            f"OPM holds no entry {entry}. It holds membrane proteins alone, and not every one. "
            "Fetch the entry from RCSB instead."
        )
    if assembly is not None:
        return f"The databank holds no assembly {assembly} of an entry {entry}."
    return f"The databank holds no entry {entry}."


def fetch_structure(
    pdb_id: str,
    directory: str | Path,
    *,
    form: Literal["cif", "pdb"] | None = None,
    assembly: int | None = None,
    source: Literal["rcsb", "opm"] = "rcsb",
) -> Path:
    """Download an entry into ``directory`` and return the file, named by :func:`fetched_name`.

    From RCSB, ``$NANOPNP_STRUCTURE_SERVER`` or its own server, the file is the entry as
    deposited, or one of its biological assemblies. From OPM, ``$NANOPNP_OPM_SERVER`` or its own,
    it is the whole protein placed in its membrane, whose centre is at z = 0 and whose normal is
    z, written compressed. The file is written whole or not at all; a file of that name with the
    same contents is returned as it is.

    Parameters
    ----------
    form
        The file's format; ``None`` takes ``cif`` from RCSB and ``pdb`` from OPM.
    assembly
        The number of a biological assembly, from 1; the entry as deposited when ``None``.

    Raises
    ------
    FetchError
        If the ID is not four characters, a digit then three letters or digits; the source holds
        no such file, format or assembly, or does not answer; its answer breaks off, is larger
        than ``FETCH_LIMIT_BYTES`` or is no such file; or another file holds the name in
        ``directory``.
    """
    if not PDB_ID.fullmatch(pdb_id):
        raise FetchError(
            "A PDB ID is four characters, a digit then three letters or digits, such as 2WCD."
        )
    form = _form(form, assembly, source)
    entry = pdb_id.upper()
    plain = source == "opm"
    who = "OPM" if plain else "The databank"
    what = entry if assembly is None else f"assembly {assembly} of {entry}"
    folder = Path(directory)
    target = folder / fetched_name(pdb_id, form, assembly=assembly, source=source)
    folder.mkdir(parents=True, exist_ok=True)
    staged = folder / f".{target.name}.{os.getpid()}.partial"
    copies = "" if assembly is None else f"-assembly{assembly}"
    address = (
        f"{opm_server()}/{pdb_id.lower()}.pdb"
        if plain
        else f"{structure_server()}/{entry}{copies}.{form}.gz"
    )
    try:
        try:
            _download(address, staged, who, what, plain=plain)
        except urllib.error.HTTPError as error:
            error.close()  # the error holds the answer's connection open
            if error.code == 404:
                raise FetchError(_absent(entry, assembly, source)) from error
            raise FetchError(
                f"{who} refused the download: it answered {error.code} {error.reason}. "
                "Check the connection, or add the file by hand."
            ) from error
        except (urllib.error.URLError, OSError) as error:
            reason = getattr(error, "reason", None) or error
            raise FetchError(
                f"{who} did not answer: {reason}. Check the connection, or add the file by hand."
            ) from error
        except http.client.HTTPException as error:
            raise FetchError(_broken_off(who, what)) from error
        if not (_opens_as_pdb if plain else _whole_gzip)(staged):
            raise FetchError(
                f"{who}'s answer for {what} is not {'a PDB' if plain else 'a whole gzip'} file. "
                "Nothing was written. Try again, or add the file by hand."
            )
        if target.is_file():
            if _same(target, staged, plain=plain):
                return target
            raise FetchError(
                f"{target.name} is already in {folder} and differs from the {what} of "
                f"{'OPM' if plain else 'the databank'}. "
                "Rename or remove it, then fetch again."
            )
        staged.replace(target)
    finally:
        staged.unlink(missing_ok=True)
    return target
