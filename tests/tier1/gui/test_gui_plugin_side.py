"""A plugin's Python side on the rebuilt workbench: its suites, kinds, settings and terms listed."""

from __future__ import annotations

import hashlib
import http.client
import json
import os
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any, cast
from urllib.parse import urlsplit

import pytest
import yaml

from nanopnp.gui.workbench.events import UNSENT_MOST, Events, Message
from tests import REPOSITORY
from tests.gui.gui_server import CLI, _start, _stop, require_front_end, run_apart, until
from tests.tier1.gui.test_gui_workbench import _get, _post

PACKAGE = "nanopnp-probe-plugin"
JOB_WAIT_S = 30.0
SOURCE = """
import hashlib
import threading
import time
from pathlib import Path

from nanopnp.core.errors import InvalidValueError
from nanopnp.core.plugins import PluginKind, PluginSetting, PluginSuite, PluginTerm

RELEASE = threading.Event()
KEPT = []


def note(body):
    if not isinstance(body.get("count"), int):
        raise ValueError("count: Input should be a valid integer.")
    return body


def setting(context, name):
    return context.setting(name)


def work_of(kind):
    def work(job):
        if kind == "refuse":
            raise InvalidValueError("The probe's count is refused.")
        if kind == "stream":
            job.send("probe:count", {"n": 7})
            return
        if kind == "wait":
            job.steps(1, 3)
            while not job.cancelled:
                time.sleep(0.02)  # noqa: TID251 - the job's cancel, polled; jobs offer no wait
            return
        job.steps(2, 3)
        job.say("counting")
        RELEASE.wait(30)
        job.steps(3, 3)

    return work


def queue(context, kind):
    RELEASE.clear()
    return context.queue(f"Probe {kind}", work_of(kind))


def release(context):
    RELEASE.set()


def send(context, size):
    context.send("probe:big", "x" * int(size))


def take(context, file, note=""):
    KEPT.append(file)
    digest = hashlib.sha256()
    source = file.open()
    for chunk in iter(lambda: source.read(1 << 20), b""):
        digest.update(chunk)
    return {"name": file.name, "size": file.size, "sha256": digest.hexdigest(), "note": note}


def closed(context):
    return KEPT[-1].closed


def tab(context, file=None, root=None):
    return context.tab


def register(registrar):
    registrar.written_for(0)
    registrar.workbench_plugin(
        "probe",
        Path(__file__).parent / "probe_front",
        api=0,
        title="Probe",
        reads={"setting": setting, "closed": closed, "tab": tab},
        writes={"queue": queue, "release": release, "send": send, "take": take, "tab": tab},
        suites=[PluginSuite("probe", "Probe", "use", "notes.svg", "probe:note")],
        kinds=[
            PluginKind(
                "probe:note", "Notes", "note", "notes", "notes.svg", "probe",
                model=note, template={"count": 1},
            )
        ],
        settings=[
            PluginSetting(
                "count-to", "Count to", "How far a count goes.", "number", 10,
                minimum=1, maximum=1000,
            )
        ],
        terms=[PluginTerm("Probe note", "A note the probe keeps.")],
    )
"""

OWN_SUITES = ["library", "molecular", "meso", "continuum", "physics", "study", "analysis"]


@dataclass(frozen=True)
class Served:
    host: str
    port: int
    cookie: str
    config: Path

    def read(self, plugin: str, name: str, query: str = "") -> object:
        status, _, body = _get(
            self.host, self.port, f"/api/read/{plugin}/{name}{query}", self.cookie
        )
        assert status == 200, body
        return json.loads(body)["value"]

    def write(self, plugin: str, name: str, values: dict[str, object]) -> object:
        status, body = _post(
            self.host, self.port, f"/api/write/{plugin}/{name}", values, self.cookie
        )
        assert status == 200, body
        return body["value"]


