"""VER-116 (e): a structure fetched by its PDB ID from a stand-in for the databank."""

from __future__ import annotations

import gzip
import shutil
import socket
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Literal

import pytest

from nanopnp.core.paths import OPM_SERVER_VARIABLE, STRUCTURE_SERVER_VARIABLE
from nanopnp.structure.fetch import FetchError, fetch_structure, fetched_name
from tests import TESTS
from tests.tier1.structure.test_structure_axis import opm_pdb

DEPOSITED_CIF = TESTS / "data" / "structures" / "2wcd.cif.gz"


@dataclass
class Databank:
    """The stand-in's address and the paths it was asked for."""

    address: str
    asked: list[str] = field(default_factory=list)


@contextmanager
def databank(monkeypatch: pytest.MonkeyPatch) -> Iterator[Databank]:
    """Serve 2WCD's deposited mmCIF on the loopback, 0XXX as unknown and 1BAD as no gzip.

    Its assembly 1 is the same bytes, and under ``/opm`` stands OPM's: 2WCD a placed pore, 1BAD
    a page.
    """
    served = {
        "/2WCD.cif.gz": DEPOSITED_CIF.read_bytes(),
        "/2WCD-assembly1.cif.gz": DEPOSITED_CIF.read_bytes(),
        "/1BAD.cif.gz": b"not a gzip file",
        "/opm/2wcd.pdb": opm_pdb(),
        "/opm/1bad.pdb": b"<!DOCTYPE html>",
    }
    asked: list[str] = []

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            asked.append(self.path)
            body = served.get(self.path)
            if body is None:
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header("Content-Type", "application/gzip")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *_: object) -> None:
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    address = f"http://127.0.0.1:{server.server_address[1]}/"
    monkeypatch.setenv(STRUCTURE_SERVER_VARIABLE, address)
    monkeypatch.setenv(OPM_SERVER_VARIABLE, f"{address}opm")
    # The loopback is never sent through a proxy the host may set.
    for name in ("no_proxy", "NO_PROXY"):
        monkeypatch.setenv(name, "127.0.0.1,localhost")
    try:
        yield Databank(address, asked)
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=10)


def test_ver116_e_a_fetch_writes_the_served_bytes_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # VER-116 (e): a truncated or re-encoded download would hand the preparation another file
    # than the databank's, under the databank's name.
    with databank(monkeypatch) as bank:
        fetched = fetch_structure("2wcd", tmp_path / "inputs")
        assert fetched == tmp_path / "inputs" / "2wcd.cif.gz"
        assert fetched.read_bytes() == DEPOSITED_CIF.read_bytes()
        assert fetch_structure("2WCD", tmp_path / "inputs") == fetched
        assert bank.asked == ["/2WCD.cif.gz", "/2WCD.cif.gz"]
    assert sorted(path.name for path in (tmp_path / "inputs").iterdir()) == ["2wcd.cif.gz"]


