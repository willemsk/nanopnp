"""VER-101: a workbench plugin built apart loads, and a failed one is refused by name."""

from __future__ import annotations

import hashlib
import os
import re
import zipfile
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any
from urllib.parse import urlsplit

import pytest
import yaml
from playwright.sync_api import expect

from nanopnp.gui.workbench.app import STATIC
from tests import REPOSITORY
from tests.gui.gui_server import CLI, _start, _stop, require_front_end, until

if TYPE_CHECKING:
    from playwright.sync_api import Browser, Page

EXAMPLE = REPOSITORY / "examples" / "plugin"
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


@pytest.fixture(scope="module")
def loaded(
    tmp_path_factory: pytest.TempPathFactory,
    extension_distribution: Callable[..., Path],
    browser: Browser,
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
    page = browser.new_page(viewport={"width": 1280, "height": 800})
    try:
        url = found.group(1)
        parts = urlsplit(url)
        origin = f"{parts.scheme}://{parts.netloc}"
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
    finally:
        page.close()
        _stop(process)
    return Loaded(origin, state, rows, panels, summary, shown, requests, before, _hashes())


def _plugin(loaded: Loaded, name: str) -> dict[str, Any]:
    by_name = {each["name"]: each for each in loaded.state["plugins"]}
    assert name in by_name, f"{name} is not listed: {sorted(by_name)}"
    return dict(by_name[name])


def test_ver101_the_workbenchs_own_plugin_lists_every_plugin_in_its_named_panel(
    loaded: Loaded,
) -> None:
    assert _plugin(loaded, "about")["error"] is None
    assert loaded.state["activeView"] == "about:plugins"
    assert set(loaded.rows) == {
        "about",
        "analysis",
        "assistant",
        "console",
        "views",
        "library",
        "continuum",
        "meso",
        "molecular",
        "physics",
        "study",
        "example",
        *FIXTURES,
    }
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


# The example on a project, `charged-tube`: its suite, its kind, its tab, its job and its fields.
NOTE = "example:note/first"
COUNT_TO = 500
FIELD = "[data-region=properties] [data-field='example.{}']"
COUNTS = "[data-region='bottom'] [data-bottom-tab='example:counts'] output[data-counted]"
BOTTOM_TABS = "[data-region='bottom'] [role='tab']"
SUITES = (
    "() => [...document.querySelectorAll('[data-region=suites] [data-suite]')]"
    ".map((e) => e.dataset.suite)"
)
OWN_SUITES = ["library", "molecular", "meso", "continuum", "physics", "study", "analysis"]
ICON = """() => {
  const icon = document.querySelector('[data-region=suites] [data-suite=example] [data-icon]');
  return icon && {
    name: icon.dataset.icon,
    paths: [...icon.querySelectorAll('svg path')].map((path) => path.getAttribute('d')),
  };
}"""
FILE_WAIT_S = 10.0


@dataclass(frozen=True)
class Noted:
    suites: list[str]
    label: str | None
    tooltip: str
    icon: dict[str, Any]
    selected: str
    made: dict[str, Any] | None
    written: list[dict[str, Any]]
    tabs: dict[str, list[str]]
    counted: dict[str, str]
    running: dict[str, str]
    stopped: dict[str, str]
    entry: dict[str, Any]


def _execute(page: Page, command: str, args: dict[str, Any] | None = None) -> None:
    page.evaluate("([id, args]) => window.__nanopnp.execute(id, args)", [command, args or {}])


def _note_file(root: Path) -> dict[str, Any] | None:
    path = root / "plugins" / "example" / "note" / "first.yaml"
    if not path.is_file():
        return None
    found: dict[str, Any] = yaml.safe_load(path.read_text(encoding="utf-8"))
    return found


# The note's file once its key holds the value a field sent.
def _written(root: Path, key: str, value: object) -> dict[str, Any]:
    def holds() -> bool:
        found = _note_file(root)
        return found is not None and found.get(key) == value

    until(holds, f"the note's {key} written as {value!r}", FILE_WAIT_S)
    return dict(_note_file(root) or {})


# Wait until the form read again after a write draws the field's own default, which moves what
# stands below it: a press aimed before that would be released beside its control.
def _drawn(page: Page, key: str) -> None:
    line = page.locator(f"{FIELD.format(key)} .np-Default")
    expect(line).to_be_visible(timeout=READY_WAIT_MS)


def _tabs(page: Page) -> list[str]:
    return [name.strip() for name in page.locator(BOTTOM_TABS).all_inner_texts()]


def _entry(page: Page, label: str) -> dict[str, str]:
    row = page.locator("[data-region='bottom'] [data-entry]", has_text=label)
    return {
        "status": row.locator(".np-State").get_attribute("data-status") or "",
        "text": row.inner_text(),
    }


@pytest.fixture(scope="module")
def noted(tmp_path_factory: pytest.TempPathFactory, browser: Browser) -> Noted:
    require_front_end()
    wheel = _example_wheel()
    site = tmp_path_factory.mktemp("noted-site")
    with zipfile.ZipFile(wheel) as archive:
        archive.extractall(site)
    config = tmp_path_factory.mktemp("noted-config")
    # A count long enough to be stopped while it runs, read from the user's settings.
    (config / "workbench.yaml").write_text(f"example.count-to: {COUNT_TO}\n", encoding="utf-8")
    paths = [str(site), *filter(None, [os.environ.get("PYTHONPATH")])]
    with pytest.MonkeyPatch.context() as patch:
        patch.setenv("PYTHONPATH", os.pathsep.join(paths))
        process, found = _start("--state", "charged-tube", entry=CLI, config=config)
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    try:
        page.goto(found.group(1))
        page.wait_for_function(READY, timeout=READY_WAIT_MS)
        error = page.evaluate("() => window.__nanopnp.error")
        if error is not None:
            pytest.fail(f"the workbench failed to start: {error}")
        page.wait_for_selector(
            "[data-region=suites] [data-suite=example] [data-icon] svg", timeout=READY_WAIT_MS
        )
        suites = page.evaluate(SUITES)
        button = page.locator("[data-region=suites] [data-suite=example]")
        label = button.get_attribute("aria-label")
        icon = page.evaluate(ICON)
        # A suite's tooltip shows as its button takes the focus from the keyboard.
        page.keyboard.press("Shift")
        button.focus()
        tooltip = page.locator("[role=tooltip]").inner_text(timeout=READY_WAIT_MS)
        button.click()

        page.get_by_role("button", name="New note", exact=True).click()
        dialog = page.locator("[role=dialog]")
        dialog.get_by_role("textbox", name="Name").fill("first")
        dialog.get_by_role("button", name="Create", exact=True).click()
        page.wait_for_function(
            f"() => window.__nanopnp.state().selection === '{NOTE}'", timeout=READY_WAIT_MS
        )
        selected = page.evaluate("() => window.__nanopnp.state().selection")
        root = Path(
            page.evaluate(
                "async () => (await (await fetch('api/read/frame/project')).json()).value.root"
            )
        )
        made = _note_file(root)

        _execute(page, "app:show-tool", {"item": NOTE, "tool": "example:note"})
        page.wait_for_selector(FIELD.format("colour"), timeout=READY_WAIT_MS)
        written = []
        page.locator(f"{FIELD.format('level')} input[type=range]").focus()
        page.keyboard.press("ArrowRight")
        written.append(_written(root, "level", 6))
        page.locator(f"{FIELD.format('window')} input[type=range]").nth(1).focus()
        page.keyboard.press("ArrowLeft")
        written.append(_written(root, "window", [2, 7]))
        _drawn(page, "window")
        page.locator(FIELD.format("tags")).get_by_text("Pore", exact=True).click()
        written.append(_written(root, "tags", ["salt", "pore"]))
        page.locator(f"{FIELD.format('text')} textarea").fill("pore: alpha-hemolysin\nsalt: KCl")
        page.keyboard.press("Tab")
        written.append(_written(root, "text", "pore: alpha-hemolysin\nsalt: KCl"))
        colour = page.locator(f"{FIELD.format('colour')} input")
        colour.fill("#00AA55")
        colour.press("Tab")
        written.append(_written(root, "colour", "#00aa55"))
        _drawn(page, "colour")

        _execute(page, "app:show-queue")
        page.locator("[data-region=properties]").get_by_role("button", name="Count").click()
        page.locator(BOTTOM_TABS, has_text="Counts").click()
        page.wait_for_function(
            f'() => Number(document.querySelector("{COUNTS}")?.dataset.count ?? 0) >= 2',
            timeout=READY_WAIT_MS,
        )
        # One read of the three, since the job keeps counting between separate reads.
        counted = page.locator(COUNTS).evaluate(
            "(e) => ({count: e.dataset.count ?? '', of: e.dataset.of ?? '', text: e.innerText})"
        )
        tabs = {"example": _tabs(page)}
        _execute(page, "app:suite-study")
        page.wait_for_function(
            f'() => document.querySelectorAll("{BOTTOM_TABS}").length === 6',
            timeout=READY_WAIT_MS,
        )
        tabs["study"] = _tabs(page)

        _execute(page, "app:show-queue")
        label_of = f"Count first to {COUNT_TO}"
        page.wait_for_selector(
            f"[data-region='bottom'] [data-entry]:has-text('{label_of}')", timeout=READY_WAIT_MS
        )
        running = _entry(page, label_of)
        page.get_by_role("button", name=f"Stop {label_of}", exact=True).click()
        page.wait_for_selector(
            f"[data-region='bottom'] [data-entry]:has-text('{label_of}') "
            ".np-State[data-status=dropped]",
            timeout=READY_WAIT_MS,
        )
        stopped = _entry(page, label_of)
        entries = page.evaluate(
            "async () => (await (await fetch('api/read/frame/queue')).json()).value.entries"
        )
        entry = next(each for each in entries if each["label"] == label_of)
    finally:
        page.close()
        _stop(process)
    return Noted(
        suites,
        label,
        tooltip,
        icon,
        selected,
        made,
        written,
        tabs,
        counted,
        running,
        stopped,
        entry,
    )


def test_ver101_i_the_examples_suite_follows_the_own_suites_named_by_its_tooltip_with_its_icon(
    noted: Noted,
) -> None:
    source = (EXAMPLE / "public" / "example.svg").read_text(encoding="utf-8")
    assert noted.suites == [*OWN_SUITES, "example"]
    assert noted.label == "Example"
    assert noted.tooltip.startswith("Example")
    assert noted.icon["name"] == "plugins/example/example.svg"
    assert noted.icon["paths"] == re.findall(r'<path d="([^"]+)"', source)


def test_ver101_j_the_branchs_plus_makes_a_note_whose_file_is_in_the_plugins_folder(
    noted: Noted,
) -> None:
    assert noted.selected == NOTE
    assert noted.made == {
        "name": "first",
        "level": 5,
        "window": [2, 8],
        "tags": ["salt"],
        "text": "",
        "colour": "#2a78d6",
    }


def test_ver101_k_the_examples_tab_is_listed_in_its_suite_and_shows_the_counts_its_job_sends(
    noted: Noted,
) -> None:
    assert noted.tabs["example"] == [
        "Queue",
        "Requests",
        "Log",
        "Problems",
        "Changed values",
        "Console",
        "Counts",
    ]
    assert "Counts" not in noted.tabs["study"]
    assert int(noted.counted["count"]) >= 2
    assert noted.counted["of"] == str(COUNT_TO)
    assert noted.counted["text"] == f"{noted.counted['count']} of {COUNT_TO}"


def test_ver101_l_count_queues_a_job_the_queue_lists_and_stopping_it_ends_it_dropped(
    noted: Noted,
) -> None:
    assert noted.running["status"] == "running"
    assert noted.stopped["status"] == "dropped"
    assert (noted.entry["status"], noted.entry["cause"]) == ("failed", "dropped")
    assert noted.entry["item"] == NOTE and noted.entry["tool"] == "example:note"
    # A job's label is the plugin's: never reworded as a build's `<name> to <stage>`.
    assert f"Count first to {COUNT_TO}" in noted.stopped["text"]
    assert "Build" not in noted.stopped["text"]


def test_ver101_m_each_new_fields_value_is_read_back_from_the_notes_file(noted: Noted) -> None:
    level, window, tags, text, colour = noted.written
    assert level["level"] == 6
    assert window["window"] == [2, 7]
    assert tags["tags"] == ["salt", "pore"]
    assert text["text"] == "pore: alpha-hemolysin\nsalt: KCl"
    assert colour["colour"] == "#00aa55"
    assert (
        colour["level"] == 6 and colour["window"] == [2, 7] and colour["tags"] == ["salt", "pore"]
    )