@pytest.fixture(scope="module")
def served(
    tmp_path_factory: pytest.TempPathFactory, extension_distribution: Callable[..., Path]
) -> Iterator[Served]:
    require_front_end()
    site = tmp_path_factory.mktemp("site")
    extension_distribution(site, package=PACKAGE, version="1.0", source=SOURCE)
    front = site / "probe_front"
    front.mkdir()
    (front / "index.js").write_text("export default {};\n", encoding="utf-8")
    config = tmp_path_factory.mktemp("config")
    # A value of a plugin no longer installed, which a save must keep.
    (config / "workbench.yaml").write_text("gone.level: 7\n", encoding="utf-8")
    paths = [str(site), *filter(None, [os.environ.get("PYTHONPATH")])]
    with pytest.MonkeyPatch.context() as patch:
        patch.setenv("PYTHONPATH", os.pathsep.join(paths))
        process, found = _start("--state", "charged-tube", entry=CLI, config=config)
    try:
        address = urlsplit(found.group(1))
        assert address.hostname is not None and address.port is not None
        headers = _get(address.hostname, address.port, f"/?{address.query}")[1]
        cookie = headers["set-cookie"].split(";")[0]
        yield Served(address.hostname, address.port, cookie, config)
    finally:
        _stop(process)


def _listing(served: Served) -> dict[str, list[dict[str, object]]]:
    status, _, body = _get(served.host, served.port, "/api/plugins", served.cookie)
    assert status == 200
    listed: dict[str, list[dict[str, object]]] = json.loads(body)
    return listed


def test_ver113_f_the_listing_names_the_own_suites_in_the_bars_order_then_a_plugins(
    served: Served,
) -> None:
    suites = _listing(served)["suites"]
    assert [each["id"] for each in suites] == [*OWN_SUITES, "probe"]
    kinds = {each["id"]: each["kind"] for each in suites}
    assert kinds == {
        "library": None,
        "molecular": "molecular",
        "meso": "continuum",
        "continuum": "continuum",
        "physics": "physics",
        "study": "study",
        "analysis": None,
        "probe": "probe:note",
    }
    assert suites[-1]["plugin"] == "probe" and suites[-1]["icon"] == "notes.svg"


def test_ver113_f_the_listing_names_each_kind_and_its_plugin(served: Served) -> None:
    kinds = {each["kind"]: each for each in _listing(served)["kinds"]}
    assert list(kinds) == ["molecular", "continuum", "physics", "study", "probe:note"]
    assert kinds["probe:note"]["plugin"] == "probe" and kinds["probe:note"]["one"] == "note"
    plugins = {each["name"]: each for each in _listing(served)["plugins"]}
    assert plugins["probe"]["title"] == "Probe"


def test_ver113_f_the_frames_project_read_lists_the_plugins_kind(served: Served) -> None:
    project = served.read("frame", "project")
    assert isinstance(project, dict)
    assert list(project["items"]) == ["molecular", "continuum", "physics", "study", "probe:note"]


def test_ver113_j_a_plugins_setting_is_listed_in_its_section_and_read_by_its_context(
    served: Served,
) -> None:
    listed = served.read("frame", "settings")
    assert isinstance(listed, list)
    found = {each["id"]: each for each in listed}
    assert found["probe.count-to"]["section_title"] == "Probe"
    assert found["probe.count-to"]["value"] == 10
    assert served.read("probe", "setting", "?name=count-to") == 10
    served.write("frame", "setting", {"id": "probe.count-to", "value": 25})
    assert served.read("probe", "setting", "?name=count-to") == 25


def test_ver113_j_a_value_of_no_registered_plugin_is_written_back_by_a_save(
    served: Served,
) -> None:
    served.write("frame", "setting", {"id": "density", "value": "compact"})
    saved = yaml.safe_load((served.config / "workbench.yaml").read_text(encoding="utf-8"))
    assert saved["gone.level"] == 7 and saved["density"] == "compact"


def test_ver113_j_a_plugins_term_is_listed_by_the_glossary(served: Served) -> None:
    terms = served.read("frame", "glossary")
    assert isinstance(terms, list)
    assert {
        "id": "probe:probe-note",
        "name": "Probe note",
        "meaning": "A note the probe keeps.",
    } in terms


def _entry(served: Served, number: int) -> dict[str, object]:
    queue = served.read("frame", "queue")
    assert isinstance(queue, dict)
    found: dict[str, object] = next(each for each in queue["entries"] if each["number"] == number)
    return found


def _until(served: Served, number: int, ended: bool) -> dict[str, object]:
    # The pump moves an ended job on its next tick, a quarter of a second; a running job is
    # taken once it has said its steps.
    found: list[dict[str, object]] = []

    def reached() -> bool:
        entry = _entry(served, number)
        found[:] = [entry]
        if ended:
            return entry["status"] in ("done", "failed")
        return entry["status"] == "running" and entry["steps"] is not None

    until(reached, f"the job {number} {'ending' if ended else 'running'}", JOB_WAIT_S)
    return found[0]


