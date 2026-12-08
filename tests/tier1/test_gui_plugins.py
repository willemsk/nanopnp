"""VER-101: a workbench plugin built apart loads, and a failed one is refused by name."""

from __future__ import annotations

import hashlib
import os
import zipfile
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

import pytest
from test_gui_screens import CLI, _launch, _start, _stop
from test_gui_workbench import require_front_end

from nanopnp.gui.workbench.app import STATIC

EXAMPLE = Path(__file__).resolve().parents[2] / "examples" / "plugin"
INTERFACE_FILE = Path(__file__).resolve().parents[2] / "web" / "src" / "workbench-api.d.ts"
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
    panels: dict[str, dict[str, str | None]]
    summary: dict[str, Any]
    shown: dict[str, str]
    requests: list[str]
    before: dict[str, str]
    after: dict[str, str]
    plotted: dict[str, Any]
    plot_read: dict[str, Any]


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


# The example's wheel, which `uv run just web` builds; skipped or failed as the front end is.
def _example_wheel() -> Path:
    wheels = sorted((EXAMPLE / "dist").glob("*.whl"))
    if wheels:
        return wheels[-1]
    message = f"the example plugin's wheel is not built ({EXAMPLE / 'dist'}): run `uv run just web`"
    if os.environ.get("NANOPNP_REQUIRE_BROWSER") == "1":
        pytest.fail(f"NANOPNP_REQUIRE_BROWSER=1 and {message}")
    pytest.skip(message)


# The panel of the first view of a kind: its role, and the text of what names and describes it.
PANEL = """(kind) => {
  const node = document.querySelector(`[data-view-kind="${kind}"]`);
  const text = (name) => {
    const id = node && node.getAttribute(name);
    const found = id && document.getElementById(id);
    return found ? found.textContent : null;
  };
  return node && {
    role: node.getAttribute("role"),
    label: text("aria-labelledby"),
    description: text("aria-describedby"),
  };
}"""
SHOWN = "[data-view-kind='example:summary'] [data-field]"
DRAWN = "(id) => id !== null && (window.__nanopnp.state().revs[id] ?? 0) >= 1"
PLOTTED = """(id) => {
  const panel = [...document.querySelectorAll("[data-view-id]")]
    .find((node) => node.dataset.viewId === id);
  const graph = panel.querySelector(".js-plotly-plot");
  return { id, x: graph.data[0].x, y: graph.data[0].y };
}"""


@pytest.fixture(scope="module")
def loaded(
    tmp_path_factory: pytest.TempPathFactory, extension_distribution: Callable[..., Path]
) -> Loaded:
    require_front_end()
    wheel = _example_wheel()
    before = _hashes()
    site = tmp_path_factory.mktemp("site")
    with zipfile.ZipFile(wheel) as archive:
        archive.extractall(site)
    _install(site, extension_distribution)
    paths = [str(site), *filter(None, [os.environ.get("PYTHONPATH")])]
    with pytest.MonkeyPatch.context() as patch:
        patch.setenv("PYTHONPATH", os.pathsep.join(paths))
        config = tmp_path_factory.mktemp("config")
        process, found = _start("--state", "empty", entry=CLI, config=config)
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
        page.evaluate("() => window.__nanopnp.execute('workspace:show-plugins')")
        page.wait_for_selector("tr[data-plugin]", timeout=READY_WAIT_MS)
        state["activeView"] = page.evaluate("() => window.__nanopnp.state().activeView")
        rows = {
            row.get_attribute("data-plugin") or "": row.inner_text()
            for row in page.locator("tr[data-plugin]").all()
        }
        page.evaluate("() => window.__nanopnp.execute('example:open')")
        page.wait_for_selector(f"{SHOWN}[data-field='nanopnp']", timeout=READY_WAIT_MS)
        shown = {
            element.get_attribute("data-field") or "": element.inner_text()
            for element in page.locator(SHOWN).all()
        }
        summary = page.evaluate(
            "async () => (await (await fetch('api/read/example/summary')).json()).value"
        )
        panels = {kind: page.evaluate(PANEL, kind) for kind in ("about:plugins", "example:summary")}
        page.evaluate("() => window.__nanopnp.execute('example:plot')")
        plot_id = page.evaluate("() => window.__nanopnp.state().activeView")
        page.wait_for_function(DRAWN, arg=plot_id, timeout=READY_WAIT_MS)
        plotted = page.evaluate(PLOTTED, plot_id)
        plot_read = page.evaluate(
            "async () => (await (await fetch('api/read/example/debye?valence=1')).json()).value"
        )
        page.close()
    finally:
        browser.close()
        handle.stop()
        _stop(process)
    return Loaded(
        origin, state, rows, panels, summary, shown, requests, before, _hashes(), plotted, plot_read
    )