@pytest.mark.parametrize(
    ("pdb_id", "said", "requests"),
    [
        ("0XXX", "The databank holds no entry 0XXX.", 1),
        ("1BAD", "is not a whole gzip file", 1),
        ("2WCDX", "A PDB ID is four characters", 0),
        ("WCD2", "A PDB ID is four characters", 0),
    ],
)
def test_ver116_e_a_refused_fetch_writes_nothing(
    pdb_id: str, said: str, requests: int, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    with databank(monkeypatch) as bank, pytest.raises(FetchError, match=said):
        fetch_structure(pdb_id, tmp_path)
    assert len(bank.asked) == requests
    assert list(tmp_path.iterdir()) == []


def test_ver116_e_an_assembly_and_opms_file_are_written_under_names_of_their_own(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Under the entry's own name, the whole ring and the part that was deposited would pass for
    # each other, and so would a file whose heights are the membrane's.
    pytest.importorskip("MDAnalysis")
    from nanopnp.structure.orient import read_pore

    with databank(monkeypatch) as bank:
        assembly = fetch_structure("2wcd", tmp_path, assembly=1)
        placed = fetch_structure("2WCD", tmp_path, source="opm")
        assert fetch_structure("2WCD", tmp_path, source="opm", form="pdb") == placed
    assert bank.asked == ["/2WCD-assembly1.cif.gz", "/opm/2wcd.pdb", "/opm/2wcd.pdb"]
    assert assembly == tmp_path / "2wcd-assembly1.cif.gz"
    assert assembly.read_bytes() == DEPOSITED_CIF.read_bytes()
    assert placed == tmp_path / "2wcd.opm.pdb.gz"
    assert gzip.decompress(placed.read_bytes()) == opm_pdb()
    assert fetched_name("2WCD", assembly=1) == assembly.name
    assert fetched_name("2WCD", source="opm") == placed.name
    # The water and the atoms that draw the membrane are no part of the pore.
    assert set(read_pore(placed).group.resnames) == {"ALA"}


@pytest.mark.parametrize(
    ("choices", "said", "requests"),
    [
        ({"assembly": 0}, "numbered from 1", 0),
        ({"assembly": 1, "form": "pdb"}, "as cif alone", 0),
        ({"assembly": 1, "source": "opm"}, "no assembly to choose", 0),
        ({"source": "opm", "form": "cif"}, "PDB files alone", 0),
        ({"assembly": 3}, "The databank holds no assembly 3 of an entry 1BAD", 1),
        ({"source": "opm"}, "OPM's answer for 1BAD is not a PDB file", 1),
    ],
)
def test_ver116_e_a_choice_the_source_does_not_hold_is_refused(
    choices: dict[str, Any],
    said: str,
    requests: int,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    with databank(monkeypatch) as bank, pytest.raises(FetchError, match=said):
        fetch_structure("1BAD", tmp_path, **choices)
    assert len(bank.asked) == requests
    assert list(tmp_path.iterdir()) == []


def test_ver116_e_an_entry_opm_lacks_is_said_to_be_perhaps_no_membrane_protein(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    with databank(monkeypatch), pytest.raises(FetchError, match=r"membrane proteins.*RCSB"):
        fetch_structure("1UBQ", tmp_path, source="opm")
    assert list(tmp_path.iterdir()) == []


def test_ver116_e_a_mirror_in_a_folder_gives_its_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A file:// answer promises no length, and the fetch ended in a traceback once it was read.
    mirror = tmp_path / "mirror"
    mirror.mkdir()
    shutil.copyfile(DEPOSITED_CIF, mirror / "2WCD.cif.gz")
    monkeypatch.setenv(STRUCTURE_SERVER_VARIABLE, mirror.as_uri())
    fetched = fetch_structure("2WCD", tmp_path / "inputs")
    assert fetched.read_bytes() == DEPOSITED_CIF.read_bytes()


def test_ver116_e_a_closed_port_is_said_to_give_no_answer(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    monkeypatch.setenv(STRUCTURE_SERVER_VARIABLE, f"http://127.0.0.1:{port}")
    for name in ("no_proxy", "NO_PROXY"):
        monkeypatch.setenv(name, "127.0.0.1,localhost")
    with pytest.raises(FetchError, match=r"The databank did not answer: .*add the file"):
        fetch_structure("2WCD", tmp_path)
    assert list(tmp_path.iterdir()) == []


@contextmanager
def _answering(monkeypatch: pytest.MonkeyPatch, answer: bytes) -> Iterator[None]:
    # A server on the loopback that gives one connection these bytes and closes it.
    listener = socket.create_server(("127.0.0.1", 0))

    def serve() -> None:
        connection, _ = listener.accept()
        with connection:
            connection.recv(65536)
            connection.sendall(answer)

    thread = threading.Thread(target=serve, daemon=True)
    thread.start()
    address = f"http://127.0.0.1:{listener.getsockname()[1]}"
    monkeypatch.setenv(STRUCTURE_SERVER_VARIABLE, address)
    monkeypatch.setenv(OPM_SERVER_VARIABLE, address)
    for name in ("no_proxy", "NO_PROXY"):
        monkeypatch.setenv(name, "127.0.0.1,localhost")
    try:
        yield
    finally:
        listener.close()
        thread.join(timeout=10)


@pytest.mark.parametrize(
    "answer",
    [
        b"SSH-2.0-OpenSSH_9.6\r\n",
        b"HTTP/1.1 200 OK\r\nTransfer-Encoding: chunked\r\n\r\nff\r\nhalf",
        b"HTTP/1.1 200 OK\r\nContent-Length: 4000\r\n\r\nREMARK half a file\n",
    ],
    ids=["not-http", "broken-off", "cut-short"],
)
@pytest.mark.parametrize("source", ["rcsb", "opm"])
def test_ver116_e_a_broken_answer_is_refused_in_words(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    answer: bytes,
    source: Literal["rcsb", "opm"],
) -> None:
    """None is an error of the connection, so the fetch ended in a traceback.

    A plain file cut short reads as a shorter file, so OPM's would be taken for whole.
    """
    with _answering(monkeypatch, answer), pytest.raises(FetchError, match="add the file by hand"):
        fetch_structure("2WCD", tmp_path, source=source)
    assert list(tmp_path.iterdir()) == []


def test_ver116_e_a_download_past_the_limit_stops_and_writes_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr("nanopnp.structure.fetch.FETCH_LIMIT_BYTES", 1000)
    with databank(monkeypatch), pytest.raises(FetchError, match=r"limit.*add it by hand"):
        fetch_structure("2WCD", tmp_path)
    assert list(tmp_path.iterdir()) == []


def test_ver116_e_project_inputs_fetch_puts_the_file_in_inputs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from nanopnp.api.project import Project

    project = Project.create(tmp_path / "project")
    with databank(monkeypatch):
        fetched = project.inputs.fetch("2WCD")
        placed = project.inputs.fetch("2WCD", source="opm")
    assert fetched == project.root / "inputs" / "2wcd.cif.gz"
    assert fetched.read_bytes() == DEPOSITED_CIF.read_bytes()
    assert placed == project.root / "inputs" / "2wcd.opm.pdb.gz"
