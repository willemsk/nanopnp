"""The rebuilt workbench's entry point: `gui` serves its page and its plugins' channel."""

from __future__ import annotations

import http.client
import json
import os
from collections.abc import Callable, Iterator
from pathlib import Path
from urllib.parse import urlsplit

import pytest

from tests.gui.gui_server import CLI, _start, _stop, require_front_end

FIXTURE_PACKAGE = "nanopnp-fixture-plugin"
FIXTURE_SOURCE = """
from pathlib import Path

import numpy as np

from nanopnp.gui.workbench.interface import Arrays


def echo(context, text):
    return {"text": text, "project": None if context.project is None else context.project.name}


def grid(context):
    values = np.arange(100, dtype=np.float64)
    return Arrays({"title": "grid"}, {"points": values, "marks": values[:3]})


def touch(context, topic):
    context.changed(topic)
    return "touched"


def register(registrar):
    registrar.written_for(0)
    registrar.workbench_plugin(
        "fixture",
        Path(__file__).parent / "fixture_front",
        api=0,
        reads={"echo": echo, "grid": grid},
        writes={"touch": touch},
    )
"""


@pytest.fixture(scope="module")
def served(
    tmp_path_factory: pytest.TempPathFactory, extension_distribution: Callable[..., Path]
) -> Iterator[tuple[str, int, str]]:
    require_front_end()
    site = tmp_path_factory.mktemp("site")
    extension_distribution(site, package=FIXTURE_PACKAGE, version="1.0", source=FIXTURE_SOURCE)
    front = site / "fixture_front"
    front.mkdir()
    (front / "index.js").write_text("export default {};\n", encoding="utf-8")
    paths = [str(site), *filter(None, [os.environ.get("PYTHONPATH")])]
    with pytest.MonkeyPatch.context() as patch:
        patch.setenv("PYTHONPATH", os.pathsep.join(paths))
        config = tmp_path_factory.mktemp("config")
        process, found = _start("--state", "empty", entry=CLI, config=config)
    address = urlsplit(found.group(1))
    assert address.hostname is not None and address.port is not None
    yield address.hostname, address.port, address.query
    _stop(process)


def _get(
    host: str, port: int, path: str, cookie: str = "", **sent: str
) -> tuple[int, http.client.HTTPMessage, bytes]:
    connection = http.client.HTTPConnection(host, port, timeout=30)
    connection.request("GET", path, headers={"Cookie": cookie, **sent} if cookie else sent)
    answer = connection.getresponse()
    body = answer.read()
    connection.close()
    return answer.status, answer.headers, body


def test_gui_next_serves_the_host_and_a_plugins_read_write_and_event(
    served: tuple[str, int, str],
) -> None:
    host, port, query = served
    status, headers, page = _get(host, port, f"/?{query}")
    assert status == 200 and b'id="workbench"' in page
    cookie = headers["set-cookie"].split(";")[0]
    assert _get(host, port, "/")[0] == 403

    status, _, body = _get(host, port, "/api/plugins", cookie)
    listed = json.loads(body)
    assert status == 200 and listed["interface"] == 0
    names = [each["name"] for each in listed["plugins"]]
    assert names[0] == "about" and "fixture" in names and "frame" not in names
    assert listed["plugins"][0]["package"] == "nanopnp" and listed["plugins"][0]["error"] is None
    fixture = listed["plugins"][names.index("fixture")]
    assert (fixture["package"], fixture["version"], fixture["error"]) == (
        FIXTURE_PACKAGE,
        "1.0",
        None,
    )
    assert _get(host, port, "/plugins/fixture/index.js", cookie)[0] == 200
    assert _get(host, port, "/plugins/fixture/../../site", cookie)[0] == 404

    status, _, body = _get(host, port, "/api/read/fixture/echo?text=hello", cookie)
    assert status == 200 and json.loads(body) == {"value": {"text": "hello", "project": None}}
    status, _, body = _get(host, port, "/api/read/frame/project", cookie)
    assert status == 200 and json.loads(body)["value"]["name"] is None

    events = http.client.HTTPConnection(host, port, timeout=30)
    events.request("GET", "/api/events", headers={"Cookie": cookie})
    stream = events.getresponse()
    assert stream.status == 200
    assert stream.readline().startswith(b":")
    writing = http.client.HTTPConnection(host, port, timeout=30)
    writing.request(
        "POST",
        "/api/write/fixture/touch",
        body=json.dumps({"topic": "studies"}),
        headers={"Cookie": cookie, "Content-Type": "application/json"},
    )
    written = writing.getresponse()
    assert written.status == 200
    assert json.loads(written.read()) == {"value": "touched", "topics": ["studies"]}
    writing.close()
    lines: list[bytes] = []
    while len(lines) < 4:
        line = stream.readline().strip()
        if line and not line.startswith(b":"):
            lines.append(line)
    events.close()
    # The server's boot comes first, so that a page tells a restart from a stream opened again.
    assert lines[0] == b"event: boot"
    assert json.loads(lines[1].removeprefix(b"data:")).keys() == {"boot", "builds"}
    assert lines[2] == b"event: changed"
    assert json.loads(lines[3].removeprefix(b"data:")) == {"topics": ["studies"]}


