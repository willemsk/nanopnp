"""VER-101: a workbench plugin built apart loads, and a failed one is refused by name."""

from __future__ import annotations

import hashlib
import os
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

import pytest
from test_gui_screens import CLI, _launch, _start, _stop
from test_gui_workbench import require_front_end

from nanopnp.gui.workbench.app import STATIC

READY_WAIT_MS = 60_000
READY = "() => window.__nanopnp && (window.__nanopnp.ready || window.__nanopnp.error !== null)"

THROWS = "the fixture throws as it starts"

# name -> (interface version registered, its module's source or None where it is missing)
FIXTURES: dict[str, tuple[int, str | None]] = {
    "thrower": (
        0,
        f"""export default {{
  name: "thrower",
  api: 0,
  activate(workbench) {{
    workbench.commands.register({{
      id: "thrower:boom", label: "Boom", keys: ["Accel Shift B"], run() {{}},
    }});
    throw new Error("{THROWS}");
  }},
}};
""",
    ),
    "future": (1, 'export default { name: "future", api: 1, activate() {} };\n'),
    "absent": (0, None),
}


def _source(name: str, api: int) -> str:
    return f"""
from pathlib import Path


def register(registrar):
    registrar.written_for(0)
    registrar.workbench_plugin("{name}", Path(__file__).parent / "{name}_front", api={api})
"""


@dataclass(frozen=True)
class Loaded:
    origin: str
    state: dict[str, Any]
    rows: dict[str, str]
    panel: dict[str, str | None]
    requests: list[str]
    before: dict[str, str]
    after: dict[str, str]


def _hashes() -> dict[str, str]:
    return {
        path.relative_to(STATIC).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(STATIC.rglob("*"))
        if path.is_file()
    }


def _install(site: Path, write: Callable[..., Path]) -> None:
    for name, (api, module) in FIXTURES.items():
        write(
            site,
            package=f"nanopnp-fixture-{name}",
            version="1.0",
            source=_source(name, api),
        )
        front = site / f"{name}_front"
        front.mkdir()
        if module is not None:
            (front / "index.js").write_text(module, encoding="utf-8")


@pytest.fixture(scope="module")
def loaded(
    tmp_path_factory: pytest.TempPathFactory, extension_distribution: Callable[..., Path]
) -> Loaded:
    require_front_end()
    before = _hashes()
    site = tmp_path_factory.mktemp("site")
    _install(site, extension_distribution)
    paths = [str(site), *filter(None, [os.environ.get("PYTHONPATH")])]
    with pytest.MonkeyPatch.context() as patch:
        patch.setenv("PYTHONPATH", os.pathsep.join(paths))
        config = tmp_path_factory.mktemp("config")
        process, found = _start("--next", "--state", "empty", entry=CLI, config=config)
    handle, browser = _launch()
    try:
        url = found.group(1)
        parts = urlsplit(url)
        origin = f"{parts.scheme}://{parts.netloc}"
        page = browser.new_page(viewport={"width": 1280, "height": 800})
        errors: list[str] = []
        requests: list[str] = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("request", lambda request: requests.append(request.url))
        page.goto(url)
        page.wait_for_function(READY, timeout=READY_WAIT_MS)
        state = page.evaluate(
            "() => ({ error: window.__nanopnp.error, ...window.__nanopnp.state() })"
        )
        if state["error"] is not None or errors:
            pytest.fail(f"the workbench failed to start: {state['error']} {errors}")
        rows = {
            row.get_attribute("data-plugin") or "": row.inner_text()
            for row in page.locator("tr[data-plugin]").all()
        }
        panel = page.evaluate(
            """() => {
              const node = document.querySelector('[data-view-kind="about:plugins"]');
              const label = node && document.getElementById(node.getAttribute("aria-labelledby"));
              return { role: node && node.getAttribute("role"), label: label && label.textContent };
            }"""
        )
        page.close()
    finally:
        browser.close()
        handle.stop()
        _stop(process)
    return Loaded(origin, state, rows, panel, requests, before, _hashes())


def _plugin(loaded: Loaded, name: str) -> dict[str, Any]:
    by_name = {each["name"]: each for each in loaded.state["plugins"]}
    assert name in by_name, f"{name} is not listed: {sorted(by_name)}"
    return dict(by_name[name])


def test_ver101_the_workbenchs_own_plugin_loads_and_lists_the_plugins(loaded: Loaded) -> None:
    assert _plugin(loaded, "about")["error"] is None
    assert loaded.state["activeView"] == "about:plugins"
    assert set(loaded.rows) == {"about", *FIXTURES}


def test_ver101_b_a_views_panel_is_named_by_the_title_its_kind_returns(loaded: Loaded) -> None:
    assert loaded.panel == {"role": "tabpanel", "label": "Plugins"}


def test_ver101_c_the_built_front_end_is_the_same_with_plugins_installed(loaded: Loaded) -> None:
    assert loaded.after == loaded.before


def test_ver101_d_no_request_leaves_the_servers_origin(loaded: Loaded) -> None:
    outside = [url for url in loaded.requests if not url.startswith(f"{loaded.origin}/")]
    assert loaded.requests and outside == []


def test_ver101_e_a_plugin_that_throws_as_it_starts_is_refused_by_name(loaded: Loaded) -> None:
    error = _plugin(loaded, "thrower")["error"]
    assert error is not None and THROWS in error
    assert "Refused" in loaded.rows["thrower"] and THROWS in loaded.rows["thrower"]


def test_ver101_e_the_command_a_refused_plugin_registered_is_not_listed(loaded: Loaded) -> None:
    assert "about:open" in loaded.state["commands"]
    assert "thrower:boom" not in loaded.state["commands"]


def test_ver101_f_a_plugin_for_interface_1_is_refused_by_name(loaded: Loaded) -> None:
    error = _plugin(loaded, "future")["error"]
    assert error is not None and "interface 1" in error
    assert "Refused" in loaded.rows["future"] and "interface 1" in loaded.rows["future"]


def test_ver101_g_a_plugin_whose_module_is_missing_is_refused_by_name(loaded: Loaded) -> None:
    error = _plugin(loaded, "absent")["error"]
    assert error is not None and "index.js is missing" in error
    assert "Refused" in loaded.rows["absent"] and "index.js is missing" in loaded.rows["absent"]