def test_ver113_g_a_job_is_listed_with_its_steps_while_it_runs_and_ends_done(
    served: Served,
) -> None:
    number = served.write("probe", "queue", {"kind": "count"})
    assert isinstance(number, int)
    running = _until(served, number, ended=False)
    served.write("probe", "release", {})
    ended = _until(served, number, ended=True)
    assert running["steps"] == {"done": 2, "of": 3} and running["progress"] == "counting"
    assert (ended["status"], ended["cause"], ended["again"]) == ("done", None, False)


def test_ver113_g_a_job_cancelled_while_it_runs_ends_dropped_once_its_work_returns(
    served: Served,
) -> None:
    number = served.write("probe", "queue", {"kind": "wait"})
    assert isinstance(number, int)
    _until(served, number, ended=False)
    served.write("frame", "drop", {"entry": number})
    ended = _until(served, number, ended=True)
    assert (ended["status"], ended["cause"], ended["again"]) == ("failed", "dropped", False)


def test_ver113_g_a_job_that_raises_a_refusal_ends_blocked_and_offers_no_retry(
    served: Served,
) -> None:
    number = served.write("probe", "queue", {"kind": "refuse"})
    assert isinstance(number, int)
    ended = _until(served, number, ended=True)
    assert (ended["status"], ended["cause"], ended["again"]) == ("failed", "refused", False)


def test_ver113_h_a_message_a_job_sends_from_its_thread_arrives_as_a_stream_event(
    served: Served,
) -> None:
    events = http.client.HTTPConnection(served.host, served.port, timeout=30)
    events.request("GET", "/api/events", headers={"Cookie": served.cookie})
    stream = events.getresponse()
    assert stream.status == 200 and stream.readline().startswith(b":")
    served.write("probe", "queue", {"kind": "stream"})
    named = b""
    while named != b"event: stream":
        named = stream.readline().strip()
    data = stream.readline().strip()
    events.close()
    assert json.loads(data.removeprefix(b"data:")) == {"channel": "probe:count", "data": {"n": 7}}


def test_ver113_h_a_stream_message_over_1_mb_is_refused(served: Served) -> None:
    status, body = _post(
        served.host, served.port, "/api/write/probe/send", {"size": 1_100_000}, served.cookie
    )
    assert status == 422 and "1,048,576 bytes" in str(body["refusal"])


def test_ver113_h_a_page_with_1000_events_unsent_queues_no_stream_but_a_change() -> None:
    async def heard() -> list[Message]:
        events = Events()
        stream = events.stream()
        assert await anext(stream) == Message()
        for n in range(UNSENT_MOST + 1):
            events.send("probe", "probe:count", n)
        events.publish(["frame:queue"])
        found = [await anext(stream) for _ in range(UNSENT_MOST + 1)]
        events.close()
        found += [message async for message in stream]
        return found

    found = run_apart(heard)
    assert [message.data for message in found[:UNSENT_MOST]] == list(range(UNSENT_MOST))
    assert found[UNSENT_MOST:] == [Message(topics=("frame:queue",))]


def _multipart(values: dict[str, object], name: str, data: bytes) -> tuple[bytes, str]:
    boundary = "nanopnp-probe-boundary"
    head = (
        f'--{boundary}\r\nContent-Disposition: form-data; name="values"\r\n\r\n'
        f"{json.dumps(values)}\r\n--{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; filename="{name}"\r\n'
        "Content-Type: application/octet-stream\r\n\r\n"
    ).encode()
    return head + data + f"\r\n--{boundary}--\r\n".encode(), boundary


def test_ver113_i_a_70_mb_file_sent_as_a_part_reaches_the_write_whole_and_is_closed_after(
    served: Served,
) -> None:
    # Not a repeated byte: a part cut or doubled at a chunk's edge changes the digest.
    data = hashlib.shake_256(b"nanopnp").digest(70 * 1024 * 1024)
    body, boundary = _multipart({"note": "kept"}, "big.bin", data)
    connection = http.client.HTTPConnection(served.host, served.port, timeout=120)
    connection.request(
        "POST",
        "/api/write/probe/take",
        body=body,
        headers={
            "Cookie": served.cookie,
            "Content-Type": f"multipart/form-data; boundary={boundary}",
        },
    )
    answer = connection.getresponse()
    written = json.loads(answer.read())
    connection.close()
    assert answer.status == 200, written
    assert written["value"] == {
        "name": "big.bin",
        "size": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "note": "kept",
    }
    assert served.read("probe", "closed") is True