def test_ver124_b_a_read_that_names_an_array_it_holds_is_answered_without_its_bytes(
    served: tuple[str, int, str],
) -> None:
    host, port, query = served
    cookie = _get(host, port, f"/?{query}")[1]["set-cookie"].split(";")[0]

    def read(held: str) -> tuple[dict[str, dict[str, object]], int]:
        status, _, body = _get(
            host, port, "/api/read/fixture/grid", cookie, **{"X-Nanopnp-Held": held}
        )
        assert status == 200
        length = int.from_bytes(body[:4], "little")
        lead = json.loads(body[4 : 4 + length])
        assert lead["head"] == {"title": "grid"}
        after = len(body) - (4 + length + -(4 + length) % 8)
        return {each["name"]: each for each in lead["arrays"]}, after

    whole, size = read("")
    assert size == 103 * 8
    spared, left = read(f"{whole['points']['key']},0123456789abcdef")
    assert (spared["points"]["offset"], left) == (None, 3 * 8)
    assert spared["points"]["key"] == whole["points"]["key"]
    assert spared["marks"]["offset"] == 0
    assert read("0123456789abcdef") == (whole, size)


def _post(
    host: str, port: int, path: str, values: dict[str, object], cookie: str
) -> tuple[int, dict[str, object]]:
    connection = http.client.HTTPConnection(host, port, timeout=60)
    connection.request(
        "POST",
        path,
        body=json.dumps(values),
        headers={"Cookie": cookie, "Content-Type": "application/json"},
    )
    answer = connection.getresponse()
    body = json.loads(answer.read())
    connection.close()
    return answer.status, body


def test_ver111_g_a_write_through_the_route_is_undone_by_the_frames_undo(
    tmp_path_factory: pytest.TempPathFactory,
) -> None:
    # A route that recorded no write, or recorded it over another project, would leave the
    # history empty and the model's file changed after the undo.
    require_front_end()
    process, found = _start(
        "--state", "charged-tube", entry=CLI, config=tmp_path_factory.mktemp("config")
    )
    try:
        address = urlsplit(found.group(1))
        assert address.hostname is not None and address.port is not None
        host, port = address.hostname, address.port
        cookie = _get(host, port, f"/?{address.query}")[1]["set-cookie"].split(";")[0]
        project = json.loads(_get(host, port, "/api/read/frame/project", cookie)[2])["value"]
        root = Path(project["root"])
        name = project["items"]["physics"][0]["name"]
        model = root / "models" / "physics" / f"{name}.yaml"
        before = model.read_bytes()
        status, written = _post(
            host,
            port,
            "/api/write/physics/set",
            {
                "root": str(root),
                "item": f"physics/{name}",
                "tool": "physics:electrolyte",
                "field": "electrolyte.temperature_K",
                "value": 310,
            },
            cookie,
        )
        assert status == 200
        assert "frame:history" in written["topics"]  # type: ignore[operator]
        assert model.read_bytes() != before
        steps = json.loads(_get(host, port, "/api/read/frame/history", cookie)[2])["value"]
        assert steps["undo"] == f"Temperature of physics model {name}"
        status, undone = _post(host, port, "/api/write/frame/undo", {"root": str(root)}, cookie)
        assert status == 200
        assert undone["value"] == {
            "label": f"Temperature of physics model {name}",
            "item": f"physics/{name}",
            "path": "electrolyte.temperature_K",
            "tool": None,
            "values": ["310\u202fK", "298.1\u202fK"],
        }
        assert model.read_bytes() == before
        steps = json.loads(_get(host, port, "/api/read/frame/history", cookie)[2])["value"]
        assert steps == {"undo": None, "redo": f"Temperature of physics model {name}"}
        status, opened = _post(
            host, port, "/api/write/frame/open-project", {"path": str(root)}, cookie
        )
        assert status == 200
        assert "frame:history" in opened["topics"]  # type: ignore[operator]
    finally:
        _stop(process)