def _plugin(loaded: Loaded, name: str) -> dict[str, Any]:
    by_name = {each["name"]: each for each in loaded.state["plugins"]}
    assert name in by_name, f"{name} is not listed: {sorted(by_name)}"
    return dict(by_name[name])


def test_ver101_the_workbenchs_own_plugin_lists_every_plugin_in_its_named_panel(
    loaded: Loaded,
) -> None:
    assert _plugin(loaded, "about")["error"] is None
    assert loaded.state["activeView"] == "about:plugins"
    assert set(loaded.rows) == {"about", "views", "example", *FIXTURES}
    assert loaded.panels["about:plugins"] == {
        "role": "tabpanel",
        "label": "Plugins",
        "description": None,
    }


def test_ver101_a_the_example_loads_its_view_shows_its_read_and_its_command_is_listed(
    loaded: Loaded,
) -> None:
    assert _plugin(loaded, "example")["error"] is None
    project = loaded.summary["project"]
    assert loaded.shown["nanopnp"] == loaded.summary["nanopnp"]
    assert loaded.shown["project"] == ("No project is open" if project is None else project)
    assert "example:open" in loaded.state["commands"]


def test_ver101_b_the_examples_panel_is_named_by_its_title_and_described_by_its_keys(
    loaded: Loaded,
) -> None:
    panel = loaded.panels["example:summary"]
    source = (EXAMPLE / "src" / "index.ts").read_text(encoding="utf-8")
    assert panel["role"] == "tabpanel" and panel["label"] == "Example summary"
    assert panel["description"] and f'keys: "{panel["description"]}"' in source


def test_ver101_the_examples_command_opens_the_shared_plot_over_its_own_read(
    loaded: Loaded,
) -> None:
    series = loaded.plot_read["series"][0]
    assert loaded.plotted["id"].startswith("views:plot?")
    assert series["x"] and loaded.plotted["x"] == series["x"]
    assert loaded.plotted["y"] == series["y"]


def test_ver101_c_the_built_front_end_is_the_same_with_plugins_installed(loaded: Loaded) -> None:
    assert loaded.after == loaded.before


def test_ver101_d_no_request_leaves_the_servers_origin(loaded: Loaded) -> None:
    outside = [url for url in loaded.requests if not url.startswith(f"{loaded.origin}/")]
    assert loaded.requests and outside == []


def test_ver101_e_a_plugin_that_throws_as_it_starts_is_refused_and_its_command_gone(
    loaded: Loaded,
) -> None:
    error = _plugin(loaded, "thrower")["error"]
    assert error is not None and THROWS in error
    assert "Refused" in loaded.rows["thrower"] and THROWS in loaded.rows["thrower"]
    assert "thrower:boom" not in loaded.state["commands"]
    assert _plugin(loaded, "example")["error"] is None


def test_ver101_f_a_plugin_for_interface_1_is_refused_by_name(loaded: Loaded) -> None:
    error = _plugin(loaded, "future")["error"]
    assert error is not None and "interface 1" in error
    assert "Refused" in loaded.rows["future"] and "interface 1" in loaded.rows["future"]
    assert _plugin(loaded, "example")["error"] is None


def test_ver101_g_a_plugin_whose_module_is_missing_is_refused_by_name(loaded: Loaded) -> None:
    error = _plugin(loaded, "absent")["error"]
    assert error is not None and "index.js is missing" in error
    assert "Refused" in loaded.rows["absent"] and "index.js is missing" in loaded.rows["absent"]
    assert _plugin(loaded, "example")["error"] is None


def test_ver101_h_the_examples_interface_file_is_the_workbenchs(loaded: Loaded) -> None:
    copy = EXAMPLE / "src" / "workbench-api.d.ts"
    assert copy.read_bytes() == INTERFACE_FILE.read_bytes()