TAB = "5f0c1d2e-tab-one"


def _sent(served: Served, method: str, path: str, body: bytes, headers: dict[str, str]) -> object:
    connection = http.client.HTTPConnection(served.host, served.port, timeout=30)
    connection.request(
        method, path, body=body or None, headers={"Cookie": served.cookie, **headers}
    )
    answer = connection.getresponse()
    read = json.loads(answer.read())
    connection.close()
    assert answer.status == 200, read
    return read["value"]


def test_ver118_l_a_read_a_json_write_and_a_file_write_hand_the_tab_to_the_handler(
    served: Served,
) -> None:
    # A tab lost on one route would show one tab's picks in every other.
    tabbed = {"X-Nanopnp-Tab": TAB}
    assert _sent(served, "GET", "/api/read/probe/tab", b"", tabbed) == TAB
    json_body = json.dumps({}).encode()
    json_headers = {**tabbed, "Content-Type": "application/json"}
    assert _sent(served, "POST", "/api/write/probe/tab", json_body, json_headers) == TAB
    body, boundary = _multipart({}, "small.bin", b"probe")
    parts = {**tabbed, "Content-Type": f"multipart/form-data; boundary={boundary}"}
    assert _sent(served, "POST", "/api/write/probe/tab", body, parts) == TAB


def test_ver118_l_a_call_sent_without_a_tab_answers_the_empty_tab(served: Served) -> None:
    assert served.read("probe", "tab") == ""
    assert served.write("probe", "tab", {}) == ""


def test_ver126_p_a_write_marked_with_an_earlier_project_of_the_folder_is_refused(
    served: Served, tmp_path: Path
) -> None:
    # The folder alone let a tab whose event stream was cut write into the project made in place of
    # the one it shows. The file route is the browser's upload, which sends its headers apart.
    def project() -> dict[str, Any]:
        return cast("dict[str, Any]", served.read("frame", "project"))

    def write(values: dict[str, object], mark: str | None) -> list[tuple[int, object]]:
        marked = {} if mark is None else {"X-Nanopnp-Made": mark}
        body, boundary = _multipart(values, "small.bin", b"probe")
        answers = []
        for sent, kind in (
            (json.dumps(values).encode(), "application/json"),
            (body, f"multipart/form-data; boundary={boundary}"),
        ):
            connection = http.client.HTTPConnection(served.host, served.port, timeout=30)
            headers = {"Cookie": served.cookie, "Content-Type": kind, **marked}
            connection.request("POST", "/api/write/probe/tab", body=sent, headers=headers)
            answer = connection.getresponse()
            answers.append((answer.status, json.loads(answer.read()).get("refusal")))
            connection.close()
        return answers

    taken: list[tuple[int, object]] = [(200, None)] * 2
    refused: list[tuple[int, object]] = [(422, "This tab shows another project. Reload it.")] * 2
    before = project()
    root = str(tmp_path / "made")
    served.write("frame", "new-project", {"path": root})
    try:
        mark = project()["made"]
        assert write({"root": root}, mark) == taken
        assert write({"root": root}, "0" * 32) == refused
        assert write({"root": root}, "none") == refused, "a page of a project only opened here"
        assert write({"root": root}, None) == taken, "a script names the folder alone"
        assert write({}, "none") == taken, "a write of no project, as one that opens another"
    finally:
        served.write("frame", "open-project", {"path": before["root"]})
    assert "made" not in project()
    # After a restart the server knows no mark, and the page's project is the one it holds.
    assert write({"root": before["root"]}, mark) == taken


# Kept out of the example's browser tests, so that the push gate finds a copy left behind.
def test_ver101_h_the_examples_interface_file_is_the_workbenchs() -> None:
    copy = REPOSITORY / "examples" / "plugin" / "src" / "workbench-api.d.ts"
    interface = REPOSITORY / "web" / "src" / "workbench-api.d.ts"
    assert copy.read_bytes() == interface.read_bytes()
