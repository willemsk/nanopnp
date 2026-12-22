"""The notebook servers of *Open in Marimo* and the write that starts one (VER-115 (k))."""

from __future__ import annotations

import http.client
import json
import shutil
import sys
from pathlib import Path
from urllib.parse import urlsplit

import pytest

from nanopnp.api.project import Project
from nanopnp.core.stages import MissingExtraError
from nanopnp.gui.web.states import SOLVED
from nanopnp.gui.workbench.interface import Context
from nanopnp.gui.workbench.notebooks import STOP_S, Notebooks, marimo_installed
from nanopnp.gui.workbench.suites.analysis import AnalysisSide
from nanopnp.io.project import NOTEBOOKS_FOLDER
from tests.gui.gui_server import _start, _stop, fixture_project, require_front_end, until
from tests.tier1.gui.test_gui_history import Bench

psutil = pytest.importorskip("psutil")
# Not imported here: on Windows Marimo's import sets an event loop that starts no process, and every
# browser test collected in the same process then fails.
pytestmark = pytest.mark.skipif(not marimo_installed(), reason="could not import 'marimo'")

PLANTED = "raise SystemExit('planted')\n"

NOTEBOOK = """import marimo

app = marimo.App()


@app.cell
def _():
    1
    return


if __name__ == "__main__":
    app.run()
"""


def _request(port: int, path: str, cookie: str = "") -> http.client.HTTPResponse:
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    connection.request("GET", path, headers={"Cookie": cookie} if cookie else {})
    answer = connection.getresponse()
    answer.read()
    connection.close()
    return answer


def _refuses(port: int) -> bool:
    try:
        _request(port, "/health")
    except ConnectionRefusedError:
        return True
    return False


def test_ver115_k_a_notebook_server_serves_by_its_token_alone_once_and_ends_at_its_stop(
    tmp_path: Path,
) -> None:
    root = tmp_path / "project"
    (root / NOTEBOOKS_FOLDER).mkdir(parents=True)
    (root / NOTEBOOKS_FOLDER / "a.py").write_text(NOTEBOOK, encoding="utf-8")
    # A module of a received project, named as one Marimo imports, ran before any notebook opened.
    (root / NOTEBOOKS_FOLDER / "click.py").write_text(PLANTED, encoding="utf-8")
    notebooks = Notebooks()
    try:
        address = notebooks.address(root, "a.py")
        # Started once for two calls: the same server, by its port, its token and its process.
        assert notebooks.address(root, "a.py") == address
        parts = urlsplit(address)
        assert parts.hostname == "127.0.0.1" and parts.port is not None
        port = parts.port
        token = dict(pair.split("=") for pair in parts.query.split("&"))["access_token"]
        # The command lines as read once: another worker's zombie or a process not ours to
        # read answers None there, where calling cmdline() on it would raise.
        processes = [
            p for p in psutil.process_iter(["cmdline"]) if str(port) in (p.info["cmdline"] or [])
        ]
        # One server, and on Windows two processes: a virtual environment's python.exe starts the
        # Python it stands for, with its own arguments.
        held = {process.pid for process in processes}
        assert len([process for process in processes if process.ppid() not in held]) == 1
        assert not any(token in part for process in processes for part in process.info["cmdline"])

        health = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
        health.request("GET", "/health")
        answer = health.getresponse()
        assert answer.status == 200 and json.loads(answer.read())["status"] == "healthy"
        health.close()

        # The token is taken as a cookie, with which the named file's page is served.
        given = _request(port, f"/?{parts.query}")
        assert given.status in (302, 303, 307)
        cookie = "; ".join(c.split(";")[0] for c in given.headers.get_all("Set-Cookie") or [])
        assert cookie
        assert _request(port, "/?file=a.py", cookie).status == 200
        # Without the token, the login.
        refused = _request(port, "/?file=a.py")
        assert refused.status in (302, 303, 307)
        assert "login" in (refused.getheader("Location") or "")
    finally:
        notebooks.stop()
    # The stop waits for the process it started: on Windows the Python under it may still be ending.
    until(
        lambda: not any(process.is_running() for process in processes),
        "the notebook server's processes ended",
        STOP_S,
    )
    assert _refuses(port)


@pytest.fixture(scope="module")
def solved(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return fixture_project(tmp_path_factory, SOLVED)


def test_ver115_k_the_write_keeps_a_notebook_there_and_without_marimo_writes_nothing(
    solved: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tmp_path / "solved"
    shutil.copytree(solved, root)
    bench = Bench(root, SOLVED)
    analysis = AnalysisSide(bench.opened)
    # The tree's read writes the defaults' plot groups.
    analysis.tree(Context(project=bench.project))
    groups = [group.id for group in bench.project.results.read().plot_groups]
    kept, written, refused = groups[0], groups[1], groups[2]
    folder = root / NOTEBOOKS_FOLDER
    folder.mkdir()
    mine = b"# the user's own notebook\r\n"
    (folder / f"{kept}.py").write_bytes(mine)
    try:
        answer = analysis.notebook(Context(project=bench.project), str(root), kept)
        assert answer == {
            "address": bench.opened.notebooks.address(root, f"{kept}.py"),
            "file": f"{NOTEBOOKS_FOLDER}/{kept}.py",
        }
        assert (folder / f"{kept}.py").read_bytes() == mine
        analysis.notebook(Context(project=bench.project), str(root), written)
        assert (folder / f"{written}.py").read_text(encoding="utf-8") == (
            bench.project.results.notebook(written)
        )
    finally:
        bench.opened.notebooks.stop()

    monkeypatch.setitem(sys.modules, "marimo", None)
    with pytest.raises(MissingExtraError, match="'notebook' extra"):
        analysis.notebook(Context(project=bench.project), str(root), refused)
    assert not (folder / f"{refused}.py").exists()


def test_ver115_k_a_served_workbench_ends_the_notebook_server_its_write_started(
    solved: Path, tmp_path: Path
) -> None:
    require_front_end()
    root = tmp_path / "solved"
    shutil.copytree(solved, root)
    process, found = _start("--project", str(root), config=tmp_path / "config")
    try:
        address = urlsplit(found.group(1))
        assert address.port is not None
        host = http.client.HTTPConnection("127.0.0.1", address.port, timeout=60)
        host.request("GET", f"/?{address.query}")
        cookie = (host.getresponse().getheader("Set-Cookie") or "").split(";")[0]
        host.close()
        writing = http.client.HTTPConnection("127.0.0.1", address.port, timeout=60)
        writing.request("GET", "/api/read/analysis/tree", headers={"Cookie": cookie})
        writing.getresponse().read()
        group = Project.open(root).results.read().plot_groups[0].id
        writing.request(
            "POST",
            "/api/write/analysis/notebook",
            body=json.dumps({"root": str(root), "group": group}),
            headers={"Cookie": cookie, "Content-Type": "application/json"},
        )
        answer = writing.getresponse()
        body = json.loads(answer.read())
        writing.close()
        assert answer.status == 200, body
        notebook = urlsplit(body["value"]["address"])
        assert notebook.port is not None
        assert _request(notebook.port, "/health").status == 200
        assert (root / body["value"]["file"]).is_file()
    finally:
        _stop(process)
    until(lambda: _refuses(notebook.port), "the notebook server ended with the workbench", 10)
