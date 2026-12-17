"""A plugin's Python side on the rebuilt workbench: its suites, kinds, settings and terms listed."""

from __future__ import annotations

import json
import os
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit

import pytest
import yaml
from gui_server import CLI, _start, _stop, require_front_end
from test_gui_workbench import _get, _post

PACKAGE = "nanopnp-probe-plugin"
SOURCE = """
from pathlib import Path

from nanopnp.core.plugins import PluginKind, PluginSetting, PluginSuite, PluginTerm


def note(body):
    if not isinstance(body.get("count"), int):
        raise ValueError("count: Input should be a valid integer.")
    return body


def setting(context, name):
    return context.setting(name)


def register(registrar):
    registrar.written_for(0)
    registrar.workbench_plugin(
        "probe",
        Path(__file__).parent / "probe_front",
        api=0,
        title="Probe",
        reads={"setting": setting},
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

OWN_SUITES = ["molecular", "meso", "continuum", "physics", "study", "analysis"]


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
